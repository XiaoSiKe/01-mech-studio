"""A concept assembly, not a factory design. Run with --help for exploration."""

import argparse, math
from mechanism import Assembly, cs, rect, polygon

GREEN = "#23885a"
BRIGHT = "#45ad67"
DARK = "#16473b"
IRON = "#364455"
BLADE = "#435264"
METAL = "#b3c1c8"
GOLD = "#f5aa26"
RUBBER = "#212832"
SILVER = "#e2e6e8"
PALE = "#93c79f"


def belt(r, R, d):
    # external tangents, pulley centres at z=0 and z=d
    phi = math.degrees(math.asin((R - r) / d))
    return [
        [a * cs(t)[0], b + a * cs(t)[1]]
        for a, b, t0, t1 in [(r, d, phi, 180 - phi), (R, 0, 180 - phi, 360 + phi)]
        for t in (t0 + (t1 - t0) * i / 32 for i in range(33))
    ]


def design(n=8, rpm=540, lift=0):
    if not (4 <= n <= 12 and 0 < rpm <= 1200 and -65 <= lift <= 60):
        raise ValueError("示例参数超出教学范围")
    a = Assembly("RT08", "侧传动旋耕机", "刀辊布置与动力传递", "A", 1 / 18)
    d = a.data
    part = a.part
    a.group(
        "frame",
        "机架与悬挂",
        "三角架将悬挂点与横梁连在一起。两侧立板支承刀轴，并为限深轮提供安装位置。",
        (0, 0, 210),
    )
    a.group(
        "hood",
        "防护罩",
        "上罩板覆盖刀辊上方，后挡板向后下方倾斜。可在间隙检查中查看刀尖回转包络。",
        (0, 320, 72),
    )
    a.group("wheel", "限深轮", "两侧轮组提供高度基准。本模型固定轮心，未模拟地面起伏和轮胎变形。")
    a.group(
        "input",
        "动力输入轴",
        "动力从前方输入。黄色外筒固定，内部深色轴与端部联轴件一起旋转。",
        (0, -300, 105),
    )
    a.group("gear", "中央换向箱", "示例假设箱内以 1∶1 换向。箱内齿形、轴承与密封尚未展开。", (0, 0, 255))
    a.group(
        "cross", "横向传动轴", "横轴把转矩送至左侧主动带轮。中央箱内部只表达轴线关系。", (-105, 0, 124)
    )
    a.group(
        "belt",
        "侧置带传动",
        "两带轮的计算直径为 96 和 240 mm。按无滑动计算转速，带体用静态轮廓表示。",
        (-320, 0, 0),
    )
    a.group(
        "rotor",
        "刀辊与刀片",
        f"{n} 组刀盘各带 4 片弯刀，相邻刀盘错开 {90 / n:g}°。旋转可观察刀尖依次通过最低点。",
        (0, -85, -215),
    )
    out = rpm * 96 / 240
    a.rotate("power", "y", (0, 0, 330), rpm)
    a.rotate("trans", "x", (0, 0, 330), rpm)
    a.rotate("cut", "x", (0, 0, 0), out)
    # Sheet steel and cross members
    part("hood", "H01", "上罩板", GREEN, rect(1560, 490), 10, (0, 0, 260 + lift))
    part(
        "hood",
        "H02",
        "后挡板",
        BRIGHT,
        [[245, 255 + lift], [245, 265 + lift], [410, 125 + lift], [410, 115 + lift]],
        1560,
        (0, 0, 0),
        "x",
    )
    part("hood", "H03", "后挡板压条", DARK, rect(1560, 18), 17, (0, 419, 120 + lift))
    for side in [-1, 1]:
        for k in range(3):
            part(
                "hood", "H04", "压筋", DARK, rect(10, 166), 5, (side * (220 + 205 * k), 5, 267.5 + lift)
            )
    part("frame", "F01", "后横梁", DARK, rect(1560, 82), 88, (0, 158, 309))
    # opening clears the PTO, split front member into two rails
    for s in [-1, 1]:
        part("frame", "F02", "前横梁", GREEN, rect(690, 66), 60, (435 * s, -148, 295))
        part(
            "frame",
            "F03",
            "下悬挂耳板",
            BRIGHT,
            [[-238, 265], [-181, 265], [-181, 342], [-208, 354], [-238, 332]],
            36,
            (430 * s, 0, 0),
            "x",
            holes=[[-210, 311, 16]],
        )
        part("frame", "F04", "下悬挂销", METAL, 14, 106, (430 * s, -210, 311), "x")
        part("frame", "F05", "销端盖", GOLD, 21, 9, (487.5 * s, -210, 311), "x")
        part("frame", "F06", "斜撑座", BRIGHT, rect(72, 70), 18, (128 * s, 158, 362))
        # a triangular brace, extruded in the X direction
        part(
            "frame",
            "F07",
            "后斜撑",
            GREEN,
            [[-117, 490], [153, 371], [194, 371], [-117, 558]],
            28,
            (128 * s, 0, 0),
            "x",
        )

    # Y-facing sketches use local v = -Z
    def front(points):
        return [[x, -z] for x, z in points]

    part(
        "frame",
        "F08",
        "三角悬挂架",
        BRIGHT,
        front([(-377, 325), (-279, 325), (0, 574), (279, 325), (377, 325), (48, 643), (-48, 643)]),
        54,
        (0, -144, 0),
        "y",
        holes=[[0, -611, 16]],
    )
    part("frame", "F09", "上连接销", METAL, 15, 120, (0, -144, 611), "y")
    for s in [-1, 1]:
        part("frame", "F10", "上销挡圈", GOLD, 23, 11, (0, -144 + s * 65.5, 611), "y")
        for j in range(3):
            x = s * (300 - 97 * j)
            part(
                "frame",
                "F11",
                "悬挂架六角头",
                SILVER,
                polygon(6, 14, 30),
                12,
                (x, -177, 354 + 91 * j),
                "y",
            )
    # Cover of gearbox, raised bosses and PTO protection tube
    part(
        "gear",
        "G01",
        "换向箱体",
        IRON,
        [[-100, 265], [100, 265], [100, 378], [63, 418], [-63, 418], [-100, 378]],
        190,
        (0, 0, 0),
        "x",
    )
    part("gear", "G02", "箱盖", METAL, rect(204, 140), 14, (0, 0, 425))
    part("gear", "G03", "加油塞", GOLD, polygon(6, 19), 19, (0, 0, 441.5))
    for s in [-1, 1]:
        for t in [-1, 1]:
            part("gear", "G04", "箱盖螺栓头", SILVER, polygon(6, 9), 9, (s * 81, t * 49, 436.5))
    part("gear", "G05", "输入法兰", METAL, 64, 22, (0, -111, 330), "y", holes=[[0, 0, 29]])
    part("input", "P01", "输入轴", IRON, 26, 564, (0, -382, 330), "y", drive="power")
    part("input", "P02", "防护套", GOLD, 47, 383, (0, -343.5, 330), "y", holes=[[0, 0, 38]])
    for i in range(2):
        part(
            "input",
            "P03",
            "防护套端圈",
            RUBBER,
            53,
            30,
            (0, -137 - 413 * i, 330),
            "y",
            holes=[[0, 0, 30]],
        )
    part("input", "P04", "联轴套", IRON, 42, 74, (0, -605, 330), "y", holes=[[0, 0, 26]], drive="power")
    part(
        "input", "P05", "花键端示意", GOLD, polygon(8, 29, 22.5), 56, (0, -692, 330), "y", drive="power"
    )
    for s in [-1, 1]:
        part("input", "P06", "联轴节销头", METAL, 16, 10, (s * 47, -605, 330), "x", drive="power")
    part("cross", "C01", "横轴", METAL, 23, 783, (-486.5, 0, 330), "x", drive="trans")
    part("cross", "C02", "轴套", DARK, 33, 574, (-436, 0, 330), "x", holes=[[0, 0, 27]])
    for x in (-122, -750):
        part("cross", "C03", "横轴支承", IRON, 49, 54, (x, 0, 330), "x", holes=[[0, 0, 24]])
    # Side frames, flange bearings and twin gauge wheels
    for s in [-1, 1]:
        det = [s * 170, 0, 90]
        wh = [s * 340, 140, 0]
        plate = [
            [-211, 111],
            [-120, -78],
            [-66, -106],
            [315, -106],
            [360, -62],
            [360, 110],
            [212, 366],
            [63, 404],
            [-59, 404],
            [-211, 329],
        ]
        part(
            "frame",
            "F12",
            "侧支板",
            GREEN,
            plate,
            18,
            (s * 789, 0, 0),
            "x",
            holes=[[0, 0, 40], [0, 330, 25], [315, 0, 19]],
            spread=det,
        )
        for k, (z, r, hole) in enumerate(((0, 82, 40), (330, 58, 25))):
            part(
                "frame",
                f"F{13 + k}",
                "刀轴轴承座" if not k else "上支承盖",
                METAL,
                r,
                22,
                (s * 809, 0, z),
                "x",
                holes=[[0, 0, hole]],
                spread=det,
            )
            for j in range(6):
                c, b = cs(60 * j)
                part(
                    "frame",
                    "F15",
                    "轴承座螺栓头",
                    IRON,
                    polygon(6, 8, 30),
                    9,
                    (s * 824.5, (r - 14) * c, z + (r - 14) * b),
                    "x",
                    spread=det,
                )
            if s == 1:
                part(
                    "frame",
                    f"F{16 + k}",
                    "右端盖" if not k else "检修盖",
                    DARK,
                    hole + 3,
                    24,
                    (s * 832, 0, z),
                    "x",
                    spread=det,
                )
        part("wheel", "W01", "轮轴", METAL, 18, 164, (s * 865, 315, 0), "x", spread=wh)
        part(
            "wheel", "W02", "轮毂", GREEN, 89, 94, (s * 890, 315, 0), "x", holes=[[0, 0, 18]], spread=wh
        )
        part(
            "wheel",
            "W03",
            "橡胶轮胎",
            RUBBER,
            149,
            108,
            (s * 890, 315, 0),
            "x",
            holes=[[0, 0, 89]],
            spread=wh,
        )
        for j in range(28):
            ang = 360 * j / 28
            c, b = cs(ang)
            part(
                "wheel",
                "W04",
                "轮胎花纹块",
                "#303944",
                rect(13, 25),
                102,
                (s * 890, 315 + 155.5 * c, 155.5 * b),
                "x",
                ang,
                spread=wh,
            )
        part(
            "wheel",
            "W05",
            "轮毂面圈",
            BRIGHT,
            83,
            10,
            (s * 942, 315, 0),
            "x",
            holes=[[0, 0, 33]],
            spread=wh,
        )
        part("wheel", "W06", "轮轴帽", METAL, 30, 20, (s * 957, 315, 0), "x", spread=wh)
        for j in range(6):
            c, b = cs(60 * j)
            part(
                "wheel",
                "W07",
                "轮圈螺栓头",
                SILVER,
                polygon(6, 10, 30),
                9,
                (s * 951.5, 315 + 58 * c, 58 * b),
                "x",
                spread=wh,
            )
    # Two pulleys and a tangent belt. A small radial clearance avoids faceted belt penetration.
    part(
        "belt",
        "D01",
        "传动带轮廓",
        RUBBER,
        belt(56, 128, 330),
        32,
        (-852, 0, 0),
        "x",
        void=belt(48.3, 120.3, 330),
    )
    for i, (z, r, bore, drive) in enumerate([(0, 120, 38, "cut"), (330, 48, 23, "trans")]):
        part(
            "belt",
            f"D0{2 + i}",
            "从动带轮" if i == 0 else "主动带轮",
            GOLD,
            r,
            40,
            (-852, 0, z),
            "x",
            holes=[[0, 0, bore]],
            drive=drive,
        )
        part(
            "belt",
            f"D0{4 + i}",
            "下压盖" if i == 0 else "上压盖",
            IRON,
            bore + 10,
            14,
            (-885, 0, z),
            "x",
            drive=drive,
        )
        for k in range(6):
            c, b = cs(k * 60)
            part(
                "belt",
                "D06",
                "压盖螺钉头",
                METAL,
                polygon(6, 6),
                6,
                (-895, (bore - 2) * c, z + (bore - 2) * b),
                "x",
                drive=drive,
            )
    for j in range(6):
        c, b = cs(j * 60)
        part(
            "belt",
            "D07",
            "带轮加强筋",
            "#d38115",
            rect(50, 11),
            6,
            (-875, 80 * c, 80 * b),
            "x",
            j * 60,
            drive="cut",
        )
    case = [
        [-141, -50],
        [-114, -105],
        [-52, -141],
        [52, -141],
        [114, -105],
        [141, -50],
        [141, 54],
        [74, 363],
        [40, 399],
        [-40, 399],
        [-74, 363],
        [-141, 54],
    ]
    part("frame", "F18", "侧传动外盖", BRIGHT, case, 18, (-912, 0, 0), "x", spread=(-530, 0, 30))
    part(
        "frame",
        "F19",
        "侧盖饰面",
        DARK,
        [[-102, 35], [102, 35], [45, 322], [-45, 322]],
        7,
        (-924.5, 0, 0),
        "x",
        spread=(-530, 0, 30),
    )
    for j in range(3):
        part(
            "frame",
            "F20",
            "侧盖散热条",
            PALE,
            rect(97, 9),
            6,
            (-931, 0, 145 + j * 27),
            "x",
            spread=(-530, 0, 30),
        )
    for y, z in [(-110, -50), (110, -50), (0, -107), (-46, 351), (46, 351), (-110, 61), (110, 61)]:
        part(
            "frame",
            "F21",
            "侧盖螺栓头",
            METAL,
            polygon(6, 10),
            10,
            (-926, y, z),
            "x",
            spread=(-530, 0, 30),
        )
    # Rotor, flanges, alternating curved blades and fasteners
    part("rotor", "R01", "刀轴", IRON, 38, 1698, (-29, 0, 0), "x", drive="cut")
    blade = [
        [46, -18],
        [90, -21],
        [151, -12],
        [183, 2],
        [204, 25],
        [207, 66],
        [195, 83],
        [181, 58],
        [171, 35],
        [147, 23],
        [97, 19],
        [46, 16],
    ]
    radius = max(math.hypot(*pt) for pt in blade)
    for i in range(n):
        x = -665 + 1330 * i / (n - 1)
        holes = [[0, 0, 38]] + [[66 * cs(j * 90)[0], 66 * cs(j * 90)[1], 8] for j in range(4)]
        phase = i * 90 / n
        off = [x * 0.12, -85, -215]
        part("rotor", "R02", "刀盘", DARK, 87, 16, (x, 0, 0), "x", phase, holes, "cut", off)
        for j in range(4):
            s = (-1) ** j
            ang = j * 90 + phase
            c, b = cs(ang)
            spread = [off[0] + s * 16, off[1] + c * 67, off[2] + b * 67]
            part(
                "rotor",
                "R03",
                "弯刀片",
                BLADE,
                blade,
                12,
                (x + s * 14, 0, 0),
                "x",
                ang,
                [[66, 0, 8]],
                "cut",
                spread,
            )
            for q, key, label, outer, h, dx, col in [
                (1, "R04", "固定螺杆", 7.5, 28, 6, METAL),
                (1, "R05", "六角头", polygon(6, 13), 10, 25, SILVER),
                (-1, "R06", "锁紧螺母示意", polygon(6, 12), 11, 13.5, GOLD),
            ]:
                part(
                    "rotor",
                    key,
                    label,
                    col,
                    outer,
                    h,
                    (x + q * s * dx, 66 * c, 66 * b),
                    "x",
                    ang,
                    drive="cut",
                    spread=spread,
                )
    clearance = 255 + lift - radius
    step = 1330 / (n - 1)
    d["flow"] = ["input", "gear", "cross", "belt", "rotor"]
    d["sequence"] = {
        "links": [
            ["input", [0, -692, 330]],
            ["gear", [0, 0, 330]],
            ["cross", [-477, 0, 330]],
            ["belt", [-852, 0, 330]],
            ["belt", [-852, 0, 0]],
            ["rotor", [658, 0, 0]],
        ],
        "probe": dict(kind="radial", moving="R03", plate="H01", drive="cut", check=0),
        "flowTitle": "刀轴为什么转得更慢？",
        "flowDetail": "中央箱等速换向，带传动按无滑动计算。",
        "question": "刀尖会碰到上罩板吗？",
        "flowLabels": [
            ["输入轴", f"{rpm:g} r/min"],
            ["中央箱", "等速换向"],
            ["横轴", "向左传动"],
            ["主动轮", "Ø 96 mm"],
            ["从动轮", "Ø 240 mm"],
            ["刀轴", f"{out:g} r/min"],
        ],
    }
    d["flowNote"] = "从前方输入，经中央箱换向，横轴驱动左侧带轮，最终带动刀辊。点击下方部件可逐级高亮。"
    d["overviewTitle"] = "刀辊如何获得动力？"
    d["overview"] = (
        "前方输入轴通过中央箱改变传动方向。左侧两只带轮负责减速，刀辊上的弯刀依次经过最低点。"
    )
    d["facts"] = [
        ["输入转速", f"{rpm:g} r/min"],
        ["刀轴转速", f"{out:g} r/min"],
        ["弯刀数量", f"{n * 4} 片"],
    ]
    d["inputs"] = {"stations": n, "rpm": rpm, "lift": lift, "pitch": step, "R": radius, "output": out}
    d["checks"] = [
        dict(
            view="side",
            name="刀尖与上罩板的最小垂直间隙",
            value=round(clearance, 3),
            limit=0,
            rule=">",
            unit="mm",
            groups=["hood", "rotor"],
            desc="上罩板下表面高度减去刀尖最大回转半径。只判几何相交，未计变形、泥土和公差。",
        ),
        dict(
            view="front",
            name="相邻刀组的轴向包络间隔",
            value=round(step - 60, 3),
            limit=0,
            rule=">",
            unit="mm",
            groups=["rotor"],
            desc="中心距减去两侧各 30 mm 的紧固件外伸范围。",
        ),
        dict(
            view="side",
            name="带轮节圆之间的净距",
            value=162,
            limit=0,
            rule=">",
            unit="mm",
            groups=["belt"],
            desc="轴间距 330 mm 减去两个计算半径 48 mm 与 120 mm。未计算张紧量。",
        ),
    ]
    d["trial"] = dict(index=0, group="hood", axis="z", delta=-55, caption="假设上罩板下降 55 mm")
    d["calc"] = [
        [
            "转速关系",
            f"假设换向比为 1，带传动无滑动。i = 240 / 96 = 2.5。刀轴转速 n = {rpm:g} / 2.5 = {out:g} r/min。",
        ],
        [
            "刀尖速度",
            f"刀片轮廓最远点确定 R = {radius:.3f} mm。v = 2πRn / 60000 ≈ {2 * math.pi * radius * out / 60000:.2f} m/s。",
        ],
        [
            "刀片相位",
            f"每组 4 片，相隔 90°。{n} 组沿轴向等距布置，组间相位差为 {90 / n:g}°，中心距为 {step:.1f} mm。",
        ],
        [
            "包络检查",
            f"刀轴中心取 z = 0。上罩板下表面 z = {255 + lift:g} mm。径向余量为 {clearance:.3f} mm。下降 55 mm 的对照工况为 {clearance - 55:.3f} mm。",
        ],
    ]
    d["limits"] = [
        "尺寸、输入转速和传动比均为教学假设。原参考只用于演示风格。",
        "侧传动选用带轮，带体静止。中央换向箱与支承、轮胎花纹、紧固件为等效表达。尚未定义齿形、连接细节、材料和加工公差。",
        "未验证整机动态干涉、轴系受力、刀具强度、防护有效性或实地耕作性能。示例不能用于加工、试车或认定安全。",
    ]
    d["sources"] = [
        "几何与计算来自本示例参数和轮廓。表达方式参考睡一觉的旋耕机教程 https://www.douyin.com/video/7719197710275906866 。"
    ]
    return a


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("json")
    p.add_argument("--stations", type=int, default=8)
    p.add_argument("--rpm", type=float, default=540)
    p.add_argument("--lift", type=float, default=0)
    args = p.parse_args()
    print(design(args.stations, args.rpm, args.lift).save(args.json))
