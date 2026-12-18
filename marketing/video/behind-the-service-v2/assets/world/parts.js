// Everything under the skin, built in car space (metres; +x front, +y up, +z the right-hand / driver's side).
// Generic engineering shapes only; no makes, logos or part numbers.
import * as THREE from "../js/three.module.min.js";
import { RoundedBoxGeometry } from "../js/RoundedBoxGeometry.js";
import { flowMaterial, tubeAlong, BRIGHT, MINT } from "./fx.js";
import { DIM, AXLE } from "./car.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);

export function partMaterials(env) {
  const std = (color, metalness, roughness, extra = {}) => new THREE.MeshStandardMaterial({ color, metalness, roughness, envMap: env, envMapIntensity: 0.8, ...extra });
  return {
    alu: std(0x8d9592, 0.85, 0.38),
    castIron: std(0x4b504d, 0.6, 0.6),
    darkMetal: std(0x2c312e, 0.55, 0.5),
    cover: std(0x1d211f, 0.4, 0.35),
    plastic: std(0x151816, 0.0, 0.55),
    rubber: std(0x111312, 0.0, 0.85),
    hose: std(0x161917, 0.0, 0.6),
    steel: std(0xa9b0ad, 0.9, 0.3),
    spring: std(0x2f6b52, 0.5, 0.35),
    copper: std(0x7a5a3a, 0.9, 0.35),
    battery: std(0x1b1f1d, 0.0, 0.42),
    red: std(0x8f1d1d, 0.1, 0.45),
    amberCap: std(0xb37a12, 0.1, 0.4),
    tankWall: new THREE.MeshPhysicalMaterial({ color: 0xe8eeea, metalness: 0, roughness: 0.25, transparent: true, opacity: 0.32, envMap: env, side: THREE.DoubleSide, depthWrite: false }),
    coolant: new THREE.MeshStandardMaterial({ color: 0x00c47f, emissive: 0x00a86b, emissiveIntensity: 0.45, roughness: 0.2, transparent: true, opacity: 0.85 }),
    brakeFluid: new THREE.MeshStandardMaterial({ color: 0xc9a43a, emissive: 0x6b5410, emissiveIntensity: 0.25, roughness: 0.2, transparent: true, opacity: 0.85 }),
    washer: new THREE.MeshStandardMaterial({ color: 0xd8efe6, emissive: 0x335a4a, emissiveIntensity: 0.2, roughness: 0.2, transparent: true, opacity: 0.7 }),
    oil: new THREE.MeshStandardMaterial({ color: 0x8a6a1c, emissive: 0x3a2a05, emissiveIntensity: 0.3, roughness: 0.15, transparent: true, opacity: 0.9 }),
    radiatorCore: std(0x3a403d, 0.7, 0.55),
    filterMedia: std(0xe7e2d2, 0.0, 0.9),
    filterDirty: std(0x6b6150, 0.0, 0.95),
    seat: std(0x141615, 0.0, 0.8),
    dash: std(0x101211, 0.1, 0.6),
    floorDark: std(0x0e100f, 0.2, 0.8, { side: THREE.DoubleSide }),
    rust: std(0x6a4a33, 0.2, 0.95),
  };
}

const rbox = (w, h, d, r, mat) => new THREE.Mesh(new RoundedBoxGeometry(w, h, d, 3, r), mat);
const cyl = (r, h, mat, seg = 32, axis = "y") => {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg), mat);
  if (axis === "x") m.rotation.z = Math.PI / 2; if (axis === "z") m.rotation.x = Math.PI / 2;
  return m;
};
const at = (m, x, y, z) => { m.position.set(x, y, z); return m; };
const shadows = (g) => { g.traverse(o => { if (o.isMesh && !o.material.isShaderMaterial && !o.material.transparent) { o.castShadow = true; o.receiveShadow = true; } }); return g; };

// pleated filter element: a zig-zag strip
function pleats(w, d, n, h, mat) {
  const pts = []; for (let i = 0; i <= n; i++) pts.push(new THREE.Vector2(-w / 2 + w * i / n, i % 2 ? h : 0));
  const shape = new THREE.Shape(); shape.moveTo(pts[0].x, 0);
  for (const p of pts) shape.lineTo(p.x, p.y);
  shape.lineTo(w / 2, -0.004); shape.lineTo(-w / 2, -0.004);
  const g = new THREE.ExtrudeGeometry(shape, { depth: d, bevelEnabled: false });
  g.translate(0, 0, -d / 2);
  return new THREE.Mesh(g, mat);
}

// a reservoir: translucent tank with a liquid whose level can move, MIN / MAX ticks and a cap
function reservoir(name, w, h, d, liquidMat, PM, capMat) {
  const g = new THREE.Group(); g.name = name;
  const wall = rbox(w, h, d, 0.012, PM.tankWall); g.add(wall);
  const liq = new THREE.Mesh(new RoundedBoxGeometry(w * 0.9, h, d * 0.9, 2, 0.008), liquidMat.clone());
  liq.geometry.translate(0, h / 2, 0); liq.position.y = -h / 2 + 0.004; liq.name = name + "Liquid"; g.add(liq);
  liq.userData.full = 0.92 * 0.98;
  for (const [yy, name2] of [[0.2, "min"], [0.72, "max"]]) {
    const tick = new THREE.Mesh(new THREE.BoxGeometry(w * 0.3, 0.003, 0.004), new THREE.MeshBasicMaterial({ color: 0xffffff }));
    tick.position.set(-w * 0.2, -h / 2 + h * yy, d / 2 + 0.002); tick.name = name + "_" + name2; g.add(tick);
  }
  const cap = cyl(Math.min(w, d) * 0.28, 0.025, capMat || PM.plastic); cap.position.y = h / 2 + 0.012; g.add(cap);
  g.userData = { liquid: liq, h };
  return g;
}
export function setLevel(res, k) { // k: 0 empty .. 1 full
  const liq = res.userData.liquid; liq.scale.y = Math.max(0.02, k * 0.95);
}

// ================================================================ the engine bay
export function buildEngineBay(PM, R, A) {
  const bay = new THREE.Group(); bay.name = "engineBay";
  // firewall, inner wings, strut towers and an undertray: the dark box everything sits in
  const fw = new THREE.Mesh(new THREE.PlaneGeometry(1.1, 0.62), PM.floorDark); fw.rotation.y = Math.PI / 2; at(fw, 1.08, 0.6, 0); bay.add(fw);
  for (const s of [-1, 1]) {
    const wing = new THREE.Mesh(new THREE.PlaneGeometry(1.06, 0.5), PM.floorDark); at(wing, 1.6, 0.62, s * 0.53); if (s > 0) wing.rotation.y = Math.PI; bay.add(wing); // faces inward: invisible from outside
    const tower = cyl(0.085, 0.22, PM.darkMetal, 32); at(tower, AXLE.f, 0.8, s * 0.47); bay.add(tower);
  }
  const tray = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 1.06), PM.floorDark); tray.rotation.x = -Math.PI / 2; at(tray, 1.62, 0.235, 0); bay.add(tray);

  // ---- engine (transverse four-cylinder; crank runs across the car)
  const eng = new THREE.Group(); eng.name = "engine";
  const block = rbox(0.42, 0.32, 0.56, 0.02, PM.alu); at(block, 1.7, 0.48, -0.06); block.name = "block"; eng.add(block);
  const head = rbox(0.46, 0.1, 0.58, 0.015, PM.alu); at(head, 1.7, 0.69, -0.06); eng.add(head);
  const cover = rbox(0.36, 0.07, 0.52, 0.025, PM.cover); at(cover, 1.7, 0.775, -0.06); cover.name = "camCover"; eng.add(cover);
  for (let i = 0; i < 4; i++) { const coil = rbox(0.05, 0.03, 0.06, 0.008, PM.plastic); at(coil, 1.7, 0.82, -0.27 + i * 0.14); eng.add(coil); }
  const filler = cyl(0.03, 0.025, PM.amberCap); at(filler, 1.62, 0.82, 0.13); filler.name = "oilFillerCap"; eng.add(filler);
  const pan = rbox(0.38, 0.1, 0.5, 0.02, PM.castIron); at(pan, 1.7, 0.29, -0.06); pan.name = "oilPan"; eng.add(pan);
  const plug = cyl(0.012, 0.02, PM.steel); at(plug, 1.72, 0.235, 0.0); eng.add(plug);
  // intake runners to a plenum on the firewall side, exhaust manifold on the front side
  for (let i = 0; i < 4; i++) {
    const z = -0.27 + i * 0.14;
    eng.add(tubeAlong([[1.48, 0.68, z], [1.4, 0.72, z], [1.37, 0.79, z * 0.7]], 0.022, PM.alu));
    eng.add(tubeAlong([[1.93, 0.67, z], [2.0, 0.6, z], [2.0, 0.46, z * 0.5], [1.98, 0.3, 0.0]], 0.02, PM.castIron));
  }
  const plenum = rbox(0.1, 0.08, 0.46, 0.03, PM.alu); at(plenum, 1.36, 0.8, -0.06); eng.add(plenum);
  const throttle = cyl(0.035, 0.05, PM.alu, 24, "z"); at(throttle, 1.36, 0.8, 0.2); eng.add(throttle);
  // dipstick with its handle
  eng.add(tubeAlong([[1.86, 0.36, -0.3], [1.88, 0.6, -0.31], [1.9, 0.8, -0.3]], 0.005, PM.steel));
  const dip = rbox(0.035, 0.02, 0.02, 0.006, PM.amberCap); at(dip, 1.9, 0.81, -0.3); dip.name = "oilDipstick"; eng.add(dip);
  // oil filter: a canister on the front of the block, axis pointing forward and down
  const ofG = new THREE.Group(); ofG.name = "oilFilter";
  const can = cyl(0.042, 0.1, PM.steel.clone(), 40); can.material.color.set(0x2f3a35); ofG.add(can);
  for (let i = 0; i < 18; i++) { const r = rbox(0.008, 0.02, 0.006, 0.002, PM.darkMetal); const a = i / 18 * Math.PI * 2; at(r, Math.cos(a) * 0.043, 0.035, Math.sin(a) * 0.043); r.rotation.y = -a; ofG.add(r); }
  const base = cyl(0.046, 0.012, PM.darkMetal, 40); base.position.y = -0.054; ofG.add(base);
  ofG.rotation.z = -Math.PI / 2 - 0.5; at(ofG, 1.97, 0.41, 0.1);
  eng.add(ofG); R.oilFilter = ofG; A.oilFilter = V(2.0, 0.4, 0.1);
  // gearbox on the right-hand side of the engine
  const gb = rbox(0.34, 0.3, 0.26, 0.05, PM.alu); at(gb, 1.66, 0.46, 0.35); gb.name = "gearbox"; eng.add(gb);
  eng.add(tubeAlong([[1.58, 0.6, 0.34], [1.57, 0.74, 0.33], [1.56, 0.82, 0.3]], 0.005, PM.steel));
  const tdip = rbox(0.03, 0.02, 0.02, 0.006, PM.red); at(tdip, 1.56, 0.83, 0.3); tdip.name = "transDipstick"; eng.add(tdip);
  A.transmission = V(1.56, 0.83, 0.3);

  // belt drive on the left end of the engine
  const belt = new THREE.Group(); belt.name = "beltDrive";
  const pulleys = [["crank", 1.72, 0.41, 0.075], ["wp", 1.78, 0.6, 0.055], ["alt", 1.98, 0.7, 0.045], ["idler", 1.6, 0.62, 0.035], ["ac", 1.98, 0.43, 0.05]];
  const BZ = -0.375;
  const pulleyMeshes = {};
  for (const [n, x, y, r] of pulleys) {
    const pg = new THREE.Group(); pg.name = "pulley_" + n;
    const disc = cyl(r, 0.028, PM.steel, 48, "z"); pg.add(disc);
    for (let k = 0; k < 3; k++) { const sp = rbox(r * 1.4, 0.012, 0.03, 0.004, PM.darkMetal); sp.rotation.z = k * Math.PI / 3; sp.position.z = -0.016; pg.add(sp); }
    const hubm = cyl(r * 0.3, 0.035, PM.darkMetal, 24, "z"); pg.add(hubm);
    at(pg, x, y, BZ); belt.add(pg); pulleyMeshes[n] = pg;
  }
  const alt = cyl(0.062, 0.13, PM.alu, 32, "z"); at(alt, 1.98, 0.7, BZ + 0.09); belt.add(alt);
  const acc = cyl(0.062, 0.14, PM.alu, 32, "z"); at(acc, 1.98, 0.43, BZ + 0.1); belt.add(acc);
  // the belt: a loop wrapped round the pulleys (in order round the outside)
  const loop = [];
  const order = [["crank", 1.72, 0.41, 0.075], ["ac", 1.98, 0.43, 0.05], ["alt", 1.98, 0.7, 0.045], ["wp", 1.78, 0.6, 0.055], ["idler", 1.6, 0.62, 0.035]];
  const cx = 1.81, cy = 0.55;
  for (const [, x, y, r] of order) {
    const a0 = Math.atan2(y - cy, x - cx);
    for (let k = -2; k <= 2; k++) { const a = a0 + k * 0.42; loop.push([x + Math.cos(a) * (r + 0.006), y + Math.sin(a) * (r + 0.006), BZ]); }
  }
  // keep the loop running one way round
  loop.sort((p, q) => Math.atan2(p[1] - cy, p[0] - cx) - Math.atan2(q[1] - cy, q[0] - cx));
  const beltMesh = tubeAlong(loop, 0.008, PM.rubber, { closed: true, seg: 220, radial: 6 }); beltMesh.scale.set(1, 1, 1); beltMesh.name = "belt";
  belt.add(beltMesh);
  const beltFlow = tubeAlong(loop, 0.0095, flowMaterial(BRIGHT, { repeats: 30, width: 0.3, speed: 1.0, base: 0 }), { closed: true, seg: 220, radial: 6 });
  belt.add(beltFlow);
  eng.add(belt);
  R.pulleys = pulleyMeshes; R.beltFlow = beltFlow; R.belt = belt; A.belt = V(1.6, 0.62, BZ - 0.03);

  // oil galleries: a flowing network inside the block, from the pan up through the crank to the head
  const gal = [];
  const g1 = tubeAlong([[1.74, 0.27, -0.06], [1.75, 0.34, 0.02], [1.96, 0.4, 0.1], [1.84, 0.44, 0.0], [1.72, 0.44, -0.3], [1.72, 0.44, 0.2]], 0.011, flowMaterial(0xe0b44a, { repeats: 10, speed: 0.8, base: 0.2 }));
  const g2 = tubeAlong([[1.72, 0.44, -0.3], [1.7, 0.56, -0.31], [1.7, 0.7, -0.29], [1.7, 0.72, 0.1]], 0.009, flowMaterial(0xe0b44a, { repeats: 8, speed: 0.8, base: 0.2 }));
  for (let i = 0; i < 4; i++) { const z = -0.27 + i * 0.14; gal.push(tubeAlong([[1.72, 0.44, z], [1.7, 0.52, z + 0.02], [1.7, 0.66, z], [1.7, 0.72, z]], 0.007, flowMaterial(0xe0b44a, { repeats: 4, speed: 0.8, base: 0.2 }))); }
  for (const g of [g1, g2, ...gal]) { g.renderOrder = 5; eng.add(g); }
  R.oilFlow = [g1, g2, ...gal]; A.oil = V(1.7, 0.5, -0.06);
  // ghost of the inside of the engine (pistons, crank) for "internal inspection"
  const internals = new THREE.Group(); internals.name = "internals";
  for (let i = 0; i < 4; i++) {
    const z = -0.27 + i * 0.14;
    const piston = cyl(0.04, 0.06, PM.steel, 24); at(piston, 1.7, 0.58, z); piston.name = "piston" + i; internals.add(piston);
    const rod = rbox(0.016, 0.12, 0.016, 0.004, PM.steel); at(rod, 1.7, 0.49, z); rod.name = "rod" + i; internals.add(rod);
    const bore = new THREE.Mesh(new THREE.CylinderGeometry(0.043, 0.043, 0.16, 24, 1, true), PM.tankWall); at(bore, 1.7, 0.58, z); internals.add(bore);
  }
  const crank = cyl(0.016, 0.5, PM.steel, 16, "z"); at(crank, 1.7, 0.41, -0.06); internals.add(crank);
  eng.add(internals); R.internals = internals; A.internals = V(1.7, 0.58, -0.06);
  R.engine = eng; A.engine = V(1.7, 0.8, -0.06);
  bay.add(eng);

  // ---- air intake: an air box with a lid that lifts and a pleated filter element
  const air = new THREE.Group(); air.name = "airBox";
  const abBase = rbox(0.3, 0.08, 0.22, 0.02, PM.plastic); at(abBase, 1.8, 0.78, 0.36); air.add(abBase);
  const lid = new THREE.Group(); lid.name = "airLid";
  const lidM = rbox(0.3, 0.04, 0.22, 0.018, PM.plastic); lid.add(lidM);
  for (let i = 0; i < 4; i++) { const rib = rbox(0.28, 0.008, 0.012, 0.003, PM.cover); at(rib, 0, 0.022, -0.08 + i * 0.053); lid.add(rib); }
  at(lid, 1.8, 0.84, 0.36); air.add(lid);
  const elemG = new THREE.Group(); elemG.name = "airElement";
  const frame = rbox(0.27, 0.012, 0.19, 0.004, PM.plastic); elemG.add(frame);
  const media = pleats(0.25, 0.17, 28, 0.03, PM.filterMedia.clone()); media.rotation.y = Math.PI / 2; media.position.y = 0.004; media.name = "airMedia"; elemG.add(media);
  at(elemG, 1.8, 0.825, 0.36); air.add(elemG);
  air.add(tubeAlong([[1.65, 0.8, 0.36], [1.5, 0.82, 0.3], [1.4, 0.81, 0.22]], 0.04, PM.hose));
  bay.add(air); R.airBox = air; R.airLid = lid; R.airElement = elemG; A.airFilter = V(1.8, 0.85, 0.36);

  // ---- cooling system: radiator, fan, thermostat housing, hoses and the coolant reservoir
  const cool = new THREE.Group(); cool.name = "cooling";
  const rad = new THREE.Group(); rad.name = "radiator";
  const core = rbox(0.045, 0.36, 0.9, 0.006, PM.radiatorCore.clone()); rad.add(core);
  for (const yy of [0.2, -0.2]) { const tank = rbox(0.06, 0.05, 0.92, 0.015, PM.plastic); tank.position.y = yy; rad.add(tank); }
  for (let i = 0; i < 46; i++) { const fin = new THREE.Mesh(new THREE.BoxGeometry(0.047, 0.34, 0.002), PM.alu); fin.position.z = -0.44 + i * 0.0195; rad.add(fin); }
  at(rad, 2.11, 0.5, 0); cool.add(rad); R.radiator = rad; A.radiator = V(2.11, 0.62, 0.0);
  const fanG = new THREE.Group(); fanG.name = "fan";
  const shroud = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.012, 8, 48), PM.plastic); shroud.rotation.y = Math.PI / 2; fanG.add(shroud);
  const blades = new THREE.Group(); blades.name = "fanBlades";
  for (let i = 0; i < 7; i++) { const b = rbox(0.008, 0.15, 0.05, 0.004, PM.plastic); b.geometry.translate(0, 0.08, 0); b.rotation.x = i / 7 * Math.PI * 2; b.rotation.y = 0.35; blades.add(b); }
  const motor = cyl(0.045, 0.06, PM.darkMetal, 24, "x"); fanG.add(motor, blades);
  at(fanG, 2.05, 0.5, -0.2); cool.add(fanG); R.fanBlades = blades; A.fan = V(2.05, 0.66, -0.2);
  const thermo = rbox(0.06, 0.05, 0.06, 0.012, PM.alu); at(thermo, 1.94, 0.72, -0.22); thermo.name = "thermostat"; cool.add(thermo); A.thermostat = V(1.95, 0.75, -0.22);
  const upper = [[1.95, 0.72, -0.2], [2.02, 0.71, -0.28], [2.08, 0.68, -0.36]];
  const lower = [[2.08, 0.33, 0.36], [1.98, 0.3, 0.3], [1.86, 0.34, -0.2], [1.8, 0.5, -0.33]];
  const hU = tubeAlong(upper, 0.022, PM.hose); hU.name = "hoseUpper"; cool.add(hU);
  const hL = tubeAlong(lower, 0.022, PM.hose); hL.name = "hoseLower"; cool.add(hL);
  A.hoses = V(2.02, 0.72, -0.28);
  const resC = reservoir("coolantRes", 0.12, 0.13, 0.1, PM.coolant, PM, PM.plastic); at(resC, 2.0, 0.71, 0.35); cool.add(resC);
  cool.add(tubeAlong([[2.0, 0.64, 0.35], [2.05, 0.62, 0.2], [2.08, 0.66, 0.0]], 0.006, PM.hose));
  R.coolantRes = resC; A.coolantRes = V(2.0, 0.79, 0.35);
  // the coolant circuit: water pump > block > head > thermostat > upper hose > radiator > lower hose > pump
  const loopPts = [[1.8, 0.6, -0.33], [1.74, 0.5, -0.2], [1.7, 0.52, 0.12], [1.68, 0.66, 0.1], [1.72, 0.68, -0.2], [1.94, 0.72, -0.21],
    [2.02, 0.71, -0.28], [2.09, 0.67, -0.38], [2.11, 0.62, -0.1], [2.11, 0.5, 0.2], [2.11, 0.4, 0.3], [2.09, 0.33, 0.36], [1.98, 0.3, 0.3], [1.86, 0.34, -0.2], [1.8, 0.5, -0.33]];
  const cFlow = tubeAlong(loopPts, 0.025, flowMaterial(BRIGHT, { repeats: 16, width: 0.4, speed: 0.55, base: 0.15 }), { closed: true, seg: 400 });
  cFlow.renderOrder = 6; cool.add(cFlow); R.coolantFlow = cFlow;
  // heat: a warm glow on the block that the coolant carries away
  const heat = new THREE.Mesh(new THREE.SphereGeometry(0.3, 32, 20), new THREE.MeshBasicMaterial({ color: 0xffa040, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
  heat.scale.set(0.8, 0.7, 1.1); at(heat, 1.7, 0.56, -0.06); heat.name = "heat"; cool.add(heat); R.heat = heat;
  bay.add(cool); R.cooling = cool;

  // ---- other reservoirs
  const resW = reservoir("washerRes", 0.12, 0.15, 0.12, PM.washer, PM, PM.plastic); at(resW, 2.02, 0.47, 0.36); bay.add(resW); R.washerRes = resW; A.washerRes = V(2.02, 0.56, 0.36);
  const resP = reservoir("psRes", 0.07, 0.07, 0.07, PM.oil, PM, PM.plastic); at(resP, 1.99, 0.75, -0.1); bay.add(resP); R.psRes = resP; A.psRes = V(1.99, 0.8, -0.1);
  // brake master cylinder and booster on the driver's side of the firewall, with its reservoir on top
  const booster = cyl(0.11, 0.08, PM.darkMetal, 40, "x"); at(booster, 1.13, 0.68, 0.32); bay.add(booster);
  const mc = cyl(0.025, 0.14, PM.alu, 24, "x"); at(mc, 1.24, 0.7, 0.32); bay.add(mc);
  const resB = reservoir("brakeRes", 0.09, 0.07, 0.07, PM.brakeFluid, PM, PM.amberCap); at(resB, 1.24, 0.775, 0.32); bay.add(resB); R.brakeRes = resB; A.brakeRes = V(1.24, 0.82, 0.32);
  R.masterCyl = mc;

  // ---- battery on the left, with its terminals, clamps and cables, and a fuse box
  const bat = new THREE.Group(); bat.name = "battery";
  const bcase = rbox(0.24, 0.19, 0.17, 0.012, PM.battery); bat.add(bcase);
  const btop = rbox(0.245, 0.02, 0.175, 0.006, PM.plastic); btop.position.y = 0.1; bat.add(btop);
  const posT = cyl(0.014, 0.03, PM.copper, 20); at(posT, 0.07, 0.12, 0.045); posT.name = "terminalPos"; bat.add(posT);
  const negT = cyl(0.014, 0.03, PM.steel, 20); at(negT, -0.07, 0.12, 0.045); negT.name = "terminalNeg"; bat.add(negT);
  const posC = rbox(0.04, 0.02, 0.035, 0.005, PM.red); at(posC, 0.07, 0.13, 0.045); bat.add(posC);
  const negC = rbox(0.04, 0.02, 0.035, 0.005, PM.darkMetal); at(negC, -0.07, 0.13, 0.045); bat.add(negC);
  const strap = rbox(0.26, 0.012, 0.025, 0.004, PM.darkMetal); at(strap, 0, 0.115, -0.04); bat.add(strap);
  at(bat, 1.3, 0.56, -0.37); bay.add(bat);
  R.battery = bat; A.battery = V(1.3, 0.68, -0.37); A.terminals = V(1.37, 0.69, -0.33);
  const cP = tubeAlong([[1.37, 0.69, -0.325], [1.45, 0.72, -0.3], [1.55, 0.66, -0.36], [1.75, 0.55, -0.4]], 0.009, PM.red); bay.add(cP);
  const cN = tubeAlong([[1.23, 0.69, -0.325], [1.18, 0.66, -0.25], [1.15, 0.45, -0.3]], 0.009, PM.rubber); bay.add(cN);
  const fuse = rbox(0.12, 0.06, 0.1, 0.01, PM.plastic); at(fuse, 1.27, 0.76, -0.16); fuse.name = "fuseBox"; bay.add(fuse);
  A.fuseBox = V(1.27, 0.8, -0.16);
  // horn behind the grille
  const horn = new THREE.Group(); horn.name = "horn";
  const hd = cyl(0.045, 0.025, PM.darkMetal, 32, "x"); horn.add(hd);
  const hc = cyl(0.03, 0.03, PM.red, 24, "x"); hc.position.x = 0.02; horn.add(hc);
  at(horn, 2.2, 0.44, -0.32); bay.add(horn); R.horn = horn; A.horn = V(2.22, 0.46, -0.32);

  shadows(bay);
  return bay;
}

// ================================================================ wiring harness and the electrical pulse paths
export function buildHarness(R, A) {
  const g = new THREE.Group(); g.name = "harness";
  const P = {
    head: [[1.37, 0.7, -0.33], [1.27, 0.78, -0.18], [1.5, 0.86, -0.45], [1.9, 0.78, -0.48], [2.15, 0.72, -0.58]],
    headR: [[1.27, 0.78, -0.18], [1.2, 0.86, 0.0], [1.5, 0.88, 0.45], [1.9, 0.78, 0.48], [2.15, 0.72, 0.58]],
    ind: [[1.9, 0.78, -0.48], [1.75, 0.72, -0.6], [1.66, 0.7, -0.83]],
    horn: [[1.27, 0.78, -0.18], [1.6, 0.86, -0.2], [2.1, 0.6, -0.3], [2.2, 0.46, -0.32]],
    dash: [[1.27, 0.78, -0.18], [1.08, 0.85, -0.1], [0.8, 0.86, 0.1], [0.62, 0.88, 0.37]],
    wiper: [[1.08, 0.85, -0.1], [0.96, 0.92, -0.05], [0.92, 0.95, 0.15]],
    rear: [[0.8, 0.86, 0.1], [0.7, 0.3, -0.6], [-1.0, 0.3, -0.62], [-2.0, 0.6, -0.62], [-2.18, 0.86, -0.6]],
  };
  const mats = {};
  for (const [k, pts] of Object.entries(P)) {
    const wire = tubeAlong(pts, 0.006, new THREE.MeshStandardMaterial({ color: 0x1b1e1c, roughness: 0.7 }), { seg: 120, radial: 6 });
    wire.name = "wire_" + k; g.add(wire);
    const fm = flowMaterial(BRIGHT, { repeats: 3, width: 0.25, speed: 1.4, base: 0.05 });
    const pulse = tubeAlong(pts, 0.014, fm, { seg: 120, radial: 6 }); pulse.renderOrder = 7; g.add(pulse);
    mats[k] = pulse;
  }
  // a denser ghost network: every wire in the car (for "full electrical diagnosis")
  const net = new THREE.Group(); net.name = "fullNetwork";
  const rnd = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  for (let i = 0; i < 34; i++) {
    const x0 = -2.0 + rnd() * 4.1, x1 = x0 + (rnd() - 0.5) * 1.6;
    const pts = [[x0, 0.3 + rnd() * 0.6, (rnd() - 0.5) * 1.5], [(x0 + x1) / 2, 0.3 + rnd() * 0.7, (rnd() - 0.5) * 1.6], [x1, 0.3 + rnd() * 0.6, (rnd() - 0.5) * 1.5]];
    const fm = flowMaterial(MINT, { repeats: 2, width: 0.3, speed: 0.9 + rnd(), base: 0.25 });
    const w = tubeAlong(pts, 0.004, fm, { seg: 60, radial: 5 }); net.add(w);
  }
  g.add(net);
  R.harness = mats; R.fullNetwork = net; R.harnessGroup = g;
  return g;
}

// ================================================================ brake system (lines, pedal) and the cabin
export function buildBrakeLines(PM, R, A) {
  const g = new THREE.Group(); g.name = "brakeLines";
  const mc = [1.24, 0.7, 0.32];
  const lines = {
    FL: [mc, [1.3, 0.72, 0.1], [1.4, 0.6, -0.45], [1.28, 0.45, -0.66], [1.24, 0.42, -0.72]],
    FR: [mc, [1.3, 0.66, 0.45], [1.28, 0.45, 0.66], [1.24, 0.42, 0.72]],
    RL: [mc, [1.15, 0.3, 0.1], [0.2, 0.22, -0.05], [-1.0, 0.24, -0.4], [-1.32, 0.42, -0.7]],
    RR: [mc, [1.15, 0.3, 0.12], [0.2, 0.22, 0.05], [-1.0, 0.24, 0.4], [-1.32, 0.42, 0.7]],
  };
  R.brakeFlow = {};
  for (const [k, pts] of Object.entries(lines)) {
    g.add(tubeAlong(pts, 0.004, PM.steel, { seg: 120, radial: 6 }));
    const f = tubeAlong(pts, 0.008, flowMaterial(0xe8c35a, { repeats: 2, width: 0.5, speed: 1.6, base: 0.1 }), { seg: 120, radial: 6 });
    f.renderOrder = 7; g.add(f); R.brakeFlow[k] = f;
  }
  return shadows(g);
}

export function buildCabin(PM, R, A) {
  const g = new THREE.Group(); g.name = "cabin";
  const dash = rbox(0.28, 0.16, 1.5, 0.05, PM.dash); at(dash, 0.62, 0.86, 0); g.add(dash);
  // instrument cluster facing the driver, with warning lights drawn on a canvas
  const c = document.createElement("canvas"); c.width = 512; c.height = 192;
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const cl = new THREE.Mesh(new THREE.PlaneGeometry(0.34, 0.12), new THREE.MeshBasicMaterial({ map: tex, toneMapped: false }));
  cl.rotation.order = "YXZ"; cl.rotation.y = -Math.PI / 2; cl.rotation.x = -0.35; at(cl, 0.47, 1.0, 0.37); cl.name = "cluster"; g.add(cl);
  R.cluster = { canvas: c, tex, mesh: cl }; A.cluster = V(0.47, 1.0, 0.37);
  const wheel = new THREE.Mesh(new THREE.TorusGeometry(0.18, 0.018, 12, 48), PM.dash);
  wheel.name = "steeringWheel"; wheel.rotation.y = Math.PI / 2; wheel.rotation.x = 0.0; wheel.rotation.z = 0.4; at(wheel, 0.38, 0.82, 0.37); g.add(wheel);
  for (const [x, z] of [[0.0, 0.37], [0.0, -0.37], [-0.9, 0.37], [-0.9, -0.37]]) {
    const cushion = rbox(0.5, 0.12, 0.5, 0.05, PM.seat); at(cushion, x, 0.42, z); g.add(cushion);
    const back = rbox(0.12, 0.62, 0.48, 0.05, PM.seat); back.rotation.z = 0.2; at(back, x - 0.27, 0.74, z); g.add(back);
  }
  // brake pedal
  const pedal = new THREE.Group(); pedal.name = "pedal";
  const arm = rbox(0.02, 0.3, 0.02, 0.005, PM.steel); arm.geometry.translate(0, -0.15, 0); pedal.add(arm);
  const padP = rbox(0.03, 0.08, 0.08, 0.01, PM.rubber); padP.position.y = -0.3; pedal.add(padP);
  at(pedal, 0.98, 0.7, 0.3); pedal.rotation.z = 0.25; g.add(pedal);
  R.pedal = pedal; A.pedal = V(0.92, 0.42, 0.3);
  // wipers at the base of the windscreen
  R.wipers = [];
  for (const z of [-0.45, 0.05]) {
    const w = new THREE.Group(); w.name = "wiper";
    const armW = rbox(0.5, 0.012, 0.016, 0.004, PM.plastic); armW.geometry.translate(0.25, 0, 0); w.add(armW);
    at(w, 0.92, 0.975, z); w.rotation.set(0, Math.PI / 2 + 0.05, 0); w.rotation.order = "YZX";
    g.add(w); R.wipers.push(w);
  }
  A.wipers = V(0.85, 1.0, -0.1);
  return shadows(g);
}

// draw the cluster: which lights are on (k 0..1 each)
export function drawCluster(R, lights) {
  const { canvas: c, tex } = R.cluster; const x = c.getContext("2d");
  x.fillStyle = "#050606"; x.fillRect(0, 0, c.width, c.height);
  x.strokeStyle = "rgba(0,168,107,0.6)"; x.lineWidth = 6;
  for (const cx of [128, 384]) { x.beginPath(); x.arc(cx, 110, 70, Math.PI * 0.8, Math.PI * 2.2); x.stroke(); }
  const icons = [["#ffb020", "eng"], ["#ff4433", "bat"], ["#ffb020", "abs"], ["#00c47f", "beam"]];
  icons.forEach(([col, kind], i) => {
    const k = lights[kind] || 0; if (k <= 0.01) return;
    x.globalAlpha = k; x.fillStyle = col; x.strokeStyle = col; x.lineWidth = 5;
    const cx = 106 + i * 100, cy = 100; x.lineWidth = 8; x.save(); x.translate(cx, cy); x.scale(2.2, 2.2);
    if (kind === "bat") { x.lineWidth = 3.5; x.strokeRect(-14, -9, 28, 18); x.fillRect(-9, -14, 5, 5); x.fillRect(4, -14, 5, 5); }
    else if (kind === "eng") { x.lineWidth = 3.5; x.strokeRect(-14, -8, 24, 16); x.fillRect(10, -4, 6, 8); x.fillRect(-8, -12, 10, 4); }
    else if (kind === "abs") { x.lineWidth = 3.5; x.beginPath(); x.arc(0, 0, 12, 0, Math.PI * 2); x.stroke(); x.font = "700 9px sans-serif"; x.textAlign = "center"; x.fillText("ABS", 0, 3); }
    else { x.lineWidth = 3.5; x.beginPath(); x.moveTo(-12, -8); x.lineTo(4, -8); x.quadraticCurveTo(14, 0, 4, 8); x.lineTo(-12, 8); x.stroke(); }
    x.restore();
    x.globalAlpha = 1;
  });
  tex.needsUpdate = true;
}

// ================================================================ suspension, steering and underbody
export function buildUnderbody(PM, R, A) {
  const g = new THREE.Group(); g.name = "underbody";
  R.struts = {}; R.springs = {};
  // front: MacPherson struts, lower arms with bushes and ball joints, steering rack, drive shafts with CV boots
  for (const s of [-1, 1]) {
    const k = s > 0 ? "R" : "L";
    const strut = new THREE.Group(); strut.name = "strut" + k;
    const body = cyl(0.03, 0.3, PM.darkMetal, 24); body.position.y = -0.15; strut.add(body);
    const rod = cyl(0.011, 0.24, PM.steel, 16); rod.position.y = 0.1; rod.name = "rod"; strut.add(rod);
    const seat = cyl(0.07, 0.01, PM.darkMetal, 32); seat.position.y = 0.0; strut.add(seat);
    const top = cyl(0.07, 0.03, PM.rubber, 32); top.position.y = 0.23; strut.add(top);
    at(strut, AXLE.f, 0.62, s * 0.56); strut.rotation.x = -s * 0.12; g.add(strut);
    // the coil spring: a helix between the seats (scaled to compress)
    const helix = []; for (let i = 0; i <= 180; i++) { const a = i / 180 * Math.PI * 2 * 5.5; helix.push(V(Math.cos(a) * 0.058, i / 180 * 0.22, Math.sin(a) * 0.058)); }
    const spring = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(helix), 400, 0.008, 8, false), PM.spring);
    const sp = new THREE.Group(); sp.add(spring); sp.position.y = 0.0; strut.add(sp);
    R.struts[k] = strut; R.springs[k] = sp;
    const knuckle = rbox(0.06, 0.14, 0.05, 0.015, PM.castIron); at(knuckle, AXLE.f, 0.33, s * 0.64); g.add(knuckle);
    const arm = tubeAlong([[AXLE.f - 0.02, 0.22, s * 0.66], [1.2, 0.21, s * 0.42], [1.12, 0.21, s * 0.3]], 0.016, PM.darkMetal); g.add(arm);
    const arm2 = tubeAlong([[AXLE.f - 0.02, 0.22, s * 0.66], [1.5, 0.21, s * 0.4], [1.58, 0.21, s * 0.3]], 0.016, PM.darkMetal); g.add(arm2);
    const bj = new THREE.Mesh(new THREE.SphereGeometry(0.022, 16, 12), PM.steel); at(bj, AXLE.f - 0.02, 0.22, s * 0.66); bj.name = "ballJoint"; g.add(bj);
    for (const [bx, bz] of [[1.12, 0.3], [1.58, 0.3]]) { const b = cyl(0.026, 0.05, PM.rubber, 20, "x"); at(b, bx, 0.21, s * bz); b.name = "bush"; g.add(b); }
    const tie = tubeAlong([[1.18, 0.3, s * 0.36], [1.2, 0.31, s * 0.55], [1.26, 0.33, s * 0.66]], 0.01, PM.steel); g.add(tie);
    const ts = new THREE.Mesh(new THREE.SphereGeometry(0.016, 12, 10), PM.steel); at(ts, 1.26, 0.33, s * 0.66); g.add(ts);
    // drive shaft with a bellows boot at the wheel end
    const shaft = tubeAlong([[1.62, 0.33, s * 0.3], [1.45, 0.32, s * 0.5], [AXLE.f, 0.318, s * 0.66]], 0.014, PM.steel); g.add(shaft);
    const prof = []; for (let i = 0; i <= 40; i++) { const t = i / 40; prof.push(new THREE.Vector2(0.024 + 0.014 * (1 - t) + 0.008 * Math.abs(Math.sin(t * Math.PI * 4)), t * 0.12)); }
    const boot = new THREE.Mesh(new THREE.LatheGeometry(prof, 32), PM.rubber.clone());
    boot.name = "cvBoot" + k;
    boot.rotation.x = s > 0 ? Math.PI / 2 : -Math.PI / 2; at(boot, AXLE.f + 0.01, 0.32, s * 0.6); g.add(boot);
    R["cvBoot" + k] = boot;
  }
  const rack = cyl(0.026, 0.72, PM.alu, 24, "z"); at(rack, 1.18, 0.3, 0); rack.name = "steeringRack"; g.add(rack);
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.LatheGeometry([0, 1, 2, 3, 4, 5, 6].map(i => new THREE.Vector2(0.03 + (i % 2) * 0.008, i * 0.01)), 24), PM.rubber); b.rotation.x = s * Math.PI / 2; at(b, 1.18, 0.3, s * 0.36); g.add(b); }
  R.rack = rack; A.rack = V(1.18, 0.3, 0);
  const sub = tubeAlong([[1.1, 0.2, -0.32], [1.1, 0.2, 0.32], [1.62, 0.2, 0.32], [1.62, 0.2, -0.32]], 0.025, PM.castIron, { closed: true }); g.add(sub);
  // rear: twist beam with coil springs and separate shock absorbers
  const beam = rbox(0.08, 0.08, 1.3, 0.02, PM.darkMetal); at(beam, AXLE.r + 0.08, 0.3, 0); g.add(beam);
  R.rearShocks = {};
  for (const s of [-1, 1]) {
    const k = s > 0 ? "R" : "L";
    const ta = tubeAlong([[AXLE.r, 0.32, s * 0.64], [-0.95, 0.28, s * 0.6]], 0.025, PM.darkMetal); g.add(ta);
    const tb = cyl(0.03, 0.06, PM.rubber, 20, "z"); at(tb, -0.95, 0.28, s * 0.6); g.add(tb);
    const helix = []; for (let i = 0; i <= 160; i++) { const a = i / 160 * Math.PI * 2 * 5; helix.push(V(Math.cos(a) * 0.06, i / 160 * 0.24, Math.sin(a) * 0.06)); }
    const rs = new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(helix), 360, 0.008, 8, false), PM.spring); at(rs, AXLE.r + 0.2, 0.32, s * 0.55); g.add(rs);
    const shock = new THREE.Group(); shock.name = "shock" + k;
    const sb = cyl(0.026, 0.26, PM.darkMetal, 20); sb.position.y = 0.13; shock.add(sb);
    const sr = cyl(0.01, 0.2, PM.steel, 12); sr.position.y = 0.34; shock.add(sr);
    at(shock, AXLE.r - 0.1, 0.3, s * 0.6); shock.rotation.z = 0.12; g.add(shock); R.rearShocks[k] = shock;
  }
  A.shock = V(AXLE.r - 0.1, 0.5, 0.6);
  // exhaust and fuel tank
  const ex = tubeAlong([[1.98, 0.3, 0.0], [1.7, 0.2, 0.05], [1.2, 0.19, 0.06], [0.0, 0.19, 0.08], [-1.3, 0.2, 0.25], [-1.9, 0.24, 0.3], [-2.3, 0.26, 0.4]], 0.025, PM.steel); g.add(ex);
  const cat = rbox(0.3, 0.1, 0.14, 0.04, PM.steel); at(cat, 1.1, 0.2, 0.06); g.add(cat);
  const muff = rbox(0.45, 0.16, 0.3, 0.06, PM.steel); at(muff, -1.75, 0.25, 0.3); g.add(muff);
  const tank = rbox(0.55, 0.14, 0.9, 0.05, PM.darkMetal); at(tank, -0.8, 0.27, -0.1); g.add(tank);
  A.underbody = V(-0.3, 0.2, 0.0); A.exhaust = V(0.0, 0.19, 0.08);
  // corrosion patches on the subframe and exhaust (shown only when called out)
  const rust = new THREE.Group(); rust.name = "rust";
  for (const [x, y, z, r] of [[1.6, 0.18, 0.2, 0.03], [0.3, 0.165, 0.08, 0.035], [-1.6, 0.2, 0.15, 0.04]]) { const d = new THREE.Mesh(new THREE.SphereGeometry(r, 16, 10), PM.rust); d.scale.y = 0.35; at(d, x, y, z); rust.add(d); }
  g.add(rust); R.rust = rust;
  return shadows(g);
}
