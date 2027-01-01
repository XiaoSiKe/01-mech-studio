"""Validate one caption/action per cue and export SRT and an editing sheet."""

import argparse
import csv
import json
import math
from pathlib import Path
import sys
import wave


def ms(value):
    if isinstance(value, bool) or not isinstance(value, (float, int)) or not math.isfinite(value):
        raise ValueError("时间必须是有限数字（秒）")
    return round(value * 1000)


def stamp(t):
    sec, milli = divmod(t, 1000)
    minute, sec = divmod(sec, 60)
    hour, minute = divmod(minute, 60)
    return f"{hour:02}:{minute:02}:{sec:02},{milli:03}"


def parse(source, fps):
    data = json.loads(source.read_text(encoding="utf-8-sig"))
    if not isinstance(data, list) or not data:
        raise ValueError("需要非空的 JSON 数组")
    previous = 0
    srt, rows = [], []
    frame = lambda t: (t * fps + 500) // 1000
    for i, cue in enumerate(data, 1):
        try:
            if not isinstance(cue, dict):
                raise ValueError("请使用对象表示一条字幕")
            for key in ("text", "shot", "action"):
                if not isinstance(cue.get(key), str) or not cue[key].strip():
                    raise ValueError(f"缺少文字字段 {key}")
            start, end = ms(cue["start"]), ms(cue["end"])
            text = " ".join(cue["text"].split())
            if start < previous or frame(end) <= frame(start):
                raise ValueError("时间重叠、为负或不足一帧")
            at = ""
            if "at" in cue:
                t = ms(cue["at"])
                if not start <= t < end:
                    raise ValueError("关键动作落在本条时间段外")
                at = min(frame(end) - 1, frame(t))
            if "voice" in cue:
                f = (source.parent / cue["voice"]).resolve()
                f.relative_to(source.parent.resolve())
                with wave.open(str(f), "rb") as vf:
                    duration = vf.getnframes() * 1000 / vf.getframerate()
                    if duration > end - start + 1:
                        raise ValueError(f"声音比画面长 {(duration - end + start) / 1000:.2f} 秒")
            if start - previous > 1500:
                print(f"提示：第 {i} 条前有超过 1.5 秒无字幕，请核对留白。")
            if len(text.replace(" ", "")) * 1000 / (end - start) > 7:
                print(f"提示：第 {i} 条阅读较快，请试读。")
            srt.append(f"{i}\n{stamp(start)} --> {stamp(end)}\n{text}\n")
            rows.append(
                [
                    i,
                    stamp(start),
                    stamp(end),
                    frame(start),
                    frame(end),
                    at,
                    cue["shot"],
                    cue["action"],
                    text,
                ]
            )
            previous = end
        except (KeyError, ValueError, TypeError, OSError, wave.Error, EOFError) as exc:
            raise ValueError(f"第 {i} 条有误：{exc}") from exc
    return srt, rows


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("--fps", type=int, default=30, choices=range(1, 121), metavar="FPS")
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    srt, rows = parse(args.source, args.fps)
    args.out.mkdir(exist_ok=True, parents=True)
    subtitle, table = args.out / "captions.srt", args.out / "edit.csv"
    if subtitle.exists() or table.exists():
        raise ValueError("输出已存在，换一个 --out 目录即可")

    def cell(v):
        if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")):
            return "'" + v
        return v

    with subtitle.open("x", encoding="utf-8") as handle:
        handle.write("\n".join(srt))
    with table.open("x", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(["序", "起", "止", "起始帧", "结束帧（不含）", "关键帧", "景别", "动作", "字幕"])
        writer.writerows([cell(v) for v in row] for row in rows)
    print(f"{len(rows)} 条字幕，末条结束于 {rows[-1][2]}。输出目录 {args.out}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(2)
