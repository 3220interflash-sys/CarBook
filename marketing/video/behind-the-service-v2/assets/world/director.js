// The director: for any second of the film, poses the car, its parts, the props and the camera.
// Pure function of time: every property any scene touches is set on every frame.
import { makeHolo, makeBloom } from "./holo.js";
import * as THREE from "../js/three.module.min.js";
import { TIMING } from "./timing.js";
import { setXray, setScan } from "./world.js";
import { setLevel, drawCluster } from "./parts.js";
import { AXLE, DIM } from "./car.js";
import { clamp, lin, ease, lerp, env, setLook, setTransparent, ownMaterials, MINT } from "./fx.js";
import * as P from "./props.js";

const S = TIMING.sched;
export const g0 = (sid) => S[sid].start;
// global time of a word inside a sentence (estimated by character position), or a sentence start
export function wordAt(sid, si, word = null) {
  const s = TIMING.vo[sid].sentences[si]; const lead = S[sid].start + S[sid].vo;
  if (!word) return lead + s.start;
  const i = s.text.indexOf(word); const f = i < 0 ? 0 : i / s.text.length;
  return lead + s.start + (s.end - s.start) * f;
}
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ------------------------------------------------------------------ camera keys
// [time, tx, ty, tz, az, el, dist, fov]; az from +x (front) toward +z (driver side), el up
const K = [];
function keys(sid, list) { for (const k of list) K.push([g0(sid) + k[0], ...k.slice(1)]); }
const FLW = [AXLE.f, DIM.r, DIM.track / 2]; // front wheel on the +z side
keys("s01", [
  [0.0, 0.0, 0.5, 0, 0.95, 0.07, 10.5, 28],
  [6.0, 0.0, 0.55, 0, 0.62, 0.14, 8.2, 28],
  [11.5, 0.4, 0.58, 0, 0.42, 0.2, 6.6, 30],
  [15.6, 1.5, 0.7, 0, 0.3, 0.5, 4.0, 32],
]);
keys("s02", [
  [0.2, 1.62, 0.66, 0, 0.26, 0.62, 3.0, 32],
  [2.9, 1.66, 0.6, 0, 0.42, 0.78, 2.35, 32],
  [3.8, 1.7, 0.56, -0.06, 0.55, 0.8, 1.6, 34],
  [6.9, 1.72, 0.52, -0.02, 0.85, 0.72, 1.5, 34],
  [7.9, 1.97, 0.4, 0.1, 0.32, 0.12, 0.85, 34],
  [11.6, 1.97, 0.38, 0.12, 0.62, 0.2, 0.8, 34],
  [12.6, 1.8, 0.86, 0.36, 0.95, 0.62, 1.05, 34],
  [16.4, 1.8, 0.9, 0.36, 1.2, 0.5, 1.0, 34],
  [17.4, 1.7, 0.55, -0.32, -0.95, 0.22, 1.25, 34],
  [20.6, 1.75, 0.52, -0.3, -0.65, 0.3, 1.35, 34],
  [21.8, 1.62, 0.62, 0, 0.55, 0.5, 3.1, 32],
  [30.6, 1.5, 0.6, 0.1, 0.8, 0.42, 2.9, 32],
  [33.0, FLW[0], 0.42, 0.8, 1.05, 0.25, 2.2, 32],
]);
keys("s03", [
  [0.6, FLW[0], 0.34, 0.8, 1.2, 0.12, 1.7, 32],
  [2.6, FLW[0] - 0.05, 0.12, 0.78, 1.95, 0.07, 1.35, 34],
  [6.6, FLW[0] - 0.05, 0.12, 0.78, 2.15, 0.1, 1.3, 34],
  [7.4, FLW[0] + 0.02, 0.16, 0.9, 1.05, 0.2, 0.85, 34],
  [9.2, FLW[0] + 0.02, 0.18, 0.9, 1.25, 0.22, 0.85, 34],
  [10.0, 1.35, 0.5, 2.6, 1.57, 0.78, 1.7, 32],
  [11.5, 1.35, 0.5, 2.6, 1.45, 0.72, 1.6, 32],
  [12.1, FLW[0], 0.3, 0.86, 1.35, 0.15, 0.95, 34],
  [13.4, FLW[0], 0.3, 0.86, 1.5, 0.12, 0.95, 34],
  [15.8, 0.8, 0.3, 0, Math.PI, 1.25, 11.0, 28],
  [18.6, 0.8, 0.3, 0, Math.PI + 0.12, 1.3, 10.8, 28],
  [19.4, 1.35, 0.6, 3.2, 1.57, 0.12, 1.6, 32],
  [22.4, 1.35, 0.6, 3.2, 1.3, 0.16, 1.55, 32],
  [23.6, 0.0, 0.3, 0, Math.PI - 0.1, 1.2, 9.4, 28],
  [27.6, 0.0, 0.3, 0, Math.PI - 0.25, 1.15, 9.2, 28],
  [29.0, FLW[0], 0.34, 0.8, 1.25, 0.12, 1.5, 32],
  [32.4, FLW[0], 0.32, 0.8, 1.4, 0.1, 1.25, 32],
  [34.27, FLW[0], 0.33, 0.76, 1.45, 0.1, 0.55, 36],
]);
keys("s04", [
  [1.2, FLW[0], 0.36, 0.74, 1.2, 0.15, 0.78, 36],
  [4.3, FLW[0], 0.36, 0.74, 0.95, 0.22, 0.75, 36],
  [5.6, 0.6, 0.5, 0.1, 1.05, 0.38, 4.8, 30],
  [8.4, 0.7, 0.5, 0.1, 1.2, 0.42, 4.6, 30],
  [9.6, FLW[0], 0.38, 0.74, 1.3, 0.25, 0.75, 36],
  [11.6, FLW[0], 0.38, 0.74, 1.5, 0.2, 0.72, 36],
  [12.8, 1.35, 0.33, 1.25, 1.57, 0.25, 0.62, 34],
  [17.3, 1.35, 0.33, 1.25, 1.35, 0.3, 0.6, 34],
  [18.3, 1.24, 0.78, 0.32, 3.3, 0.75, 0.9, 34],
  [21.6, 1.24, 0.78, 0.32, 3.15, 0.72, 0.85, 34],
  [22.8, FLW[0], 0.36, 0.74, 1.15, 0.18, 0.95, 34],
  [31.4, FLW[0], 0.36, 0.74, 1.55, 0.12, 1.0, 34],
  [33.63, 1.35, 0.62, -0.37, -0.85, 0.65, 1.3, 34],
]);
keys("s05", [
  [1.0, 1.3, 0.62, -0.36, -0.95, 1.0, 1.5, 34],
  [8.3, 1.3, 0.62, -0.36, -0.7, 0.92, 1.35, 34],
  [9.7, 0.6, 0.62, 0, 0.55, 0.32, 5.8, 30],
  [13.6, 0.6, 0.62, 0, 0.3, 0.3, 5.6, 30],
  [14.6, 0.2, 0.62, 0, 0.75, 0.55, 6.4, 30],
  [20.8, 0.2, 0.62, 0, 0.95, 0.6, 6.4, 30],
  [22.0, 0.47, 1.0, 0.37, Math.PI, 0.1, 0.55, 34],
  [26.4, 0.47, 1.0, 0.37, Math.PI, 0.08, 0.42, 34],
  [28.53, 1.8, 0.66, 0, 0.3, 0.7, 2.6, 32],
]);
keys("s06", [
  [1.0, 1.75, 0.62, 0.05, 0.3, 0.72, 2.4, 32],
  [3.0, 1.7, 0.64, 0.1, 0.55, 0.78, 2.3, 32],
  [12.4, 1.6, 0.64, 0.05, 0.95, 0.7, 2.3, 32],
  [13.8, 1.9, 0.56, -0.1, 0.62, 0.32, 1.9, 32],
  [24.2, 1.9, 0.56, -0.1, 0.25, 0.28, 1.95, 32],
  [25.4, 2.0, 0.74, 0.35, 0.15, 0.55, 0.8, 34],
  [31.0, 2.0, 0.74, 0.35, 0.35, 0.55, 0.78, 34],
  [34.6, 1.5, 0.6, 0.1, 0.9, 0.4, 3.0, 32],
  [36.77, 0.6, 0.15, 0.0, 1.3, -0.05, 4.2, 32],
]);
keys("s07", [
  [0.8, 0.0, 0.45, 0, 1.45, 0.06, 6.6, 30],
  [9.6, 0.1, 0.45, 0, 1.25, 0.08, 6.2, 30],
  [11.0, 0.3, 0.22, 0, 1.2, -0.32, 3.4, 32],
  [16.8, -0.2, 0.22, 0, 1.75, -0.38, 3.3, 32],
  [17.6, 1.2, 0.35, 0.3, 1.2, 0.08, 3.2, 32],
  [22.2, 1.0, 0.35, 0.3, 1.45, 0.1, 3.4, 32],
  [23.2, -1.45, 0.3, 0.6, 1.0, -0.05, 1.35, 34],
  [28.6, -1.45, 0.3, 0.6, 1.25, -0.02, 1.3, 34],
  [30.5, 0.0, 0.5, 0, 1.0, 0.45, 9.5, 30],
]);
keys("s08", [
  [6.0, 0.0, 0.5, 0, 0.6, 0.38, 11.0, 28],
  [41.3, 0.0, 0.5, 0, -0.4, 0.3, 11.5, 28],
]);
keys("s09", [
  [0.0, -1.0, 0.55, 1.2, 0.7, 0.14, 7.6, 30],
  [16.33, 0.2, 0.55, 2.0, -0.1, 0.12, 7.2, 30],
]);
keys("s10", [[5.67, 0.4, 0.55, 2.1, -0.2, 0.12, 7.6, 30]]);
K.sort((a, b) => a[0] - b[0]);
function camAt(t) {
  if (t <= K[0][0]) return K[0];
  for (let i = 0; i < K.length - 1; i++) {
    const a = K[i], b = K[i + 1];
    if (t <= b[0]) {
      const span = b[0] - a[0];
      // long spans drift linearly (a slow move); short spans are eased moves between set-ups
      const u = (t - a[0]) / span;
      const k = span > 3.0 ? ease.sine(u) : ease.io3(u);
      return a.map((v, j) => (j === 0 ? t : lerp(v, b[j], k)));
    }
  }
  return K[K.length - 1];
}

// ------------------------------------------------------------------ driving (the road moves, the car stays)
export function driveAt(t) {
  const l3 = t - S.s03.start, l7 = t - S.s07.start, l8 = t - S.s08.start;
  if (l3 >= 0 && t < S.s04.start) return env(l3, 2.4, 7.0, 0.6, 0.5);
  if (l7 >= 0 && t < S.s08.start) return env(l7, 1.0, 10.2, 0.8, 0.8) + env(l7, 17.0, 22.6, 0.6, 0.8);
  if (l8 >= 0 && t < S.s09.start) return 0.6 * env(l8, 15.6, 30.0, 1.2, 1.2);
  return 0;
}
const SPEED = 7.0 * DIM.r; // metres per second at full drive (wheel 7 rad/s)
const DT = 1 / 120, DIST = [0];
for (let i = 1; i * DT <= TIMING.total + 1; i++) DIST.push(DIST[i - 1] + driveAt((i - 0.5) * DT) * SPEED * DT);
export function distAt(t) { const u = Math.max(0, t / DT), i = Math.floor(u); const a = DIST[Math.min(i, DIST.length - 1)], b = DIST[Math.min(i + 1, DIST.length - 1)]; return a + (b - a) * (u - i); }

// ------------------------------------------------------------------ the director
export function makeDirector(W) {
  const { scene, car, R, A, M, PM, camera } = W;
  const wheels = car.userData.wheels;
  const add = (o, parent = car) => { parent.add(o); return o; };

  // props
  const gauge = add(P.pressureGauge(PM));
  const tread = [add(P.treadGauge(PM)), add(P.treadGauge(PM))];
  const tester = add(P.batteryTester(PM));
  const clampP = add(P.clamp3D(PM, 0xd23a2a)), clampN = add(P.clamp3D(PM, 0x1a1d1b));
  const leadP = add(P.lead(0xd23a2a)), leadN = add(P.lead(0x1a1d1b));
  const cmpNew = add(P.demoWheel(M, { wear: 0 })), cmpWorn = add(P.demoWheel(M, { wear: 0.85 }));
  const balWheel = add(P.demoWheel(M));
  const weight = P.balanceWeight(PM); balWheel.userData.spin.add(weight); weight.position.set(0, 0.2, 0.095);
  const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.5, 16), PM.steel); shaft.rotation.x = Math.PI / 2; balWheel.add(shaft);
  for (const o of [cmpNew, cmpWorn, balWheel]) ownMaterials(o);
  const pads = add(P.padPair());
  const engDrip = add(P.drip(0x3a2a0c, 0.01)), shockDrip = add(P.drip(0x2b2008, 0.011));
  const spray = add(P.waterSpray());
  const bumps = [add(P.roadBump()), add(P.roadBump())];
  const rings = add(P.positionRings()), toe = add(P.toeLines());
  const horn = add(P.pulseRings(3)); horn.position.copy(A.horn).add(V(0.12, 0, 0)); horn.rotation.y = Math.PI / 2;
  const scan = add(P.scanPlane());
  const sidewall = new THREE.Mesh(new THREE.TorusGeometry(0.27, 0.006, 8, 96), new THREE.MeshBasicMaterial({ color: 0x00c47f, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
  add(sidewall); sidewall.position.set(FLW[0], FLW[1], FLW[2] + 0.11);
  const levelMark = new THREE.Mesh(new THREE.BoxGeometry(0.003, 0.003, 0.14), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false }));
  add(levelMark);
  const pulse = P.glowSprite(0x00c47f, 0.22); add(pulse);
  const heatGlow = P.glowSprite(0xff8a3a, 0.9); add(heatGlow); heatGlow.position.set(1.7, 0.56, -0.06);

  // groups that heave with the suspension (everything sprung)
  const sprung = [car.userData.body, R.bay, R.cabin, R.harnessGroup, R.lines, R.xrayGroup];
  const floor = W.studio.floor || scene.getObjectByName("floor");
  const floorMap = floor.material.map;
  const engineSkin = []; R.engine.traverse(o => { if (o.isMesh && !o.material.isShaderMaterial) { let p = o, keep = false; while (p) { if (p === R.internals || p === R.oilFilter || p.name === "belt") keep = true; p = p.parent; } if (!keep) engineSkin.push(o); } });
  const airEl = []; R.airElement.traverse(o => o.isMesh && airEl.push(o));
  const dirty = new THREE.Color(0x5a4426);
  for (const o of airEl) o.userData.c0 = o.material.color.clone();
  const resList = { coolant: R.coolantRes, brake: R.brakeRes, transmission: null, ps: R.psRes, washer: R.washerRes };
  const keyLight = W.studio.key, baseExposure = W.renderer.toneMappingExposure;

  // word-cued moments
  const T = {
    s01: g0("s01"), s02: g0("s02"), s03: g0("s03"), s04: g0("s04"), s05: g0("s05"), s06: g0("s06"), s07: g0("s07"), s08: g0("s08"), s09: g0("s09"), s10: g0("s10"),
    wCoolant: wordAt("s06", 1, "coolant"), wBrake: wordAt("s06", 1, "brake fluid"), wTrans: wordAt("s06", 1, "transmission"), wPS: wordAt("s06", 1, "power steering"), wWasher: wordAt("s06", 1, "washer"),
  };

  function wheelsSpin(t) { // continuous wheel angle for the driving moments
    const v = 7.0; // rad/s, slow roll
    return -t * v;
  }

  function renderAt(t) {
    const L = (sid) => t - g0(sid);
    // ------------- defaults
    let exposure = baseExposure, bonnet = 0, xray = 0, ghostEng = 1, oil = 0, beltF = 0, cool = 0, coolSpeed = 1, heat = 0, fan = 0;
    let filterDrop = 0, filterGlow = 0, lid = 0, elem = 0, dirt = 0, leak = -1;
    let spin = 0, flGhost = 1, toeK = 0, toeAng = 0, lift = 0, ringK = 0, sprayK = 0, gaugeK = 0, gaugeNeedle = 0, treadK = 0, cmpK = 0, sideK = 0, balK = 0, balWob = 0, weightK = 0;
    let clampK = 0, discSpin = 0, pedal = 0, bflow = 0, padsK = 0, brakeResK = 0;
    let testerK = 0, testerProg = 0, testerLabel = "READY", harnessK = 0, lampK = 0, indK = 0, hornK = 0, wiper = 0, batGlow = 0, netK = 0, cluster = {};
    let resGlow = { coolant: 0, brake: 0, ps: 0, washer: 0, trans: 0 }, coolLevel = 0.7, coolFresh = 0, markK = 0;
    let drive = 0, floorK = 1, bumpOn = 0, under = {}, rustK = 0, shockLeak = -1, scanK = 0, scanX = 0, pulseK = 0, pulsePos = V(0, 0, 0);
    let keyK = 1, scanning = false, obs = 0;

    // ------------- s01 opening: lights come up, a scan passes through the car
    if (t < T.s02) {
      const l = L("s01");
      exposure = baseExposure * ease.out(lin(l, 0, 2.6));
      // a scan line passes rear to front leaving the X-ray behind it, holds, then passes back
      if (l > 3.0 && l < 11.0) { scanX = l < 7.4 ? lerp(-2.75, 2.75, ease.io(lin(l, 3.0, 6.4))) : lerp(2.75, -2.75, ease.io(lin(l, 8.0, 10.9))); scanK = env(l, 3.0, 11.0, 0.4, 0.3) * (scanX > -2.7 && scanX < 2.7 ? 1 : 0.0); scanning = true; }
      bonnet = 0.0;
    }
    // ------------- s02 engine
    if (t >= T.s02 - 0.6 && t < T.s03) {
      const l = L("s02");
      bonnet = 1.12 * ease.io3(lin(l, 0.6, 2.8)) * (1 - ease.io3(lin(l, 31.0, 32.8)));
      ghostEng = 1 - 0.72 * env(l, 3.2, 7.4, 0.6, 0.6);
      oil = env(l, 3.4, 7.4, 0.5, 0.6) + 0.6 * env(l, 8.0, 11.8, 0.5, 0.5);
      // filter: unscrew, drop away, a new one rises in
      const out = ease.io(lin(l, 8.4, 9.4)), back = ease.io(lin(l, 10.0, 11.0));
      filterDrop = out * (1 - back); filterGlow = 0.75 * env(l, 10.0, 12.2, 0.4, 0.6);
      lid = ease.io(lin(l, 12.7, 13.4)) * (1 - ease.io(lin(l, 16.0, 16.6)));
      elem = ease.io(lin(l, 13.3, 14.1)) * (1 - ease.io(lin(l, 15.5, 16.2)));
      dirt = ease.io(lin(l, 13.8, 14.6));
      obs = env(l, 7.5, 12.2, 0.5, 0.5); // cut away the radiator and washer bottle to see the filter
      beltF = env(l, 17.2, 20.8, 0.5, 0.5);
      leak = l >= 18.6 && l < 21.4 ? l - 18.6 : -1;
      xray = env(l, 7.0, 31.4, 0.7, 0.8);
      if (l > 21.4) ghostEng = 1 - 0.6 * env(l, 22.4, 30.0, 0.8, 0.8);
    }
    // ------------- s03 tyres
    if (t >= T.s03 && t < T.s04) {
      const l = L("s03");
      sprayK = env(l, 2.8, 6.8, 0.5, 0.5);
      gaugeK = env(l, 7.3, 9.6, 0.35, 0.35); gaugeNeedle = ease.out(lin(l, 7.8, 8.8)) * 0.62;
      cmpK = env(l, 9.6, 11.8, 0.35, 0.4); treadK = cmpK;
      sideK = env(l, 11.9, 13.6, 0.3, 0.4);
      xray = Math.max(env(l, 15.2, 18.9, 0.6, 0.5), env(l, 23.0, 27.9, 0.6, 0.6));
      toeK = env(l, 15.6, 19.0, 0.5, 0.4); toeAng = 0.07 * (1 - ease.io3(lin(l, 16.8, 18.2)));
      balK = env(l, 19.0, 22.8, 0.35, 0.4); weightK = ease.out(lin(l, 20.6, 21.0)); balWob = 1 - ease.io(lin(l, 21.0, 21.9));
      ringK = env(l, 23.2, 27.8, 0.5, 0.5); lift = 0.05 * env(l, 23.8, 27.4, 0.6, 0.6);
      flGhost = 1 - 0.88 * ease.io(lin(l, 32.4, 34.2));
      spin = drive > 0 ? 0 : 0;
    }
    // ------------- s04 brakes
    if (t >= T.s04 && t < T.s05) {
      const l = L("s04");
      flGhost = 0.12 + 0.88 * ease.io(lin(l, 31.6, 33.4)) * 0;
      if (l > 31.8) flGhost = 0.12 + 0.88 * ease.io(lin(l, 31.8, 33.4));
      clampK = Math.max(ease.io(lin(l, 7.0, 7.5)) * (1 - ease.io(lin(l, 10.6, 11.0))), 0);
      pedal = ease.io(lin(l, 5.9, 6.6)) * (1 - ease.io(lin(l, 10.4, 11.0)));
      bflow = env(l, 6.2, 11.0, 0.5, 0.5);
      xray = env(l, 5.0, 9.6, 0.5, 0.5) + env(l, 17.6, 22.0, 0.5, 0.5);
      padsK = env(l, 12.4, 17.6, 0.4, 0.4);
      brakeResK = env(l, 18.4, 21.6, 0.4, 0.4);
      // pulse to the battery at the end
      pulseK = env(l, 31.4, 33.63, 0.3, 0.3);
      pulsePos = V(FLW[0], 0.5, 0.74).lerp(A.terminals, ease.io(lin(l, 31.4, 33.4)));
      bonnet = 1.12 * ease.io3(lin(l, 31.8, 33.6));
    }
    // ------------- s05 battery and electrical
    if (t >= T.s05 && t < T.s06) {
      const l = L("s05");
      // timed to the voice: condition 5.7, terminals 6.3, connections 7.2, functions 9.4,
      // lights 11.1, indicators 11.6, horn 12.3, wipers 12.8
      bonnet = 1.12 * (1 - ease.io3(lin(l, 8.4, 9.6)));
      if (l > 26.5) bonnet = 1.12 * ease.io3(lin(l, 26.6, 28.4));
      testerK = env(l, 3.4, 8.6, 0.4, 0.4); testerProg = lin(l, 4.6, 5.8); testerLabel = testerProg >= 1 ? "CONDITION" : "TESTING";
      xray = env(l, 8.8, 21.0, 0.6, 0.8);
      harnessK = env(l, 9.3, 14.0, 0.5, 0.5);
      lampK = env(l, 10.9, 14.0, 0.3, 0.5);
      indK = env(l, 11.5, 12.9, 0.1, 0.1) * (Math.sin((l - 11.5) * Math.PI * 2 / 0.7) > 0 ? 1 : 0.0);
      hornK = env(l, 12.2, 13.4, 0.2, 0.3);
      wiper = l > 12.7 && l < 14.3 ? Math.sin(lin(l, 12.7, 14.3) * Math.PI * 2) : 0;
      batGlow = env(l, 14.2, 17.4, 0.4, 0.4);
      netK = env(l, 17.2, 21.0, 0.5, 0.5);
      cluster = { eng: l > 22.6 ? 1 : 0, bat: l > 23.4 ? 1 : 0, abs: l > 24.2 ? 1 : 0, beam: l > 21.6 ? 1 : 0 };
    }
    // ------------- s06 fluids and cooling
    if (t >= T.s06 && t < T.s07) {
      const l = L("s06");
      bonnet = 1.12 * (1 - ease.io3(lin(l, 34.4, 36.4)));
      const cue = (w) => env(t, w - 0.1, w + 1.6, 0.25, 0.5);
      resGlow = { coolant: cue(T.wCoolant), brake: cue(T.wBrake), trans: cue(T.wTrans), ps: cue(T.wPS), washer: cue(T.wWasher) };
      xray = env(l, 13.4, 24.6, 0.6, 0.6);
      cool = env(l, 14.0, 24.4, 0.6, 0.6) + env(l, 29.6, 31.4, 0.3, 0.4); coolSpeed = l > 29 ? 3.2 : 1;
      heat = env(l, 16.0, 24.2, 0.8, 0.8); fan = l;
      markK = env(l, 25.2, 26.8, 0.2, 0.3);
      coolLevel = l < 26.6 ? 0.55 : l < 28.0 ? lerp(0.55, 0.85, ease.io(lin(l, 26.7, 27.8))) : l < 29.0 ? lerp(0.85, 0.08, ease.io(lin(l, 28.0, 28.7))) : lerp(0.08, 0.85, ease.io(lin(l, 28.75, 29.5)));
      coolFresh = lin(l, 28.75, 29.5);
    }
    // ------------- s07 underneath
    if (t >= T.s07 && t < T.s08) {
      const l = L("s07");
      bumpOn = 1;
      xray = env(l, 2.0, 29.6, 0.8, 1.0);
      floorK = 1 - env(l, 10.4, 17.2, 0.6, 0.6);
      const cue = (a, b) => env(l, a, b, 0.25, 0.4);
      under = { shock: cue(11.0, 13.0) + cue(23.0, 28.6), spring: cue(11.6, 13.4), bush: cue(12.6, 14.4), joint: cue(13.2, 15.0), rack: cue(14.0, 16.4), boot: cue(14.8, 16.8) };
      under.stress = env(l, 17.4, 22.2, 0.4, 0.5);
      shockLeak = l >= 23.4 && l < 29.0 ? l - 23.4 : -1;
      rustK = env(l, 25.0, 29.4, 0.4, 0.6);
    }
    // ------------- s08: the car is small in a darker room while the graphics talk
    if (t >= T.s08 && t < T.s09) {
      const l = L("s08");
      exposure = baseExposure * (1 - 0.55 * env(l, 2.5, 40.2, 1.5, 1.6));
    }
    if (t >= T.s10) exposure = baseExposure * (1 - ease.io(lin(t - T.s10, 0.0, 1.4)));

    drive = driveAt(t); const dist = distAt(t);
    const [, tx, ty, tz, az, el, cd, fov] = camAt(t);
    camera.fov = fov; camera.updateProjectionMatrix();
    camera.position.set(tx + Math.cos(el) * Math.cos(az) * cd, ty + Math.sin(el) * cd, tz + Math.cos(el) * Math.sin(az) * cd);
    camera.lookAt(tx, ty, tz);

    // ------------- apply: skin
    W.renderer.toneMappingExposure = Math.max(0.0001, exposure);
    R.bonnet.rotation.z = bonnet;
    setXray(W, clamp(xray));
    R.bay.visible = bonnet > 0.02 || xray > 0.03;
    setScan(W, scanning ? scanX : null);
    if (scanning) { R.xray[0].uniforms.uOpacity.value = 1; R.xray[1].uniforms.uOpacity.value = 1; R.xrayGroup.visible = true; R.bay.visible = true; }
    for (const o of engineSkin) { const m = o.material; if (m.userData.op0 === undefined) { m.userData.op0 = m.opacity; m.userData.tr0 = m.transparent; } m.opacity = m.userData.op0 * ghostEng; setTransparent(m, m.userData.tr0 || ghostEng < 0.999); m.depthWrite = ghostEng > 0.6; if (m.emissive) { m.userData.e0 ??= m.emissive.clone(); m.emissive.copy(m.userData.e0).lerp(MINT, 0.35 * (1 - ghostEng)); } }
    for (const f of R.oilFlow) { f.material.uniforms.uOpacity.value = clamp(oil); f.material.uniforms.uTime.value = t; }
    R.internals.visible = ghostEng < 0.98;
    // oil filter
    R.oilFilter.position.set(1.97 + 0.05 * filterDrop, 0.41 - 0.22 * filterDrop, 0.1 + 0.12 * filterDrop);
    R.oilFilter.rotation.set(0, filterDrop * 6, -Math.PI / 2 - 0.5);
    setLook(R.oilFilter, { glow: filterGlow, opacity: 1 - 0.9 * ease.io(lin(filterDrop, 0.6, 1.0)) });
    // air filter
    R.airLid.position.y = (R.airLid.userData.y0 ??= R.airLid.position.y) + 0.14 * lid;
    R.airElement.position.y = (R.airElement.userData.y0 ??= R.airElement.position.y) + 0.2 * elem;
    for (const o of airEl) o.material.color.copy(o.userData.c0).lerp(dirty, 0.85 * dirt);
    R.beltFlow.material.uniforms.uOpacity.value = beltF; R.beltFlow.material.uniforms.uTime.value = t;
    for (const p of Object.values(R.pulleys || {})) if (p.isObject3D) p.rotation.z = -t * 6 * (beltF > 0 ? 1 : 0);
    engDrip.userData.pose(leak, V(1.74, 0.235, 0.0), 0.003, 0.95); engDrip.visible = leak > 0;
    // cooling
    R.coolantFlow.material.uniforms.uOpacity.value = clamp(cool); R.coolantFlow.material.uniforms.uTime.value = t * coolSpeed;
    R.heat.material.opacity = 0.0; heatGlow.material.opacity = 0.55 * heat * (0.75 + 0.25 * Math.sin(t * 3));
    if (R.fanBlades) R.fanBlades.rotation.x = fan * 9;
    // reservoirs
    setLook(R.coolantRes, { glow: 0.9 * Math.max(resGlow.coolant, markK) });
    setLook(R.brakeRes, { glow: 0.9 * Math.max(resGlow.brake, brakeResK) });
    setLook(R.psRes, { glow: 0.9 * resGlow.ps });
    setLook(R.cooling, { opacity: 1 - obs });
    setLook(R.washerRes, { glow: 0.9 * resGlow.washer, opacity: 1 - obs });
    setLevel(R.coolantRes, coolLevel);
    const liq = R.coolantRes.userData.liquid; if (liq) { liq.material.emissiveIntensity = 0.35 + 0.6 * coolFresh * (1 - lin(t - T.s06, 30.5, 33)); }
    levelMark.position.set(2.0 + 0.062, 0.71 - 0.065 + 0.13 * 0.55 * 0.95, 0.35); levelMark.material.opacity = markK;
    // the transmission dipstick handle glows when named
    const trans = R.bay.getObjectByName("transDipstick"); if (trans) setLook(trans, { glow: resGlow.trans });

    // ------------- wheels, tyres, brakes
    const roll = drive > 0.001 || t < T.s04 && t > T.s03 ? 1 : 0;
    const driveAngle = -dist / DIM.r;
    for (const [k, w] of Object.entries(wheels)) {
      const s = w.position.z > 0 ? 1 : -1;
      w.userData.spin.rotation.z = driveAngle * (s > 0 ? 1 : -1);
      w.userData.brake.getObjectByName("brakeSpin").rotation.z = w.userData.spin.rotation.z;
      w.position.y = DIM.r + lift;
    }
    // suspension travel from the bumps
    let hF = 0, hR = 0, heave = 0;
    if (bumpOn) {
      const l = t - T.s07;
      // two bumps travel past (car-relative x) during each drive spell
      const bx = (a) => 6.0 - Math.max(0, dist - distAt(T.s07 + a));
      const xs = [bx(2.6), bx(18.0)];
      bumps.forEach((b, i) => { b.position.set(xs[i], 0, 0); b.visible = xs[i] > -6 && xs[i] < 6 && floorK > 0.05; });
      for (const x of xs) { hF = Math.max(hF, P.bumpH(AXLE.f - x)); hR = Math.max(hR, P.bumpH(AXLE.r - x)); }
      heave = 0.35 * (hF + hR) / 2;
    } else bumps.forEach(b => (b.visible = false));
    for (const [k, w] of Object.entries(wheels)) w.position.y += (k[0] === "F" ? hF : hR);
    for (const s of ["L", "R"]) { R.springs[s].scale.y = 1 - 0.55 * hF / 0.16 * 0.6; R.struts[s].children.find(c => c.name === "rod").position.y = 0.1 - hF * 0.6; }
    for (const g of sprung) if (g) g.position.y = heave;
    // floor scroll while driving
    if (floorMap) floorMap.offset.x = (dist / 6) % 1;
    floor.material.opacity = floorK; floor.material.roughness = lerp(W.look === "holo" ? 0.62 : 0.5, 0.12, sprayK); floor.material.envMapIntensity = W.look === "holo" ? lerp(0.06, 0.5, sprayK) : lerp(0.4, 1.1, sprayK); floor.visible = floorK > 0.01;
    if (W.R.contactShadow) { W.R.contactShadow.visible = floorK > 0.01; W.R.contactShadow.material.opacity = floorK; }
    // FL wheel ghosting for the dive into the brake
    setLook(wheels.FL.userData.spin, { opacity: flGhost, glow: Math.max((1 - flGhost) * 0.3, 0.5 * ringK) });
    for (const k of ["FR", "RR"]) setLook(wheels[k].userData.spin, { glow: 0.5 * ringK });
    const rlGhost = t > T.s07 + 22.6 && t < T.s08 ? env(t - T.s07, 22.8, 29.4, 0.5, 0.6) : 0;
    setLook(wheels.RL.userData.spin, { glow: Math.max(0.5 * ringK, 0.3 * rlGhost), opacity: 1 - 0.85 * rlGhost });
    // tyre checks
    gauge.visible = gaugeK > 0.01; gauge.position.set(FLW[0] + 0.12, FLW[1] - 0.16 + 0.15 * (1 - gaugeK), FLW[2] + 0.17); gauge.rotation.set(0, 0.25, -0.35);
    gauge.userData.dial.draw(gaugeNeedle);
    cmpNew.visible = cmpWorn.visible = cmpK > 0.01;
    cmpNew.position.set(0.95, DIM.r, 2.6); cmpWorn.position.set(1.75, DIM.r, 2.6);
    cmpNew.userData.spin.rotation.z = 0.3; cmpWorn.userData.spin.rotation.z = 0.3;
    for (const [i, g] of tread.entries()) {
      g.visible = treadK > 0.01;
      const base = i === 0 ? cmpNew : cmpWorn, depth = i === 0 ? 0.0085 : 0.0013;
      g.position.set(base.position.x, DIM.r * 2 + 0.002 + 0.08 * (1 - ease.out(treadK)), 2.6 - 0.005);
      g.userData.probe.position.y = 0.015 - depth * 1.2;
      g.userData.scale.position.y = 0.15 + (i === 0 ? 0.0 : -0.02);
    }
    sidewall.material.opacity = 0.9 * sideK;
    spray.userData.pose(t, V(FLW[0], 0.0, FLW[2]), sprayK);
    // alignment
    toe.visible = toeK > 0.01; toe.userData.mat.opacity = 0.9 * toeK; toe.userData.ref.opacity = 0.35 * toeK;
    for (const [k, w] of Object.entries(wheels)) {
      const s = w.position.z > 0 ? 1 : -1, front = k[0] === "F";
      const a = front ? toeAng * s : 0;
      w.rotation.y = (s < 0 ? Math.PI : 0) + a;
      const l = toe.userData.lines[k], r = toe.userData.lines[k + "ref"];
      const d = front ? 1.0 : -1.0; // each line points out from its wheel, along where the wheel is aimed
      l.position.set(w.position.x + Math.cos(a) * d, 0.012, w.position.z - Math.sin(a) * d); l.rotation.y = a;
      r.position.set(w.position.x + d, 0.01, w.position.z);
    }
    rings.userData.mat.opacity = 0.85 * ringK;
    // balancing
    balWheel.visible = balK > 0.01; balWheel.position.set(1.35, 0.6, 3.2);
    balWheel.userData.spin.rotation.z = -t * 14;
    balWheel.rotation.set(Math.sin(t * 14) * 0.05 * balWob, Math.cos(t * 14) * 0.03 * balWob, 0);
    weight.visible = weightK > 0.01; weight.scale.setScalar(Math.max(0.001, weightK)); weight.material.emissiveIntensity = 0.8 * env(t - T.s03, 20.6, 22.6, 0.1, 0.6);
    // brakes (the +z front wheel)
    const br = wheels.FL.userData.brake;
    for (const n of ["padIn", "padOut"]) { const p = br.getObjectByName(n); const s = n === "padOut" ? 1 : -1; p.position.z = s * lerp(0.026, 0.0198, clampK); }
    if (t >= T.s04 && t < T.s05) {
      const l = t - T.s04;
      const w = l < 7.0 ? l * 9 : 7.0 * 9 + (1 - Math.exp(-(l - 7.0) * 1.6)) / 1.6 * 9; // slows when the pads clamp
      br.getObjectByName("brakeSpin").rotation.z = -w * (l < 11 ? 1 : 1);
      if (l > 11) br.getObjectByName("brakeSpin").rotation.z = -(7.0 * 9 + 9 / 1.6) - (l - 11) * 2.2;
    }
    setLook(br.getObjectByName("caliper"), { glow: 0.5 * clampK });
    R.pedal.rotation.z = 0.25 + 0.35 * pedal;
    for (const [k, f] of Object.entries(R.brakeFlow)) { f.material.uniforms.uOpacity.value = bflow; f.material.uniforms.uTime.value = t; }
    R.lines.visible = xray > 0.05;
    pads.visible = padsK > 0.01; pads.position.set(1.35, 0.33 + 0.06 * (1 - ease.out(padsK)), 1.25); pads.rotation.set(0, 0, 0);
    // ------------- electrical
    tester.visible = testerK > 0.01;
    tester.position.set(1.5, 1.07 + 0.08 * (1 - ease.out(testerK)), -0.7); tester.lookAt(camera.position);
    tester.userData.screen.draw(testerProg, testerLabel);
    const tp = A.terminals.clone(); // positive terminal top (battery space +0.07 x)
    const posT = V(1.37, 0.715, -0.325), negT = V(1.23, 0.715, -0.325);
    clampP.visible = clampN.visible = leadP.visible = leadN.visible = testerK > 0.01;
    clampP.position.copy(posT).add(V(0, 0.04 + 0.12 * (1 - ease.out(testerK)), 0)); clampN.position.copy(negT).add(V(0, 0.04 + 0.12 * (1 - ease.out(testerK)), 0));
    if (testerK > 0.01) { const base = tester.position.clone().add(V(0, -0.1, 0)); leadP.userData.set(base, clampP.position.clone().add(V(0, 0.03, 0)), 0.08); leadN.userData.set(base.clone().add(V(-0.02, 0, 0)), clampN.position.clone().add(V(0, 0.03, 0)), 0.1); }
    for (const [k, f] of Object.entries(R.harness)) { f.material.uniforms.uOpacity.value = harnessK * (k === "rear" ? 0.8 : 1); f.material.uniforms.uTime.value = t; }
    for (const w of R.fullNetwork.children) { w.material.uniforms.uOpacity.value = netK; w.material.uniforms.uTime.value = t; }
    R.harnessGroup.visible = harnessK > 0.01 || netK > 0.01;
    M.drl.emissiveIntensity = (M.drl.userData.ei ??= M.drl.emissiveIntensity) * (0.6 + 1.4 * lampK);
    M.lampF.emissive.set(0xdff7ee); M.lampF.emissiveIntensity = 1.6 * lampK;
    M.amber.emissive.set(0xffa020); M.amber.emissiveIntensity = 2.5 * indK;
    horn.userData.pose(t, hornK, 0.35, 0.6);
    for (const [i, w] of R.wipers.entries()) w.rotation.z = 1.25 * Math.max(0, wiper) * (i ? 1 : 1);
    setLook(R.battery, { glow: Math.max(0.8 * batGlow, 0.35 * testerK) });
    drawCluster(R, cluster);
    const sw = R.cabin.getObjectByName("steeringWheel"); if (sw) sw.visible = !(t > T.s05 + 21.0 && t < T.s05 + 27.0);
    pulse.visible = pulseK > 0.01; pulse.position.copy(pulsePos); pulse.material.opacity = pulseK;
    // ------------- underbody
    setLook(R.struts.L, { glow: 0.8 * Math.max(under.shock || 0, under.stress || 0) }); setLook(R.struts.R, { glow: 0.8 * Math.max(under.shock || 0, under.stress || 0) });
    for (const k of ["L", "R"]) setLook(R.rearShocks[k], { glow: 0.8 * (under.shock || 0) });
    setLook(R.rack, { glow: 0.8 * (under.rack || 0) });
    if (R.cvBootL) { setLook(R.cvBootL, { glow: 0.8 * (under.boot || 0) }); setLook(R.cvBootR, { glow: 0.8 * (under.boot || 0) }); }
    R.under.traverse(o => { if (o.name === "bush") setLook(o, { glow: 0.85 * (under.bush || 0) }); if (o.name === "ballJoint") setLook(o, { glow: 0.85 * (under.joint || 0) }); });
    for (const k of ["L", "R"]) setLook(R.springs[k], { glow: 0.6 * (under.spring || 0) });
    R.rust.visible = rustK > 0.01; setLook(R.rust, { opacity: rustK });
    shockDrip.userData.pose(shockLeak, V(AXLE.r - 0.1, 0.27, 0.66), 0.003, 1.2); shockDrip.visible = shockLeak > 0;
    // ------------- scan plane
    scan.visible = scanK > 0.01; scan.position.set(scanX, 0.72, 0); scan.userData.mat.uniforms.uOpacity.value = scanK;
    // ------------- floor motion (the road moves under a car that stays put)
    // ------------- camera
    if (!W.bloom) {
      if (W.look === "holo") W.holo = makeHolo(W, scene.children.filter(o => o.name !== "floor" && o.name !== "turntable" && !o.isLight));
      W.bloom = W.look === "holo" ? makeBloom(W.renderer) : makeBloom(W.renderer, 1920, 1080, { strength: 0.32, threshold: 0.95, film: true });
    }
    if (W.holo) W.holo.swapIn();
    W.bloom.render(scene, camera, W.renderer.toneMappingExposure, t);
    if (W.holo) W.holo.swapOut();
  }

  // project a car-space point to the 1920x1080 frame
  const tmp = new THREE.Vector3();
  function project(p) {
    tmp.copy(p).applyMatrix4(car.matrixWorld).project(camera);
    return { x: (tmp.x * 0.5 + 0.5) * 1920, y: (1 - (tmp.y * 0.5 + 0.5)) * 1080, front: tmp.z < 1 && tmp.z > -1 };
  }
  return { renderAt, project, anchors: A, wordAt };
}
