// Workshop props and demonstration rigs: tools, worn-versus-healthy comparisons,
// drips, water at the contact patch, and a road bump. All posed from time by the director.
import * as THREE from "../js/three.module.min.js";
import { buildTyre, buildRim, buildBrake, DIM, AXLE } from "./car.js";
import { dotTexture, rng, MINT, BRIGHT } from "./fx.js";

const V = (x, y, z) => new THREE.Vector3(x, y, z);

function canvasTex(w, h, draw) {
  const c = document.createElement("canvas"); c.width = w; c.height = h;
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const api = { c, x: c.getContext("2d"), t, draw: (...a) => { draw(api.x, w, h, ...a); t.needsUpdate = true; } };
  return api;
}

// a dial pressure gauge: needle angle k 0..1 (no printed values)
export function pressureGauge(PM) {
  const g = new THREE.Group(); g.name = "pressureGauge";
  const dial = canvasTex(256, 256, (x, w, h, k) => {
    x.fillStyle = "#0d0f0e"; x.fillRect(0, 0, w, h);
    x.strokeStyle = "#1f2421"; x.lineWidth = 6; x.beginPath(); x.arc(128, 128, 120, 0, 7); x.stroke();
    for (let i = 0; i <= 40; i++) {
      const a = Math.PI * 0.75 + (i / 40) * Math.PI * 1.5, r0 = i % 5 ? 96 : 84;
      x.strokeStyle = i > 22 && i < 30 ? "#00C47F" : "#8A948E"; x.lineWidth = i % 5 ? 2 : 4;
      x.beginPath(); x.moveTo(128 + Math.cos(a) * r0, 128 + Math.sin(a) * r0); x.lineTo(128 + Math.cos(a) * 108, 128 + Math.sin(a) * 108); x.stroke();
    }
    const a = Math.PI * 0.75 + k * Math.PI * 1.5;
    x.strokeStyle = "#ffffff"; x.lineWidth = 5; x.beginPath(); x.moveTo(128, 128); x.lineTo(128 + Math.cos(a) * 92, 128 + Math.sin(a) * 92); x.stroke();
    x.fillStyle = "#00A86B"; x.beginPath(); x.arc(128, 128, 10, 0, 7); x.fill();
  });
  dial.draw(0);
  const caseM = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.055, 0.03, 48), PM.darkMetal);
  caseM.rotation.x = Math.PI / 2; g.add(caseM);
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.05, 48), new THREE.MeshBasicMaterial({ map: dial.t, toneMapped: false }));
  face.position.z = 0.0155; g.add(face);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.053, 0.004, 8, 48), PM.steel); ring.position.z = 0.016; g.add(ring);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.09, 12), PM.steel); neck.position.set(0, -0.09, 0); g.add(neck);
  const chuck = new THREE.Mesh(new THREE.CylinderGeometry(0.011, 0.009, 0.03, 16), PM.steel); chuck.position.set(0, -0.145, 0); g.add(chuck);
  g.userData.dial = dial;
  return g;
}

// pen-style tread depth gauge: probe extension k 0..1
export function treadGauge(PM) {
  const g = new THREE.Group(); g.name = "treadGauge";
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.11, 16), PM.steel); body.position.y = 0.075; g.add(body);
  const foot = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.006, 0.014), PM.steel); foot.position.y = 0.018; g.add(foot);
  const scale = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.06, 12), new THREE.MeshStandardMaterial({ color: 0x00a86b, emissive: 0x00a86b, emissiveIntensity: 0.6 }));
  scale.position.y = 0.15; g.add(scale);
  const probe = new THREE.Mesh(new THREE.CylinderGeometry(0.0022, 0.0022, 0.03, 8), PM.steel); probe.position.y = 0.0; g.add(probe);
  g.userData.probe = probe; g.userData.scale = scale;
  return g;
}

// handheld battery tester with a screen and two clamps on leads
export function batteryTester(PM) {
  const g = new THREE.Group(); g.name = "batteryTester";
  const screen = canvasTex(320, 200, (x, w, h, k, label) => {
    x.fillStyle = "#0a0a0a"; x.fillRect(0, 0, w, h);
    x.strokeStyle = "#1f2421"; x.lineWidth = 4; x.strokeRect(6, 6, w - 12, h - 12);
    x.fillStyle = "#8A948E"; x.font = "600 26px 'JetBrains Mono', monospace"; x.fillText("BATTERY TEST", 24, 48);
    const segs = 10; for (let i = 0; i < segs; i++) { x.fillStyle = i < Math.round(k * segs) ? "#00C47F" : "#1f2421"; x.fillRect(24 + i * 27, 80, 22, 40); }
    x.fillStyle = k >= 1 ? "#00C47F" : "#ffffff"; x.font = "700 30px 'JetBrains Mono', monospace"; x.fillText(label || "TESTING", 24, 165);
  });
  screen.draw(0, "READY");
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.2, 0.035), new THREE.MeshStandardMaterial({ color: 0x1a1d1b, roughness: 0.6 }));
  g.add(body);
  const bez = new THREE.Mesh(new THREE.BoxGeometry(0.135, 0.205, 0.03), new THREE.MeshStandardMaterial({ color: 0x00a86b, roughness: 0.5 })); bez.position.z = -0.004; g.add(bez);
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.105, 0.066), new THREE.MeshBasicMaterial({ map: screen.t, toneMapped: false }));
  scr.position.set(0, 0.045, 0.0185); g.add(scr);
  g.userData.screen = screen;
  return g;
}
export function clamp3D(PM, color) {
  const g = new THREE.Group();
  const m = new THREE.MeshStandardMaterial({ color, roughness: 0.5 });
  const a = new THREE.Mesh(new THREE.BoxGeometry(0.018, 0.06, 0.022), m); a.position.set(-0.012, 0, 0); a.rotation.z = 0.12;
  const b = a.clone(); b.position.x = 0.012; b.rotation.z = -0.12;
  const jaw = new THREE.Mesh(new THREE.BoxGeometry(0.04, 0.012, 0.02), PM.copper); jaw.position.y = -0.034;
  g.add(a, b, jaw);
  return g;
}

// a lead between two moving points: rebuilt cheaply each frame
export function lead(color) {
  const mat = new THREE.MeshStandardMaterial({ color, roughness: 0.55 });
  const m = new THREE.Mesh(new THREE.BufferGeometry(), mat);
  m.userData.set = (a, b, sag = 0.12) => {
    const mid = a.clone().lerp(b, 0.5); mid.y -= sag;
    const c = new THREE.CatmullRomCurve3([a, a.clone().lerp(mid, 0.5).add(V(0, -sag * 0.3, 0)), mid, b.clone().lerp(mid, 0.5).add(V(0, -sag * 0.3, 0)), b]);
    m.geometry.dispose(); m.geometry = new THREE.TubeGeometry(c, 40, 0.0045, 6, false);
  };
  return m;
}

// standalone demonstration wheel (tyre + rim, optional brake), spinning about z
export function demoWheel(M, opts = {}) {
  const g = new THREE.Group();
  const spin = new THREE.Group(); spin.add(buildTyre(M, opts), buildRim(M)); g.add(spin);
  g.userData.spin = spin;
  return g;
}
// a balancing weight clipped to the rim lip
export function balanceWeight(PM) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.016, 0.012), new THREE.MeshStandardMaterial({ color: 0xc8cdca, metalness: 0.8, roughness: 0.3, emissive: 0x00a86b, emissiveIntensity: 0.0 }));
  return m;
}

// healthy and worn brake pads for a side-by-side
export function padPair() {
  const g = new THREE.Group(); g.name = "padPair";
  const friction = new THREE.MeshStandardMaterial({ color: 0x3b3430, roughness: 0.92 });
  const back = new THREE.MeshStandardMaterial({ color: 0x8a908d, metalness: 0.8, roughness: 0.35 });
  const make = (thick) => {
    const p = new THREE.Group();
    const s = new THREE.Shape(); s.moveTo(-0.075, -0.02); s.quadraticCurveTo(0, -0.04, 0.075, -0.02); s.lineTo(0.068, 0.03); s.quadraticCurveTo(0, 0.045, -0.068, 0.03); s.lineTo(-0.075, -0.02);
    const fr = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: thick, bevelEnabled: false }), friction.clone()); fr.position.z = 0.006;
    const bp = new THREE.Mesh(new THREE.ExtrudeGeometry(s, { depth: 0.006, bevelEnabled: false }), back);
    bp.scale.set(1.08, 1.12, 1);
    p.add(fr, bp); p.userData.fr = fr;
    return p;
  };
  const healthy = make(0.018), worn = make(0.004);
  healthy.position.x = -0.1; worn.position.x = 0.1;
  g.add(healthy, worn); g.userData = { healthy, worn };
  return g;
}

// one falling drop (looped), for leaks: returns an object whose pose is set from time
export function drip(color = 0x2a1d08, size = 0.012) {
  const m = new THREE.Mesh(new THREE.SphereGeometry(size, 16, 12), new THREE.MeshPhysicalMaterial({ color, roughness: 0.1, metalness: 0.0, clearcoat: 1, transparent: true, opacity: 0.9 }));
  m.scale.y = 1.4;
  const pool = new THREE.Mesh(new THREE.CircleGeometry(1, 40), new THREE.MeshPhysicalMaterial({ color, roughness: 0.08, clearcoat: 1, transparent: true, opacity: 0.85 }));
  pool.rotation.x = -Math.PI / 2;
  const g = new THREE.Group(); g.add(m, pool);
  // t: seconds since the leak started; from: drop origin; floor y
  g.userData.pose = (t, from, floorY = 0.002, period = 1.1) => {
    const ph = (t % period) / period, fall = from.y - floorY;
    const k = Math.max(0, (ph - 0.35) / 0.65);
    m.position.set(from.x, from.y - fall * k * k, from.z);
    m.scale.setScalar(ph < 0.35 ? 0.4 + 0.6 * ph / 0.35 : 1); m.scale.y *= 1.4;
    const r = Math.min(0.09, 0.02 + t * 0.012);
    pool.position.set(from.x, floorY + 0.001, from.z); pool.scale.setScalar(r);
    g.visible = t > 0;
  };
  return g;
}

// water at the contact patch: particles thrown out along the tread grooves
export function waterSpray(count = 420) {
  const geo = new THREE.BufferGeometry();
  const pos = new Float32Array(count * 3); geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.PointsMaterial({ size: 0.022, map: dotTexture(), color: 0xd8fff0, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending });
  const pts = new THREE.Points(geo, mat); pts.frustumCulled = false;
  const r = rng(77); const seeds = []; for (let i = 0; i < count; i++) seeds.push([r(), r(), r(), r()]);
  // centre: the contact patch in world space; dir: travel direction (+x)
  pts.userData.pose = (t, centre, k) => {
    for (let i = 0; i < count; i++) {
      const [a, b, c, d] = seeds[i];
      const life = 0.9, ph = ((t * 0.9 + a) % life) / life;
      const lane = [-0.06, -0.005, 0.045][Math.floor(b * 3)] + (c - 0.5) * 0.01; // the three grooves
      const side = d < 0.5 ? -1 : 1;
      const isGroove = d > 0.25 && d < 0.75;
      let x, y, z;
      if (isGroove) { x = centre.x + 0.12 - ph * 0.5; y = centre.y + 0.004 + ph * ph * 0.02; z = centre.z + lane; }
      else { x = centre.x - 0.05 - ph * 0.35; y = centre.y + 0.01 + Math.sin(ph * Math.PI) * 0.09; z = centre.z + side * (0.12 + ph * 0.22); }
      pos[i * 3] = x; pos[i * 3 + 1] = y; pos[i * 3 + 2] = z;
    }
    geo.attributes.position.needsUpdate = true; mat.opacity = 0.75 * k; pts.visible = k > 0.002;
  };
  return pts;
}

// a road bump (speed bump profile) that slides under the car while it "drives"
export function roadBump() {
  const s = new THREE.Shape(); s.moveTo(-0.35, 0); s.quadraticCurveTo(0, 0.16, 0.35, 0); s.lineTo(-0.35, 0);
  const geo = new THREE.ExtrudeGeometry(s, { depth: 3.2, bevelEnabled: false, curveSegments: 24 }); geo.translate(0, 0, -1.6);
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: 0x1b1e1c, roughness: 0.85 }));
  m.receiveShadow = true; m.castShadow = true;
  const stripeMat = new THREE.MeshStandardMaterial({ color: 0x00a86b, emissive: 0x00a86b, emissiveIntensity: 0.3, roughness: 0.6 });
  for (let i = -3; i <= 3; i++) { const st = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.004, 0.25), stripeMat); st.position.set(0, 0.158, i * 0.45); m.add(st); }
  return m;
}
// height of the bump profile at offset dx from its centre
export const bumpH = (dx) => (Math.abs(dx) < 0.35 ? 0.16 * (1 - (dx / 0.35) ** 2) : 0);

// floor markers for tyre positions (rotation demo)
export function positionRings() {
  const g = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color: 0x00c47f, transparent: true, opacity: 0, depthWrite: false });
  for (const [x, z] of [[AXLE.f, DIM.track / 2], [AXLE.f, -DIM.track / 2], [AXLE.r, DIM.track / 2], [AXLE.r, -DIM.track / 2]]) {
    const r = new THREE.Mesh(new THREE.RingGeometry(0.36, 0.42, 64), mat); r.rotation.x = -Math.PI / 2; r.position.set(x, 0.004, z); r.renderOrder = 12; g.add(r);
  }
  g.userData.mat = mat;
  return g;
}
// thin direction lines for the alignment demo (one per wheel)
export function toeLines() {
  const g = new THREE.Group();
  const mat = new THREE.MeshBasicMaterial({ color: 0x00c47f, transparent: true, opacity: 0, depthWrite: false });
  const ref = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false });
  g.userData.lines = {};
  for (const k of ["FL", "FR", "RL", "RR"]) {
    const l = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.004, 0.03), mat); l.renderOrder = 12; g.add(l); g.userData.lines[k] = l;
    const r = new THREE.Mesh(new THREE.BoxGeometry(2.4, 0.002, 0.012), ref); r.renderOrder = 11; g.add(r); g.userData.lines[k + "ref"] = r;
  }
  g.userData.mat = mat; g.userData.ref = ref;
  return g;
}
// expanding rings (horn sound, electrical pulse)
export function pulseRings(n = 3, color = 0x00c47f) {
  const g = new THREE.Group(); const mats = [];
  for (let i = 0; i < n; i++) { const m = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }); mats.push(m); g.add(new THREE.Mesh(new THREE.RingGeometry(0.9, 1, 48), m)); }
  g.userData.pose = (t, k, size = 0.25, period = 0.9) => {
    g.children.forEach((r, i) => { const ph = ((t / period + i / n) % 1); r.scale.setScalar(0.02 + ph * size); mats[i].opacity = (1 - ph) * k * 0.9; });
    g.visible = k > 0.002;
  };
  return g;
}
// a soft heat glow sprite
export function glowSprite(color = 0xff7a3a, size = 0.5) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: dotTexture(), color, transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending }));
  s.scale.setScalar(size); return s;
}
// scan plane (a thin glowing sheet that sweeps through the car)
export function scanPlane() {
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { uOpacity: { value: 0 }, uColor: { value: new THREE.Color(0x00c47f) } },
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
    fragmentShader: `uniform float uOpacity; uniform vec3 uColor; varying vec2 vUv;
      void main(){ float e = smoothstep(0.0,0.08,vUv.y)*smoothstep(1.0,0.92,vUv.y)*smoothstep(0.0,0.06,vUv.x)*smoothstep(1.0,0.94,vUv.x);
      float grid = step(0.96, fract(vUv.x*40.0)) + step(0.96, fract(vUv.y*24.0));
      gl_FragColor = vec4(uColor, (0.05 + grid*0.25) * e * uOpacity); }`,
  });
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2.4, 1.7), mat); m.rotation.y = Math.PI / 2;
  const edge = new THREE.Mesh(new THREE.PlaneGeometry(0.01, 1.7), new THREE.MeshBasicMaterial({ color: 0x00c47f, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  edge.rotation.y = Math.PI / 2; edge.scale.set(1, 1, 1);
  const g = new THREE.Group(); g.add(m);
  g.userData.mat = mat;
  return g;
}
export { V };
