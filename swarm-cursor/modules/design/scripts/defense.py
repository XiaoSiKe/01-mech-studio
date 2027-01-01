"""Offline fill of the supplied editable PowerPoint layouts. Standard Python only."""

import argparse, json, re, struct, uuid, zipfile
from pathlib import Path
from xml.sax.saxutils import escape
from xml.etree import ElementTree as ET

master = Path(__file__).resolve().parents[1] / "assets/defense.layout"
ns = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"


def fill(s, row):
    def paragraph(m):
        t = m[0]
        key = re.search(r"{{(\w+)}}", t)
        if key is None:
            return t
        return "".join(t.replace(key[0], escape(line)) for line in row[key[1]].split("\n"))

    s = re.sub(r"<a:p [^>]*>.*?</a:p>", paragraph, s)
    s = re.sub(r'(?<=a16:creationId id="){[^}]+}', lambda m: "{" + str(uuid.uuid4()).upper() + "}", s)
    return re.sub(r'(?<=p14:creationId val=")\d+', lambda m: str(uuid.uuid4().int % 2147483646 + 1), s)


def photo(s, raw):
    if not raw.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Expected PNG")
    w, h = struct.unpack(">II", raw[16:24])
    if not w or not h:
        raise ValueError("Empty PNG")

    def fit(m):
        a, b, x, y = map(int, m.groups())
        scale = min(x / w, y / h)
        return '<a:off x="%d" y="%d" /><a:ext cx="%d" cy="%d" />' % (
            a + (x - w * scale) / 2,
            b + (y - h * scale) / 2,
            w * scale,
            h * scale,
        )

    i = s.index("<p:pic>")
    return s[:i] + re.sub(
        r'<a:off x="(\d+)" y="(\d+)" /><a:ext cx="(\d+)" cy="(\d+)" />', fit, s[i:], count=1
    )


def compose(rows, directory, target, reuse=None):
    if not rows or not isinstance(rows, list):
        raise ValueError("Provide a nonempty slide list")
    with zipfile.ZipFile(master) as z:
        data = {k: z.read(k).decode() for k in z.namelist()}
    output = {k: v for k, v in data.items() if not k.startswith(("ppt/slides/", "ppt/notesSlides/"))}
    ids = rels = types = ""
    sources = {}
    if reuse:
        with zipfile.ZipFile(reuse) as z:
            for i in z.infolist():
                if re.fullmatch(r"ppt/media/image\d*\.png", i.filename) and i.file_size < 40000000:
                    sources[i.filename] = z.read(i)
    for i, r in enumerate(rows, 1):
        layout = {"cover": 1, "wide": 2, "close": 4}[r["type"]]
        for k in ["title", "lead", "main", "detail", "image", "notes"]:
            if not isinstance(r.get(k), str) or not r[k].strip():
                raise ValueError(f"Page {i}: missing {k}")
        r = dict(r, page=f"{i:02}")
        pic = directory / r["image"]
        if directory.resolve() not in pic.resolve().parents or pic.suffix.lower() != ".png":
            raise ValueError("Use a relative PNG inside --images")
        if reuse:
            key = f"ppt/media/image{i}.png"
            if i == 1 and key not in sources:
                key = "ppt/media/image.png"
            if key not in sources:
                raise ValueError(
                    f"第 {i} 页缺少对应图片，请检查页序和 --reuse，或使用 --images 指向新插图"
                )
            raw = sources[key]
        else:
            raw = pic.read_bytes()
        output[f"ppt/media/image{i}.png"] = raw
        output[f"ppt/slides/slide{i}.xml"] = photo(fill(data[f"ppt/slides/slide{layout}.xml"], r), raw)
        sr = data[f"ppt/slides/_rels/slide{layout}.xml.rels"]
        output[f"ppt/slides/_rels/slide{i}.xml.rels"] = re.sub(
            r"image\d*\.png", f"image{i}.png", sr
        ).replace(f"notesSlide{layout}.xml", f"notesSlide{i}.xml")
        output[f"ppt/notesSlides/notesSlide{i}.xml"] = fill(data["ppt/notesSlides/notesSlide1.xml"], r)
        output[f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels"] = data[
            "ppt/notesSlides/_rels/notesSlide1.xml.rels"
        ].replace("slide1.xml", f"slide{i}.xml")
        ids += f'<p:sldId id="{255 + i}" r:id="slide{i}" xmlns:r="{ns}" />'
        rels += f'<Relationship Type="{ns}/slide" Target="/ppt/slides/slide{i}.xml" Id="slide{i}" />'
        for kind in ["slide", "notesSlide"]:
            types += f'<Override PartName="/ppt/{kind}s/{kind}{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.{kind}+xml" />'
    for file, end, xml in [
        ("ppt/presentation.xml", "</p:sldIdLst>", ids),
        ("ppt/_rels/presentation.xml.rels", "</Relationships>", rels),
        ("[Content_Types].xml", "</Types>", types),
    ]:
        output[file] = data[file].replace(end, xml + end)
    output["docProps/app.xml"] = re.sub(
        "(?<=>)0(?=</ap:(?:Slides|Notes)>)", str(len(rows)), output["docProps/app.xml"]
    )
    for name, buf in output.items():
        if isinstance(buf, str):
            ET.fromstring(buf)
            if re.search(r"{{(?:title|lead|main|detail|page|notes)}}", buf):
                raise ValueError("Missing text " + name)
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED) as z:
        for name, buf in output.items():
            z.writestr(name, buf)
    print("Editable slides:", len(rows), target)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("plan", type=Path)
    ap.add_argument("output", type=Path)
    p = ap.add_mutually_exclusive_group()
    p.add_argument("--images", type=Path)
    p.add_argument("--reuse", type=Path, help="Unchanged image order from a previous deck built here")
    args = ap.parse_args()
    compose(
        json.loads(args.plan.read_text(encoding="utf-8-sig")),
        args.images or args.plan.parent,
        args.output,
        args.reuse,
    )
