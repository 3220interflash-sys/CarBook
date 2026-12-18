// A generic, unbranded saloon built entirely in code (metres; +x is the front, +y up, z across).
// No manufacturer shapes, badges or marks.
import * as THREE from "../js/three.module.min.js";

export const DIM = { L: 4.62, W: 1.82, H: 1.45, wb: 2.7, track: 1.56, r: 0.318 };
export const AXLE = { f: 1.35, r: -1.35 };

const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// ---------------------------------------------------------------- materials
export function makeMaterials(envMap) {
  const M = {};
  M.paint = new THREE.MeshPhysicalMaterial({ vertexColors: true, color: 0xaeb5b2, metalness: 0.55, roughness: 0.34, clearcoat: 1, clearcoatRoughness: 0.06, envMap, envMapIntensity: 1.0 });
  M.glass = new THREE.MeshPhysicalMaterial({ color: 0x0b100e, metalness: 0.2, roughness: 0.04, clearcoat: 1, clearcoatRoughness: 0.02, envMap, envMapIntensity: 1.3, transparent: true, opacity: 0.92 });
  M.trim = new THREE.MeshStandardMaterial({ color: 0x0d0f0e, metalness: 0.2, roughness: 0.55, envMap, envMapIntensity: 0.6 });
  M.chrome = new THREE.MeshStandardMaterial({ color: 0xd9dedc, metalness: 1, roughness: 0.18, envMap, envMapIntensity: 1.0 });
  M.rubber = new THREE.MeshStandardMaterial({ color: 0x151716, metalness: 0, roughness: 0.82, envMap, envMapIntensity: 0.35 });
  M.alloy = new THREE.MeshStandardMaterial({ color: 0x9ca3a0, metalness: 0.9, roughness: 0.3, envMap, envMapIntensity: 1.0 });
  M.disc = new THREE.MeshStandardMaterial({ color: 0x6d7370, metalness: 0.85, roughness: 0.42, envMap, envMapIntensity: 0.9 });
  M.caliper = new THREE.MeshStandardMaterial({ color: 0x2b302d, metalness: 0.4, roughness: 0.45, envMap, envMapIntensity: 0.8 });
  M.lampF = new THREE.MeshStandardMaterial({ color: 0x1c2220, emissive: 0xffffff, emissiveIntensity: 0.0, metalness: 0.6, roughness: 0.08, envMap });
  M.drl = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xe8fff5, emissiveIntensity: 0.7, roughness: 0.2, envMap });
  M.lampR = new THREE.MeshStandardMaterial({ color: 0x3a0c0c, emissive: 0xff3322, emissiveIntensity: 0.25, roughness: 0.2, envMap });
  M.amber = new THREE.MeshStandardMaterial({ color: 0x4a3205, emissive: 0xffb020, emissiveIntensity: 0.0, roughness: 0.25, envMap });
  M.under = new THREE.MeshStandardMaterial({ color: 0x1a1d1b, metalness: 0.3, roughness: 0.7, envMap, envMapIntensity: 0.5 });
  M.liner = new THREE.MeshStandardMaterial({ color: 0x080909, roughness: 0.9, side: THREE.DoubleSide });
  return M;
}

// ---------------------------------------------------------------- body (lofted surface)
function curve(pts) { // monotone cubic (Fritsch-Carlson) through (x, y) points sorted by x
  const n = pts.length, xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
  const d = [], m = new Array(n);
  for (let i = 0; i < n - 1; i++) d.push((ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (d[i - 1] + d[i]) / 2;
  for (let i = 0; i < n - 1; i++) {
    if (d[i] === 0) { m[i] = m[i + 1] = 0; continue; }
    const a = m[i] / d[i], b = m[i + 1] / d[i], h = a * a + b * b;
    if (h > 9) { const t = 3 / Math.sqrt(h); m[i] = t * a * d[i]; m[i + 1] = t * b * d[i]; }
  }
  return (x) => {
    if (x <= xs[0]) return ys[0];
    if (x >= xs[n - 1]) return ys[n - 1];
    let i = 0; while (x > xs[i + 1]) i++;
    const h = xs[i + 1] - xs[i], t = (x - xs[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * ys[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * ys[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}
const XR = -2.34, XF = 2.34;
export const topY = curve([[XR, 0.62], [-2.3, 0.84], [-2.18, 0.95], [-1.95, 0.99], [-1.55, 1.0], [-0.5, 0.985], [0.6, 0.965], [0.92, 0.955], [1.4, 0.9], [1.85, 0.85], [2.12, 0.81], [2.27, 0.74], [XF, 0.6]]);
export const botY = curve([[XR, 0.46], [-2.3, 0.34], [-2.12, 0.27], [-1.8, 0.25], [1.8, 0.24], [2.14, 0.26], [2.29, 0.32], [XF, 0.44]]);
const HW = DIM.W / 2;
function endScale(x) { // rounds the nose and tail in plan and elevation
  const a = x > 0 ? 1.86 : -1.94, b = x > 0 ? XF : XR;
  const u = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return Math.pow(Math.max(0, 1 - Math.pow(u, 2.6)), 1 / 2.6);
}
function archLift(x) { // height of the wheel-arch opening at this station
  let y = 0;
  for (const ax of [AXLE.f, AXLE.r]) { const d = x - ax, R = 0.405; if (Math.abs(d) < R) y = Math.max(y, DIM.r + 0.01 + Math.sqrt(R * R - d * d)); }
  return y;
}
const NA = 14, NB = 8, ND = 120; // floor, arch wall, arch lip, side-to-top
function sectionParams(x) {
  const yt = topY(x), yb = botY(x), e = endScale(x);
  const yc = (yt + yb) / 2 + (x > 0 ? 0.0 : 0.02), hh = (yt - yb) / 2 * Math.max(0.0001, e);
  const hw = HW * Math.max(0.0001, e) * (1 - 0.035 * ss(1.2, 2.3, Math.abs(x)));
  return { yt, yb, yc, hh, hw };
}
function seAt(P, ph) { // the base superellipse at angle ph (-pi/2 bottom centre .. pi/2 top centre)
  const c = Math.cos(ph), sn = Math.sin(ph);
  const n = sn > 0 ? 7 : 9;
  let z = P.hw * Math.pow(Math.abs(c), 2 / n);
  const y = P.yc + P.hh * Math.sign(sn) * Math.pow(Math.abs(sn), 2 / (sn > 0 ? 5 : n));
  z *= 1 - 0.075 * ss(P.yc - 0.05, P.yc + P.hh, y) - 0.03 * ss(P.yc - 0.1, P.yc - P.hh, y);
  return [z, y];
}
function phAtY(P, y) { // angle on the lower-outer side where the superellipse reaches height y
  let lo = -Math.PI / 2, hi = Math.PI / 2;
  for (let k = 0; k < 40; k++) { const m = (lo + hi) / 2; if (seAt(P, m)[1] < y) lo = m; else hi = m; }
  return (lo + hi) / 2;
}
function phAtZ(P, z) { // angle on the floor where the width reaches z
  let lo = -Math.PI / 2, hi = 0;
  for (let k = 0; k < 40; k++) { const m = (lo + hi) / 2; if (seAt(P, m)[0] < z) lo = m; else hi = m; }
  return (lo + hi) / 2;
}
function section(x) {
  const P = sectionParams(x), lift = archLift(x);
  const zi = 0.6 * P.hw, phC = phAtZ(P, zi), [, yC] = seAt(P, phC);
  const arch = lift > yC;
  const L = arch ? lift : yC, phL = arch ? phAtY(P, lift) : phC, [zL] = seAt(P, phL);
  const pts = [];
  for (let i = 0; i < NA; i++) { const ph = -Math.PI / 2 + (phC + Math.PI / 2) * i / NA; const [z, y] = seAt(P, ph); pts.push([z, y, 0.85]); }
  for (let i = 0; i < NB; i++) { const t = i / NB; pts.push([zi, yC + (L - yC) * t, arch ? 1 : 0.85]); }
  for (let i = 0; i <= ND; i++) {
    const ph = phC + (Math.PI / 2 - phC) * i / ND;
    let [z, y] = seAt(P, ph), d = Math.sin(ph) < -0.55 ? 0.85 : 0;
    if (arch && ph < phL) { const k = (ph - phC) / Math.max(1e-6, phL - phC); z = zi + (zL - zi) * k; y = L; d = 1; }
    pts.push([z, y, d]);
  }
  return pts;
}
export function surfaceZ(x, y) { // outer half-width of the body at (x, y), for placing details
  const p = section(x); let best = null;
  for (let i = 1; i < p.length; i++) {
    const [z0, y0] = p[i - 1], [z1, y1] = p[i];
    if ((y0 - y) * (y1 - y) <= 0 && y0 !== y1) { const t = (y - y0) / (y1 - y0); const z = z0 + (z1 - z0) * t; if (best === null || z > best) best = z; }
  }
  return best ?? 0;
}
function loft(xs, sectionFn, mat, colorFn) {
  const rows = xs.length, cols = sectionFn(xs[0]).length;
  const pos = [], col = [], idx = [];
  for (const side of [1, -1]) {
    const base = pos.length / 3;
    for (let r = 0; r < rows; r++) {
      const sec = sectionFn(xs[r]);
      for (let c = 0; c < cols; c++) { const [z, y, d] = sec[c]; pos.push(xs[r], y, side * z); const k = colorFn ? colorFn(d) : 1; col.push(k, k, k); }
    }
    for (let r = 0; r < rows - 1; r++) for (let c = 0; c < cols - 1; c++) {
      const a = base + r * cols + c, b = a + cols;
      if (side > 0) idx.push(a, b, a + 1, b, b + 1, a + 1); else idx.push(a, a + 1, b, b, a + 1, b + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
  g.setIndex(idx); g.computeVertexNormals();
  // weld the centre seam normals so the two halves meet smoothly
  const nrm = g.attributes.normal, half = rows * cols;
  for (let i = 0; i < half; i++) {
    const c = i % cols;
    if (c === 0 || c === cols - 1) { const j = i + half; const nx = 0, ny = (nrm.getY(i) + nrm.getY(j)) / 2, nx2 = (nrm.getX(i) + nrm.getX(j)) / 2; const l = Math.hypot(nx2, ny) || 1; nrm.setXYZ(i, nx2 / l, ny / l, nx); nrm.setXYZ(j, nx2 / l, ny / l, nx); }
  }
  return new THREE.Mesh(g, mat);
}
const stations = (a, b, n, ease = 1.6) => { const xs = []; for (let i = 0; i <= n; i++) { const t = i / n; const u = t < 0.5 ? Math.pow(t * 2, ease) / 2 : 1 - Math.pow((1 - t) * 2, ease) / 2; xs.push(a + (b - a) * u); } return xs; };
// greenhouse: roof line from the cowl to the boot
export const roofY = curve([[-1.8, 0.985], [-1.55, 1.13], [-1.25, 1.33], [-1.02, 1.405], [-0.4, 1.445], [0.05, 1.415], [0.45, 1.23], [0.75, 1.07], [0.95, 0.96]]);
function ghSection(x) {
  const yb = topY(x) - 0.03, yt = Math.max(yb + 0.001, roofY(x));
  const hwb = surfaceZ(x, yb + 0.01) * 0.985;
  const pts = [];
  for (let i = 0; i <= 64; i++) {
    const ph = Math.PI * i / 64 - Math.PI / 2; // -pi/2..pi/2 maps to side..top
    const t = (ph + Math.PI / 2) / Math.PI;      // 0 side bottom .. 1 top centre
    const a = t * Math.PI / 2;
    const y = yb + (yt - yb) * Math.pow(Math.sin(a), 0.42);
    const z = hwb * Math.pow(Math.cos(a), 0.3) * (1 - 0.2 * Math.pow((y - yb) / Math.max(0.01, 0.5), 1.3));
    pts.push([Math.max(0, z), y, 0]);
  }
  return pts;
}
function tube(points, r, mat, closed = false) {
  const c = new THREE.CatmullRomCurve3(points.map(p => new THREE.Vector3(...p)), closed);
  return new THREE.Mesh(new THREE.TubeGeometry(c, Math.max(8, points.length * 6), r, 10, closed), mat);
}
// a point on the greenhouse at station x, a fraction f from the side bottom (0) to the top centre (1)
function ghPoint(x, f, side, out = 0.006) {
  const sec = ghSection(x); const u = f * (sec.length - 1), i = Math.min(sec.length - 2, Math.floor(u)), k = u - i;
  const z = sec[i][0] + (sec[i + 1][0] - sec[i][0]) * k, y = sec[i][1] + (sec[i + 1][1] - sec[i][1]) * k;
  return [x, y + out * 0.5, side * (z + out)];
}

export function buildBody(M) {
  const g = new THREE.Group(); g.name = "body";
  const xs = stations(XR, XF, 220, 1.3);
  const shell = loft(xs, section, M.paint, d => 1 - 0.94 * d);
  shell.name = "shell"; shell.castShadow = true; shell.receiveShadow = true; g.add(shell);
  const gxs = stations(-1.8, 0.95, 110, 1.2);
  const gh = loft(gxs, ghSection, M.glass); gh.name = "glass"; gh.castShadow = true; g.add(gh);
  // roof panel in paint over the glass
  const roofSec = x => ghSection(x).slice(38).map(([z, y]) => [z + 0.004, y + 0.003, 0]);
  const roof = loft(stations(-1.06, 0.04, 60, 1.1), roofSec, M.paint); roof.name = "roof"; roof.castShadow = true; g.add(roof);
  g.add(roof);
  for (const side of [1, -1]) {
    // A and C pillars where the screens meet the side glass, the B pillar between the doors, the window line
    const A = [], C = [], W = [];
    for (let i = 0; i <= 14; i++) { const x = 0.93 - (0.93 - 0.02) * i / 14; A.push(ghPoint(x, 0.58, side, 0.004)); }
    for (let i = 0; i <= 14; i++) { const x = -1.05 - (1.77 - 1.05) * i / 14; C.push(ghPoint(x, 0.58, side, 0.004)); }
    const a = tube(A, 0.024, M.paint); a.castShadow = true; g.add(a);
    const c = tube(C, 0.036, M.paint); c.castShadow = true; g.add(c);
    const B = []; for (let i = 0; i <= 8; i++) B.push(ghPoint(-0.4, 0.58 * i / 8, side, 0.008));
    g.add(tube(B, 0.03, M.trim));
    for (let i = 0; i <= 30; i++) { const x = 0.9 - 2.62 * i / 30; W.push([x, topY(x) - 0.005, side * (surfaceZ(x, topY(x) - 0.02) * 0.985 + 0.003)]); }
    g.add(tube(W, 0.008, M.chrome));
    // wrap-around lamps following the corners of the body
    const LF = [], LR = [], D = [];
    for (let i = 0; i <= 16; i++) { const x = 1.96 + 0.3 * i / 16; const y = 0.74 - 0.03 * i / 16; LF.push([x, y, side * (surfaceZ(x, y) + 0.004)]); }
    const lf = tube(LF, 0.026, M.lampF); lf.name = "lampF" + (side > 0 ? "L" : "R"); lf.scale.set(1, 1.0, 1); g.add(lf);
    for (let i = 0; i <= 16; i++) { const x = 1.99 + 0.26 * i / 16; const y = 0.7 - 0.02 * i / 16; D.push([x, y, side * (surfaceZ(x, y) + 0.004)]); }
    const drl = tube(D, 0.006, M.drl); drl.name = "drl" + (side > 0 ? "L" : "R"); g.add(drl);
    for (let i = 0; i <= 16; i++) { const x = -2.0 - 0.31 * i / 16; const y = 0.88 - 0.01 * i / 16; LR.push([x, y, side * (surfaceZ(x, y) + 0.004)]); }
    g.add(tube(LR, 0.03, M.lampR));
    const ind = new THREE.Mesh(new THREE.SphereGeometry(0.03, 16, 10), M.amber); ind.name = "ind" + (side > 0 ? "L" : "R");
    ind.scale.set(2.2, 0.6, 0.5); ind.position.set(1.66, 0.7, side * (surfaceZ(1.66, 0.7) + 0.004)); g.add(ind);
    // mirror on a short stalk
    const mir = new THREE.Mesh(new THREE.SphereGeometry(0.09, 24, 16), M.paint);
    mir.scale.set(0.75, 0.6, 1.25); mir.position.set(0.7, 1.05, side * (surfaceZ(0.7, 0.98) + 0.1)); mir.castShadow = true; g.add(mir);
    const mirG = new THREE.Mesh(new THREE.SphereGeometry(0.086, 24, 16, Math.PI / 2, Math.PI), M.trim);
    mirG.scale.set(0.2, 0.55, 1.2); mirG.position.copy(mir.position).add(new THREE.Vector3(-0.055, 0, 0)); g.add(mirG);
    // shut lines and handles
    for (const dx of [0.88, -0.4, -1.43]) {
      const L = []; for (let i = 0; i <= 10; i++) { const y = 0.3 + 0.64 * i / 10; L.push([dx + (dx > 0 ? 0.05 : -0.02) * (i / 10), y, side * (surfaceZ(dx, y) + 0.002)]); }
      g.add(tube(L, 0.0028, M.trim));
    }
    for (const dx of [0.16, -0.98]) {
      const h = new THREE.Mesh(new THREE.CapsuleGeometry(0.014, 0.12, 4, 10), M.chrome);
      h.rotation.z = Math.PI / 2; h.position.set(dx, 0.83, side * (surfaceZ(dx, 0.83) + 0.008)); g.add(h);
    }
  }
  // dark trim along each wheel-arch edge
  for (const ax of [AXLE.f, AXLE.r]) for (const side of [1, -1]) {
    const T = [];
    for (let i = 0; i <= 40; i++) {
      const x = ax - 0.402 + 0.804 * i / 40, y = archLift(x);
      if (y <= 0) continue;
      const P = sectionParams(x); const [zL] = seAt(P, phAtY(P, Math.max(y, P.yb + 0.01)));
      T.push([x, y, side * (zL + 0.004)]);
    }
    const tr = tube(T, 0.016, M.trim); tr.name = "archTrim"; g.add(tr);
  }
  // lower grille opening and number-plate recess (blank: no marks)
  const grille = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.11, 0.95), M.trim); grille.position.set(2.3, 0.43, 0); g.add(grille);
  const slot = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.035, 0.7), M.trim); slot.position.set(2.31, 0.62, 0); g.add(slot);
  return g;
}

// ---------------------------------------------------------------- wheels
// tread pattern sampled in (angle 0..1, across -1..1): 1 = rubber, 0 = groove
export function treadAt(a, w, wear = 0) {
  const grooves = [-0.52, -0.06, 0.4];
  for (const gx of grooves) if (Math.abs(w - gx) < 0.07) return 0;
  const blocks = 72;
  const k = (a * blocks + (w > 0 ? 0.5 : 0) + w * 0.6) % 1;
  if (Math.abs(w) > 0.62 && k < 0.12) return 0;                       // shoulder slots
  if (Math.abs(w) < 0.6 && Math.abs(w) > 0.1 && k < 0.06) return 0.35 + wear * 0.6; // sipes
  return 1;
}

export function buildTyre(M, { r = DIM.r, width = 0.225, depth = 0.0085, wear = 0, seg = 288 } = {}) {
  // profile: sidewall in, tread across, sidewall out (x = radius, y = across the tyre)
  const pts = [];
  const rimR = 0.228, hw = width / 2;
  const prof = [];
  for (let i = 0; i <= 10; i++) { const t = i / 10; prof.push([rimR + (r - 0.03 - rimR) * t, -hw * (0.86 + 0.14 * Math.sin(t * Math.PI / 2))]); }
  for (let i = 0; i <= 8; i++) { const t = i / 8; const a = -Math.PI / 2 + t * Math.PI / 2; prof.push([r - 0.03 + 0.03 * Math.cos(a), -hw + 0.03 + 0.03 * Math.sin(a) * 1]); }
  for (let i = 1; i <= 40; i++) { const t = i / 40; prof.push([r, -hw + 0.03 + (width - 0.06) * t]); }
  for (let i = 1; i <= 8; i++) { const t = i / 8; const a = t * Math.PI / 2; prof.push([r - 0.03 + 0.03 * Math.cos(a), hw - 0.03 + 0.03 * Math.sin(a)]); }
  for (let i = 1; i <= 10; i++) { const t = i / 10; prof.push([r - 0.03 - (r - 0.03 - rimR) * t, hw * (0.86 + 0.14 * Math.sin((1 - t) * Math.PI / 2))]); }
  for (const [x, y] of prof) pts.push(new THREE.Vector2(x, y));
  const geo = new THREE.LatheGeometry(pts, seg);
  // lathe spins around y; carve the grooves into the tread band
  const p = geo.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    const rad = Math.hypot(x, z);
    if (rad < r - 0.012) continue;
    const across = y / (hw - 0.02);
    if (Math.abs(across) > 1.05) continue;
    const ang = (Math.atan2(z, x) / (Math.PI * 2) + 1) % 1;
    const tv = treadAt(ang, Math.max(-1, Math.min(1, across)), wear);
    const d = depth * (1 - wear) * (1 - tv);
    const k = (rad - d) / rad;
    p.setX(i, x * k); p.setZ(i, z * k);
  }
  geo.computeVertexNormals();
  geo.rotateX(Math.PI / 2); // axis along z
  const m = new THREE.Mesh(geo, M.rubber); m.castShadow = true; m.receiveShadow = true; m.name = "tyre";
  return m;
}

export function buildRim(M) {
  const g = new THREE.Group(); g.name = "rim";
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(0.222, 0.222, 0.2, 64, 1, true), M.alloy);
  barrel.rotation.x = Math.PI / 2; g.add(barrel);
  const lip = new THREE.Mesh(new THREE.TorusGeometry(0.224, 0.012, 10, 96), M.alloy);
  lip.position.z = 0.1; g.add(lip);
  const hub = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.05, 32), M.alloy);
  hub.rotation.x = Math.PI / 2; hub.position.z = 0.085; g.add(hub);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.01, 24), M.trim);
  cap.rotation.x = Math.PI / 2; cap.position.z = 0.112; g.add(cap);
  const sp = new THREE.Shape();
  sp.moveTo(0.055, -0.016); sp.lineTo(0.215, -0.03); sp.lineTo(0.215, 0.03); sp.lineTo(0.055, 0.016); sp.lineTo(0.055, -0.016);
  const spGeo = new THREE.ExtrudeGeometry(sp, { depth: 0.03, bevelEnabled: true, bevelThickness: 0.008, bevelSize: 0.006, bevelSegments: 3 });
  for (let i = 0; i < 10; i++) {
    const s = new THREE.Mesh(spGeo, M.alloy);
    s.rotation.z = (i / 10) * Math.PI * 2 + (i % 2 ? 0.1 : -0.1) * 0.6;
    s.position.z = 0.06; s.castShadow = true; g.add(s);
  }
  for (let i = 0; i < 5; i++) {
    const n = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.02, 12), M.chrome);
    const a = i / 5 * Math.PI * 2 + 0.31;
    n.rotation.x = Math.PI / 2; n.position.set(Math.cos(a) * 0.045, Math.sin(a) * 0.045, 0.11); g.add(n);
  }
  return g;
}

export function discTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 512;
  const x = c.getContext("2d");
  x.fillStyle = "#7a807d"; x.fillRect(0, 0, 512, 512);
  // concentric machining marks
  for (let r = 120; r < 256; r += 2) { x.strokeStyle = `rgba(${r % 6 ? 255 : 40},${r % 6 ? 255 : 40},${r % 6 ? 255 : 40},0.05)`; x.beginPath(); x.arc(256, 256, r, 0, Math.PI * 2); x.stroke(); }
  // drilled holes in three rings
  for (let ring = 0; ring < 3; ring++) for (let i = 0; i < 24; i++) {
    const a = i / 24 * Math.PI * 2 + ring * 0.09, rr = 160 + ring * 30;
    x.fillStyle = "#151716"; x.beginPath(); x.arc(256 + Math.cos(a) * rr, 256 + Math.sin(a) * rr, 5.5, 0, Math.PI * 2); x.fill();
  }
  x.fillStyle = "#4a504d"; x.beginPath(); x.arc(256, 256, 118, 0, Math.PI * 2); x.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  return t;
}

// brake assembly in wheel space: disc spins with the wheel, caliper and pads stay put
export function buildBrake(M) {
  const g = new THREE.Group(); g.name = "brake";
  const discMat = M.disc.clone(); discMat.map = discTexture();
  const disc = new THREE.Mesh(new THREE.CylinderGeometry(0.165, 0.165, 0.028, 96), [M.disc, discMat, discMat]);
  disc.rotation.x = Math.PI / 2; disc.name = "disc"; disc.castShadow = true;
  const hat = new THREE.Mesh(new THREE.CylinderGeometry(0.082, 0.082, 0.05, 48), M.disc);
  hat.rotation.x = Math.PI / 2; hat.position.z = 0.03;
  const spin = new THREE.Group(); spin.name = "brakeSpin"; spin.add(disc, hat); g.add(spin);
  // caliper wraps the disc edge at the rear-top
  const cal = new THREE.Group(); cal.name = "caliper";
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.085, 0.1, 4, 4, 4), M.caliper);
  const pp = body.geometry.attributes.position; // round it a little
  for (let i = 0; i < pp.count; i++) { const v = new THREE.Vector3().fromBufferAttribute(pp, i); const n = v.clone().multiply(new THREE.Vector3(1 / 0.08, 1 / 0.0425, 1 / 0.05)); const l = n.length(); v.multiplyScalar(0.82 + 0.18 / Math.max(1, l * 0.75)); pp.setXYZ(i, v.x, v.y, v.z); }
  body.geometry.computeVertexNormals();
  body.position.set(0, 0.148, 0); cal.add(body);
  const padMat = new THREE.MeshStandardMaterial({ color: 0x3b3430, roughness: 0.9 });
  const backMat = new THREE.MeshStandardMaterial({ color: 0x8a908d, metalness: 0.8, roughness: 0.35 });
  for (const side of [-1, 1]) {
    const pad = new THREE.Group(); pad.name = "pad" + (side > 0 ? "Out" : "In");
    const fr = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.05, 0.011), padMat); fr.name = "friction";
    const bp = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.056, 0.005), backMat);
    bp.position.z = side * 0.0085; pad.add(fr, bp);
    pad.position.set(0, 0.135, side * 0.026); cal.add(pad);
  }
  cal.rotation.z = -0.55; g.add(cal);
  return g;
}

export function buildWheel(M, opts = {}) {
  const w = new THREE.Group(); w.name = "wheel";
  const spin = new THREE.Group(); spin.name = "spin";
  spin.add(buildTyre(M, opts), buildRim(M));
  const brake = buildBrake(M); brake.position.z = -0.03;
  w.add(spin, brake);
  w.userData = { spin, brake };
  return w;
}

// ---------------------------------------------------------------- whole car
export function buildCar(M) {
  const car = new THREE.Group(); car.name = "car";
  const body = buildBody(M); car.add(body);
  const wheels = {};
  for (const [key, x, side] of [["FL", AXLE.f, 1], ["FR", AXLE.f, -1], ["RL", AXLE.r, 1], ["RR", AXLE.r, -1]]) {
    const w = buildWheel(M);
    w.position.set(x, DIM.r, side * (DIM.track / 2));
    if (side < 0) w.rotation.y = Math.PI; // outer face out on both sides
    w.name = "wheel" + key; car.add(w); wheels[key] = w;
  }
  car.userData = { body, wheels };
  return car;
}
