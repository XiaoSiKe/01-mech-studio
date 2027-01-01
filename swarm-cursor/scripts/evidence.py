"""Recompute the selected geometric measurement. Keep units upstream of the renderer."""

import csv, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESIGN = ROOT / "modules/design/scripts"
sys.path.insert(0, str(DESIGN))
from mechanism import read, world, passed


def vertices(p):
    o = p["outer"]
    if not isinstance(o, list):
        raise ValueError("该测点需多边形外轮廓")
    return [world(p, x, y, z) for x, y in o for z in (-p["h"] / 2, p["h"] / 2)]


def limits(p, i):
    values = [v[i] for v in vertices(p)]
    return min(values), max(values)


def proof(d):
    seq = d.get("sequence", {})
    for key, pos in seq.get("links", []):
        if key not in d["groups"] or len(pos) != 3 or not all(math.isfinite(q) for q in pos):
            raise ValueError("传递路径必须引用已有组和毫米坐标")
    labels = seq.get("flowLabels")
    if labels and (
        len(labels) != len(seq["links"])
        or not all(len(q) == 2 and all(isinstance(x, str) for x in q) for q in labels)
    ):
        raise ValueError("每个传递锚点需要一组名称和读数")
    pr = seq.get("probe")
    if not pr:
        return None
    if (
        not isinstance(pr, dict)
        or type(pr.get("check")) != int
        or not 0 <= pr["check"] < len(d["checks"])
    ):
        raise ValueError("probe.check 必须是已有判据的零基序号")
    if pr.get("kind") == "flange":
        plates = [p for p in d["parts"] if p["key"] == pr.get("plate")]
        drive = d["drives"].get(pr.get("drive"), {})
        if (
            len(plates) != 1
            or drive.get("kind") != "rotate"
            or drive.get("axis") != "x"
            or not drive["rpm"]
        ):
            raise ValueError("法兰复算需单一圆盘和 X 轴回转驱动")
        plate = plates[0]
        r = plate["outer"]
        check = d["checks"][pr["check"]]
        if (
            not isinstance(r, (int, float))
            or plate["drive"] != pr["drive"]
            or plate["void"]
            or plate["basis"] != [[0, 1, 0], [0, 0, 1], [1, 0, 0]]
            or list(plate["p"][1:]) != list(drive["pivot"][1:])
            or plate["group"] not in check["groups"]
        ):
            raise ValueError("法兰复算需要同心的 X 法向圆盘和有效判据")
        holes = [[i, x, y, a] for i, (x, y, a) in enumerate(plate["holes"]) if math.hypot(x, y) > 1e-7]
        if not holes:
            raise ValueError("没有偏离轴心的孔")
        i, x, y, a = max(holes, key=lambda t: round(math.hypot(t[1], t[2]) + t[3], 9))
        pc = math.hypot(x, y)
        amount = r - pc - a
        if (
            check["unit"] != "mm"
            or check["rule"] not in (">", ">=")
            or not math.isclose(amount, check["value"], abs_tol=0.00051)
        ):
            raise ValueError("法兰外缘余量与校核表不一致")
        return dict(
            kind="flange",
            drive=pr["drive"],
            plateGroup=plate["group"],
            fixedID=plate["id"],
            instance="孔 " + str(i + 1),
            trial=0,
            unit="mm",
            radius=r,
            center=[plate["p"][0] - plate["h"] / 2, *plate["p"][1:]],
            holes=holes,
            focus=i,
            pitch=pc,
            holeRadius=a,
            phase=math.atan2(x, y),
            value=amount,
            name=check["name"],
            limit=check["limit"],
            rule=check["rule"],
            passes=passed(check),
        )
    if pr.get("drive") not in d["drives"] or not pr.get("moving") or not pr.get("plate"):
        raise ValueError("请填写测量件、固定件及可用驱动")
    drive = d["drives"][pr["drive"]]
    check = d["checks"][pr["check"]]
    moving = [p for p in d["parts"] if p["key"] == pr["moving"] and p["drive"] == pr["drive"]]
    plates = [p for p in d["parts"] if p["key"] == pr["plate"] and not p["drive"]]
    if not moving or not plates:
        raise ValueError("测量件、固定件或驱动引用不正确")
    if drive["axis"] != "x":
        raise ValueError("现有精确测量使用 X 轴。其他方向先扩展投影与几何解或省略 probe。")
    plate = max(plates, key=lambda p: p["p"][0])

    def axis_aligned_box(p):
        vv = vertices(p)
        return len(p["outer"]) == 4 and all(len({round(v[i], 7) for v in vv}) == 2 for i in range(3))

    if not axis_aligned_box(plate):
        raise ValueError("测量基准需为轴对齐矩形板")
    result = {
        "kind": pr["kind"],
        "drive": pr["drive"],
        "moving": pr["moving"],
        "fixed": pr["plate"],
        "plateGroup": plate["group"],
        "fixedID": plate["id"],
        "trial": 0,
        "unit": "mm",
    }
    if not set([plate["group"], moving[0]["group"]]).issubset(check["groups"]):
        raise ValueError("判据未包含运动件与固定件的功能组")
    if check["rule"] not in [">", ">="] or check["limit"] < 0:
        raise ValueError("间隙检查需设非负下限")
    if pr["kind"] == "radial":
        if (
            drive["kind"] != "rotate"
            or not drive["rpm"]
            or len(plates) != 1
            or plate["holes"]
            or plate["void"]
        ):
            raise ValueError("回转包络需要一块无孔平板和绕 X 的回转件")
        x, y, z = drive["pivot"]
        if not all(abs(p["basis"][2][0]) > 0.999999 for p in moving):
            raise ValueError("回转截面法向需与转轴一致")
        r, p, q = max(
            ((math.hypot(v[1] - y, v[2] - z), p, v) for p in moving for v in vertices(p)),
            key=lambda t: round(t[0], 9),
        )
        height = limits(plate, 2)[0] - z
        if (
            not limits(plate, 0)[0] <= q[0] <= limits(plate, 0)[1]
            or not limits(plate, 1)[0] <= y <= limits(plate, 1)[1]
        ):
            raise ValueError("最高点不在罩板投影范围内")
        trial = d.get("trial")
        if (
            trial
            and trial["group"] == plate["group"]
            and trial["index"] == pr["check"]
            and trial["axis"] == "z"
        ):
            result["trial"] = trial["delta"]
        result.update(
            center=[p["p"][0], y, z],
            tip=q,
            instance=p["id"],
            radius=r,
            height=height,
            value=height - r,
            phase=math.atan2(q[1] - y, q[2] - z),
        )
    elif pr["kind"] == "linear":
        if (
            drive["kind"] != "slide"
            or drive["stroke"] < 0
            or not all(axis_aligned_box(p) for p in moving)
        ):
            raise ValueError("直线测量使用正向 X 行程及箱形滑块")
        p = max(moving, key=lambda p: limits(p, 0)[1])
        if any(
            min(limits(plate, k)[1], limits(p, k)[1]) <= max(limits(plate, k)[0], limits(p, k)[0])
            for k in (1, 2)
        ):
            raise ValueError("端面无横向重叠")
        pos = limits(p, 0)[1] + drive["stroke"]
        bound = limits(plate, 0)[0]
        result.update(
            instance=p["id"],
            value=bound - pos,
            stop=bound,
            face=pos,
            center=p["p"],
            stroke=drive["stroke"],
        )
    else:
        raise ValueError("未知几何探针")
    if check["unit"] != "mm" or not math.isclose(check["value"], result["value"], abs_tol=0.00051):
        raise ValueError("几何复算与校核表不一致，检查源数据")
    result.update(name=check["name"], limit=check["limit"], rule=check["rule"], passes=passed(check))
    return result


def publish(d, folder):
    folder.mkdir(parents=True, exist_ok=True)
    ev = proof(d)
    pack = {
        "code": d["code"],
        "revision": d["rev"],
        "evidence": ev,
        "checks": d["checks"],
        "limits": d["limits"],
        "sources": d["sources"],
    }
    if ev:
        base = ev["value"]
        rows = []
        for n, delta in [("设计位置", 0), ("假设工况", ev["trial"])]:
            if n == "假设工况" and not delta:
                continue
            v = base + delta
            result = passed({**ev, "value": v})
            rows.append(
                [
                    n,
                    ev["instance"],
                    ev["fixedID"],
                    round(delta, 5),
                    round(v, 6),
                    "mm",
                    ev["rule"],
                    ev["limit"],
                    "满足" if result else "未满足",
                ]
            )
        with (folder / "几何对照.csv").open("x", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(
                ["位置", "运动件", "参照件", "参照件偏移 mm", "复算量", "单位", "条件", "阈值", "判定"]
            )
            writer.writerows(rows)
        if ev["kind"] == "radial":
            with (folder / "刀尖回转轨迹.csv").open("x", encoding="utf-8-sig", newline="") as f:
                w = csv.writer(f)
                w.writerow(
                    [
                        "相对最高点转角 °",
                        "相对轴心 Y mm",
                        "相对轴心 Z mm",
                        "到基准平面的垂直余量 mm",
                        "对照垂直余量 mm",
                    ]
                )
                for k in range(361):
                    a = math.radians(k)
                    r = ev["radius"]
                    z = r * math.cos(a)
                    v = ev["height"] - z
                    w.writerow(
                        [
                            k,
                            round(-r * math.sin(a), 6),
                            round(z, 6),
                            round(v, 6),
                            round(v + ev["trial"], 6),
                        ]
                    )
    with (folder / "推演依据.json").open("x", encoding="utf8") as f:
        json.dump(pack, f, ensure_ascii=False, indent=2)
    return ev


if __name__ == "__main__":
    print(publish(read(sys.argv[1]), Path(sys.argv[2])))
