// Builds the whole 3D world once, then draws any moment of the film from time alone.
import * as THREE from "../js/three.module.min.js";
import { makeRenderer, makeEnv, buildStudio } from "./studio.js";
import { makeMaterials, buildCar, buildTyre, buildWheel, AXLE, DIM, topY } from "./car.js";
import { partMaterials, buildEngineBay, buildHarness, buildBrakeLines, buildCabin, buildUnderbody } from "./parts.js";
import { turntable } from "./holo.js";
import { loadCine } from "./cine.js";
export const LOOK = "cine"; // "cine": real studio light and materials; "holo": glowing mint lines
import { xrayMaterial, ownMaterials, setLook, setTransparent, MINT } from "./fx.js";

export function buildWorld(canvas) {
  const renderer = makeRenderer(canvas);
  const env = makeEnv(renderer);
  const scene = new THREE.Scene();
  const studio = buildStudio(scene, env);
  const M = makeMaterials(env), PM = partMaterials(env);
  const R = {}, A = {};

  const car = buildCar(M); scene.add(car);
  const body = car.userData.body;
  const shell = body.getObjectByName("shell");

  // split the bonnet off the shell so it can open (hinged at the windscreen end)
  {
    const g = shell.geometry, pos = g.attributes.position, nrm = g.attributes.normal, idx = g.index.array;
    const keep = [], hood = [];
    for (let i = 0; i < idx.length; i += 3) {
      const a = idx[i], b = idx[i + 1], c = idx[i + 2];
      let inHood = true;
      for (const v of [a, b, c]) {
        const x = pos.getX(v), y = pos.getY(v), ny = nrm.getY(v), z = Math.abs(pos.getZ(v));
        if (!(x > 0.97 && x < 2.2 && y > topY(x) - 0.09 && ny > 0.3 && z < 0.86)) { inHood = false; break; }
      }
      (inHood ? hood : keep).push(a, b, c);
    }
    g.setIndex(keep);
    const hg = new THREE.BufferGeometry();
    hg.setAttribute("position", pos.clone()); hg.setAttribute("normal", nrm.clone()); hg.setAttribute("color", g.attributes.color); hg.setIndex(hood);
    const hingeX = 0.97, hingeY = topY(0.97);
    hg.translate(-hingeX, -hingeY, 0);
    const hm = new THREE.Mesh(hg, M.paint); hm.castShadow = true;
    const hingeG = new THREE.Group(); hingeG.position.set(hingeX, hingeY, 0); hingeG.add(hm); hingeG.name = "bonnet";
    body.add(hingeG); R.bonnet = hingeG;
    // underside of the bonnet
    const under = new THREE.Mesh(hg, new THREE.MeshStandardMaterial({ color: 0x3a403d, roughness: 0.75, metalness: 0.2, side: THREE.BackSide }));
    hingeG.add(under);
  }

  // X-ray copies of the skin
  const xr = new THREE.Group(); xr.name = "xray";
  const xrMat = xrayMaterial(MINT, 1.0), xrGlass = xrayMaterial(MINT, 0.5);
  for (const o of [shell, body.getObjectByName("glass"), R.bonnet.children[0]]) {
    const m = new THREE.Mesh(o.geometry, o.name === "glass" ? xrGlass : xrMat);
    o.updateWorldMatrix(true, false); m.applyMatrix4(o.matrixWorld);
    xr.add(m);
  }
  car.add(xr); R.xray = [xrMat, xrGlass]; R.xrayGroup = xr;

  // the insides
  const bay = buildEngineBay(PM, R, A); car.add(bay); R.bay = bay;
  const harness = buildHarness(R, A); car.add(harness);
  const lines = buildBrakeLines(PM, R, A); car.add(lines); R.lines = lines;
  const cabin = buildCabin(PM, R, A); car.add(cabin); R.cabin = cabin;
  const under = buildUnderbody(PM, R, A); car.add(under); R.under = under;
  for (const o of [bay, cabin, under, lines]) ownMaterials(o);
  for (const k of ["FL", "FR", "RL", "RR"]) ownMaterials(car.userData.wheels[k]);

  // clipping for the scan wipe: skin kept ahead of the line, X-ray and insides behind it
  renderer.localClippingEnabled = true;
  const clipSolid = new THREE.Plane(new THREE.Vector3(1, 0, 0), 1e6), clipXray = new THREE.Plane(new THREE.Vector3(-1, 0, 0), 1e6);
  for (const m of [M.paint, M.glass, M.trim, M.chrome, M.lampF, M.lampR, M.amber, M.drl, R.bonnet.children[1].material]) m.clippingPlanes = [clipSolid];
  for (const m of [xrMat, xrGlass]) { m.clipping = true; m.clippingPlanes = [clipXray]; }
  for (const o of [bay, cabin, under, lines, harness]) o.traverse(c => { if (c.isMesh && c.material && !Array.isArray(c.material)) { if (c.material.isShaderMaterial) c.material.clipping = true; c.material.clippingPlanes = [clipXray]; } });
  const tt = turntable(); scene.add(tt); R.turntable = tt; tt.visible = LOOK === "holo";
  const camera = new THREE.PerspectiveCamera(32, 1920 / 1080, 0.02, 120);
  const W = { clipSolid, clipXray, renderer, scene, camera, studio, car, body, shell, M, PM, R, A, env, look: LOOK };
  W.ready = LOOK === "cine" ? loadCine(W) : Promise.resolve();
  return W;
}

// skin visibility: 0 solid, 1 full X-ray
// the scan wipe: x < sx shows X-ray and insides, x > sx shows the solid car (null: no wipe)
export function setScan(W, sx) {
  const on = sx !== null && sx !== undefined;
  W.clipSolid.constant = on ? -sx : 1e6; W.clipXray.constant = on ? sx : 1e6;
}
export function setXray(W, k) {
  const lamps = [W.M.lampF, W.M.lampR, W.M.amber, W.M.drl];
  const skin = [W.shell, W.body.getObjectByName("glass"), W.body.getObjectByName("roof"), ...W.body.children.filter(o => o.isMesh && !["shell", "glass", "roof"].includes(o.name) && !lamps.includes(o.material)), W.R.bonnet];
  W.M.paint.opacity = 1 - k; setTransparent(W.M.paint, k > 0.001); W.M.paint.depthWrite = k < 0.5;
  W.M.glass.opacity = 0.92 * (1 - k);
  for (const m of [W.M.trim, W.M.chrome]) { setTransparent(m, k > 0.001); m.opacity = 1 - k; }
  for (const o of skin) o.visible = k < 0.995;
  W.R.xray[0].uniforms.uOpacity.value = k; W.R.xray[1].uniforms.uOpacity.value = k;
  W.R.xrayGroup.visible = k > 0.003;
}
