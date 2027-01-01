// Each position is the pointer TIP. Timings and trails are evaluated in seconds.
const palette = G.colors || [
  '#ff6814',
  '#1764ef',
  '#f31c5f',
  '#01ae97',
  '#7a43ec',
  '#00a7f0',
  '#ff3546',
  '#81b61b',
  '#f0a104',
  '#ed2194',
  '#1e80ff',
  '#6860f5',
];
const N = G.count,
  tipColors = Array.from(
    { length: N },
    (_, i) => palette[i === 0 ? 0 : Math.floor(rnd(i + 32) * palette.length)],
  );
function route(a, b, k, bend = 0.13) {
  const d = blend(a, b, k),
    w = sin(k * PI) * bend;
  return add(d, (b[1] - a[1]) * w, (a[0] - b[0]) * w);
}
function spiral(i, t, origin) {
  const d = rnd(i + 94),
    step = t - 0.2 - 0.064 * d,
    u = clamp(step / 0.435),
    s = 1 - pow(1 - u, 2);
  const a = (i * TAU) / N + 1.96 * (1 - s) + 0.11 * (i % 3);
  const r = (0.54 + 0.13 * (i % 4) + 0.11 * rnd(i * 17.6)) * s;
  return add(origin, 463 * r * cos(a), 258 * r * sin(a));
}
function launch(i, t, origin, to, scale = 1) {
  if (t < 0.215) {
    if (i) return null;
    return route(add(origin, 245, 184), origin, E(t, 0, 0.24), -0.14);
  }
  let p = spiral(i, t, origin),
    k = E(t, 0.494 + 0.095 * rnd(i * 13), 0.93 + 0.1 * rnd(i * 12));
  return route(blend(origin, p, scale), to, k, 0.12 * ((i % 3) - 1));
}
function dart(pt, col, size, alpha) {
  if (!pt || alpha <= 0) return;
  c.save();
  c.globalAlpha = alpha;
  c.translate(...pt);
  c.scale(size, size);
  c.shadowBlur = 3.8 * ratio;
  c.shadowColor = '#011323b0';
  c.shadowOffsetY = 2.3 * ratio;
  c.beginPath();
  c.moveTo(0, 0);
  c.lineTo(29, 11.1);
  c.quadraticCurveTo(30.6, 12.4, 28.1, 13.2);
  c.lineTo(15.5, 15.6);
  c.lineTo(11.5, 28.1);
  c.quadraticCurveTo(10.4, 29.4, 9.5, 26.2);
  c.closePath();
  c.lineJoin = 'round';
  c.lineWidth = 4.6;
  c.strokeStyle = '#fff';
  c.stroke();
  c.shadowColor = 'transparent';
  c.fillStyle = col;
  c.fill();
  line(
    [
      [2.1, 1.75],
      [14, 14.65],
      [10.86, 25.5],
    ],
    null,
    0,
    '#001e4530',
    true,
  );
  c.restore();
}
function cloud(t, plan, opacity = 1, magnitude = 1, cut = Infinity, first) {
  if (opacity <= 0) return;
  const paths = [first ?? plan(t, false)];
  if (!paths[0]?.length) return;
  const levels = G.trail === 0 ? 0 : G.exporting ? 9 : 6,
    dt = (0.108 * G.trail) / max(levels, 1);
  for (let j = 1; j <= levels; j++) paths.push(dt * j > cut || t < dt * j ? [] : plan(t - j * dt, false));
  c.save();
  c.lineCap = 'round';
  c.lineJoin = 'round';
  const scale = G.size * magnitude * 0.868 * clamp((54 / N) ** 0.24, 0.78, 1.25);
  for (let i = 0; i < N; i++) {
    const p = paths[0][i];
    if (!p) continue;
    const color = tipColors[i];
    let len = 0;
    for (let j = 0; j < levels; j++) {
      const a = paths[j]?.[i],
        b = paths[j + 1]?.[i];
      if (!a || !b) break;
      const d = hypot(a[0] - b[0], a[1] - b[1]);
      len += d;
      if (len > 280 || d > 92) break;
      if (d < 0.55) continue;
      const w = 1 - j / levels,
        alpha = w * w * opacity * (p[2] ?? 1);
      c.globalAlpha = alpha * 0.16;
      line([a, b], color, scale * 12 * w);
      c.globalAlpha = alpha * 0.77;
      line([a, b], color, scale * (w * 4 + 0.6));
      if (d > 8 && j > 1) {
        c.globalAlpha = 0.42 * alpha;
        circle(a[0] + 9 * (rnd(i + j * 23) - 0.5), a[1] + 12 * (rnd(j + i * 7) - 0.5), 1.7 * scale, color);
      }
    }
  }
  for (let i = N - 1; i >= 0; i--) {
    const a = paths[0][i];
    if (!a) continue;
    const [x, y, f = 1, pulse = 0] = a;
    if (pulse > 0 && pulse < 1) {
      c.globalAlpha = opacity * f * (1 - pulse) * 0.78;
      circle(x, y, (6 + 22 * pulse) * scale, null, tipColors[i], 2.5 * scale);
      c.globalAlpha = opacity * f * (1 - pulse) * 0.25;
      circle(x, y, (4 + 18 * pulse) * scale, tipColors[i]);
    }
    dart([x, y], tipColors[i], scale * (1 - 0.18 * sin(PI * pulse)), opacity * f);
  }
  c.restore();
}
function pointOn(r, a, ct) {
  return add(ct, cos(a) * r, sin(a) * r);
}
// User video cues describe separate groups with normalized coordinates.
function overlayAt(t) {
  const cue = G.cues.find((k) => t >= k.start && t < k.end);
  if (!cue) return [];
  const { start, end, paths } = cue,
    d = end - start,
    u = (t - start) / d,
    origin = [cue.origin[0] * W, cue.origin[1] * H];
  const count = cue.count || N;
  return Array.from({ length: count }, (_, i) => {
    let seq = paths[i % paths.length],
      k = Math.floor(i / paths.length),
      num = Math.ceil((count - (i % paths.length)) / paths.length);
    let shift = (i * 0.618) % 1,
      move = E(u, 0.08 + 0.105 * shift, 0.72 + 0.19 * shift),
      q = clamp((k + move) / num);
    if (cue.loop) q = frac(shift + u * cue.loop);
    let v = pathAt(seq, q),
      pt = [v[0] * W, v[1] * H];
    if (cue.burst) {
      const pos = launch(i, u * 3.4, origin, pt, min(1, H / 1080));
      if (!pos) return null;
      pt = pos;
    } else pt = route(add(pt, (rnd(i) - 0.5) * 160, (rnd(i + 9) - 0.5) * 126), pt, E(u, 0, 0.2));
    if (cue.gather) pt = route(pt, origin, E(u, 0.74 + 0.06 * shift, 0.985), 0.17);
    return [
      ...pt,
      (cue.burst ? 1 : E(u, 0, 0.08)) * (1 - E(u, 0.91, 1)),
      ramp(u, 0.67 + 0.14 * shift, 0.82 + 0.14 * shift),
    ];
  });
}
