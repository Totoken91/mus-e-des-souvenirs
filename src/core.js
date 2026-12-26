/* ============================================================
   Musée des souvenirs — une salle par dossier
   ============================================================ */

export const PHOTO_EXT = new Set(['jpg', 'jpeg', 'jfif', 'png', 'gif', 'webp', 'bmp', 'avif', 'heic', 'heif', 'tif', 'tiff']);
export const VIDEO_EXT = new Set(['mp4', 'm4v', 'mov', 'webm', 'ogv', 'avi', 'wmv', 'mpg', 'mpeg', '3gp', 'mts', 'm2ts', 'mkv', 'mod', 'vob', 'flv']);
export const PLAYABLE_VIDEO = new Set(['mp4', 'm4v', 'mov', 'webm', 'ogv']);

export const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
export const collator = new Intl.Collator('fr', { numeric: true, sensitivity: 'base' });
export function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
export function rng(seed) { let s = (seed >>> 0) || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; }
export const nf = new Intl.NumberFormat('fr-FR');
export const df = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', year: 'numeric' });
export const norm = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
export function plural(n, one, many) { return `${nf.format(n)} ${n > 1 ? many : one}`; }
export function stripExt(n) { const i = n.lastIndexOf('.'); return i > 0 ? n.slice(0, i) : n; }
export function fmtDur(s) { if (!isFinite(s)) return ''; s = Math.round(s); const m = Math.floor(s / 60); return `${m} min ${String(s % 60).padStart(2, '0')}`; }

export const S = {
  museumName: 'Musée des souvenirs',
  root: null, folders: [], mediaCount: 0,
  current: null, part: 0, room: null,
  overlay: null, demo: false, busy: false,
};

/* ============================================================
   Arborescence
   ============================================================ */
export class Folder {
  constructor(name, parent) {
    this.name = name; this.parent = parent;
    this.children = []; this.childMap = new Map(); this.media = [];
    this.total = 0; this.depth = parent ? parent.depth + 1 : 0;
    this.path = parent ? (parent.path ? parent.path + ' / ' + name : name) : name;
  }
  child(name) {
    let c = this.childMap.get(name);
    if (!c) { c = new Folder(name, this); this.childMap.set(name, c); this.children.push(c); }
    return c;
  }
}

function skipDir(name) {
  return /^[.$]/.test(name) || /^(system volume information|__macosx|recycler|found\.\d+)$/i.test(name);
}

export function addMedia(folder, name, getBlob, extra = {}) {
  if (name.startsWith('.') || name.startsWith('~')) return false;
  const i = name.lastIndexOf('.');
  if (i < 0) return false;
  const ext = name.slice(i + 1).toLowerCase();
  const kind = PHOTO_EXT.has(ext) ? 'photo' : VIDEO_EXT.has(ext) ? 'video' : null;
  if (!kind) return false;
  folder.media.push({ id: S.mediaCount++, name, ext, kind, folder, getBlob, date: null, ...extra });
  return true;
}

const CHUNK = 20, BIG = 40, GROUP = 10;
export const DOORS = 10;
const dfShort = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'short' });
const dfMonth = new Intl.DateTimeFormat('fr-FR', { month: 'short', year: 'numeric' });
export function mediaOf(f) { return f.media.length ? f.media : f.children.flatMap(mediaOf); }
function rangeLabel(items, from, to) {
  const ts = items.map((m) => m.lm ?? (m.file ? m.file.lastModified : m.demoDate ? m.demoDate.getTime() : 0)).filter((t) => t > 0);
  if (ts.length >= 2) {
    const a = new Date(Math.min(...ts)), b = new Date(Math.max(...ts));
    if (b - a > 86400000 * 1.5) {
      if (a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth()) return `${a.getDate()} → ${dfShort.format(b)} ${b.getFullYear()}`;
      if (a.getFullYear() === b.getFullYear()) return `${dfShort.format(a)} → ${dfShort.format(b)} ${b.getFullYear()}`;
      return `${dfMonth.format(a)} → ${dfMonth.format(b)}`;
    }
  }
  return `Photos ${nf.format(from)} à ${nf.format(to)}`;
}
function setTotals(f) {
  f.children.forEach(setTotals);
  f.total = f.media.length + f.children.reduce((s, c) => s + c.total, 0);
  f.photos = f.media.filter((m) => m.kind === 'photo').length;
  f.videos = f.media.length - f.photos;
}
// un dossier de 2 000 photos devient des salles de 20, regroupées par tranches de 12 salles
function chunkify(f) {
  if (f.media.length <= BIG) return;
  let nodes = [];
  for (let i = 0; i < f.media.length; i += CHUNK) {
    const g = f.media.slice(i, i + CHUNK);
    const c = new Folder(rangeLabel(g, i + 1, i + g.length), f); c.virtual = true; c.media = g; c.first = i + 1; c.last = i + g.length;
    g.forEach((m) => { m.folder = c; });
    nodes.push(c);
  }
  while (nodes.length > GROUP) {
    const next = [], ng = Math.ceil(nodes.length / GROUP), size = Math.ceil(nodes.length / ng);
    for (let i = 0; i < nodes.length; i += size) {
      const sl = nodes.slice(i, i + size);
      const t = new Folder(rangeLabel(sl.flatMap(mediaOf), sl[0].first, sl[sl.length - 1].last), f); t.virtual = true; t.first = sl[0].first; t.last = sl[sl.length - 1].last;
      t.children = sl; sl.forEach((c) => { c.parent = t; });
      next.push(t);
    }
    nodes = next;
  }
  f.media = [];
  nodes.forEach(setTotals);
  f.children.push(...nodes);
}
// dates des bornes de chaque salle découpée (pour des titres « 3 → 18 août 2009 » plutôt que « Photos 41 à 60 »)
export async function stampDates(root) {
  const todo = [];
  const walk = (f) => {
    f.children.forEach(walk);
    if (f.media.length <= BIG) return;
    const sorted = f.media.slice().sort((a, b) => collator.compare(a.name, b.name));
    for (let i = 0; i < sorted.length; i += CHUNK) todo.push(sorted[i], sorted[Math.min(i + CHUNK, sorted.length) - 1]);
  };
  walk(root);
  const list = todo.filter((m) => !m.file && m.lm == null), total = list.length;
  if (!total) return;
  let done = 0;
  const worker = async () => {
    while (list.length) {
      const m = list.pop();
      try { const f = await m.getBlob(); m.lm = f.lastModified; } catch (e) { m.lm = 0; }
      if (++done % 150 === 0) $('#scanmsg').textContent = `Lecture des dates… ${Math.round(done / total * 100)} %`;
    }
  };
  await Promise.all(Array.from({ length: 24 }, worker));
}
export function finalize(root) {
  S.folders = [];
  const walk = (f) => {
    f.children.sort((a, b) => collator.compare(a.name, b.name));
    f.media.sort((a, b) => collator.compare(a.name, b.name));
    f.children.forEach(walk);
    f.children = f.children.filter((c) => c.total > 0);
    chunkify(f);
    f.total = f.media.length + f.children.reduce((s, c) => s + c.total, 0);
    f.photos = f.media.filter((m) => m.kind === 'photo').length;
    f.videos = f.media.length - f.photos;
  };
  walk(root);
  // « Disque/Photos » sans rien d'autre : on saute les dossiers-racine vides à enfant unique
  while (root.media.length === 0 && root.children.length === 1) {
    const c = root.children[0]; c.parent = null; root = c;
  }
  normalize(root);
  const order = (f, depth) => {
    f.depth = depth; f.id = S.folders.length; S.folders.push(f);
    f.path = f.parent ? (f.parent.parent ? f.parent.path + ' / ' + f.name : f.name) : f.name;
    f.hub = f.children.length > 0; f.parts = f.hub ? Math.max(1, Math.ceil(f.children.length / DOORS)) : 1;
    f.children.forEach((c) => order(c, depth + 1));
  };
  order(root, 0);
  assignWorlds(root);
  return root;
}

let scanCount = 0;
export function resetScan() { scanCount = 0; }
function scanProgress(force) {
  scanCount++;
  if (force || scanCount % 97 === 0) $('#scanmsg').textContent = `${plural(scanCount, 'fichier parcouru', 'fichiers parcourus')}…`;
}
export const breathe = () => new Promise((r) => setTimeout(r, 0));

export async function scanHandle(dirHandle) {
  const root = new Folder(dirHandle.name, null);
  const walk = async (h, folder) => {
    // un dossier illisible (droits, lien cassé) est sauté : il ne doit pas fermer tout le musée
    try {
      for await (const [name, child] of h.entries()) {
        if (child.kind === 'directory') { if (!skipDir(name)) await walk(child, folder.child(name)); }
        else { addMedia(folder, name, () => child.getFile()); scanProgress(); if (scanCount % 400 === 0) await breathe(); }
      }
    } catch (e) { console.warn('dossier sauté', h.name, e); S.skipped = (S.skipped || 0) + 1; S.skipErr = e; }
  };
  S.skipped = 0; S.skipErr = null;
  await walk(dirHandle, root);
  return root;
}

export function scanFileList(files) {
  let root = null;
  for (const file of files) {
    const parts = (file.webkitRelativePath || file.name).split('/');
    if (!root) root = new Folder(parts.length > 1 ? parts[0] : 'Souvenirs', null);
    let f = root, ok = true;
    for (let i = 1; i < parts.length - 1; i++) { if (skipDir(parts[i])) { ok = false; break; } f = f.child(parts[i]); }
    if (ok) addMedia(f, parts[parts.length - 1], async () => file, { file });
  }
  return root;
}

export async function scanEntries(entries) {
  const readAll = (dir) => new Promise((res) => {
    const reader = dir.createReader(); const out = [];
    const next = () => reader.readEntries((batch) => { if (!batch.length) res(out); else { out.push(...batch); next(); } }, () => res(out));
    next();
  });
  const walk = async (entry, folder) => {
    if (entry.isDirectory) {
      if (skipDir(entry.name)) return;
      const f = folder.child(entry.name);
      for (const e of await readAll(entry)) await walk(e, f);
    } else {
      addMedia(folder, entry.name, () => new Promise((res, rej) => entry.file(res, rej)));
      scanProgress(); if (scanCount % 400 === 0) await breathe();
    }
  };
  let root;
  if (entries.length === 1 && entries[0].isDirectory) {
    root = new Folder(entries[0].name, null);
    for (const e of await readAll(entries[0])) await walk(e, root);
  } else {
    root = new Folder('Souvenirs', null);
    for (const e of entries) await walk(e, root);
  }
  return root;
}

/* ============================================================
   Date EXIF
   ============================================================ */
export async function exifDate(blob) {
  try {
    const buf = await blob.slice(0, 131072).arrayBuffer();
    const v = new DataView(buf);
    if (v.byteLength < 4 || v.getUint16(0) !== 0xFFD8) return null;
    let o = 2;
    while (o + 10 < v.byteLength) {
      const m = v.getUint16(o);
      if ((m & 0xFF00) !== 0xFF00) break;
      const len = v.getUint16(o + 2);
      if (m === 0xFFE1 && v.getUint32(o + 4) === 0x45786966) return parseTiff(v, o + 10);
      o += 2 + len;
    }
  } catch (e) { /* rien */ }
  return null;
}
function parseTiff(v, t) {
  const le = v.getUint16(t) === 0x4949;
  const u16 = (p) => v.getUint16(p, le), u32 = (p) => v.getUint32(p, le);
  const readIFD = (p, cb) => {
    if (p + 2 > v.byteLength) return;
    const n = u16(p);
    for (let i = 0; i < n; i++) { const e = p + 2 + i * 12; if (e + 12 > v.byteLength) return; cb(u16(e), e); }
  };
  const readStr = (e) => {
    const cnt = u32(e + 4); const off = cnt > 4 ? t + u32(e + 8) : e + 8; let s = '';
    for (let i = 0; i < cnt - 1 && off + i < v.byteLength; i++) s += String.fromCharCode(v.getUint8(off + i));
    return s;
  };
  let exifPtr = null, dt = null;
  readIFD(t + u32(t + 4), (tag, e) => { if (tag === 0x8769) exifPtr = t + u32(e + 8); if (tag === 0x0132) dt = readStr(e); });
  if (exifPtr) readIFD(exifPtr, (tag, e) => { if (tag === 0x9003) dt = readStr(e) || dt; });
  const m = dt && dt.match(/^(\d{4}):(\d{2}):(\d{2})/);
  if (!m || m[1] === '0000') return null;
  return new Date(+m[1], +m[2] - 1, +m[3]);
}


// un dossier qui contient à la fois des sous-dossiers et des photos : ses photos ont leur propre salle
function normalize(f) {
  f.children.forEach(normalize);
  if (f.children.length && f.media.length) {
    const c = new Folder(f.name, f); c.virtual = true; c.loose = true; c.media = f.media; c.media.forEach((m) => { m.folder = c; }); f.media = [];
    setTotals(c); f.children.unshift(c); setTotals(f);
  }
}
export const GALLERIES = ['palais', 'patio', 'bambou', 'tokyo', 'metro', 'ocean', 'glace', 'orbite', 'maison', 'cinema'];
const HINTS = [[/japon|tokyo|kyoto|osaka|asie|chine|coree|vietnam|thai/, ['tokyo', 'bambou']], [/noel|reveillon|mamie|papi|maison|famille|anniversaire|naissance|bebe/, ['maison']], [/mer\b|plage|ocean|plongee|bateau|bretagne|corse|ile\b|phare|piscine|aquarium/, ['ocean', 'patio']], [/ski|neige|montagne|hiver|alpes|glac|patin/, ['glace']], [/paris|metro|londres|train|new york/, ['metro', 'tokyo']], [/mariage|bapteme|communion|chateau|musee|versailles|rome|italie/, ['palais']], [/film|video|camescope|cinema|spectacle|concert/, ['cinema']], [/espagne|maroc|mexique|portugal|ete\b|vacances|soleil|afrique|tunisie|algerie|senegal|antilles|martinique|guadeloupe/, ['patio', 'ocean']], [/foret|camping|rando|jardin|campagne/, ['bambou']], [/espace|nuit|futur|avion|voyage/, ['orbite']]];
export function assignWorlds(root) {
  const r = rng(hash(root.name) + 11); let bag = [];
  const draw = (avoid) => {
    if (bag.length < 3) { const n = GALLERIES.slice(); for (let i = n.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [n[i], n[j]] = [n[j], n[i]]; } bag = bag.concat(n); }
    let i = bag.findIndex((k) => !avoid.includes(k)); if (i < 0) i = 0; return bag.splice(i, 1)[0];
  };
  const walk = (f) => {
    if (f.hub) f.world = f.depth === 0 ? 'rotonde' : (f.depth % 2 ? 'nuages' : 'rotonde');
    let prev = [];
    f.children.forEach((c) => {
      if (!c.children.length) {
        const nm = norm(c.virtual ? '' : c.name), hint = HINTS.filter(([re]) => re.test(nm)).flatMap(([, w]) => w).filter((w) => !prev.includes(w));
        c.world = c.videos > c.photos ? 'cinema' : hint.length ? hint[0] : draw(prev);
        const k = bag.indexOf(c.world); if (hint.length && k >= 0) bag.splice(k, 1);
        prev = [c.world, ...prev].slice(0, 3);
      }
      walk(c);
    });
  };
  if (!root.hub) root.world = 'palais';
  walk(root);
}
