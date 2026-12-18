// Dark automotive studio: a reflection environment made of soft light strips,
// a warm key with soft shadows, a cool rim, and a dark floor with a faint grid.
import * as THREE from "../js/three.module.min.js";

export function makeRenderer(canvas, w = 1920, h = 1080) {
  const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true, powerPreference: "high-performance" });
  r.setPixelRatio(1);
  r.setSize(w, h, false);
  r.outputColorSpace = THREE.SRGBColorSpace;
  r.toneMapping = THREE.ACESFilmicToneMapping;
  r.toneMappingExposure = 1.0;
  r.shadowMap.enabled = false; // the holographic look has no cast shadows
  r.shadowMap.type = THREE.PCFSoftShadowMap;
  r.setClearColor(0x0a0a0a, 1);
  return r;
}

// environment map: a dark room with three soft strips overhead and two at the sides
export function makeEnv(renderer) {
  const s = new THREE.Scene();
  s.background = new THREE.Color(0x050605);
  const room = new THREE.Mesh(new THREE.BoxGeometry(30, 14, 30), new THREE.MeshBasicMaterial({ color: 0x0b0d0c, side: THREE.BackSide }));
  room.position.y = 5; s.add(room);
  const strip = (w, h, x, y, z, rx, ry, c = 0xffffff, k = 1) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(x, y, z); m.rotation.set(rx, ry, 0); s.add(m);
  };
  strip(14, 1.2, 0, 10, -2.2, Math.PI / 2, 0, 0xffffff, 3.2);
  strip(14, 1.2, 0, 10, 2.2, Math.PI / 2, 0, 0xffffff, 3.2);
  strip(2.2, 6, -13, 4, 0, 0, Math.PI / 2, 0xdfe9e4, 1.6);
  strip(2.2, 6, 13, 4, 0, 0, Math.PI / 2, 0xdfe9e4, 1.2);
  strip(16, 0.5, 0, 2.2, -13, 0, 0, 0x00c47f, 0.5);   // a faint mint horizon strip
  strip(16, 0.5, 0, 2.2, 13, 0, 0, 0xffffff, 0.8);
  const pm = new THREE.PMREMGenerator(renderer);
  const env = pm.fromScene(s, 0.02).texture;
  pm.dispose();
  return env;
}

function gridTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 1024;
  const x = c.getContext("2d");
  x.fillStyle = "#070908"; x.fillRect(0, 0, 1024, 1024);
  x.strokeStyle = "rgba(0,168,107,0.07)"; x.lineWidth = 2;
  for (let i = 0; i <= 1024; i += 64) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); x.beginPath(); x.moveTo(0, i); x.lineTo(1024, i); x.stroke(); }
  x.strokeStyle = "rgba(255,255,255,0.025)"; x.lineWidth = 1;
  for (let i = 0; i <= 1024; i += 16) { x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 1024); x.stroke(); x.beginPath(); x.moveTo(0, i); x.lineTo(1024, i); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(10, 10);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

function fadeTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const x = c.getContext("2d");
  const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.55, "rgba(255,255,255,0.6)"); g.addColorStop(1, "rgba(255,255,255,0)");
  x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  return new THREE.CanvasTexture(c);
}

export function buildStudio(scene, env) {
  scene.background = new THREE.Color(0x050706);
  scene.fog = new THREE.Fog(0x050706, 12, 34);
  scene.environment = env;
  const floorMat = new THREE.MeshBasicMaterial({ map: gridTexture(), color: 0xffffff, alphaMap: fadeTexture(), transparent: true }); // unlit: near-black with a faint grid
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), floorMat);
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; floor.name = "floor";
  scene.add(floor);
  const key = new THREE.DirectionalLight(0xfff4e8, 0.7);
  key.position.set(4, 9, 5); key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  Object.assign(key.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 25 });
  key.shadow.radius = 6; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02;
  scene.add(key);
  const rim = new THREE.DirectionalLight(0xcfe8ff, 0.9); rim.position.set(-6, 4, -6); scene.add(rim);
  const fill = new THREE.HemisphereLight(0x2a302d, 0x050505, 0.5); scene.add(fill);
  return { floor, key, rim, fill };
}
