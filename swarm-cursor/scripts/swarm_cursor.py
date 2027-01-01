#!/usr/bin/env python3
"""Deterministic local player, frame inspection and export for swarm-cursor."""

from __future__ import annotations
import argparse, base64, json, os, secrets, shutil, subprocess, sys, tempfile, threading, time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "assets"
sys.dont_write_bytecode = True
import runtime


def cli():
    p = argparse.ArgumentParser(description="SW 群光标演示片 · 演示 / 真实几何 / 录屏叠加")
    p.add_argument("mode", choices=["demo", "model", "overlay", "project"])
    p.add_argument("--source", type=Path, help="本地 STEP / STP / GLB / STL 或录屏")
    p.add_argument("--cues", type=Path, help="录屏时间段与轨迹 JSON")
    p.add_argument("--save-cues", type=Path, help="保存可编辑的录屏路径，使用新文件")
    p.add_argument("--out", type=Path, help="导出 .mp4")
    p.add_argument("--html", type=Path, help="生成本地可拖动进度的 .html")
    p.add_argument("--frames", type=Path, help="输出检查 PNG 的文件夹")
    p.add_argument("--at", type=float, nargs="+", help="按秒指定取帧时刻")
    p.add_argument("--width", type=int, default=1920)
    p.add_argument("--fps", type=int, default=60)
    p.add_argument("--seconds", type=float, default=20, help="演示 / 模型正文秒数")
    p.add_argument("--count", type=int, default=48)
    p.add_argument("--size", type=float, default=1)
    p.add_argument("--trail", type=float, default=1)
    p.add_argument("--seed", type=int, default=17)
    p.add_argument("--paint", default="#006276", help="漆面色，#RRGGBB")
    p.add_argument("--up", choices=["y", "z", "x"], help="模型向上轴，STEP/STL 默认 z，GLB 默认 y")
    p.add_argument("--yaw", type=float, default=0, help="模型绕竖轴旋转角度")
    p.add_argument("--title", help="模型文件显示名")
    p.add_argument("--no-brand", action="store_true", help="无署名的技术测试或按要求使用")
    p.add_argument("--brand-dir", type=Path, help="可选署名目录，含 logo.png 和 outro.png")
    p.add_argument("--tail", type=float, default=2.0, help="品牌片尾秒数")
    p.add_argument("--narration", type=Path, help="带相对 WAV 路径的剪辑表 JSON，写入旁白和可选字幕轨")
    p.add_argument("--fx", action="store_true", help="添加与演示动作同步的原创非音乐音效")
    p.add_argument("--chrome", type=Path)
    p.add_argument("--cad-python", type=Path)
    p.add_argument("--force", action="store_true", help="允许覆盖已检查过的本次导出")
    a = p.parse_args()
    if not (a.out or a.html or a.frames):
        p.error("至少选用 --html / --out / --frames")
    if a.out and a.out.suffix.lower() != ".mp4":
        p.error("导出路径请用 .mp4")
    if a.html and a.html.suffix.lower() != ".html":
        p.error("交互播放器路径请用 .html")
    if a.mode == "demo" and a.source:
        p.error("演示模式固定使用双级减速器，导入素材请选 model 或 overlay")
    if a.mode != "demo" and (not a.source or not a.source.is_file()):
        p.error("缺少 --source 本地文件")
    if a.mode == "overlay" and (a.html or a.fx or a.narration):
        p.error("录屏按原画面和原声合成，仅支持 MP4 或取帧")
    if a.mode != "overlay" and (a.cues or a.save_cues):
        p.error("轨迹参数只用于录屏")
    if a.no_brand and a.brand_dir:
        p.error("署名选项冲突")
    if a.narration and not a.out:
        p.error("旁白需要 --out 指定 MP4 文件")
    if a.html and a.out and a.html.resolve() == a.out.resolve():
        p.error("输出文件名重复")
    if a.frames and not a.at:
        a.at = (
            [0.52, 1.66, 2.81, 4.5, 6.8, 7.98, 9.38, 11.51, 12.49, 15, 19.85]
            if a.mode != "overlay"
            else [0]
        )
    if a.at and not a.frames:
        p.error("--at 需要 --frames")
    if not (
        1 <= a.count <= 144
        and 1 <= a.fps <= 120
        and 0.1 <= a.size <= 3
        and 0 <= a.trail <= 3
        and 320 <= a.width <= 7680
        and a.width % 2 == 0
        and 1 < a.seconds <= 600
        and 0 <= a.tail <= 20
    ):
        p.error("检查宽度、帧率、时长或光标参数")
    if (
        len(a.paint) != 7
        or a.paint[0] != "#"
        or any(v not in "0123456789abcdefABCDEF" for v in a.paint[1:])
    ):
        p.error("漆面色需要 #RRGGBB")
    if a.frames and a.mode != "overlay" and "--at" not in sys.argv:
        a.at = [round(t * a.seconds / 20, 4) for t in a.at]
    return a


def chrome(a):
    return runtime.chrome(a.chrome) or die("需要 Chrome / Chromium，使用 --chrome 设置路径")


def die(msg):
    raise SystemExit(msg)


def output(a, f):
    f = f.absolute()
    if a.source and f.resolve() == a.source.resolve():
        die("输出不能覆盖源素材")
    if f.exists() and not a.force:
        die(f"已存在，请选新文件名或核对后加 --force：{f}")
    f.parent.mkdir(exist_ok=True, parents=True)
    return f


def encode_model(a, tmp):
    source = a.source
    ext = source.suffix.lower()[1:]
    if ext in ["step", "stp"]:
        target = tmp / "parts.bin"
        py = runtime.cad_python(a.cad_python, drawings=False)
        if not py:
            die("导入 STEP 需要 CadQuery，可用 --cad-python 设置解释器。")
        subprocess.run([str(py), "-B", str(HERE / "step_mesh.py"), str(source), str(target)], check=True)
        ext = "step"
        source = target
    elif ext not in ["glb", "stl"]:
        die("请用 STEP、STP、非压缩自包含 GLB 或 STL。SLDASM/SLDPRT 先由原软件导出。")
    return dict(
        fmt=ext,
        payload=base64.b64encode(source.read_bytes()).decode(),
        up=a.up or ("y" if ext == "glb" else "z"),
        yaw=a.yaw,
    )


def settings(a, tmp):
    h = round(a.width * 9 / 32) * 2
    tint = int(a.paint[1:], 16)
    lip = sum(min(((tint >> s) & 255) + d, 255) << s for s, d in zip([16, 8, 0], [0, 13, 15]))
    conf = dict(
        mode=a.mode,
        width=a.width,
        height=h,
        duration=a.seconds,
        clock=20 / a.seconds,
        fps=a.fps,
        seed=a.seed,
        count=a.count,
        size=a.size,
        trail=a.trail,
        paint=tint,
        lip=lip,
        tail=0,
        logo=None,
        outro=None,
        name=a.title or (a.source.stem if a.source else "二级斜齿圆柱齿轮减速器"),
    )
    if not a.no_brand:
        try:
            logo, outro = runtime.brand_files(a.brand_dir, tail=bool(a.tail))
        except ValueError as e:
            die(str(e))
        if logo:
            conf.update(logo=logo, outro=outro, tail=a.tail if outro else 0)
    if a.mode == "project":
        from evidence import read, proof

        design = read(a.source)
        conf.update(
            assembly=design, analysis=proof(design), name=design["title"], fmt="json", up="z", yaw=0
        )
    if a.mode == "model":
        conf.update(encode_model(a, tmp))
    if a.mode == "overlay":
        from video_cues import prepare

        conf.update(prepare(a))
    if a.at and any(not 0 <= s < conf["duration"] + conf["tail"] for s in a.at):
        die("取帧时刻超出时间线")
    if a.narration:
        sys.path.insert(0, str(HERE.parent / "modules/film/scripts"))
        from timeline import parse

        srt, rows = parse(a.narration, a.fps)
        data = json.loads(a.narration.read_text(encoding="utf-8-sig"))
        if data[-1]["end"] > conf["duration"] or not any(x.get("voice") for x in data):
            die("旁白清单需要 WAV 和正文内的时间")
        (tmp / "captions.srt").write_text("\n".join(srt), encoding="utf8")
    return conf


def html(conf, export=False, times=None, folder=None):
    def asset(file):
        return (ASSETS / file).read_text(encoding="utf8")

    def media(key):
        f = conf[key]
        if not f:
            return None
        if export:
            return key + ".png"
        from urllib.parse import quote

        try:
            return quote(os.path.relpath(f, folder).replace(os.sep, "/"), safe="/.-_")
        except ValueError:
            return f.as_uri()  # Different Windows volumes.

    data = json.dumps(
        dict(conf, exporting=export, times=times, logo=media("logo"), outro=media("outro")),
        ensure_ascii=False,
        allow_nan=False,
    ).replace("<", r"\u003c")
    js = [
        "const G=" + data + ";",
        "const floorShader=" + json.dumps(asset("floor.glsl")) + ";",
        "const contactShader=" + json.dumps(asset("contact.glsl")) + ";",
    ]
    files = ["base.js", "swarm.js"]
    if conf["mode"] != "overlay":
        files += ["cad.js", "reducer.js", "plan.js", "orbit.js"]
        if conf["mode"] in ("model", "project"):
            files += ["model.js"]
        if conf["mode"] == "project":
            files += ["project.js"]
    files += ["player.js"]
    js += [asset(f) for f in files]
    return (
        asset("player.html")
        .replace(
            "/*@LIB@*/",
            ("/*" + asset("three-LICENSE") + "*/\n" + asset("three-r174.min.js"))
            if conf["mode"] != "overlay"
            else "",
        )
        .replace("/*@APP@*/", "\n".join(js))
        .encode()
    )


def render(a, conf, tmp, times, accept):
    # The page sees only two explicitly mapped brand resources and its own frames.
    page = html(conf, True, times)
    prefix = "/" + secrets.token_hex(15) + "/"
    n = len(times) if times else round((conf["duration"] + conf["tail"]) * conf["fps"])
    event = threading.Event()
    started = time.monotonic()
    state = dict(next=0, err="", last=started)

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, status=200, data=b"", mime="text/plain"):
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; img-src 'self' data: blob:; worker-src blob:;",
            )
            self.end_headers()
            if data:
                self.wfile.write(data)

        def do_GET(self):
            if self.path == prefix:
                return self.reply(200, page, "text/html; charset=utf-8")
            for key in ["logo", "outro"]:
                if self.path == prefix + key + ".png" and conf[key]:
                    return self.reply(200, conf[key].read_bytes(), "image/png")
            self.reply(404)

        def do_POST(self):
            if not self.path.startswith(prefix):
                return self.reply(404)
            k = self.path[len(prefix) :]
            length = int(self.headers.get("Content-Length", 0))
            if length > 96 * 1024 * 1024:
                return self.reply(413)
            data = self.rfile.read(length)
            state["last"] = time.monotonic()
            if k == "log":
                print(data.decode("utf8", "replace"), flush=True)
            elif k == "done":
                if state["next"] != n:
                    state["err"] = "导出帧数不符"
                self.reply()
                event.set()
                return
            elif k == "fail":
                state["err"] = data.decode("utf8", "replace")
                event.set()
            elif k == "frame/" + str(state["next"]) and state["next"] < n:
                try:
                    accept(state["next"], data)
                except Exception as e:
                    state["err"] = str(e)
                    event.set()
                    return self.reply(500)
                state["next"] += 1
                if state["next"] % 120 == 0 or state["next"] == n:
                    print(f"{state['next']}/{n}   {time.monotonic() - started:.1f} s", flush=True)
            else:
                return self.reply(400)
            self.reply()

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    log = tmp / "browser.log"
    cmd = [
        chrome(a),
        "--headless=new",
        "--enable-gpu",
        "--disable-background-timer-throttling",
        "--disable-background-networking",
        "--disable-component-update",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--disable-dev-shm-usage",
        "--user-data-dir=" + str(tmp / "browser"),
        f"http://127.0.0.1:{server.server_port}{prefix}",
    ]
    with open(log, "wb") as fd:
        proc = subprocess.Popen(cmd, stderr=fd, stdout=fd)
        try:
            while not event.wait(0.45):
                if proc.poll() != None or time.monotonic() - state["last"] > 100:
                    state["err"] = "浏览器退出或渲染超时\n" + log.read_text(errors="replace")[-1800:]
                    break
        finally:
            proc.terminate()
            try:
                proc.wait(5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
            server.shutdown()
            server.server_close()
    if state["err"]:
        raise RuntimeError(state["err"])


def main():
    a = cli()
    with tempfile.TemporaryDirectory(prefix="swarm-cursor-") as td:
        tmp = Path(td)
        if a.out and not shutil.which("ffmpeg"):
            die("找不到 ffmpeg，请先运行 studio.py doctor")
        if a.out or a.frames:
            chrome(a)
        if a.out and (a.fx or a.narration) and not runtime.supports(sys.executable, "numpy", "scipy"):
            die("使用音效或旁白需在当前解释器中安装 numpy scipy。")
        if a.mode == "overlay" and not runtime.supports(sys.executable, "numpy", "cv2"):
            die("录屏叠加需要 numpy opencv-python-headless。")
        if a.out:
            output(a, a.out)
        if a.html:
            output(a, a.html)
        cfg = settings(a, tmp)
        if a.html:
            path = output(a, a.html)
            path.write_bytes(html(cfg, folder=path.parent))
            print(path, flush=True)
        if a.frames:
            paths = [output(a, a.frames / f"{s:07.3f}.png") for s in a.at]
            if len(set(paths)) != len(paths):
                die("取帧时间重复")

            def inspect(i, frame):
                if a.mode == "overlay" and a.at[i] < cfg["duration"]:
                    from video_cues import composite

                    frame = composite(a.source, a.at[i], frame, cfg)
                paths[i].write_bytes(frame)

            render(a, cfg, tmp, a.at, inspect)
        if a.out:
            dest = output(a, a.out)
            exe = shutil.which("ffmpeg") or die("找不到 ffmpeg")
            work = dest.with_name("." + dest.stem + "." + secrets.token_hex(5) + ".mp4")
            fps = cfg["fps"]
            dur = cfg["duration"]
            total = dur + cfg["tail"]
            cmd = [
                exe,
                "-nostdin",
                "-v",
                "error",
                "-f",
                "image2pipe",
                "-framerate",
                str(fps),
                "-vcodec",
                "png" if a.mode == "overlay" else "mjpeg",
                "-i",
                "pipe:0",
            ]
            if a.mode == "overlay":
                w, h = cfg["width"], cfg["height"]
                cmd += [
                    "-i",
                    str(a.source),
                    "-filter_complex",
                    f"[1:v]setpts=PTS-STARTPTS,fps={fps},scale={w}:{h},setsar=1,tpad=stop_mode=clone:stop_duration={cfg['tail'] + 0.1}[plate];[plate][0:v]overlay=0:0:shortest=1[out]",
                    "-map",
                    "[out]",
                    "-map",
                    "1:a?",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-af",
                    f"atrim=duration={dur},apad=whole_dur={total}",
                ]
            elif a.fx or a.narration:
                from foley import make

                make(tmp / "fx.wav", cfg, a.narration, a.fx)
                cmd += ["-i", str(tmp / "fx.wav")]
                if a.narration:
                    cmd += [
                        "-i",
                        str(tmp / "captions.srt"),
                        "-map",
                        "0:v",
                        "-map",
                        "1:a",
                        "-map",
                        "2:s",
                        "-c:s",
                        "mov_text",
                        "-metadata:s:s:0",
                        "language=zho",
                        "-disposition:s:0",
                        "0",
                    ]
                cmd += ["-c:a", "aac", "-b:a", "224k"]
            else:
                cmd += ["-an"]
            if a.mode != "overlay":
                cmd += [
                    "-vf",
                    "scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709",
                ]
            cmd += [
                "-t",
                str(round(total * fps) / fps),
                "-c:v",
                "libx264",
                "-preset",
                "fast",
                "-crf",
                "15",
                "-pix_fmt",
                "yuv420p",
                "-colorspace",
                "bt709",
                "-color_primaries",
                "bt709",
                "-color_trc",
                "bt709",
                "-movflags",
                "+faststart",
                str(work),
            ]
            try:
                with subprocess.Popen(cmd, stdin=subprocess.PIPE) as proc:
                    try:
                        render(a, cfg, tmp, None, lambda i, frame: proc.stdin.write(frame))
                    finally:
                        if not proc.stdin.closed:
                            proc.stdin.close()
                    if proc.wait():
                        raise RuntimeError("ffmpeg 编码失败")
                os.replace(work, dest)
                print(dest)
            finally:
                work.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
