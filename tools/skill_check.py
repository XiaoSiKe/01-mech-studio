"""Offline validation of the independent skill ZIP. Never extracts or runs a submitted file."""

from pathlib import Path, PurePosixPath
from urllib.parse import unquote
import argparse, hashlib, json, posixpath, re, struct, unicodedata, zipfile


def metadata(text):
    # This project's frontmatter uses plain scalar fields plus quoted metadata.
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise ValueError("Missing skill metadata")
    d = {}
    for line in text[4:].split("\n---\n", 1)[0].splitlines():
        key, sep, value = line.strip().partition(":")
        if not sep:
            raise ValueError("Expected a frontmatter field")
        name = ("metadata." if line.startswith("  ") else "") + key
        if name in d:
            raise ValueError("Duplicate metadata: " + name)
        value = value.strip()
        d[name] = json.loads(value) if value.startswith('"') else value
    return d


def verify_zip(path):
    def need(ok, what):
        if not ok:
            raise ValueError(what)

    need(path.stat().st_size <= 16000000, "Archive too large")
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        size = sum(e.file_size for e in entries)
        need(
            len(entries) <= 1024 and size <= 16000000 and all(e.file_size <= 2000000 for e in entries),
            "Package limits",
        )
        root = "swarm-cursor/"
        need(all(f.startswith(root) for f in z.namelist()), "All files must be inside swarm-cursor/")
        names = [f[len(root):] for f in z.namelist()]

        def read(relative):
            return z.read(root + relative)
        need(
            len(names) == len(set(unicodedata.normalize("NFC", f).casefold() for f in names)),
            "Ambiguous path",
        )
        for item in entries:
            f = item.filename
            need(
                not f.startswith("/")
                and ":" not in f
                and "\\" not in f
                and not any(p in ("", "..", ".") for p in f.split("/")),
                "Invalid path: " + f,
            )
            need(((item.external_attr >> 16) & 0o170000) != 0o120000, "Link not allowed")
        need(
            [f for f in names if PurePosixPath(f).name.casefold() == "skill.md"] == ["SKILL.md"],
            "Expected exactly one swarm-cursor/SKILL.md",
        )
        need(z.testzip() is None, "ZIP CRC failed")
        data = metadata(read("SKILL.md").decode())
        name = data["name"]
        need(name + "/" == root, "Directory and skill id differ")
        need(1 <= len(name) <= 64 and re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", name), "Invalid id")
        for f, limit in [
            ("description", 300),
            ("metadata.display_name", 128),
            ("metadata.display_description", 300),
            ("metadata.version", 64),
        ]:
            need(isinstance(data[f], str) and 0 < len(data[f].strip()) <= limit, "Invalid " + f)
        icon = data["metadata.icon"]
        need(icon.startswith("./") and icon[2:] in names, "Missing icon")
        png = read(icon[2:])
        need(
            len(png) <= 500000
            and png.startswith(b"\x89PNG\r\n\x1a\n")
            and struct.unpack(">II", png[16:24]) == (512, 512),
            "Invalid icon",
        )
        prefix = "references/blender/"
        manifest = json.loads(read(prefix + "manifest.json"))
        need("MIT License" in read(prefix + "LICENSE").decode(), "Missing upstream copyright notice")
        need(
            sum(k.endswith("/guide.md") for k in manifest["documents"]) == manifest["guides"] == 95,
            "Playbook count",
        )
        need(
            len(manifest["documents"]) - manifest["guides"] == manifest["references"] == 176,
            "Reference count",
        )
        for rel, digest in manifest["documents"].items():
            need(
                hashlib.sha256(read(prefix + rel)).hexdigest() == digest,
                "Bundled content differs: " + rel,
            )
        for f in names:
            if not f.endswith(".md"):
                continue
            for target in re.findall(r"\]\(([^)]+)\)", read(f).decode()):
                if target.startswith(("https://", "http://", "#", "mailto:")):
                    continue
                link = posixpath.normpath(
                    posixpath.join(posixpath.dirname(f), unquote(target.split("#")[0]))
                )
                need(link in names, f + " missing " + link)
        return dict(
            id=name,
            version=data["metadata.version"],
            entries=len(entries),
            bytes_unpacked=size,
            largest=max(e.file_size for e in entries),
            guides=manifest["guides"],
            references=manifest["references"],
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip", type=Path)
    print(json.dumps(verify_zip(p.parse_args().zip), ensure_ascii=False, indent=2))
