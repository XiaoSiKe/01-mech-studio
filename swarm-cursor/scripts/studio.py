#!/usr/bin/env python3
"""Single project entry. Run from any directory. Never write to an existing build."""

from pathlib import Path
import argparse, os, sys, json, shutil, subprocess, math, csv

sys.dont_write_bytecode = True
import runtime
from evidence import DESIGN, ROOT, proof, publish, read
from mechanism import passed, validate
from check import verify
from defense import compose

here = Path(__file__).resolve().parent


def execute(cmd):
    print("→", *(str(t) for t in cmd), flush=True)
    subprocess.run([str(v) for v in cmd], check=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})


def write(path, text):
    with path.open("x", encoding="utf8") as f:
        f.write(text)


def prepared(out):
    return read(out / "02 设计资料/assembly.json")


def standard(d):
    if d["code"] != "RT08":
        return False
    from tiller import design

    return d == json.loads(json.dumps(design().data))


def fmt(v):
    return f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, (int, float)) else str(v)


def guide(d, base):
    ev = proof(d)
    openq = d.get("limits") or ["载荷与真实工况仍需补充。"]
    lines = [
        "# " + d["title"] + " · 项目评审",
        "项目 " + d["code"] + "　版本 " + d["rev"],
        "## 设计问题",
        d.get("overview", d["subtitle"]),
        "## 方案与依据",
        "任务书给定条件和教学假设应分别核对。",
    ]
    lines.extend(f"- {k}　{v}" for k, v in d["facts"])
    for g in d["groups"].values():
        lines.extend(["### " + g["name"], g["desc"]])
    lines.append("## 计算与校核")
    for k, s in d["calc"]:
        lines.extend(["### " + k, s])
    for ck in d["checks"]:
        value = fmt(ck["value"]) + " " + ck["unit"]
        limit = ck["rule"] + " " + fmt(ck["limit"]) + " " + ck["unit"]
        lines.extend(
            [
                "### " + ck["name"],
                f"计算值 {value}，判据 {limit}。"
                + ("满足这一项条件。" if passed(ck) else "该项未满足，需修订。"),
                ck["desc"],
            ]
        )
    if ev:
        lines.append(
            f"从 {ev['instance']} 和 {ev['fixedID']} 的几何位置复算，名义余量 {ev['value']:.3f} mm。"
        )
        if ev["trial"]:
            lines.append(
                f"将基准沿 Z 轴移动 {ev['trial']:g} mm，假设工况的余量为 {ev['value'] + ev['trial']:.3f} mm。"
            )
    lines.append("## 已有证据")
    path = base / "04 CAD/inspection.json"
    if path.exists():
        r = json.loads(path.read_text())
        s = r["scan"]
        lines.append(
            f"STEP 回读 {r['n_step']} 个实体，回读检查"
            + ("通过。" if r["step_ok"] else "未通过。")
            + f"初始位置共有 {s['pairs_total']} 对，筛出 {s['candidates']} 对执行实体求交，记录 {len(s['intersections_mm3'])} 对重叠和 {len(s['unchecked'])} 对未算。"
        )
    else:
        lines.append("本次未读到静态干涉检查。")
    lines += [
        "初始位置检查不涵盖完整运动周期、装配公差或受力变形。Windows 原生装配与试验待验证。",
        "## 待验证项",
    ]
    lines += ["- " + x for x in openq]
    lines += ["## 依据", "\n".join("- " + x for x in d["sources"]) or "尚未记录来源。"]
    write(base / "02 设计资料/项目评审.md", "\n\n".join(lines) + "\n")


def advice(d, out, reviewed=None):
    folder = out / "06 导师汇报"
    folder.mkdir(exist_ok=True)
    examples = DESIGN.parent / "examples"
    if standard(d) and (out / "04 CAD/inspection.json").exists():
        shutil.copyfile(examples / "RT08-初版干涉记录.json", out / "04 CAD/初版干涉记录.json")
        if not reviewed:
            for name in ["开题与中期记录.md", "讲稿与答辩提问.md"]:
                shutil.copyfile(examples / name, folder / name)
            return
    prompt = [
        "# " + d["title"] + " · 导师讨论稿",
        "## 开题",
        "本课题要解决的问题是“" + d["subtitle"] + "”。",
        d.get("overview", ""),
        "## 本次可以展示",
    ]
    prompt.extend(
        "- " + p.name
        for p in sorted(out.iterdir())
        if p.name[:2] in ["01", "02", "03", "04", "05", "07", "08"]
    )
    prompt += ["## 仍需验证"] + ["- " + v for v in d["limits"]]
    prompt += [
        "## 导师反馈",
        "| 意见原文 | 涉及图号与参数 | 修改与复验 | 状态 |",
        "|---|---|---|---|",
        "|  |  |  |  |",
    ]
    write(folder / "开题与中期记录.md", "\n\n".join(prompt[:-3]) + "\n\n" + "\n".join(prompt[-3:]))
    plan = folder / "汇报.json"
    qs = ["# 讲稿与答辩追问"]
    talk = "老师好，今天介绍" + d["title"] + "。" + (d.get("overview") or d["subtitle"])
    if d.get("facts"):
        talk += " 本轮采用的参数为" + "、".join(k + " " + str(v) for k, v in d["facts"][:3]) + "。"
    if d.get("checks"):
        ck = d["checks"][0]
        talk += (
            " 请看原理推演中的复算位置。"
            + ck["name"]
            + "为 "
            + fmt(ck["value"])
            + " "
            + ck["unit"]
            + "。"
            + ck["desc"]
        )
    if d.get("limits"):
        talk += " " + d["limits"][0]
    qs += ["## 口头汇报", talk + " 下一步想和老师确认实际工况及验证办法。"]
    if plan.exists():
        for n, row in enumerate(json.loads(plan.read_text(encoding="utf-8-sig")), 1):
            qs += ["## " + str(n) + "　" + row["title"], row["notes"]]
    qs += [
        "## 答辩追问",
        "### 功能组如何传递运动或物料？",
        d.get("flowNote") or d.get("overview") or d["subtitle"],
    ]
    for ck in d["checks"]:
        qs += [
            "### 如何复算" + ck["name"] + "？",
            ck["desc"]
            + f" 计算值为 {fmt(ck['value'])} {ck['unit']}，要求 {ck['rule']} {fmt(ck['limit'])} {ck['unit']}。",
        ]
    qs += [
        "### 哪些情况仍不能下结论？",
        *d["limits"],
        "### 本人完成了哪些工作？",
        "按真实分工、建模版本、工具辅助记录和实测证据回答。",
    ]
    write(folder / "讲稿与答辩提问.md", "\n\n".join(qs))


def automatic(d, folder, stills):
    # A short, editable draft using the actual geometry, for curricula without a supplied template.
    rows = []

    def add(t, title, lead, main, detail, image, notes):
        rows.append(
            dict(
                type=t,
                title=title,
                lead=lead,
                main=main,
                detail=detail,
                image=image + ".png",
                notes=notes,
            )
        )

    def short(s, n=15):
        s = str(s).strip()
        return s if len(s) <= n else s[: n - 1] + "…"

    def lines(s, n=14, maxn=3):
        s = short(s.replace("\n", ""), n * maxn)
        return "\n".join(s[i : i + n] for i in range(0, len(s), n))

    name = d["title"]
    caption = d.get("overview") or d["subtitle"]
    add(
        "cover",
        short(name, 8),
        short(d["subtitle"], 18),
        "机械结构阶段汇报",
        d["code"] + "   /   " + d["rev"],
        "assembly",
        name + "。" + caption,
    )
    add(
        "wide",
        "主要部件怎样装到一起？",
        f"{len(d['groups'])} 个功能组",
        lines("、".join(g["name"] for g in d["groups"].values())),
        f"共 {len(d['parts'])} 个实体实例。\n数量按展示模型统计。",
        "exploded",
        "分解图表示设计位置与结构层次。" + caption,
    )
    if d.get("flow"):
        add(
            "wide",
            "从输入追到输出",
            "工作原理",
            lines(" → ".join(d["groups"][k]["name"] for k in d["flow"])),
            lines(caption),
            "power",
            d.get("flowNote") or caption,
        )
    for ck in d["checks"]:
        add(
            "close",
            short(ck["name"], 18),
            fmt(ck["value"]) + " " + ck["unit"],
            lines(ck["desc"]),
            f"判据 {ck['rule']} {fmt(ck['limit'])} {ck['unit']}\n"
            + ("满足此项条件。" if passed(ck) else "当前方案需要修改。"),
            "front",
            ck["name"] + "。" + ck["desc"] + " 详见校核判据表。",
        )
    limit = " ".join(d["limits"]) or "缺少实际工况与验证资料。"
    add(
        "wide",
        "还需要验证什么？",
        "下一步验证",
        lines(limit),
        "先确认工况及验收标准，\n再安排试验。",
        "assembly",
        limit,
    )
    folder.mkdir(exist_ok=True)
    write(folder / "汇报.json", json.dumps(rows, ensure_ascii=False, indent=2))
    compose(rows, stills, folder / "汇报草稿.pptx")


def finish(out, seconds=36, fps=60, width=1920, video=None, narration=None, reviewed=None, options=()):
    d = prepared(out)
    folder = out / "08 机械推演"
    if folder.exists():
        raise FileExistsError("已有推演，请保留原版本并在新目录生成")
    verify(out)
    publish(d, folder)
    cmd = [
        shutil.which("视频渲染") or sys.executable,
        "-B",
        here / "swarm_cursor.py",
        "project",
        "--source",
        out / "02 设计资料/assembly.json",
        "--width",
        width,
        "--fps",
        fps,
        "--seconds",
        seconds,
    ]
    execute(cmd + ["--no-brand", "--html", folder / "装配与原理推演.html"])
    guide(d, out)
    advice(d, out, reviewed)
    ev = proof(d)
    beats = [
        (0.24, "光标分裂"),
        (1.62, "投影轮廓"),
        (3.78, "分解位置"),
        (5.54, "扫光入场"),
        (7.92, "传递路径"),
        (10.5, "切入局部"),
        (13.48, "复算位置"),
        (15.44, "假设工况" if ev and ev["trial"] else "极限位置"),
        (18.74, "回到整机"),
    ]
    sys.path.insert(0, str(ROOT / "modules/geo/scripts"))
    from motion import frame_at

    with (folder / "镜头锚点.csv").open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["事件", "秒", "帧号从零起", "项目代号", "版本"])
        for t, k in beats:
            w.writerow(
                [k, round(t * seconds / 20, 4), frame_at(t * seconds / 20, fps), d["code"], d["rev"]]
            )
    if narration:
        execute(
            [
                sys.executable,
                "-B",
                ROOT / "modules/film/scripts/timeline.py",
                narration,
                "--out",
                folder,
                "--fps",
                fps,
            ]
        )
    if video:
        execute(
            cmd + ["--out", video] + list(options) + (["--narration", narration] if narration else [])
        )
    audit(out)


def audit(out):
    verify(out)
    d = prepared(out)
    folder = out / "08 机械推演"
    ev = proof(d)
    pack = json.loads((folder / "推演依据.json").read_text(encoding="utf8"))
    if pack["code"] != d["code"] or pack["revision"] != d["rev"] or pack["checks"] != d["checks"]:
        raise ValueError("推演项目标识或判据不同")

    def eq(a, b):
        if isinstance(a, dict):
            return isinstance(b, dict) and a.keys() == b.keys() and all(eq(a[k], b[k]) for k in a)
        if isinstance(a, list):
            return isinstance(b, list) and len(a) == len(b) and all(eq(x, y) for x, y in zip(a, b))
        if type(a) in [float, int]:
            return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)
        return a == b

    if pack["limits"] != d["limits"] or pack["sources"] != d["sources"]:
        raise ValueError("工况边界或来源有差异")
    if not eq(ev, pack["evidence"]):
        raise ValueError("复算量或测点有差异")
    page = (folder / "装配与原理推演.html").read_text(encoding="utf8")
    embedded = json.JSONDecoder().raw_decode(page.split("const G=", 1)[1])[0]
    if embedded["assembly"] != d or not eq(embedded["analysis"], ev):
        raise ValueError("推演网页与参数不一致")
    if ev:
        with (folder / "几何对照.csv").open(encoding="utf-8-sig") as f:
            rows = list(csv.DictReader(f))
        if len(rows) != 1 + bool(ev["trial"]):
            raise ValueError("对照工况数量不同")
        for i, r in enumerate(rows):
            delta = ev["trial"] if i else 0
            value = ev["value"] + delta
            status = "满足" if passed({**ev, "value": value}) else "未满足"
            if (
                r["运动件"] != ev["instance"]
                or r["参照件"] != ev["fixedID"]
                or r["单位"] != "mm"
                or r["位置"] != ("假设工况" if i else "设计位置")
                or r["判定"] != status
                or not math.isclose(float(r["参照件偏移 mm"]), delta, rel_tol=0, abs_tol=5.1e-6)
                or r["条件"] != ev["rule"]
                or float(r["阈值"]) != ev["limit"]
                or not math.isclose(float(r["复算量"]), value, rel_tol=0, abs_tol=1e-6)
            ):
                raise ValueError("对照表与几何复算不同")
        if ev["kind"] == "radial":
            with (folder / "刀尖回转轨迹.csv").open(encoding="utf-8-sig") as f:
                track = list(csv.reader(f))[1:]
            if len(track) != 361:
                raise ValueError("回转轨迹缺少采样点")
            for i, row in enumerate(track):
                a = math.radians(i)
                z = ev["radius"] * math.cos(a)
                expected = [
                    i,
                    -ev["radius"] * math.sin(a),
                    z,
                    ev["height"] - z,
                    ev["height"] - z + ev["trial"],
                ]
                if len(row) != 5 or any(
                    not math.isclose(float(v), n, abs_tol=1e-6, rel_tol=0) for v, n in zip(row, expected)
                ):
                    raise ValueError(f"回转轨迹在 {i}° 处不同")
    with (folder / "镜头锚点.csv").open(encoding="utf-8-sig") as f:
        events = list(csv.DictReader(f))
    last = -1
    for event in events:
        frame = int(event["帧号从零起"])
        if (
            event["项目代号"] != d["code"]
            or event["版本"] != str(d["rev"])
            or frame < last
            or abs(frame - float(event["秒"]) * embedded["fps"]) > 0.51
        ):
            raise ValueError("镜头时间或版本不一致")
        last = frame
    if not events:
        raise ValueError("缺少镜头锚点")
    print("项目标识、几何复算、校核表与推演网页一致。")


def main():
    p = argparse.ArgumentParser(description="机械结构、CAD、推演、汇报统一入口")
    p.add_argument("action", choices=["build", "finish", "check", "doctor"])
    p.add_argument("out", type=Path, nargs="?", help="工程目录")
    p.add_argument("--json", action="store_true", help="以 JSON 输出环境诊断")
    p.add_argument("--version", action="version", version=runtime.VERSION)
    p.add_argument("--silent", action="store_true", help="不合成机械音效")
    brand = p.add_mutually_exclusive_group()
    brand.add_argument("--no-brand", action="store_true")
    brand.add_argument("--brand-dir", type=Path)
    src = p.add_mutually_exclusive_group()
    src.add_argument("--example", choices=["tiller", "slide", "coupling"])
    src.add_argument("--input", type=Path)
    p.add_argument("--stroke", type=float, help="滑台行程，mm")
    p.add_argument("--rate", type=float, help="滑台每分钟往复次数")
    p.add_argument("--stations", type=int, help="旋耕机刀组数量")
    p.add_argument("--rpm", type=float, help="旋耕机输入转速，r/min")
    p.add_argument("--paint", help="联轴器法兰漆色，#RRGGBB")
    p.add_argument("--diameter", type=float, help="联轴器法兰外径，mm")
    p.add_argument("--bore", type=float, help="联轴器轴孔直径，mm")
    p.add_argument("--pitch", type=float, help="联轴器螺栓分布圆直径，mm")
    p.add_argument("--bolts", type=int, help="联轴器螺栓组数")
    p.add_argument("--cad", action="store_true")
    p.add_argument("--full", action="store_true", help="CAD、Blender、插图、汇报")
    p.add_argument("--cad-python")
    p.add_argument("--blender")
    p.add_argument("--report", type=Path)
    p.add_argument("--video", type=Path)
    p.add_argument("--narration", type=Path)
    p.add_argument("--fps", type=int, default=60)
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--seconds", type=float, default=36)
    a = p.parse_args()
    if a.action == "doctor":
        return runtime.doctor(a.cad_python, a.blender, a.json)
    if a.json:
        p.error("--json 只用于 doctor")
    if not a.out:
        p.error("请指定工程目录")
    out = a.out.resolve()
    if not (1 <= a.fps <= 120 and 320 <= a.width <= 7680 and a.width % 2 == 0 and 1 < a.seconds <= 600):
        p.error("帧率、宽度或时长不合法")
    params = {
        k: getattr(a, k)
        for k in ["stroke", "rate", "stations", "rpm", "diameter", "pitch", "bore", "bolts", "paint"]
        if getattr(a, k) is not None
    }
    allowed = {
        "slide": {"stroke", "rate"},
        "tiller": {"stations", "rpm"},
        "coupling": {"diameter", "pitch", "bore", "bolts", "rpm", "paint"},
    }.get(a.example, set())
    if set(params) - allowed or (params and a.action != "build"):
        p.error("参数与样例不匹配，请查看 --help 中的滑台、旋耕机与联轴器选项")
    if a.action == "check":
        return audit(out)
    if a.video and a.video.exists():
        p.error("指定的视频已存在，请使用新路径")
    options = [] if a.silent else ["--fx"]
    if a.no_brand:
        options += ["--no-brand"]
    if a.brand_dir:
        options += ["--brand-dir", a.brand_dir]
    if a.video and a.video.suffix.lower() != ".mp4":
        p.error("视频应保存为 MP4")
    if a.narration and not a.narration.is_file():
        p.error("未找到剪辑表")
    if a.action == "build":
        if out.exists():
            p.error("构建目录已存在，请用新路径")
        if not (a.example or a.input):
            p.error("请给出 --input 或 --example")
        if a.report and not a.full:
            p.error("汇报使用本次渲染，请加 --full")
        if a.example:
            from importlib import import_module

            if "stations" in params:
                params["n"] = params.pop("stations")
            d = import_module(a.example).design(**params).data
            d = json.loads(json.dumps(d, ensure_ascii=False))
        else:
            d = read(a.input)
        validate(d)
        proof(d)
        import tempfile

        with tempfile.TemporaryDirectory(prefix="swarm-design-") as td:
            src = Path(td) / "input.json"
            write(src, json.dumps(d, ensure_ascii=False))
            interpreter = runtime.cad_python(a.cad_python) if a.full or a.cad else sys.executable
            if not interpreter:
                p.error(
                    "未找到 CadQuery 和 ezdxf，请先运行 doctor 或设置 --cad-python。基础构建可省略 --cad 和 --full。"
                )
            cmd = [interpreter, "-B", DESIGN / "build.py", out, "--input", src]
            if a.full or a.cad:
                cmd += ["--cad"]
            if a.blender or a.full:
                blender = runtime.blender(a.blender)
                if not blender:
                    p.error("未找到 Blender，请传 --blender 指向可执行文件。")
                cmd += ["--blender", blender]
            if a.full:
                cmd += ["--stills"]
                if a.report:
                    cmd += ["--report", a.report]
                elif standard(d):
                    cmd += ["--report", DESIGN.parent / "examples/RT08.json"]
            execute(cmd)
        if a.full and not (out / "06 导师汇报").exists():
            automatic(d, out / "06 导师汇报", out / "05 Blender/插图")
    elif any([a.input, a.example, a.full, a.cad, a.blender]):
        p.error("finish 只接续同版构建目录，不更换参数源")
    finish(out, a.seconds, a.fps, a.width, a.video, a.narration, a.report, options)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f"机械工坊 · {exc}")
