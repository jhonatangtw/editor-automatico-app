// divide o oceano (um polígono gigante, que a triangulação erra) em células de ~11 graus: caixa que corta, depois limpa
import fs from 'node:fs'; import vm from 'node:vm';
const lib = process.argv[2], src = process.argv[3], out = process.argv[4]; const g = {}; const ctx = { self: {}, globalThis: g, console }; vm.createContext(ctx); vm.runInContext(fs.readFileSync(lib, 'utf8'), ctx); const turf = ctx.turf || g.turf || ctx.self.turf;
const d = JSON.parse(fs.readFileSync(src)); let polys = []; for (const f of d.features) polys.push(...(f.geometry.type === 'MultiPolygon' ? f.geometry.coordinates : [f.geometry.coordinates]));
const bb = p => { let a = [1e9, 1e9, -1e9, -1e9]; for (const c of p[0]) { a[0] = Math.min(a[0], c[0]); a[1] = Math.min(a[1], c[1]); a[2] = Math.max(a[2], c[0]); a[3] = Math.max(a[3], c[1]); } return a; };
const res = []; let erros = 0; function divide(P, B, n) { if (!P.length) return; const [x0, y0, x1, y1] = B;
  if (n === 0) { for (const p of P) res.push(p); return; } const hx = (x1 - x0) >= (y1 - y0), m = hx ? (x0 + x1) / 2 : (y0 + y1) / 2;
  for (const b of hx ? [[x0, y0, m, y1], [m, y0, x1, y1]] : [[x0, y0, x1, m], [x0, m, x1, y1]]) { const O = []; const cx = turf.polygon([[[b[0], b[1]], [b[2], b[1]], [b[2], b[3]], [b[0], b[3]], [b[0], b[1]]]]);
    for (const p of P) { const q = bb(p); if (q[2] <= b[0] || q[0] >= b[2] || q[3] <= b[1] || q[1] >= b[3]) continue; if (q[0] >= b[0] && q[2] <= b[2] && q[1] >= b[1] && q[3] <= b[3]) { O.push(p); continue; }
      try { const r = turf.intersect(turf.featureCollection([turf.polygon(p), cx])); if (r) O.push(...(r.geometry.type === 'MultiPolygon' ? r.geometry.coordinates : [r.geometry.coordinates])); } catch (e) { erros++; console.log('erro', b, e.message); } }
    divide(O, b, n - 1); } }
divide(polys, [-180, -90, 180, 90], 10); const R = c => [+c[0].toFixed(4), +c[1].toFixed(4)];
fs.writeFileSync(out, JSON.stringify({ type: 'FeatureCollection', features: res.map(p => ({ type: 'Feature', properties: {}, geometry: { type: 'Polygon', coordinates: p.map(r => r.map(R)) } })) })); console.log(res.length, 'partes, erros', erros, 'max vértices', Math.max(...res.map(p => p.reduce((a, r) => a + r.length, 0))));
