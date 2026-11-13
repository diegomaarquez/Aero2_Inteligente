/* Visor 3D del Quanser Aero 2 (three.js r147). Escala 1:1 en metros, Z arriba.
   θ (+): sube el extremo del rotor de pitch (+X local). ψ (+): giro antihorario visto desde arriba. */
THREE.Object3D.DefaultUp.set(0, 0, 1);
const D = {base:[0.18,0.18,0.115], colR:0.016, H:0.255, beamR:0.0185, beamHalf:0.145, rotR:0.072, rotD:0.040, rotX:0.225, propR:0.062, yoke:[0.05,0.014,0.17]};
const $ = id => document.getElementById(id);

// ---------------------------------------------------------------- escena
const canvas = $('c');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true, alpha:true});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, 1, 0.01, 10);
camera.position.set(0.85, -0.85, 0.55);
const controls = new THREE.OrbitControls(camera, canvas);
controls.target.set(0, 0, 0.22); controls.enableDamping = true; controls.maxPolarAngle = Math.PI * 0.495; controls.update();

scene.add(new THREE.HemisphereLight(0xffffff, 0x8e98aa, 0.95));
const sun = new THREE.DirectionalLight(0xffffff, 1.25); sun.position.set(0.6, -0.5, 1.3); sun.castShadow = true;
sun.shadow.mapSize.set(1024, 1024); Object.assign(sun.shadow.camera, {left:-0.5, right:0.5, top:0.5, bottom:-0.5, near:0.1, far:3}); scene.add(sun);
const fill = new THREE.DirectionalLight(0xbcd0ff, 0.4); fill.position.set(-0.8, 0.6, 0.5); scene.add(fill);

const MAT = {
  black: new THREE.MeshStandardMaterial({color:0x26262c, roughness:0.5, metalness:0.25}),
  dark:  new THREE.MeshStandardMaterial({color:0x3a3a42, roughness:0.45, metalness:0.3, side:THREE.DoubleSide}),
  red:   new THREE.MeshStandardMaterial({color:0xd01824, roughness:0.35, metalness:0.6}),
  grey:  new THREE.MeshStandardMaterial({color:0xb4b6bc, roughness:0.3, metalness:0.85}),
  green: new THREE.MeshStandardMaterial({color:0x22e060, emissive:0x18c04a, emissiveIntensity:0.9, roughness:0.4}),
  prop:  new THREE.MeshStandardMaterial({color:0xe6e8ee, roughness:0.4, metalness:0.1, transparent:true, opacity:0.92, side:THREE.DoubleSide}),
};
function mesh(g, m, shadow = true) { const o = new THREE.Mesh(g, m); o.castShadow = shadow; o.receiveShadow = true; return o; }
function cyl(r, h, m, axis = 'z', open = false, seg = 48) {
  const g = new THREE.CylinderGeometry(r, r, h, seg, 1, open);
  if (axis === 'z') g.rotateX(Math.PI / 2); else if (axis === 'x') g.rotateZ(-Math.PI / 2);
  return mesh(g, m);
}
function at(o, x, y, z) { o.position.set(x, y, z); return o; }

// suelo y referencias
const floor = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.4), new THREE.MeshStandardMaterial({color:0xe9edf4, roughness:0.95}));
floor.position.z = -0.0006; floor.receiveShadow = true; scene.add(floor);
const grid = new THREE.GridHelper(1.4, 28, 0xaab3c4, 0xcfd6e2); grid.rotation.x = Math.PI / 2; scene.add(grid);
function line(pts, color) { return new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts.map(p => new THREE.Vector3(...p))), new THREE.LineBasicMaterial({color})); }
// Guías fijas: se actualizan a partir de los límites reales enviados por Python.
const yawGuides = new THREE.Group(); scene.add(yawGuides);
let yawLimitDrawn = NaN;
function updateYawGuides(limitDeg) {
  if (!Number.isFinite(limitDeg)) return;
  limitDeg = Math.max(1, Math.min(180, Math.abs(limitDeg)));
  if (Math.abs(yawLimitDrawn - limitDeg) < 0.01) return;
  yawLimitDrawn = limitDeg;
  while (yawGuides.children.length) {
    const child = yawGuides.children[0]; yawGuides.remove(child);
    child.geometry?.dispose(); child.material?.dispose();
  }
  for (const [a, c] of [[0, 0x333333], [-limitDeg * Math.PI / 180, 0xd01824], [limitDeg * Math.PI / 180, 0xd01824]])
    yawGuides.add(line([[0.12 * Math.cos(a), 0.12 * Math.sin(a), 0.002], [0.35 * Math.cos(a), 0.35 * Math.sin(a), 0.002]], c));
  const p = [];
  for (let a = -limitDeg; a <= limitDeg; a += 2)
    p.push([0.30 * Math.cos(a * Math.PI / 180), 0.30 * Math.sin(a * Math.PI / 180), 0.003]);
  p.push([0.30 * Math.cos(limitDeg * Math.PI / 180), 0.30 * Math.sin(limitDeg * Math.PI / 180), 0.003]);
  yawGuides.add(line(p, 0xd01824));
}
updateYawGuides(150);

// ---------------------------------------------------------------- base + columna (fijo)
const [bx, by, bz] = D.base;
scene.add(at(mesh(new THREE.BoxGeometry(bx, by, bz), MAT.black), 0, 0, bz / 2));
scene.add(at(mesh(new THREE.BoxGeometry(bx + 0.001, by + 0.001, 0.007), MAT.green, false), 0, 0, bz * 0.65));
scene.add(at(mesh(new THREE.BoxGeometry(bx + 0.001, by + 0.001, 0.006), MAT.red, false), 0, 0, 0.003));
scene.add(at(cyl(0.034, 0.006, MAT.red), 0, 0, bz + 0.003));

// ---------------------------------------------------------------- grupo YAW (gira con ψ)
const yawG = new THREE.Group(); scene.add(yawG);
yawG.add(at(cyl(D.colR, 0.15 - bz, MAT.black), 0, 0, bz + (0.15 - bz) / 2));
{
  const [yw, yt, yh] = D.yoke, r = yw / 2, s = new THREE.Shape();
  s.moveTo(-r, -yh / 2 + r); s.lineTo(-r, yh / 2 - r); s.absarc(0, yh / 2 - r, r, Math.PI, 0, true); s.lineTo(r, -yh / 2 + r); s.absarc(0, -yh / 2 + r, r, 0, Math.PI, true);
  const yOff = D.beamR + yt / 2 + 0.004;
  for (const sgn of [-1, 1]) {
    const g = new THREE.ExtrudeGeometry(s, {depth: yt, bevelEnabled: false}); g.translate(0, 0, -yt / 2); g.rotateX(Math.PI / 2);
    yawG.add(at(mesh(g, MAT.black), 0, sgn * yOff, D.H - 0.0275));
  }
  yawG.add(at(mesh(new THREE.BoxGeometry(yw, 2 * (yOff + yt / 2), 0.03), MAT.black), 0, 0, D.H - 0.095));
  yawG.add(at(cyl(0.006, 2 * (yOff + yt / 2 + 0.01), MAT.grey, 'y'), 0, 0, D.H));
  yawG.add(at(cyl(0.012, 0.012, MAT.grey, 'y'), 0, yOff + yt / 2 + 0.006, D.H));      // encoder de pitch
  const arc = []; for (let a = -45; a <= 45; a += 3) arc.push([D.rotX * Math.cos(a * Math.PI / 180), 0, D.H + D.rotX * Math.sin(a * Math.PI / 180)]);
  yawG.add(line(arc, 0xd01824));
}

// ---------------------------------------------------------------- grupo PITCH (gira con θ alrededor del pivote)
const pitchG = new THREE.Group(); pitchG.position.set(0, 0, D.H); yawG.add(pitchG);
const L = D.beamHalf + 0.04;
pitchG.add(mesh(new THREE.CylinderGeometry(D.beamR, D.beamR, 2 * L, 40).rotateZ(-Math.PI / 2), MAT.black));
for (const s of [-1, 1]) pitchG.add(at(cyl(D.beamR + 0.001, 0.012, MAT.red, 'x'), s * (L - 0.006), 0, 0));

function makeRotor(R, depth) {
  const g = new THREE.Group();
  g.add(cyl(R, depth * 0.55, MAT.dark, 'z', true, 64));
  for (const z of [depth / 2, -depth / 2]) g.add(at(mesh(new THREE.TorusGeometry(R, 0.0025, 8, 64), MAT.black), 0, 0, z));
  for (let i = 0; i < 5; i++) g.add(at(mesh(new THREE.TorusGeometry(R * (0.2 + 0.1625 * i), 0.0013, 6, 48), MAT.black, false), 0, 0, depth / 2));
  for (let k = 0; k < 6; k++) { const b = at(mesh(new THREE.BoxGeometry(2 * R, 0.0026, 0.0026), MAT.black, false), 0, 0, depth / 2); b.rotation.z = k * Math.PI / 6; g.add(b); }
  g.add(at(cyl(R * 0.14, 0.006, MAT.dark), 0, 0, depth / 2));
  g.add(at(cyl(0.0165, 0.04, MAT.grey), 0, 0, -depth / 2 - 0.02));            // motor DC
  return g;
}
function makeProp(r) {
  const g = new THREE.Group();
  for (let k = 0; k < 5; k++) { const b = at(mesh(new THREE.BoxGeometry(r, 0.016, 0.0016), MAT.prop, false), r / 2 + 0.006, 0, 0); b.rotation.x = 0.35; const w = new THREE.Group(); w.add(b); w.rotation.z = k * 2 * Math.PI / 5; g.add(w); }
  g.add(cyl(0.009, 0.014, MAT.grey)); return g;
}
const rotP = makeRotor(D.rotR, D.rotD); rotP.position.set(D.rotX, 0, 0); pitchG.add(rotP);               // disco horizontal: empuje vertical (pitch)
const rotY = makeRotor(D.rotR, D.rotD); rotY.position.set(-D.rotX, 0, 0); rotY.rotation.x = -Math.PI / 2; pitchG.add(rotY);   // disco vertical (yaw)
const propP = makeProp(D.propR); rotP.add(propP);
const propY = makeProp(D.propR); rotY.add(propY);
const arrP = new THREE.ArrowHelper(new THREE.Vector3(0, 0, 1), new THREE.Vector3(D.rotX, 0, 0.02), 0.05, 0x1a8cff, 0.03, 0.02); pitchG.add(arrP);
const arrY = new THREE.ArrowHelper(new THREE.Vector3(0, -1, 0), new THREE.Vector3(-D.rotX, 0, 0), 0.05, 0xff8a1a, 0.03, 0.02); pitchG.add(arrY);

// ---------------------------------------------------------------- estado desde Python (SSE) y comandos
let S = null, hist = [], trainPts = [], lastTrainEp = -1, lastEp = -1, lastT = 0, lastHud = 0;
const conn = $('conn');
function post(o) { fetch('/cmd', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(o)}).then(r => {if(!r.ok) throw Error('HTTP '+r.status)}).catch(err => {conn.style.background='#ff5d5d'; console.warn('Comando:',err);}); }
function connect() {
  const es = new EventSource('/stream');
  es.onopen = () => conn.style.background = '#3ddc84';
  es.onerror = () => { conn.style.background = '#ff5d5d'; }; // EventSource reintenta automáticamente
  es.onmessage = e => { S = JSON.parse(e.data); onState(S); };
}
function onState(s) {
  if (s.lim && s.lim.length > 1) updateYawGuides(s.lim[1] * 180 / Math.PI);
  if (s.ep !== lastEp || s.t < lastT - 1e-6) { hist = []; lastEp = s.ep; }
  lastT = s.t;
  if (hist.length === 0 || s.t - hist[hist.length - 1][0] > 0.02) hist.push([s.t, s.th * 180 / Math.PI, s.ps * 180 / Math.PI, s.vp, s.vy]);
  if (hist.length > 900) hist.splice(0, hist.length - 900);
  const m = s.meta || {};
  if (m.episodio_entrenamiento !== undefined && m.episodio_entrenamiento !== lastTrainEp && m.prom20 !== undefined) {
    lastTrainEp = m.episodio_entrenamiento; trainPts.push([m.episodio_entrenamiento, m.prom20, m.retorno]);
    if (trainPts.length > 5000) trainPts.shift();
  }
}
function hud(s) {
  const f = (v, d = 1) => (v >= 0 ? '+' : '') + v.toFixed(d);
  $('th').textContent = f(s.th * 180 / Math.PI); $('ps').textContent = f(s.ps * 180 / Math.PI);
  $('vp').textContent = f(s.vp, 2); $('vy').textContent = f(s.vy, 2); $('t').textContent = s.t.toFixed(2) + ' s';
  $('ret').textContent = s.ret.toFixed(1); $('last').textContent = s.last === null ? '–' : s.last.toFixed(1);
  const m = s.meta || {};
  $('mode').textContent = s.mode + (s.paused ? ' (pausa)' : '') + (s.mode === 'live' ? ` · recargas ${s.reloads}` : '') + (!s.have_policy && (s.mode === 'policy' || s.mode === 'live') ? ' · sin red aún' : '');
  $('meta').textContent = m.episodio_entrenamiento !== undefined ? `ep ${m.episodio_entrenamiento}` + (m.prom20 !== undefined ? ` · prom20 ${m.prom20}` : '') + (m.epsilon !== undefined ? ` · ε ${m.epsilon}` : '') : '–';
  $('status').textContent = s.train_message || (s.recovery_seconds > 0 ? `Recuperación: ${s.recovery_seconds.toFixed(1)} s` : s.status);
  if (document.activeElement !== $('s_mode')) $('s_mode').value = s.mode;
  $('v_speed').textContent = s.speed.toFixed(2) + '×'; $('v_eps').textContent = s.eps.toFixed(2);
}

// ---------------------------------------------------------------- gráficas 2D
function chart(cv, series, xr, yr, hl = []) {
  const c = cv.getContext('2d'), W = cv.width, H = cv.height, P = {l:46, r:10, t:8, b:20};
  c.clearRect(0, 0, W, H);
  const X = x => P.l + (x - xr[0]) / (xr[1] - xr[0]) * (W - P.l - P.r), Y = y => H - P.b - (y - yr[0]) / (yr[1] - yr[0]) * (H - P.t - P.b);
  c.font = '20px system-ui'; c.fillStyle = '#8593ab'; c.strokeStyle = '#243044'; c.lineWidth = 1;
  for (let i = 0; i <= 4; i++) { const v = yr[0] + (yr[1] - yr[0]) * i / 4, y = Y(v); c.beginPath(); c.moveTo(P.l, y); c.lineTo(W - P.r, y); c.stroke(); c.fillText(Math.abs(v) >= 100 ? v.toFixed(0) : v.toFixed(1), 2, y + 6); }
  c.fillText(xr[0].toFixed(0), P.l, H - 4); c.fillText(xr[1].toFixed(0), W - P.r - 36, H - 4);
  for (const [v, col] of hl) { c.strokeStyle = col; c.setLineDash([6, 6]); c.beginPath(); c.moveTo(P.l, Y(v)); c.lineTo(W - P.r, Y(v)); c.stroke(); c.setLineDash([]); }
  c.save(); c.beginPath(); c.rect(P.l, P.t, W - P.l - P.r, H - P.t - P.b); c.clip();
  for (const s of series) { if (s.pts.length < 2) continue; c.strokeStyle = s.color; c.lineWidth = s.w || 3; c.beginPath(); s.pts.forEach((p, i) => i ? c.lineTo(X(p[0]), Y(p[1])) : c.moveTo(X(p[0]), Y(p[1]))); c.stroke(); }
  c.restore();
}
function drawCharts() {
  if (!S) return;
  const tN = hist.length ? hist[hist.length - 1][0] : 0, xr = [Math.max(0, tN - 5), Math.max(5, tN)];
  const col = i => hist.map(h => [h[0], h[i]]);
  const pitchLim = (S.lim?.[0] ?? (45 * Math.PI / 180)) * 180 / Math.PI;
  const yawLim = (S.lim?.[1] ?? (150 * Math.PI / 180)) * 180 / Math.PI;
  const graphLim = Math.max(pitchLim, yawLim, 5) * 1.1;
  chart($('ch1'), [{pts:col(1), color:'#5aa9ff'}, {pts:col(2), color:'#ff7a7a'}], xr, [-graphLim, graphLim], [[pitchLim, '#5aa9ff66'], [-pitchLim, '#5aa9ff66'], [yawLim, '#ff7a7a66'], [-yawLim, '#ff7a7a66']]);
  chart($('ch2'), [{pts:col(3), color:'#5aa9ff'}, {pts:col(4), color:'#ff7a7a'}], xr, [-24, 24], [[24, '#ffffff33'], [-24, '#ffffff33']]);
  if (trainPts.length) {
    const cl = v => Math.max(v, -1500), xs = trainPts.map(p => p[0]);
    const ys = trainPts.flatMap(p => p[2] !== undefined ? [cl(p[1]), cl(p[2])] : [cl(p[1])]);
    const y0 = Math.min(...ys), y1 = Math.max(0, Math.max(...ys)), x0 = Math.min(...xs);
    chart($('ch3'), [{pts:trainPts.filter(p => p[2] !== undefined).map(p => [p[0], cl(p[2])]), color:'#555', w:1.5}, {pts:trainPts.map(p => [p[0], cl(p[1])]), color:'#7ee08a'}], [x0, Math.max(x0 + 10, Math.max(...xs))], [y0, y1 + 1]);
  } else chart($('ch3'), [], [0, 1], [-1, 0]);
}

// ---------------------------------------------------------------- UI
document.querySelectorAll('#ctl [data-k]').forEach(b => b.onclick = () => { const [a, c] = b.dataset.k.split(',').map(Number); post({cmd:'kick', dth:a, dps:c}); });
$('b_pause').onclick = () => post({cmd:'pause'}); $('b_reset').onclick = () => post({cmd:'reset'});
$('s_mode').onchange = e => { post({cmd:'mode', mode:e.target.value}); e.target.blur(); };
$('r_speed').oninput = e => post({cmd:'speed', v:Math.pow(10, +e.target.value)}); $('r_eps').oninput = e => post({cmd:'eps', v:+e.target.value});
addEventListener('keydown', e => {
  if (e.target.tagName === 'SELECT') return;
  const k = e.key, st = 1.5;
  if (k === ' ') { post({cmd:'pause'}); e.preventDefault(); } else if (k === 'r' || k === 'R') post({cmd:'reset'});
  else if (k === 'k') post({cmd:'kick', dth:0.12}); else if (k === 'K') post({cmd:'kick', dth:-0.12});
  else if (k === 'l') post({cmd:'kick', dps:0.2}); else if (k === 'L') post({cmd:'kick', dps:-0.2});
  else if (k === 'ArrowUp') { post({cmd:'manual', dvp:st}); e.preventDefault(); } else if (k === 'ArrowDown') { post({cmd:'manual', dvp:-st}); e.preventDefault(); }
  else if (k === 'ArrowRight') { post({cmd:'manual', dvy:st}); e.preventDefault(); } else if (k === 'ArrowLeft') { post({cmd:'manual', dvy:-st}); e.preventDefault(); }
  else if (k === '0') post({cmd:'manual', dvp:0, dvy:0});
});
function resize() { renderer.setSize(innerWidth, innerHeight, false); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();

// ---------------------------------------------------------------- bucle de render
let prev = performance.now(), spinP = 0, spinY = 0;
function frame(now) {
  requestAnimationFrame(frame);
  const dt = Math.min((now - prev) / 1000, 0.1); prev = now;
  if (S) {
    yawG.rotation.z = S.ps; pitchG.rotation.y = -S.th;
    spinP += 50 * (S.vp / S.vmax) * dt; spinY += 50 * (S.vy / S.vmax) * dt; propP.rotation.z = spinP; propY.rotation.z = spinY;
    const lp = 0.004 + 0.16 * Math.abs(S.vp) / S.vmax, ly = 0.004 + 0.16 * Math.abs(S.vy) / S.vmax;
    arrP.visible = Math.abs(S.vp) > 0.05; arrY.visible = Math.abs(S.vy) > 0.05;
    arrP.setDirection(new THREE.Vector3(0, 0, S.vp >= 0 ? 1 : -1)); arrP.setLength(lp, Math.min(0.03, lp * 0.6), 0.02);
    arrY.setDirection(new THREE.Vector3(0, S.vy >= 0 ? -1 : 1, 0)); arrY.setLength(ly, Math.min(0.03, ly * 0.6), 0.02);   // +Vy -> empuje en -Y local -> ψ positivo
    if (now - lastHud > 50) { hud(S); drawCharts(); lastHud = now; }
  }
  controls.update(); renderer.render(scene, camera);
}
connect(); requestAnimationFrame(frame);
