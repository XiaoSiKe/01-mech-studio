"""Optional CadQuery backend. Exact static pair tests, STEP readback, DXF profiles."""

from pathlib import Path
import argparse, json, math, sys, itertools, collections
from mechanism import read


def solid(p):
    import cadquery as cq

    z = -p["h"] / 2

    def wire(o):
        if isinstance(o, (float, int)):
            return cq.Wire.makeCircle(o, (0, 0, z), (0, 0, 1))
        return cq.Wire.makePolygon([(x, y, z) for x, y in o], close=True)

    holes = [cq.Wire.makeCircle(r, (x, y, z), (0, 0, 1)) for x, y, r in p["holes"]]
    if p["void"]:
        holes.append(wire(p["void"]))
    body = cq.Solid.extrudeLinear(wire(p["outer"]), holes, (0, 0, p["h"]))
    if not body.isValid() or body.Volume() <= 0:
        raise ValueError("Invalid solid " + p["id"])
    return body


def build(d):
    import cadquery as cq

    asm = cq.Assembly(name=d["code"])
    solids = {}
    positioned = []
    for p in d["parts"]:
        key = p["key"]
        if key not in solids:
            solids[key] = solid(p)
        body = solids[key]
        loc = cq.Plane(origin=p["p"], xDir=p["basis"][0], normal=p["basis"][2]).location
        color = [int(p["color"][i : i + 2], 16) / 255 for i in [1, 3, 5]]
        asm.add(body, loc=loc, color=cq.Color(*color), name=p["id"])
        q = body.moved(loc)
        positioned.append((p["id"], q, q.BoundingBox()))
    return asm, solids, positioned


def scan(rows):
    candidates = 0
    hits = []
    unchecked = []
    for (na, a, ba), (nb, b, bb) in itertools.combinations(rows, 2):
        if any(
            min(getattr(ba, k + "max"), getattr(bb, k + "max"))
            - max(getattr(ba, k + "min"), getattr(bb, k + "min"))
            <= 1e-6
            for k in "xyz"
        ):
            continue
        candidates += 1
        try:
            cut = a.intersect(b)
            if not cut.isValid():
                raise ValueError("invalid common")
            v = sum(abs(s.Volume()) for s in cut.Solids())
            if v > 1e-4:
                hits.append([na, nb, round(v, 5)])
        except Exception as e:
            unchecked.append([na, nb, str(e)[:100]])
    return {
        "pairs_total": len(rows) * (len(rows) - 1) // 2,
        "candidates": candidates,
        "intersections_mm3": hits,
        "unchecked": unchecked,
        "method": "Static initial pose. AABB overlap > 1e-6 mm, then OCCT common volume > 1e-4 mm^3. Contact, tolerance stacks and motion not evaluated.",
    }


def profiles(d, path):
    import ezdxf
    from ezdxf import units

    doc = ezdxf.new("R2010", setup=True)
    doc.units = units.MM
    for name, col in [("PROFILE", 7), ("HOLE", 3), ("ID", 5)]:
        doc.layers.new(name, dxfattribs={"color": col})
    ms = doc.modelspace()
    x = y = 0
    rowh = 0
    parts = {p["key"]: p for p in d["parts"]}
    counts = collections.Counter(p["key"] for p in d["parts"])
    for i, (k, p) in enumerate(sorted(parts.items())):
        o = p["outer"]
        pts = [(-o, -o), (o, o)] if type(o) in (int, float) else o
        X, Y = zip(*pts)
        w = max(320, max(X) - min(X))
        h = max(Y) - min(Y)
        if x and w + x > 4100:
            x = 0
            y -= rowh + 140
            rowh = 0
        rowh = max(rowh, h)
        a = x - min(X)
        b = y - max(Y)

        def trace(pts, layer):
            ms.add_lwpolyline([(a + u, b + v) for u, v in pts], close=True, dxfattribs={"layer": layer})

        if isinstance(o, list):
            trace(o, "PROFILE")
        else:
            ms.add_circle((a, b), o, dxfattribs={"layer": "PROFILE"})
        if p["void"]:
            trace(p["void"], "HOLE")
        for u, v, r in p["holes"]:
            ms.add_circle((a + u, b + v), r, dxfattribs={"layer": "HOLE"})
        ms.add_text(
            f"{k}   T={p['h']:g} mm   x{counts[k]}", dxfattribs={"height": 16, "layer": "ID"}
        ).set_placement((x, y + 35))
        x += w + 140
    doc.set_modelspace_vport(height=abs(y) + rowh + 270, center=(1910, (y - rowh) / 2))
    doc.saveas(path)
    check = ezdxf.readfile(path).audit()
    if check.has_errors:
        raise ValueError("DXF audit failed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json")
    ap.add_argument("folder")
    ap.add_argument("--scan", action="store_true")
    ap.add_argument("--profiles", action="store_true")
    args = ap.parse_args()
    d = read(args.json)
    root = Path(args.folder)
    root.mkdir(parents=True, exist_ok=False)
    import cadquery as cq

    asm, solids, rows = build(d)
    path = root / (d["code"] + ".step")
    asm.export(str(path))
    reopened = cq.importers.importStep(str(path)).solids().vals()
    truth = sum(q.Volume() for _, q, _ in rows)
    measured = sum(q.Volume() for q in reopened)
    report = dict(
        code=d["code"],
        rev=d["rev"],
        n_parts=len(rows),
        n_definitions=len(solids),
        n_step=len(reopened),
        invalid_step=sum(not q.isValid() for q in reopened),
        volume_mm3=round(truth, 4),
        readback_mm3=round(measured, 4),
    )
    report["step_ok"] = (
        len(reopened) == len(rows)
        and not report["invalid_step"]
        and math.isclose(truth, measured, rel_tol=1e-6)
    )
    if args.profiles:
        profiles(d, root / "profiles.dxf")
        report["profiles"] = "Local XY, mm, initial profiles only. Not production drawings."
    if args.scan:
        report["scan"] = scan(rows)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    (root / "inspection.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    if not report["step_ok"] or (
        args.scan and (report["scan"]["intersections_mm3"] or report["scan"]["unchecked"])
    ):
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
