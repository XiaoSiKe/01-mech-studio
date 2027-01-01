"""Build a stand-alone, network-free viewer. Only Python standard library needed."""

from pathlib import Path
import json, argparse
from mechanism import read

assets = Path(__file__).resolve().parent.parent / "assets"


def html(d):
    shared = assets.parents[2] / "assets"
    get = lambda p: ((shared / p) if p.startswith("three-") else (assets / p)).read_text(
        encoding="utf-8"
    )
    txt = get("viewer.html")
    for marker, name in [
        ("__LICENSE__", "three-LICENSE"),
        ("__THREE__", "three-r174.min.js"),
        ("__APP__", "viewer.js"),
    ]:
        txt = txt.replace(marker, get(name).replace("</script", r"<\/script"))
    return txt.replace(
        "__PROJECT__",
        json.dumps(d, ensure_ascii=False, separators=(",", ":"))
        .replace("<", r"\u003c")
        .replace(">", r"\u003e")
        .replace("&", r"\u0026"),
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("out")
    a = ap.parse_args()
    result = html(read(a.json))
    with open(a.out, "x", encoding="utf-8") as f:
        f.write(result)
