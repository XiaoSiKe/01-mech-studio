"""Generate reviewable SOLIDWORKS VBA source. No COM calls on the build host."""

from pathlib import Path
import itertools, argparse
from mechanism import read


def num(x):
    return (f"{x:.12f}".rstrip("0").rstrip(".") if abs(x) > 5e-13 else "0") + "#"


def join(L):
    return ", ".join(map(num, L))


def module(d):
    parts = d["parts"]
    models = {p["key"]: p for p in parts}
    text = (Path(__file__).resolve().parent.parent / "assets/solidworks.bas").read_text(encoding="ascii")
    text = text.replace("@CODE@", d["code"]).replace("@COUNT@", str(len(parts)))
    make = []
    place = []

    def loop(pts):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            make.append("Seg " + join(a + b))

    for k, p in models.items():
        make.append(f'StartPart "{k}"')
        if isinstance(p["outer"], (int, float)):
            make.append("Circ 0#, 0#, " + num(p["outer"]))
        else:
            loop(p["outer"])
        for c in p["holes"]:
            make.append("Circ " + join(c))
        if p["void"]:
            loop(p["void"])
        rgb = [int(p["color"][i : i + 2], 16) / 255 for i in [1, 3, 5]]
        make.append(f'EndPart "{k}", ' + join([p["h"], *rgb]))
    for p in parts:
        transform = [*itertools.chain.from_iterable(p["basis"]), *(x * 0.001 for x in p["p"])]
        place.append('LocatePart "' + p["key"] + '", "' + p["id"] + '", Array(' + join(transform) + ")")
    # Split large lists so each generated procedure stays below VBA's bytecode limit.
    for label, cmds in [("MAKE", make), ("PLACE", place)]:
        calls = []
        for j in range(0, len(cmds), 65):
            sub = f"{label}_batch{j // 65 + 1}"
            calls.append("    " + sub)
            text += "\nPrivate Sub " + sub + "()\n    " + "\n    ".join(cmds[j : j + 65]) + "\nEnd Sub\n"
        text = text.replace("@" + label + "@", "\n".join(calls))
    if max(map(len, text.splitlines())) > 1000:
        raise ValueError("VBA statement too long")
    return text.replace("\n", "\r\n").encode("ascii")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("output")
    args = ap.parse_args()
    with open(args.output, "xb") as f:
        f.write(module(read(args.json)))
