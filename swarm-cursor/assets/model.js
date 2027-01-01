// Static mesh import. Each part stays in its original assembly frame at rest.
let imported;
function stepParts(buf) {
  const dv = new DataView(buf);
  if (dv.getUint32(0) !== 0x53574331) throw Error('STEP 缓存格式错误');
  let head = 4,
    items = [];
  while (head < buf.byteLength) {
    const n = dv.getUint32(head, true),
      nT = dv.getUint32(head + 4, true);
    head += 8;
    const geo = new T.BufferGeometry();
    geo.setAttribute('position', new T.BufferAttribute(new Float32Array(buf, head, n * 3), 3));
    head += n * 12;
    geo.setIndex(new T.BufferAttribute(new Uint32Array(buf, head, nT * 3), 1));
    head += nT * 12;
    geo.computeVertexNormals();
    items.push({ geo });
  }
  return items;
}
async function initModel() {
  const raw = Uint8Array.from(atob(G.payload || ''), (ch) => ch.charCodeAt(0)).buffer;
  let items = [];
  if (G.mode === 'project') items = designMeshes();
  else if (G.fmt === 'step') items = stepParts(raw);
  else if (G.fmt === 'stl') items = [{ geo: new T.STLLoader().parse(raw) }];
  else {
    const manager = new T.LoadingManager();
    manager.setURLModifier((u) => {
      if (!/^(blob:|data:)/.test(u)) throw Error('GLB 含外部文件，请导出内嵌资源的 GLB');
      return u;
    });
    const gltf = await new T.GLTFLoader(manager).parseAsync(raw, '');
    gltf.scene.updateMatrixWorld(true);
    gltf.scene.traverseVisible((o) => {
      if (!o.isMesh) return;
      if (o.isSkinnedMesh) throw Error('请先把蒙皮模型烘焙到静态姿态');
      const push = (m) =>
        items.push({ geo: o.geometry.clone().applyMatrix4(m), name: o.name, material: o.material });
      if (o.isInstancedMesh)
        for (let i = 0; i < o.count; i++) {
          const m = new T.Matrix4();
          o.getMatrixAt(i, m);
          push(m.premultiply(o.matrixWorld));
        }
      else push(o.matrixWorld);
    });
  }
  const bounds = new T.Box3();
  for (let part of items) {
    const g = part.geo;
    if (!g.getAttribute('normal')) g.computeVertexNormals();
    if (G.up === 'z') g.rotateX(-PI / 2);
    else if (G.up === 'x') g.rotateZ(PI / 2);
    g.rotateY((G.yaw * PI) / 180);
    g.computeBoundingBox();
    bounds.union(g.boundingBox);
  }
  const extent = bounds.getSize(V()),
    mid = bounds.getCenter(V()),
    scale = 6.1 / max(...extent.toArray());
  if (!items.length || !Number.isFinite(scale)) throw Error('未发现有效三维几何');
  const size = extent.multiplyScalar(scale);
  items.sort((a, b) => b.geo.boundingBox.getSize(V()).length() - a.geo.boundingBox.getSize(V()).length());
  const pen = new T.LineBasicMaterial({ color: 0x1b5d94, transparent: true, opacity: 0.93 });
  const landing = new T.LineBasicMaterial({ color: 0xdf8500, transparent: true, opacity: 0.79 });
  for (let i = 0; i < items.length; i++) {
    const p = items[i],
      g = p.geo;
    g.translate(-mid.x, -mid.y, -mid.z);
    g.scale(scale, scale, scale);
    g.computeBoundingBox();
    p.center = g.boundingBox.getCenter(V());
    p.radius = g.boundingBox.getSize(V()).length() * 0.5;
    p.name = p.name || '实体 ' + String(i + 1).padStart(3, '0');
    const dir = p.center.clone();
    if (dir.length() < 0.02) dir.set(sin(i * 1.8), i % 2 ? 1 : -1, cos(i * 1.8));
    const lead = dir.normalize();
    p.offset = lead.multiplyScalar(items.length > 1 ? (i === 0 ? 0.19 : 0.55 + rnd(i * 2) * 0.85) : 0);
    p.g = group(world);
    p.body = mesh(
      p.g,
      g,
      p.material ||
        mat[
          i === 0
            ? 'paint'
            : p.radius < 0.26
              ? 'steel'
              : ['steel', 'nickel', 'lip', 'bright', 'gold', 'steel', 'paint'][i % 7]
        ],
    );
    const e = new T.EdgesGeometry(g, 23);
    p.edges = new T.LineSegments(e, pen);
    p.g.add(p.edges);
    p.vertices = e.attributes.position.count ? e.attributes.position : g.attributes.position;
    p.phase = i / (items.length || 1);
    p.begin = 3.91 + 5.44 * p.phase;
    p.probes = Array.from({ length: 16 }, (_, j) =>
      V().fromBufferAttribute(p.vertices, Math.floor(rnd(i * 41 + j * 6 + 1) * p.vertices.count)),
    );
  }
  imported = { items, size, pen, landing, mid, scale };
  if (G.mode === 'project') prepareProject();
  report(
    G.fmt.toUpperCase() +
      ' · ' +
      items.length +
      ' 个网格，规整后外接尺寸 ' +
      size
        .toArray()
        .map((n) => n.toFixed(2))
        .join(' × '),
  );
}
function modelCamera(panel, yaw, pitch, swell, pad) {
  const v = imported.size,
    aspect = panel[2] / panel[3];
  const w = abs(v.x * cos(yaw)) + abs(v.z * sin(yaw));
  const h = abs(v.y * cos(pitch)) + abs(sin(pitch)) * (abs(v.x * sin(yaw)) + abs(v.z * cos(yaw)));
  const span = pad * max((w + swell) / aspect, h + swell, 1.2);
  return makeCamera(panel, yaw, pitch, span, 0, -0.018 * span, 0, 33);
}
function modelAt(t, draw) {
  if (!draw && (t > 12.39 || (t > 7.39 && t < 8.42))) return [];
  const { items, size, pen, landing } = imported,
    count = items.length;
  const slide = E(t, 11.58, 12.21),
    panel = cad.map((v, i) => mix(v, full[i], slide));
  const split = t >= 0.69 && t < 3.04,
    exploded = E(t, 2.991, 3.77) * (1 - E(t, 6.99, 9.968));
  const views = split ? panes : [panel],
    cams = split
      ? [
          modelCamera(panes[0], 0, 0.001, 0, 1.23),
          modelCamera(panes[1], 0.0, 1.569, 0, 1.21),
          modelCamera(panes[2], 0.63, 0.45, 0, 1.132),
        ]
      : [
          modelCamera(
            panel,
            0.5 -
              0.97 * E(t, 3, 5.53) +
              1.075 * E(t, 5.53, 10.88) +
              0.126 * E(t, 10.88, 12.53) -
              0.76 * E(t, 12.53, 20),
            0.283 + 0.245 * sin(E(t, 2.85, 11.46) * PI) + 0.057 * sin(E(t, 12, 20) * PI),
            exploded * 1.87,
            1.184 - 0.16 * E(t, 6.91, 7.8) * (1 - E(t, 8.2, 8.96)),
          ),
        ];
  const ready = E(t, 0.845, 1.997);
  if (draw)
    for (let i = 0; i < items.length; i++) {
      const p = items[i],
        snap = E(t, p.begin, p.begin + 0.734);
      const show = E(t, 1.715 + 0.762 * p.phase, 2.116 + 0.762 * p.phase);
      p.g.position.copy(p.offset).multiplyScalar(exploded * (1 - snap));
      if (G.mode === 'project') {
        p.body.material = p.material;
        p.body.castShadow = true;
        p.g.quaternion.identity();
        p.g.visible = true;
      }
      p.body.visible = show > 0;
      p.body.scale.setScalar(0.943 + 0.057 * show);
      p.edges.visible = t > 0.78 && (t < 2.64 + 0.36 * p.phase || (t >= p.begin && t < p.begin + 0.721));
      p.edges.material = t < 3 ? pen : landing;
      p.edges.geometry.setDrawRange(
        0,
        2 * Math.floor(p.edges.geometry.attributes.position.count * ready * 0.5),
      );
    }
  if (draw) {
    lightMode(false);
    rect(0, 0, W, H, '#edf0f3');
    if (slide < 1)
      toolbar(
        t,
        items.slice(0, Math.ceil(count * E(t, 0.848, 2.77))).map((p) => p.name),
      );
    bg(panel);
    if (t < 12.81) {
      for (let i = 0; i < views.length; i++) {
        const v = views[i];
        if (split) {
          bg(v);
          rect(v[0], v[1] - 27, v[2], 27, '#f3f6f7', hair);
          line(
            [
              [v[0], v[1]],
              [v[0], v[1] + v[3]],
            ],
            grey,
          );
          label(
            G.name.slice(0, 26) + '    /    ' + ['前视', '俯视', '轴测'][i],
            v[0] + 18,
            v[1] - 13,
            13.6,
            nav,
          );
        }
        if (t < 0.785) circle(...origin, 5, '#c0322c');
        if (t > 3) ellipseShadow(v[0] + v[2] / 2, v[1] + v[3] * 0.8, v[2] * 0.32, 88, 0.18 * E(t, 5, 9));
        if (t > 0.786) paintWorld(v, cams[i]);
      }
      if (slide < 1) {
        c.save();
        c.globalAlpha = 1 - slide;
        triad(357, 955);
        rect(1634, 977, 232, 32, '#293b4cbb');
        label(
          '几何装配动效  ·  ' + (G.mode === 'project' ? G.assembly.code : G.fmt.toUpperCase()),
          1750,
          993,
          15,
          '#f6fafb',
          'center',
        );
        c.restore();
      }
    }
    sweep(t, 12.215, 12.79, () => studioPass(cams[0], -size.y / 2, [size.x * 0.44, size.z * 0.44]));
  }
  const targets = items;
  return Array.from({ length: N }, (_, i) => {
    const j = split ? i % 3 : 0,
      eye = cams[j],
      v = views[j],
      p = targets[Math.floor(frac(i * 0.618 + 0.039) * targets.length)];
    const a = frac(rnd(i) * 0.86 + t * 0.32) * 15,
      k = Math.floor(a);
    let pt;
    if (t < 1.945) {
      const len = p.vertices.count;
      const n0 = Math.floor(rnd(i + 16) * len),
        n1 = (n0 + 1) % len;
      pt = V().fromBufferAttribute(p.vertices, n0).lerp(V().fromBufferAttribute(p.vertices, n1), ready);
    } else {
      let u = (Math.floor(i * 0.533) + k) % 16;
      pt = p.probes[u].clone().lerp(p.probes[(u + 1) % 16], ease(a - k));
    }
    pt.addScaledVector(p.offset, exploded * (1 - E(t, p.begin, p.begin + 0.734))).project(eye);
    let tip = add(center(v), pt.x * v[2] * 0.5, -pt.y * v[3] * 0.5);
    tip = launch(i, t, origin, tip);
    if (!tip) return null;
    if (t > 10.17) {
      const theta = (TAU * i) / N + 3.64 * (t - 10.27),
        r = rnd(i + 7);
      const dest = add(center(v), (498 + 104 * r) * cos(theta), (292 + 57 * r) * sin(theta));
      tip = route(tip, dest, E(t, 10.21 + 0.28 * r, 11.12 + 0.26 * r), 0.19);
      tip = route(tip, center(v), E(t, 11.48 + 0.09 * r, 12.18), 0.26);
    }
    return [
      ...tip,
      (1 - E(t, 7.001, 7.375) + E(t, 8.418, 8.827)) * (1 - E(t, 12, 12.27)),
      ramp(t, p.begin + 0.464, p.begin + 0.721),
    ];
  });
}
