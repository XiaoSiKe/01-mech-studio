"""Travelling carriage with adjustable nominal stroke, for a second, independent topic."""

import argparse
from mechanism import Assembly, rect


def design(stroke=140, rate=30):
    if not 5 <= stroke <= 250 or not 1 <= rate <= 240:
        raise ValueError("行程或频率超出示例范围")
    a = Assembly("SL01", "双导杆滑台", "行程极限与端部余量", slow=0.5)
    a.group("base", "固定端板", "端板内侧是行程限位基准。", (0, 0, -75))
    a.group("guide", "导杆", "两根导杆沿 X 轴平行布置。", (0, 0, 52))
    a.group("carriage", "滑块", "两孔沿导杆往复，驱动器用给定位移替代。", (0, 0, 105))
    a.slide("travel", "x", stroke, rate)
    for x in [-118, 118]:
        a.part(
            "base",
            "F01",
            "端板",
            "#117e8e",
            rect(120, 70),
            16,
            (x, 0, 0),
            "x",
            holes=[[-34, 0, 8], [34, 0, 8]],
        )
    for y in [-34, 34]:
        a.part("guide", "G01", "导杆", "#b6c1cf", 8, 252, (0, y, 0), "x")
    a.part(
        "carriage",
        "M01",
        "滑块",
        "#f5ad42",
        rect(100, 48),
        50,
        (-stroke / 2, 0, 0),
        "x",
        holes=[[-34, 0, 8.2], [34, 0, 8.2]],
        drive="travel",
    )
    margin = 110 - stroke / 2 - 25
    a.data.update(
        facts=[["给定行程", f"{stroke:g} mm"], ["频率", f"{rate:g} 次/min"]],
        overview="滑块在两导杆之间往复。驱动简化为给定位移。",
        flow=["guide", "carriage"],
        checks=[
            dict(
                name="右端余量",
                groups=["base", "carriage"],
                value=margin,
                limit=0,
                rule=">",
                unit="mm",
                view="front",
                desc="端板内表面坐标减极限位置和半滑块长度。",
            )
        ],
        calc=[["端部余量", f"110 − {stroke / 2:g} − 25 = {margin:g} mm。"]],
        sources=["教学假设，未给定载荷。"],
        limits=["驱动、定位与端板固定方式尚待设计。端部余量不包含停车超程。"],
        sequence={
            "links": [["guide", [-104, -34, 0]], ["carriage", [0, -34, 0]], ["guide", [104, -34, 0]]],
            "question": "推到最右端，还剩多远？",
            "flowTitle": "两根导杆限定运动方向",
            "flowDetail": "给定位移，未模拟驱动器。",
            "probe": dict(kind="linear", moving="M01", plate="F01", drive="travel", check=0),
        },
    )
    return a


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("path")
    p.add_argument("--stroke", type=float, default=140)
    p.add_argument("--rate", type=float, default=30)
    args = p.parse_args()
    design(args.stroke, args.rate).save(args.path)
