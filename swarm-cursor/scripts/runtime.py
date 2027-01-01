"""Shared discovery for the workshop CLI. No downloads or system changes."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.2.1"


def binary(*candidates):
    for value in candidates:
        if not value:
            continue
        resolved = shutil.which(str(value))
        if resolved:
            return resolved
    return None


def chrome(explicit=None):
    if explicit:
        return binary(explicit)
    return binary(
        os.getenv("CHROME_PATH"),
        "google-chrome",
        "chromium",
        "chrome",
        "chromium-browser",
        "msedge",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        Path(os.environ.get("LOCALAPPDATA", "~")) / "Google/Chrome/Application/chrome.exe",
    )


def blender(explicit=None):
    if explicit:
        return binary(explicit)
    windows = Path(os.environ.get("PROGRAMFILES", "C:/Program Files")) / "Blender Foundation"
    return binary(
        os.getenv("BLENDER_PATH"),
        "blender",
        "/Applications/Blender.app/Contents/MacOS/Blender",
        *sorted(windows.glob("Blender */blender.exe"), reverse=True),
    )


def supports(executable, *packages):
    if not executable:
        return False
    probe = (
        "import importlib.util, sys; "
        "sys.exit(0 if all(importlib.util.find_spec(k) for k in sys.argv[1:]) else 1)"
    )
    try:
        return (
            subprocess.run(
                [str(executable), "-B", "-c", probe, *packages], capture_output=True, timeout=12
            ).returncode
            == 0
        )
    except (OSError, subprocess.TimeoutExpired):
        return False


def cad_python(explicit=None, drawings=True):
    requested = explicit or os.getenv("CAD_PYTHON")
    required = ("cadquery", "ezdxf") if drawings else ("cadquery",)
    if requested:
        return str(requested) if supports(requested, *required) else None
    suffix = "Scripts/python.exe" if os.name == "nt" else "bin/python"
    candidates = [sys.executable]
    for folder in [Path.cwd(), ROOT, ROOT.parent, ROOT.parent.parent]:
        opt = folder / ".venv" / suffix
        if opt.is_file():
            candidates.append(str(opt))
    return next((v for v in dict.fromkeys(candidates) if supports(v, *required)), None)


def brand_files(folder=None, tail=True):
    """Only read resources from an explicitly configured directory, never bundle them."""
    value = folder or os.getenv("MECH_STUDIO_BRAND")
    profile = ROOT / "brand.local"
    if not value and profile.is_file():
        value = profile.read_text(encoding="utf8").strip()
    if not value:
        return None, None
    root = Path(value).expanduser().absolute()
    logo, outro = root / "logo.png", root / "outro.png"
    if not logo.is_file():
        matches = list(root.glob("*-独立Logo.png"))
        if len(matches) == 1:
            logo = matches[0]
            outro = root / (logo.name[: -len("独立Logo.png")] + "片尾.png")
    if not logo.is_file() or (tail and not outro.is_file()):
        raise ValueError("署名目录缺少 logo.png 或 outro.png，请检查 --brand-dir。")
    return logo, outro if tail else None


def doctor(cad=None, blend=None, as_json=False):
    render = shutil.which("视频渲染") or sys.executable
    records = {}

    def note(name, found, hint):
        records[name] = {"available": bool(found), "detail": str(found) if found else hint}

    note("HTML", sys.version.split()[0] if sys.version_info >= (3, 9) else None, "Python 3.9+")
    note("WebGL", chrome(), "Chrome 或 Chromium，页面还需要 WebGL 2")
    note("FFmpeg", binary("ffmpeg"), "将 ffmpeg 加入 PATH")
    note("CAD", cad_python(cad), "CadQuery 和 ezdxf，可传 --cad-python")
    note("Blender", blender(blend), "可传 --blender 或设置 BLENDER_PATH")
    note(
        "音效与旁白",
        render if supports(render, "numpy", "scipy") else None,
        "在渲染环境安装 numpy scipy",
    )
    note(
        "录屏叠加",
        render if supports(render, "numpy", "cv2") else None,
        "在渲染环境安装 numpy opencv-python-headless",
    )
    if as_json:
        print(json.dumps(records, ensure_ascii=False, indent=2))
    else:
        print("零一机械工坊  v" + VERSION + "   ·   环境检测")
        for name, info in records.items():
            print("✓" if info["available"] else "○", name, "  ", info["detail"])
        print("只生成交互 HTML 仅需 Python 标准库。其余项目按导出格式选用。")
