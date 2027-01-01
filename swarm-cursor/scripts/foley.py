"""Short, original mechanical sound effects locked to the animation's timeline."""

import wave
import numpy as np
from scipy.signal import butter, sosfilt


def make(path, cfg, narration=None, fx=True):
    sr = 48000
    rng = np.random.default_rng(cfg["seed"])
    speed = cfg["clock"]
    mix = np.zeros((round(sr * (cfg["duration"] + cfg["tail"])), 2), float)

    def ticks(d):
        return np.arange(round(sr * d)) / sr

    def noise(t, low, high):
        x = sosfilt(
            butter(2, [low, high], btype="bandpass", fs=sr, output="sos"), rng.standard_normal(t.shape)
        )
        return x / (np.std(x) + 1e-9)

    def put(at, x, pan=0, gain=1):
        i = round(at * sr / speed)
        if i < 0:
            x = x[-i:]
            i = 0
        n = min(len(x), len(mix) - i)
        if n <= 0:
            return
        a = (np.asarray(pan) * 0.5 + 0.5) * np.pi / 2
        stereo = x[:, None] * np.stack((np.cos(a), np.sin(a)), axis=-1)
        mix[i : i + n] += gain * stereo[:n]

    def click(at, pan, gain, low=1750):
        t = ticks(0.089)
        base = low * rng.uniform(0.8, 1.13)
        x = 0.35 * noise(t, 1050, 8300) * np.exp(-t * 339)
        x += np.sin(6.283 * base * t) * np.exp(-t * 159) * 0.61 + np.sin(
            6.283 * base * 0.383 * t
        ) * np.exp(-t * 227)
        put(at, x, pan, gain)

    def hit(at, pan, gain, weight=1):
        t = ticks(0.57)
        x = noise(t, 80, 725) * np.exp(-t * 42) * 0.19 + noise(t, 1200, 9000) * np.exp(-t * 236) * 0.147
        x += 0.52 * np.sin(6.283 * (54 * weight * t - 0.84 * np.exp(-t * 91))) * np.exp(-t * 15)
        for f in (361, 638, 1384, 2933):
            x += 0.17 * np.sin(t * 6.283 * f * weight) * np.exp(-t * (20 + f / 195))
        put(at, x * np.minimum(t * 3200, 1), pan, gain)
        click(at + 0.024, pan, 0.12 * gain, 1340)

    def air(at, dur, gain, pan, bright=1.0):
        t = ticks(dur / speed)
        u = t / t[-1]
        env = np.sin(u * np.pi) ** 2
        x = noise(t, 80, 520) * 0.51 + noise(t, 730, 4410) * (0.09 + 0.106 * u) * bright
        put(at, x * env, (u - 0.5) * 1.8 * pan, gain)

    click(0.074, 0.13, 0.24)
    air(0.112, 0.485, 0.32, -0.53)
    hit(0.245, 0, 0.32, 1.4)
    for i in range(5):
        air(0.215 + i * 0.045, 0.32, 0.098, (-1) ** i, 1.54)
    for i in range(44):
        click(
            0.643 + i * 0.053 + rng.uniform(0, 0.026),
            rng.uniform(-0.9, 0.9),
            rng.uniform(0.063, 0.184),
            rng.uniform(1300, 3300),
        )
    for i in range(22):
        click(2.35 + 0.544 * (i / 22) ** 0.73, 0.52, 0.084, 1310)
    air(1.685, 0.43, 0.24, 0.7)
    hit(2.05, -0.25, 0.51)
    air(2.758, 0.587, 0.38, -1.0)
    hit(3.26, -0.61, 0.47, 0.87)
    for i, t in enumerate(
        (
            3.52,
            3.946,
            4.123,
            4.675,
            4.78,
            4.869,
            5.669,
            6.297,
            6.904,
            9.778,
            10.025,
            10.214,
            10.326,
            10.445,
        )
    ):
        pan = [-0.63, -0.18, 0.62, -0.62, 0.02, 0.651, 0, 0, 0, 0, 0.1, -0.68, 0.04, 0.62][i]
        heavy = i in (6, 8, 9)
        hit(t, pan, 0.80 if heavy else 0.395, 0.82 if heavy else rng.uniform(1.2, 2.12))
        if i in (1, 2, 6, 7, 8, 9, 11):
            air(t - 0.352, 0.384, 0.235, pan + 0.24)
    for i in range(10):
        click(10.55 + 0.032 * i, -0.7 + i * 0.15, 0.24, 895)
    # Bearing rush and tooth-contact noise, with a close-mic rise at the macro shot.
    t = ticks(14.22 / speed)
    u = t * speed
    avg = np.interp(
        u,
        [0, 0.6, 1.38, 2.29, 3.11, 4.11, 6.53, 7.25, 12.91, 14.21],
        [0, 0.058, 0.097, 0.228, 0.189, 0.062, 0.024, 0.038, 0.027, 0],
    )
    x = 0.42 * noise(t, 46, 156) + noise(t, 361, 2104) * (
        0.16 + 0.096 * np.sin(2 * np.pi * (11.6 * t + 0.063 * np.sin(t * 7)))
    )
    put(5.65, x * avg, 0.065)
    for i in range(4):
        air(10.671 + i * 0.261, 0.664, 0.154, (-1) ** i)
    air(11.632, 0.631, 0.39, -0.82)
    click(12.139, 0, 0.23, 1414)
    air(12.13, 0.866, 0.467, 1, 0.91)
    hit(12.624, 0.146, 0.702, 0.605)
    air(12.427, 2.96, 0.041, 0.7)
    air(16.14, 3.825, 0.029, -0.67)
    if cfg["mode"] == "project":
        mix[round(3.16 * sr / speed) :] = 0
        for i in range(8):
            hit(4.31 + i * 0.109, (i / 7 - 0.5) * 1.27, 0.46 + 0.07 * (i % 3), 1.21 - 0.077 * i)
        for t, d, g, p in [
            (3.04, 0.84, 0.26, -1),
            (3.78, 1.32, 0.142, 0.8),
            (4.77, 0.73, 0.24, -0.6),
            (5.144, 0.9, 0.37, 1),
            (6.05, 0.92, 0.19, -0.74),
            (7.14, 2.39, 0.125, -0.83),
            (9.3, 1.96, 0.13, 0.74),
            (10.4, 1.66, 0.35, -0.74),
            (11.62, 1.21, 0.23, 0.7),
            (13.98, 1.15, 0.12, -0.54),
            (15.74, 0.85, 0.16, 0.55),
            (16.55, 1.36, 0.46, 1),
            (17.37, 2.46, 0.069, -0.8),
        ]:
            air(t, d, g, p)
        for t in [5.57, 12.69, 17.64]:
            hit(t, 0.02, 0.57, 0.72)
        for i in range(6):
            click(6.48 + i * 0.628, 0.57 - i * 0.18, 0.28, 1310)
        for i in range(26):
            click(11.76 + 0.928 * i / 26, 0.2, 0.07, 1350)
        if cfg.get("analysis", {}) and cfg["analysis"].get("trial"):
            hit(14.96, 0.21, 0.43, 1.62)
            click(16.55, 0.14, 0.29, 1720)
        t = ticks(14.741 / speed)
        u = t * speed
        g = np.interp(
            u, [0, 0.35, 4.46, 6.23, 7.46, 11.03, 12.92, 14.73], [0, 0.084, 0.12, 0.082, 0, 0, 0.068, 0]
        )
        put(
            5.236,
            g
            * (0.26 * noise(t, 67, 267) + 0.143 * noise(t, 950, 1888) * (0.75 + 0.24 * np.sin(t * 87))),
            -0.13,
        )
    # Tiny early wall reflections, no music bed.
    for delay, g in ((0.019, 0.091), (0.043, 0.07), (0.078, 0.056), (0.123, 0.032)):
        k = round(sr * delay)
        mix[k:] += mix[:-k, ::-1] * g
    idx = round(sr * cfg["duration"])
    mix[idx:] = 0
    length = min(idx, sr // 5)
    mix[idx - length : idx] *= np.linspace(1, 0, length)[:, None]
    x = np.tanh(1.65 * mix)
    x *= 0.85 / (np.max(np.abs(x)) + 1e-8)
    if narration:
        import json, math
        from scipy.signal import resample_poly

        x *= 0.284 if fx else 0
        for cue in json.loads(narration.read_text(encoding="utf-8-sig")):
            if "voice" not in cue:
                continue
            src = (narration.parent / cue["voice"]).resolve()
            src.relative_to(narration.parent.resolve())
            with wave.open(str(src)) as f:
                if f.getsampwidth() != 2:
                    raise ValueError("旁白需要 PCM 16 位 WAV")
                samples = (
                    np.frombuffer(f.readframes(f.getnframes()), "<i2")
                    .reshape((-1, f.getnchannels()))
                    .mean(axis=1)
                    / 32768
                )
                rate = f.getframerate()
                gcd = math.gcd(sr, rate)
                samples = resample_poly(samples, sr // gcd, rate // gcd)
            k = round(cue["start"] * sr)
            if k < 0 or k + len(samples) > idx or k + len(samples) > round(cue["end"] * sr) + 48:
                raise ValueError("旁白超出正文或时间段")
            samples = sosfilt(butter(2, 90, btype="highpass", fs=sr, output="sos"), samples)
            count = min(len(samples) // 3, 625)
            if count:
                samples[:count] *= np.linspace(0, 1, count)
                samples[-count:] *= np.linspace(1, 0, count)
            level = max(0.05, np.sqrt(np.mean(samples**2)))
            x[k : k + len(samples)] += samples[:, None] * min(1.6, 0.109 / level)
        x = np.tanh(x * 1.24)
        x *= 0.862 / (np.max(np.abs(x)) + 1e-9)
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2)
        f.setframerate(sr)
        f.setsampwidth(2)
        f.writeframes((x * 32767).astype("<i2").tobytes())
