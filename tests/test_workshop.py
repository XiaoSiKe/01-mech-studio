"""Exercise the public CLI from an unrelated directory with no optional libraries."""

import csv
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "swarm-cursor"
SCRIPTS = SKILL / "scripts"
sys.path.insert(0, str(SCRIPTS))
import runtime
from evidence import proof, read
from video_cues import normalize
from tiller import design as tiller


class Workshop(unittest.TestCase):
    def setUp(self):
        case = tempfile.TemporaryDirectory()
        self.addCleanup(case.cleanup)
        self.folder = Path(case.name) / "demo 工程"
        self.folder.mkdir()

    def command(self, *args, ok=True, script="studio.py"):
        proc = subprocess.run(
            [sys.executable, "-B", SCRIPTS / script, *map(str, args)],
            cwd=self.folder,
            env={**os.environ, "PYTHONUTF8": "1"},
            capture_output=True,
            encoding="utf8",
            timeout=60,
        )
        self.assertEqual(proc.returncode == 0, ok, proc.stderr + proc.stdout)
        return proc.stdout

    def build(self, which, *args):
        out = self.folder / which
        self.command("build", out, "--example", which, *args)
        self.command("check", out)
        return out

    def test_tiller(self):
        out = self.build("tiller")
        d = read(out / "02 设计资料/assembly.json")
        self.assertEqual(len(d["parts"]), 334)
        self.assertEqual(len({p["key"] for p in d["parts"]}), 59)
        ev = proof(d)
        self.assertAlmostEqual(ev["value"], 37.732883298, places=6)
        self.assertAlmostEqual(ev["value"] + ev["trial"], -17.267116702, places=6)
        self.assertEqual(ev["instance"], "R03-001")
        with (out / "08 机械推演/刀尖回转轨迹.csv").open(encoding="utf-8-sig") as f:
            path = list(csv.reader(f))[1:]
        self.assertEqual(len(path), 361)
        self.assertAlmostEqual(min(float(row[3]) for row in path), ev["value"], places=5)
        self.assertIn("口头汇报", (out / "06 导师汇报/讲稿与答辩提问.md").read_text(encoding="utf8"))

    def test_variable_parameters(self):
        out = self.build("tiller", "--stations", 6, "--rpm", 450)
        data = read(out / "02 设计资料/assembly.json")
        self.assertEqual(data["drives"]["cut"]["rpm"], 180)
        self.assertEqual(sum(p["key"] == "R03" for p in data["parts"]), 24)
        out = self.build("slide", "--stroke", 128, "--rate", 24)
        data = read(out / "02 设计资料/assembly.json")
        self.assertAlmostEqual(proof(data)["value"], 21)
        self.assertEqual(data["drives"]["travel"]["cpm"], 24)

    def test_reports_wrong_data(self):
        out = self.build("slide")
        for sub, field, replacement in [
            ("02 设计资料/BOM.csv", "厚度 mm", "999"),
            ("02 设计资料/实例坐标.csv", "局部 X 轴", "[0,0,0]"),
            ("08 机械推演/几何对照.csv", "判定", "错版"),
            ("08 机械推演/几何对照.csv", "复算量", "nan"),
            ("08 机械推演/镜头锚点.csv", "项目代号", "BAD"),
        ]:
            with self.subTest(field=field):
                target = out / sub
                original = target.read_bytes()
                with target.open(encoding="utf-8-sig") as f:
                    records = list(csv.DictReader(f))
                records[0][field] = replacement
                with target.open("w", encoding="utf-8-sig", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=records[0].keys())
                    w.writeheader()
                    w.writerows(records)
                self.command("check", out, ok=False)
                target.write_bytes(original)
        self.command("check", out)

    def test_bad_probe(self):
        for bad in [-1, True, 100, "2"]:
            d = tiller().data
            d["sequence"]["probe"]["check"] = bad
            with self.assertRaises(ValueError):
                proof(d)
        d = tiller().data
        d["checks"][0]["value"] += 1
        with self.assertRaises(ValueError):
            proof(d)

    def test_new_paths_only(self):
        f = self.folder / "saved.html"
        f.write_text("previous", encoding="utf8")
        self.command("demo", "--html", f, "--no-brand", ok=False, script="swarm_cursor.py")
        self.assertEqual(f.read_text(encoding="utf8"), "previous")
        self.command("build", self.folder, "--example", "slide", ok=False)
        self.command("build", "invalid", "--example", "slide", "--rpm", 320, ok=False)
        self.assertFalse((self.folder / "invalid").exists())

    def test_portable_player(self):
        f = self.folder / "demo.html"
        self.command(
            "demo",
            "--html",
            f,
            "--no-brand",
            "--count",
            32,
            "--title",
            "</script><h1>test</h1>",
            script="swarm_cursor.py",
        )
        text = f.read_text(encoding="utf8")
        self.assertNotIn("</script><h1>test", text)
        data = json.JSONDecoder().raw_decode(text.split("const G=", 1)[1])[0]
        self.assertEqual(data["count"], 32)
        self.assertIsNone(data["logo"])
        self.assertEqual(data["tail"], 0)
        self.assertIn("The MIT License", text)

    def test_brand_optional(self):
        with (
            patch.object(runtime, "ROOT", self.folder),
            patch.dict(os.environ, {"MECH_STUDIO_BRAND": ""}),
        ):
            self.assertEqual(runtime.brand_files(), (None, None))
            with self.assertRaises(ValueError):
                runtime.brand_files(self.folder)
            (self.folder / "logo.png").touch()
            self.assertEqual(runtime.brand_files(self.folder, False)[1], None)
            with self.assertRaises(ValueError):
                runtime.brand_files(self.folder, True)
            (self.folder / "outro.png").touch()
            self.assertEqual(runtime.brand_files(self.folder)[1].name, "outro.png")

    def test_overlay_bounds(self):
        cue = dict(start=0.1, end=1.3, paths=[[[0, 0], [1, 1]]])
        self.assertEqual(normalize([cue], 2, 36)[0]["count"], 36)
        for row in [dict(end=3), dict(start=-1), dict(count=60), dict(paths=[[[1.3, 0], [0, 0]]])]:
            with self.assertRaises(ValueError):
                normalize([{**cue, **row}], 2, 36)
        with self.assertRaises(ValueError):
            normalize([cue, cue], 2, 36)

    def test_doctor(self):
        data = json.loads(self.command("doctor", "--json"))
        self.assertTrue(data["HTML"]["available"])
        self.assertIn("CAD", data)


if __name__ == "__main__":
    unittest.main()
