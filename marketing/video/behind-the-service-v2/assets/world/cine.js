// The cinematic look: a real photographed studio (Poly Haven HDRI, CC0) lights and reflects in
// every surface, the car stands on a polished concrete floor (Poly Haven, CC0) with soft shadows,
// and the frame gets a filmic finish (gentle bloom, grade, vignette, grain) in holo.js's bloom pass.
import * as THREE from "../js/three.module.min.js";
import { RGBELoader } from "../js/RGBELoader.js";

const url = (p) => new URL(p, import.meta.url).href;
const loadTex = (loader, p, srgb) => new Promise((res, rej) => loader.load(url(p), (t) => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; res(t); }, undefined, rej));

export async function loadCine(W, { hdri = "studio_small_09", envRotation = 0.6 } = {}) {
  const { renderer, scene } = W;
  // 1. the studio light, from a real photographed studio
  const hdr = await new Promise((res, rej) => new RGBELoader().load(url(`../hdri/${hdri}.hdr`), res, undefined, rej));
  hdr.mapping = THREE.EquirectangularReflectionMapping;
  const pm = new THREE.PMREMGenerator(renderer);
  const env = pm.fromEquirectangular(hdr).texture; pm.dispose(); hdr.dispose();
  const old = W.env;
  scene.traverse((o) => {
    if (!o.material) return;
    for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m.envMap === old || (m.isMeshStandardMaterial && !m.envMap)) { m.envMap = env; m.needsUpdate = true; }
  });
  scene.environment = env; scene.environmentRotation = new THREE.Euler(0, envRotation, 0);
  for (const m of Object.values(W.M)) if (m.envMapRotation) m.envMapRotation.set(0, envRotation, 0);
  W.env = env;

  // 2. a polished concrete floor
  const tl = new THREE.TextureLoader();
  const [dif, rough, nor] = await Promise.all([loadTex(tl, "../tex/concrete_Diffuse.jpg", true), loadTex(tl, "../tex/concrete_Rough.jpg"), loadTex(tl, "../tex/concrete_nor_gl.jpg")]);
  for (const t of [dif, rough, nor]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(16, 16); t.anisotropy = 8; }
  const floor = W.studio.floor, fade = floor.material.alphaMap;
  floor.material.dispose();
  floor.material = new THREE.MeshStandardMaterial({ map: dif, roughnessMap: rough, normalMap: nor, normalScale: new THREE.Vector2(0.6, 0.6), color: 0x141615, roughness: 0.5, metalness: 0.0, envMap: env, envMapIntensity: 0.4, alphaMap: fade, transparent: true });
  floor.receiveShadow = true;

  // 3. light: a soft key from above-front, a cool rim, shadows on
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  W.studio.key.intensity = 1.1; W.studio.key.castShadow = true;
  W.studio.rim.intensity = 0.6; W.studio.fill.intensity = 0.15;
  scene.traverse((o) => { if (o.isMesh && o !== floor && !o.material?.isShaderMaterial) { o.castShadow = true; } });
  scene.background = new THREE.Color(0x070808);
  scene.fog = new THREE.Fog(0x070808, 10, 30);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;

  // 4. the car's paint: a deep graphite metallic with a clear coat
  const p = W.M.paint;
  p.color.set(0x5d6361); p.metalness = 0.8; p.roughness = 0.3; p.clearcoat = 1; p.clearcoatRoughness = 0.035; p.envMapIntensity = 1.15;
  p.needsUpdate = true;

  // 5. real-world finishes: steel springs, and a subtler cool X-ray instead of strong mint
  scene.traverse((o) => { const m = o.material; if (m && !Array.isArray(m) && m.color && m.color.getHex() === 0x2f6b52) { m.color.set(0x3a3f3d); m.metalness = 0.85; m.roughness = 0.38; } });
  for (const xm of W.R.xray) { xm.uniforms.uColor.value.set(0x9fd8c0); xm.uniforms.uK.value *= 0.55; }

  // 6. a soft contact shadow so the car sits on the floor
  const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d");
  const g = x.createRadialGradient(128, 128, 10, 128, 128, 128); g.addColorStop(0, "rgba(0,0,0,0.85)"); g.addColorStop(0.55, "rgba(0,0,0,0.45)"); g.addColorStop(1, "rgba(0,0,0,0)");
  x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  const ao = new THREE.Mesh(new THREE.PlaneGeometry(5.6, 2.6), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
  ao.rotation.x = -Math.PI / 2; ao.position.y = 0.004; ao.renderOrder = 1; ao.name = "contactShadow";
  scene.add(ao); W.R.contactShadow = ao;
  return env;
}
