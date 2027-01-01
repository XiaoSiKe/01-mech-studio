"""Read-only CadQuery tessellation, with one indexed mesh per STEP solid."""

from pathlib import Path
import struct, sys

try:
    import cadquery as cq
    import numpy as np
except ImportError:
    raise SystemExit(
        "STEP 需要 CadQuery 2.x。用 --cad-python 指定现有环境，或在临时虚拟环境装 cadquery。"
    )


def main(path, target):
    part = cq.importers.importStep(str(path))
    solids = part.solids().vals() or part.vals()
    if not solids:
        raise ValueError("STEP 内没有能显示的实体或壳体")
    count = 0
    total = 0
    with target.open("wb") as out:
        out.write(b"SWC1")
        for s in solids:
            bb = s.BoundingBox()
            verts, tri = s.tessellate(max(0.0001, bb.DiagonalLength * 0.00035), 0.13)
            if not verts or not tri:
                continue
            pos = np.array([v.toTuple() for v in verts], dtype="<f4")
            idx = np.array(tri, dtype="<u4")
            if not np.isfinite(pos).all():
                raise ValueError("无效 STEP 坐标")
            out.write(struct.pack("<II", len(verts), len(tri)))
            out.write(pos.tobytes())
            out.write(idx.tobytes())
            count += 1
            total += len(tri)
    if not count:
        raise ValueError("STEP 曲面三角化为空")
    print(f"STEP · {count} 个实体或壳体，{total:,} 个三角形")


if __name__ == "__main__":
    main(*(Path(v) for v in sys.argv[1:]))
