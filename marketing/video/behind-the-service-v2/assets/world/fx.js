// Shared visual effects: flowing pulses inside tubes, the see-through "X-ray" shell,
// part highlighting, seeded randomness and easing. Everything is a function of time.
import * as THREE from "../js/three.module.min.js";

export const MINT = new THREE.Color(0x00a86b), BRIGHT = new THREE.Color(0x00c47f), DEEP = new THREE.Color(0x006e47);

export function rng(seed) { // mulberry32
  let a = seed >>> 0;
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lin = (t, a, b) => clamp((t - a) / (b - a));
export const ease = {
  io: (x) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2),
  io3: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
  out: (x) => 1 - Math.pow(1 - x, 3),
  expo: (x) => (x >= 1 ? 1 : 1 - Math.pow(2, -10 * x)),
  in: (x) => x * x * x,
  sine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
};
export const lerp = (a, b, k) => a + (b - a) * k;
// switch a material's transparency (the shader differs, so it must be rebuilt when this flips)
export function setTransparent(m, on) { if (m.transparent !== on) { m.transparent = on; m.needsUpdate = true; } }
// a 0..1 envelope: rises over [a, a+r], holds, falls over [b-f, b]
export const env = (t, a, b, r = 0.4, f = 0.4) => Math.min(ease.io(lin(t, a, a + r)), 1 - ease.io(lin(t, b - f, b)));

// pulses travelling along a tube (uv.x runs along its length)
export function flowMaterial(color = BRIGHT, { repeats = 8, width = 0.35, speed = 0.6, base = 0.12 } = {}) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { uTime: { value: 0 }, uColor: { value: new THREE.Color(color) }, uOpacity: { value: 0 }, uRepeats: { value: repeats }, uWidth: { value: width }, uSpeed: { value: speed }, uBase: { value: base }, uHead: { value: 2 } },
    vertexShader: `#include <clipping_planes_pars_vertex>
      varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){ vUv = uv; vec4 mv = modelViewMatrix * vec4(position,1.0); vec4 mvPosition = mv; vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv;
      #include <clipping_planes_vertex>
      }`,
    fragmentShader: `#include <clipping_planes_pars_fragment>
      uniform float uTime, uOpacity, uRepeats, uWidth, uSpeed, uBase, uHead; uniform vec3 uColor; varying vec2 vUv; varying vec3 vN; varying vec3 vV;
      void main(){
        #include <clipping_planes_fragment>
        float u = vUv.x;
        if (u > uHead) discard;                         // the flow front (for "filling" a pipe)
        float p = fract(u * uRepeats - uTime * uSpeed);
        float pulse = smoothstep(0.0, uWidth * 0.5, p) * (1.0 - smoothstep(uWidth * 0.5, uWidth, p));
        float rim = 0.55 + 0.45 * pow(1.0 - abs(dot(vN, vV)), 1.5);
        float a = (uBase + pulse) * rim * uOpacity;
        gl_FragColor = vec4(uColor * (0.6 + pulse), a);
      }`,
  });
}

// the X-ray look: bright at grazing angles, nearly clear face-on
export function xrayMaterial(color = MINT, k = 1.0) {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    uniforms: { uColor: { value: new THREE.Color(color) }, uOpacity: { value: 0 }, uK: { value: k } },
    vertexShader: `#include <clipping_planes_pars_vertex>
      varying vec3 vN; varying vec3 vV; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0); vec4 mvPosition = mv; vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv;
      #include <clipping_planes_vertex>
      }`,
    fragmentShader: `#include <clipping_planes_pars_fragment>
      uniform vec3 uColor; uniform float uOpacity, uK; varying vec3 vN; varying vec3 vV;
      void main(){
        #include <clipping_planes_fragment>
        float fUnused = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 2.2); float e = pow(1.0 - abs(dot(normalize(vN), normalize(vV))), 4.0); gl_FragColor = vec4(uColor, clamp((0.012 + e * 0.75) * uOpacity * uK, 0.0, 1.0)); }`,
  });
}

// give an object its own materials so it can be highlighted alone
export function ownMaterials(obj) {
  obj.traverse((o) => { if (o.isMesh && o.material && !o.material.isShaderMaterial) { o.material = Array.isArray(o.material) ? o.material.map(m => m.clone()) : o.material.clone(); } });
  return obj;
}
// tint an object toward mint (k 0..1) and set its opacity (for ghosting)
export function setLook(obj, { glow = 0, opacity = 1 } = {}) {
  obj.traverse((o) => {
    if (!o.isMesh || !o.material) return;
    for (const m of Array.isArray(o.material) ? o.material : [o.material]) {
      if (m.isShaderMaterial) continue;
      if (m.userData.e0 === undefined) { m.userData.e0 = m.emissive ? m.emissive.clone() : null; m.userData.ei0 = m.emissiveIntensity ?? 1; m.userData.op0 = m.opacity; m.userData.tr0 = m.transparent; }
      if (m.emissive) { m.emissive.copy(m.userData.e0).lerp(MINT, glow); m.emissiveIntensity = lerp(m.userData.ei0, 0.85, glow); }
      const op = m.userData.op0 * opacity;
      m.opacity = op; setTransparent(m, m.userData.tr0 || op < 0.999); m.depthWrite = op > 0.6;
    }
    o.visible = opacity > 0.003;
  });
}

// a soft round particle sprite texture
export function dotTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 64;
  const x = c.getContext("2d"); const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(0.4, "rgba(255,255,255,0.55)"); g.addColorStop(1, "rgba(255,255,255,0)");
  x.fillStyle = g; x.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(c);
}

export function tubeAlong(points, r, mat, { closed = false, seg = null, radial = 10 } = {}) {
  const c = new THREE.CatmullRomCurve3(points.map(p => (p.isVector3 ? p : new THREE.Vector3(...p))), closed, "centripetal");
  const m = new THREE.Mesh(new THREE.TubeGeometry(c, seg || Math.max(16, points.length * 10), r, radial, closed), mat);
  m.userData.curve = c;
  return m;
}
