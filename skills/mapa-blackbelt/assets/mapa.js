// mapa-blackbelt — motor de mapa 3D com tempo determinístico (tudo é função de t)
import * as ml from '/_bb/lib/maplibre-gl.mjs';
const $ = (t, c, p) => { const e = document.createElement(t); if (c) e.className = c; if (p) p.appendChild(e); return e; };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k;
const EASE = {
  linear: x => x, suave: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2,
  saida: x => 1 - (1 - x) ** 3, quint: x => x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2 };
const J = u => fetch(u).then(r => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); });
const avisos = window.__avisos = []; const avisa = m => { if (!avisos.includes(m)) { avisos.push(m); console.warn('[mapa]', m); } };

/* ---------- estilos ---------- */
const ESTILOS = {
  cronicas: { mar: '#0a1723', rampa: [[0, '#232a22'], [150, '#2f3327'], [500, '#47402d'], [1200, '#63503a'], [2200, '#8a7256'], [3500, '#c9b79c'], [5500, '#f2ebdf']],
    sombra: '#04070a', luz: '#ffdcae', forca: .55, costa: 'rgba(255,214,170,.55)', front: 'rgba(255,226,190,.34)', rio: 'rgba(96,150,180,.45)', lago: '#12293a',
    tinta: '#f6efe4', halo: 'rgba(4,8,12,.9)', acento: '#ff9a4d', ceu: ['#0b1520', '#2b3846', '#16222d'], vinheta: .62 },
  atlas: { mar: '#2c6c94', rampa: [[0, '#7fa36a'], [150, '#9db877'], [500, '#c9c98a'], [1200, '#c8a871'], [2200, '#a37c58'], [3500, '#d9cfc4'], [5500, '#ffffff']],
    sombra: '#2b2620', luz: '#fff6df', forca: .5, costa: 'rgba(20,50,70,.6)', front: 'rgba(50,30,20,.5)', rio: 'rgba(40,110,160,.7)', lago: '#3f86b0',
    tinta: '#ffffff', halo: 'rgba(16,28,36,.88)', acento: '#ffd23f', ceu: ['#7fb2d6', '#dcebf3', '#bcd6e4'], vinheta: .28 },
  papel: { mar: '#cdbf9d', rampa: [[0, '#e9dcbc'], [500, '#e0cfa7'], [1500, '#cdb385'], [3000, '#b2915f'], [5500, '#8e6c42']],
    sombra: '#4a3419', luz: '#fff7e2', forca: .45, costa: 'rgba(74,46,18,.75)', front: 'rgba(90,50,20,.45)', rio: 'rgba(80,100,100,.5)', lago: '#c3b794',
    tinta: '#33210d', halo: 'rgba(240,228,200,.92)', acento: '#a3261c', ceu: ['#d9caa5', '#efe4c8', '#e4d6b4'], vinheta: .4 },
  grafite: { mar: '#0c0d10', rampa: [[0, '#1d1f24'], [500, '#26292f'], [1500, '#343842'], [3000, '#555b68'], [5500, '#aab0bb']],
    sombra: '#000', luz: '#dfe8ff', forca: .5, costa: 'rgba(200,215,255,.45)', front: 'rgba(200,215,255,.28)', rio: 'rgba(90,120,170,.35)', lago: '#14171d',
    tinta: '#fff', halo: 'rgba(0,0,0,.9)', acento: '#4da3ff', ceu: ['#07080a', '#1b1f27', '#101319'], vinheta: .6 } };

/* ---------- relevo: tiles Terrarium locais; o que faltar vem do ancestral, interpolado ---------- */
const pedidos = window.__pedidos = new Set(); const IND = { b: new Set(), p: new Set() }; const decod = new Map();
async function tileFloat(k, url) {
  if (decod.has(k)) return decod.get(k);
  const pr = (async () => { const bm = await createImageBitmap(await (await fetch(url)).blob(), { colorSpaceConversion: 'none' });
    const c = new OffscreenCanvas(256, 256), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(bm, 0, 0);
    const d = x.getImageData(0, 0, 256, 256).data, f = new Float32Array(65536);
    for (let i = 0; i < 65536; i++) f[i] = d[4 * i] * 256 + d[4 * i + 1] + d[4 * i + 2] / 256 - 32768; return f; })();
  decod.set(k, pr); if (decod.size > 300) decod.delete(decod.keys().next().value); return pr;
}
const urlDe = k => IND.p.has(k) ? `relevo/${k}.png` : IND.b.has(k) ? `/_bb/relevo-base/${k}.png` : null;
ml.addProtocol('relevo', async req => {
  const [z, x, y] = req.url.replace('relevo://', '').split('/').map(Number), k = `${z}/${x}/${y}`; pedidos.add(k);
  let u = urlDe(k); if (u) return { data: await (await fetch(u)).arrayBuffer() };
  const c = new OffscreenCanvas(256, 256), g = c.getContext('2d'), im = g.createImageData(256, 256); let f = null, n = 0;
  for (n = 1; n <= z; n++) { const p = `${z - n}/${x >> n}/${y >> n}`; if (u = urlDe(p)) { f = await tileFloat(p, u); break; } }
  const s = 2 ** n, ox = f ? (x % s) * 256 / s : 0, oy = f ? (y % s) * 256 / s : 0;
  for (let j = 0; j < 256; j++) for (let i = 0; i < 256; i++) { let e = 0;
    if (f) { const a = clamp(ox + (i + .5) / s - .5, 0, 255), b = clamp(oy + (j + .5) / s - .5, 0, 255), a0 = a | 0, b0 = b | 0, a1 = Math.min(255, a0 + 1), b1 = Math.min(255, b0 + 1), p = a - a0, q = b - b0;
      e = lerp(lerp(f[b0 * 256 + a0], f[b0 * 256 + a1], p), lerp(f[b1 * 256 + a0], f[b1 * 256 + a1], p), q); }
    const v = e + 32768, o = 4 * (j * 256 + i); im.data[o] = v >> 8; im.data[o + 1] = v & 255; im.data[o + 2] = (v - Math.floor(v)) * 256; im.data[o + 3] = 255; }
  g.putImageData(im, 0, 0); return { data: await (await c.convertToBlob({ type: 'image/png' })).arrayBuffer() };
});

/* ---------- geometria ---------- */
const D2R = Math.PI / 180;
const mx = lon => lon / 360 + .5, my = lat => .5 - Math.log(Math.tan(Math.PI / 4 + lat * D2R / 2)) / (2 * Math.PI);
const ilon = x => (x - .5) * 360, ilat = y => Math.atan(Math.sinh(Math.PI * (1 - 2 * y))) / D2R;
const desdobra = ps => { const o = [ps[0].slice(0, 2)]; for (let i = 1; i < ps.length; i++) { let [x, y] = ps[i]; while (x - o[i - 1][0] > 180) x -= 360; while (x - o[i - 1][0] < -180) x += 360; o.push([x, y]); } return o; };
function catmull(ps, n = 24, fecha = false) {
  if (ps.length < 3) return densifica(ps, 60); const o = [], N = ps.length, g = i => fecha ? ps[(i + N) % N] : ps[clamp(i, 0, N - 1)];
  for (let i = 0; i < (fecha ? N : N - 1); i++) for (let j = 0; j < n; j++) { const t = j / n, [a, b, c, d] = [g(i - 1), g(i), g(i + 1), g(i + 2)];
    o.push([0, 1].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3))); }
  if (!fecha) o.push(ps[N - 1]); return o;
}
const densifica = (ps, n) => { const o = []; for (let i = 0; i < ps.length - 1; i++) for (let j = 0; j < n; j++) o.push([lerp(ps[i][0], ps[i + 1][0], j / n), lerp(ps[i][1], ps[i + 1][1], j / n)]); o.push(ps.at(-1)); return o; };
function grandeCirculo(a, b, n = 120) { // menor caminho na Terra; longitude contínua mesmo cruzando o antimeridiano
  const v = ([l, p]) => [Math.cos(p * D2R) * Math.cos(l * D2R), Math.cos(p * D2R) * Math.sin(l * D2R), Math.sin(p * D2R)], A = v(a), B = v(b);
  const w = Math.acos(clamp(A[0] * B[0] + A[1] * B[1] + A[2] * B[2], -1, 1)); if (w < 1e-9) return [a, b]; const o = [];
  for (let i = 0; i <= n; i++) { const k = i / n, p = Math.sin((1 - k) * w) / Math.sin(w), q = Math.sin(k * w) / Math.sin(w), c = A.map((x, j) => p * x + q * B[j]); o.push([Math.atan2(c[1], c[0]) / D2R, Math.asin(clamp(c[2], -1, 1)) / D2R]); }
  return desdobra(o);
}
function prepara(ps) { const ac = [0]; for (let i = 1; i < ps.length; i++) ac.push(ac[i - 1] + turf.distance(ps[i - 1], ps[i])); return { ps, ac, km: ac.at(-1) }; }
function corta(L, k) { const alvo = L.km * clamp(k); const o = [L.ps[0]]; for (let i = 1; i < L.ps.length; i++) { if (L.ac[i] < alvo) { o.push(L.ps[i]); continue; }
  const q = (alvo - L.ac[i - 1]) / Math.max(1e-9, L.ac[i] - L.ac[i - 1]); o.push([lerp(L.ps[i - 1][0], L.ps[i][0], q), lerp(L.ps[i - 1][1], L.ps[i][1], q)]); break; } if (o.length < 2) o.push(o[0].slice()); return o; }
function reamostra(ps, n, fecha) { const L = prepara(fecha ? [...ps, ps[0]] : ps), o = []; let i = 1; const div = fecha ? n : n - 1;
  for (let j = 0; j < n; j++) { const a = L.km * j / div; while (i < L.ac.length - 1 && L.ac[i] < a) i++; const q = clamp((a - L.ac[i - 1]) / Math.max(1e-9, L.ac[i] - L.ac[i - 1])); o.push([lerp(L.ps[i - 1][0], L.ps[i][0], q), lerp(L.ps[i - 1][1], L.ps[i][1], q)]); } return o; }
function seta(ps, kmL) { // polígono afunilado com ponta, em mercator local
  const lat = ps.at(-1)[1], esc = kmL / (40075 * Math.cos(lat * D2R)), M = ps.map(p => [mx(p[0]), my(p[1])]); let tot = 0; const ac = [0];
  for (let i = 1; i < M.length; i++) ac.push(tot += Math.hypot(M[i][0] - M[i - 1][0], M[i][1] - M[i - 1][1])); if (tot < esc * .2) return null;
  const ponta = Math.min(esc * 1.5, tot * .6), base = tot - ponta, E = [], R = [];
  const nrm = i => { const a = M[Math.max(0, i - 2)], b = M[Math.min(M.length - 1, i + 2)], h = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; return [-(b[1] - a[1]) / h, (b[0] - a[0]) / h]; };
  let pb = 0; for (let i = 0; i < M.length && ac[i] <= base; i++) { const n = nrm(i), w = esc * lerp(.16, .5, EASE.saida(ac[i] / tot)); E.push([M[i][0] + n[0] * w, M[i][1] + n[1] * w]); R.push([M[i][0] - n[0] * w, M[i][1] - n[1] * w]); pb = i; }
  const T = M.at(-1), B = M[pb], h = Math.hypot(T[0] - B[0], T[1] - B[1]) || 1, n = [-(T[1] - B[1]) / h, (T[0] - B[0]) / h], W = Math.min(esc, ponta * .95);
  const an = [...E, [B[0] + n[0] * W, B[1] + n[1] * W], T, [B[0] - n[0] * W, B[1] - n[1] * W], ...R.reverse()]; an.push(an[0]); return an.map(p => [ilon(p[0]), ilat(p[1])]);
}

/* ---------- câmera: flyTo (van Wijk), easeTo, corte e deriva, sempre função de t ---------- */
function fly(a, b, W) {
  const r = 1.42, r2 = r * r, r4 = r2 * r2, w0 = W / (512 * 2 ** a.zoom), w1 = W / (512 * 2 ** b.zoom), x0 = mx(a.centro[0]), y0 = my(a.centro[1]), y1 = my(b.centro[1]);
  let dx = mx(b.centro[0]) - x0; dx -= Math.round(dx); const dy = y1 - y0, d2 = dx * dx + dy * dy;
  if (d2 < 1e-14) return k => ({ c: [ilon(x0 + dx * k), ilat(y0 + dy * k)], z: lerp(a.zoom, b.zoom, k) });
  const d1 = Math.sqrt(d2), b0 = (w1 * w1 - w0 * w0 + r4 * d2) / (2 * w0 * r2 * d1), b1 = (w1 * w1 - w0 * w0 - r4 * d2) / (2 * w1 * r2 * d1), r0 = Math.log(Math.sqrt(b0 * b0 + 1) - b0), rr = Math.log(Math.sqrt(b1 * b1 + 1) - b1), S = (rr - r0) / r;
  return k => { if (k <= 0) return { c: a.centro, z: a.zoom }; if (k >= 1) return { c: [ilon(x0 + dx), b.centro[1]], z: b.zoom };
    const s = k * S, ch = Math.cosh(r0), u = w0 / (r2 * d1) * (ch * Math.tanh(r * s + r0) - Math.sinh(r0)), w = w0 * ch / Math.cosh(r * s + r0); return { c: [ilon(x0 + u * dx), ilat(y0 + u * dy)], z: Math.log2(W / (512 * w)) }; };
}
const angulo = (a, b, k) => { let d = ((b - a) % 360 + 540) % 360 - 180; return a + d * k; };
function camera(KF, W) {
  const base = i => ({ centro: KF[i].centro, zoom: KF[i].zoom, pitch: KF[i].pitch ?? 0, bearing: KF[i].bearing ?? 0 });
  const deriva = (s, d, dt) => d && dt > 0 ? { centro: [s.centro[0] + (d.lon || 0) * dt, s.centro[1] + (d.lat || 0) * dt], zoom: s.zoom + (d.zoom || 0) * dt, pitch: clamp(s.pitch + (d.pitch || 0) * dt, 0, 84), bearing: s.bearing + (d.bearing || 0) * dt } : s;
  const C = KF.map((k, i) => ({ t: k.t, dur: i === 0 || k.modo === 'corte' ? 0 : (k.dur ?? 3), k }));
  const at = (i, t) => { const { k, dur } = C[i], dt = t - k.t, alvo = base(i);
    if (dt >= dur) return deriva(alvo, k.deriva, dt - dur);
    const de = at(i - 1, k.t), f = (EASE[k.ease] || EASE.suave)(clamp(dt / dur));
    const p = (k.modo || 'flyTo') === 'flyTo' ? fly(de, alvo, W)(f) : null;
    let dl = alvo.centro[0] - de.centro[0]; dl -= 360 * Math.round(dl / 360);
    return { centro: p ? p.c : [de.centro[0] + dl * f, ilat(lerp(my(de.centro[1]), my(alvo.centro[1]), f))], zoom: p ? p.z : lerp(de.zoom, alvo.zoom, f), pitch: lerp(de.pitch, alvo.pitch, f), bearing: angulo(de.bearing, alvo.bearing, f) }; };
  return t => { let i = 0; while (i + 1 < C.length && C[i + 1].t <= t) i++; return at(i, t); };
}

/* ---------- ícones (desenho próprio, apontam para cima) ---------- */
const IC = {
  ponto: '<circle cx="20" cy="20" r="8"/>', seta: '<path d="M20 3 34 35 20 28 6 35Z"/>',
  navio: '<path d="M20 2C25 8 28 15 28 22V36H12V22C12 15 15 8 20 2Z"/><path d="M16 18h8v6h-8zM17.500 27h5v5h-5z" fill="rgba(0,0,0,.45)"/>',
  aviao: '<path d="M20 2c2 0 3 3 3 7v5l15 9v4l-15-4v8l5 4v3l-8-2-8 2v-3l5-4v-8L2 27v-4l15-9V9c0-4 1-7 3-7Z"/>',
  tanque: '<path d="M8 9h6v26H8zM26 9h6v26h-6zM14 13h12v19H14z"/><path d="M18.500 2h3v14h-3z"/><circle cx="20" cy="22" r="5" fill="rgba(0,0,0,.4)"/>',
  trem: '<path d="M13 8c0-4 14-4 14 0v28H13z"/><path d="M16 11h8v5h-8zM16 20h8v12h-8z" fill="rgba(0,0,0,.4)"/>',
  camelo: '<path d="M20 3 27 14H23V36H17V14H13Z"/>' };

/* ---------- montagem ---------- */
const CFG = await J('mapa.json'), P = { ...(ESTILOS[CFG.estilo || 'cronicas'] || (avisa('estilo desconhecido: ' + CFG.estilo), ESTILOS.cronicas)), ...(CFG.cores || {}) };
const W = CFG.largura || 1920, H = CFG.altura || 1080; let palavras = null;
if (CFG.palavras) { const a = await J(CFG.palavras); palavras = Array.isArray(a) ? a.map(w => Array.isArray(w) ? w : [w.p ?? w.word ?? w.palavra ?? w.text, w.t ?? w.start ?? w.inicio]) : a.caps.flatMap(c => c.w); }
const norm = s => String(s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[^a-z0-9]/g, '');
function tempo(v) { // número em segundos ou "@palavra#ocorrência+0.3" (relativo a CFG.inicioFala)
  if (v == null || typeof v === 'number') return v; const m = /^@(.+?)(?:#(\d+))?([+-]\d+(?:\.\d+)?)?$/.exec(v); if (!m) throw new Error('tempo inválido: ' + v);
  if (!palavras) throw new Error('usa ' + v + ' mas "palavras" não foi definido'); let n = +(m[2] || 1); const w = palavras.find(x => norm(x[0]) === norm(m[1]) && x[1] >= (CFG.inicioFala || 0) && --n === 0);
  if (!w) throw new Error('palavra não encontrada: ' + v); return w[1] - (CFG.inicioFala || 0) + +(m[3] || 0); }
(function anda(o) { if (Array.isArray(o)) o.forEach(anda); else if (o && typeof o === 'object') for (const k in o) { if (['t', 'entra', 'sai', 'ate'].includes(k) && typeof o[k] === 'string') o[k] = tempo(o[k]); else anda(o[k]); } })(CFG);
const DUR = tempo(CFG.duracao); if (!CFG.camera?.length) throw new Error('mapa.json sem "camera"'); CFG.camera.sort((a, b) => a.t - b.t);
const [ib, ip] = await Promise.all([J('/_bb/relevo-base/indice.json').catch(() => []), J('relevo/indice.json').catch(() => [])]); ib.forEach(k => IND.b.add(k)); ip.forEach(k => IND.p.add(k));
const NE = n => J('/_bb/natural-earth/' + n + '.json'); const CID = await NE('cidades_10m'), PAIS = await NE('paises_10m');
const lugar = o => { if (o.lonlat) return o.lonlat; const n = norm(o.busca || o.nome); const a = CID.features.filter(f => [f.properties.name, f.properties.name_pt].some(x => norm(x || '') === n) && (!o.pais || f.properties.adm0_a3 === o.pais)).sort((x, y) => y.properties.pop_max - x.properties.pop_max);
  if (!a.length) throw new Error('cidade não achada: ' + (o.busca || o.nome) + ' (informe lonlat)'); if (a.length > 1 && !o.pais) avisa(`"${o.nome}" existe em ${a.length} lugares; usei ${a[0].properties.adm0_a3}`); return a[0].geometry.coordinates; };
const palco = document.getElementById('palco'); Object.assign(palco.style, { width: W + 'px', height: H + 'px' });
document.documentElement.style.cssText = `--tinta:${P.tinta};--halo:${P.halo};--acento:${P.acento};--vin:${P.vinheta}`; document.body.dataset.estilo = CFG.estilo || 'cronicas';
const R = { exagero: 1.6, zoomMax: 10, ligado: true, sombra: true, ...(CFG.relevo || {}) }, globo = CFG.projecao === 'globo', C = { costa: true, paises: true, rios: true, lagos: true, ...(CFG.camadas || {}) };
const VAZIO = { type: 'FeatureCollection', features: [] }, dem = { type: 'raster-dem', tiles: ['relevo://{z}/{x}/{y}'], tileSize: 256, maxzoom: R.zoomMax, encoding: 'terrarium' };
const gj = d => ({ type: 'geojson', data: d, tolerance: .2, maxzoom: 12 }), caps = { 'line-cap': 'round', 'line-join': 'round' };
const map = new ml.Map({ container: 'mapa', interactive: false, fadeDuration: 0, attributionControl: false, maxPitch: 85, maxZoom: 18, renderWorldCopies: true, maxTileCacheSize: 900, pixelRatio: +(new URLSearchParams(location.search).get('escala') || 1), centerClampedToGround: false, elevation: 0,
  canvasContextAttributes: { antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }, center: CFG.camera[0].centro, zoom: CFG.camera[0].zoom,
  style: { version: 8, transition: { duration: 0, delay: 0 }, projection: { type: globo ? 'globe' : 'mercator' },
    sky: { 'sky-color': P.ceu[0], 'horizon-color': P.ceu[1], 'fog-color': P.ceu[2], 'sky-horizon-blend': .6, 'horizon-fog-blend': .7, 'fog-ground-blend': .72, 'atmosphere-blend': globo ? ['interpolate', ['linear'], ['zoom'], 0, .22, 4, .16, 6, 0] : 0 },
    light: { anchor: globo ? 'viewport' : 'map', position: globo ? [1.5, 315, 25] : [1.5, 315, 45], intensity: .35 },
    sources: { demA: dem, demB: { ...dem }, oceano: gj('/_bb/natural-earth/oceano_10m.json'), costa: gj('/_bb/natural-earth/costa_10m.json'), paises: gj(PAIS), rios: gj('/_bb/natural-earth/rios_10m.json'), lagos: gj('/_bb/natural-earth/lagos_10m.json') },
    ...(R.ligado ? { terrain: { source: 'demA', exaggeration: R.exagero } } : {}),
    layers: [ { id: 'fundo', type: 'background', paint: { 'background-color': P.mar } },
      { id: 'hipso', type: 'color-relief', source: 'demB', paint: { 'color-relief-color': ['interpolate', ['linear'], ['elevation'], ...P.rampa.flat()] } },
      ...(R.sombra ? [{ id: 'sombra', type: 'hillshade', source: 'demB', paint: { 'hillshade-method': 'igor', 'hillshade-exaggeration': P.forca, 'hillshade-shadow-color': P.sombra, 'hillshade-highlight-color': P.luz, 'hillshade-accent-color': P.sombra, 'hillshade-illumination-anchor': 'map' } }] : []),
      ...(CFG.fundoDoMar ? [] : [{ id: 'mar', type: 'fill', source: 'oceano', paint: { 'fill-color': P.mar, 'fill-antialias': false } }]),
      ...(C.lagos ? [{ id: 'lagos', type: 'fill', source: 'lagos', paint: { 'fill-color': P.lago } }] : []),
      ...(C.rios ? [{ id: 'rios', type: 'line', source: 'rios', layout: caps, paint: { 'line-color': P.rio, 'line-width': ['interpolate', ['linear'], ['zoom'], 3, ['max', .2, ['-', 1.6, ['*', .3, ['coalesce', ['get', 'scalerank'], 6]]]], 8, ['max', .8, ['-', 4.5, ['*', .4, ['coalesce', ['get', 'scalerank'], 6]]]]] } }] : []),
      ...(C.costa ? [{ id: 'costa2', type: 'line', source: 'costa', paint: { 'line-color': P.costa, 'line-width': 7, 'line-blur': 7, 'line-opacity': .4 } }, { id: 'costa', type: 'line', source: 'costa', paint: { 'line-color': P.costa, 'line-width': 1.3 } }] : []),
      ...(C.paises ? [{ id: 'fronteiras', type: 'line', source: 'paises', paint: { 'line-color': P.front, 'line-width': 1.2, 'line-dasharray': [4, 2.5] } }] : []) ] } });
map.on('error', e => avisa('maplibre: ' + (e.error?.message || e)));
window.map = map; await new Promise(r => map.once('load', r));
const memo = {}, dado = (id, f) => { const s = JSON.stringify(f); if (memo[id] === s) return; memo[id] = s; map.getSource(id).setData(f); };
const pinta = (id, p, v) => { const k = id + p; if (memo[k] === v) return; memo[k] = v; map.setPaintProperty(id, p, v); };
const vis = (o, t, fi = .6, fo = .5) => Math.min(EASE.saida(clamp((t - (o.entra ?? o.t ?? -9)) / (o.fade ?? fi))), 1 - EASE.suave(clamp((t - (o.sai ?? 1e9)) / fo)));
const feat = (type, coordinates) => ({ type: 'Feature', properties: {}, geometry: { type, coordinates } }); const passos = []; const html = [];
const morfa = (Q, t, fecha) => { let i = 0; while (i + 1 < Q.length && Q[i + 1].t <= t) i++; const a = Q[i], b = Q[i + 1]; if (!b) return a.r; const k = EASE.suave(clamp((t - a.t) / ((b.t - a.t) || 1))); return a.r.map((p, j) => [lerp(p[0], b.r[j][0], k), lerp(p[1], b.r[j][1], k)]); };
const alinha = Q => { for (let i = 1; i < Q.length; i++) { let m = 1e99, s = 0; const a = Q[i - 1].r, b = Q[i].r; for (let k = 0; k < b.length; k += 2) { let d = 0; for (let j = 0; j < b.length; j += 8) { const q = b[(j + k) % b.length]; d += (a[j][0] - q[0]) ** 2 + (a[j][1] - q[1]) ** 2; } if (d < m) { m = d; s = k; } } Q[i].r = [...b.slice(s), ...b.slice(0, s)]; } return Q; };
const horario = ps => { let a = 0; for (let i = 0; i < ps.length; i++) { const p = ps[i], q = ps[(i + 1) % ps.length]; a += p[0] * q[1] - q[0] * p[1]; } return a < 0 ? ps.slice().reverse() : ps; };

for (const [i, o] of (CFG.areas || []).entries()) {
  const id = 'area' + i, cor = o.cor || P.acento; let d, Q = null;
  if (o.quadros && o.frente) { // a frente é um trecho da própria borda: anda colada nela
    const [a, b] = o.frente.vertices, N = o.quadros[0].poligono.length, n = 10; Q = o.quadros.map(q => { if (q.poligono.length !== N) throw new Error(id + ': com "frente", todos os quadros precisam do mesmo número de vértices'); const r = catmull(desdobra(q.poligono), n, true), gira = [...r.slice(a * n), ...r.slice(0, a * n)], k = (((b - a) % N + N) % N) * n; const F = reamostra(gira.slice(0, k + 1), 160, false), G = reamostra([...gira.slice(k), gira[0]], 160, false); return { t: q.t, r: [...F, ...G.slice(1, -1)] }; }); d = VAZIO;
  } else if (o.quadros) { Q = alinha(o.quadros.map(q => ({ t: q.t, r: reamostra(horario(catmull(desdobra(q.poligono), o.reto ? 1 : 10, true)), 240, true) }))); d = VAZIO; }
  else if (o.paises) { d = { type: 'FeatureCollection', features: PAIS.features.filter(f => o.paises.includes(f.properties.ADM0_A3)) }; const f = o.paises.filter(x => !d.features.some(g => g.properties.ADM0_A3 === x)); if (f.length) throw new Error('país (ADM0_A3) não achado: ' + f); }
  else if (o.arquivo) d = await J(o.arquivo); else if (o.poligono) { const r = o.reto ? o.poligono.slice() : catmull(desdobra(o.poligono), 14, true); d = feat('Polygon', [[...r, r[0]]]); } else throw new Error(id + ': informe paises, arquivo, poligono ou quadros');
  map.addSource(id, gj(d)); const op = o.opacidade ?? .38;
  if (o.altura) map.addLayer({ id: id + 'x', type: 'fill-extrusion', source: id, paint: { 'fill-extrusion-color': cor, 'fill-extrusion-opacity': Math.min(.9, op + .3), 'fill-extrusion-height': 0 } });
  else map.addLayer({ id: id + 'f', type: 'fill', source: id, paint: { 'fill-color': cor, 'fill-opacity': 0, 'fill-antialias': false } });
  map.addLayer({ id: id + 'g', type: 'line', source: id, layout: caps, paint: { 'line-color': cor, 'line-width': 14, 'line-blur': 12, 'line-opacity': 0 } });
  map.addLayer({ id: id + 'l', type: 'line', source: id, layout: caps, paint: { 'line-color': cor, 'line-width': 2.6, 'line-opacity': 0 } });
  if (o.frente && Q) { const fc = o.frente.cor || '#ff4b3a'; map.addSource(id + 'F', gj(VAZIO)); map.addLayer({ id: id + 'Fg', type: 'line', source: id + 'F', layout: caps, paint: { 'line-color': fc, 'line-width': 26, 'line-blur': 20, 'line-opacity': 0 } }); map.addLayer({ id: id + 'F', type: 'line', source: id + 'F', layout: caps, paint: { 'line-color': fc, 'line-width': o.frente.espessura || 6, 'line-opacity': 0 } });
    passos.push(t => { const v = vis(o, t, .9); pinta(id + 'Fg', 'line-opacity', +(v * .6).toFixed(3)); pinta(id + 'F', 'line-opacity', +v.toFixed(3)); dado(id + 'F', feat('LineString', morfa(Q, t).slice(0, 160))); }); }
  passos.push(t => { const v = vis(o, t, .9); pinta(id + 'g', 'line-opacity', +(v * .55).toFixed(3)); pinta(id + 'l', 'line-opacity', +(v * .95).toFixed(3));
    if (o.altura) pinta(id + 'x', 'fill-extrusion-height', Math.round(o.altura * v)); else pinta(id + 'f', 'fill-opacity', +(op * v * (o.pulsa ? .8 + .2 * Math.sin(t * 2.4) : 1)).toFixed(3));
    if (Q) { const r = morfa(Q, t, true); dado(id, feat('Polygon', [[...r, r[0]]])); } });
}
for (const [i, o] of (CFG.frentes || []).entries()) { // linha de frente que se move
  const id = 'frente' + i, cor = o.cor || '#ff4b3a', Q = o.quadros.map(q => ({ t: q.t, r: reamostra(catmull(desdobra(q.pontos)), 160, false) }));
  map.addSource(id, gj(VAZIO)); map.addLayer({ id: id + 'g', type: 'line', source: id, layout: caps, paint: { 'line-color': cor, 'line-width': 26, 'line-blur': 20, 'line-opacity': 0 } }); map.addLayer({ id, type: 'line', source: id, layout: caps, paint: { 'line-color': cor, 'line-width': o.espessura || 6, 'line-opacity': 0 } });
  passos.push(t => { const v = vis(o, t); pinta(id + 'g', 'line-opacity', +(v * .6).toFixed(3)); pinta(id, 'line-opacity', +v.toFixed(3)); dado(id, feat('LineString', morfa(Q, t))); }); }
for (const [i, o] of (CFG.circulos || []).entries()) { const id = 'circ' + i, cor = o.cor || P.acento, c = lugar(o); map.addSource(id, gj(VAZIO)); map.addLayer({ id: id + 'f', type: 'fill', source: id, paint: { 'fill-color': cor, 'fill-opacity': 0 } }); map.addLayer({ id, type: 'line', source: id, paint: { 'line-color': cor, 'line-width': 2.5, 'line-dasharray': [3, 2], 'line-opacity': 0 } });
  passos.push(t => { const v = vis(o, t), k = EASE.saida(clamp((t - o.entra) / (o.dur || 1.4))); pinta(id + 'f', 'fill-opacity', +(v * .16).toFixed(3)); pinta(id, 'line-opacity', +v.toFixed(3)); dado(id, k > 0 ? turf.circle(c, Math.max(.1, o.km * k), { steps: 120 }) : VAZIO); }); }
async function linha(o) { let ps; if (o.arquivo) { const d = await J(o.arquivo), g = d.type === 'FeatureCollection' ? d.features[0].geometry : d.geometry || d; ps = g.type === 'MultiLineString' ? g.coordinates.flat() : g.coordinates; return prepara(desdobra(ps)); }
  ps = desdobra(o.pontos.map(p => Array.isArray(p) ? p : lugar({ nome: p }))); if (o.tipo === 'arco') { let r = []; for (let i = 0; i < ps.length - 1; i++) r = r.concat(grandeCirculo(ps[i], ps[i + 1]).slice(i ? 1 : 0)); return prepara(desdobra(r)); } return prepara(o.reto ? densifica(ps, 40) : catmull(ps, 40)); }
const prog = (o, t) => (EASE[o.ease] || EASE.suave)(clamp((t - o.entra) / (o.dur || 3)));
for (const [i, o] of (CFG.rotas || []).entries()) {
  const id = 'rota' + i, cor = o.cor || P.acento, L = await linha(o), lw = o.espessura || 5; map.addSource(id, gj(VAZIO));
  if (o.previa) { map.addSource(id + 'p', gj(feat('LineString', L.ps))); map.addLayer({ id: id + 'p', type: 'line', source: id + 'p', layout: caps, paint: { 'line-color': cor, 'line-width': Math.max(1.5, lw * .4), 'line-opacity': 0, 'line-dasharray': [1, 2.5] } }); }
  map.addLayer({ id: id + 'g', type: 'line', source: id, layout: caps, paint: { 'line-color': cor, 'line-width': lw * 4, 'line-blur': lw * 3, 'line-opacity': 0 } });
  map.addLayer({ id: id + 'c', type: 'line', source: id, layout: caps, paint: { 'line-color': 'rgba(0,0,0,.55)', 'line-width': lw + 3, 'line-opacity': 0 } });
  map.addLayer({ id, type: 'line', source: id, layout: o.tracejada ? { 'line-join': 'round' } : caps, paint: { 'line-color': cor, 'line-width': lw, 'line-opacity': 0, ...(o.tracejada ? { 'line-dasharray': [2.2, 1.4] } : {}) } });
  const ic = o.icone === false ? null : $('div', 'icone', document.getElementById('sobre')); if (ic) { if (!IC[o.icone || 'ponto']) throw new Error('ícone desconhecido: ' + o.icone); ic.innerHTML = `<svg viewBox="0 0 40 40" fill="${cor}" stroke="#0a0d10" stroke-width="1.6" stroke-linejoin="round">${IC[o.icone || 'ponto']}</svg>`; ic.style.setProperty('--t', (o.tamanho || 46) + 'px'); }
  const km = o.km ? $('div', 'km', document.getElementById('sobre')) : null;
  passos.push(t => { const v = t < o.entra ? 0 : vis({ ...o, fade: .25 }, t), k = prog(o, t); pinta(id + 'g', 'line-opacity', +(v * .45).toFixed(3)); pinta(id + 'c', 'line-opacity', +(o.tracejada ? 0 : v * .8).toFixed(3)); pinta(id, 'line-opacity', +v.toFixed(3)); if (o.previa) pinta(id + 'p', 'line-opacity', +(vis({ entra: o.entra - .8, sai: o.sai }, t) * .55).toFixed(3)); dado(id, k > 0 ? feat('LineString', corta(L, k)) : VAZIO); });
  html.push(t => { const v = t < o.entra ? 0 : vis({ ...o, fade: .25 }, t), k = prog(o, t), ps = corta(L, Math.max(k, .002)), b = ps.at(-1), q = proj(b);
    if (ic) { const a = ps.length > 2 ? proj(corta(L, Math.max(0, k - .006)).at(-1)) : proj(ps[0]), n = k < .99 ? proj(corta(L, Math.min(1, Math.max(k, .002) + .006)).at(-1)) : q, ang = o.icone === 'ponto' || !o.icone ? 0 : Math.atan2(n.x - a.x, -(n.y - a.y)) / D2R; poe(ic, q, v * (o.fica ? 1 : 1 - clamp((t - o.entra - (o.dur || 3)) / .4)), `rotate(${ang.toFixed(2)}deg)`); }
    if (km) { km.textContent = Math.round(L.km * k).toLocaleString('pt-BR') + ' km'; poe(km, { ...q, y: q.y - 52 }, v * (1 - clamp((t - o.entra - (o.dur || 3) - 1.2) / .5))); } });
}
for (const [i, o] of (CFG.setas || []).entries()) { // seta de avanço, afunilada, desenhada no relevo
  const id = 'seta' + i, cor = o.cor || '#ff4b3a', L = await linha(o); map.addSource(id, gj(VAZIO)); map.addLayer({ id: id + 'g', type: 'line', source: id, layout: caps, paint: { 'line-color': cor, 'line-width': 14, 'line-blur': 12, 'line-opacity': 0 } }); map.addLayer({ id: id + 'f', type: 'fill', source: id, paint: { 'fill-color': cor, 'fill-opacity': 0 } }); map.addLayer({ id: id + 'l', type: 'line', source: id, layout: caps, paint: { 'line-color': 'rgba(255,255,255,.75)', 'line-width': 1.6, 'line-opacity': 0 } });
  passos.push(t => { const v = t < o.entra ? 0 : vis({ ...o, fade: .2 }, t), r = prog(o, t) > 0 ? seta(corta(L, prog(o, t)), o.largura || Math.max(8, L.km * .09)) : null; pinta(id + 'f', 'fill-opacity', +(v * .82).toFixed(3)); pinta(id + 'l', 'line-opacity', +v.toFixed(3)); pinta(id + 'g', 'line-opacity', +(v * .5).toFixed(3)); dado(id, r ? feat('Polygon', [r]) : VAZIO); }); }
const sobre = document.getElementById('sobre');
const proj = ll => { const c = map.getCenter().lng; const l = [ll[0] + 360 * Math.round((c - ll[0]) / 360), ll[1]], p = map.project(l); let oc = false; if (globo) try { oc = map.transform.isLocationOccluded(new ml.LngLat(ll[0], ll[1])); } catch {} return { x: p.x, y: p.y, oc }; };
const poe = (e, q, v, ex = '') => { const fora = q.oc || !isFinite(q.x) || q.x < -400 || q.x > W + 400 || q.y < -300 || q.y > H + 300; e.style.opacity = fora ? 0 : v.toFixed(3); e.style.visibility = fora || v <= 0.001 ? 'hidden' : 'visible'; if (!fora) e.style.transform = `translate(${q.x.toFixed(2)}px,${q.y.toFixed(2)}px) translate(-50%,-50%) ${ex}`; };
for (const o of CFG.cidades || []) { const ll = lugar(o), e = $('div', 'cidade ' + (o.lado || 'direita') + (o.destaque ? ' destaque' : ''), sobre); $('i', '', e); const s = $('span', '', e); s.textContent = o.rotulo || o.nome; if (o.sub) $('small', '', s).textContent = o.sub; if (o.cor) e.style.setProperty('--acento', o.cor); e.dataset.nome = o.nome;
  html.push(t => { const v = vis(o, t, .45), k = EASE.saida(clamp((t - (o.entra ?? -9)) / .6)); e.style.setProperty('--k', k.toFixed(3)); poe(e, proj(ll), v); }); }
for (const o of CFG.rotulos || []) { const e = $('div', 'regiao', sobre); e.textContent = o.texto; if (o.cor) e.style.color = o.cor; if (o.tamanho) e.style.fontSize = o.tamanho + 'px'; html.push(t => { const v = vis(o, t, .8); e.style.letterSpacing = (.3 + .12 * EASE.saida(clamp((t - (o.entra ?? -9)) / 2.5))).toFixed(3) + 'em'; poe(e, proj(o.lonlat), v, `rotate(${o.giro || 0}deg)`); }); }
for (const o of CFG.pulsos || []) { const ll = lugar(o), e = $('div', 'pulso', sobre); for (let i = 0; i < 3; i++) $('i', '', e); if (o.cor) e.style.setProperty('--acento', o.cor); html.push(t => { [...e.children].forEach((c, i) => { const f = (((t - o.entra) / 1.8 + i / 3) % 1 + 1) % 1; c.style.transform = `scale(${(.15 + f).toFixed(3)})`; c.style.opacity = ((1 - f) ** 1.5).toFixed(3); }); poe(e, proj(ll), t < o.entra ? 0 : vis(o, t, .2)); }); }
if (CFG.datas?.length) { const e = $('div', 'data', palco); html.push(t => { let a = null; for (const d of CFG.datas) if (d.t <= t) a = d; e.style.opacity = a ? EASE.saida(clamp((t - a.t) / .35)) : 0; if (a) { e.textContent = a.texto; e.style.transform = `translateY(${((1 - EASE.saida(clamp((t - a.t) / .35))) * 14).toFixed(2)}px)`; } }); }
const cam = camera(CFG.camera, W);
async function ir(t) {
  t = clamp(t, 0, DUR); const c = cam(t); map.jumpTo({ center: c.centro, zoom: c.zoom, pitch: c.pitch, bearing: c.bearing }); for (const f of passos) f(t);
  await new Promise(r => { const to = setTimeout(() => { avisa(`tile não carregou a tempo em t=${t.toFixed(2)}`); r(); }, 12000); map.once('idle', () => { clearTimeout(to); r(); }); map.triggerRepaint(); });
  for (const f of html) f(t); window.__t = t;
}
const rotulosFora = () => { // rótulos sobrepostos no quadro atual (QA)
  const c = [...sobre.querySelectorAll('.cidade span,.regiao,.km')].filter(e => { const p = e.closest('.cidade') || e; return p.style.visibility === 'visible' && +p.style.opacity > .5; }).map(e => ({ n: e.textContent, r: e.getBoundingClientRect() })), o = [];
  for (let i = 0; i < c.length; i++) { const a = c[i].r; if (a.right > 0 && a.left < W && a.bottom > 0 && a.top < H && (a.left < 0 || a.right > W || a.top < 0 || a.bottom > H)) o.push('cortado: ' + c[i].n); for (let j = i + 1; j < c.length; j++) { const b = c[j].r; if (a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom) o.push(c[i].n + ' × ' + c[j].n); } } return o; };
await document.fonts.load('600 30px Inter'); await document.fonts.load('600 30px Fraunces'); await ir(0);
window.__mapa = { duracao: DUR, fps: CFG.fps || 30, W, H, ir, cam, rotulosFora, zoomMax: R.zoomMax };
if (new URLSearchParams(location.search).has('previa')) { // prévia com barra de tempo
  palco.style.transformOrigin = '0 0'; const aj = () => palco.style.transform = `scale(${Math.min(innerWidth / W, (innerHeight - 60) / H)})`; aj(); addEventListener('resize', aj);
  const b = $('div', 'barra', document.body); b.innerHTML = `<button>▶</button><input type="range" min="0" max="${DUR}" step="0.033" value="0"><b>0.00</b>`; const [bt, r, n] = b.children; let toca = false, ocup = false;
  const vai = async t => { if (ocup) return; ocup = true; await ir(t); n.textContent = t.toFixed(2) + ' s'; r.value = t; ocup = false; }; r.oninput = () => vai(+r.value); bt.onclick = () => { toca = !toca; bt.textContent = toca ? '❚❚' : '▶'; const i = performance.now() - +r.value * 1000; (async function l() { while (toca) { const t = (performance.now() - i) / 1000; if (t > DUR) { toca = false; bt.textContent = '▶'; r.value = 0; break; } await vai(t); await new Promise(requestAnimationFrame); } })(); }; }
