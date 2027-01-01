"""Transport for local MCP clients. Standard input/output only. No socket or arbitrary Python tool."""

from pathlib import Path
import base64, json, secrets, sys
from datetime import datetime, timezone
from blender import PRESETS, deliver, from_parts, parameter_design, resolve_blender, session, show
from blender_routes import ROOT, guide, shortlist, topics
from runtime import VERSION

PROTOCOLS = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")


def obj(properties, required=()):
    return dict(
        type="object", properties=properties, required=list(required), additionalProperties=False
    )


def array(items, n):
    return dict(type="array", items=items, minItems=n, maxItems=n)


NUMBER = {"type": "number"}
TEXT = {"type": "string"}
POINT = array(NUMBER, 3)
PART = obj(
    dict(
        label=TEXT,
        kind={"type": "string", "enum": ["box", "disc", "profile"]},
        center=POINT,
        axis={"type": "string", "enum": ["x", "y", "z"]},
        thickness=NUMBER,
        radius=NUMBER,
        size=array(NUMBER, 2),
        profile={"type": "array", "items": array(NUMBER, 2), "maxItems": 512},
        color=TEXT,
        spread=POINT,
        roll=NUMBER,
        holes={"type": "array", "items": POINT, "maxItems": 64},
    ),
    ("label", "kind", "center", "thickness"),
)
OPTIONS = {
    k: {"type": "string", "pattern": "^#[0-9a-fA-F]{6}$"}
    if k == "paint"
    else {"type": "integer" if k in ("bolts", "stations") else "number"}
    for k in sorted(set().union(*PRESETS.values()))
}
BUILD = obj(
    dict(
        example={"type": "string", "enum": list(PRESETS)},
        parameters=obj(OPTIONS),
        parts={"type": "array", "items": PART, "maxItems": 400},
        preview={"type": "boolean"},
        glb={"type": "boolean"},
        show={"type": "boolean"},
    )
)


def tool(name, description, schema, readonly=True):
    return dict(
        name=name,
        description=description,
        inputSchema=schema,
        annotations={"readOnlyHint": readonly, "destructiveHint": False, "openWorldHint": False},
    )


TOOLS = [
    tool(
        "mech_blender_probe",
        "Start a fresh isolated local Blender process and query bpy. Does not inspect any other open window.",
        obj({}),
    ),
    tool(
        "mech_blender_plan",
        "Map a Chinese or English modeling brief to bundled Blender playbooks.",
        obj(dict(request=TEXT, reference={"type": "boolean"}), ["request"]),
    ),
    tool(
        "mech_blender_guide", "Read one bundled playbook by a returned id.", obj(dict(id=TEXT), ["id"])
    ),
    tool(
        "mech_blender_build",
        "Create a new project in the configured workspace. Choose either example (coupling: diameter, bore, pitch, bolts, rpm, paint #RRGGBB; slide: stroke, rate; tiller: stations, rpm) or parts in mm. Disc uses radius. Box uses size [w,h]. Profile uses xy points. Holes are [x,y,r]. Defaults: GLB and two PNGs on, show off. Set show only to open a separate result window when requested.",
        BUILD,
        False,
    ),
    tool(
        "mech_blender_inspect",
        "Reopen and inspect a .blend produced by this server session using its job id.",
        obj(dict(job=TEXT), ["job"]),
    ),
    tool(
        "mech_blender_preview",
        "Read an actual rendered PNG from a job in this session.",
        obj(dict(job=TEXT, view={"type": "string", "enum": ["assembly", "exploded"]}), ["job"]),
    ),
]


class Bridge:
    def __init__(self, root, program=None):
        self.root = Path(root).expanduser().resolve()
        self.program = program
        self.jobs = {}
        self.initialized = False

    def call(self, name, args):
        spec = next((t["inputSchema"] for t in TOOLS if t["name"] == name), None)
        if (
            not spec
            or not isinstance(args, dict)
            or set(args) - set(spec["properties"])
            or not set(spec["required"]).issubset(args)
        ):
            raise ValueError("Unknown tool, missing field or unsupported argument")
        for k, v in args.items():
            tp = spec["properties"][k]["type"]
            if type(v) is not {"boolean": bool, "array": list, "object": dict, "string": str}[tp]:
                raise TypeError(f"Invalid type for {k}")
        if name == "mech_blender_plan":
            return shortlist(args["request"], args.get("reference", False))
        if name == "mech_blender_guide":
            slug = args["id"]
            if slug not in topics():
                raise ValueError("Unknown playbook")
            return (ROOT / guide(slug)).read_text(encoding="utf8")
        if name == "mech_blender_probe":
            return session(resolve_blender(self.program), "probe")
        if name == "mech_blender_build":
            if ("example" in args) == ("parts" in args) or "parameters" in args and "parts" in args:
                raise ValueError("Use example plus parameters, or parts, exclusively")
            design = (
                parameter_design(args["example"], args.get("parameters", {}))
                if "example" in args
                else from_parts(args["parts"])
            )
            job = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + secrets.token_hex(4)
            folder = self.root / job
            exe = resolve_blender(self.program)
            result = deliver(exe, folder, design, args.get("preview", True), args.get("glb", True))
            self.jobs[job] = folder / result["file"]
            if args.get("show", False):
                result["window"] = show(exe, self.jobs[job])
            return {"job": job, **result}
        path = self.jobs.get(args.get("job"))
        if not path or path.is_symlink() or path.resolve().parent.parent != self.root:
            raise ValueError("Unknown job in this session")
        if name == "mech_blender_inspect":
            return session(resolve_blender(self.program), "inspect", path)
        view = args.get("view", "assembly")
        if view not in ("assembly", "exploded"):
            raise ValueError("Invalid view")
        picture = path.with_name(view + ".png")
        if picture.is_symlink() or not picture.is_file():
            raise ValueError("No PNG rendered for this job")
        return picture.read_bytes()

    def handle(self, msg):
        def result(value):
            return {"jsonrpc": "2.0", "id": msg.get("id"), "result": value}

        def error(code, detail):
            return {"jsonrpc": "2.0", "id": msg.get("id"), "error": {"code": code, "message": detail}}

        method = msg.get("method")
        if msg.get("jsonrpc") != "2.0" or not isinstance(method, str):
            return error(-32600, "Invalid request")
        if "id" not in msg:
            return None
        params = msg.get("params", {})
        if not isinstance(params, dict):
            return error(-32602, "Invalid parameters")
        if method == "initialize":
            requested = params.get("protocolVersion")
            self.initialized = True
            return result(
                {
                    "protocolVersion": requested if requested in PROTOCOLS else PROTOCOLS[0],
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {"name": "mech-blender", "version": VERSION},
                    "instructions": "Use mech_blender_probe before modeling. Background sessions are isolated from current Blender windows.",
                }
            )
        if method == "ping":
            return result({})
        if not self.initialized:
            return error(-32002, "Initialize the server first")
        if method == "tools/list":
            return result({"tools": TOOLS})
        if method != "tools/call":
            return error(-32601, "Method not found")
        try:
            data = self.call(params.get("name"), params.get("arguments", {}))
            if isinstance(data, bytes):
                content = dict(type="image", mimeType="image/png", data=base64.b64encode(data).decode())
            else:
                content = dict(
                    type="text",
                    text=data if isinstance(data, str) else json.dumps(data, ensure_ascii=False),
                )
            return result({"content": [content], "isError": False})
        except Exception as e:
            return result({"content": [{"type": "text", "text": str(e)}], "isError": True})


def serve(root, program=None):
    bridge = Bridge(root, program)
    for line in sys.stdin.buffer:
        try:
            msg = json.loads(line.decode("utf8"))
            if not isinstance(msg, dict):
                raise ValueError("Object required")
            response = bridge.handle(msg)
        except (ValueError, UnicodeError):
            response = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": "Invalid JSON request"},
            }
        if response is not None:
            sys.stdout.buffer.write((json.dumps(response, ensure_ascii=False) + "\n").encode("utf-8"))
            sys.stdout.buffer.flush()
