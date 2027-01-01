#!/usr/bin/env python3
"""Assemble opt-in releases from tracked source, a new offline gallery and a verified RT08 build."""

from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import hashlib
import json
import subprocess
import sys
import zipfile

sys.dont_write_bytecode = True
from showcase import REPO, SKILL, build
from skill_check import verify_zip

sys.path.insert(0, str(SKILL / "modules/design/scripts"))
from tiller import design


def canonical_tiller():
    return json.loads(json.dumps(design().data, ensure_ascii=False))


def archive(target, namespace, files):
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED, compresslevel=8) as z:
        for relative, path in sorted(files):
            if (
                path.is_symlink()
                or not path.is_file()
                or relative.startswith("/")
                or ".." in Path(relative).parts
            ):
                raise ValueError(f"Not a local file: {relative}")
            if path.suffix.lower() in {".wav", ".mp3", ".mov", ".mp4", ".local", ".env", ".pem", ".pyc"}:
                raise ValueError(f"Unexpected private or generated file: {relative}")
            content = path.read_bytes()
            if any(
                fragment in content
                for fragment in [b"/Users/", b"/private/var/folders/", b"file:///", b"\\Users\\"]
            ):
                raise ValueError(f"Check local references in {relative}")
            z.writestr((namespace + "/" if namespace else "") + relative, content)
    with zipfile.ZipFile(target) as z:
        if z.testzip() or len({q.casefold() for q in z.namelist()}) != len(z.namelist()):
            raise ValueError("Archive verification failed")
    print(target.name, len(files), "files", target.stat().st_size, "bytes")


def source_files():
    raw = subprocess.check_output(["git", "ls-files", "-z", "--", "swarm-cursor"], cwd=REPO)
    result = []
    for item in raw.decode("utf8").split("\0"):
        if item:
            p = REPO / item
            result.append((p.relative_to(SKILL).as_posix(), p))
    if not {"SKILL.md", "scripts/studio.py", "assets/three-LICENSE", "agents/openai.yaml"} <= {
        p for p, _ in result
    }:
        raise ValueError("Run from a git checkout with a tracked skill")
    return result


def sample_files(folder):
    d = json.loads((folder / "02 设计资料/assembly.json").read_text(encoding="utf8"))
    if d != canonical_tiller():
        raise ValueError("The public example must use the unmodified RT08 teaching parameters")
    subprocess.run([sys.executable, "-B", SKILL / "scripts/studio.py", "check", folder], check=True)
    groups = {
        "02 设计资料": [
            "assembly.json",
            "BOM.csv",
            "校核判据.csv",
            "实例坐标.csv",
            "项目评审.md",
            "设计与计算说明.md",
        ],
        "03 SolidWorks": ["RT08.bas", "原生建模与复核.md"],
        "04 CAD": [
            "RT08.step",
            "inspection.json",
            "profiles.dxf",
            "初版干涉记录.json",
            "总装三视图.svg",
        ],
        "05 Blender": [
            "RT08.blend",
            *[
                "插图/" + k + ".png"
                for k in [
                    "assembly",
                    "blades",
                    "brace",
                    "clearance",
                    "exploded",
                    "front",
                    "power",
                    "pulley",
                ]
            ],
        ],
        "06 导师汇报": ["开题与中期记录.md", "汇报.json", "汇报.pptx", "讲稿与答辩提问.md"],
        "08 机械推演": [
            "几何对照.csv",
            "刀尖回转轨迹.csv",
            "推演依据.json",
            "装配与原理推演.html",
            "镜头锚点.csv",
        ],
    }
    if (folder / "06 导师汇报/汇报投影备份.pdf").is_file():
        groups["06 导师汇报"].append("汇报投影备份.pdf")
    names = ["01 结构演示.html"] + [
        group + "/" + file for group, files in groups.items() for file in files
    ]
    return [(q, folder / q) for q in names]


def blender_files(folder):
    from coupling import design as coupling

    data = json.loads((folder / "assembly.json").read_text(encoding="utf8"))
    report = json.loads((folder / "inspection.json").read_text(encoding="utf8"))
    if (
        data != json.loads(json.dumps(coupling().data))
        or not report.get("verified")
        or report["part_ids"] != sorted(p["id"] for p in data["parts"])
    ):
        raise ValueError("Only the verified, default FC01 model can be distributed")
    return [
        (name, folder / name)
        for name in [
            "FC01.blend",
            "assembly.glb",
            "assembly.png",
            "exploded.png",
            "assembly.json",
            "inspection.json",
        ]
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--rt08", type=Path, help="New public --example tiller --full build, without personal work"
    )
    parser.add_argument("--fc01", type=Path, help="Output of blender.py model --example coupling")
    args = parser.parse_args()
    dest = args.output.resolve()
    dest.mkdir(parents=True, exist_ok=False)
    sources = source_files()
    archive(dest / "swarm-cursor.zip", "swarm-cursor", sources)
    doubao = dest / "01-mech-doubao.zip"
    archive(doubao, "", sources)
    print("Doubao", verify_zip(doubao))
    if args.fc01:
        archive(dest / "FC01-blender.zip", "FC01", blender_files(args.fc01))
    with TemporaryDirectory() as td:
        site = Path(td) / "gallery"
        build(site)
        archive(
            dest / "01-mech-studio-offline.zip",
            "01-mech-studio",
            [(p.relative_to(site).as_posix(), p) for p in site.rglob("*") if p.is_file()],
        )
    if args.rt08:
        archive(dest / "RT08-project.zip", "RT08", sample_files(args.rt08.resolve()))
    with (dest / "SHA256SUMS").open("x", encoding="utf8") as fp:
        for p in sorted(dest.glob("*.zip")):
            fp.write(hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name + "\n")


if __name__ == "__main__":
    main()
