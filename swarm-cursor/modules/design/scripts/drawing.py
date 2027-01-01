"""Produce an A3 orthographic review sheet from actual STEP solids. No manufacturing tolerances implied."""

from xml.sax.saxutils import escape
import argparse
import cadquery as cq
from OCP.gp import gp_Ax2, gp_Pnt, gp_Dir
from OCP.BRepLib import BRepLib
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from mechanism import read


def visible(model, normal, horizontal):
    h = HLRBRep_Algo()
    h.Add(model.wrapped)
    h.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(), gp_Dir(*normal), gp_Dir(*horizontal))))
    h.Update()
    h.Hide()
    projections = HLRBRep_HLRToShape(h)
    paths = []
    for layer in (
        projections.VCompound(),
        projections.OutLineVCompound(),
        projections.Rg1LineVCompound(),
    ):
        if layer.IsNull():
            continue
        BRepLib.BuildCurves3d_s(layer, 1e-6)
        for edge in cq.Shape.cast(layer).Edges():
            if edge.Length() < 1e-5:
                continue
            pts = (
                edge.sample(0.12)[0]
                if edge.geomType() != "LINE"
                else (edge.startPoint(), edge.endPoint())
            )
            if edge.IsClosed():
                pts = [*pts, pts[0]]
            paths.append("M" + " L".join(f"{p.x:.4f},{p.y:.4f}" for p in pts))
    if not paths:
        raise ValueError("Missing projected edges")
    return " ".join(paths)


def sheet(model, d):
    b = model.BoundingBox()
    w, l, h = b.xlen, b.ylen, b.zlen
    want = max(w / 200, l / 123, h / 92, (l + h) / 211)
    factor = min(
        f * 10**p for p in range(-4, 7) for f in [1, 1.25, 1.5, 2, 2.5, 4, 5, 7.5] if f * 10**p >= want
    )
    k = 1 / factor
    X = 136
    Y = 87
    U = 330
    V = 210
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="297mm" viewBox="0 0 420 297">',
        '<style>text{font-family:Arial,"PingFang SC","Microsoft YaHei",sans-serif;fill:#132934}path,line,rect{fill:none;stroke:#132934;stroke-width:.25} .dim{stroke:#08765b;stroke-width:.2} .val{fill:#08765b}</style>',
        '<rect x="9" y="8" width="402" height="281" style="stroke-width:.5"/>',
    ]

    def txt(x, y, t, size=3.7, anchor="start", extra=""):
        svg.append(
            f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" {extra}>{escape(str(t))}</text>'
        )

    def line(a, b, c, d, style=""):
        svg.append(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" class="{style}"/>')

    def render(origin, normal, horizontal, cx, cy):
        x, y = origin
        geom = visible(model, normal, horizontal)
        svg.append(
            f'<path style="stroke-width:{0.245 / k}" transform="translate({x} {y}) scale({k} {-k}) translate({-cx} {-cy})" d="{geom}"/>'
        )

    cx = (b.xmin + b.xmax) / 2
    cy = (b.ymin + b.ymax) / 2
    cz = (b.zmin + b.zmax) / 2
    render((X, Y), (0, -1, 0), (1, 0, 0), cx, cz)
    render((U, Y), (-1, 0, 0), (0, -1, 0), -cy, cz)
    render((X, V), (0, 0, 1), (1, 0, 0), cx, cy)

    def span(x, extent, y):
        a, b = x - extent * k / 2, x + extent * k / 2
        line(a, y, b, y, "dim")
        for pos in (a, b):
            line(pos, y - 2, pos, Y - h * k / 2 - 1, "dim")
            line(pos - 1, y + 1, pos + 1, y - 1, "dim")
        txt(x, y - 2, f"{extent:.1f}", 3.8, "middle", 'class="val"')

    span(X, w, 31)
    span(U, l, 31)
    top = Y - h * k / 2
    bot = Y + h * k / 2
    for v in (top, bot):
        line(24, v, X - w * k / 2 - 1, v, "dim")
        line(25, v + 1, 27, v - 1, "dim")
    line(26, top, 26, bot, "dim")
    txt(23, Y, f"{h:.1f}", 3.8, "middle", f'class="val" transform="rotate(-90 23 {Y})"')
    for x, y, label in [(X, 141, "主视图"), (U, 141, "左视图"), (X, 282, "俯视图")]:
        txt(x, y, label, 4.3, "middle")
    line(9, 21, 411, 21)
    txt(15, 17, "整机结构审查图", 5.4)
    txt(404, 17, f"{d['code']}   /   REV. {d['rev']}    01", 4, "end")
    txt(263, 166, "图面说明", 5.4)
    txt(263, 179, "1   外形尺寸取自 STEP 初始装配位，单位为 mm。", 3.8)
    txt(263, 190, "2   仅绘可见轮廓。转动件在其他相位的包络另核。", 3.8)
    txt(263, 201, "3   本图用于结构讨论，未定义公差与工艺要求。", 3.8)
    line(252, 244, 411, 244)
    line(252, 244, 252, 289)
    line(252, 265, 411, 265)
    line(252, 277, 411, 277)
    txt(260, 257, d["title"] + "　总装外形", 5.4)
    txt(260, 273, f"图号   {d['code']}-00     /     模型实体   {len(d['parts'])} 件")
    txt(260, 285, f"A3     第一角画法     比例 1∶{factor:g}     结构审查用")
    return "".join(svg) + "</svg>"


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("json")
    p.add_argument("step")
    p.add_argument("svg")
    a = p.parse_args()
    d = read(a.json)
    model = cq.importers.importStep(a.step).val()
    if len(model.Solids()) != len(d["parts"]):
        raise ValueError("STEP instance count mismatch")
    s = sheet(model, d)
    with open(a.svg, "x", encoding="utf-8") as f:
        f.write(s)
    print("Drawing complete")
