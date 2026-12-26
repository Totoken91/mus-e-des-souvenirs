import { THREE, E, QUAL, initEngine, applyQuality, setLook, renderFrame, assetURL, assetEl, assetBlob, isMobile, loadWorld } from './engine.js';
import { S, Folder, addMedia, finalize, scanHandle, scanEntries, scanFileList, stampDates, resetScan, breathe, plural, nf, df, clamp, stripExt, norm, exifDate, rng, DOORS, GALLERIES } from './core.js';
import { Q, buildRoom, finishRoom, disposeRoom, clearQueue, demoFrame, demoImg, mk, canvasTex } from './rooms.js';
import { WORLDS, roomTitle, facts } from './worlds.js';
import { ac, setMuted, muted, setAmbience, sfx } from './sound.js';
const $ = (q) => document.querySelector(q), wait = (ms) => new Promise((r) => setTimeout(r, ms)), EYE = 1.62;
const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const player = { pos: new THREE.Vector3(), yaw: 0, pitch: 0, vel: new THREE.Vector3(), target: null, bob: 0, kick: 0, eye: EYE };
Q.eye = player; S.sfxTrain = () => { try { sfx.train(); } catch (e) { /* rien */ } };
const pvURL = (w) => (assetEl(`pv_${w}.webp`) ? assetURL(`pv_${w}.webp`) : '');

/* ---------- aller d'une salle à l'autre ---------- */
async function goTo(folder, part, arrival, trans = 'cross') {
  if (S.busy) return; S.busy = true; player.target = null; hideRing();
  if (trans === 'ride') await rideStart(folder);
  if (trans === 'cross' && S.room) { renderFrame(); const s = $('#snap'); s.width = E.renderer.domElement.width >> 1; s.height = E.renderer.domElement.height >> 1; s.getContext('2d').drawImage(E.renderer.domElement, 0, 0, s.width, s.height); s.style.transition = 'none'; s.style.opacity = 1; }
  $('#card').classList.remove('on'); clearQueue();
  const old = S.room; S.room = null; let room;
  try { room = await buildRoom(folder, part); } catch (e) { console.error(e); S.buildErr = e; S.room = old; S.busy = false; $('#snap').style.opacity = 0; $('#ride').className = ''; return; }
  if (old) disposeRoom(old);
  E.scene.add(room.group); S.room = E.room = room; S.current = folder; S.part = part; setLook(room.W.look); E.scene.fog = null;
  perf.reset(); if (!S.idle) { try { setAmbience(room.world); } catch (e) { /* pas de son */ } }
  let a = room.anchors.find((q) => q.t === 'door' && q.kind === 'back'), out = 2.1;
  if (arrival?.type === 'elevator' && room.lift) { a = room.lift; out = 1.7; }
  else if (arrival?.type === 'child') a = room.anchors.find((q) => q.child === arrival.child) || a;
  else if (arrival?.type === 'next') a = room.anchors.find((q) => q.t === 'door' && q.to === folder && q.kind === 'child') || room.anchors.find((q) => q.kind === 'next') || a;
  player.pos.copy(a.pos).addScaledVector(a.nrm, out + (a.deep || 0)); player.pos.y = 0; collide(player.pos);
  player.yaw = Math.atan2(-a.nrm.x, -a.nrm.z); player.pitch = room.W.pitch ?? 0.03; player.vel.set(0, 0, 0); player.kick = 1; camPose();
  finishRoom(room); room.envAt = 3.2; updateHud(); renderFrame();
  await wait(30); $('#fade').classList.add('off');
  if (trans === 'cross') { const s = $('#snap'); s.style.transition = 'opacity .75s ease'; s.style.opacity = 0; }
  if (trans === 'ride') await rideEnd();
  if (!S.idle) { $('#card b').textContent = roomTitle(folder); $('#card span').textContent = [room.W.name, folder.hub ? plural(folder.children.length, 'porte', 'portes') : facts(folder)].join(', '); $('#card').classList.add('on'); clearTimeout(goTo.t); goTo.t = setTimeout(() => $('#card').classList.remove('on'), 3600); }
  S.busy = false;
}
function passDoor(a, trans) {
  const from = S.current, fp = S.part; let arr = { type: 'entrance' };
  if (a.to === from && a.part < fp) arr = { type: 'next' }; else if (a.to === from.parent) arr = { type: 'child', child: from };
  goTo(a.to, a.part, arr, trans);
}
const ease = (x) => x * x * (3 - 2 * x), aLerp = (a, b, t) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + d * t; };
function doAction(a) {
  if (!a || S.busy || S.walking) return;
  if (a.type === 'door') {
    const t = S.room.triggers.find((q) => q.action === a); if (!t) return passDoor(a, 'cross');
    const front = t.pos.clone().addScaledVector(t.normal, t.deep + 0.9), inside = t.pos.clone().addScaledVector(t.normal, 0.16);
    S.walking = { a, t: 0, from: player.pos.clone(), front, inside, y0: player.yaw, y1: Math.atan2(t.normal.x, t.normal.z), p0: player.pitch }; player.target = null; player.vel.set(0, 0, 0); hideRing(); sfx.door();
  } else if (a.type === 'elevator') openElevator(); else if (a.type === 'media') openViewer(a.media);
}
function doorWalk(dt) {
  const w = S.walking; w.t = Math.min(1, w.t + dt / 1.0); const k1 = ease(Math.min(1, w.t / 0.45)), k2 = ease(Math.max(0, (w.t - 0.35) / 0.65));
  player.pos.copy(w.from).lerp(w.front, k1).lerp(w.inside, k2); player.yaw = aLerp(w.y0, w.y1, ease(Math.min(1, w.t / 0.5))); player.pitch = w.p0 * (1 - k1); player.bob += dt * 5; camPose();
  if (w.t >= 1) { S.walking = null; passDoor(w.a, 'cross'); }
}
function camPose(sp = 0) { const c = E.camera; c.position.set(player.pos.x, player.eye + Math.sin(player.bob) * 0.02 * Math.min(1, sp / 2), player.pos.z); c.rotation.set(player.pitch, player.yaw, 0, 'YXZ'); }

/* ---------- marcher ---------- */
const keys = new Set(), joy = { active: false, id: null, x: 0, y: 0, ox: 0, oy: 0 };
function collide(p) {
  const r = S.room; if (!r) return; const R = 0.34;
  if (r.radius) { const d = Math.hypot(p.x, p.z), m = r.radius - 0.4; if (d > m) { p.x *= m / d; p.z *= m / d; } } else { p.x = clamp(p.x, r.box.x0, r.box.x1); p.z = clamp(p.z, r.box.z0, r.box.z1); }
  for (const o of r.obstacles) { const x0 = o.x0 - R, x1 = o.x1 + R, z0 = o.z0 - R, z1 = o.z1 + R; if (p.x > x0 && p.x < x1 && p.z > z0 && p.z < z1) { const dx = Math.min(p.x - x0, x1 - p.x), dz = Math.min(p.z - z0, z1 - p.z); if (dx < dz) { p.x = p.x - x0 < x1 - p.x ? x0 : x1; if (Math.abs(player.vel.x) > 0.5) p.z += (p.z >= (z0 + z1) / 2 ? 1 : -1) * 0.03; }
    else { p.z = p.z - z0 < z1 - p.z ? z0 : z1; if (Math.abs(player.vel.z) > 0.5) { const L = o.x0 <= r.box.x0 + R, D = o.x1 >= r.box.x1 - R; p.x += (L && !D ? 1 : D && !L ? -1 : p.x >= (x0 + x1) / 2 ? 1 : -1) * 0.03; } } } }
  for (const c of r.circles) { const dx = p.x - c.x, dz = p.z - c.z, d = Math.hypot(dx, dz) || 1e-3, m = c.r + R; if (d < m) { p.x = c.x + dx * m / d; p.z = c.z + dz * m / d; } }
  r.W.collide?.(r, p);
}
const v1 = new THREE.Vector3(), v2 = new THREE.Vector3(), want = new THREE.Vector3();
function updatePlayer(dt) {
  if (S.walking) return doorWalk(dt); if (!S.room || S.busy) return;
  let f = 0, s = 0, turn = 0; const paused = !!S.overlay;
  if (!paused) { if (keys.has('KeyW') || keys.has('ArrowUp')) f++; if (keys.has('KeyS') || keys.has('ArrowDown')) f--; if (keys.has('KeyA')) s--; if (keys.has('KeyD')) s++; if (keys.has('ArrowLeft')) turn++; if (keys.has('ArrowRight')) turn--; if (joy.active) { f -= joy.y; s += joy.x; } }
  player.yaw += turn * 1.8 * dt; want.set(0, 0, 0);
  if (f || s) { player.target = null; hideRing(); want.set(-Math.sin(player.yaw) * f + Math.cos(player.yaw) * s, 0, -Math.cos(player.yaw) * f - Math.sin(player.yaw) * s); if (want.lengthSq() > 1) want.normalize(); want.multiplyScalar(keys.has('ShiftLeft') || keys.has('ShiftRight') ? 6 : 3.1); }
  else if (player.target) {
    const t = player.target, dx = t.x - player.pos.x, dz = t.z - player.pos.z, d = Math.hypot(dx, dz);
    if (d < 0.08) { player.target = null; hideRing(); if (t.action) doAction(t.action); }
    else { want.set(dx, 0, dz).multiplyScalar(Math.min(4, d * 3) / d); if (!t.keep) { player.yaw = aLerp(player.yaw, t.face !== undefined && d < 1.4 ? t.face : Math.atan2(-dx, -dz), Math.min(1, dt * 3)); player.pitch += (0.02 - player.pitch) * Math.min(1, dt * 2); } }
  }
  player.vel.lerp(want, Math.min(1, dt * 8)); v1.copy(player.pos); player.pos.addScaledVector(player.vel, dt); collide(player.pos);
  const sp = player.pos.distanceTo(v1) / Math.max(dt, 1e-4); player.bob += sp * dt * 2; if (sp > 0.6 && !paused) { player.step = (player.step || 0) + sp * dt; if (player.step > 0.85) { player.step = 0; sfx.step?.(S.room.world); } }
  if (player.target && sp < 0.05 && player.vel.length() > 0.5) { player.target.stuck = (player.target.stuck || 0) + dt; if (player.target.stuck > 0.5) { const t = player.target; player.target = null; hideRing(); if (t.action) doAction(t.action); } }
  if (!paused) for (const t of S.room.triggers) { v2.copy(player.pos).sub(t.pos); const al = v2.dot(t.right), ou = v2.dot(t.normal); if (Math.abs(al) < t.half && ou > -0.6 && ou < t.reach + 0.25 && player.vel.dot(t.normal) < -0.35) { player.target = null; player.vel.set(0, 0, 0); if (t.action.type === 'elevator') player.pos.addScaledVector(t.normal, 0.4); doAction(t.action); break; } }
  if (player.kick > 0) { player.kick = Math.max(0, player.kick - dt * 0.7); E.camera.fov = E.baseFov + player.kick ** 3 * 14; E.camera.updateProjectionMatrix(); }
  camPose(sp);
}
let ring = null;
function showRing(p) { if (!ring) { const m = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, opacity: 0.9 }); m.color.setRGB(1.6, 1.25, 0.7); ring = new THREE.Mesh(new THREE.RingGeometry(0.2, 0.235, 40), m); ring.rotation.x = -Math.PI / 2; ring.renderOrder = 6; E.scene.add(ring); } ring.visible = true; ring.position.set(p.x, 0.03, p.z); }
function hideRing() { if (ring) ring.visible = false; }
function walkTo(pt, action, face) { v1.set(pt.x, 0, pt.z); collide(v1); player.target = { x: v1.x, z: v1.z, action, face }; showRing(v1); }
const rc = new THREE.Raycaster(), ndc = new THREE.Vector2();
function pick(x, y) { if (!S.room) return null; ndc.set(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2); rc.setFromCamera(ndc, E.camera); rc.far = 45; const h = rc.intersectObjects(S.room.interactive, false)[0]; if (!h) return null; let a = h.object.userData.action; if (typeof a === 'function') a = a(h); return a ? { action: a, point: h.point, dist: h.distance } : null; }
function interactAt(x, y) {
  const h = pick(x, y); if (!h) return; const a = h.action;
  if (a.type === 'floor') return walkTo(h.point); if (a.type === 'media') return openViewer(a.media);
  const t = S.room.triggers.find((q) => q.action === a); if (!t) return doAction(a);
  if (Math.hypot(t.pos.x - player.pos.x, t.pos.z - player.pos.z) < 2.8) return doAction(a);
  walkTo(v2.copy(t.pos).addScaledVector(t.normal, t.deep + 1), a, Math.atan2(t.normal.x, t.normal.z));
}
let hov = null; function hover() { const tip = $('#tip'); if (!hov || S.overlay || S.busy || S.idle) { tip.classList.remove('on'); document.body.style.cursor = ''; return; } const h = pick(hov.x, hov.y); if (h && h.action.label) { tip.textContent = h.action.label; tip.classList.add('on'); tip.style.transform = `translate(${Math.min(hov.x + 16, innerWidth - 220)}px,${hov.y + 18}px)`; document.body.style.cursor = 'pointer'; } else { tip.classList.remove('on'); document.body.style.cursor = ''; } }

/* ---------- vidéos qui s'animent quand on s'approche ---------- */
let live = null;
function stopLive() { if (!live) return; const l = live; live = null; if (l.video) { l.video.pause(); l.video.removeAttribute('src'); l.video.load(); URL.revokeObjectURL(l.url); } if (l.tex) l.tex.dispose(); if (l.it.thumb) { l.it.mat.map = l.it.thumb; l.it.mat.needsUpdate = true; } if (l.it.badge) l.it.badge.visible = true; }
async function updateLive() {
  if (!S.room || S.overlay || S.busy) { if (live) stopLive(); return; } let best = null, bd = 5.5 ** 2; for (const t of S.room.tvs) { if (t.media.unplayable || !t.thumb) continue; const d = (t.a.pos.x - player.pos.x) ** 2 + (t.a.pos.z - player.pos.z) ** 2; if (d < bd) { bd = d; best = t; } }
  if (live && live.it !== best) stopLive(); if (!best || live) return; const L = live = { it: best };
  if (best.media.demo) { L.canvas = mk(640, 480); L.tex = canvasTex(L.canvas, false); L.t0 = performance.now(); }
  else { try { const blob = await best.media.getBlob(); if (live !== L) return; const v = L.video = document.createElement('video'); v.muted = v.loop = v.playsInline = true; L.url = URL.createObjectURL(blob); v.src = L.url; await v.play(); if (live !== L) return; L.tex = new THREE.VideoTexture(v); L.tex.colorSpace = THREE.SRGBColorSpace; } catch (e) { if (live === L) live = null; best.media.unplayable = true; return; } }
  best.mat.map = L.tex; best.mat.needsUpdate = true; if (best.badge) best.badge.visible = false;
}

/* ---------- visionneuse ---------- */
let vw = null;
function openViewer(m) { const list = m.folder.media.length ? m.folder.media : [m]; vw = { list, i: Math.max(0, list.indexOf(m)) }; S.overlay = 'viewer'; $('#viewer').classList.add('on'); $('#card').classList.remove('on'); showItem(); }
async function showItem() {
  const vs = vw; if (!vs) return; const m = vs.list[vs.i], st = $('#vstage'); if (vs.url) URL.revokeObjectURL(vs.url); vs.url = null; cancelAnimationFrame(vs.raf); st.innerHTML = '';
  $('#vcount').textContent = `${nf.format(vs.i + 1)} / ${nf.format(vs.list.length)}`; const cap = () => { $('#vtitle').textContent = stripExt(m.name); $('#vmeta').textContent = [m.date ? df.format(m.date) : '', m.folder.path].filter(Boolean).join(', '); }; cap();
  if (m.demo && m.kind === 'video') { const c = mk(960, 720); st.appendChild(c); const t0 = performance.now(); const lp = () => { demoFrame(m, (performance.now() - t0) / 1000, c); vs.raf = requestAnimationFrame(lp); }; lp(); return; }
  let blob; try { blob = await m.getBlob(); } catch (e) { st.innerHTML = '<p class="vmsg">Ce fichier n’est plus sur le disque.</p>'; return; } if (vw !== vs || vs.list[vs.i] !== m) return;
  if (!m.date) { m.date = (await exifDate(blob)) || m.demoDate || (blob.lastModified ? new Date(blob.lastModified) : null); cap(); } if (vw !== vs || vs.list[vs.i] !== m) return; vs.url = URL.createObjectURL(blob);
  const bad = (q) => { if (vw === vs) st.innerHTML = `<p class="vmsg">Le navigateur ne sait pas ${q} les fichiers .${esc(m.ext.toUpperCase())}. Il est rangé ici sur le disque :<br><small>${esc(m.folder.path)} / ${esc(m.name)}</small></p>`; };
  if (m.kind === 'photo') { const i = new Image(); i.onload = () => { if (vw === vs && vs.list[vs.i] === m) { st.innerHTML = ''; st.appendChild(i); $('#vback').style.backgroundImage = `url(${vs.url})`; } }; i.onerror = () => bad('afficher'); i.src = vs.url; }
  else { const v = document.createElement('video'); v.controls = v.autoplay = v.playsInline = true; v.src = vs.url; v.onerror = () => bad('lire'); st.appendChild(v); }
}
function step(d) { if (vw) { vw.i = (vw.i + d + vw.list.length) % vw.list.length; showItem(); } }
function closeViewer() { const vs = vw; if (!vs) return; vw = null; cancelAnimationFrame(vs.raf); $('#vstage').innerHTML = ''; $('#vback').style.backgroundImage = ''; if (vs.url) URL.revokeObjectURL(vs.url); S.overlay = null; $('#viewer').classList.remove('on'); }

/* ---------- ascenseur ---------- */
function buildList() {
  const fr = document.createDocumentFragment();
  for (const f of S.folders) { if (f.virtual) continue; const b = document.createElement('button'); b.className = 'efloor'; b.dataset.id = f.id; b.style.setProperty('--d', Math.min(f.depth, 7)); b.innerHTML = `<i></i><span class="n">${esc(roomTitle(f))}<span class="p">${esc(f.parent && f.parent.parent ? f.parent.path : '')}</span></span><em>${nf.format(f.total)}</em>`; b._s = norm(f.path + ' ' + f.name); b.firstChild.style.backgroundColor = WORLDS[f.world].swatch; b.firstChild.style.backgroundImage = `var(--pv-${f.world})`; fr.appendChild(b); }
  $('#elist').innerHTML = ''; $('#elist').appendChild(fr); for (const w in WORLDS) { const u = pvURL(w); if (u) document.documentElement.style.setProperty(`--pv-${w}`, `url(${u})`); }
}
function preview(f) { $('#epv').style.backgroundImage = `var(--pv-${f.world})`; $('#epv b').textContent = roomTitle(f); $('#epv span').textContent = `${WORLDS[f.world].name}, ${plural(f.total, 'souvenir', 'souvenirs')}`; }
function openElevator() { if (S.overlay || S.idle) return; S.overlay = 'elevator'; player.target = null; hideRing(); $('#elevator').classList.add('on'); $('#esearch').value = ''; filter(''); let r = S.current; while (r && r.virtual) r = r.parent; preview(r); for (const b of $('#elist').children) { const h = +b.dataset.id === r.id; b.classList.toggle('here', h); if (h) b.scrollIntoView({ block: 'center' }); } if (matchMedia('(pointer:fine)').matches) setTimeout(() => $('#esearch').focus(), 40); }
function closeElevator() { S.overlay = null; $('#elevator').classList.remove('on'); }
function filter(q) { const n = norm(q.trim()); $('#elist').classList.toggle('searching', !!n); for (const b of $('#elist').children) b.hidden = !!n && !b._s.includes(n); }
let ride = null;
async function rideStart(f) { // les étages défilent derrière la grille
  const el = $('#ride'), st = $('#strip'), up = f.depth <= S.current.depth, seq = [S.current.world]; const o = GALLERIES.filter((w) => w !== f.world && w !== S.current.world).sort(() => Math.random() - 0.5).slice(0, 5); seq.push(...o, f.world); if (up) seq.reverse();
  st.innerHTML = seq.map((w) => `<div style="background-color:${WORLDS[w].swatch};background-image:var(--pv-${w})"></div>`).join(''); $('#dial b').textContent = roomTitle(f); $('#dial span').textContent = up ? 'on monte ▲' : 'on descend ▼'; const H = innerHeight, n = seq.length - 1, y0 = up ? -n * H : 0, y1 = up ? 0 : -n * H;
  st.style.transition = 'none'; st.style.transform = `translateY(${y0}px)`; el.className = 'on'; await wait(30); el.className = 'on closed'; sfx.grille(); await wait(800); st.style.transition = 'transform 2.6s cubic-bezier(.5,0,.15,1)'; st.style.transform = `translateY(${y1}px)`; ride = wait(2650);
}
async function rideEnd() { await ride; sfx.ding(); $('#ride').className = 'on'; sfx.grille(); $('#strip').style.transition = 'opacity .7s'; $('#strip').style.opacity = 0; $('#ride').style.background = 'transparent'; await wait(780); $('#ride').className = ''; $('#strip').style.opacity = 1; $('#ride').style.background = ''; }

/* ---------- repères ---------- */
function updateHud() { const f = S.current, ch = []; for (let p = f; p; p = p.parent) ch.unshift(p); const bc = $('#crumbs'); bc.innerHTML = ''; ch.forEach((p, i) => { const b = document.createElement('button'); b.textContent = roomTitle(p) + (i === ch.length - 1 && f.parts > 1 ? `, salle ${S.part + 1} sur ${f.parts}` : ''); if (i === ch.length - 1) b.className = 'cur'; else b.onclick = () => goTo(p, 0, { type: 'entrance' }); bc.appendChild(b); if (i < ch.length - 1) { const s = document.createElement('span'); s.textContent = '/'; bc.appendChild(s); } }); }

/* ---------- commandes ---------- */
function initInput() {
  const cv = E.renderer.domElement, ptr = new Map();
  cv.addEventListener('pointerdown', (e) => { ac(); if (S.overlay || !S.room || S.idle) return; cv.setPointerCapture(e.pointerId); if (e.pointerType !== 'mouse' && e.clientX < innerWidth * 0.42 && e.clientY > innerHeight * 0.55 && !joy.active) { Object.assign(joy, { active: true, id: e.pointerId, ox: e.clientX, oy: e.clientY, x: 0, y: 0 }); const j = $('#joy'); j.style.left = e.clientX + 'px'; j.style.top = e.clientY + 'px'; j.classList.add('on'); $('#joy .knob').style.transform = 'translate(-50%,-50%)'; player.target = null; hideRing(); return; } ptr.set(e.pointerId, { x: e.clientX, y: e.clientY, sx: e.clientX, sy: e.clientY, t: performance.now() }); });
  cv.addEventListener('pointermove', (e) => { if (e.pointerType === 'mouse') hov = { x: e.clientX, y: e.clientY }; if (joy.active && e.pointerId === joy.id) { let dx = e.clientX - joy.ox, dy = e.clientY - joy.oy; const l = Math.hypot(dx, dy); if (l > 52) { dx *= 52 / l; dy *= 52 / l; } joy.x = dx / 52; joy.y = dy / 52; $('#joy .knob').style.transform = `translate(calc(-50% + ${dx}px),calc(-50% + ${dy}px))`; return; } const p = ptr.get(e.pointerId); if (!p) return; if (Math.hypot(e.clientX - p.sx, e.clientY - p.sy) > 6) p.moved = true; if (p.moved) { const k = e.pointerType === 'mouse' ? 0.0036 : 0.0055; player.yaw += (e.clientX - p.x) * k; player.pitch = clamp(player.pitch + (e.clientY - p.y) * k, -1.2, 1.35); if (player.target) player.target.keep = true; } p.x = e.clientX; p.y = e.clientY; });
  const end = (e) => { if (joy.active && e.pointerId === joy.id) { joy.active = false; $('#joy').classList.remove('on'); return; } const p = ptr.get(e.pointerId); if (!p) return; ptr.delete(e.pointerId); if (!p.moved && e.type === 'pointerup' && performance.now() - p.t < 600) interactAt(e.clientX, e.clientY); };
  cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end); cv.addEventListener('pointerleave', () => { hov = null; });
  cv.addEventListener('wheel', (e) => { if (S.overlay || !S.room || S.idle || S.busy || S.walking) return; e.preventDefault(); player.target = null; hideRing(); const d = -Math.sign(e.deltaY) * 1.6; player.vel.x += -Math.sin(player.yaw) * d; player.vel.z += -Math.cos(player.yaw) * d; }, { passive: false });
  addEventListener('keydown', (e) => {
    if (e.target.tagName === 'INPUT') { if (e.key === 'Escape') { closeElevator(); e.target.blur(); } if (e.key === 'Enter' && e.target.id === 'esearch') [...$('#elist').children].find((b) => !b.hidden)?.click(); return; }
    if (S.overlay === 'viewer') { if (e.key === 'Escape') closeViewer(); if (e.key === 'ArrowRight') step(1); if (e.key === 'ArrowLeft') step(-1); return; } if (S.overlay === 'elevator') { if (e.key === 'Escape') closeElevator(); return; } if (!S.room || S.idle) return;
    if (e.code === 'KeyE' || e.code === 'Space') { e.preventDefault(); return openElevator(); } if (e.code === 'Backspace' && S.current.parent && !S.busy) { e.preventDefault(); const p = S.current.parent; return goTo(p, Math.floor(p.children.indexOf(S.current) / DOORS), { type: 'child', child: S.current }); }
    keys.add(e.code); if (e.code.startsWith('Arrow')) e.preventDefault();
  });
  addEventListener('keyup', (e) => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
  $('#vclose').onclick = closeViewer; $('#vprev').onclick = () => step(-1); $('#vnext').onclick = () => step(1); let sw = null; $('#vstage').addEventListener('pointerdown', (e) => { if (e.target.tagName !== 'VIDEO') sw = e.clientX; }); $('#vstage').addEventListener('pointerup', (e) => { if (sw === null) return; const d = e.clientX - sw; sw = null; if (Math.abs(d) > 50) step(d < 0 ? 1 : -1); else if (e.target.id === 'vstage') closeViewer(); });
  $('#eclose').onclick = closeElevator; $('#esearch').oninput = (e) => filter(e.target.value); $('#elist').addEventListener('click', (e) => { const b = e.target.closest('.efloor'); if (!b) return; const f = S.folders[+b.dataset.id]; closeElevator(); if (f !== S.current || S.part) goTo(f, 0, { type: 'elevator' }, 'ride'); }); const pv = (e) => { const b = e.target.closest?.('.efloor'); if (b) preview(S.folders[+b.dataset.id]); }; $('#elist').addEventListener('pointerover', pv); $('#elist').addEventListener('focusin', pv);
  $('#belev').onclick = openElevator; $('#bhelp').onclick = () => $('#help').classList.toggle('on'); $('#help').onclick = () => $('#help').classList.remove('on'); $('#bsound').onclick = () => setMuted(!muted); setMuted(muted); $('#bfull').onclick = () => { if (document.fullscreenElement) document.exitFullscreen(); else document.documentElement.requestFullscreen?.().catch(() => {}); };
  $('#bq').onclick = () => { E.quality = { high: 'medium', medium: 'low', low: 'high' }[E.quality]; try { localStorage.setItem('musee6-q', E.quality); } catch (e) { /* rien */ } applyQuality(); perf.lock = true; };
}

/* ---------- boucle ---------- */
const perf = { t: 0, n: 0, lock: false, reset() { this.t = this.n = 0; } };
function watch(dt) { if (S.busy || S.overlay || perf.lock || document.hidden || dt > 0.5) return; perf.t += dt; perf.n++; if (perf.t < 4) return; const a = perf.t / perf.n; perf.reset(); if (E.quality === 'high' && a > 0.034) { E.quality = 'medium'; applyQuality(); } else if (E.quality === 'medium' && a > 0.042) { E.quality = 'low'; applyQuality(); } }
let last = 0, lt = 0;
function tick(now, force) {
  const raw = Math.max(0, (now - last) / 1000), dt = Math.min(0.05, raw); last = now; E.time.value += dt; const r = S.room;
  if (r) {
    if (S.idle) { idleCam(dt); } else updatePlayer(dt);
    r.frame = (r.frame || 0) + 1; for (const f of r.anims) f(dt, E.time.value); for (let i = r.fades.length - 1; i >= 0; i--) { const f = r.fades[i]; f.t += dt / 0.9; f.mat.color.setScalar(f.to * ease(Math.min(1, f.t))); if (f.t >= 1) r.fades.splice(i, 1); }
    if (r.envAt > 0 && !S.busy) { r.envAt -= dt; if (r.envAt <= 0 && E.quality !== 'low') finishRoom(r); }
    if (live && live.canvas) { demoFrame(live.it.media, (now - live.t0) / 1000, live.canvas); live.tex.needsUpdate = true; } if ((lt += dt) > 0.3) { lt = 0; updateLive(); if (!isMobile) hover(); }
    if (ring && ring.visible) ring.scale.setScalar(1 + Math.sin(now / 160) * 0.1);
    renderFrame(); watch(raw);
  }
}
let ia = 0; function idleCam(dt) { ia += dt * 0.05; const c = E.camera, r = S.room; r.W.idle ? r.W.idle(r, c, ia) : c.position.set(0, 1.7, 0); player.pos.copy(c.position); }
function loop(now) { if (!window.__stop) tick(now); requestAnimationFrame(loop); }

/* ---------- démonstration ---------- */
function demoTree() {
  const sets = {}; for (const el of document.querySelectorAll('script[id^="a:"]')) { const m = /^a:(mer|ville|montagne|famille)(\d+)\.jpg$/.exec(el.id); if (m) (sets[m[1]] ||= []).push(el.id.slice(2)); }
  const spec = [['1994 Mariage', 1994, 'ville famille', 17, 1], ['1998', 1998, null, 0, 0, [['Vacances à la mer', 'mer', 22, 2], ['Noël chez mamie', 'famille', 14, 1], ['Le petit train de Paris', 'ville', 12, 0]]], ['2003 Japon', 2003, 'ville mer', 20, 1], ['2006 Ski dans les Alpes', 2006, 'montagne', 16, 1], ['2009 Bretagne', 2009, 'mer montagne', 88, 4], ['2012 Forêt et camping', 2012, 'montagne famille', 14, 0], ['2016 Caméscope', 2016, 'famille mer ville', 5, 9], ['2019 Voyage en avion', 2019, 'mer ville montagne', 18, 1], ['2022 Été au soleil', 2022, 'mer ville', 16, 0]];
  const root = new Folder('Disque de la famille', null), r = rng(5); let n = 0;
  const fill = (f, y, th, np, nv) => { const pool = th.split(' ').flatMap((t) => sets[t] || []); for (let i = 0; i < np + nv; i++) { const v = i >= np, img = pool[(i * 7 + n) % pool.length], d = new Date(y, 6, 2 + Math.floor(i / 3)); n++; addMedia(f, v ? `Film ${i - np + 1}.mp4` : `IMG_${1000 + n * 3}.jpg`, async () => assetBlob(img), { demo: true, demoImg: img, demoDate: d, date: d, lm: +d }); } };
  for (const [nm, y, th, np, nv, kids] of spec) { const f = root.child(nm); if (kids) for (const [k, t, a, b] of kids) fill(f.child(k), y, t, a, b); else fill(f, y, th, np, nv); } return root;
}

/* ---------- ouverture ---------- */
const why = (e) => ` (détail : ${e?.name || 'Erreur'}, ${String(e?.message || e).slice(0, 160)})`;
const LINUX = /Linux/.test(navigator.userAgent) && !/Android/.test(navigator.userAgent) ? 'Si les photos sont sur un disque externe et que Chromium vient de la logithèque Ubuntu, il faut l’autoriser une fois dans un terminal : sudo snap connect chromium:removable-media. Firefox marche aussi.' : '';
async function startMuseum(root) {
  if (!root) return scanErr('Aucun dossier lu.'); const r = finalize(root); if (!r.total) return scanErr(S.skipErr ? 'Le navigateur n’a pas le droit de lire ce dossier. ' + LINUX + why(S.skipErr) : 'Aucune photo ni vidéo trouvée dans ce dossier. ' + LINUX);
  S.root = r; S.museumName = $('#mname').value.trim() || 'Musée des souvenirs'; try { localStorage.setItem('musee-nom', S.museumName); } catch (e) { /* rien */ }
  $('#scanmsg').textContent = 'On ouvre les portes…'; await intro; buildList(); S.idle = false; $('#fade').classList.remove('off'); await wait(500); $('#start').classList.add('gone'); $('#hud').classList.add('on');
  S.buildErr = null; await goTo(r, 0, { type: 'entrance' }, 'none');
  if (S.buildErr) { S.idle = true; $('#start').classList.remove('gone'); $('#hud').classList.remove('on'); $('#fade').classList.add('off'); return scanErr('Le dossier est lu, mais la salle 3D n’a pas pu se construire.' + why(S.buildErr)); }
  try { if (!sessionStorage.getItem('aide6')) { sessionStorage.setItem('aide6', 1); setTimeout(() => $('#help').classList.add('on'), 3800); } } catch (e) { /* rien */ }
}
const scanStart = () => { resetScan(); S.skipErr = null; S.mediaCount = 0; $('#start').classList.add('scanning'); $('#scanmsg').textContent = 'Lecture du disque…'; }, scanErr = (m) => { $('#start').classList.remove('scanning'); $('#starterr').textContent = m; };
async function run(p) { scanStart(); await breathe(); try { const root = await p(); await stampDates(root); await startMuseum(root); } catch (e) { console.error(e); scanErr('L’ouverture a échoué.' + why(e)); } }
let intro = Promise.resolve();
async function boot() {
  try { initEngine($('#c')); } catch (e) { console.error(e); $('#fade').classList.add('off'); $('#bopen').disabled = $('#bdemo').disabled = $('#balt').disabled = true; return scanErr('Ce navigateur n’arrive pas à afficher la 3D. Activez l’accélération matérielle dans ses réglages, ou essayez Firefox.' + why(e)); }
  initInput(); addEventListener('resize', () => { E.camera.aspect = innerWidth / innerHeight; E.baseFov = innerWidth < innerHeight ? 78 : 64; E.camera.fov = E.baseFov; E.camera.updateProjectionMatrix(); applyQuality(); }); requestAnimationFrame(loop);
  try { const n = localStorage.getItem('musee-nom'); if (n && n !== 'Musée des souvenirs') $('#mname').value = n; } catch (e) { /* rien */ }
  const inp = $('#dirinput'), fr = (() => { try { return self !== top; } catch (e) { return true; } })();
  // Le champ « dossier » classique passe partout. showDirectoryPicker refuse /run (disques externes sous Linux) et le dossier personnel : il ne sert que de secours.
  const pick = () => { ac(); $('#starterr').textContent = ''; inp.value = ''; inp.click(); };
  $('#bopen').onclick = pick;
  inp.onchange = () => { const files = [...inp.files]; if (files.length) run(async () => scanFileList(files)); else scanErr('Le navigateur n’a renvoyé aucun fichier. ' + LINUX); };
  $('#balt').onclick = async () => {
    if (!window.showDirectoryPicker || fr) return pick(); ac(); $('#starterr').textContent = ''; let h;
    try { h = await showDirectoryPicker({ mode: 'read', id: 'souvenirs' }); } catch (e) { return scanErr('Pas de dossier ouvert. Le plus sûr : le gros bouton, ou glisser le dossier sur cette page. ' + LINUX); }
    run(() => scanHandle(h));
  };
  $('#bdemo').onclick = () => { ac(); S.demo = true; run(async () => demoTree()); };
  const st = $('#start'); addEventListener('dragover', (e) => { if (!S.idle) return; e.preventDefault(); st.classList.add('drag'); }); addEventListener('dragleave', (e) => { if (!e.relatedTarget) st.classList.remove('drag'); }); addEventListener('drop', (e) => { if (!S.idle) return; e.preventDefault(); st.classList.remove('drag'); const en = [...(e.dataTransfer?.items || [])].map((i) => i.webkitGetAsEntry?.()).filter(Boolean); if (en.length) run(() => scanEntries(en)); });
  $('#bquit').onclick = () => location.reload();
  try { await Promise.race([Promise.all(['600 40px Fraunces', '400 40px Fraunces', '800 40px Archivo', '500 40px Archivo', "700 40px 'Archivo Narrow'"].map((f) => document.fonts.load(f))), wait(1500)]); } catch (e) { /* rien */ }
  S.idle = true; const d = finalize(demoTree()); S.root = d; intro = goTo(d, 0, { type: 'entrance' }, 'none'); await intro;
}
window.__m = { S, E, player, goTo, doAction, tick, keys, THREE, WORLDS, demoTree, finalize, startMuseum, camPose, Q, finishRoom, setQ(q) { E.quality = q; applyQuality(); perf.lock = true; } };
boot();
