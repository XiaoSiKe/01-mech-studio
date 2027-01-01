// Logical coordinates are the same for the live player and the frame renderer.
const TAU = Math.PI * 2,
  PI = Math.PI,
  { sin, cos, abs, min, max, pow, sqrt, hypot } = Math;
const W = 1920,
  H = G.mode === 'overlay' ? (1920 * G.height) / G.width : 1080;
const V = (...a) => new T.Vector3(...a),
  clamp = (x, a = 0, b = 1) => max(a, min(b, x)),
  mix = (a, b, k) => a + (b - a) * k;
const ramp = (t, a, b) => clamp((t - a) / (b - a)),
  ease = (x) => x * x * (3 - 2 * x),
  E = (t, a, b) => ease(ramp(t, a, b)),
  frac = (t) => t - Math.floor(t);
const rnd = (i) => frac(sin(i * 45.653 + G.seed * 14.31) * 38731.746);
const add = (a, x, y) => [a[0] + x, a[1] + y],
  blend = (a, b, k) => [mix(a[0], b[0], k), mix(a[1], b[1], k)];
function pathAt(points, t) {
  let n = clamp(t) * (points.length - 1),
    i = min(points.length - 2, Math.floor(n));
  return blend(points[i], points[i + 1], n - i);
}
function track(t, key) {
  if (t <= key[0][0]) return key[0].slice(1);
  for (let i = 1; i < key.length; i++)
    if (t <= key[i][0]) {
      let a = key[i - 1],
        b = key[i],
        k = E(t, a[0], b[0]);
      return b.slice(1).map((v, j) => mix(a[j + 1], v, k));
    }
  return key.at(-1).slice(1);
}
const canvas = document.querySelector('#movie'),
  c = canvas.getContext('2d', { alpha: G.mode === 'overlay', willReadFrequently: false });
canvas.width = G.width;
canvas.height = G.height;
const ratio = G.width / W,
  full = [0, 0, W, H],
  cad = [286, 153, 1601, 872];
const panes = [
  [286, 180, 685, 371],
  [286, 580, 685, 445],
  [973, 180, 914, 845],
];
function rect(x, y, w, h, fill, stroke = null, lw = 1, r = 0) {
  c.beginPath();
  if (r) c.roundRect(x, y, w, h, r);
  else c.rect(x, y, w, h);
  ink(fill, stroke, lw);
}
function ink(fill, stroke, lw = 1) {
  if (fill) {
    c.fillStyle = fill;
    c.fill();
  }
  if (stroke) {
    c.lineWidth = lw;
    c.strokeStyle = stroke;
    c.stroke();
  }
}
function line(p, stroke = '#3c4e5f', lw = 1, fill = null, close = false) {
  c.beginPath();
  c.moveTo(...p[0]);
  for (let j = 1; j < p.length; j++) c.lineTo(...p[j]);
  if (close) c.closePath();
  ink(fill, stroke, lw);
}
function circle(x, y, r, fill, stroke = null, lw = 1) {
  c.beginPath();
  c.arc(x, y, r, 0, TAU);
  ink(fill, stroke, lw);
}
function label(txt, x, y, size = 14, color = '#182634', align = 'left', weight = 400) {
  c.fillStyle = color;
  c.font = weight + ' ' + size + 'px "Arial","PingFang SC","Microsoft YaHei",sans-serif';
  c.textAlign = align;
  c.textBaseline = 'middle';
  c.fillText(txt, x, y);
}
function grad(x1, y1, x2, y2, ...stops) {
  let g = c.createLinearGradient(x1, y1, x2, y2);
  stops.forEach(([v, col]) => g.addColorStop(v, col));
  return g;
}
function bg([x, y, w, h]) {
  rect(
    x,
    y,
    w,
    h,
    grad(0, y, 0, y + h, [0, '#afc1d6'], [0.42, '#e1e8ef'], [0.78, '#edf2f4'], [1, '#fafbfb']),
  );
}
function clip(panel) {
  c.beginPath();
  c.rect(...panel);
  c.clip();
}
function center([x, y, w, h]) {
  return [x + w / 2, y + h / 2];
}
function ellipseShadow(x, y, rx, ry, opacity) {
  c.save();
  c.translate(x, y);
  c.scale(rx, ry);
  const s = c.createRadialGradient(0, 0, 0, 0, 0, 1);
  s.addColorStop(0, 'rgba(26,49,62,' + opacity + ')');
  s.addColorStop(0.54, 'rgba(36,69,87,' + opacity * 0.54 + ')');
  s.addColorStop(1, 'rgba(50,77,93,0)');
  rect(-1, -1, 2, 2, s);
  c.restore();
}
function group(parent, x = 0, y = 0, z = 0) {
  const g = new T.Group();
  g.position.set(x, y, z);
  if (parent) parent.add(g);
  return g;
}
function mesh(p, geo, mat, x = 0, y = 0, z = 0) {
  const o = new T.Mesh(geo, mat);
  o.position.set(x, y, z);
  o.castShadow = o.receiveShadow = true;
  p.add(o);
  return o;
}
function project(o, pt, eye, panel) {
  const a = V(...pt)
    .applyMatrix4(o.matrixWorld)
    .project(eye);
  const [x, y, w, h] = panel;
  return [x + (w * (1 + a.x)) / 2, y + (h * (1 - a.y)) / 2];
}
function makeCamera(panel, yaw, pitch, span, cx = 0, cy = 0, cz = 0, dist = 25) {
  const cam = new T.PerspectiveCamera(
    (2 * Math.atan(span / (dist * 2)) * 180) / PI,
    panel[2] / panel[3],
    0.15,
    150,
  );
  cam.position.set(
    cx + dist * cos(pitch) * sin(yaw),
    cy + dist * sin(pitch),
    cz + dist * cos(pitch) * cos(yaw),
  );
  cam.lookAt(cx, cy, cz);
  cam.updateMatrixWorld();
  return cam;
}
function paintWorld(view, cam) {
  const [x, y, w, h] = view;
  gl.setViewport(0, 0, Math.round(w * ratio), Math.round(h * ratio));
  gl.clear();
  gl.render(scene, cam);
  c.drawImage(
    gl.domElement,
    0,
    G.height - Math.round(h * ratio),
    Math.round(w * ratio),
    Math.round(h * ratio),
    x,
    y,
    w,
    h,
  );
}
let gl, scene, world, sky, key, rim, fill, ground, reflection;
function initStage() {
  gl = new T.WebGLRenderer({
    alpha: true,
    antialias: true,
    preserveDrawingBuffer: true,
    powerPreference: 'high-performance',
  });
  gl.setSize(G.width, G.height, false);
  gl.setClearColor(0, 0);
  gl.shadowMap.enabled = true;
  gl.shadowMap.type = T.PCFSoftShadowMap;
  gl.toneMapping = T.ACESFilmicToneMapping;
  gl.toneMappingExposure = 1.06;
  scene = new T.Scene();
  world = group(scene);
  // Procedural strip lights, flags and soft boxes for a dark photographic studio.
  const studio = new T.Scene(),
    basic = (v) => new T.MeshBasicMaterial({ side: T.DoubleSide, color: new T.Color(...v) });
  studio.background = new T.Color(0.072, 0.095, 0.138);
  function softbox(x, y, z, w, h, power, t = [1, 1, 1]) {
    const m = mesh(studio, new T.PlaneGeometry(w, h), basic(t.map((a) => a * power)), x, y, z);
    m.lookAt(0, 0, 0);
  }
  softbox(-6, 4, 3, 3.6, 10, 4.7, [0.8, 0.92, 1]);
  softbox(2, 6, -0.8, 10, 3.8, 5.4);
  softbox(6, 2, 4, 2, 9, 3.6, [1, 0.95, 0.87]);
  softbox(2, 2, -6, 8, 4, 7.8, [0.67, 0.86, 1]);
  softbox(-4, -2, -4, 3, 5, 1.3);
  softbox(-2, 0.7, 7, 6, 1.2, 1.45);
  softbox(0, -5, 1, 12, 8, 0.26);
  softbox(-1, 3.3, 6, 4, 0.6, 4.2);
  softbox(-7, 1, -2, 1.2, 7, 8);
  const pm = new T.PMREMGenerator(gl);
  scene.environment = pm.fromScene(studio, 0.016, 0.1, 50).texture;
  pm.dispose();
  sky = new T.HemisphereLight(0xe5f0ff, 0xc0cacc, 1.1);
  scene.add(sky);
  key = new T.DirectionalLight(0xfff9f1, 2.05);
  key.position.set(-4, 9, 6);
  scene.add(key);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -6, right: 6, top: 6, bottom: -6, near: 0.4, far: 23 });
  key.shadow.camera.updateProjectionMatrix();
  key.shadow.bias = -0.00018;
  key.shadow.normalBias = 0.012;
  rim = new T.DirectionalLight(0xbbe6ff, 1.9);
  rim.position.set(4, 3, -4);
  scene.add(rim);
  fill = new T.DirectionalLight(0xd7edff, 0.85);
  fill.position.set(6, 4, 6);
  scene.add(fill);
  const ctx = gl.getContext(),
    ex = ctx.getExtension('WEBGL_debug_renderer_info');
  if (ex) report('GPU ' + ctx.getParameter(ex.UNMASKED_RENDERER_WEBGL));
  initFloor();
}
function lightMode(dark, t = 0) {
  scene.environmentIntensity = dark ? 0.61 : 0.96;
  scene.environmentRotation.y = dark ? -0.32 + 0.12 * sin(t * 0.54) : 0.18;
  key.intensity = dark ? 1.23 : 1.9;
  rim.intensity = dark ? 3.5 : 1.3;
  fill.intensity = dark ? 0.44 : 1.12;
  sky.intensity = dark ? 0.26 : 1.04;
  gl.toneMappingExposure = dark ? 0.89 : 1.02;
  ground.visible = false;
}
function initFloor() {
  reflection = new T.WebGLRenderTarget(Math.ceil(G.width / 2), Math.ceil(G.height / 2), {
    generateMipmaps: true,
    minFilter: T.LinearMipMapLinearFilter,
  });
  const material = new T.ShaderMaterial({
    uniforms: {
      mirror: { value: reflection.texture },
      openBase: { value: G.mode === 'project' ? 1 : 0 },
      resolution: { value: new T.Vector2(G.width, G.height) },
      extent: { value: new T.Vector2(3.55, 1.9) },
    },
    vertexShader:
      'varying vec3 wp; void main(){vec4 w=modelMatrix*vec4(position,1.);wp=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
    fragmentShader: floorShader,
  });
  ground = mesh(scene, new T.PlaneGeometry(240, 240), material);
  ground.rotation.x = -PI / 2;
  ground.castShadow = ground.receiveShadow = false;
  ground.visible = false;
}
function studioPass(cam, bottom, extent) {
  lightMode(true, currentTime);
  // Reflect around the placement plane, then sample a roughness pyramid in floor space.
  const y = world.position.y;
  world.position.y = 2 * bottom - y;
  world.scale.y *= -1;
  const old = gl.shadowMap.enabled;
  gl.shadowMap.enabled = false;
  gl.setRenderTarget(reflection);
  gl.clear();
  gl.render(scene, cam);
  gl.setRenderTarget(null);
  world.scale.y *= -1;
  world.position.y = y;
  gl.shadowMap.enabled = old;
  ground.position.y = bottom - 0.008;
  ground.material.uniforms.extent.value.set(...extent);
  ground.visible = true;
  rect(0, 0, W, H, grad(0, 0, 0, H, [0, '#050e19'], [1, '#142736']));
  paintWorld(full, cam);
  contact(cam);
  ground.visible = false;
}
function sweep(t, start, end, paint) {
  if (t < start) return;
  if (t >= end) {
    paint();
    return;
  }
  const x = mix(-350, W + 370, ramp(t, start, end)),
    s = 128;
  c.save();
  line(
    [
      [0, 0],
      [x + s, 0],
      [x - s, H],
      [0, H],
    ],
    null,
    1,
    null,
    true,
  );
  c.clip();
  paint();
  c.restore();
  const g = grad(
    x - 128,
    H / 2 - 30,
    x + 128,
    H / 2 + 30,
    [0, '#c2f6ff00'],
    [0.46, '#8bf1ff77'],
    [0.5, '#f5ffff'],
    [0.512, '#b0fbffbb'],
    [0.72, '#c1efff26'],
    [1, '#c2f6ff00'],
  );
  rect(0, 0, W, H, g);
}
let ao;
function contact(cam) {
  if (!ao) {
    const depth = new T.DepthTexture(G.width, G.height);
    const target = new T.WebGLRenderTarget(G.width, G.height, { depthTexture: depth });
    const pass = new T.Scene(),
      screen = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 3);
    screen.position.z = 1;
    const shader = new T.ShaderMaterial({
      uniforms: {
        depths: { value: depth },
        resolution: { value: new T.Vector2(G.width, G.height) },
        scaleY: { value: 1 },
      },
      vertexShader: 'void main(){gl_Position=vec4(position,1.);}',
      fragmentShader: contactShader,
      transparent: true,
      depthWrite: false,
    });
    mesh(pass, new T.PlaneGeometry(2, 2), shader);
    ao = { target, pass, screen, shader, pre: new T.MeshDepthMaterial() };
  }
  const { target, pass, screen, shader, pre } = ao;
  shader.uniforms.scaleY.value = 2 / cam.projectionMatrix.elements[5];
  gl.shadowMap.enabled = false;
  gl.setRenderTarget(target);
  scene.overrideMaterial = pre;
  gl.clear();
  gl.render(scene, cam);
  scene.overrideMaterial = null;
  gl.setRenderTarget(null);
  gl.setViewport(0, 0, G.width, G.height);
  gl.clear();
  gl.render(pass, screen);
  c.drawImage(gl.domElement, 0, 0, W, H);
  gl.shadowMap.enabled = true;
}
