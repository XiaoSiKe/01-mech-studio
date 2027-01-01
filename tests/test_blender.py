"""Blender integration contracts that run without a GPU, account or network."""

import json
from pathlib import Path
import sys, tempfile, unittest, zipfile
from unittest.mock import patch
from contextlib import redirect_stdout
import io

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "swarm-cursor"
sys.path[:0] = [str(SKILL / "scripts"), str(ROOT / "tools")]
from blender import from_parts, parameter_design, mcp_config
from blender_routes import guide, topics, shortlist
from blender_stdio import Bridge
from evidence import proof
from mechanism import validate
from distribute import archive, source_files
from skill_check import verify_zip
import runtime


class BlenderPack(unittest.TestCase):
    def setUp(self):
        box = tempfile.TemporaryDirectory()
        self.addCleanup(box.cleanup)
        self.base = Path(box.name)
        self.server = Bridge(self.base)

    def test_one_skill_and_index(self):
        self.assertEqual(list(SKILL.rglob("SKILL.md")), [SKILL / "SKILL.md"])
        manifest = json.loads((SKILL / "references/blender/manifest.json").read_text(encoding="utf8"))
        self.assertEqual(len(manifest["documents"]), 271)
        self.assertEqual(len([slug for slug in topics() if guide(slug).endswith("/guide.md")]), 95)
        for slug in topics():
            self.assertTrue((SKILL / guide(slug)).is_file())

    def test_single_skill_release(self):
        if not (ROOT / ".git").exists():
            self.skipTest("Source archive has no git index")
        dest = self.base / "swarm-cursor.zip"
        with redirect_stdout(io.StringIO()):
            archive(dest, SKILL.name, source_files())
        result = verify_zip(dest)
        self.assertEqual(result["version"], runtime.VERSION)
        self.assertEqual((result["guides"], result["references"]), (95, 176))
        with zipfile.ZipFile(dest) as z:
            self.assertNotIn("swarm-cursor/brand.local", z.namelist())
            self.assertEqual(z.read("swarm-cursor/SKILL.md"), (SKILL / "SKILL.md").read_bytes())

    def test_mcp_handshake(self):
        def request(method, params):
            return self.server.handle(dict(jsonrpc="2.0", id=2, method=method, params=params))

        self.assertIn("error", request("tools/list", {}))
        for version in ["2024-11-05", "2025-06-18", "2025-11-25"]:
            result = request("initialize", {"protocolVersion": version})["result"]
            self.assertEqual(version, result["protocolVersion"])
        tools = request("tools/list", {})["result"]["tools"]
        self.assertEqual(len(tools), 6)
        self.assertFalse(any("execute" in t["name"] for t in tools))
        self.assertIn(
            "hard-surface",
            request("tools/call", {"name": "mech_blender_plan", "arguments": {"request": "齿轮"}})[
                "result"
            ]["content"][0]["text"],
        )
        self.assertIn("Hard Surface", self.server.call("mech_blender_guide", {"id": "hard-surface"}))
        self.assertIsNone(self.server.handle(dict(jsonrpc="2.0", method="notifications/initialized")))

    def test_mcp_action_bounds(self):
        for op, args in [
            ("guide", {"id": "../SKILL"}),
            ("inspect", {"job": "../other"}),
            ("build", {"example": "slide", "program": "not-an-option"}),
            ("build", {"example": "coupling", "parts": []}),
            ("build", {"example": "tiller", "parameters": {"n": 4}}),
            ("build", {"example": "coupling", "show": "true"}),
        ]:
            with self.assertRaises((ValueError, TypeError)):
                self.server.call("mech_blender_" + op, args)
        self.assertFalse(list(self.base.iterdir()))

    def test_no_blender_is_not_a_connection(self):
        with patch("runtime.blender", return_value=None):
            with self.assertRaises(ValueError):
                self.server.call("mech_blender_probe", {})

    def test_paths_with_spaces(self):
        conf = mcp_config(self.base / "装配 A")["mcpServers"]["mech-blender"]
        self.assertTrue(Path(conf["command"]).is_absolute())
        self.assertEqual(Path(conf["args"][-1]), (self.base / "装配 A").resolve())

    def test_route_reference(self):
        items = shortlist("按照片建模蓝色机器人，拉丝材质，绑定动画，导出 GLB")
        slugs = [r["id"] for r in items]
        self.assertEqual(slugs[:2], ["blender-director", "reference-image-match"])
        self.assertTrue(
            {"hard-surface", "materials", "rigging", "animation", "export-pipeline"}.issubset(slugs)
        )
        self.assertNotIn("meshy-3d", slugs)
        self.assertEqual(slugs[-1], "qa-review")
        for s in ["lowpoly-style", "character-artist", "cloth-sim"]:
            self.assertIn(s, [r["id"] for r in shortlist("低模角色布料")])

    def test_coupling(self):
        for n, d, b in [(6, 160, 40), (8, 180, 46)]:
            project = parameter_design("coupling", dict(bolts=n, diameter=d, bore=b))
            validate(project)
            self.assertEqual(len(project["parts"]), 16 + 6 * n)
            ev = proof(project)
            self.assertEqual(ev, json.loads(json.dumps(ev)))
            self.assertEqual(len(ev["holes"]), n)
            self.assertAlmostEqual(ev["value"], d / 2 * (1 - 0.75 - 0.057 * 1.09))
            project["parts"][0]["holes"][1] = (d * 0.4, 0, 4)
            with self.assertRaises(ValueError):
                proof(project)
        for bad in [dict(bolts=2), dict(pitch=158), dict(bore=90), dict(rpm=0)]:
            with self.assertRaises(ValueError):
                parameter_design("coupling", bad)

    def test_paint_and_no_render(self):
        p = parameter_design("coupling", dict(paint="#1854D8"))
        self.assertEqual(
            [o["color"] for o in p["parts"] if o["key"] in ("A01", "B01", "A02", "B02")], ["#1854D8"] * 4
        )
        with self.assertRaises(ValueError):
            parameter_design("coupling", dict(paint="blue"))
        for text in ["联轴器，免渲染", "法兰盘不要渲染", "flange without rendering"]:
            ids = [v["id"] for v in shortlist(text)]
            self.assertNotIn("rendering", ids)
            self.assertNotIn("lighting", ids)

    def test_custom(self):
        parts = json.loads((SKILL / "assets/blender-base.json").read_text(encoding="utf8"))
        d = from_parts(parts)
        validate(d)
        self.assertEqual(len(d["parts"]), 2)
        with self.assertRaises(ValueError):
            from_parts([dict(parts[0], script="unsupported")])
        with self.assertRaises(ValueError):
            from_parts([])


if __name__ == "__main__":
    unittest.main()
