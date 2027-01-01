// Two parallel helical pairs. X across the casing, Y up, shaft axes along Z.
const M = 0.041,
  xs = [-2.7, -0.855, 1.359],
  z1 = -0.595,
  z2 = 0.545,
  rr = [0.509, 0.598, 0.686];
const mat = {},
  geos = new Map();
function initMats() {
  for (const [name, color, metalness, roughness] of [
    ['paint', G.paint, 0.55, 0.358],
    ['lip', G.lip, 0.56, 0.35],
    ['inner', 0x043d4c, 0.45, 0.42],
    ['gold', 0xe4a348, 0.82, 0.275],
    ['brass', 0xffc36a, 0.79, 0.24],
    ['steel', 0xaabacb, 0.84, 0.245],
    ['bright', 0xd0dfed, 0.88, 0.207],
    ['nickel', 0x788ca1, 0.76, 0.29],
    ['iron', 0x273241, 0.68, 0.33],
    ['black', 0x0e1822, 0.47, 0.33],
    ['red', 0xeb340e, 0.36, 0.23],
    ['seal', 0x121921, 0.12, 0.56],
  ]) {
    const m = (mat[name] = new T.MeshStandardMaterial({ color, metalness, roughness }));
    if (['paint', 'lip', 'steel', 'gold', 'nickel', 'bright'].includes(name)) {
      const cast = ['paint', 'lip'].includes(name);
      m.onBeforeCompile = (shader) => {
        shader.vertexShader =
          'varying vec3 vLocal;\n' +
          shader.vertexShader.replace(
            '#include <begin_vertex>',
            '#include <begin_vertex>\nvLocal=position;',
          );
        shader.fragmentShader =
          'varying vec3 vLocal;\n' +
          shader.fragmentShader.replace(
            '#include <roughnessmap_fragment>',
            '#include <roughnessmap_fragment>\nfloat grain=fract(52.982*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5;' +
              (cast
                ? 'roughnessFactor+=grain*.055;diffuseColor.rgb*=1.+grain*.112;'
                : 'float ang=atan(vLocal.y,vLocal.x);roughnessFactor+=grain*.045+.032*sin(571.*length(vLocal.xy));diffuseColor.rgb*=.96+.18*cos(ang*2.+.82);'),
          );
      };
      m.customProgramCacheKey = () => (cast ? 'enamel' : 'mill');
    }
  }
}
function cache(key, fn) {
  if (!geos.has(key)) geos.set(key, fn());
  return geos.get(key);
}
function block(p, m, x, y, z, w, h, d, r = 0.025) {
  return mesh(
    p,
    cache('b' + [w, h, d, r], () =>
      r ? new T.RoundedBoxGeometry(w, h, d, 2, r) : new T.BoxGeometry(w, h, d),
    ),
    mat[m],
    x,
    y,
    z,
  );
}
// Turned solids have bright, chamfered edges. Positive depth faces the viewer.
function turn(p, m, x, y, z, r, d, hole = 0, b = 0.014, n = 72) {
  b = min(b, d * 0.44, (r - hole) * 0.39);
  const geo = cache('c' + [r, d, hole, b, n], () => {
    const a = d / 2,
      q = hole;
    const pts = [
      [q ? q + b : 0, -a],
      [r - b, -a],
      [r, -a + b],
      [r, a - b],
      [r - b, a],
      [q ? q + b : 0, a],
    ];
    if (q) pts.push([q, a - b], [q, -a + b], pts[0]);
    const pos = [],
      norm = [],
      idx = [];
    for (let k = 1; k < pts.length; k++) {
      const [r0, z0] = pts[k - 1],
        [r1, z1] = pts[k];
      let dr = r1 - r0,
        dz = z1 - z0,
        len = hypot(dr, dz);
      if (!len) continue;
      const offset = pos.length / 3;
      for (let i = 0; i <= n; i++) {
        let a = (TAU * i) / n,
          cs = cos(a),
          sn = sin(a);
        pos.push(r0 * cs, r0 * sn, z0, r1 * cs, r1 * sn, z1);
        for (let j = 0; j < 2; j++) norm.push((cs * dz) / len, (sn * dz) / len, -dr / len);
        const l = offset + i * 2;
        if (i < n) idx.push(l, l + 2, l + 1, l + 1, l + 2, l + 3);
      }
    }
    let g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
    g.setAttribute('normal', new T.Float32BufferAttribute(norm, 3));
    g.setIndex(idx);
    return g;
  });
  return mesh(p, geo, mat[m], x, y, z);
}
function axial(p, m, x, y, z, r, d, hole = 0, b = 0.014, n = 64) {
  const k = turn(p, m, x, y, z, r, d, hole, b, n);
  k.rotation.x = -PI / 2;
  return k;
}
function poly(pts) {
  let s = new T.Shape();
  s.moveTo(...pts[0]);
  pts.slice(1).forEach((pt) => s.lineTo(...pt));
  s.closePath();
  return s;
}
function rounded(w, h, r) {
  const x = w / 2,
    y = h / 2,
    s = new T.Shape();
  s.moveTo(x - r, y);
  s.lineTo(-x + r, y);
  s.quadraticCurveTo(-x, y, -x, y - r);
  s.lineTo(-x, -y + r);
  s.quadraticCurveTo(-x, -y, -x + r, -y);
  s.lineTo(x - r, -y);
  s.quadraticCurveTo(x, -y, x, -y + r);
  s.lineTo(x, y - r);
  s.quadraticCurveTo(x, y, x - r, y);
  s.closePath();
  return s;
}
function cut(s, x, y, r) {
  const h = new T.Path();
  h.absarc(x, y, r, 0, TAU, true);
  s.holes.push(h);
}
function ext(p, m, s, d, x = 0, y = 0, z = 0, b = 0.014, N = 12) {
  const geo = new T.ExtrudeGeometry(s, {
    depth: d - 2 * b,
    curveSegments: N,
    steps: 1,
    bevelEnabled: b > 0,
    bevelSegments: 2,
    bevelSize: b,
    bevelThickness: b,
  });
  geo.translate(0, 0, -(d - 2 * b) / 2);
  return mesh(p, geo, mat[m], x, y, z);
}
function hex(p, m, x, y, z, r, h, up = false) {
  const g = group(p, x, y, z);
  if (up) g.rotation.x = -PI / 2;
  turn(g, 'nickel', 0, 0, 0.012, r * 1.12, 0.024, 0, 0.006, 28);
  const body = cache('hex' + [r, h], () => {
    const s = poly(Array.from({ length: 6 }, (_, i) => [cos((i * PI) / 3) * r, sin((i * PI) / 3) * r]));
    const hole = poly(
      Array.from({ length: 6 }, (_, i) => [cos((i * PI) / 3) * r * 0.44, sin((i * PI) / 3) * r * 0.44]),
    );
    s.holes.push(hole);
    return new T.ExtrudeGeometry(s, {
      depth: h - 0.013,
      bevelThickness: 0.006,
      bevelSize: 0.005,
      bevelSegments: 1,
    });
  });
  mesh(g, body, mat[m], 0, 0, 0.018);
  turn(g, 'black', 0, 0, h * 0.49, r * 0.52, h * 0.88, 0, 0.001, 12);
  return g;
}
// Merge static fittings per material, preserving their shading normals.
function batch(g) {
  g.updateWorldMatrix(true, true);
  const inv = g.matrixWorld.clone().invert(),
    buckets = new Map();
  g.traverse((o) => {
    if (!o.isMesh) return;
    const geo = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
    geo.deleteAttribute('uv');
    geo.clearGroups();
    geo.applyMatrix4(new T.Matrix4().multiplyMatrices(inv, o.matrixWorld));
    if (!buckets.has(o.material)) buckets.set(o.material, []);
    buckets.get(o.material).push(geo);
  });
  g.clear();
  for (const [m, list] of buckets) {
    mesh(g, T.mergeGeometries(list), m);
    list.forEach((geo) => geo.dispose());
  }
  return g;
}
// Involute flanks are sampled from the base circle. The two hands have opposite lead.
function toothBand(n, depth, hand) {
  return cache('teeth' + [n, depth, hand], () => {
    const pitch = (n * M) / 2,
      base = pitch * cos(PI / 9),
      root = pitch - 1.24 * M,
      tip = pitch + 0.96 * M;
    const inv = (r) => {
      let a = Math.acos(min(1, base / r));
      return Math.tan(a) - a;
    };
    const half = (r) => (PI / (2 * n)) * 0.95 + inv(pitch) - inv(r);
    const low = max(base, root + 0.14 * M),
      radii = [low, mix(low, tip, 0.26), mix(low, tip, 0.52), mix(low, tip, 0.78), tip];
    const flank = radii.map((r) => [r, -half(r)]);
    const samples = [
      [root, -PI / n],
      [root, -half(low) - (0.11 * M) / pitch],
      ...flank,
      ...flank
        .slice()
        .reverse()
        .map(([r, a]) => [r, -a]),
      [root, half(low) + (0.11 * M) / pitch],
    ];
    const points = [];
    for (let i = 0; i < n; i++) for (let [r, a] of samples) points.push([r, a + (i * TAU) / n]);
    const data = [],
      slices = 6;
    function at(i, k, inner = false) {
      const [r, a] = points[i % points.length],
        z = depth * (k / slices - 0.5),
        u = a + (z * hand * 0.275) / pitch;
      const R = inner ? root - 0.09 : r;
      return [R * cos(u), R * sin(u), z];
    }
    function quad(a, b, d, e) {
      data.push(...a, ...b, ...d, ...d, ...e, ...a);
    }
    for (let i = 0; i < points.length; i++) {
      for (let k = 0; k < slices; k++) quad(at(i, k), at(i + 1, k), at(i + 1, k + 1), at(i, k + 1));
      quad(at(i, slices), at(i + 1, slices), at(i + 1, slices, true), at(i, slices, true));
      quad(at(i + 1, 0), at(i, 0), at(i, 0, true), at(i + 1, 0, true));
    }
    const g = new T.BufferGeometry();
    g.setAttribute('position', new T.Float32BufferAttribute(data, 3));
    g.computeVertexNormals();
    return g;
  });
}
function wheel(parent, n, d, hand, bore, big = true) {
  const g = group(parent),
    r = (n * M) / 2,
    root = r - 1.24 * M,
    color = big ? 'gold' : 'steel';
  const core = group(g),
    band = mesh(g, toothBand(n, d, hand), mat[color]);
  turn(core, color, 0, 0, 0, root - 0.022, d - 0.002, big ? r * 0.78 : bore, 0.014, n * 2);
  if (big) {
    const s = new T.Shape();
    s.absarc(0, 0, r * 0.795, 0, TAU, false);
    cut(s, 0, 0, bore + 0.018);
    for (let i = 0; i < 6; i++)
      cut(s, r * 0.55 * cos((i * PI) / 3), r * 0.55 * sin((i * PI) / 3), r * 0.148);
    ext(core, 'gold', s, d * 0.52, 0, 0, 0, 0.018, 36);
    turn(core, 'gold', 0, 0, 0, r * 0.31, d + 0.114, bore, 0.026);
    for (let a of [-1, 1]) {
      turn(core, 'brass', 0, 0, a * (d / 2 + 0.055), r * 0.295, 0.024, bore + 0.014, 0.007);
      turn(core, 'gold', 0, 0, a * (d / 2 - 0.016), r * 0.847, 0.03, r * 0.778, 0.009);
      turn(core, 'brass', 0, 0, a * (d / 2 + 0.001), r * 0.851, 0.005, r * 0.843, 0.001);
    }
  }
  batch(core);
  return { g, band, core, r, d, n };
}
function shaft(p, i) {
  const g = group(p),
    r = [0.164, 0.209, 0.244][i];
  turn(g, 'steel', 0, 0, 0, r, 3.35, 0, 0.014);
  turn(g, 'nickel', 0, 0, 0, r + 0.066, 0.186);
  for (let s of [-1, 1]) {
    turn(g, 'steel', 0, 0, 1.118 * s, r + 0.027, 0.19);
    turn(g, 'nickel', 0, 0, 1.254 * s, r + 0.052, 0.078);
    turn(g, 'bright', 0, 0, 1.599 * s, r + 0.012, 0.058);
  }
  if (i !== 1) {
    const f = i === 0 ? 1 : -1;
    turn(g, 'steel', 0, 0, 2.224 * f, r * 0.87, 1.49, 0, 0.018);
    block(g, 'nickel', 0, r * 0.83, 2.522 * f, r * 0.49, 0.067, 0.604, 0.028);
    turn(g, 'iron', 0, 0, 2.97 * f, 0.042, 0.008, 0, 0.001);
  }
  return batch(g);
}
function bearing(p, i) {
  const g = group(p),
    r = rr[i] * 0.802,
    b = [0.164, 0.209, 0.244][i];
  turn(g, 'bright', 0, 0, 0, r, 0.345, r - 0.074);
  turn(g, 'steel', 0, 0, 0, b + 0.072, 0.344, b);
  turn(g, 'iron', 0, 0, 0, r - 0.064, 0.288, b + 0.06);
  for (let f of [-1, 1]) turn(g, 'nickel', 0, 0, f * 0.15, r - 0.085, 0.026, b + 0.061, 0.004);
  return batch(g);
}
function frontCover(p, i, f) {
  const g = group(p, xs[i], 0, 0);
  if (f < 0) g.rotation.y = PI;
  const r = rr[i],
    through = f === 1 ? i === 0 : i === 2,
    b = through ? [0.177, 0, 0.245][i] : 0;
  turn(g, 'black', 0, 0, 0.035, r, 0.07, b);
  turn(g, 'steel', 0, 0, 0.127, r, 0.15, b, 0.022);
  turn(g, 'bright', 0, 0, 0.203, r * 0.96, 0.012, r * 0.93, 0.002);
  turn(g, 'nickel', 0, 0, 0.202, r * 0.641, 0.013, r * 0.61, 0.002);
  const brushed = turn(g, 'steel', 0, 0, 0.213, r * 0.612, 0.034, b, 0.011);
  // Tangentially brushed highlights on the circular milled end face.
  brushed.material = brushed.material.clone();
  brushed.material.onBeforeCompile = (s) => {
    s.vertexShader =
      'varying vec3 localP;\n' +
      s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nlocalP=position;');
    s.fragmentShader =
      'varying vec3 localP;\n' +
      s.fragmentShader.replace(
        '#include <opaque_fragment>',
        'float a=atan(localP.y,localP.x);float band=pow(abs(sin(a+0.54+vViewPosition.x*.09)),7.);float b=pow(abs(sin(a-0.8+vViewPosition.x*.05)),11.);outgoingLight=outgoingLight*(.85+.52*band)+vec3(.55,.65,.72)*(.03+.21*band+.135*b+.012*sin(length(localP.xy)*488.));\n#include <opaque_fragment>',
      );
  };
  brushed.material.customProgramCacheKey = () => 'brushed';
  if (through) {
    turn(g, 'iron', 0, 0, 0.232, b + 0.077, 0.058, b - 0.008);
    turn(g, 'seal', 0, 0, 0.265, b + 0.044, 0.052, b - 0.03);
    turn(g, 'nickel', 0, 0, 0.268, b + 0.056, 0.012, b + 0.04, 0.004);
  }
  for (let j = 0; j < 6; j++)
    hex(
      g,
      'iron',
      r * 0.797 * cos(((j + 0.5) * PI) / 3),
      r * 0.797 * sin(((j + 0.5) * PI) / 3),
      0.211,
      0.063,
      0.076,
    );
  return batch(g);
}
const bolts = [
  [-3.53, -1.55],
  [-3.53, 1.55],
  [3.53, -1.55],
  [3.53, 1.55],
  [-1.82, -1.69],
  [-1.82, 1.69],
  [0.23, -1.69],
  [0.23, 1.69],
  [2.54, -1.69],
  [2.54, 1.69],
];
function arch(s, r, x0, y0) {
  s.moveTo(-x0, 0.08);
  s.lineTo(-x0, y0 - r);
  s.absarc(-x0 + r, y0 - r, r, PI, PI / 2, true);
  s.lineTo(x0 - r, y0);
  s.absarc(x0 - r, y0 - r, r, PI / 2, 0, true);
  s.lineTo(x0, 0.08);
}
function housing(top) {
  const g = group(),
    f = top ? 1 : -1,
    m = top ? 'lip' : 'paint';
  // Split bearing seats use complementary, real semicircular cuts.
  for (let side of [-1, 1]) {
    const s = new T.Shape();
    if (top) arch(s, 1.31, 3.386, 2.003);
    else {
      s.moveTo(-3.38, -0.07);
      s.lineTo(-3.38, -1.98);
      s.lineTo(3.38, -1.98);
      s.lineTo(3.38, -0.07);
    }
    for (let i = 2; i >= 0; i--) {
      const r = rr[i] * 0.811,
        x = xs[i],
        a = Math.asin(0.07 / r);
      s.lineTo(x + r * cos(a), f * 0.07);
      s.absarc(x, 0, r, f * a, f * (PI - a), !top);
    }
    s.closePath();
    ext(g, m, s, 0.155, 0, 0, side * 1.39, 0.013, 26);
    for (let i = 0; i < 3; i++) {
      const r = rr[i] * 1.14,
        a = rr[i] * 0.811;
      const seat = new T.Shape();
      seat.absarc(0, 0, r, 0, PI, false);
      seat.lineTo(-a, 0);
      seat.absarc(0, 0, a, PI, 0, true);
      seat.closePath();
      const boss = ext(g, m, seat, 0.49, xs[i], f * 0.013, side * 1.565, 0.013, 28);
      if (!top) boss.rotation.z = PI;
      if (!top) block(g, 'paint', xs[i], -1.252, side * 1.602, 0.178, 1.369, 0.326, 0.026);
    }
    for (let x of [-1.82, 0.23, 2.54]) block(g, m, x, f * 0.188, side * 1.596, 0.374, 0.383, 0.519, 0.031);
  }
  // Split the flange into bridges so it cannot cross a shaft or mask the bearing seats.
  for (const side of [-1, 1]) {
    const sideFlange = rounded(0.43, 3.695, 0.115);
    for (const z of [-1, 1]) cut(sideFlange, side * 0.02, z * 1.55, 0.094);
    ext(g, m, sideFlange, 0.161, side * 3.51, 0.095 * f, 0, 0.013).rotation.x = -PI / 2;
    const stops = [-3.33, ...xs.flatMap((x, i) => [x - rr[i] * 0.88, x + rr[i] * 0.88]), 3.33];
    for (let j = 0; j < stops.length; j += 2) {
      const left = stops[j],
        right = stops[j + 1],
        mid = (left + right) / 2;
      if (right - left < 0.05) continue;
      const span = rounded(right - left, 0.511, 0.027);
      if (j > 0) cut(span, [-1.82, 0.23, 2.54][j / 2 - 1] - mid, -side * 0.092, 0.093);
      ext(g, m, span, 0.161, mid, 0.095 * f, side * 1.598, 0.013).rotation.x = -PI / 2;
    }
  }
  if (!top) {
    for (let x of [-3.31, 3.31]) block(g, 'paint', x, -1.006, 0, 0.169, 1.874, 2.78, 0.045);
    const base = rounded(7.22, 4.05, 0.233);
    for (let a of [-1, 1])
      for (let b of [-1, 1]) {
        cut(base, 3.255 * a, 1.731 * b, 0.135);
        axial(g, 'inner', 3.255 * a, -1.87, 1.731 * b, 0.189, 0.014, 0.133, 0.003);
      }
    const foot = ext(g, 'paint', base, 0.243, 0, -2.003, 0, 0.028);
    foot.rotation.x = -PI / 2;
    for (let x of [-3.256, 3.256])
      for (let z of [-1, 1]) block(g, 'paint', x, -1.03, z * 0.829, 0.35, 1.76, 0.179, 0.042);
    for (const [y, z, color] of [
      [-0.63, -0.12, 'red'],
      [-1.595, 0.604, 'iron'],
    ]) {
      const drain = group(g, 3.375, y, z);
      drain.rotation.y = PI / 2;
      turn(drain, 'paint', 0, 0, 0.058, 0.193, 0.173);
      turn(drain, 'brass', 0, 0, 0.156, 0.146, 0.063);
      turn(drain, color, 0, 0, 0.231, 0.127, 0.13, 0, 0.013, 8);
    }
  } else {
    const roof = new T.Shape();
    arch(roof, 1.31, 3.386, 2.003);
    roof.lineTo(3.255, 0.083);
    roof.lineTo(3.255, 0.693);
    roof.absarc(2.076, 0.693, 1.179, 0, PI / 2, false);
    roof.lineTo(-2.076, 1.872);
    roof.absarc(-2.076, 0.693, 1.179, PI / 2, PI, false);
    roof.lineTo(-3.255, 0.083);
    roof.closePath();
    ext(g, 'lip', roof, 2.73, 0, 0, 0, 0.014, 30);
    for (let f of [-1, 1]) {
      let tab = poly([
        [2.389, 1.916],
        [3.43, 1.646],
        [3.602, 1.493],
        [3.602, 0.167],
        [3.316, 0.169],
        [2.38, 1.708],
      ]);
      cut(tab, 3.391, 1.375, 0.1);
      const fin = ext(g, 'lip', tab, 0.145, 0, 0, 0, 0.019);
      fin.scale.x = f;
    }
    block(g, 'paint', -0.36, 2.046, 0, 1.72, 0.09, 1.364, 0.045);
    block(g, 'seal', -0.36, 2.103, 0, 1.65, 0.031, 1.306, 0.012);
  }
  return batch(g);
}
function makeReducer() {
  const base = group(world),
    lower = housing(false),
    upper = housing(true);
  base.add(lower, upper);
  const hatch = group(base, -0.36, 0, 0);
  block(hatch, 'steel', 0, 0, 0, 1.635, 0.078, 1.3, 0.034);
  for (let x of [-0.697, 0.697])
    for (let z of [-0.54, 0.54]) hex(hatch, 'iron', x, 0.042, z, 0.064, 0.052, true);
  axial(hatch, 'gold', 0, 0.127, 0, 0.163, 0.169, 0, 0.018, 6);
  axial(hatch, 'brass', 0, 0.218, 0, 0.121, 0.051, 0, 0.01);
  axial(hatch, 'iron', 0, 0.245, 0, 0.045, 0.004, 0, 0.001);
  batch(hatch);
  const fasteners = bolts.map(([x, z]) => {
    let g = hex(base, 'iron', x, 0, z, 0.123, 0.157, true);
    turn(g, 'nickel', 0, 0, -0.205, 0.076, 0.425);
    return batch(g);
  });
  const trains = xs.map((x, i) => {
    const pivot = group(base),
      spin = group(pivot),
      rod = shaft(spin, i),
      rings = [-1, 1].map(() => bearing(pivot, i));
    const wheels =
      i === 0
        ? [wheel(spin, 18, 0.79, -1, 0.164, false)]
        : i === 1
          ? [wheel(spin, 72, 0.756, 1, 0.209), wheel(spin, 24, 0.867, -1, 0.209, false)]
          : [wheel(spin, 84, 0.818, 1, 0.244)];
    return { pivot, spin, rod, rings, wheels };
  });
  const covers = xs.flatMap((x, i) => [frontCover(base, i, 1), frontCover(base, i, -1)]);
  return { base, upper, lower, hatch, fasteners, trains, covers };
}
