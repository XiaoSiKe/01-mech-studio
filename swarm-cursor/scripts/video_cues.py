"""Local-only video metadata, change-guided paths and review of the composited stills."""

import json, math


def source_frame(cap, sec):
    import cv2

    cap.set(cv2.CAP_PROP_POS_MSEC, sec * 1000)
    ok, img = cap.read()
    if not ok:
        raise ValueError(f"无法解码 {sec:g} 秒的源画面")
    return img


def composite(source, sec, frame, cfg):
    import cv2, numpy as np

    cap = cv2.VideoCapture(str(source))
    try:
        im = source_frame(cap, sec)
    finally:
        cap.release()
    base = cv2.resize(im, (cfg["width"], cfg["height"]), interpolation=cv2.INTER_AREA)
    top = cv2.imdecode(np.frombuffer(frame, dtype=np.uint8), cv2.IMREAD_UNCHANGED)
    if top.shape[2] == 3:
        return frame
    a = top[:, :, 3:4].astype("float32") / 255
    out = (a * top[:, :, :3] + (1 - a) * base).round().astype("uint8")
    return cv2.imencode(".png", out)[1].tobytes()


def guide(cap, duration):
    import cv2, numpy as np

    # Pick moving edges in the working view. Stable regions fall back to their contours.
    def gray(t):
        rgb = source_frame(cap, min(t, duration * 0.975))
        return cv2.cvtColor(
            cv2.resize(rgb, (512, 288), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY
        )

    n = max(1, math.ceil(duration / 2.7))
    cues = []
    for k in range(n):
        a = k * duration / n
        b = (k + 1) * duration / n
        v = [gray(a + (b - a) * r) for r in [0.12, 0.43, 0.72, 0.89]]
        edges = cv2.Canny(v[2], 40, 110)
        motion = np.maximum.reduce([cv2.absdiff(x, y) for x, y in zip(v, v[1:])])
        high = cv2.dilate((motion > 18).astype("uint8"), np.ones((11, 11), "uint8"))
        if np.count_nonzero(edges * high) > 200:
            edges *= high
        edges[:43] = 0
        edges[:, :69] = 0
        edges[:, 495:] = 0
        edges[272:] = 0
        paths = []
        cs = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)[0]
        for cont in sorted(cs, key=len, reverse=True)[:24]:
            if len(cont) < 10:
                break
            pts = cont.reshape(-1, 2).astype(float)
            if any(
                np.linalg.norm(pts.mean(0) - m) < 14 for m in (np.mean(p, 0) * [512, 288] for p in paths)
            ):
                continue
            paths.append((pts[:: max(1, len(pts) // 46)] / [512, 288]).round(5).tolist())
            if len(paths) >= 9:
                break
        if not paths:
            continue
        cues.append(dict(start=a, end=b, paths=paths, burst=not cues, gather=k == n - 1))
    if not cues:
        raise ValueError("没有找到可跟随的边缘，请给 --cues 指定关键操作。")
    return cues


def normalize(cues, duration, count):
    def pt(p):
        return (
            isinstance(p, list)
            and len(p) == 2
            and all(type(x) in [float, int] and 0 <= x <= 1 for x in p)
        )

    prev = 0
    if not isinstance(cues, list) or not cues:
        raise ValueError("需要至少一个有效时间段")
    for i, x in enumerate(cues):
        if not prev <= x["start"] < x["end"] <= duration + 0.002:
            raise ValueError(f"第 {i + 1} 段超出源视频或与上一段重叠")
        x.setdefault("origin", [0.55, 0.52])
        x.setdefault("count", count)
        if (
            not pt(x["origin"])
            or not x["paths"]
            or any(len(p) < 2 or not all(pt(q) for q in p) for p in x["paths"])
        ):
            raise ValueError("路径点要用 0–1 的 [x,y]，每条至少两个点")
        if type(x["count"]) != int or not 1 <= x["count"] <= count:
            raise ValueError("分段数量不能超过 --count")
        if not 0 <= x.get("loop", 0) <= 40:
            raise ValueError("loop 要在 0–40 之间")
        prev = x["end"]
    return cues


def prepare(a):
    import cv2

    cap = cv2.VideoCapture(str(a.source))
    try:
        w, h, f, n = (
            cap.get(k)
            for k in (
                cv2.CAP_PROP_FRAME_WIDTH,
                cv2.CAP_PROP_FRAME_HEIGHT,
                cv2.CAP_PROP_FPS,
                cv2.CAP_PROP_FRAME_COUNT,
            )
        )
        if min(w, h, f, n) <= 0 or not all(map(math.isfinite, [w, h, f, n])):
            raise ValueError("无法确定源视频尺寸与时长")
        duration = n / f
        cues = normalize(
            json.loads(a.cues.read_text(encoding="utf-8-sig")) if a.cues else guide(cap, duration),
            duration,
            a.count,
        )
        if a.save_cues:
            with a.save_cues.open("x", encoding="utf8") as out:
                json.dump(cues, out, ensure_ascii=False, indent=2)
        return dict(
            width=a.width, height=2 * round(a.width * h / w / 2), duration=duration, clock=1, cues=cues
        )
    finally:
        cap.release()
