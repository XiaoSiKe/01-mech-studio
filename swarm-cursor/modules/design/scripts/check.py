"""Check the local build's data consistency. Never write into the checked project."""

import argparse, collections, csv, json, re, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from mechanism import read, passed
from solidworks import module
from preview import html


def ensure(flag, detail):
    if not flag:
        raise ValueError(detail)


def verify(path):
    def cell(v):
        # Same treatment of spreadsheet formula prefixes as build.csv_write.
        return (
            "'" + v
            if isinstance(v, str)
            and v not in (">=", "<=")
            and v.lstrip().startswith(("=", "+", "-", "@"))
            else v
        )

    base = path / "02 设计资料"
    d = read(base / "assembly.json")
    rows = d["parts"]
    code = d["code"]

    def table(name):
        with (base / name).open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    bom = table("BOM.csv")
    keys = collections.Counter(p["key"] for p in rows)
    ensure(
        {r["图号"]: int(r["模型实例数"]) for r in bom} == keys and len(keys) == len(bom), "BOM differs"
    )
    specs = {p["key"]: p for p in rows}
    for r in bom:
        p = specs[r["图号"]]
        shape = (
            f"{len(p['outer'])} 顶点轮廓"
            if isinstance(p["outer"], list)
            else "直径 %g mm" % (p["outer"] * 2)
        )
        ensure(
            r["名称"] == cell(p["label"])
            and r["局部截面"] == shape
            and r["颜色"] == p["color"]
            and float(r["厚度 mm"]) == p["h"]
            and int(r["圆孔数"]) == len(p["holes"]),
            "BOM specification differs " + p["key"],
        )
    placements = table("实例坐标.csv")
    ensure([p["id"] for p in rows] == [r["实例"] for r in placements], "ID order differs")
    for p, r in zip(rows, placements):
        ensure(
            p["key"] == r["图号"]
            and p["p"] == [float(r[a + " mm"]) for a in "XYZ"]
            and p["drive"] == r["驱动"],
            "Placement differs " + p["id"],
        )
        ensure(r["分组"] == cell(d["groups"][p["group"]]["name"]), "Group differs " + p["id"])
        for j, axis in enumerate("XYZ"):
            ensure(
                json.loads(r["局部 " + axis + " 轴"]) == p["basis"][j], "Orientation differs " + p["id"]
            )
    checks = table("校核判据.csv")
    ensure(len(checks) == len(d["checks"]), "Missing check")
    for a, c in zip(checks, d["checks"]):
        ensure(
            cell(c["name"]) == a["项目"]
            and a["单位"] == cell(c["unit"])
            and a["口径"] == cell(c["desc"])
            and float(a["计算值"]) == c["value"]
            and float(a["界限"]) == c["limit"]
            and a["条件"] == c["rule"],
            "Check differs",
        )
        ensure(passed(c) and a["结果"] == "满足", "Failed criterion " + c["name"])
    ensure(
        (path / "01 结构演示.html").read_text(encoding="utf-8") == html(d),
        "Viewer differs from this skill build",
    )
    ensure(
        (path / "03 SolidWorks" / (code + ".bas")).read_bytes() == module(d),
        "BAS differs from this skill build",
    )
    print(
        f"{code} / {len(keys)} definitions / {len(rows)} instances. HTML, BOM, placements, checks and BAS matched."
    )
    cad = path / "04 CAD"
    if cad.exists():
        r = json.loads((cad / "inspection.json").read_text(encoding="utf-8"))
        ensure(
            r["step_ok"]
            and not r["invalid_step"]
            and r["n_parts"] == len(rows)
            and r["n_definitions"] == len(keys)
            and r["n_step"] == len(rows)
            and r["code"] == code
            and r["rev"] == d["rev"],
            "STEP readback report mismatch",
        )
        ensure(r["scan"]["pairs_total"] == len(rows) * (len(rows) - 1) // 2, "Static pair count differs")
        ensure(
            not r["scan"]["unchecked"] and not r["scan"]["intersections_mm3"],
            "Check static intersections",
        )
        ensure(
            (cad / (code + ".step")).stat().st_size > 0 and (cad / "profiles.dxf").stat().st_size > 0,
            "Missing CAD files",
        )
        ET.parse(cad / "总装三视图.svg")
        print(
            "CAD files and recorded initial-position checks found. Re-run CAD for an independent scan."
        )
    scene = path / "05 Blender"
    if scene.exists():
        ensure((scene / (code + ".blend")).stat().st_size > 0, "Missing Blender file")
    slides = path / "06 导师汇报"
    packs = list(slides.glob("*.pptx"))
    if packs or (slides / "汇报.json").exists():
        ensure((slides / "汇报.json").is_file(), "Missing slide plan")
        ensure(len(packs) == 1, "Provide a single current PPTX")
        plan = json.loads((slides / "汇报.json").read_text(encoding="utf-8-sig"))
        with zipfile.ZipFile(packs[0]) as z:
            ensure(z.testzip() is None, "Invalid PPTX archive")
            ensure(
                len([k for k in z.namelist() if re.fullmatch("ppt/slides/slide[0-9]+[.]xml", k)])
                == len(plan),
                "Slide count mismatch",
            )
            for j, p in enumerate(plan, 1):

                def plain(name):
                    return "".join(ET.fromstring(z.read(name)).itertext()).replace("\n", "")

                text = plain(f"ppt/slides/slide{j}.xml")
                for key in ["title", "lead", "main", "detail"]:
                    ensure(p[key].replace("\n", "") in text, "Slide content differs, page " + str(j))
                ensure(
                    p["notes"].replace("\n", "") in plain(f"ppt/notesSlides/notesSlide{j}.xml"),
                    "Notes differ",
                )
                pic = scene / "插图" / p["image"]
                if pic.is_file() and (scene / "插图").resolve() in pic.resolve().parents:
                    ensure(
                        z.read(f"ppt/media/image{j}.png") == pic.read_bytes(),
                        f"Slide image differs, page {j}",
                    )
        print(f"{len(plan)} slides, including speaker notes, matched the report plan.")
    print("Scope: consistency only. Native SW execution, physical tests and human review are separate.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("directory", type=Path)
    verify(ap.parse_args().directory)
