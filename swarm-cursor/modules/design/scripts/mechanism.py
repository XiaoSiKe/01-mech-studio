"""Reusable, dependency-free mechanism description. Lengths mm, angles degrees, Z up."""

from math import cos, sin, radians, isfinite
import re, json, collections
from pathlib import Path


def cs(d):
    a = radians(d)
    return cos(a), sin(a)


def rect(a, b):
    return [[i * a / 2, j * b / 2] for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]


def polygon(n, r, start=0):
    return [[v * r for v in cs(start + 360 * i / n)] for i in range(n)]


def basis(normal="z", roll=0):
    # Rows are local X, Y and Z directions expressed in world coordinates.
    c, s = cs(roll)
    return {
        "z": [[c, s, 0], [-s, c, 0], [0, 0, 1]],
        "x": [[0, c, s], [0, -s, c], [1, 0, 0]],
        "y": [[c, 0, -s], [-s, 0, -c], [0, 1, 0]],
    }[normal]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def world(p, x, y, z=0):
    return [p["p"][i] + dot([x, y, z], a) for i, a in enumerate(zip(*p["basis"]))]


def spec(p):
    return {k: p[k] for k in ("outer", "h", "holes", "void", "color", "label")}


class Assembly:
    def __init__(self, code, title, subtitle, rev="A", slow=0.05):
        self.data = dict(
            code=code,
            title=title,
            subtitle=subtitle,
            rev=rev,
            unit="mm",
            slow=slow,
            groups={},
            drives={},
            parts=[],
            facts=[],
            checks=[],
            calc=[],
            limits=[],
            sources=[],
        )
        self.seq = collections.Counter()

    def group(self, key, name, desc, spread=(0, 0, 0)):
        assert key not in self.data["groups"]
        self.data["groups"][key] = dict(name=name, desc=desc, spread=list(spread))

    def rotate(self, key, axis, pivot, rpm):
        self.data["drives"][key] = dict(kind="rotate", axis=axis, pivot=list(pivot), rpm=rpm)

    def slide(self, key, axis, stroke, cpm, phase=0):
        self.data["drives"][key] = dict(kind="slide", axis=axis, stroke=stroke, cpm=cpm, phase=phase)

    def part(
        self,
        g,
        key,
        label,
        color,
        outer,
        h,
        p,
        normal="z",
        roll=0,
        holes=(),
        drive="",
        spread=None,
        void=None,
        axes=None,
    ):
        self.seq[key] += 1
        group = self.data["groups"][g]
        row = dict(
            id=f"{key}-{self.seq[key]:03d}",
            key=key,
            group=g,
            label=label,
            color=color,
            outer=outer,
            h=h,
            p=list(p),
            basis=axes if axes is not None else basis(normal, roll),
            holes=list(holes),
            drive=drive,
            spread=list(spread if spread is not None else group["spread"]),
            void=void,
        )
        self.data["parts"].append(row)
        return row

    def save(self, path):
        validate(self.data)
        dest = Path(path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("x", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
        return dest


def validate(d):
    def test(cond, why):
        if not cond:
            raise ValueError(why)

    def ident(s):
        return isinstance(s, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,46}", s)

    def vec(v, n=3):
        return (
            isinstance(v, (tuple, list))
            and len(v) == n
            and all(type(x) in (int, float) and isfinite(x) for x in v)
        )

    def loop(v):
        return (
            isinstance(v, (tuple, list))
            and len(v) >= 3
            and all(vec(a, 2) for a in v)
            and abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(v, v[1:] + v[:1]))) > 1e-8
        )

    test(ident(d["code"]) and d["unit"] == "mm", "code 或单位错误")
    test(d["groups"] and d["parts"] and d["slow"] > 0, "缺少分组、实体或时间倍率")
    for g in d["groups"]:
        test(ident(g), "组标识非法")
    for k, m in d["drives"].items():
        test(ident(k) and m["axis"] in ("x", "y", "z"), "运动轴错误")
        test(
            (m["kind"] == "rotate" and vec(m["pivot"]) and isfinite(m["rpm"]))
            or (m["kind"] == "slide" and m["cpm"] > 0 and vec([m["stroke"], m["cpm"], m["phase"]])),
            "运动参数错误",
        )
    ids = set()
    keys = {}
    for p in d["parts"]:
        i = p["id"]
        key = p["key"]
        test(ident(i) and ident(key) and i.lower() not in ids, "ID 重复或非法 " + i)
        ids.add(i.lower())
        test(
            p["group"] in d["groups"] and (not p["drive"] or p["drive"] in d["drives"]), "引用缺失 " + i
        )
        test(
            re.fullmatch(r"#[0-9a-fA-F]{6}", p["color"]) and vec(p["p"]) and vec(p["spread"]),
            "位置或颜色错误 " + i,
        )
        a, b, c = p["basis"]
        test(
            all(vec(v) and abs(dot(v, v) - 1) < 1e-7 for v in (a, b, c))
            and all(abs(dot(i, j)) < 1e-7 for i, j in ((a, b), (a, c), (b, c)))
            and dot(cross(a, b), c) > 0.99999999,
            "非正交右手系 " + i,
        )
        o = p["outer"]
        test(
            isfinite(p["h"])
            and p["h"] > 0
            and ((type(o) in (int, float) and isfinite(o) and o > 0) or loop(o)),
            "外轮廓或厚度错误 " + i,
        )
        test(
            all(vec(v) and v[2] > 0 for v in p["holes"]) and (p["void"] is None or loop(p["void"])),
            "孔格式错误 " + i,
        )
        test(
            keys.setdefault(key.lower(), (key, spec(p))) == (key, spec(p)),
            "同一图号出现不同几何、名称或配色 " + key,
        )
    for ck in d["checks"]:
        test(
            all(g in d["groups"] for g in ck["groups"])
            and ck["rule"] in (">=", "<=", ">", "<")
            and vec([ck["value"], ck["limit"]], 2),
            "校核条目不合法",
        )
        test(ck.get("view", "iso") in ("front", "side", "iso"), "未识别的检查视角")
    test(all(g in d["groups"] for g in d.get("flow", [])), "传动路径含不存在的组")
    if "trial" in d:
        t = d["trial"]
        test(
            isinstance(t["index"], int)
            and 0 <= t["index"] < len(d["checks"])
            and t["axis"] in ("x", "y", "z")
            and t["group"] in d["groups"]
            and isfinite(t["delta"]),
            "对照工况错误",
        )
    json.dumps(d, allow_nan=False)


def passed(c):
    a, b = c["value"], c["limit"]
    return {">=": a >= b, "<=": a <= b, ">": a > b, "<": a < b}[c["rule"]]


def read(path):
    d = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    validate(d)
    return d
