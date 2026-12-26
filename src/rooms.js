import { THREE, E, assetTex, assetURL, assetEl, loadWorld, instMod, makeMirror, captureEnv, setLook, LDIR, isMobile, bakedPatch } from './engine.js';
import { S, rng, hash, plural, stripExt, nf, df, clamp, mediaOf, PLAYABLE_VIDEO, DOORS, exifDate } from './core.js';
import { WORLDS, FX } from './worlds.js';

export const SERIF = "'Fraunces', Georgia, serif", SANS = "'Archivo', Arial, sans-serif", NARROW = "'Archivo Narrow', 'Arial Narrow', sans-serif", TYPE = "'Special Elite', 'Courier New', monospace", JP = "'Noto Sans CJK JP','Yu Gothic','Hiragino Sans','MS Gothic',sans-serif";
export const mk = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
export function canvasTex(c, mips = true) { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = E.aniso; if (!mips) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; } return t; }

/* ---------- file de chargement : d'abord ce qui est devant soi ---------- */
export const Q = { gen: 0, pending: [], active: 0, max: isMobile ? 2 : 3, eye: { pos: new THREE.Vector3(), yaw: 0 } };
export function enqueue(run, pos, pri = 1) { Q.pending.push({ gen: Q.gen, run, pos, pri }); pump(); }
function nextJob() {
  let best = 0, bs = Infinity; const { pos, yaw } = Q.eye, fx = -Math.sin(yaw), fz = -Math.cos(yaw);
  for (let i = 0; i < Q.pending.length; i++) {
    const j = Q.pending[i]; let sc = 1e9 + i;
    if (j.pos) { const dx = j.pos.x - pos.x, dz = j.pos.z - pos.z; sc = (dx * dx + dz * dz) * (dx * fx + dz * fz < -1 ? 3 : 1) * j.pri; }
    if (sc < bs) { bs = sc; best = i; }
  }
  return Q.pending.splice(best, 1)[0];
}
function pump() {
  while (Q.active < Q.max && Q.pending.length) {
    const job = nextJob(); if (job.gen !== Q.gen) continue;
    Q.active++; job.run().catch((e) => console.warn(e)).finally(() => { Q.active--; pump(); });
  }
}
export function clearQueue() { Q.gen++; Q.pending = []; }

/* ---------- photos ---------- */
const photoCache = new Map(); let roomIds = new Set(); const MAXC = isMobile ? 40 : 90;
export function setRoomIds(s) { roomIds = s; }
async function decode(blob, side) {
  let bmp = null;
  try { bmp = await createImageBitmap(blob); } catch (e) { bmp = null; }
  let src = bmp;
  if (!bmp) { const url = URL.createObjectURL(blob); try { const img = new Image(); img.src = url; await img.decode(); src = img; } finally { setTimeout(() => URL.revokeObjectURL(url), 1000); } }
  const w = src.width, h = src.height; if (!w || !h) throw new Error('image vide');
  const k = Math.min(1, side / Math.max(w, h)), c = mk(Math.max(1, Math.round(w * k)), Math.max(1, Math.round(h * k))), x = c.getContext('2d');
  x.imageSmoothingQuality = 'high'; x.drawImage(src, 0, 0, c.width, c.height); if (bmp) bmp.close(); return c;
}
function placeholder(m, t = 'non lisible par le navigateur') {
  const c = mk(800, 600), x = c.getContext('2d'); x.fillStyle = '#1b1a19'; x.fillRect(0, 0, 800, 600); x.strokeStyle = '#4a4642'; x.lineWidth = 3; x.strokeRect(28, 28, 744, 544);
  x.fillStyle = '#e9e2d3'; x.textAlign = 'center'; x.font = `600 54px ${SERIF}`; x.fillText('.' + m.ext.toUpperCase(), 400, 280); x.font = `500 25px ${SANS}`; x.fillStyle = '#a59d8d'; x.fillText(t, 400, 335); x.font = `400 22px ${TYPE}`; x.fillText(stripExt(m.name).slice(0, 44), 400, 520); return c;
}
export async function loadPhoto(m, side = isMobile ? 720 : 1100) {
  if (photoCache.has(m.id)) { const v = photoCache.get(m.id); photoCache.delete(m.id); photoCache.set(m.id, v); return v; }
  let c;
  if (m.kind === 'video') { if (m.demo) await demoImg(m.demoImg).decode().catch(() => {}); c = m.demo ? demoFrame(m, 1.2) : await videoFrame(await m.getBlob(), m).catch(() => null); if (!c) { m.unplayable = true; c = placeholder(m, 'vidéo non lisible par le navigateur'); } }
  else {
    try { const blob = await m.getBlob(); if (!m.date) m.date = (await exifDate(blob)) || m.demoDate || (blob.lastModified ? new Date(blob.lastModified) : null); c = await decode(blob, side); }
    catch (e) { c = placeholder(m); }
  }
  const val = { tex: canvasTex(c), aspect: c.width / c.height, canvas: c };
  photoCache.set(m.id, val);
  if (photoCache.size > MAXC) for (const [k, v] of photoCache) { if (photoCache.size <= MAXC - 10) break; if (!roomIds.has(k)) { v.tex.dispose(); photoCache.delete(k); } }
  return val;
}
export async function thumb(m, w, h) { // vignette recadrée, sans passer par le cache
  let src; if (m.kind === 'video' && m.demo) { await demoImg(m.demoImg).decode().catch(() => {}); src = demoFrame(m, 1); } else if (m.kind === 'video') src = await videoFrame(await m.getBlob(), m).catch(() => null); else src = await decode(await m.getBlob(), Math.max(w, h) * 1.5).catch(() => null);
  if (!src) src = placeholder(m); const c = mk(w, h), x = c.getContext('2d'), k = Math.max(w / src.width, h / src.height); x.drawImage(src, (w - src.width * k) / 2, (h - src.height * k) / 2, src.width * k, src.height * k); return c;
}
function videoFrame(blob, media) {
  return new Promise((res) => {
    const url = URL.createObjectURL(blob), v = document.createElement('video'); v.muted = true; v.preload = 'auto'; v.playsInline = true; let done = false;
    const fin = (c) => { if (done) return; done = true; clearTimeout(to); v.removeAttribute('src'); v.load(); URL.revokeObjectURL(url); res(c); };
    const to = setTimeout(() => fin(null), 9000);
    v.onloadedmetadata = () => { media.duration = v.duration; v.currentTime = Math.min(1.5, (v.duration || 3) / 3); };
    v.onseeked = () => { if (!v.videoWidth) return fin(null); const k = Math.min(1, 960 / v.videoWidth), c = mk(v.videoWidth * k | 0, v.videoHeight * k | 0); c.getContext('2d').drawImage(v, 0, 0, c.width, c.height); fin(c); };
    v.onerror = () => fin(null); v.src = url;
  });
}
/* film de démonstration : panoramique lent sur une photo, façon caméscope */
const demoImgs = new Map();
export function demoImg(n) { if (!demoImgs.has(n)) { const i = new Image(); i.src = assetURL(n); demoImgs.set(n, i); } return demoImgs.get(n); }
export function demoFrame(m, t, c = mk(960, 720)) {
  const x = c.getContext('2d'), w = c.width, h = c.height, i = demoImg(m.demoImg); x.fillStyle = '#111'; x.fillRect(0, 0, w, h);
  if (i.complete && i.width) { const z = 1.25 + 0.12 * Math.sin(t * 0.2), k = Math.max(w / i.width, h / i.height) * z; x.drawImage(i, (w - i.width * k) / 2 + Math.sin(t * 0.35) * w * 0.08 + Math.sin(t * 5.1) * 1.4, (h - i.height * k) / 2 + Math.sin(t * 0.27) * h * 0.05 + Math.cos(t * 4.3) * 1.6, i.width * k, i.height * k); }
  x.fillStyle = 'rgba(20,30,60,.10)'; x.fillRect(0, 0, w, h); x.fillStyle = 'rgba(0,0,0,.13)'; for (let y = 0; y < h; y += 4) x.fillRect(0, y, w, 1.5);
  x.font = `700 ${h * 0.055}px 'Courier New',monospace`; x.fillStyle = '#fff'; x.shadowColor = '#000'; x.shadowBlur = 5; x.textAlign = 'left'; x.fillText('● REC', w * 0.05, h * 0.11); const s = Math.floor(t); x.textAlign = 'right'; x.fillText(`0:${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`, w * 0.95, h * 0.93); x.shadowBlur = 0; return c;
}

/* ---------- briques ---------- */
const _g = {}; export const G = { get plane() { return _g.p ||= new THREE.PlaneGeometry(1, 1); }, get box() { return _g.b ||= new THREE.BoxGeometry(1, 1, 1); }, get cyl() { return _g.c ||= new THREE.CylinderGeometry(1, 1, 1, 16, 1); } };
export function box(m, w, h, d, x, y, z, p) { const o = new THREE.Mesh(G.box, m); o.scale.set(w, h, d); o.position.set(x, y, z); if (p) p.add(o); return o; }
export function plane(m, w, h, x, y, z, p) { const o = new THREE.Mesh(G.plane, m); o.scale.set(w, h, 1); o.position.set(x, y, z); if (p) p.add(o); return o; }
export const std = (c, r = 0.5, m = 0, x = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m, ...x });
export const glow = (r, g, b, x = {}) => { const m = new THREE.MeshBasicMaterial(x); m.color.setRGB(r, g, b); return m; };
let shTex = null;
export function shadowTex() { if (shTex) return shTex; const c = mk(256, 256), x = c.getContext('2d'); x.filter = 'blur(16px)'; x.fillStyle = '#000'; x.fillRect(44, 44, 168, 168); shTex = new THREE.CanvasTexture(c); return shTex; }
const smat = () => (_g.sm ||= new THREE.MeshBasicMaterial({ map: shadowTex(), transparent: true, depthWrite: false, opacity: 0.62, polygonOffset: true, polygonOffsetFactor: -1 }));
/* cadre mouluré à onglets : profil (u = vers l'extérieur, v = épaisseur) */
export function frameGeo(w, h, prof) {
  const P = [], I = [], N = []; const C = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  for (let s = 0; s < 4; s++) { const a = C[s], b = C[(s + 1) % 4];
    for (let i = 0; i < prof.length - 1; i++) { const [u0, v0] = prof[i], [u1, v1] = prof[i + 1]; const q = (c, u, v) => [c[0] * (w / 2 + u), c[1] * (h / 2 + u), v]; const A = q(a, u0, v0), B = q(b, u0, v0), D = q(b, u1, v1), F = q(a, u1, v1); const k = P.length / 3; P.push(...A, ...F, ...D, ...B); const n = new THREE.Vector3(...F).sub(new THREE.Vector3(...A)).cross(new THREE.Vector3(...B).sub(new THREE.Vector3(...A))).normalize(); for (let j = 0; j < 4; j++) N.push(n.x, n.y, n.z); I.push(k, k + 1, k + 2, k, k + 2, k + 3); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setIndex(I); return g;
}
export const MAT = {
  get gold() { return _g.gold ||= std(0xd9a24e, 0.26, 1); }, get oldgold() { return _g.og ||= std(0xb98a45, 0.42, 1); }, get black() { return _g.bk ||= std(0x0b0b0c, 0.35, 0.3); }, get alu() { return _g.al ||= std(0xc9ccd0, 0.28, 1); }, get oak() { return _g.ok ||= std(0x9a6a3c, 0.5); }, get walnut() { return _g.wn ||= std(0x3d2415, 0.42); }, get white() { return _g.wh ||= std(0xf1eee8, 0.55); }, get mat() { return _g.mt ||= new THREE.MeshBasicMaterial({ color: 0xd8d3c8 }); },
};
export function fit(aspect, w, h) { return aspect > w / h ? [w, w / aspect] : [h * aspect, h]; }

/* une photo accrochée ; style.build(ctx) dessine ce qu'il y a autour */
export function mountPhoto(room, a, media, styleName) {
  const st = STYLES[styleName] || STYLES.or, g = new THREE.Group(); g.position.copy(a.pos); g.lookAt(a.pos.clone().add(a.nrm)); if (a.tilt) g.rotateX(a.tilt); if (a.roll) g.rotateZ(a.roll); room.group.add(g);
  const mat = new THREE.MeshBasicMaterial({ color: st.empty ?? 0x1a1714, side: st.double ? THREE.DoubleSide : THREE.FrontSide }); room.dispose.push(mat);
  const pic = new THREE.Mesh(G.plane, mat), z = st.z ?? 0.02; pic.position.z = z; g.add(pic); let deco = null;
  const lay = (asp) => { const [w, h] = fit(asp, a.w, a.h); pic.scale.set(w, h, 1); if (deco) { g.remove(deco); deco.traverse((o) => { if (o.userData.own) o.geometry.dispose(); }); } deco = new THREE.Group(); g.add(deco); st.build?.({ deco, w, h, z, a, media, room, g, pic, mat }); };
  lay(media ? 1.4 : a.w / a.h);
  const it = { a, media, g, pic, mat, aspect: 1.4, z, get deco() { return deco; } };
  if (!media) return it;
  pic.userData.action = { type: 'media', media, label: media.kind === 'video' ? 'Regarder la vidéo' : 'Voir la photo' }; room.interactive.push(pic);
  it.load = async () => { const gen = Q.gen; const p = await loadPhoto(media); if (gen !== Q.gen) return; it.aspect = p.aspect; lay(p.aspect); mat.map = p.tex; it.thumb = p.tex; it.bright = (st.bright ?? 0.92) / (room.W.look?.expo || 1); mat.color.setScalar(0.02); mat.needsUpdate = true; room.fades.push({ mat, to: it.bright, t: 0 }); if (media.kind === 'video') playBadge(it, room); if (st.after) st.after(it, room, p); };
  enqueue(it.load, a.pos, 9 / (a.w * a.h + 2)); room.items.push(it); if (media.kind === 'video') room.tvs.push(it); return it;
}
function playBadge(it, room) { const t = _g.play ||= (() => { const c = mk(128, 128), x = c.getContext('2d'); x.fillStyle = 'rgba(0,0,0,.45)'; x.beginPath(); x.arc(64, 64, 56, 0, 7); x.fill(); x.strokeStyle = 'rgba(255,255,255,.9)'; x.lineWidth = 4; x.stroke(); x.fillStyle = '#fff'; x.beginPath(); x.moveTo(50, 38); x.lineTo(92, 64); x.lineTo(50, 90); x.fill(); return canvasTex(c); })(); const b = plane(_g.pm ||= new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }), 0.36, 0.36, 0, 0, it.z + 0.01, it.g); it.badge = b; }
const own = (m, geo) => { const o = new THREE.Mesh(geo, m); o.userData.own = true; return o; };
export function shadow(deco, w, h, z = 0.004, k = 0.2, dy = -0.05) { const s = 256 / 168; plane(smat(), (w + k) * s, (h + k) * s, 0, dy, z, deco); }
export function cartel(ctx, side = 1, dark = false) {
  const { deco, w, h, media } = ctx; if (!media) return; const c = mk(384, 150), x = c.getContext('2d'); x.fillStyle = dark ? '#191817' : '#efe9dc'; x.fillRect(0, 0, 384, 150); x.fillStyle = dark ? '#efe9dc' : '#211c16'; x.font = `600 34px ${SERIF}`; let n = stripExt(media.name); while (x.measureText(n).width > 344) n = n.slice(0, -2); x.fillText(n, 20, 58); x.font = `500 23px ${SANS}`; x.globalAlpha = 0.7; x.fillText(media.date ? df.format(media.date) : media.kind === 'video' ? 'vidéo' : 'photographie', 20, 104); const t = canvasTex(c), m = new THREE.MeshBasicMaterial({ map: t, color: 0xb8b2a6 }); ctx.room.dispose.push(t, m); plane(m, 0.3, 0.117, side * (w / 2 + 0.36), -h / 2 + 0.12, 0.012, deco);
}
// une photo en hauteur dans un cadre en largeur : le reste est rempli par elle-même, floue
function backfill(it, room, p) { const { a } = it, [w, h] = fit(p.aspect, a.w, a.h); if (w > a.w * 0.97 && h > a.h * 0.97) return; const c = mk(256, Math.round(256 * a.h / a.w)), x = c.getContext('2d'); x.filter = 'blur(9px) brightness(.62) saturate(1.1)'; const k = Math.max(c.width / p.canvas.width, c.height / p.canvas.height) * 1.2; x.drawImage(p.canvas, (c.width - p.canvas.width * k) / 2, (c.height - p.canvas.height * k) / 2, p.canvas.width * k, p.canvas.height * k); const t = canvasTex(c), m = new THREE.MeshBasicMaterial({ map: t }); m.color.setScalar(it.bright); room.dispose.push(t, m); plane(m, a.w, a.h, 0, 0, 0.0145, it.g); }
export const STYLES = {
  or: { z: 0.035, build(c) { shadow(c.deco, c.w, c.h, 0.004, 0.32, -0.09); c.deco.add(own(MAT.gold, frameGeo(c.w, c.h, [[-0.012, 0.036], [0, 0.05], [0.018, 0.05], [0.026, 0.075], [0.05, 0.085], [0.066, 0.07], [0.082, 0.062], [0.09, 0.0]]))); if (c.a.h > 1.7) cartel(c, -1); } },
  dibond: { z: 0.06, build(c) { shadow(c.deco, c.w, c.h, 0.004, 0.18, -0.12); box(MAT.white, c.w, c.h, 0.03, 0, 0, 0.044, c.deco); } },
  bois: { z: 0.028, build(c) { const m = 0.09; shadow(c.deco, c.w + m * 2, c.h + m * 2, 0.004, 0.16); MAT.mat.color.setRGB(0.55, 0.50, 0.42).multiplyScalar(1 / (c.room.W.look?.expo || 1)); plane(MAT.mat, c.w + m * 2, c.h + m * 2, 0, 0, 0.02, c.deco); const k = hash(c.media ? c.media.name : 'x') % 3; c.deco.add(own([MAT.walnut, MAT.oak, MAT.oldgold][k], frameGeo(c.w + m * 2, c.h + m * 2, [[-0.005, 0.022], [0, 0.045], [0.035, 0.05], [0.045, 0]]))); } },
  andon: { z: 0.06, bright: 1.12, build(c) { box(MAT.black, c.w + 0.06, c.h + 0.06, 0.04, 0, 0, 0.038, c.deco); } },
  neon: { z: 0.05, bright: 1.18, build(c) { box(MAT.black, c.w + 0.05, c.h + 0.05, 0.03, 0, 0, 0.03, c.deco); } },
  ecran: { z: 0.03, bright: 1.1 },
  ampoules: { z: 0.04, bright: 1.08, after: backfill, build(c) { const { a, w, h, deco, room } = c; plane(MAT.black, a.w + 0.12, a.h + 0.12, 0, 0, 0.012, deco); const P = [], W = a.w / 2 + 0.17, H = a.h / 2 + 0.17, nx = Math.round(W * 2 / 0.2), ny = Math.round(H * 2 / 0.2); for (let i = 0; i <= nx; i++) for (const s of [-1, 1]) P.push([-W + 2 * W * i / nx, s * H]); for (let i = 1; i < ny; i++) for (const s of [-1, 1]) P.push([s * W, -H + 2 * H * i / ny]); const im = new THREE.InstancedMesh(_g.bulb ||= new THREE.SphereGeometry(0.036, 10, 8), _g.bulbm ||= new THREE.MeshBasicMaterial(), P.length), m = new THREE.Matrix4(), col = new THREE.Color(); P.forEach(([x, y], i) => { im.setMatrixAt(i, m.makeTranslation(x, y, 0.035)); im.setColorAt(i, col.setRGB(3, 1.8, 0.8)); }); deco.add(im); im.userData.P = P; if (room) { const id = P.map(([x, y]) => Math.atan2(y, x)); room.anims.push((dt, t) => { if (!im.parent?.parent || room.frame % 6) return; for (let i = 0; i < P.length; i++) { const k = 0.45 + 0.75 * (Math.sin(id[i] * 5 - t * 5) > -0.2 ? 1 : 0.25); im.setColorAt(i, col.setRGB(3.6 * k, 2.1 * k, 0.9 * k)); } im.instanceColor.needsUpdate = true; }); } } },
  verre: { z: 0.0, bright: 1.05, double: false, build(c) { const { deco, w, h } = c; box(MAT.black, w + 0.1, h + 0.1, 0.05, 0, 0, -0.04, deco); const t = 0.035, m = _g.halo ||= glow(0.3, 1.2, 1.7); for (const s of [-1, 1]) { box(m, w + 0.14, t, 0.05, 0, s * (h / 2 + 0.06), 0, deco); box(m, t, h + 0.14, 0.05, s * (w / 2 + 0.06), 0, 0, deco); } } },
  glace: { z: 0, bright: 0.98 },
  holo: { z: 0, bright: 1.0, build(c) { const { deco, w, h } = c, m = _g.holo ||= glow(0.55, 1.5, 2.4), t = 0.012; for (const s of [-1, 1]) { box(m, w + 0.1, t, t, 0, s * (h / 2 + 0.05), 0, deco); box(m, t, h + 0.1, t, s * (w / 2 + 0.05), 0, 0, deco); } }, after(it, room, p) { it.g.add(it.rev ||= (() => { const m = it.mat.clone(); m.side = THREE.BackSide; return it.pic; })()); it.mat.side = THREE.DoubleSide; } },
  affiche: { z: 0.018, bright: 0.96, build(c) { if (!c.media) return; }, after: backfill },
};

export function textPlane(room, a, draw, w = 1024, h = 512, opt = {}) {
  const c = mk(w, h), x = c.getContext('2d'); draw(x, w, h); const t = canvasTex(c), m = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: true }); m.color.setScalar(opt.k ?? 0.9); room.dispose.push(t, m); const g = new THREE.Group(); g.position.copy(a.pos); g.lookAt(a.pos.clone().add(a.nrm)); room.group.add(g); const o = plane(m, a.w, a.h, 0, 0, opt.z ?? 0.02, g); o.renderOrder = 3; return { g, o, m, c, x, t };
}
export function fitText(x, txt, max, size, font) { do { x.font = font.replace('$', size); size -= 2; } while (x.measureText(txt).width > max && size > 12); return size; }
export function wrap(x, txt, max) { const out = []; let l = ''; for (const w of txt.split(/\s+/)) { const n = l ? l + ' ' + w : w; if (x.measureText(n).width > max && l) { out.push(l); l = w; } else l = n; } if (l) out.push(l); return out; }

/* ---------- portails : on voit le monde d'après à travers la porte ---------- */
const PortalShader = {
  vertexShader: 'varying vec3 vL; varying vec3 vC; uniform vec2 uWH; void main(){ vL = vec3(position.xy * uWH, 0.0); vec4 c = inverse(modelMatrix) * vec4(cameraPosition, 1.0); vC = vec3(c.xy * uWH, c.z); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `uniform sampler2D uT; uniform vec2 uWH; uniform float uTime, uK, uHas, uEye; varying vec3 vL; varying vec3 vC;
    void main(){ vec3 d = normalize(vL - vC); float D = 9.0; vec3 h = vL + d * (D / max(0.08, -d.z));
      vec2 half_ = vec2(D + 2.6) * vec2(0.62, 0.62) ; vec2 uv = vec2(h.x / half_.x, (h.y - uEye) / half_.y) * 0.5 + 0.5;
      uv = abs(uv); uv = 1.0 - abs(1.0 - uv); vec3 c = uHas > 0.5 ? texture2D(uT, uv).rgb : vec3(0.0);
      vec2 e = abs(vL.xy) / (uWH * 0.5); float rim = smoothstep(0.82, 1.0, max(e.x, e.y)); c = c * uK * (1.0 - rim * 0.35);
      gl_FragColor = vec4(c, 1.0); }`,
};
export async function portalPlane(room, a, worldName) {
  const m = new THREE.ShaderMaterial({ ...PortalShader, uniforms: { uT: { value: null }, uWH: { value: new THREE.Vector2(a.w, a.h) }, uTime: E.time, uK: { value: 1 }, uHas: { value: 0 }, uEye: { value: 1.6 - a.h / 2 } } });
  const g = new THREE.Group(); g.position.copy(a.pos); g.lookAt(a.pos.clone().add(a.nrm)); room.group.add(g); const o = plane(m, a.w, a.h, 0, 0, 0, g); room.dispose.push(m);
  if (assetEl(`pv_${worldName}.webp`)) { m.uniforms.uT.value = await assetTex(`pv_${worldName}.webp`, { srgb: true, repeat: false }); m.uniforms.uHas.value = 1; }
  const k = WORLDS[worldName]?.look?.pk ?? 1; m.uniforms.uK.value = k; return { g, o, m };
}

/* ---------- construction ---------- */
const v3 = (p) => new THREE.Vector3(p[0], p[2], -p[1]);
export async function buildRoom(folder, part) {
  const w = await loadWorld(folder.world), W = WORLDS[folder.world], J = w.J, I = J.info || {};
  const room = { folder, part, world: folder.world, W, group: new THREE.Group(), interactive: [], triggers: [], obstacles: [], circles: [], items: [], tvs: [], anims: [], fades: [], dispose: [], cleanups: [], mirrors: [], noMirror: [], anchors: [], rand: rng(hash(folder.path + part) + 3) };
  const add = (k, z) => {
    const g = instMod(w, k); g.position.z = z; room.group.add(g);
    for (const a of J.mods[k].anchors) room.anchors.push({ ...a, mod: k, pos: v3(a.p).add(new THREE.Vector3(0, 0, z)), nrm: v3(a.n).normalize() });
    for (const o of J.mods[k].obst) room.obstacles.push({ x0: o[0], x1: o[1], z0: z - o[3], z1: z - o[2] });
    return g;
  };
  const media = folder.media;
  if (J.bay) {
    const per = J.mods.B.anchors.filter((a) => a.t === 'photo').length || 1, capPh = J.mods.S.anchors.concat(J.mods.N.anchors).filter((a) => a.t === 'photo').length;
    const n = room.n = clamp(Math.ceil((media.length - capPh) / per), I.min || 2, 24), L = J.bay; room.L = L;
    add('S', 0); for (let i = 0; i < n; i++) add('B', -i * L); add('N', -n * L);
    room.box = { x0: I.walk?.[0] ?? -4, x1: I.walk?.[1] ?? 4, z0: -n * L - (I.capN ?? 3) + 0.45, z1: (I.capS ?? 3) - 0.45 }; room.len = n * L;
  } else { add('H', 0); room.radius = I.radius; room.box = { x0: -I.radius, x1: I.radius, z0: -I.radius, z1: I.radius }; room.len = 0; }
  // sol cliquable
  const fl = new THREE.Mesh(G.plane, _g.inv ||= new THREE.MeshBasicMaterial({ visible: false })); fl.rotation.x = -Math.PI / 2; fl.scale.set(room.box.x1 - room.box.x0 + 2, room.box.z1 - room.box.z0 + 2, 1); fl.position.set((room.box.x0 + room.box.x1) / 2, 0, (room.box.z0 + room.box.z1) / 2); fl.userData.action = { type: 'floor' }; room.group.add(fl); room.interactive.push(fl);

  // photos : ordre chronologique le long du parcours
  const ph = room.anchors.filter((a) => a.t === 'photo');
  if (!folder.hub) {
    const M = Math.min(media.length, ph.length); let use = ph;
    if (M < ph.length) { const r = ph.slice().sort((a, b) => b.w * b.h * (b.mod === 'B' ? 1 : 2) - a.w * a.h * (a.mod === 'B' ? 1 : 2)); use = r.slice(0, M); }
    const order = use.slice().sort((a, b) => (b.pos.z - a.pos.z) || (a.pos.x - b.pos.x));
    order.forEach((a, i) => mountPhoto(room, a, media[i], a.style || W.style));
    if (W.emptyFrames) ph.filter((a) => !use.includes(a)).forEach((a) => mountPhoto(room, a, null, a.style || W.style));
    room.empty = ph.filter((a) => !use.includes(a));
  }
  setRoomIds(new Set(media.map((m) => m.id)));
  room.mediaList = media;
  // portes
  const sibs = folder.parent ? folder.parent.children : [], ix = sibs.indexOf(folder), next = sibs[ix + 1];
  const trig = (a, action, half) => { room.triggers.push({ action, pos: new THREE.Vector3(a.pos.x, 0, a.pos.z), normal: a.nrm.clone(), right: new THREE.Vector3(a.nrm.z, 0, -a.nrm.x), half: half ?? a.w / 2, reach: (a.deep || 0.45) + 0.55, deep: a.deep || 0.45 }); };
  const jobs = [];
  for (const a of room.anchors.filter((q) => q.t === 'door')) {
    let to = null, p = 0, label = '', sub = '';
    if (a.kind === 'back') { if (part > 0) { to = folder; p = part - 1; label = `Salle ${part}`; } else if (folder.parent) { to = folder.parent; p = Math.floor(ix / DOORS); label = folder.parent.parent ? folder.parent.name : S.museumName; } sub = 'retour'; }
    else if (a.kind === 'next') { if (next) { to = next; label = next.name; sub = 'salle suivante'; } else if (folder.parent) { to = folder.parent; p = Math.floor(ix / DOORS); label = folder.parent.parent ? folder.parent.name : S.museumName; sub = 'fin de la galerie'; } }
    else if (a.kind === 'child') {
      const kids = folder.children.slice(part * DOORS, (part + 1) * DOORS), nk = kids.length, more = part < folder.parts - 1, tot = nk + (more ? 1 : 0), slot = doorSlot(a.i, tot, I.doors || 11);
      if (slot >= 0 && slot < nk) { to = kids[slot]; label = to.name; sub = plural(to.total, 'souvenir', 'souvenirs'); a.child = to; } else if (slot === nk && more) { to = folder; p = part + 1; label = 'Suite'; sub = `salle ${part + 2} sur ${folder.parts}`; }
    }
    a.to = to; a.label = label; a.sub = sub;
    if (!to) { W.closedDoor?.(room, a); continue; }
    const action = { type: 'door', to, part: p, label: a.kind === 'back' ? `Retour : ${label}` : label, anchor: a };
    jobs.push(portalPlane(room, a, to.world).then((P) => { a.portal = P; P.o.userData.action = action; room.interactive.push(P.o); W.door?.(room, a, P); }));
    trig(a, action);
  }
  for (const a of room.anchors.filter((q) => q.t === 'lift')) jobs.push(makeLift(room, a, trig));
  const ctx = { room, w, W, J, folder, part };
  await Promise.all(jobs); for (const a of room.anchors) if (W.anchors?.[a.t]) await W.anchors[a.t](room, a, ctx);
  await W.build?.(ctx);
  LDIR.value.set(...(W.ldir || [0.15, 1, 0.25])).normalize();
  return room;
}
function doorSlot(i, tot, n) { // répartit tot portes sur n niches, en symétrie
  for (let k = 0; k < tot; k++) if (Math.round((k + 0.5) * n / tot - 0.5) === i) return k; return -1;
}
export function liftTex() { return _g.lift ||= (() => { const c = mk(512, 1024), x = c.getContext('2d'); const gr = x.createLinearGradient(0, 0, 0, 1024); gr.addColorStop(0, '#fff0cf'); gr.addColorStop(0.35, '#ffd592'); gr.addColorStop(1, '#a8622a'); x.fillStyle = gr; x.fillRect(0, 0, 512, 1024); x.strokeStyle = '#1c120a'; x.lineWidth = 9; for (let i = 0; i <= 8; i++) { x.beginPath(); x.moveTo(i * 64, 0); x.lineTo(i * 64, 1024); x.stroke(); } x.lineWidth = 6; for (let j = 0; j < 9; j++) for (let i = 0; i < 4; i++) { const cx = 64 + i * 128, cy = 57 + j * 114; x.beginPath(); x.ellipse(cx, cy, 62, 55, 0, 0, 7); x.stroke(); x.beginPath(); x.moveTo(cx - 62, cy); x.lineTo(cx, cy - 55); x.lineTo(cx + 62, cy); x.lineTo(cx, cy + 55); x.closePath(); x.stroke(); } x.fillStyle = '#1c120a'; x.fillRect(248, 0, 16, 1024); return canvasTex(c); })(); }
/* cabine d'ascenseur en laiton */
async function makeLift(room, a, trig) {
  const g = new THREE.Group(); g.position.copy(a.pos); g.lookAt(a.pos.clone().add(a.nrm)); room.group.add(g); const br = _g.lb ||= std(0xb98544, 0.3, 1), dk = MAT.black;
  const W = 1.5, H = 2.55, D = a.free ? 1.5 : 0.2; if (a.free) { box(dk, W, H + 0.3, D, 0, (H + 0.3) / 2, -D / 2, g); }
  for (const s of [-1, 1]) box(br, 0.16, H + 0.16, 0.26, s * (W / 2 + 0.02), H / 2 + 0.06, 0.03, g); box(br, W + 0.36, 0.36, 0.3, 0, H + 0.2, 0.04, g); box(br, W + 0.5, 0.06, 0.4, 0, H + 0.4, 0.05, g);
  const lt = liftTex();
  const lm = _g.lm ||= (() => { const m = new THREE.MeshBasicMaterial({ map: lt }); m.color.setRGB(1.5, 1.4, 1.25); return m; })(); const door = plane(lm, W, H, 0, H / 2, 0.02, g);
  const c = mk(512, 96), x = c.getContext('2d'); x.fillStyle = '#120d08'; x.fillRect(0, 0, 512, 96); x.fillStyle = '#ffb45a'; x.font = `700 58px ${NARROW}`; x.textAlign = 'center'; x.letterSpacing = '12px'; x.fillText('ASCENSEUR', 262, 68); const t = canvasTex(c), m = new THREE.MeshBasicMaterial({ map: t }); m.color.setScalar(1.6); room.dispose.push(t, m); plane(m, 1.3, 0.24, 0, H + 0.2, 0.2, g);
  const action = { type: 'elevator', label: 'Prendre l’ascenseur' }; door.userData.action = action; room.interactive.push(door); a.w = W; trig(a, action, 0.7); a.deep = 0.1; if (a.free) room.obstacles.push({ x0: a.pos.x - 0.9, x1: a.pos.x + 0.9, z0: a.pos.z - 0.9, z1: a.pos.z + 0.9 }); room.lift = a;
}
export function finishRoom(room) { const c = room.W.envAt ? room.W.envAt(room) : new THREE.Vector3(0, 2.2, room.len ? -room.len / 2 : 0); captureEnv(c, room.W.look?.env ?? 1); }
export function disposeRoom(room) {
  room.cleanups.forEach((f) => { try { f(); } catch (e) { /* rien */ } }); E.scene.remove(room.group);
  room.dispose.forEach((d) => d.dispose && d.dispose()); room.items.forEach((i) => i.deco?.traverse((o) => { if (o.userData.own) o.geometry.dispose(); }));
}
