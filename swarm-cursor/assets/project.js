// The project's millimetre coordinates stay separate from the display transform.
let manualShift = null;
const D = G.assembly,
  seq = D.sequence || {},
  probe = G.analysis,
  aqua = '#5cf2e5',
  amber = '#ffbf56',
  coral = '#ff644b',
  ice = '#e3f4fa';
const sim = (v) => V(v[0], v[2], -v[1]),
  mm = (v) => sim(v).sub(imported.mid).multiplyScalar(imported.scale);
function designMeshes() {
  const defs = new Map(),
    colors = new Map();
  function draw(s, pts) {
    if (typeof pts === 'number') s.absarc(0, 0, pts, 0, TAU, false);
    else {
      pts.forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y)));
      s.closePath();
    }
  }
  return D.parts.map((p) => {
    if (!defs.has(p.key)) {
      const s = new T.Shape();
      draw(s, p.outer);
      for (let [x, y, r] of p.holes) cut(s, x, y, r);
      if (p.void) {
        const q = new T.Path();
        draw(q, p.void);
        s.holes.push(q);
      }
      const b = min(0.94, p.h * 0.065),
        g = new T.ExtrudeGeometry(s, {
          depth: p.h - 2 * b,
          bevelOffset: -b,
          bevelSize: b,
          bevelThickness: b,
          bevelSegments: 2,
          curveSegments: 26,
        });
      g.translate(0, 0, -p.h / 2 + b);
      defs.set(p.key, g);
    }
    const geo = defs
      .get(p.key)
      .clone()
      .applyMatrix4(new T.Matrix4().makeBasis(...p.basis.map((q) => V(...q))).setPosition(...p.p));
    if (!colors.has(p.color)) {
      const col = new T.Color(p.color),
        metal = abs(col.r - col.g) + abs(col.r - col.b) < 0.29;
      colors.set(
        p.color,
        new T.MeshStandardMaterial({
          color: col,
          metalness: metal ? 0.68 : 0.43,
          roughness: metal ? 0.3 : 0.32,
        }),
      );
    }
    return { geo, name: p.key + '  ' + p.label, material: colors.get(p.color), row: p };
  });
}
function prepareProject() {
  const { items, scale } = imported;
  for (let p of items) {
    const row = p.row;
    p.offset = sim(row.spread).multiplyScalar(scale);
    const m = D.drives[row.drive];
    p.drive = m;
    p.axis = m ? sim({ x: [1, 0, 0], y: [0, 1, 0], z: [0, 0, 1] }[m.axis]) : null;
    p.pivot = m?.kind === 'rotate' ? mm(m.pivot) : V();
    p.signal = p.material.clone();
    p.signal.emissive.set(0x693006);
    p.signal.color.set(0xffac33);
    p.signal.metalness = 0.54;
    p.ghost = new T.MeshBasicMaterial({
      color: 0x50b7d3,
      transparent: true,
      opacity: 0.055,
      depthWrite: false,
    });
    p.ghostPen = new T.LineBasicMaterial({
      color: 0x8ceafa,
      transparent: true,
      opacity: 0.17,
      depthWrite: false,
    });
    p.brightPen = new T.LineBasicMaterial({
      color: 0x61efe3,
      transparent: true,
      opacity: 0.36,
      depthWrite: false,
    });
    p.offsetLen = p.offset.length();
    if (probe?.kind === 'radial') p.slice = abs(row.p[0] - probe.center[0]) < max(34, probe.radius * 0.24);
  }
  const links = seq.links || [];
  imported.links = links.length
    ? links.map(([key, xyz], i) => ({
        key,
        xyz,
        name: seq.flowLabels?.[i]?.[0] || D.groups[key].name,
        value: seq.flowLabels?.[i]?.[1] || '',
      }))
    : (D.flow || [])
        .map((key) => {
          let row = items.find((v) => v.row.group === key);
          return row && { key, xyz: row.row.p, name: D.groups[key].name, value: '' };
        })
        .filter(Boolean);
  imported.groupIds = Object.keys(D.groups);
  imported.maxSpread = Math.max(...items.map((p) => p.offsetLen));
  imported.defs = [...new Set(D.parts.map((p) => p.key + '   ' + p.label))];
  imported.phaseRate = (G.duration / 20) * D.slow;
}
function projectState(t) {
  const pack = E(t, 3.045, 3.715) * (1 - E(t, 3.74, 5.178));
  const wide = E(t, 4.62, 5.327),
    dark = E(t, 5.284, 5.916);
  const flow = E(t, 6.13, 6.85) * (1 - E(t, 10.208, 11.09));
  const inspect = E(t, 10.086, 11.764) * (1 - E(t, 16.62, 17.958));
  const detail = E(t, 11.68, 12.33) * (1 - E(t, 16.116, 16.83));
  const back = E(t, 16.417, 17.966);
  const fault = E(t, 14.069, 14.94) * (1 - E(t, 15.87, 16.56)),
    trial = manualShift === null ? (probe?.trial || 0) * fault : manualShift;
  const { size, links, maxSpread } = imported;
  const panel = cad.map((v, i) => mix(v, full[i], wide));
  const linear = probe?.kind === 'linear',
    radial = probe?.kind === 'radial',
    flange = probe?.kind === 'flange',
    sideView = radial || flange;
  const angle = track(t, [
    [3.04, 0.61, 0.41],
    [3.8, 0.39, 0.51],
    [5.59, -0.54, 0.28],
    [6.86, -0.705, 0.355],
    [9.74, -1.02, 0.254],
    [11.819, sideView ? -PI / 2 : -0.015, sideView ? 0 : 0.31],
    [16.61, sideView ? -PI / 2 : -0.015, sideView ? 0 : 0.31],
    [17.966, -0.779, 0.259],
    [20, -0.432, 0.366],
  ]);
  const [yaw, elev] = angle;
  const span =
    1.212 *
    max(
      (size.x * abs(cos(yaw)) + size.z * abs(sin(yaw))) / 1.74,
      size.y * cos(elev) + (size.x * abs(sin(yaw)) + size.z * abs(cos(yaw))) * sin(elev),
    );
  const regular = max(1.18, span) + pack * maxSpread * 1.07;
  const analytic = sideView
    ? probe.radius * imported.scale * 2.95
    : linear
      ? max(size.y * 1.6, size.x * 0.964)
      : regular;
  const aim = sideView
    ? mm(probe.center).add(
        V(0, 0.073 * probe.radius * imported.scale, -0.484 * probe.radius * imported.scale),
      )
    : V(-0.13 * size.x, 0, 0);
  const target = V(-0.104 * max(0, size.z - size.x * 0.29) * E(t, 4, 6), -0.027 * regular, 0).lerp(
    aim,
    inspect,
  );
  const cam = makeCamera(
    panel,
    yaw,
    elev,
    mix(regular, analytic, inspect),
    ...target.toArray(),
    mix(24, sideView ? 99 : 36, inspect),
  );
  const tr = ramp(t, 6.48, 9.62) * max(0, links.length - 1);
  const active = links.length ? links[min(links.length - 1, Math.floor(tr + 0.25))] : null;
  // One time law drives all moving objects, including the ease into a held measurement.
  let driveSeconds = imported.phaseRate * max(0, t - 5.236);
  if (probe) {
    const m = D.drives[probe.drive],
      rate = (m.rpm || m.cpm || 0) / 60;
    if (rate !== 0) {
      const peak = sideView ? probe.phase / TAU : 0.5 - (m.phase || 0) / 360;
      const turns = rate * imported.phaseRate * 6.07;
      const at = (peak + Math.round(turns - peak)) / rate;
      const frozen = at > 0 ? at : at + 1 / abs(rate);
      const start = 5.236,
        duration = 12.71 - start,
        coast = 1.33;
      const u = clamp(t - start, 0, duration),
        d = max(0, u - duration + coast);
      const elapsed = u - (d * d) / (2 * coast);
      const after = max(0, t - 16.56);
      driveSeconds =
        (frozen * elapsed) / (duration - coast * 0.5) +
        imported.phaseRate * (after < 0.84 ? (after * after) / 1.68 : after - 0.42);
    }
  }
  return {
    t,
    cam,
    panel,
    pack,
    flow,
    inspect,
    detail,
    trial,
    back,
    fault,
    wide,
    dark,
    tr,
    active,
    linear,
    radial,
    flange,
    driveSeconds,
  };
}
function groupExplosion(p, s) {
  let h = imported.groupIds.indexOf(p.row.group) / max(1, imported.groupIds.length - 1);
  return E(s.t, 3.05 + h * 0.19, 3.69 + h * 0.14) * (1 - E(s.t, 3.675 + 0.771 * h, 4.318 + 0.788 * h));
}
function pose(p, s) {
  const m = p.drive,
    phase = s.driveSeconds;
  const delta = p.offset.clone().multiplyScalar(groupExplosion(p, s)),
    rot = new T.Quaternion();
  if (m?.kind === 'rotate') {
    let theta = (TAU * phase * m.rpm) / 60;

    rot.setFromAxisAngle(p.axis, theta);
    delta.add(p.pivot).sub(p.pivot.clone().applyQuaternion(rot));
  } else if (m?.kind === 'slide') {
    let q = 0.5 - 0.5 * cos((phase * m.cpm * TAU) / 60 + (m.phase * PI) / 180);

    delta.addScaledVector(p.axis, m.stroke * imported.scale * q);
  }
  if (s.radial && p.row.group === probe.plateGroup) delta.y += s.trial * imported.scale;
  return { delta, rot };
}
function projectPose(s) {
  const flowSet = new Set(D.flow || []);
  for (const p of imported.items) {
    const { delta, rot } = pose(p, s),
      id = p.row.group;
    p.g.position.copy(delta);
    p.g.quaternion.copy(rot);
    p.g.visible = true;
    p.edges.visible = false;
    p.body.visible = true;
    p.body.scale.setScalar(1);
    p.body.material = p.material;
    p.body.castShadow = true;
    let ghost = 0,
      hot = false;
    if (flowSet.size && !flowSet.has(id)) ghost = s.flow;
    if (s.flow > 0.23 && id === s.active?.key) hot = true;
    if (s.flange && p.row.id !== probe.fixedID) ghost = max(ghost, s.inspect);
    if (s.radial && s.inspect > 0) {
      const keep =
        p.row.id === probe.fixedID ||
        (p.row.drive === probe.drive && (p.slice || (p.row.key !== probe.moving && p.radius > 1.83)));
      if (!keep) ghost = max(ghost, s.inspect);
      if (p.row.id === probe.instance && s.inspect > 0.653) hot = true;
    } else if (s.linear && s.inspect > 0.46 && p.row.id === probe.instance) hot = true;
    if (ghost > 0.03) {
      p.g.visible = !(s.radial && s.inspect > 0.942 && !p.slice && p.row.id !== probe.fixedID);
      p.body.material = p.ghost;
      p.ghost.opacity = 0.035 + 0.42 * (1 - ghost) ** 2;
      p.body.castShadow = false;
      p.edges.visible = ghost > 0.27 && s.inspect < 0.95;
      p.edges.material = p.ghostPen;
      p.ghostPen.opacity = (0.044 + 0.076 * (1 - ghost)) * min(1, ghost * 1.74);
    } else if (hot) {
      p.body.material = p.signal;
      p.edges.visible = true;
      p.edges.material = p.brightPen;
    }
    if (ghost > 0.4 && s.inspect > 0.982) p.g.visible = false;
    if (p.edges.visible) p.edges.geometry.setDrawRange(0, Infinity);
  }
  world.updateMatrixWorld(true);
}
function designHits(s) {
  const { t, cam, panel } = s;
  return Array.from({ length: N }, (_, i) => {
    const m = imported.items.length,
      j = Math.floor(((i + 0.35) * m) / N),
      p = imported.items[j];
    const { delta, rot } = pose(p, s);
    const u = frac((i + 1) * 0.671 + max(0, t - 3.17) * 0.18) * 14;
    let v = p.probes[Math.floor(u)]
      .clone()
      .lerp(p.probes[Math.floor(u) + 1], ease(frac(u)))
      .applyQuaternion(rot)
      .add(delta)
      .project(cam);
    const a = (TAU * i) / N,
      home = center(panel),
      end = add(home, panel[2] * v.x * 0.5, -panel[3] * v.y * 0.5);
    let pos = route(add(home, 252 * cos(a), 114 * sin(a)), end, E(t, 3.031, 3.591), 0.23);
    pos = route(
      pos,
      add(home, 536 * cos(a + 4 * t), 325 * sin(a + 4 * t)),
      E(t, 4.501 + rnd(i) * 0.232, 5.071),
      0.24,
    );
    pos = route(pos, home, E(t, 4.975 + rnd(i) * 0.102, 5.469), 0.27);
    return [...pos, 1 - E(t, 5.28, 5.536), ramp(t, 4.02 + rnd(i) * 0.42, 4.29 + rnd(i) * 0.41)];
  });
}
function scenePoint(xyz, s) {
  const v = mm(xyz).project(s.cam);
  return [W * 0.5 * (1 + v.x), H * 0.5 * (1 - v.y)];
}
function glow(points, color, width = 3, blur = 18) {
  c.save();
  c.shadowColor = color;
  c.shadowBlur = blur * ratio;
  line(points, color, width);
  c.restore();
}
function beacon(p, col, r = 7) {
  c.save();
  c.shadowBlur = 17 * ratio;
  c.shadowColor = col;
  circle(...p, r + 7, '#00121899', col, 1.3);
  circle(...p, r, col);
  circle(...p, r * 0.4, 'white');
  c.restore();
}
function techStage(s) {
  const { t, cam } = s;
  const g = c.createRadialGradient(W * 0.595, H * 0.393, 3, W * 0.595, H * 0.49, 1230);
  g.addColorStop(0, '#183e54');
  g.addColorStop(0.55, '#0b2132');
  g.addColorStop(1, '#030b15');
  rect(0, 0, W, H, g);
  c.save();
  c.globalAlpha = 0.42;
  for (let y = 42; y < H; y += 46) for (let x = 27; x < W; x += 46) rect(x, y, 1.7, 1.7, '#7190a2');
  c.globalAlpha = 0.48 * (1 - s.inspect);
  function q(vec) {
    vec.project(cam);
    return [(1 + vec.x) * 960, (1 - vec.y) * 540];
  }
  for (let j = -16; j <= 16; j++) {
    let y = -imported.size.y / 2 - 0.066,
      k = j * 0.56,
      col = j % 4 ? '#23445a' : '#31566e';
    line([q(V(k, y, -9)), q(V(k, y, 9))], col, 1);
    line([q(V(-9, y, k)), q(V(9, y, k))], col, 1);
  }
  c.restore();
  lightMode(true, t);
  sky.intensity = 0.78;
  key.intensity = 2.4;
  scene.environmentIntensity = 1.18;
  gl.toneMappingExposure = 1.08;
  paintWorld(full, cam);
  rect(0, 0, W, 268, grad(0, 0, 0, 268, [0, '#020912b5'], [1, '#02091200']));
  rect(0, 864, W, 216, grad(0, 864, 0, H, [0, '#02091200'], [1, '#020912dc']));
  if (t < 10.983) transmission(s);
  if (t > 10.32 && t < 17.22) measurement(s);
  if (t < 17.22) {
    c.save();
    c.globalAlpha = E(t, 5.886, 6.4) * (1 - E(t, 16.89, 17.2));
    label(D.code + '    /    REV. ' + D.rev, 1819, 79, 22, '#bcd5df', 'right', 550);
    label(
      '几何推演   ·   ' + (D.drives && Object.keys(D.drives).length ? '运动示意' : '结构示意'),
      1819,
      114,
      20,
      '#a1bdc9',
      'right',
    );
    c.restore();
  }
}
function heading(no, title, lead) {
  label(no, 101, 99, 22, aqua, 'left', 600);
  label(title, 99, 171, 51, ice, 'left', 650);
  if (lead) label(lead, 102, 236, 24, '#adcadb', 'left', 480);
}
function transmission(s) {
  const { tr, t, active } = s,
    { links } = imported;
  c.save();
  c.globalAlpha = E(t, 5.81, 6.44) * (1 - E(t, 10.168, 10.602));
  heading(
    '01   /   ' + (links.length ? '传递路径' : '装配关系'),
    seq.flowTitle || D.overviewTitle || D.title,
    seq.flowDetail || D.subtitle,
  );
  if (links.length) {
    const pts = links.map((p) => scenePoint(p.xyz, s));
    c.save();
    c.setLineDash([7, 10]);
    line(pts, '#7ededdaa', 1.9);
    c.restore();
    const n = Math.floor(tr),
      progress = tr - n;
    const dot = blend(pts[n], pts[min(n + 1, pts.length - 1)], progress);
    glow(pts.slice(0, n + 1).concat([dot]), aqua, 4.4);
    for (let j = 0; j <= n; j++) circle(...pts[j], 6, '#09202e', aqua, 2.7);
    beacon(dot, amber, 8);
    if (active) {
      const a = pts[links.indexOf(active)],
        left = a[0] < 890,
        right = a[0] > 1280;
      const x = left ? max(236, a[0] - 230) : min(1630, a[0] + 232),
        y = clamp(a[1] - (left ? 108 : 162), 332, 776);
      const side = x > a[0] ? 1 : -1;
      line([a, [x, y], [x + side * 145, y]], amber, 2.1);
      c.save();
      c.shadowBlur = 16 * ratio;
      c.shadowColor = '#021628';
      label(active.name, x + side * 75, y - 28, 30, ice, 'center', 650);
      c.restore();
      label(active.name, 102, 893, 34, aqua, 'left', 550);
      if (active.value) label(active.value, 98, 977, 65, ice, 'left', 610);
    }
    const items = links.filter((v, i) => !i || v.key !== links[i - 1].key);
    const w = min(204, 1005 / items.length),
      x0 = 1810 - (items.length - 1) * w;
    items.forEach((m, i) => {
      const x = x0 + i * w,
        y = 951,
        status =
          items.indexOf(m) === items.filter((a) => links.indexOf(a) <= links.indexOf(active)).length - 1,
        done = links.indexOf(m) <= tr;
      if (i > 0)
        line(
          [
            [x - w + 11, y],
            [x - 11, y],
          ],
          done ? aqua : '#628091',
          1.8,
        );
      circle(x, y, status ? 10 : 6, status ? amber : done ? aqua : '#456275');
      label(
        D.groups[m.key].name.slice(0, 7),
        x,
        y + 45,
        22,
        status ? amber : ice,
        'center',
        status ? 650 : 450,
      );
    });
  } else {
    label(
      D.parts.length + ' 个实例   /   ' + Object.keys(D.groups).length + ' 个功能组',
      98,
      963,
      38,
      ice,
      'left',
      550,
    );
  }
  c.restore();
}
function readout(x, y, name, str, color) {
  label(name, x, y, 23, '#a6c3d2', 'left', 500);
  label(str, x - 2, y + 52, 46, color, 'left', 570);
}
function measurement(s) {
  const { t, detail, trial } = s;
  c.save();
  c.globalAlpha = E(t, 10.36, 11.31) * (1 - E(t, 16.54, 17.09));
  heading(
    '02   /   ' + (probe ? '几何复算' : '结构复核'),
    seq.question || D.checks[0]?.name || D.title,
    probe ? probe.instance + '    ×    ' + probe.fixedID : '',
  );
  if (!probe) {
    const chk = D.checks[0],
      facts = chk
        ? [
            [chk.name, chk.value + ' ' + chk.unit],
            ['判据', chk.rule + ' ' + chk.limit + ' ' + chk.unit],
          ]
        : D.facts;
    facts.slice(0, 3).forEach(([k, v], i) => readout(98, 640 + i * 124, k, v, ice));
    c.restore();
    return;
  }
  let value = probe.value + trial;
  const pass = probe.rule === '>' ? value > probe.limit : value >= probe.limit;
  const color = value < -0.00001 ? coral : pass && value > 0.00001 ? aqua : amber;
  function pt(x, y, z) {
    return scenePoint([x, y, z], s);
  }
  c.save();
  c.globalAlpha *= detail;
  if (s.flange) {
    const [x, y, z] = probe.center,
      mid = pt(x, y, z),
      peak = pt(x, y, z + probe.radius);
    const r = mid[1] - peak[1],
      factor = r / probe.radius;
    const turn = (s.driveSeconds * D.drives[probe.drive].rpm * TAU) / 60;
    c.save();
    c.setLineDash([12, 9]);
    circle(...mid, probe.pitch * factor, null, '#87e3e2', 2.1);
    line(
      [
        [mid[0] - r - 26, mid[1]],
        [mid[0] + r + 26, mid[1]],
      ],
      '#c1ebfa99',
      1.5,
    );
    line(
      [
        [mid[0], mid[1] - r - 26],
        [mid[0], mid[1] + r + 26],
      ],
      '#c1ebfa99',
      1.5,
    );
    c.restore();
    beacon(mid, aqua, 4);
    for (const [i, u, v, h] of probe.holes) {
      const p = pt(x, y + u * cos(turn) - v * sin(turn), z + u * sin(turn) + v * cos(turn));
      circle(...p, h * factor, null, probe.focus === i ? amber : aqua, 3);
      if (probe.focus !== i) continue;
      const unit = (p[0] - mid[0]) / (probe.pitch * factor),
        up = (p[1] - mid[1]) / (probe.pitch * factor);
      const edge = add(mid, unit * r, up * r),
        bore = add(p, h * unit * factor, h * up * factor);
      glow([bore, edge], amber, 5);
      beacon(bore, amber, 4);
      beacon(edge, amber, 4);
      const x0 = mid[0] + r * 0.75;
      for (let P of [bore, edge]) line([P, [x0, P[1]]], amber, 1.8);
      line(
        [
          [x0, bore[1]],
          [x0, edge[1]],
        ],
        amber,
        2.8,
      );
      label(value.toFixed(3) + ' mm', x0 + 16, (bore[1] + edge[1]) / 2, 29, amber, 'left', 620);
    }
    readout(103, 334, '法兰半径   R', probe.radius.toFixed(2) + ' mm', ice);
    readout(103, 451, '分布圆半径   P', probe.pitch.toFixed(2) + ' mm', ice);
    readout(103, 568, '孔半径   r', probe.holeRadius.toFixed(3) + ' mm', ice);
    label('R − P − r', 103, 719, 27, '#a7c4d2');
  } else if (s.radial) {
    const [x, y, z] = probe.center,
      R = probe.radius,
      H0 = probe.height;
    const pivot = pt(x, y, z),
      peak = pt(x, y, z + R),
      bound = pt(x, y, z + H0 + trial);
    const r = hypot(pivot[0] - peak[0], pivot[1] - peak[1]);
    const u = E(t, 11.65, 12.733);
    c.save();
    c.setLineDash([9, 13]);
    circle(...pivot, r, null, '#7aafbd', 1.8);
    line(
      [
        [pivot[0] - r - 65, pivot[1]],
        [pivot[0] + r + 79, pivot[1]],
      ],
      '#72adbd99',
      1.5,
    );
    line(
      [
        [pivot[0], peak[1] - 106],
        [pivot[0], pivot[1] + r + 56],
      ],
      '#83adbd99',
      1.6,
    );
    c.restore();
    const arc = Array.from({ length: 161 }, (_, k) => pointOn(r, TAU * ((u * k) / 160) - PI / 2, pivot));
    glow(arc, aqua, 3.5);
    beacon(arc.at(-1), amber, 7.5);
    for (let k = 0; k < 72; k++) {
      const a = (k * TAU) / 72;
      line(
        [pointOn(r + 8, a, pivot), pointOn(r + (k % 6 ? 17 : 27), a, pivot)],
        k % 6 ? '#5a8699' : '#a5d6e2',
        1.5,
      );
    }
    const guideX = pivot[0] + r + 68;
    c.save();
    c.setLineDash([8, 7]);
    line(
      [
        [pivot[0] - r * 0.73, peak[1]],
        [guideX, peak[1]],
      ],
      amber,
      2,
    );
    c.restore();
    glow(
      [
        [pivot[0] - r * 1.14, bound[1]],
        [guideX, bound[1]],
      ],
      color,
      3.7,
    );
    line(
      [
        [guideX, peak[1]],
        [guideX, bound[1]],
      ],
      color,
      3,
    );
    for (let y of [peak[1], bound[1]])
      line(
        [
          [guideX - 10, y],
          [guideX + 10, y],
        ],
        color,
        3.5,
      );
    if (value < 0) {
      const w = sqrt(max(0, r * r - (pivot[1] - bound[1]) ** 2));
      c.save();
      clip([pivot[0] - r, peak[1], 2 * r, bound[1] - peak[1]]);
      c.beginPath();
      c.arc(...pivot, r, 0, TAU);
      c.clip();
      circle(...pivot, r, '#ff351985');
      for (let k = -w - 70; k <= w + 70; k += 11)
        line(
          [
            [pivot[0] + k, bound[1]],
            [pivot[0] + k + 100, bound[1] - 100],
          ],
          '#ff7867',
          2.3,
        );
      c.restore();
    }
    beacon(pivot, aqua, 5);
    line([pivot, pointOn(r, -0.762, pivot)], amber, 2.3);
    label('R ' + R.toFixed(3), pivot[0] + 0.61 * r, pivot[1] - 0.445 * r, 23, amber, 'center', 570);
    label(
      seq.planeLabel || D.parts.find((p) => p.id === probe.fixedID).label + '下表面',
      guideX - 20,
      bound[1] - 33,
      22,
      ice,
      'right',
      500,
    );
    readout(103, 365, '回转半径   R', R.toFixed(3) + ' mm', ice);
    readout(103, 494, '轴心到罩板   H', (H0 + trial).toFixed(3) + ' mm', ice);
    label(
      trial ? '假设罩板' + (trial < 0 ? '下移 ' : '上移 ') + abs(trial).toFixed(3) + ' mm' : '设计位置',
      103,
      671,
      26,
      trial ? amber : '#bed6df',
      'left',
      540,
    );
    label('H − R', 103, 725, 25, '#a7c4d2');
  } else {
    const p = pt(probe.face, 0, 0),
      q = pt(probe.stop, 0, 0);
    for (let a of [p, q]) {
      line([a, [a[0], 826]], aqua, 2);
      beacon(a, aqua, 5);
    }
    line(
      [
        [p[0], 810],
        [q[0], 810],
      ],
      color,
      3,
    );
    label(value.toFixed(2) + ' mm', (p[0] + q[0]) / 2, 860, 31, color, 'center', 600);
    readout(103, 361, '给定行程', probe.stroke + ' mm', ice);
    label('右端极限位置', 103, 730, 26, ice);
  }
  label((value > 0 ? '+' : '') + value.toFixed(3), 96, 810, 97, color, 'left', 660);
  label('mm', 115 + c.measureText((value > 0 ? '+' : '') + value.toFixed(3)).width, 834, 32, color);
  label(
    s.flange && value > 0
      ? '孔壁至法兰外缘'
      : value < -0.00001
        ? '轮廓相交'
        : value > 0.00001
          ? pass
            ? '存在间隙'
            : '未达到要求间隙'
          : '轮廓相切',
    103,
    906,
    34,
    color,
    'left',
    650,
  );
  label('名义几何  /  未计变形与公差', 103, 985, 23, '#a7c3d0');
  c.restore();
  c.restore();
}
function projectAt(t, draw) {
  if (!draw && t >= 5.55) return [];
  if (t < 3.04) return modelAt(t, draw);
  const s = projectState(t);
  if (draw) {
    projectPose(s);
    if (t < 5.95) {
      lightMode(false);
      rect(0, 0, W, H, '#edf0f3');
      if (s.wide < 1) toolbar(t, imported.defs);
      bg(s.panel);
      paintWorld(s.panel, s.cam);
      if (s.wide < 0.95) {
        c.save();
        c.globalAlpha = 1 - s.wide;
        triad(355, 959);
        rect(1616, 973, 251, 35, '#213749bb');
        label('装配动效   /   ' + D.parts.length + ' 个实例', 1742, 992, 17, 'white', 'center');
        c.restore();
      }
    }
    if (t > 5.25 && t < 17.8) sweep(t, 5.269, 5.945, () => techStage(s));
    if (t >= 17.024)
      sweep(t, 17.024, 17.782, () =>
        studioPass(s.cam, -imported.size.y / 2, [imported.size.x * 0.435, imported.size.z * 0.37]),
      );
  }
  return t < 5.55 ? designHits(s) : [];
}
