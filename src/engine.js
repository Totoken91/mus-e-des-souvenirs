import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
export { THREE };

export const E = { renderer: null, scene: null, camera: null, composer: null, bloom: null, final: null, quality: 'high', time: { value: 0 }, world: null, aniso: 4, fxmat: {} };
export const isMobile = matchMedia('(pointer:coarse)').matches || /Android|iPhone|iPad/i.test(navigator.userAgent);
try { E.quality = localStorage.getItem('musee6-q') || (isMobile ? 'medium' : 'high'); } catch (e) { /* rien */ }
export const QUAL = { high: { pr: 1.5, refl: true, label: 'HD' }, medium: { pr: 1.1, refl: false, label: 'SD' }, low: { pr: 0.75, refl: false, label: 'ÉCO' } };

/* ---------- ressources embarquées ---------- */
export function assetEl(name) { return document.getElementById('a:' + name); }
export function assetBytes(name) {
  const el = assetEl(name); if (!el) throw new Error('ressource absente : ' + name);
  const s = atob(el.textContent.trim()), a = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) a[i] = s.charCodeAt(i);
  return a;
}
const typeOf = (n) => (n.endsWith('.png') ? 'image/png' : n.endsWith('.jpg') ? 'image/jpeg' : 'image/webp');
export function assetBlob(name) { return new Blob([assetBytes(name)], { type: typeOf(name) }); }
const urls = new Map();
export function assetURL(name) { if (!urls.has(name)) urls.set(name, URL.createObjectURL(assetBlob(name))); return urls.get(name); }
const texCache = new Map();
export function assetTex(name, { srgb = false, repeat = true, aniso = true } = {}) {
  if (!texCache.has(name)) {
    texCache.set(name, (async () => {
      const bmp = await createImageBitmap(assetBlob(name), { imageOrientation: 'flipY', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
      const t = new THREE.Texture(bmp); t.flipY = false;
      t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
      if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
      if (aniso) t.anisotropy = E.aniso;
      t.needsUpdate = true; return t;
    })());
  }
  return texCache.get(name);
}

/* ---------- monde cuit ---------- */
const worldCache = new Map();
export async function loadWorld(name) {
  if (worldCache.has(name)) { const w = worldCache.get(name); worldCache.delete(name); worldCache.set(name, w); return w; }
  const J = JSON.parse(new TextDecoder().decode(assetBytes(name + '.json')));
  const st = new Blob([assetBytes(name + '.bin')]).stream().pipeThrough(new DecompressionStream('deflate'));
  const buf = await new Response(st).arrayBuffer();
  const world = { name, J, geos: {}, lms: {}, mats: new Map(), all: [] };
  for (const m of J.meshes) world.geos[m.mod + m.part] = decode(m, buf);
  await Promise.all([...new Set(J.meshes.filter((m) => m.part === 'a').map((m) => m.mod))].map(async (k) => {
    const t = await assetTex(`${name}_${k}.webp`, { repeat: false }); t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; world.lms[k] = t;
  }));
  const need = new Set();
  for (const d of Object.values(J.mats)) { if (d.tex) { need.add(d.tex); } if (d.prop) need.add(d.prop); }
  world.tex = {};
  await Promise.all([...need].map(async (k) => {
    const b = k.includes('/') ? 'p_' + k.split('/').pop().replace(/\.\w+$/, '').replace(/_diff_1k$/, '') : k;
    const o = {}; world.tex[k] = o;
    o.d = await assetTex(b + '_d.webp', { srgb: true });
    if (assetEl(b + '_n.webp')) o.n = await assetTex(b + '_n.webp');
    if (assetEl(b + '_r.webp')) o.r = await assetTex(b + '_r.webp');
    o.alpha = !!assetEl(b + '_d.webp').dataset.alpha;
  }));
  worldCache.set(name, world);
  if (worldCache.size > 4) { const [k, w] = worldCache.entries().next().value; worldCache.delete(k); disposeWorld(w); }
  return world;
}
function disposeWorld(w) {
  Object.values(w.geos).forEach((g) => g.dispose()); w.mats.forEach((m) => m.dispose());
  Object.entries(w.lms).forEach(([k, t]) => { t.dispose(); texCache.delete(`${w.name}_${k}.webp`); });
}
function decode(m, buf) {
  let o = m.off; const n = m.nv;
  const u16 = (c) => { const a = new Uint16Array(buf.slice(o, o + n * c * 2)); o += n * c * 2; for (let k = 0; k < c; k++) for (let i = 1, b = k * n; i < n; i++) a[b + i] = a[b + i] + a[b + i - 1]; return a; };
  const Q = u16(7), N = new Int8Array(buf.slice(o, o + n * 3)); o += n * 3;
  let C = null; if (m.part === 'p') { C = new Uint8Array(buf.slice(o, o + n * 3)); o += n * 3; }
  const pad = o; const I = new Int32Array(buf.slice(pad, pad + m.ni * 4)); for (let i = 1; i < I.length; i++) I[i] += I[i - 1];
  const pos = new Float32Array(n * 3), nor = new Int8Array(n * 4), u0 = new Float32Array(n * 2), u1 = new Uint16Array(n * 2);
  for (let i = 0; i < n; i++) {
    for (let k = 0; k < 3; k++) { pos[i * 3 + k] = m.lo[k] + Q[k * n + i] / 65535 * m.sc[k]; nor[i * 4 + k] = N[k * n + i]; }
    for (let k = 0; k < 2; k++) { u0[i * 2 + k] = m.ul[k] + Q[(3 + k) * n + i] / 65535 * m.us[k]; u1[i * 2 + k] = Q[(5 + k) * n + i]; }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 4, true));
  g.setAttribute('uv', new THREE.BufferAttribute(u0, 2)); g.setAttribute('luv', new THREE.BufferAttribute(u1, 2, true));
  if (C) { const c = new Uint8Array(n * 4); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) c[i * 4 + k] = C[k * n + i]; g.setAttribute('lc', new THREE.BufferAttribute(c, 4, true)); }
  g.setIndex(new THREE.BufferAttribute(n > 65535 ? new Uint32Array(I) : new Uint16Array(I), 1));
  m.groups.forEach(([, s, c], i) => g.addGroup(s, c, i)); g.userData.names = m.groups.map((x) => x[0]);
  g.computeBoundingSphere(); g.computeBoundingBox();
  return g;
}

/* matériau : lumière cuite + reflets de la vraie salle */
export const LDIR = { value: new THREE.Vector3(0.2, 1, 0.3).normalize() };
export function bakedPatch(mat, { lm, lmax, vcol, occ = 1.6, wind = 0, minL = 0 }) {
  mat.customProgramCacheKey = () => 'bk' + (lm ? 'L' : '') + (vcol ? 'V' : '') + (wind ? 'W' : '');
  mat.onBeforeCompile = (sh) => {
    sh.uniforms.uLM = { value: lm || null }; sh.uniforms.uLmax = { value: lmax }; sh.uniforms.uOcc = { value: occ }; sh.uniforms.uLdir = LDIR; sh.uniforms.uTime = E.time; sh.uniforms.uMinL = { value: minL }; sh.uniforms.uWind = { value: wind };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', `#include <common>
      ${lm ? 'attribute vec2 luv; varying vec2 vLuv;' : ''} ${vcol ? 'attribute vec4 lc; varying vec3 vLc;' : ''} uniform float uTime, uWind;`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      ${lm ? 'vLuv = luv;' : ''} ${vcol ? 'vLc = lc.rgb;' : ''}
      ${wind ? 'transformed += uWind * max(0.0, position.y - 0.4) * vec3(sin(uTime * 1.3 + position.x * 2.0 + position.z), 0.0, cos(uTime * 1.1 + position.z * 2.0)) * 0.02;' : ''}`);
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D uLM; uniform float uLmax, uOcc, uMinL; uniform vec3 uLdir; ${lm ? 'varying vec2 vLuv;' : ''} ${vcol ? 'varying vec3 vLc;' : ''}`)
      .replace('#include <lights_fragment_maps>', `
      vec3 bk = ${lm ? 'texture2D(uLM, vLuv).rgb' : 'vLc'}; bk = min(bk * bk * uLmax + uMinL, vec3(2.8));
      vec3 Lv = normalize((viewMatrix * vec4(uLdir, 0.0)).xyz);
      bk *= clamp(1.0 + 1.1 * (dot(normal, Lv) - dot(nonPerturbedNormal, Lv)) + 0.5 * (dot(normal, normalize(vViewPosition)) - dot(nonPerturbedNormal, normalize(vViewPosition))), 0.35, 1.8);
      irradiance += bk * PI;
      #ifdef USE_ENVMAP
        radiance += getIBLRadiance(geometryViewDir, geometryNormal, material.roughness) * clamp(dot(bk, vec3(0.333)) * uOcc, 0.06, 1.0);
      #endif`);
  };
  return mat;
}
const SHOW = { chochin: 1.5, fen1: 1.15, fen2: 0.8, papier: 2.4, abat: 2.2, lumi: 2.6, tube: 2.4, verriere: 2.0 }, OVER = { goldpaint: { metal: 0.45, rough: 0.38 } };
export function worldMat(w, name, modk, part) {
  const key = name + '|' + modk + part; if (w.mats.has(key)) return w.mats.get(key);
  const d = { ...w.J.mats[name], ...(OVER[name] || {}) }; let m;
  if (d.emit) { m = new THREE.MeshBasicMaterial(); const q = Math.min(1, (SHOW[name] || 3.4) / Math.max(...d.emit)); m.color.setRGB(...d.emit.map((v) => v * q)); }
  else if (d.fx) m = (E.fxmat[d.fx] || (() => new THREE.MeshBasicMaterial({ visible: false })))(d, w);
  else {
    m = new THREE.MeshStandardMaterial({ roughness: d.rough ?? 0.7, metalness: d.metal || 0 });
    const t = w.tex[d.tex || d.prop];
    if (t) {
      const rep = d.prop ? null : 1 / d.tile;
      const use = (x) => { if (!rep) return x; const c = x.clone(); c.repeat.set(rep, rep); c.needsUpdate = true; return c; };
      m.map = use(t.d); if (t.n) { m.normalMap = use(t.n); m.normalScale.setScalar(d.nrm ?? 1); }
      if (t.r && !d.noR) { m.roughnessMap = use(t.r); m.roughness = d.prop ? 1 : Math.min(1.6, (d.rough ?? 0.6) * 1.9); }
      if (t.alpha) { m.alphaTest = 0.45; m.side = THREE.DoubleSide; }
      if (d.prop && /leaves|leaf|fern|plant|calathea/i.test(name)) m.side = THREE.DoubleSide;
    }
    if (d.tint) m.color.setRGB(...d.tint); if (d.col) m.color.setRGB(...d.col);
    if (d.double) m.side = THREE.DoubleSide;
    m.envMapIntensity = d.envI ?? 1;
    bakedPatch(m, { lm: part === 'a' ? w.lms[modk] : null, vcol: part === 'p', lmax: w.J.lmax, occ: d.occ ?? w.J.info.occ ?? 1.6, wind: d.wind || (/leaves|fern/.test(name) ? 0.6 : 0), minL: d.minL || 0 });
  }
  w.mats.set(key, m); return m;
}
export function instMod(w, k) {
  const g = new THREE.Group();
  for (const part of ['a', 'p', 'f']) {
    const geo = w.geos[k + part]; if (!geo) continue;
    const mesh = new THREE.Mesh(geo, geo.userData.names.map((n) => worldMat(w, n, k, part))); mesh.matrixAutoUpdate = true; mesh.userData.part = part; g.add(mesh);
  }
  return g;
}

/* ---------- sol miroir ---------- */
const ReflShader = {
  name: 'Mirror6',
  uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, uStr: { value: 0.3 }, uBlur: { value: 2 }, uN: { value: null }, uNs: { value: 0.0 }, uTile: { value: 1 }, uTime: { value: 0 }, uTint: { value: new THREE.Color(1, 1, 1) }, uF0: { value: 0.12 }, uPud: { value: 0 } },
  vertexShader: 'uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 vW; void main(){ vUv = textureMatrix * vec4(position, 1.0); vW = (modelMatrix * vec4(position,1.0)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse, uN; uniform float uStr, uBlur, uNs, uTile, uTime, uF0, uPud; uniform vec3 uTint; varying vec4 vUv; varying vec3 vW;
    float hh(vec2 p){ return fract(sin(dot(p, vec2(127.1,311.7)))*43758.5453); } float nz(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y); }
    void main(){ vec2 uv = vUv.xy / vUv.w; vec3 V = normalize(cameraPosition - vW);
      vec2 n = vec2(0.0); if (uNs > 0.0) { n = (texture2D(uN, vW.xz / uTile + uTime * vec2(0.013, 0.021)).xy + texture2D(uN, vW.zx / uTile * 0.7 - uTime * vec2(0.017, 0.011)).xy - 1.0) * uNs; }
      float pud = 1.0, bl = uBlur; if (uPud > 0.0) { float p = nz(vW.xz*0.55)*0.65 + nz(vW.xz*1.7)*0.35; pud = mix(0.25, 1.0, smoothstep(0.42, 0.58, p)); bl = mix(uBlur+1.5, 0.3, smoothstep(0.42,0.6,p)); }
      uv += n; vec3 c = vec3(0.0); float b = 0.0022 * bl;
      c += textureLod(tDiffuse, uv, bl).rgb * 0.4; c += textureLod(tDiffuse, uv + vec2(b, b*2.0), bl).rgb * 0.15; c += textureLod(tDiffuse, uv + vec2(-b, -b*2.0), bl).rgb * 0.15; c += textureLod(tDiffuse, uv + vec2(0.0, b*4.0), bl).rgb * 0.15; c += textureLod(tDiffuse, uv - vec2(0.0, b*4.0), bl).rgb * 0.15;
      float f = uF0 + (1.0 - uF0) * pow(1.0 - clamp(V.y, 0.0, 1.0), 4.0);
      c = min(c, vec3(6.0)); gl_FragColor = vec4(max(c, 0.0) * uTint * f * uStr * pud, 1.0); }`,
};
export async function makeMirror(room, { x0, x1, z0, z1, y = 0.004, str = 1, blur = 2, f0 = 0.08, ns = 0, tile = 1, tint = [1, 1, 1], pud = 0, always = false }) {
  const pr = E.renderer.getPixelRatio(), k = isMobile ? 0.35 : 0.5;
  const geo = new THREE.PlaneGeometry(x1 - x0, z1 - z0);
  const r = new Reflector(geo, { textureWidth: Math.round(innerWidth * pr * k), textureHeight: Math.round(innerHeight * pr * k), clipBias: 0.002, shader: ReflShader, multisample: 0 });
  const rt = r.getRenderTarget().texture; rt.generateMipmaps = true; rt.minFilter = THREE.LinearMipmapLinearFilter;
  const m = r.material; m.transparent = true; m.depthWrite = false; m.blending = THREE.AdditiveBlending;
  Object.assign(m.uniforms.uStr, { value: str }); m.uniforms.uBlur.value = blur; m.uniforms.uF0.value = f0; m.uniforms.uNs.value = ns; m.uniforms.uTile.value = tile; m.uniforms.uTime = E.time; m.uniforms.uTint.value.setRGB(...tint); m.uniforms.uPud.value = pud;
  if (ns) m.uniforms.uN.value = await assetTex('watern.webp');
  r.rotation.x = -Math.PI / 2; r.position.set((x0 + x1) / 2, y, (z0 + z1) / 2); r.renderOrder = 2;
  r.userData.always = always; r.visible = always ? E.quality !== 'low' : QUAL[E.quality].refl;
  const obr = r.onBeforeRender; r.onBeforeRender = (...a) => { if (E.capturing) return; const hid = room.noMirror; hid.forEach((o) => { o.userData._v = o.visible; o.visible = false; }); obr.apply(r, a); hid.forEach((o) => { o.visible = o.userData._v; }); };
  room.group.add(r); room.mirrors.push(r); room.dispose.push(geo, { dispose: () => r.dispose() });
  return r;
}

/* ---------- reflets : on photographie la salle elle-même ---------- */
let pmrem = null, cubeRT = null, cubeCam = null, lastEnv = null;
export function captureEnv(pos, intensity = 1) {
  if (!pmrem) { pmrem = new THREE.PMREMGenerator(E.renderer); cubeRT = new THREE.WebGLCubeRenderTarget(isMobile ? 128 : 256, { type: THREE.HalfFloatType, generateMipmaps: false }); cubeCam = new THREE.CubeCamera(0.1, 400, cubeRT); }
  E.capturing = true; cubeCam.position.copy(pos); E.scene.add(cubeCam);
  const old = E.scene.environment; if (!old) E.scene.environment = null;
  cubeCam.update(E.renderer, E.scene); E.scene.remove(cubeCam);
  const rt = pmrem.fromCubemap(cubeRT.texture); E.scene.environment = rt.texture; E.scene.environmentIntensity = intensity;
  if (lastEnv) lastEnv.dispose(); lastEnv = rt; E.capturing = false;
}

/* ---------- image finale ---------- */
const FinalShader = {
  uniforms: { tDiffuse: { value: null }, uTime: { value: 0 }, uVig: { value: 0.5 }, uGrain: { value: 0.022 }, uSh: { value: new THREE.Color(0, 0, 0) }, uHi: { value: new THREE.Color(1, 1, 1) }, uSat: { value: 1 }, uCon: { value: 1 }, uUnder: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uTime, uVig, uGrain, uSat, uCon, uUnder; uniform vec3 uSh, uHi; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233)) + uTime) * 43758.5453); }
    void main(){ vec2 uv = vUv; vec2 d = uv - 0.5;
      if (uUnder > 0.0) uv += vec2(sin(uv.y * 9.0 + uTime * 1.1), cos(uv.x * 8.0 + uTime)) * 0.0016 * uUnder;
      vec3 c = texture2D(tDiffuse, uv).rgb;
      float r2 = dot(d, d); c.r = mix(c.r, texture2D(tDiffuse, uv + d * 0.0016).r, 0.8 * smoothstep(0.05, 0.4, r2)); c.b = mix(c.b, texture2D(tDiffuse, uv - d * 0.0016).b, 0.8 * smoothstep(0.05, 0.4, r2));
      float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(vec3(l), c, uSat); c = pow(max(c, 0.0) / 0.35, vec3(uCon)) * 0.35;
      c = c * uHi + uSh * exp(-l * 9.0);
      c *= mix(1.0, smoothstep(0.95, 0.25, length(d * vec2(1.15, 1.0))), uVig);
      c += (h(vUv * 917.0) - 0.5) * uGrain * (0.15 + l); gl_FragColor = vec4(max(c, 0.0), 1.0); }`,
};
export function initEngine(canvas) {
  const r = E.renderer = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance' });
  r.outputColorSpace = THREE.SRGBColorSpace; r.toneMapping = THREE.NeutralToneMapping; E.aniso = Math.min(8, r.capabilities.getMaxAnisotropy());
  E.scene = new THREE.Scene(); E.scene.background = new THREE.Color('#050505');
  E.baseFov = innerWidth < innerHeight ? 78 : 64;
  E.camera = new THREE.PerspectiveCamera(E.baseFov, innerWidth / innerHeight, 0.06, 900);
  const rt = new THREE.WebGLRenderTarget(innerWidth, innerHeight, { type: THREE.HalfFloatType, samples: 4 });
  E.composer = new EffectComposer(r, rt); E.composer.addPass(new RenderPass(E.scene, E.camera));
  E.bloom = new UnrealBloomPass(new THREE.Vector2(innerWidth, innerHeight), 0.35, 0.7, 1.0); E.composer.addPass(E.bloom);
  E.final = new ShaderPass(FinalShader); E.composer.addPass(E.final); E.composer.addPass(new OutputPass());
  applyQuality();
}
export function applyQuality() {
  const q = QUAL[E.quality], pr = Math.min(devicePixelRatio, q.pr);
  E.renderer.setPixelRatio(pr); E.renderer.setSize(innerWidth, innerHeight); E.composer.setPixelRatio(pr); E.composer.setSize(innerWidth, innerHeight);
  E.bloom.enabled = true;
  if (E.room) E.room.mirrors.forEach((m) => { m.visible = m.userData.always ? E.quality !== 'low' : q.refl; });
  const b = document.getElementById('bq'); if (b) b.textContent = q.label;
}
export function setLook(L = {}) {
  E.renderer.toneMappingExposure = L.expo ?? 1; E.bloom.strength = L.bloom ?? 0.3; E.bloom.radius = L.bloomR ?? 0.7; E.bloom.threshold = L.bloomT ?? 1.0;
  const u = E.final.uniforms; u.uVig.value = L.vig ?? 0.45; u.uSh.value.setRGB(...(L.sh || [0, 0, 0]).map((v) => v * 0.22)); u.uHi.value.setRGB(...(L.hi || [1, 1, 1])); u.uSat.value = L.sat ?? 1; u.uCon.value = L.con ?? 1; u.uUnder.value = L.under || 0; u.uGrain.value = L.grain ?? 0.02;
}
export function renderFrame() { E.final.uniforms.uTime.value = E.time.value % 10; E.composer.render(); }
