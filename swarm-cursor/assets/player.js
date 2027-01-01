let currentTime = 0,
  logo,
  outro;
const duration = G.duration,
  total = duration + G.tail;
function loadImg(src) {
  return new Promise((resolve, reject) => {
    if (!src) return resolve(null);
    const im = new Image();
    im.onload = () => resolve(im);
    im.onerror = () => reject(Error('无法读取署名文件 ' + src));
    im.src = src;
  });
}
function drawFrame(sec) {
  currentTime = sec;
  const t = sec * G.clock;
  c.setTransform(ratio, 0, 0, ratio, 0, 0);
  c.clearRect(0, 0, W, H);
  c.lineJoin = 'round';
  c.lineCap = 'round';
  if (sec >= duration && outro) {
    rect(0, 0, W, H, 'black');
    const d = min(W / outro.width, H / outro.height);
    c.drawImage(
      outro,
      (W - d * outro.width) / 2,
      (H - d * outro.height) / 2,
      d * outro.width,
      d * outro.height,
    );
    return;
  }
  const plan =
    G.mode === 'overlay'
      ? overlayAt
      : G.mode === 'project'
        ? projectAt
        : G.mode === 'model'
          ? modelAt
          : demoAt;
  const hits = plan(t, true);
  cloud(
    t,
    plan,
    1,
    1,
    ['demo', 'project', 'model'].includes(G.mode) && t >= 3.04 ? t - 3.04 : Infinity,
    hits,
  );
  if (logo) {
    let w = G.mode === 'overlay' ? 82 : 72;
    const dark = G.mode === 'project' ? E(t, 4.66, 5.35) : E(t, 11.52, 12.225);
    if (G.mode !== 'overlay' && dark < 1) {
      c.save();
      c.globalAlpha = 1 - dark;
      rect(0, 0, 66, 86, '#243849', null, 0, 1);
      c.restore();
    }
    const a = G.mode === 'overlay' ? 1 : dark;
    c.drawImage(logo, 19 * a - 3 * (1 - a), 4 + 8 * a, w, (w * logo.height) / logo.width);
  }
}
const el = (s) => document.getElementById(s);
function report(msg) {
  if (G.exporting) fetch('log', { method: 'POST', body: String(msg) }).catch(() => {});
  else console.info(msg);
}
function fail(e) {
  if (!G.exporting) parent.postMessage('01-mech/static', '*');
  el('status').hidden = true;
  el('error').textContent = /WebGL/i.test(String(e))
    ? '此浏览器未能启动 WebGL 2。请启用图形加速，或换用新版 Chrome、Edge、Safari。'
    : String(e.message || e);
  if (G.exporting) fetch('fail', { method: 'POST', body: String(e.stack || e) }).catch(() => {});
}
window.onunhandledrejection = (e) => fail(e.reason);
window.onerror = (s, f, l, x, e) => fail(e || s + ' ' + l);
async function record() {
  const isTest = G.times?.length > 0,
    n = isTest ? G.times.length : Math.round(total * G.fps);
  for (let i = 0; i < n; i++) {
    drawFrame(isTest ? G.times[i] : i / G.fps);
    const blob = await new Promise((r) =>
      canvas.toBlob(r, isTest || G.mode === 'overlay' ? 'image/png' : 'image/jpeg', 0.977),
    );
    if (!blob) throw Error('没有帧数据');
    const s = await fetch('frame/' + i, { method: 'POST', body: blob });
    if (!s.ok) throw Error('导出中断 ' + i);
  }
  await fetch('done', { method: 'POST', body: '' });
}
function play() {
  const btn = el('pause'),
    range = el('seek'),
    clock = el('clock'),
    board = el('probe'),
    slider = el('offset');
  const fmt = (t) =>
    String(Math.floor(t / 60)).padStart(2, '0') +
    ':' +
    String(Math.floor(t % 60)).padStart(2, '0') +
    '.' +
    Math.floor((10 * t) % 10);
  const chapters =
    G.mode === 'project'
      ? [
          [0.5, '分裂'],
          [1.65, '轮廓'],
          [3.64, '分解'],
          [5.64, '合装'],
          [8.39, '传递'],
          [13.52, '复算'],
          [15.63, G.analysis?.trial ? '对照' : G.analysis?.kind === 'flange' ? '孔距' : '极限'],
          [18.92, '整机'],
        ]
      : [
          [0.51, '分裂'],
          [1.62, '绘图'],
          [4.5, '装配'],
          [7.9, '啮合'],
          [9.95, '合盖'],
          [12.47, '扫光'],
          [14.4, '成品'],
        ].filter(([s]) => G.mode !== 'model' || ![7.9, 9.95].includes(s));
  const stops = chapters.map(([s, name]) => {
    const b = document.createElement('button');
    b.textContent = name;
    b.onclick = () => jump(s / G.clock);
    el('stops').appendChild(b);
    return b;
  });
  const last = total - 1 / G.fps,
    probeEnabled = G.mode === 'project' && G.analysis?.trial;
  let pos = 0,
    active = false,
    stamp = 0,
    frameID = 0,
    chapter = -1;
  document.title = G.name + ' · 零一机械工坊';
  el('bar').hidden = false;
  range.max = last;
  function seek(t, override = null) {
    pos = clamp(t, 0, last);
    const tick = pos * G.clock;
    if (probeEnabled) {
      manualShift = override;
      board.hidden = tick < 12.61 || tick > 16.29;
      if (!board.hidden) {
        const delta = override ?? projectState(tick).trial,
          val = G.analysis.value + delta;
        slider.value = delta;
        el('value').textContent = delta.toFixed(3) + ' mm  /  余量 ' + val.toFixed(3) + ' mm';
        el('value').style.color = val < -0.00001 ? '#ff9984' : Math.abs(val) < 0.00001 ? '#ffd38e' : '';
        slider.setAttribute('aria-valuetext', el('value').textContent);
      }
    }
    const open = chapters.reduce((n, [v], i) => (tick + 0.00001 >= v ? i : n), 0);
    if (chapter !== open) {
      chapter = open;
      stops.forEach((b, i) => b.setAttribute('aria-current', String(i === open)));
    }
    drawFrame(pos);
    range.value = pos;
    clock.textContent = fmt(pos) + ' / ' + fmt(total);
    range.setAttribute('aria-valuetext', clock.textContent);
  }
  function run(on) {
    cancelAnimationFrame(frameID);
    active = on;
    if (active && pos >= last) seek(0);
    btn.textContent = active ? '暂停' : pos >= last ? '重播' : '播放';
    stamp = performance.now();
    if (active) frameID = requestAnimationFrame(loop);
  }
  function jump(t, offset = null) {
    run(false);
    seek(t, offset);
    btn.textContent = pos >= last ? '重播' : '播放';
  }
  function step(dir) {
    jump((Math.round(pos * G.fps) + dir) / G.fps);
  }
  if (probeEnabled) {
    slider.min = min(G.analysis.trial, 0);
    slider.max = max(G.analysis.trial, 0);
    slider.oninput = () => jump(pos, +slider.value);
    const touch = -G.analysis.value;
    el('zero').hidden = touch < +slider.min || touch > +slider.max;
    el('zero').onclick = () => jump(pos, touch);
    el('reset').onclick = () => jump(13.51 / G.clock, 0);
  }
  range.oninput = () => jump(+range.value);
  btn.onclick = canvas.onclick = () => run(!active);
  el('previous').onclick = () => step(-1);
  el('next').onclick = () => step(1);
  document.onkeydown = (e) => {
    if (e.target.matches('select,input') || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.code === 'Space') {
      e.preventDefault();
      run(!active);
    }
    if (e.code === 'ArrowLeft' || e.code === 'ArrowRight') {
      e.preventDefault();
      step(e.code === 'ArrowRight' ? 1 : -1);
    }
    if (e.code === 'Home' || e.code === 'End') {
      e.preventDefault();
      jump(e.code === 'Home' ? 0 : last);
    }
  };
  el('full').hidden = !document.fullscreenEnabled;
  el('full').onclick = async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await document.documentElement.requestFullscreen();
    } catch {
      el('full').hidden = true;
    }
  };
  document.onfullscreenchange = () => {
    el('full').textContent = document.fullscreenElement ? '退出' : '全屏';
  };
  document.onvisibilitychange = () => {
    stamp = performance.now();
  };
  function loop(now) {
    if (!active) return;
    const dt = max(0, now - stamp);
    if (dt >= 1000 / G.fps - 1) {
      seek(pos + min(dt / 1000, 0.2) * Number(el('rate').value));
      stamp = now;
      if (pos >= last) {
        run(false);
        return;
      }
    }
    frameID = requestAnimationFrame(loop);
  }
  const query = new URLSearchParams(location.search),
    cue = Number(query.get('cue'));
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const directed = Number.isInteger(cue) && cue >= 1 && cue <= chapters.length;
  const jumpTime = Number(query.get('at'));
  const timed = query.has('at') && Number.isFinite(jumpTime) && jumpTime >= 0 && jumpTime < total;
  seek(
    timed
      ? jumpTime
      : directed
        ? chapters[cue - 1][0] / G.clock
        : reduced
          ? chapters.at(-1)[0] / G.clock
          : 0,
  );
  run(!timed && !directed && !reduced && query.get('pause') !== '1');
}
(async () => {
  [logo, outro] = await Promise.all([loadImg(G.logo), loadImg(G.outro)]);
  if (G.mode !== 'overlay') {
    initStage();
    initMats();
    if (G.mode === 'model' || G.mode === 'project') await initModel();
    else initDemo();
  }
  el('status').hidden = true;
  if (G.exporting) await record();
  else if (new URLSearchParams(location.search).get('scene') === '1') turntable();
  else play();
})().catch(fail);
