"""Parametric flange coupling. Teaching geometry in mm, not a product standard."""

import argparse, re
from math import cos, sin, pi, isfinite
from mechanism import Assembly, polygon, rect


def design(diameter=160, bore=40, bolts=6, pitch=0, rpm=120, paint=None):
    if paint is not None and (not isinstance(paint, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", paint)):
        raise ValueError("法兰漆色应为 #RRGGBB")
    if not all(type(v) in (float, int) and isfinite(v) for v in (diameter, bore, pitch, rpm)):
        raise ValueError("尺寸与转速必须是有限数")
    if type(bolts) != int or not 3 <= bolts <= 12 or not 40 <= diameter <= 1000:
        raise ValueError("示例支持 3 至 12 颗螺栓，外径 40 至 1000 mm")
    if not 0.10 * diameter <= bore <= 0.34 * diameter or not 0 < rpm <= 3600:
        raise ValueError("轴孔取外径的 10% 至 34%，转速应为正且不超过 3600 r/min")
    pitch = pitch or diameter * 0.75
    radius = diameter / 2
    shaft = bore / 2
    hub = max(shaft + radius * 0.185, radius * 0.44)
    bolt_r = 0.057 * radius
    hole_r = bolt_r * 1.09
    washer = bolt_r * 2.07
    circle = pitch / 2
    if (
        min(radius - circle - washer, circle - hub - washer, circle * sin(pi / bolts) - washer)
        < radius * 0.015
    ):
        raise ValueError("紧固件与凸台、外缘或相邻件间隙不足，请调整孔距、孔径或件数")
    a = Assembly("FC01", "刚性凸缘联轴器", "两片法兰如何传递转动", slow=min(1, 12 / rpm))
    a.group(
        "input", "输入半联轴器", "轴端与左半法兰共用转轴，连接细节使用等效模型。", (-radius * 0.8, 0, 0)
    )
    a.group("joint", "螺栓组", "沿节圆等分。爆炸视图中将螺栓与螺母沿轴向分开。")
    a.group(
        "output", "输出半联轴器", "另一半法兰与输出轴同步旋转，模型未引入滑移。", (radius * 0.8, 0, 0)
    )
    a.rotate("shaft", "x", (0, 0, 0), rpm)

    def part(group, key, label, color, shape, length, x, y=0, z=0, holes=(), spread=None, roll=0):
        a.part(group, key, label, color, shape, length, (x, y, z), "x", roll, holes, "shaft", spread)

    steel = "#93ADBD"
    pale = "#D1DCE3"
    dark = "#2C404F"
    amber = "#DC9335"
    drill = [
        (circle * cos(i * 2 * pi / bolts), circle * sin(i * 2 * pi / bolts), hole_r)
        for i in range(bolts)
    ]
    plate = 0.177 * radius
    h = 0.40 * radius
    for side, group, key, tone in [
        (-1, "input", "A", paint or "#06768B"),
        (1, "output", "B", paint or "#175467"),
    ]:
        part(
            group,
            key + "01",
            "法兰盘",
            tone,
            radius,
            plate,
            side * plate / 2,
            holes=[(0, 0, shaft), *drill],
        )
        part(group, key + "02", "轴套", tone, hub, h, side * (plate + h / 2), holes=[(0, 0, shaft)])
        part(
            group,
            "C01",
            "台肩环",
            steel,
            hub + radius * 0.041,
            radius * 0.051,
            side * (plate + 0.0255 * radius),
            holes=[(0, 0, hub)],
        )
        part(
            group,
            "C02",
            "外缘饰带",
            amber,
            radius * 0.965,
            0.007 * radius,
            side * (plate + 0.0035 * radius),
            holes=[(0, 0, radius * 0.935)],
        )
        part(
            group,
            "C03",
            "轴端压圈",
            steel,
            hub * 0.965,
            0.055 * radius,
            side * (plate + h + 0.0275 * radius),
            holes=[(0, 0, shaft)],
        )
        part(group, "C04", "外露轴头", steel, shaft, 1.165 * radius, side * 0.59 * radius)
        part(
            group,
            "C05",
            "平键示意",
            dark,
            rect(shaft * 0.39, shaft * 0.157),
            0.39 * radius,
            side * 0.91 * radius,
            0,
            shaft * 1.0785,
        )
        part(
            group,
            "C06",
            "定位圈",
            dark,
            shaft + radius * 0.047,
            0.021 * radius,
            side * (plate + h + 0.0655 * radius),
            holes=[(0, 0, shaft)],
        )
    w = bolt_r * 0.295
    shank_end = plate + w + bolt_r * 1.72
    for i, (y, z, r) in enumerate(drill):
        angle = i * 360 / bolts
        fwd = (1.63 * radius, 0, 0)
        back = (-1.63 * radius, 0, 0)
        part(
            "joint",
            "D01",
            "螺栓杆",
            steel,
            bolt_r,
            shank_end + plate + w,
            (plate + w - shank_end) / 2,
            y,
            z,
            spread=fwd,
        )
        for s in [-1, 1]:
            part(
                "joint",
                "D02",
                "平垫圈",
                pale,
                washer,
                w,
                s * (plate + w / 2),
                y,
                z,
                holes=[(0, 0, bolt_r * 1.024)],
                spread=fwd if s == 1 else back,
            )
        part(
            "joint",
            "D03",
            "内六角头",
            dark,
            bolt_r * 1.57,
            bolt_r * 1.38,
            plate + w + bolt_r * 0.69,
            y,
            z,
            spread=fwd,
        )
        part(
            "joint",
            "D04",
            "六角沉孔示意",
            "#0D1D26",
            polygon(6, bolt_r * 0.81),
            bolt_r * 0.014,
            plate + w + bolt_r * 1.387,
            y,
            z,
            spread=fwd,
            roll=angle,
        )
        part(
            "joint",
            "D05",
            "六角螺母",
            amber,
            polygon(6, bolt_r * 1.82),
            bolt_r * 1.32,
            -plate - w - bolt_r * 0.66,
            y,
            z,
            holes=[(0, 0, bolt_r * 1.01)],
            spread=back,
            roll=angle,
        )
    edge = radius - circle - hole_r
    gap = 2 * circle * sin(pi / bolts) - 2 * hole_r
    a.data.update(
        inputs=dict(diameter=diameter, bore=bore, bolts=bolts, pitch=pitch, rpm=rpm),
        facts=[["外径", f"{diameter:g} mm"], ["轴孔", f"Ø{bore:g} mm"], ["螺栓", f"{bolts} 组"]],
        flow=["input", "joint", "output"],
        overview="一对同轴法兰通过周向螺栓连接。各件采用同一给定角速度，演示理想同步转动。",
        calc=[
            ["孔距角", f"360° ÷ {bolts} = {360 / bolts:g}°。"],
            ["外缘余量", f"({diameter:g} − {pitch:g}) / 2 − {hole_r:g} = {edge:g} mm。"],
            ["孔间净距", f"{pitch:g} × sin(π / {bolts}) − 2 × {hole_r:g} = {gap:.3f} mm。"],
        ],
        checks=[
            dict(
                name="孔壁至法兰外缘",
                value=round(edge, 4),
                limit=0,
                rule=">",
                unit="mm",
                groups=["input", "output", "joint"],
                desc="法兰半径减去孔中心半径和螺栓孔半径。",
            ),
            dict(
                name="相邻螺栓孔净距",
                value=round(gap, 4),
                limit=0,
                rule=">",
                unit="mm",
                groups=["joint"],
                desc="相邻两孔中心的弦长减去孔径。",
            ),
        ],
        sources=["工坊参数化教学算例，非标准件选型。"],
        limits=[
            "螺纹、沉孔、键槽与轴毂配合采用外观简化。未验算扭矩、预紧、疲劳、公差与防护，不作制造依据。"
        ],
        sequence=dict(
            probe=dict(kind="flange", plate="A01", drive="shaft", check=0),
            flowLabels=[
                ["输入轴", f"{rpm:g} r/min"],
                ["左半法兰", f"Ø {diameter:g} mm"],
                ["螺栓组", f"{bolts} 组"],
                ["右半法兰", f"Ø {diameter:g} mm"],
                ["输出轴", f"{rpm:g} r/min"],
            ],
            question="孔壁离法兰外缘有多远？",
            flowTitle="两根轴怎样同步转动？",
            flowDetail="给定同一角速度，未计变形和滑移。",
            links=[
                ["input", [-0.98 * radius, 0, 0]],
                ["input", [-plate, 0, 0]],
                ["joint", [0, circle, 0]],
                ["output", [plate, 0, 0]],
                ["output", [0.98 * radius, 0, 0]],
            ],
        ),
    )
    return a


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("file")
    cmd.add_argument("--diameter", type=float, default=160)
    cmd.add_argument("--bore", type=float, default=40)
    cmd.add_argument("--bolts", type=int, default=6)
    cmd.add_argument("--pitch", type=float, default=0)
    cmd.add_argument("--paint", help="可选的法兰漆色 #RRGGBB")
    cmd.add_argument("--rpm", type=float, default=120)
    args = vars(cmd.parse_args())
    out = args.pop("file")
    design(**args).save(out)
