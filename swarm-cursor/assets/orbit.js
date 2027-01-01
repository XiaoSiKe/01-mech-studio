// Optional, on-demand 3D turntable. All views reuse the film's actual scene.
function turntable() {
  const controls = el('orbit'),
    selector = el('poses'),
    frame = canvas;
  const project = G.mode === 'project',
    reducer = G.mode === 'demo';
  const flange = project && G.analysis?.kind === 'flange';
  const linear = project && G.analysis?.kind === 'linear';
  const initial = reducer ? 0.636 : linear ? -0.72 : -0.6;
  const degrees = reducer ? 0.316 : linear ? 0.382 : 0.344;
  const labels = reducer
    ? ['整机', '开盖', '轴系']
    : project
      ? ['整机', '分解', flange ? '法兰盘' : '传动']
      : ['整机', '分解'];
  let mode = 0,
    yaw = initial,
    tilt = degrees,
    zoom = 1,
    request = 0,
    drag = null;
  el('bar').hidden = true;
  controls.hidden = false;
  document.title = G.name + ' · 三维展台';
  frame.tabIndex = 0;
  frame.style.cursor = 'grab';
  frame.style.touchAction = 'pan-y';
  frame.setAttribute('aria-label', '拖动旋转模型，方向键调整视角，按 0 复位');
  function paint() {
    request = 0;
    currentTime = 17.6;
    c.setTransform(ratio, 0, 0, ratio, 0, 0);
    let bottom, extent, span, cy;
    if (reducer) {
      assemble([18.64, 6.965, 4.83][mode]);
      bottom = mode === 2 ? -1.78 : -2.125;
      extent = mode === 2 ? [4, 1.1] : [3.6, 2];
      cy = [-0.31, -0.45, -0.16][mode];
      span = [7.36, 6.87, 7.64][mode] + max(0, tilt - 0.365) * 2.2;
    } else {
      const { size, items } = imported;
      if (project) {
        const s = projectState([18.94, 3.787, flange ? 13.52 : 8.64][mode]);
        s.active = null;
        projectPose(s);
      } else {
        for (const p of items) {
          p.g.position.copy(p.offset).multiplyScalar(mode);
          p.body.visible = true;
          p.edges.visible = false;
        }
      }
      bottom = -size.y * 0.5 - (mode === 1 ? max(...items.map((p) => max(0, -p.offset.y))) : 0);
      extent = [size.x * 0.46, size.z * 0.42];
      cy = -size.y * 0.042;
      span =
        max(
          (size.x * abs(cos(yaw)) + size.z * abs(sin(yaw))) / 1.77,
          size.y * cos(tilt) + (size.x * abs(sin(yaw)) + size.z * abs(cos(yaw))) * sin(tilt),
        ) * 1.17;
      if (mode === 1) span += 2.0;
    }
    const cam = makeCamera(full, yaw, tilt, span / zoom, 0, cy, 0, 26);
    studioPass(cam, bottom, extent);
    if (!controls.dataset.ready) {
      controls.dataset.ready = 1;
      parent.postMessage('01-mech/ready', '*');
    }
  }
  function invalidate() {
    if (!request) request = requestAnimationFrame(paint);
  }
  function reset() {
    yaw = initial;
    tilt = degrees;
    zoom = 1;
    invalidate();
  }
  function choose(i) {
    mode = i;
    [...selector.children].forEach((b, j) => b.setAttribute('aria-pressed', String(i === j)));
    invalidate();
  }
  labels.forEach((name, i) => {
    const b = document.createElement('button');
    b.textContent = name;
    b.onclick = () => choose(i);
    selector.appendChild(b);
  });
  el('home').onclick = reset;
  el('closer').onclick = () => {
    zoom = min(2, zoom * 1.14);
    invalidate();
  };
  el('farther').onclick = () => {
    zoom = max(0.68, zoom / 1.14);
    invalidate();
  };
  frame.onpointerdown = (e) => {
    if (!e.isPrimary) return;
    frame.setPointerCapture(e.pointerId);
    frame.style.cursor = 'grabbing';
    drag = { id: e.pointerId, x: e.clientX, y: e.clientY, yaw, tilt };
  };
  frame.onpointermove = (e) => {
    if (drag?.id !== e.pointerId) return;
    yaw = drag.yaw - ((e.clientX - drag.x) * 5) / frame.clientWidth;
    tilt = clamp(drag.tilt + ((e.clientY - drag.y) * 2) / frame.clientHeight, 0.115, 1.18);
    invalidate();
  };
  frame.onpointercancel =
    frame.onpointerup =
    frame.onlostpointercapture =
      () => {
        drag = null;
        frame.style.cursor = 'grab';
      };
  frame.ondblclick = reset;
  frame.onkeydown = (e) => {
    if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Digit0', 'Home'].includes(e.code)) return;
    e.preventDefault();
    if (e.code === 'Home' || e.code === 'Digit0') return reset();
    yaw += e.code === 'ArrowLeft' ? -0.16 : e.code === 'ArrowRight' ? 0.16 : 0;
    tilt = clamp(tilt + (e.code === 'ArrowUp' ? 0.095 : e.code === 'ArrowDown' ? -0.095 : 0), 0.115, 1.18);
    invalidate();
  };
  choose(0);
}
