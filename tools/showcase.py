#!/usr/bin/env python3
"""Build a self-contained gallery with the same scripts the installed skill uses."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[1]
SKILL = REPO / "swarm-cursor"
sys.path.insert(0, str(SKILL / "scripts"))
from runtime import VERSION

RELEASE = "https://github.com/XiaoSiKe/01-mech-studio/releases/latest/download/"
REMOTE = [
    ["Blender · 六孔联轴器源工程", "ZIP", RELEASE + "FC01-blender.zip"],
    ["旋耕机 · 设计与答辩资料", "ZIP", RELEASE + "RT08-project.zip"],
    ["完整离线展台", "ZIP", RELEASE + "01-mech-studio-offline.zip"],
    ["源代码与使用指南", "GitHub", "https://github.com/XiaoSiKe/01-mech-studio"],
]
LOCAL = [
    ["可编辑汇报与演讲备注", "PPTX", "06 导师汇报/汇报.pptx"],
    ["投影备用版", "PDF", "06 导师汇报/汇报投影备份.pdf"],
    ["整机装配模型", "STEP", "04 CAD/RT08.step"],
    ["A3 总装三视图", "SVG", "04 CAD/总装三视图.svg"],
    ["分解与运行动画", "BLEND", "05 Blender/RT08.blend"],
    ["设计计算与验证边界", "MD", "02 设计资料/项目评审.md"],
    ["刀尖与罩板的间隙对照", "CSV", "08 机械推演/几何对照.csv"],
    ["逐页讲稿与答辩追问", "MD", "06 导师汇报/讲稿与答辩提问.md"],
]


def index(base="", sample=None):
    links = REMOTE if not sample else [[title, fmt, sample + "/" + file] for title, fmt, file in LOCAL]
    src = Path(__file__).with_name("showcase.html").read_text(encoding="utf8")
    return (
        src.replace("@BASE@", base)
        .replace("@VERSION@", VERSION)
        .replace("@FILES@", json.dumps(links, ensure_ascii=False))
    )


def build(folder):
    folder.mkdir(exist_ok=False, parents=True)

    def run(file, *args):
        subprocess.run([sys.executable, "-B", str(SKILL / file), *(str(a) for a in args)], check=True)

    (folder / "index.html").write_text(index(), encoding="utf8")
    media = folder / "media"
    media.mkdir()
    for file in sorted((REPO / "gallery").glob("*.webp")):
        if file.name != "assembly.webp":
            shutil.copyfile(file, media / file.name)
    with TemporaryDirectory(prefix="mech-exhibits-") as tmp:
        for name in ["reducer", "tiller", "slide", "coupling"]:
            args = ["demo"]
            if name != "reducer":
                data = Path(tmp) / (name + ".json")
                run("modules/design/scripts/" + name + ".py", data)
                run("modules/design/scripts/preview.py", data, folder / (name + "-parts.html"))
                args = ["project", "--source", data, "--seconds", 36 if name == "tiller" else 24]
            run(
                "scripts/swarm_cursor.py",
                *args,
                "--no-brand",
                "--width",
                1440,
                "--html",
                folder / (name + ".html"),
            )
    print("Gallery:", folder)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path, help="New output directory")
    build(p.parse_args().output.absolute())
