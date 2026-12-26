const $ = (q) => document.querySelector(q);
let actx = null;
export function ac() { if (!actx) { try { actx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { actx = null; } } if (actx && actx.state === 'suspended') actx.resume().catch(() => {}); return actx; }
let master = null; export let muted = (() => { try { return localStorage.getItem('musee-son') === '0'; } catch (e) { return false; } })();
export function out() { const a = ac(); if (!master) { master = a.createGain(); master.gain.value = muted ? 0 : 1.4; master.connect(a.destination); } return master; }
export function setMuted(m) {
  muted = m; try { localStorage.setItem('musee-son', m ? '0' : '1'); } catch (e) { /* rien */ }
  if (master) master.gain.setTargetAtTime(m ? 0 : 1.4, actx.currentTime, 0.08);
  const b = $('#bsound'); if (b) { b.classList.toggle('off', m); b.title = m ? 'Activer le son' : 'Couper le son'; }
}
['pointerdown', 'keydown', 'touchstart'].forEach((ev) => addEventListener(ev, () => { if (actx && actx.state === 'suspended') actx.resume().catch(() => {}); }, { passive: true }));

/* ambiance sonore propre à chaque aile (tout est synthétisé) */
let noiseBuf = null, amb = null;
function noise() {
  const a = ac(); if (noiseBuf) return noiseBuf;
  noiseBuf = a.createBuffer(1, a.sampleRate * 4, a.sampleRate); const d = noiseBuf.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  return noiseBuf;
}
export function setAmbience(key) {
  const a = ac(); if (!a) return;
  if (amb && amb.key === key) return;
  if (amb) { const old = amb; clearInterval(old.timer); old.bus.gain.setTargetAtTime(0.0001, a.currentTime, 0.35); setTimeout(() => { old.nodes.forEach((n) => { try { n.stop(); } catch (e) { /* déjà arrêté */ } }); old.bus.disconnect(); }, 2200); }
  const bus = a.createGain(); bus.gain.value = 0.0001; bus.connect(out()); bus.gain.setTargetAtTime(1, a.currentTime + 0.3, 0.6);
  const A = { key, bus, nodes: [], events: [] }; amb = A;
  const bed = (type, f, q, gain, lfo = 0, lfoF = 0.1) => {
    const src = a.createBufferSource(); src.buffer = noise(); src.loop = true; src.loopStart = Math.random();
    const fl = a.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q;
    const g = a.createGain(); g.gain.value = gain; src.connect(fl).connect(g).connect(bus); src.start(); A.nodes.push(src);
    if (lfo) { const o = a.createOscillator(), og = a.createGain(); o.frequency.value = lfoF; og.gain.value = gain * lfo; o.connect(og).connect(g.gain); o.start(); A.nodes.push(o); }
    return g;
  };
  const tone = (f, gain, type = 'sine') => { const o = a.createOscillator(), g = a.createGain(); o.type = type; o.frequency.value = f; g.gain.value = gain; o.connect(g).connect(bus); o.start(); A.nodes.push(o); return { o, g }; };
  const burst = (t, dur, type, f, q, gain) => {
    const src = a.createBufferSource(); src.buffer = noise(); const fl = a.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q;
    const g = a.createGain(); g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain, t + Math.min(0.01, dur / 4)); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    src.connect(fl).connect(g).connect(bus); src.start(t, Math.random() * 3, dur + 0.05);
  };
  const bell = (t, f, gain, dec = 2.2, partial = 2.76) => {
    for (const [mul, gm] of [[1, 1], [partial, 0.35]]) {
      const o = a.createOscillator(), g = a.createGain(); o.frequency.value = f * mul;
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain * gm, t + 0.005); g.gain.exponentialRampToValueAtTime(0.0001, t + dec / mul ** 0.3);
      o.connect(g).connect(bus); o.start(t); o.stop(t + dec + 0.1);
    }
  };
  const chirp = (t, f0, f1, dur, gain) => {
    const o = a.createOscillator(), g = a.createGain(); o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + dur);
    g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain, t + dur * 0.2); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(bus); o.start(t); o.stop(t + dur + 0.02);
  };
  const every = (min, max, fn) => A.events.push({ min, max, fn, next: a.currentTime + min * Math.random() + 0.5 });
  const tick = (period, f, gain) => { let k = 0; every(period, period, (t) => { burst(t, 0.03, 'bandpass', k++ % 2 ? f : f * 0.8, 6, gain); }); };
  bed('lowpass', 180, 0.5, 0.05, 0.3, 0.07); // souffle de la pièce
  switch (key) {
    case 'maison': bed('lowpass', 420, 0.7, 0.07, 0.5, 0.6); every(0.04, 0.35, (t) => burst(t, 0.012 + Math.random() * 0.03, 'highpass', 1800 + Math.random() * 3000, 0.7, 0.02 + Math.random() * 0.06)); tick(1, 2600, 0.2); break;
    case 'cinema': { const g = bed('bandpass', 1300, 0.8, 0.05); const o = a.createOscillator(), og = a.createGain(); o.frequency.value = 24; og.gain.value = 0.025; o.connect(og).connect(g.gain); o.start(); A.nodes.push(o); tone(50, 0.012); break; }
    case 'bambou': { bed('bandpass', 900, 0.6, 0.05, 0.8, 0.11); bed('bandpass', 2600, 1.2, 0.012, 0.9, 0.17); const sc = [392, 440, 523, 587, 659, 784]; every(5, 11, (t) => { const n = 1 + Math.floor(Math.random() * 3); for (let i = 0; i < n; i++) bell(t + i * 0.5, sc[Math.floor(Math.random() * 6)], 0.035, 3.5); }); every(7, 14, (t) => burst(t, 0.07, 'bandpass', 520, 9, 0.5)); every(0.4, 1.6, (t) => chirp(t, 4300, 4500, 0.035, 0.006)); break; }
    case 'tokyo': bed('highpass', 2600, 0.4, 0.028, 0.2, 0.2); bed('lowpass', 500, 0.5, 0.08, 0.3, 0.05); tone(100, 0.006, 'sawtooth'); every(0.15, 0.6, (t) => burst(t, 0.03, 'bandpass', 2200 + Math.random() * 2000, 8, 0.05)); break;
    case 'metro': bed('lowpass', 110, 0.8, 0.3, 0.4, 0.04); every(12, 25, (t) => burst(t, 0.12, 'bandpass', 700, 3, 0.3)); break;
    case 'ocean': bed('lowpass', 260, 1.2, 0.22, 0.5, 0.06); every(1.5, 5, (t) => { const n = 3 + Math.floor(Math.random() * 6); for (let i = 0; i < n; i++) chirp(t + i * 0.07, 280 + Math.random() * 200, 700 + Math.random() * 500, 0.06, 0.03); }); every(16, 32, (t) => { chirp(t, 130, 230, 1.6, 0.09); chirp(t + 1.7, 230, 95, 2.2, 0.08); }); break;
    case 'glace': bed('bandpass', 520, 3, 0.09, 0.9, 0.07); bed('bandpass', 1400, 5, 0.03, 0.9, 0.11); every(4, 10, (t) => bell(t, 1800 + Math.random() * 1600, 0.02, 2.4)); every(14, 28, (t) => burst(t, 0.5, 'lowpass', 160, 2, 0.6)); break;
    case 'orbite': tone(55, 0.02); tone(82.4, 0.012); tone(110.3, 0.008); bed('lowpass', 300, 0.6, 0.06); every(6, 13, (t) => bell(t, 880 * (Math.random() < 0.5 ? 1 : 1.5), 0.012, 1.4, 2)); break;
    case 'patio': bed('bandpass', 1500, 0.5, 0.045, 0.3, 0.3); bed('lowpass', 700, 0.5, 0.04, 0.6, 0.07); every(0.05, 0.25, (t) => chirp(t, 700 + Math.random() * 900, 1100 + Math.random() * 900, 0.03, 0.008)); every(4, 10, (t) => { const n = 2 + Math.floor(Math.random() * 4), base = 2600 + Math.random() * 1200; for (let i = 0; i < n; i++) chirp(t + i * 0.12, base, base * 1.3, 0.07, 0.018); }); break;
    case 'nuages': bed('bandpass', 420, 0.5, 0.12, 0.7, 0.05); { const sc = [523, 659, 784, 988, 1175]; every(3, 7, (t) => bell(t, sc[Math.floor(Math.random() * 5)], 0.022, 5, 2)); } break;
    case 'palais': case 'rotonde': bed('lowpass', 320, 0.5, 0.06, 0.4, 0.05); every(8, 18, (t) => { const f = [196, 247, 294, 392][Math.floor(Math.random() * 4)]; bell(t, f, 0.03, 5, 2); bell(t + 0.02, f * 1.5, 0.014, 5, 2); }); break;
    default: break;
  }
  A.timer = setInterval(() => {
    const now = a.currentTime;
    for (const e of A.events) while (e.next < now + 0.25) { e.fn(Math.max(e.next, now + 0.01)); e.next += e.min + Math.random() * (e.max - e.min); }
  }, 100);
}
export const sfx = {
  step(w) {
    const a = ac(); if (!a) return; const [f, q, g0, d] = { bambou: [900, 0.7, 0.05, 0.09], tokyo: [1700, 0.8, 0.05, 0.11], glace: [2600, 0.9, 0.045, 0.12], maison: [260, 1.6, 0.12, 0.07], cinema: [190, 0.8, 0.07, 0.08], orbite: [520, 3, 0.05, 0.06], ocean: [420, 3, 0.05, 0.07], palais: [300, 1.8, 0.10, 0.07] }[w] || [620, 1.4, 0.055, 0.06];
    const s = a.createBufferSource(), fl = a.createBiquadFilter(), g = a.createGain(), t = a.currentTime; s.buffer = noise(); fl.type = 'bandpass'; fl.frequency.value = f * (0.88 + Math.random() * 0.24); fl.Q.value = q; g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(g0 * 2.2, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + d); s.connect(fl).connect(g).connect(out()); s.start(t, Math.random() * 3, d + 0.02);
  },
  train() {
    const a = ac(); if (!a) return;
    const len = 9, buf = a.createBuffer(1, a.sampleRate * len, a.sampleRate), d = buf.getChannelData(0);
    let last = 0;
    for (let i = 0; i < d.length; i++) { const w = Math.random() * 2 - 1; last = (last + 0.02 * w) / 1.02; const t = i / a.sampleRate; const clack = (t * 4.4) % 1 < 0.02 ? (Math.random() * 2 - 1) * 0.6 : 0; d[i] = last * 3.5 + clack * 0.3; }
    const src = a.createBufferSource(); src.buffer = buf;
    const lp = a.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 900;
    const g = a.createGain(); const t0 = a.currentTime;
    g.gain.setValueAtTime(0.0001, t0); g.gain.exponentialRampToValueAtTime(0.5, t0 + 3.2); g.gain.setValueAtTime(0.5, t0 + 4.4); g.gain.exponentialRampToValueAtTime(0.0001, t0 + 8.5);
    lp.frequency.setValueAtTime(400, t0); lp.frequency.linearRampToValueAtTime(1400, t0 + 3.6); lp.frequency.linearRampToValueAtTime(350, t0 + 8.5);
    src.connect(lp).connect(g).connect(out()); src.start();
  },
  ding() {
    const a = ac(); if (!a) return;
    [[1318.5, 0], [1046.5, 0.32]].forEach(([f, t]) => {
      const o = a.createOscillator(), g = a.createGain(); o.type = 'sine'; o.frequency.value = f;
      g.gain.setValueAtTime(0, a.currentTime + t); g.gain.linearRampToValueAtTime(0.18, a.currentTime + t + 0.01); g.gain.exponentialRampToValueAtTime(0.001, a.currentTime + t + 1.4);
      o.connect(g).connect(out()); o.start(a.currentTime + t); o.stop(a.currentTime + t + 1.5);
    });
  },
  grille() {
    const a = ac(); if (!a) return;
    const len = 0.5, buf = a.createBuffer(1, a.sampleRate * len, a.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < d.length; i++) { const t = i / a.sampleRate; d[i] = (Math.random() * 2 - 1) * 0.5 * (Math.sin(t * 90) > 0.6 ? 1 : 0.15) * (1 - t / len); }
    const s = a.createBufferSource(); s.buffer = buf; const f = a.createBiquadFilter(); f.type = 'bandpass'; f.frequency.value = 2400; f.Q.value = 2;
    const g = a.createGain(); g.gain.value = 0.25; s.connect(f).connect(g).connect(out()); s.start();
  },
  door() {
    const a = ac(); if (!a) return;
    const o = a.createOscillator(), g = a.createGain(); o.type = 'triangle';
    o.frequency.setValueAtTime(180, a.currentTime); o.frequency.exponentialRampToValueAtTime(70, a.currentTime + 0.18);
    g.gain.setValueAtTime(0.12, a.currentTime); g.gain.exponentialRampToValueAtTime(0.001, a.currentTime + 0.25);
    o.connect(g).connect(out()); o.start(); o.stop(a.currentTime + 0.3);
  },
};
