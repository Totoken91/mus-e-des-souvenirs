import { build } from 'esbuild'; import fs from 'fs'; import path from 'path';
const r = await build({ entryPoints: ['src/app.js'], bundle: true, minify: !process.env.DEV, format: 'iife', target: 'es2022', write: false, legalComments: 'none' });
const js = r.outputFiles[0].text.replace(/<\/script/gi, '<\\/script'), b64 = (p) => fs.readFileSync(p).toString('base64');
const F = 'node_modules/@fontsource/', fr = F + 'fraunces/files/fraunces-latin-', ar = F + 'archivo/files/archivo-latin-', an = F + 'archivo-narrow/files/archivo-narrow-latin-';
const fonts = [['Fraunces', 400, 'normal', fr + '400-normal'], ['Fraunces', 600, 'normal', fr + '600-normal'], ['Fraunces', 400, 'italic', fr + '400-italic'], ['Fraunces', 600, 'italic', fr + '600-italic'], ['Archivo', 500, 'normal', ar + '500-normal'], ['Archivo', 800, 'normal', ar + '800-normal'], ['Archivo Narrow', 700, 'normal', an + '700-normal'], ['Special Elite', 400, 'normal', F + 'special-elite/files/special-elite-latin-400-normal']].map(([f, w, s, p]) => `@font-face{font-family:'${f}';font-weight:${w};font-style:${s};font-display:swap;src:url(data:font/woff2;base64,${b64(p + '.woff2')}) format('woff2')}`).join('\n');
const files = [], used = new Set();
for (const f of fs.readdirSync('out/w')) { files.push('out/w/' + f); if (f.endsWith('.json')) for (const [n, d] of Object.entries(JSON.parse(fs.readFileSync('out/w/' + f)).mats)) { if (d.tex) used.add(d.tex); if (d.prop) used.add('p_' + path.basename(d.prop).split('.')[0].replace('_diff_1k', '')); } }
for (const f of fs.readdirSync('out/t')) if (used.has(f.replace(/_[dnr]\.webp$/, '')) || f === 'watern.webp') files.push('out/t/' + f);
for (const d of ['out/demo', 'out/x', 'out/pv']) if (fs.existsSync(d)) for (const f of fs.readdirSync(d)) files.push(d + '/' + f);
const alpha = (p) => { if (!p.endsWith('_d.webp')) return ''; const b = fs.readFileSync(p); return b.includes(Buffer.from('ALPH')) || (b.slice(12, 16).toString() === 'VP8L' && false) ? ' data-alpha="1"' : ''; };
const tags = files.map((p) => `<script type="text/plain" id="a:${path.basename(p)}"${alpha(p)}>${b64(p)}</script>`).join('\n');
let h = fs.readFileSync('src/index.html', 'utf8'); h = h.replace('/*FONTS*/', () => fonts).replace('<!--ASSETS-->', () => tags).replace('/*APP*/', () => js);
fs.mkdirSync('dist', { recursive: true }); fs.writeFileSync('dist/Musee des souvenirs.html', h); console.log('ok', (h.length / 1048576).toFixed(1) + ' Mo', files.length, 'ressources');
