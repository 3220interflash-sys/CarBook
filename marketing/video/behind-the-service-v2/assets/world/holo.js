// The holographic look: every part is drawn as glowing mint edges over a faint see-through
// fill, on a near-black floor, with bloom. The director keeps animating the ordinary
// materials (opacity for ghosting, emissive mint for highlights); just before each frame is
// drawn, those values are read and the holographic materials are swapped in, then swapped back.
import * as THREE from "../js/three.module.min.js";

const MINT_L = new THREE.Color(0x00a86b), BRIGHT_L = new THREE.Color(0x00c47f), WHITE = new THREE.Color(0xeafff6);
const MINT_G = 0.392; // linear green of the brand mint, used to read "how highlighted" a part is

function fillMaterial() {
  return new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, clipping: true,
    uniforms: { uColor: { value: MINT_L.clone() }, uK: { value: 1 }, uGlow: { value: 0 } },
    vertexShader: `#include <clipping_planes_pars_vertex>
      varying vec3 vN; varying vec3 vV;
      void main(){ vec4 mv = modelViewMatrix*vec4(position,1.0); vec4 mvPosition = mv; vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv;
      #include <clipping_planes_vertex>
      }`,
    fragmentShader: `#include <clipping_planes_pars_fragment>
      uniform vec3 uColor; uniform float uK, uGlow; varying vec3 vN; varying vec3 vV;
      void main(){
        #include <clipping_planes_fragment>
        float ln = length(vN); float f = ln > 1e-4 ? 1.0 - abs(dot(vN / ln, normalize(vV))) : 0.3;
        float a = (0.004 + 0.05 * uGlow + pow(f, 5.0) * (0.16 + 0.6 * uGlow)) * uK;
        gl_FragColor = vec4(uColor * (1.0 + 1.6 * uGlow), clamp(a, 0.0, 1.0));
      }`,
  });
}
function lineMaterial() {
  return new THREE.LineBasicMaterial({ color: MINT_L.clone(), transparent: true, opacity: 1, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: true });
}

// materials left as they are: screens and dials (textured), lamps, and the effect shaders
function keepAsIs(m, W) {
  if (!m) return true;
  if (Array.isArray(m)) return m.some(x => x.isShaderMaterial || (x.map && x.isMeshBasicMaterial));
  if (m.isShaderMaterial || m.isPointsMaterial || m.isSpriteMaterial || m.isLineBasicMaterial) return true;
  if (m.map && m.isMeshBasicMaterial) { // screens, dials and the cluster glow like a HUD: black is see-through
    if (m.blending !== THREE.AdditiveBlending) { m.blending = THREE.AdditiveBlending; m.transparent = true; m.depthWrite = false; m.needsUpdate = true; }
    return true;
  }
  return false;
}

export function makeHolo(W, roots, { edgeAngle = 24, lineK = 1.0 } = {}) {
  const entries = [], edgeCache = new Map();
  const add = (o) => {
    if (!o.isMesh || o.isInstancedMesh || o.userData.holoSkip || o.name === "floor") return;
    if (keepAsIs(o.material, W)) return;
    if (!o.geometry || !o.geometry.attributes.position || o.geometry.attributes.position.count < 3) return;
    let eg = edgeCache.get(o.geometry.uuid);
    if (!eg) { eg = new THREE.EdgesGeometry(o.geometry, edgeAngle); edgeCache.set(o.geometry.uuid, eg); }
    const lines = new THREE.LineSegments(eg, lineMaterial());
    lines.userData.holoSkip = true; lines.visible = false; lines.renderOrder = 5;
    o.add(lines);
    const m = Array.isArray(o.material) ? o.material[0] : o.material;
    entries.push({ mesh: o, fill: fillMaterial(), lines, e0: m.emissive ? m.emissive.clone() : new THREE.Color(0), ei0: m.emissiveIntensity ?? 1, orig: null });
  };
  for (const r of roots) r.traverse(add);

  const tmp = new THREE.Color();
  function glowOf(m, e) {
    if (!m.emissive) return 0;
    const g = m.emissive.g * m.emissiveIntensity - e.e0.g * e.ei0;
    return THREE.MathUtils.clamp(g / (MINT_G * 0.85), 0, 1);
  }
  return {
    entries,
    // swap the holographic materials in; call before rendering
    swapIn() {
      for (const e of entries) {
        const mm = e.mesh.material; e.orig = mm;
        const m = Array.isArray(mm) ? mm[0] : mm;
        if (!m) continue;
        const op = m.opacity ?? 1, g = glowOf(m, e);
        e.fill.uniforms.uK.value = op; e.fill.uniforms.uGlow.value = g;
        e.fill.uniforms.uColor.value.copy(MINT_L).lerp(BRIGHT_L, g);
        e.fill.clippingPlanes = m.clippingPlanes;
        e.mesh.material = e.fill;
        const lm = e.lines.material;
        tmp.copy(MINT_L).lerp(WHITE, 0.2 * g).multiplyScalar((0.42 + 1.8 * g) * lineK);
        lm.color.copy(tmp); lm.opacity = Math.min(1, op * 1.05);
        lm.clippingPlanes = m.clippingPlanes;
        e.lines.visible = op > 0.01;
      }
    },
    swapOut() { for (const e of entries) { if (e.orig) e.mesh.material = e.orig; e.lines.visible = false; e.orig = null; } },
  };
}

// --- bloom: bright parts bleed light, so the lines glow like the reference
const quadVS = `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }`;
export function makeBloom(renderer, w = 1920, h = 1080, { strength = 0.9, threshold = 0.3, film = false } = {}) {
  const opts = { type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace };
  const rtScene = new THREE.WebGLRenderTarget(w, h, { ...opts, samples: 4 });
  const levels = [2, 4, 8, 16].map(d => [new THREE.WebGLRenderTarget(w / d, h / d, opts), new THREE.WebGLRenderTarget(w / d, h / d, opts)]);
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); const qs = new THREE.Scene(); qs.add(quad); const qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  const bright = new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, uTh: { value: threshold } }, vertexShader: quadVS, toneMapped: false,
    fragmentShader: `uniform sampler2D tDiffuse; uniform float uTh; varying vec2 vUv; void main(){ vec3 c = texture2D(tDiffuse, vUv).rgb; float l = max(c.r, max(c.g, c.b)); if (!(l >= 0.0) || l > 1e4) { c = vec3(0.0); l = 0.0; } c = min(c, vec3(40.0)); gl_FragColor = vec4(c * smoothstep(uTh, uTh + 0.35, l), 1.0); }` });
  const blur = new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, uDir: { value: new THREE.Vector2() } }, vertexShader: quadVS, toneMapped: false,
    fragmentShader: `uniform sampler2D tDiffuse; uniform vec2 uDir; varying vec2 vUv;
      void main(){ vec3 s = texture2D(tDiffuse, vUv).rgb * 0.227;
        s += (texture2D(tDiffuse, vUv + uDir * 1.385).rgb + texture2D(tDiffuse, vUv - uDir * 1.385).rgb) * 0.316;
        s += (texture2D(tDiffuse, vUv + uDir * 3.231).rgb + texture2D(tDiffuse, vUv - uDir * 3.231).rgb) * 0.070;
        gl_FragColor = vec4(s, 1.0); }` });
  const comp = new THREE.ShaderMaterial({ uniforms: { tScene: { value: rtScene.texture }, t1: { value: levels[0][0].texture }, t2: { value: levels[1][0].texture }, t3: { value: levels[2][0].texture }, t4: { value: levels[3][0].texture }, uS: { value: strength }, uExp: { value: 1 }, uFilm: { value: film ? 1 : 0 }, uTime: { value: 0 } },
    vertexShader: quadVS, toneMapped: true,
    fragmentShader: `uniform sampler2D tScene, t1, t2, t3, t4; uniform float uS, uExp, uFilm, uTime; varying vec2 vUv;
      float hash(vec2 p){ p = fract(p * vec2(443.897, 441.423)); p += dot(p, p.yx + 19.19); return fract((p.x + p.y) * p.x); }
      void main(){ vec3 c = texture2D(tScene, vUv).rgb; if (!(c.r + c.g + c.b >= 0.0) || c.r + c.g + c.b > 1e4) c = vec3(0.0);
        vec3 b = texture2D(t1, vUv).rgb * 0.55 + texture2D(t2, vUv).rgb * 0.75 + texture2D(t3, vUv).rgb * 0.9 + texture2D(t4, vUv).rgb * 1.0;
        gl_FragColor = vec4((c + b * uS) * uExp, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        if (uFilm > 0.5) {
          vec3 g = gl_FragColor.rgb;
          float l = dot(g, vec3(0.299, 0.587, 0.114));
          g = mix(g, g * vec3(0.94, 1.0, 0.97) + vec3(0.0, 0.006, 0.004), smoothstep(0.5, 0.0, l)); // cool green-black shadows
          g = mix(g, g * vec3(1.03, 1.0, 0.97), smoothstep(0.45, 1.0, l));                             // slightly warm highlights
          vec2 q = vUv - 0.5; q.x *= 1.777;
          g *= mix(1.0, 0.62, smoothstep(0.35, 1.05, length(q)));                                     // vignette
          g += (hash(vUv * vec2(1920.0, 1080.0) + fract(uTime * 7.31) * 97.0) - 0.5) * 0.035;        // film grain
          gl_FragColor.rgb = g;
        }
      }` });
  const pass = (mat, target) => { quad.material = mat; renderer.setRenderTarget(target); renderer.render(qs, qc); };
  return {
    comp,
    render(scene, camera, exposure = 1, time = 0) {
      const te = renderer.toneMappingExposure;
      renderer.setRenderTarget(rtScene); renderer.render(scene, camera);
      bright.uniforms.tDiffuse.value = rtScene.texture; pass(bright, levels[0][1]);
      let src = levels[0][1];
      levels.forEach(([a, b], i) => {
        if (i > 0) { blur.uniforms.tDiffuse.value = src.texture; blur.uniforms.uDir.value.set(0, 0); pass(blur, b); }
        const W = a.width, H = a.height;
        blur.uniforms.tDiffuse.value = b.texture; blur.uniforms.uDir.value.set(1 / W, 0); pass(blur, a);
        blur.uniforms.tDiffuse.value = a.texture; blur.uniforms.uDir.value.set(0, 1 / H); pass(blur, b);
        blur.uniforms.tDiffuse.value = b.texture; blur.uniforms.uDir.value.set(0, 0); pass(blur, a);
        src = a;
      });
      comp.uniforms.uExp.value = exposure; comp.uniforms.uTime.value = time;
      renderer.toneMappingExposure = 1;
      pass(comp, null);
      renderer.toneMappingExposure = te;
    },
  };
}

// a turntable under the car: thin concentric rings and tick marks on the floor
export function turntable() {
  const g = new THREE.Group(); g.name = "turntable";
  const mat = (k) => new THREE.LineBasicMaterial({ color: MINT_L.clone().multiplyScalar(k), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const ring = (r, k, seg = 256) => { const pts = []; for (let i = 0; i <= seg; i++) { const a = i / seg * Math.PI * 2; pts.push(new THREE.Vector3(Math.cos(a) * r, 0.004, Math.sin(a) * r)); } return new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), mat(k)); };
  g.add(ring(3.1, 0.55), ring(3.3, 0.22), ring(4.4, 0.12));
  const tk = []; for (let i = 0; i < 120; i++) { const a = i / 120 * Math.PI * 2, r0 = 3.3, r1 = i % 10 === 0 ? 3.48 : 3.38; tk.push(new THREE.Vector3(Math.cos(a) * r0, 0.004, Math.sin(a) * r0), new THREE.Vector3(Math.cos(a) * r1, 0.004, Math.sin(a) * r1)); }
  g.add(new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(tk), mat(0.3)));
  // a soft mint haze on the floor under the car
  const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d");
  const gr = x.createRadialGradient(128, 128, 0, 128, 128, 128); gr.addColorStop(0, "rgba(0,168,107,0.55)"); gr.addColorStop(0.5, "rgba(0,168,107,0.16)"); gr.addColorStop(1, "rgba(0,168,107,0)");
  x.fillStyle = gr; x.fillRect(0, 0, 256, 256);
  const haze = new THREE.Mesh(new THREE.PlaneGeometry(8.5, 5.5), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0.2 }));
  haze.rotation.x = -Math.PI / 2; haze.position.y = 0.003; g.add(haze);
  g.traverse(o => { o.userData.holoSkip = true; o.renderOrder = 2; });
  return g;
}
