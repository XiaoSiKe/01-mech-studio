#!/usr/bin/env python3
"""One entry for Blender planning, an isolated bpy session, verified output and optional MCP."""

from pathlib import Path
import argparse, importlib, json, os, subprocess, sys, tempfile

sys.dont_write_bytecode = True

import runtime
from blender_routes import shortlist
from evidence import DESIGN, proof
from mechanism import Assembly, rect, validate, read

HERE = Path(__file__).resolve().parent
PRESETS = {
    "coupling": ("diameter", "bore", "pitch", "bolts", "rpm", "paint"),
    "slide": ("stroke", "rate"),
    "tiller": ("stations", "rpm"),
}


def resolve_blender(program=None):
    exe = runtime.blender(program)
    if not exe:
        raise ValueError("未找到可运行的 Blender。请指定 --blender 或设置 BLENDER_PATH。")
    return str(Path(exe).absolute())


def checked_run(cmd, timeout):
    r = subprocess.run(
        [str(x) for x in cmd],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=timeout,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    if r.returncode:
        raise RuntimeError(
            r.stdout.decode("utf-8", "replace")[-2500:] or f"Blender exited with {r.returncode}"
        )


def blender_run(exe, script, params, timeout=240):
    cmd = [
        exe,
        "--background",
        "--factory-startup",
        "--disable-autoexec",
        "--python-exit-code",
        "1",
        "--python",
        script,
        "--",
        *params,
    ]
    checked_run(cmd, timeout)


def session(exe, action, path=None, **args):
    with tempfile.TemporaryDirectory(prefix="mech-blender-job-") as folder:
        f = Path(folder) / "request.json"
        content = {"action": action, "file": str(path) if path else None, **args}
        f.write_text(json.dumps(content, ensure_ascii=False), encoding="utf8")
        blender_run(exe, HERE / "blender_worker.py", [f], 45 if action == "probe" else 420)
        return json.loads((f.parent / "result.json").read_text(encoding="utf8"))


def parameter_design(preset, params):
    if preset not in PRESETS:
        raise ValueError("未识别的样例。自定义结构使用 --input 或 --parts。")
    if set(params) - set(PRESETS[preset]):
        raise ValueError("参数与样例不符。可用参数 " + ", ".join(PRESETS[preset]))
    opts = dict(params)
    if "stations" in opts:
        opts["n"] = opts.pop("stations")
    if any(type(v) not in (int, float) for k, v in opts.items() if k != "paint"):
        raise ValueError("尺寸与数量必须是数字")
    if "n" in opts and type(opts["n"]) != int:
        raise ValueError("刀组数必须是整数")
    return importlib.import_module(preset).design(**opts).data


def from_parts(parts):
    """Small typed exchange for clients without a Python authoring surface."""
    if not isinstance(parts, list) or not 1 <= len(parts) <= 400:
        raise ValueError("parts 需要 1 至 400 个实体")
    a = Assembly("MB01", "自定义装配", "按给定截面和坐标生成的概念结构")
    a.group("parts", "零件", "圆盘、长方体与封闭截面按局部法向拉伸。")
    for i, p in enumerate(parts):
        allowed = {
            "label",
            "kind",
            "center",
            "thickness",
            "size",
            "radius",
            "profile",
            "color",
            "axis",
            "holes",
            "spread",
            "roll",
        }
        if not isinstance(p, dict) or set(p) - allowed:
            raise ValueError(f"第 {i + 1} 件存在未知字段")
        if not isinstance(p.get("label"), str) or not 0 < len(p["label"]) <= 80:
            raise ValueError("零件名称需为 1 到 80 字")
        kind = p["kind"]
        if kind == "box":
            if (
                not isinstance(p.get("size"), list)
                or len(p["size"]) != 2
                or any(type(v) not in (float, int) or v <= 0 for v in p["size"])
            ):
                raise ValueError("box.size 是两个正数")
            section = rect(*p["size"])
        elif kind == "disc":
            section = p["radius"]
            if type(section) not in (float, int) or section <= 0:
                raise ValueError("disc 需要正半径")
        elif kind == "profile":
            section = p["profile"]
            if not isinstance(section, list) or not 3 <= len(section) <= 512:
                raise ValueError("轮廓点数应在 3 到 512 之间")
        else:
            raise ValueError("支持 box、disc、profile")
        holes = p.get("holes", [])
        if not isinstance(holes, list) or len(holes) > 64:
            raise ValueError("单件最多 64 个孔")
        a.part(
            "parts",
            f"M{i + 1:03}",
            p["label"],
            p.get("color", "#168796"),
            section,
            p["thickness"],
            p["center"],
            p.get("axis", "z"),
            p.get("roll", 0),
            holes=holes,
            spread=p.get("spread"),
        )
    a.data.update(
        overview="按输入尺寸生成，未指定驱动。",
        limits=["需另行确认连接、受力、公差和制造条件。"],
        sources=["输入的毫米制零件清单。"],
    )
    return a.data


def deliver(exe, out, d, preview=True, glb=True):
    data = json.loads(json.dumps(d, allow_nan=False))
    validate(data)
    proof(data)
    out = Path(out).resolve()
    if out.exists():
        raise FileExistsError("请使用新目录，已有文件保留。")
    out.mkdir(parents=True)
    params = out / "assembly.json"
    params.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf8")
    dest = out / (data["code"] + ".blend")
    if dest.parent != out:
        raise ValueError("项目代号必须是安全的文件名")
    blender_run(exe, DESIGN / "blender_build.py", [params, dest])
    report = session(
        exe,
        "deliver",
        dest,
        preview=preview,
        glb=glb,
        coupling=data.get("sequence", {}).get("probe", {}).get("kind") == "flange"
        and data["code"] == "FC01",
    )
    expected = sorted(p["id"] for p in data["parts"])
    if report["part_ids"] != expected or report["mesh_objects"] != len(expected):
        raise ValueError("重新打开 .blend 后，模型与参数文件的零件编号不一致")
    if glb and report.get("glb_mesh_objects") != len(expected):
        raise ValueError("GLB 回读的网格实例数不符")
    if "dimensions_blend" in report:
        for key in ["dimensions_blend", "dimensions_glb"] if glb else ["dimensions_blend"]:
            got = report[key]
            # Numerical readback thresholds only, not machining tolerances.
            if (
                any(
                    abs(got[n] - data["inputs"][n]) > 0.01
                    for n in ["diameter", "bore", "pitch", "bolts"]
                )
                or got["max_index_error_deg"] > 0.01
                or got["max_pitch_deviation_mm"] > 0.01
            ):
                raise ValueError(f"{key} 中的外径、轴孔或螺栓分布与参数不一致")
    if report["non_manifold_base_meshes"] or report["missing_materials"]:
        raise ValueError("发现非流形基础网格或材质缺失")
    if report["frame_range"] != [1, 480] or not report["camera"]:
        raise ValueError("相机或动画帧范围缺失")
    for f in report.get("previews", []):
        with (out / f).open("rb") as im:
            if im.read(8) != b"\x89PNG\r\n\x1a\n":
                raise ValueError("PNG 渲染未成功")
    report["verified"] = True
    report["scope"] = "实例、基础网格、材质、相机、标记帧与文件回读。未作强度或连续干涉结论。"
    (out / "inspection.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8"
    )
    return {
        "directory": str(out),
        "files": sorted(p.name for p in out.iterdir()),
        **{k: v for k, v in report.items() if k not in ("part_ids", "sample_objects")},
    }


def show(exe, path):
    subprocess.Popen(
        [exe, "--disable-autoexec", str(path)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return "已请求在独立窗口打开生成结果。"


def mcp_config(workspace, program=None):
    cmd = [
        str(Path(sys.executable).absolute()),
        "-B",
        str(HERE / "blender.py"),
        "serve",
        "--workspace",
        str(Path(workspace).expanduser().resolve()),
    ]
    if program:
        cmd.extend(["--blender", resolve_blender(program)])
    return {"mcpServers": {"mech-blender": {"command": cmd[0], "args": cmd[1:]}}}


def cli():
    app = argparse.ArgumentParser(description="零一机械工坊 · Blender 本机执行与 MCP")
    commands = app.add_subparsers(dest="action", required=True)
    plan = commands.add_parser("plan", help="根据中文或英文请求列出应查阅的专项")
    plan.add_argument("request")
    plan.add_argument("--reference", action="store_true")
    for name in ("connect", "model", "inspect", "config", "serve"):
        cmd = commands.add_parser(name)
        cmd.add_argument("--blender", help="Blender 可执行文件")
        if name == "inspect":
            cmd.add_argument("file", type=Path)
        if name in ("config", "serve"):
            cmd.add_argument("--workspace", type=Path, required=True)
        if name == "model":
            cmd.add_argument("out", type=Path)
            src = cmd.add_mutually_exclusive_group(required=True)
            src.add_argument("--example", choices=list(PRESETS))
            src.add_argument("--input", type=Path, help="工坊 assembly.json")
            src.add_argument("--parts", type=Path, help="毫米制实体数组 JSON")
            for key in sorted(set().union(*PRESETS.values())):
                cmd.add_argument(
                    "--" + key,
                    type=str if key == "paint" else int if key in ("bolts", "stations") else float,
                )
            cmd.add_argument("--show", action="store_true", help="另开窗口展示本次生成结果")
            cmd.add_argument("--no-preview", action="store_true")
            cmd.add_argument("--no-glb", action="store_true")
    a = app.parse_args()
    if a.action == "plan":
        return shortlist(a.request, a.reference)
    if a.action == "config":
        return mcp_config(a.workspace, a.blender)
    if a.action == "serve":
        from blender_stdio import serve

        serve(a.workspace, a.blender)
        return None
    exe = resolve_blender(a.blender)
    if a.action == "connect":
        return session(exe, "probe")
    if a.action == "inspect":
        if not a.file.is_file() or a.file.suffix.lower() != ".blend":
            app.error("需要一个已有的 .blend 文件")
        return session(exe, "inspect", a.file.resolve())
    params = {k: getattr(a, k) for k in set().union(*PRESETS.values()) if getattr(a, k) != None}
    if params and not a.example:
        app.error("只有样例接收命令行尺寸，其他任务请修改输入 JSON")
    if a.example:
        d = parameter_design(a.example, params)
    elif a.input:
        d = read(a.input)
    else:
        d = from_parts(json.loads(a.parts.read_text(encoding="utf-8-sig")))
    result = deliver(exe, a.out, d, not a.no_preview, not a.no_glb)
    if a.show:
        result["window"] = show(exe, a.out / result["file"])
    return result


if __name__ == "__main__":
    try:
        data = cli()
        if data is not None:
            print(json.dumps(data, ensure_ascii=False, indent=2))
    except (ValueError, TypeError, KeyError, OSError, RuntimeError, subprocess.TimeoutExpired) as e:
        raise SystemExit("Blender · " + str(e))
