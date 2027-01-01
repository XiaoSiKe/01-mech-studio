"""One command from an assembly description to a new project. Python 3.9+."""

import argparse, collections, csv, json, shutil, subprocess, sys
from pathlib import Path
from mechanism import read, passed
from preview import html
from solidworks import module

here = Path(__file__).resolve().parent


def csv_write(path, rows):
    def safe(x):
        return (
            "'" + x
            if isinstance(x, str)
            and x not in (">=", "<=")
            and x.lstrip().startswith(("=", "+", "-", "@"))
            else x
        )

    with path.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([safe(t) for t in row] for row in rows)


def summaries(d, out):
    code = d["code"]
    folder = out / "02 设计资料"
    folder.mkdir()
    (folder / "assembly.json").write_text(
        json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    counts = collections.Counter(p["key"] for p in d["parts"])
    specs = {p["key"]: p for p in d["parts"]}
    bom = [["图号", "名称", "模型实例数", "厚度 mm", "局部截面", "圆孔数", "颜色", "用途"]]
    for k, p in sorted(specs.items()):
        o = p["outer"]
        shape = "直径 %g mm" % (o * 2) if not isinstance(o, list) else f"{len(o)} 顶点轮廓"
        bom.append(
            [
                k,
                p["label"],
                counts[k],
                p["h"],
                shape,
                len(p["holes"]),
                p["color"],
                "概念模型计数，采购数量待核",
            ]
        )
    csv_write(folder / "BOM.csv", bom)
    csv_write(
        folder / "实例坐标.csv",
        [["实例", "图号", "分组", "驱动", "X mm", "Y mm", "Z mm", "局部 X 轴", "局部 Y 轴", "局部 Z 轴"]]
        + [
            [p["id"], p["key"], d["groups"][p["group"]]["name"], p["drive"], *p["p"], *p["basis"]]
            for p in d["parts"]
        ],
    )
    csv_write(
        folder / "校核判据.csv",
        [["项目", "计算值", "单位", "条件", "界限", "结果", "口径"]]
        + [
            [
                c["name"],
                c["value"],
                c["unit"],
                c["rule"],
                c["limit"],
                "满足" if passed(c) else "未满足",
                c["desc"],
            ]
            for c in d["checks"]
        ],
    )
    md = [
        f"# {d['title']}设计说明",
        f"{code}　修订 {d['rev']}　长度单位 mm",
        d.get("overview", ""),
        "## 设计输入",
    ]
    md.extend(f"- {k}　{v}" for k, v in d["facts"])
    md.extend(
        [
            "## 结构与工作原理",
            f"模型含 {len(d['groups'])} 组、{len(specs)} 种定义和 {len(d['parts'])} 个实体实例。显示用等效件计入实例数。",
        ]
    )
    for g in d["groups"].values():
        md.append(f"**{g['name']}**　{g['desc']}")
    md.append("## 计算依据")
    for name, detail in d["calc"]:
        md.extend(["### " + name, detail])
    if not d["calc"]:
        md.append("尚无可复算的工程计算。")
    md.append("## 判据与结果")
    if not d["checks"]:
        md.append("尚未给出可比较的判据。")
    for c in d["checks"]:
        md.append(
            f"**{c['name']}**　{c['value']} {c['unit']}，判据 {c['rule']} {c['limit']} {c['unit']}，{'满足' if passed(c) else '未满足'}。{c['desc']}"
        )
    md.append("## 待验证边界")
    md.extend("- " + s for s in d["limits"])
    md.append("## 依据与来源")
    md.extend("- " + s for s in d["sources"])
    (folder / "设计与计算说明.md").write_text("\n\n".join(md) + "\n", encoding="utf-8")
    sw = out / "03 SolidWorks"
    sw.mkdir()
    (sw / (code + ".bas")).write_bytes(module(d))
    shutil.copyfile(here.parent / "references/solidworks.md", sw / "原生建模与复核.md")
    return folder / "assembly.json"


def run():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("out", help="New output directory. Never overwritten.")
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="Validated assembly.json")
    source.add_argument("--demo", action="store_true", help="Use teaching tiller")
    ap.add_argument(
        "--cad",
        action="store_true",
        help="Requires CadQuery and ezdxf. STEP readback + static overlap check.",
    )
    ap.add_argument("--blender", metavar="EXECUTABLE", help="Blender binary, 5.x recommended")
    ap.add_argument("--stills", action="store_true", help="Render separate PNG views via Blender")
    ap.add_argument("--report", type=Path, help="Reviewed slide plan JSON. Requires --stills.")
    args = ap.parse_args()
    if args.report and not args.stills:
        ap.error("--report requires --stills")
    if args.stills and not args.blender:
        ap.error("--stills requires --blender")
    if args.demo:
        from tiller import design
        from mechanism import validate

        d = design().data
        validate(d)
    else:
        d = read(args.input)
    out = Path(args.out).resolve()
    out.mkdir(exist_ok=False, parents=True)
    (out / "01 结构演示.html").write_text(html(d), encoding="utf-8")
    print("HTML ready", flush=True)
    src = summaries(d, out)
    failures = []

    def execute(name, cmd):
        try:
            subprocess.run([str(x) for x in cmd], check=True)
        except (OSError, subprocess.CalledProcessError) as e:
            print(name, e, file=sys.stderr)
            failures.append(name)
            return False
        return True

    if args.cad:
        good = execute(
            "CAD", [sys.executable, here / "cad.py", src, out / "04 CAD", "--scan", "--profiles"]
        )
        if good:
            cad = out / "04 CAD"
            execute(
                "drawing",
                [
                    sys.executable,
                    here / "drawing.py",
                    src,
                    cad / (d["code"] + ".step"),
                    cad / "总装三视图.svg",
                ],
            )
    if args.blender:
        blend = out / "05 Blender" / (d["code"] + ".blend")
        good = execute(
            "Blender",
            [
                args.blender,
                "--background",
                "--factory-startup",
                "--disable-autoexec",
                "--python-exit-code",
                "1",
                "--python",
                here / "blender_build.py",
                "--",
                src,
                blend,
            ],
        )
        if good and args.stills:
            ready = execute(
                "stills",
                [
                    args.blender,
                    "--background",
                    "--factory-startup",
                    "--disable-autoexec",
                    blend,
                    "--python-exit-code",
                    "1",
                    "--python",
                    here / "stills.py",
                    "--",
                    blend.parent / "插图",
                ],
            )
            if args.report and ready:
                folder = out / "06 导师汇报"
                folder.mkdir()
                shutil.copyfile(args.report, folder / "汇报.json")
                execute(
                    "report",
                    [
                        sys.executable,
                        here / "defense.py",
                        folder / "汇报.json",
                        folder / "汇报.pptx",
                        "--images",
                        blend.parent / "插图",
                    ],
                )
    if any(not passed(c) for c in d["checks"]):
        failures.append("criteria")
    if failures:
        raise SystemExit("Review partial results: " + ", ".join(failures))
    print("Generated", out)


if __name__ == "__main__":
    run()
