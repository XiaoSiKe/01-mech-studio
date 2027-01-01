let rig, stageParts, sketchPaths;
const origin = [1086, 588],
  gearCenter = [1430, 594];
function jobPaths() {
  const p = [];
  function path(start, end, points) {
    p.push({ start, end, points });
  }
  function ring(x, y, r, n, t, d) {
    for (let k = 0; k < n; k++)
      path(
        t + 0.04 * (k % 2),
        t + d + 0.04 * (k % 2),
        Array.from({ length: 45 }, (_, i) => pointOn(r, ((k + i / 44) * TAU) / n, [x, y])),
      );
  }
  const shaft = [
    [376, 373],
    [376, 347],
    [468, 347],
    [468, 333],
    [574, 333],
    [574, 315],
    [651, 315],
    [651, 331],
    [762, 331],
    [762, 344],
    [883, 344],
    [883, 373],
    [376, 373],
  ];
  for (let i = 0; i < 12; i++) path(0.98 + 0.06 * (i % 4), 1.32 + 0.04 * (i % 4), shaft.slice(i, i + 2));
  for (let j = 0; j < 3; j++) {
    const a = 267 - j * 24,
      b = 117 - j * 23;
    for (let i = 0; i < 4; i++) {
      const dx = i < 2 ? 1 : -1,
        dy = i % 2 ? 1 : -1;
      const pt = (k) => [
        628 + dx * a * pow(max(0, sin((k * PI) / 2)), 0.13),
        808 + dy * b * pow(max(0, cos((k * PI) / 2)), 0.13),
      ];
      path(0.94 + 0.075 * j + 0.02 * i, 1.37 + 0.08 * j + 0.022 * i, [
        [628, 808 + dy * b],
        pt(0.05),
        pt(0.29),
        pt(0.5),
        pt(0.71),
        pt(0.95),
        [628 + dx * a, 808],
      ]);
    }
  }
  ring(...gearCenter, 305, 5, 0.94, 0.49);
  ring(...gearCenter, 248, 4, 1.04, 0.49);
  ring(...gearCenter, 88, 2, 1.02, 0.44);
  ring(...gearCenter, 51, 1, 1.06, 0.42);
  for (let i = 0; i < 6; i++)
    ring(...pointOn(165, (TAU * i) / 6, gearCenter), 44, 2, 1.29 + 0.031 * i, 0.305);
  return p;
}
function dim(a, b, txt, vertical = false) {
  const [x, y] = a,
    [X, Y] = b;
  line([a, b], nav, 1.7);
  for (let f = 0; f < 2; f++) {
    c.save();
    c.translate(...(f ? b : a));
    c.rotate((vertical ? PI / 2 : 0) + f * PI);
    line(
      [
        [0, 0],
        [11, -3],
        [11, 3],
      ],
      nav,
      1,
      nav,
      true,
    );
    c.restore();
  }
  c.save();
  c.translate((x + X) / 2, (y + Y) / 2);
  if (vertical) c.rotate(-PI / 2);
  label(txt, 0, -13, 15, '#263943', 'center', 500);
  c.restore();
}
function drawSketch(t) {
  if (t < 0.724) {
    line(
      [
        [1086, 554],
        [1086, 588],
        [1123, 588],
      ],
      '#c74649',
      2,
    );
    circle(1086, 588, 3, '#c74649');
    return;
  }
  panes.forEach(bg);
  c.save();
  c.setLineDash([27, 7, 3, 7]);
  c.globalAlpha = E(t, 0.755, 0.97);
  for (let [x, y, w, h] of [
    [630, 373, 307, 85],
    [628, 808, 307, 175],
    [1430, 594, 391, 357],
  ]) {
    line(
      [
        [x - w, y],
        [x + w, y],
      ],
      '#7191a9',
      1.6,
    );
    line(
      [
        [x, y - h],
        [x, y + h],
      ],
      '#7191a9',
      1.6,
    );
  }
  circle(...gearCenter, 165, null, '#5b788d', 1.8);
  c.restore();
  for (let j of sketchPaths) {
    const q = E(t, j.start, j.end);
    if (!q) continue;
    line(
      [...j.points.slice(0, 1 + Math.floor((j.points.length - 1) * q)), pathAt(j.points, q)],
      q === 1 ? '#163b56' : '#0364fb',
      2.3,
    );
  }
  c.save();
  c.globalAlpha = E(t, 1.24, 1.46);
  line(
    [
      [376, 382],
      [376, 462],
    ],
    nav,
  );
  line(
    [
      [883, 382],
      [883, 462],
    ],
    nav,
  );
  dim([376, 447], [883, 447], '232.0');
  dim([361, 967], [895, 967], '362');
  dim([339, 691], [339, 925], '204', true);
  c.globalAlpha = E(t, 1.39, 1.62);
  [
    [468, 275],
    [574, 275],
    [651, 275],
    [376, 275],
  ].forEach(([x, y]) =>
    line(
      [
        [x, y],
        [x, 333],
      ],
      nav,
    ),
  );
  dim([376, 285], [468, 285], '42');
  dim([574, 285], [651, 285], '35');
  for (let [x, y, X, Y, str] of [
    [1606, 341, 1700, 260, 'Ø205.7'],
    [1249, 425, 1130, 336, 'Ø163.9'],
    [1581, 658, 1718, 714, 'Ø110'],
    [1398, 634, 1238, 743, 'Ø34'],
    [1514, 785, 1601, 928, '6 × Ø30'],
  ]) {
    line(
      [
        [x, y],
        [X, Y],
        [X + (X > x ? 102 : -102), Y],
      ],
      nav,
      1.6,
    );
    label(str, X + (X > x ? 42 : -42), Y - 13, 16, '#1b2d40', 'center');
    circle(x, y, 3, nav);
  }
  for (let [x, y] of [
    [468, 333],
    [574, 315],
    [651, 315],
    [762, 331],
    [361, 808],
    [895, 808],
    [1430, 289],
    [1430, 506],
    [1306, 594],
    [1595, 550],
  ]) {
    rect(x - 6, y - 17, 13, 13, '#d5eaba', '#6f9b35');
    label('⊥', x, y - 10, 11, '#3e8116', 'center');
  }
  c.restore();
}
function initDemo() {
  rig = makeReducer();
  sketchPaths = jobPaths();
  const { trains, lower } = rig;
  stageParts = [trains[0].rod.clone(), lower.clone(), trains[2].wheels[0].g.clone()];
  stageParts.forEach((o) => world.add(o));
  const blank = group(stageParts[2]);
  turn(blank, 'gold', 0, 0, 0, 1.679, 0.76, 0.244);
}
function splitScene(t, draw) {
  const out = [];
  if (draw) drawSketch(t);
  const k = E(t, 1.86, 2.09),
    spin = E(t, 1.97, 3.16),
    a = E(t, 2.14, 2.39),
    teeth = E(t, 2.33, 2.94);
  if (k > 0) {
    rig.base.visible = false;
    stageParts.forEach((g) => (g.visible = false));
    const [rod, caseHalf, disc] = stageParts;
    const cams = [
      makeCamera(panes[0], -0.12, 0.18, 3.24, 0, 0, 0.0, 18),
      makeCamera(panes[1], 0.13 + 0.37 * spin, 1.18 - 0.71 * spin, 7.12, 0, -1.01, 0, 21),
      makeCamera(panes[2], -0.09 - 0.65 * spin, 0.13 + 0.19 * spin, 4.74, 0, 0, 0, 15),
    ];
    rod.rotation.set(0.14 * spin, 1.41, -0.14 * spin);
    rod.position.set(-0.637, 0, 0);
    disc.rotation.z = -0.68 * spin;
    disc.children[0].visible = a > 0;
    disc.children[2].visible = a < 0.03;
    disc.children[1].visible = teeth > 0;
    disc.children[1].geometry.setDrawRange(
      0,
      Math.floor((disc.children[1].geometry.attributes.position.count * teeth) / 3) * 3,
    );
    for (let j = 0; j < 3; j++) {
      let p = panes[j],
        o = stageParts[j];
      o.visible = true;
      o.updateMatrixWorld(true);
      if (draw) {
        c.save();
        clip(p);
        c.globalAlpha = k;
        bg(p);
        paintWorld(p, cams[j]);
        c.restore();
        if (j === 2 && teeth > 0) {
          rect(1768, 222, 86, 26, '#fffce3', '#a5a991');
          label(Math.ceil(teeth * 84) + ' / 84', 1811, 235, 14, nav, 'center');
        }
      }
      const n = j === 2 ? 24 : 12;
      for (let i = 0; i < n; i++) {
        const u = i / n,
          ang = u * TAU + spin * 0.18;
        let xyz =
          j === 0
            ? [0.16 * cos(i * PI), 0.166 * sin(ang * 3), -1.59 + (4.4 * i) / 11]
            : j === 1
              ? [-3.3 + (6.6 * (i % 6)) / 5, i >= 6 ? -1.15 : 0.12, i >= 6 ? 1.72 : -1.51]
              : i < 12
                ? [1.733 * cos(ang), 1.733 * sin(ang), 0.403]
                : i < 18
                  ? [0.945 * cos(ang * 4), 0.945 * sin(ang * 4), 0.24]
                  : [0.51 * cos(ang * 4), 0.51 * sin(ang * 4), 0.46];
        out.push(project(o, xyz, cams[j], p));
      }
      o.visible = false;
    }
  }
  return Array.from({ length: N }, (_, i) => {
    const ix = Math.floor((i * 48) / N),
      j = sketchPaths[ix],
      q = E(t, j.start, j.end);
    let p = pathAt(j.points, q);
    if (t > j.end) {
      let target = j.points[0];
      if (ix < 12) target = add(p, ((ix % 3) - 1) * 34, ix % 2 ? -55 : 55);
      if (ix >= 12 && ix < 24) target = j.points[2];
      if (ix >= 24) target = pointOn(ix < 33 ? 296 : 163, ix * 2.399 + 1.2, [1430, 594]);
      p = route(p, target, E(t, j.end, 1.92), 0.22);
    }
    if (k > 0) p = route(p, out[ix], E(t, 1.84 + 0.089 * rnd(i), 2.2 + 0.08 * rnd(i)), 0.09);
    p = launch(i, t, origin, p);
    if (!p) return null;
    if (i === 2 || i === 17) {
      const cmd =
        i === 2
          ? [
              [0.67, 0],
              [1.855, 10],
              [2.62, 12],
            ]
          : [
              [1.36, 1],
              [2.27, 11],
            ];
      for (let [w, index] of cmd)
        p = route(
          p,
          [101 + index * 86, 49],
          E(t, w - 0.14, w + 0.015) * (1 - E(t, w + 0.06, w + 0.23)),
          0.12,
        );
    }
    return [...p, 1, ramp(t, j.end, j.end + 0.145)];
  });
}
const keys = [
  [3.04, -0.53, 0.62, 6.84, 0, 0, 0],
  [3.85, -0.42, 0.425, 6.28, 0, 0.01, 0],
  [4.55, 0.06, 0.56, 6.05, 0, 0, 0],
  [5.71, 0.584, 0.626, 5.88, -0.04, -0.19, 0],
  [6.3, 0.542, 0.55, 9.32, -0.065, -0.69, 0],
  [6.95, 0.32, 0.593, 7.17, -0.1, -0.415, 0.1],
  [7.29, 0.158, 0.71, 6.26, -0.3, -0.27, 0.05],
  [7.88, 0.06, 0.922, 2.78, -0.47, 0.248, 0.015],
  [8.35, -0.448, 0.755, 2.51, -0.21, 0.197, 0.075],
  [8.86, -0.55, 0.61, 4.14, 0, 0.073, 0.06],
  [9.36, -0.145, 0.325, 9.29, 0, 0.94, 0],
  [9.91, 0.05, 0.247, 7.13, 0, -0.201, 0],
  [10.68, 0.365, 0.331, 7.13, 0, -0.192, 0],
  [11.56, 0.61, 0.337, 7.72, 0, -0.352, 0],
  [12.24, 0.86, 0.304, 7.86, 0, -0.377, 0.06],
];
function heroCamera(t) {
  const u = clamp((t - 12.24) / 7.76);
  return makeCamera(
    full,
    0.86 - 0.735 * (1 - (1 - u) ** 1.22),
    0.304 + 0.067 * sin(PI * u) - 0.011 * u,
    7.86 - 0.92 * u + 0.27 * sin(PI * u),
    0,
    -0.377 + 0.14 * u,
    0.06,
    21.7,
  );
}
function assemble(t) {
  const { base, trains, lower, upper, hatch, covers, fasteners } = rig;
  stageParts.forEach((g) => (g.visible = false));
  base.visible = true;
  const lock = E(t, 4.92, 5.79),
    seat = E(t, 6.24, 6.924);
  // Integrate one common phase for both pairs. z1 and z2 use different, non-overlapping faces.
  const drive = -2.2 * max(0, t - 5.65) - 1.86 * max(0, t - 6.93);
  trains.forEach(({ pivot, spin, wheels, rings, rod }, i) => {
    const place = E(t, 3.05 + 0.04 * i, 3.482 + 0.046 * i);
    pivot.position.set(
      mix([-3.79, -0.35, 3.32][i], xs[i], lock),
      1.15 * (1 - place) + 1.43 * E(t, 5.78, 6.24) * (1 - seat),
      0,
    );
    pivot.scale.setScalar(0.22 + 0.78 * place);
    spin.rotation.z = [drive, -drive / 4 + PI / 72, (-(-drive / 4 + PI / 72) * 24 + PI) / 84][i];
    wheels.forEach((item, j) => {
      const q = E(t, 3.36 + 0.069 * i + 0.164 * j, 3.86 + 0.065 * i + 0.142 * j),
        rear = i === 0 || (i === 1 && j === 0);
      const z = rear ? z1 : z2;
      item.g.visible = q > 0;
      item.g.position.z = z + (rear ? -1 : 1) * 1.884 * (1 - q);
      item.g.scale.setScalar(0.55 + 0.45 * q);
      item.band.geometry.setDrawRange(0, Infinity);
    });
    rings.forEach((ring, j) => {
      const p = E(t, 4.0 + i * 0.065 + j * 0.039, 4.665 + i * 0.06 + j * 0.042);
      ring.visible = p > 0;
      ring.position.z = (j === 0 ? -1 : 1) * (1.46 + 1.43 * (1 - p));
      ring.scale.setScalar(0.46 + 0.54 * p);
    });
  });
  lower.visible = t > 5.905;
  lower.position.y = -4.6 * (1 - E(t, 5.905, 6.34)) - 0.83 * (1 - seat);
  upper.visible = t >= 9.073;
  upper.position.y = 4.79 * (1 - E(t, 9.07, 9.79));
  hatch.visible = t >= 9.59;
  hatch.position.y = 2.158 + 2.8 * (1 - E(t, 9.59, 10.06));
  covers.forEach((o, i) => {
    const a = E(t, 9.655 + 0.037 * i, 10.185 + 0.035 * i);
    o.visible = a > 0;
    o.position.z = (i % 2 ? -1 : 1) * (1.805 + 2.24 * (1 - a));
    o.scale.setScalar(0.73 + 0.27 * a);
  });
  fasteners.forEach((o, i) => {
    let q = E(t, 10.09 + 0.034 * i, 10.56 + 0.032 * i);
    o.visible = q > 0;
    o.position.y = (i <= 3 ? 0.175 : 0.382) + 1.5 * (1 - q);
    o.rotation.z = TAU * 1.46 * (1 - q);
  });
  base.updateMatrixWorld(true);
}
function spots(t, cam, panel) {
  const { trains, lower, upper, hatch, covers, fasteners } = rig;
  function P(o, x, y, z) {
    return project(o, [x, y, z], cam, panel);
  }
  return Array.from({ length: N }, (_, i) => {
    const which = i % 3,
      k = Math.floor(i / 3),
      u = k / Math.ceil(N / 3),
      r = rnd(i * 12.6),
      a = TAU * u;
    const { pivot, spin, wheels, rings, rod } = trains[which];
    let p = P(rod, 0.168 * cos(a * 4), 0.168 * sin(a * 4), mix(-1.575, which === 0 ? 2.76 : 1.61, u));
    const wheel = wheels[which === 1 && k % 3 === 0 ? 1 : 0],
      radius = wheel.r * (wheel.n > 30 && k % 4 === 0 ? 0.53 : 0.987);
    const A = a + t * 0.314,
      gear = P(wheel.g, radius * cos(A), radius * sin(A), wheel.d / 2);
    const ring = P(
      rings[k % 2],
      rr[which] * 0.69 * cos(a * 0.79 + t * 2),
      rr[which] * 0.69 * sin(a * 0.79 + t * 2),
      0.167,
    );
    p = route(p, gear, E(t, 3.38 + r * 0.19, 3.85 + r * 0.23), 0.17);
    if (k % 3 !== 1)
      p = route(
        p,
        ring,
        E(t, 4.01 + r * 0.19, 4.33 + r * 0.16) * (1 - E(t, 4.92 + r * 0.19, 5.4 + r * 0.33)),
        0.23,
      );
    if (which === 0 && k % 2 === 1)
      p = P(rod, 0.169 * cos(a * 3), 0.169 * sin(a * 3), mix(-1.61, 2.674, u));
    if (t > 5.9) {
      let m = i % 4,
        z = m % 2 ? -1.671 : 1.72;
      const target = P(
        lower,
        mix(-3.36, 3.36, frac(i * 0.38196)),
        m < 2 ? 0.102 + 0.101 * r : -0.45 - 1.404 * r,
        z,
      );
      p = route(p, target, E(t, 6.013 + r * 0.18, 6.36 + r * 0.18) * (i % 5 === 0 ? 0 : 1), -0.17);
    }
    if (t > 8.9) {
      const roof = P(
        upper,
        -3.087 + 6.18 * frac(i * 0.381),
        1.89 - 0.39 * r - (i % 2 ? 1.06 * r + 0.16 : 0),
        i % 3 ? 1.35 : -1.15,
      );
      p = route(blend(center(cad), roof, 0.22), roof, E(t, 9.077 + r * 0.06, 9.425 + r * 0.12), 0.14);
      const cap = P(
        covers[2 * which],
        rr[which] * 0.808 * cos(a + t * 1.65),
        rr[which] * 0.808 * sin(a + t * 1.65),
        0.239,
      );
      const screw = P(fasteners[i % 10], 0, 0, 0.167);
      const target = i % 5 === 0 ? P(hatch, 0.69 * cos(a), 0.038, 0.6 * sin(a)) : cap;
      p = route(p, target, E(t, 9.556 + 0.17 * r, 9.965 + 0.135 * r), 0.13);
      const fin = i < 10 ? screw : i % 4 === 0 ? P(upper, -3 + 6 * frac(i * 0.618), 1.68, 0.65) : target;
      p = route(p, fin, E(t, 10.091 + 0.2 * r, 10.493 + 0.177 * r), -0.18);
      const home = center(panel),
        angle = (TAU * i) / N + 3.5 * (t - 10.61) + r * 0.37;
      const rad = E(t, 10.55, 11.51),
        out = add(home, (320 + r * 132 + 156 * rad) * cos(angle), (174 + r * 92 + 121 * rad) * sin(angle));
      p = route(p, out, E(t, 10.498 + 0.28 * r, 11.087 + 0.272 * r), 0.31);
      p = route(p, home, E(t, 11.502 + 0.13 * r, 12.11 + 0.068 * r), 0.226);
    }
    if (i === 1 || i === 12) {
      for (let [w, index] of commands.slice(6)) {
        if ((i === 1) === (index !== 0))
          p = route(p, [101 + index * 86, 48], E(t, w - 0.147, w) * (1 - E(t, w + 0.044, w + 0.235)), 0.09);
      }
    }
    const q = E(t, 3.04, 3.53);
    if (t < 3.53) p = route(add(origin, 125 * cos(a), 40 * sin(a)), p, q, 0.17);
    if (t > 5.96 && t < 10.8 && i !== 1 && i !== 12) {
      p[1] = clamp(p[1], 191 + r * 100, 975 - r * 62);
    }
    return [
      ...p,
      (1 - E(t, 6.92 + 0.12 * r, 7.202 + 0.075 * r) + E(t, 9.119 + 0.071 * r, 9.38 + 0.028 * r)) *
        (1 - E(t, i ? 12.0 : 12.21, i ? 12.158 : 12.38)),
      ramp(t, 10.39 + 0.24 * r, 10.63 + 0.24 * r),
    ];
  });
}
function demoAt(t, draw) {
  const slide = E(t, 11.525, 12.237);
  const panel = cad.map((v, i) => mix(v, full[i], slide));
  if (draw) {
    lightMode(false);
    rect(0, 0, W, H, '#e8edf1');
    if (slide < 1) toolbar(t, null);
    bg(panel);
    if (t < 3.04 && t > 0.724) toolbar(t, null);
  }
  let result = [];
  if (t < 3.04) result = splitScene(t, draw);
  else {
    if (!draw && (t > 12.38 || (t > 7.31 && t < 9.11))) return [];
    assemble(t);
    let cam = t < 12.24 ? makeCamera(panel, ...track(t, keys), 21.7) : heroCamera(t);
    if (draw && t < 12.808) {
      c.save();
      clip(panel);
      if (t > 6)
        ellipseShadow(
          panel[0] + panel[2] * 0.5,
          panel[1] + panel[3] * 0.82,
          595,
          125,
          0.26 * E(t, 6.18, 6.91),
        );
      paintWorld(panel, cam);
      if (t > 7.203 && t < 9.053) {
        rect(307, 912, 258, 85, '#fdffffdd', '#99adba');
        label('视图旋转     ·     齿轮配合', 321, 934, 14, nav);
        label('18 : 72       24 : 84       i = 14', 321, 969, 16, '#0b466f', 'left', 600);
      }
      c.restore();
    }
    if (t < 12.38) result = spots(t, cam, panel);
    if (draw) sweep(t, 12.215, 12.79, () => studioPass(cam, -2.125, [3.59, 2.007]));
  }
  if (draw && t < 12.2) {
    c.save();
    c.globalAlpha = 1 - slide;
    if (t < 0.724 || (t >= 3.04 && (t < 7.2 || t >= 9.053))) triad(357, 955, 0.68, 0.37);
    if (t < 0.724 || t >= 3.04)
      [2, 2, 0, 11, 3, 5, 13, 4, 0, 10, 6, 7].forEach((k, i) => pict(k, 949 + i * 26, 174, 0.72));
    rect(1668, 977, 199, 31, '#27333bbb', null, 0, 2);
    label('此画面为建模动效', 1767, 993, 16, '#f2f7f8', 'center');
    c.restore();
  }
  return result;
}
