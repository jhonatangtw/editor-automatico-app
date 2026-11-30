#!/usr/bin/env node
// mapa-blackbelt: node mapa.mjs <novo|relevo|previa|quadros|render|base> <pasta> [opções]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { spawn, execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const A = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'assets');
const [cmd, pasta, ...rest] = process.argv.slice(2); const op = {}; for (let i = 0; i < rest.length; i++) if (rest[i].startsWith('--')) op[rest[i].slice(2)] = rest[i + 1] && !rest[i + 1].startsWith('--') ? rest[++i] : true;
const morre = m => { console.error('ERRO: ' + m); process.exit(1); };
process.on('uncaughtException', e => morre(String(e?.message || e).split('\n')[0]));
if (!cmd || (cmd !== 'base' && !pasta)) morre('uso: mapa.mjs <novo|relevo|previa|quadros|render> <pasta do mapa> [--de s --ate s --escala 2 --fps 30 --n 12 --t 1,2,3 --saida arq.mp4 --sim]');
const P = pasta && path.resolve(pasta);
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.geojson': 'application/json', '.png': 'image/png', '.ttf': 'font/ttf' };
function servidor(porta = 0) { return new Promise(ok => { const s = http.createServer((q, r) => { let u = decodeURIComponent(q.url.split('?')[0]); const b = u.startsWith('/_bb/') ? [A, u.slice(5)] : [P, u.slice(1)]; let f = u === '/' ? path.join(A, 'index.html') : path.join(...b);
  if (u !== '/' && !f.startsWith(b[0] + path.sep)) { r.writeHead(403).end(); return; }
  fs.readFile(f, (e, d) => { if (e) { r.writeHead(404).end(); return; } r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }).end(d); }); }); s.listen(porta, '127.0.0.1', () => ok([s, s.address().port])); }); }
const CHROME = process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
async function abre(W, H, escala) {
  const [srv, porta] = await servidor(), perfil = fs.mkdtempSync(path.join(os.tmpdir(), 'mapabb-'));
  const ch = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + perfil, '--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars', '--no-first-run', '--no-default-browser-check', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-extensions', '--mute-audio', '--force-color-profile=srgb', `--window-size=${W},${H}`, 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
  const fecha = async () => { try { ch.kill(); } catch {} srv.close(); await new Promise(r => setTimeout(r, 400)); fs.rmSync(perfil, { recursive: true, force: true, maxRetries: 5 }); }; process.once('SIGINT', async () => { await fecha(); process.exit(130); });
  try {
    const dt = await new Promise((ok, no) => { let b = ''; ch.stderr.on('data', d => { b += d; const m = /ws:\/\/127\.0\.0\.1:(\d+)/.exec(b); if (m) ok(m[1]); }); setTimeout(() => no(new Error('Chrome não abriu')), 20000); });
    const alvo = (await (await fetch(`http://127.0.0.1:${dt}/json`)).json()).find(x => x.type === 'page'); const ws = new WebSocket(alvo.webSocketDebuggerUrl); await new Promise((r, n) => { ws.onopen = r; ws.onerror = n; });
    let id = 0; const esp = new Map(), cons = []; ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) { const p = esp.get(m.id); esp.delete(m.id); m.error ? p[1](new Error(m.error.message)) : p[0](m.result); } else if (m.method === 'Runtime.exceptionThrown') cons.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text); };
    const cdp = (method, params = {}) => new Promise((a, b) => { esp.set(++id, [a, b]); ws.send(JSON.stringify({ id, method, params })); });
    const ev = async x => { const r = await cdp('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
    await cdp('Runtime.enable'); await cdp('Page.enable'); await cdp('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: escala, mobile: false });
    await cdp('Page.navigate', { url: `http://127.0.0.1:${porta}/?escala=${escala}` });
    for (let i = 0; ; i++) { await new Promise(r => setTimeout(r, 250)); const s = await ev('window.__erro?"E"+window.__erro:(window.__mapa?"ok":"")').catch(() => ''); if (s === 'ok') break; if (s?.[0] === 'E') throw new Error(s.slice(1)); if (i > 240) throw new Error('mapa não carregou em 60 s ' + cons.join(' | ')); }
    const foto = async t => { await ev(`window.__mapa.ir(${t})`); const r = await cdp('Page.captureScreenshot', { format: 'png', optimizeForSpeed: true }); return Buffer.from(r.data, 'base64'); };
    return { ev, foto, fecha };
  } catch (e) { await fecha(); throw e; }
}
const cfg = () => { const f = path.join(P, 'mapa.json'); if (!fs.existsSync(f)) morre('não achei ' + f); return JSON.parse(fs.readFileSync(f, 'utf8')); };
const tam = c => [c.largura || 1920, c.altura || 1080];
async function baixa(lista, dir, max = 12) { let ok = 0, by = 0; const fila = [...lista], falhas = []; await Promise.all(Array.from({ length: max }, async () => { while (fila.length) { const k = fila.pop(), f = path.join(dir, k + '.png'); if (fs.existsSync(f)) { ok++; continue; }
  for (let i = 0; ; i++) try { const r = await fetch(`https://s3.amazonaws.com/elevation-tiles-prod/terrarium/${k}.png`); if (!r.ok) throw new Error(r.status); const b = Buffer.from(await r.arrayBuffer()); if (b.readUInt32BE(0) !== 0x89504e47) throw new Error('não é PNG'); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f + '.tmp', b); fs.renameSync(f + '.tmp', f); ok++; by += b.length; break; } catch (e) { if (i >= 3) { falhas.push(k); break; } await new Promise(r => setTimeout(r, 400 * 2 ** i)); } } }));
  return { ok, by, falhas }; }
const indice = dir => { const o = []; if (fs.existsSync(dir)) for (const z of fs.readdirSync(dir)) if (/^\d+$/.test(z)) for (const x of fs.readdirSync(path.join(dir, z))) for (const y of fs.readdirSync(path.join(dir, z, x))) if (y.endsWith('.png')) o.push(`${z}/${x}/${y.slice(0, -4)}`); fs.mkdirSync(dir, { recursive: true }); fs.writeFileSync(path.join(dir, 'indice.json'), JSON.stringify(o)); return o; };
async function pedidos(c) { const [W, H] = tam(c), m = await abre(W, H, 1); try { return await m.ev(`(async()=>{const M=window.__mapa;for(let t=0;t<=M.duracao;t+=${+op.passo || .5})await M.ir(t);await M.ir(M.duracao);return {k:[...window.__pedidos],a:window.__avisos}})()`); } finally { await m.fecha(); } }

if (cmd === 'base') { const l = []; for (let z = 0; z <= 4; z++) for (let x = 0; x < 2 ** z; x++) for (let y = 0; y < 2 ** z; y++) l.push(`${z}/${x}/${y}`); const d = path.join(A, 'relevo-base'), r = await baixa(l, d); indice(d); console.log(`base: ${r.ok}/${l.length} tiles, ${(r.by / 1e6).toFixed(1)} MB, falhas ${r.falhas.length}`); if (r.falhas.length) process.exit(1); }
else if (cmd === 'novo') { if (fs.existsSync(path.join(P, 'mapa.json'))) morre('já existe mapa.json em ' + P); fs.mkdirSync(P, { recursive: true }); fs.copyFileSync(path.join(A, '..', 'modelo', (op.modelo || 'campanha') + '.json'), path.join(P, 'mapa.json')); indice(path.join(P, 'relevo')); console.log('criado: ' + path.join(P, 'mapa.json')); }
else if (cmd === 'relevo') { // descobre os tiles pela câmera, mostra a conta e só baixa com --sim
  const c = cfg(), d = path.join(P, 'relevo'), tem = new Set([...indice(d), ...JSON.parse(fs.readFileSync(path.join(A, 'relevo-base', 'indice.json')))]); const r = await pedidos(c); const falta = r.k.filter(k => !tem.has(k)); r.a.forEach(a => console.log('aviso:', a));
  console.log(`a câmera usa ${r.k.length} tiles; faltam ${falta.length} (~${(falta.length * .07).toFixed(1)} MB) de s3.amazonaws.com/elevation-tiles-prod`);
  if (falta.length && !op.sim) console.log('nada baixado. Rode de novo com --sim para baixar.'); else if (falta.length) { const b = await baixa(falta, d); indice(d); console.log(`baixados ${b.ok} (${(b.by / 1e6).toFixed(1)} MB), falhas ${b.falhas.length}`); if (b.falhas.length) process.exit(1); } }
else if (cmd === 'previa') { const [, p] = await servidor(+op.porta || 8931); console.log(`http://127.0.0.1:${p}/?previa  (Ctrl+C para parar)`); }
else if (cmd === 'quadros') { const c = cfg(), [W, H] = tam(c), m = await abre(W, H, 1), dir = path.join(P, 'conferencia'); fs.mkdirSync(dir, { recursive: true }); for (const f of fs.readdirSync(dir)) if (/^q_\d+\.\d+\.jpg$/.test(f)) fs.unlinkSync(path.join(dir, f));
  try { const D = await m.ev('__mapa.duracao'), n = +op.n || 12, ts = op.t ? String(op.t).split(',').map(Number) : Array.from({ length: n }, (_, i) => D * (i + .5) / n); let prob = 0;
    for (const t of ts) { const b = await m.foto(t), o = await m.ev('__mapa.rotulosFora()'); if (o.length) { prob++; console.log(`t=${t.toFixed(2)}: ${o.join('; ')}`); } execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', '-', '-q:v', '3', path.join(dir, `q_${t.toFixed(2).padStart(6, '0')}.jpg`)], { input: b }); }
    const a = await m.ev('window.__avisos'); a.forEach(x => console.log('aviso:', x)); const fs_ = fs.readdirSync(dir).filter(f => f.startsWith('q_')).sort(), col = Math.min(4, fs_.length), lin = Math.ceil(fs_.length / col), w = 1920 / col;
    execFileSync('ffmpeg', ['-v', 'error', '-y', ...fs_.flatMap(f => ['-i', path.join(dir, f)]), '-filter_complex', fs_.map((f, i) => `[${i}]scale=${w}:-2,drawbox=0:0:iw:ih:black:1[v${i}]`).join(';') + (fs_.length > 1 ? ';' + fs_.map((_, i) => `[v${i}]`).join('') + `xstack=inputs=${fs_.length}:layout=` + fs_.map((_, i) => `${(i % col) * w}_${Math.floor(i / col)}`.replace(/_(\d+)$/, (_, k) => '_' + (k === '0' ? '0' : Array(+k).fill('h0').join('+')))).join('|') + ':fill=black[o]' : ';[v0]null[o]'), '-map', '[o]', '-frames:v', '1', '-q:v', '3', path.join(dir, 'folha.jpg')]);
    console.log(`${fs_.length} quadros, ${prob} com rótulo cortado/sobreposto → ${path.join(dir, 'folha.jpg')}`); } finally { await m.fecha(); } }
else if (cmd === 'render') { const c = cfg(), [W, H] = tam(c), esc = +op.escala || 1, m = await abre(W, H, esc), i0 = Date.now();
  try { const D = await m.ev('__mapa.duracao'), fps = +op.fps || c.fps || 30, de = +op.de || 0, ate = Math.min(D, +op.ate || D), n = Math.round((ate - de) * fps), out = path.resolve(op.saida || path.join(P, 'mapa.mp4')), tmp = out.replace(/\.mp4$/, '') + '.parcial.mp4';
    const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', String(fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', String(op.crf || 14), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', tmp], { stdio: ['pipe', 'inherit', 'inherit'] }); const fim = new Promise(r => ff.on('close', r));
    for (let i = 0; i < n; i++) { const b = await m.foto(de + i / fps); if (!ff.stdin.write(b)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 60 === 59 || i === n - 1) console.log(`${i + 1}/${n} quadros, ${((Date.now() - i0) / (i + 1)).toFixed(0)} ms/quadro`); }
    ff.stdin.end(); if (await fim) throw new Error('ffmpeg falhou'); fs.renameSync(tmp, out); (await m.ev('window.__avisos')).forEach(x => console.log('aviso:', x)); console.log('pronto: ' + out); } finally { await m.fecha(); } }
else morre('comando desconhecido: ' + cmd);
