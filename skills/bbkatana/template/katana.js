// katana.js — biblioteca de motion "estilo Katana" (lançamento de app/produto) para HyperFrames + GSAP.
// Extraída do vídeo institucional do Chat v02 (20/10/2026), com as transições já corrigidas.
// Uso: <script src="katana.js"></script> e depois `const K = Katana({ dur: 60 });` no script da composição.
// Tudo que a cena usa sai de K.* e entra numa única timeline pausada (K.tl), registrada em window.__timelines.main.
//
// REGRAS QUE ESTA BIBLIOTECA JÁ GARANTE (não quebre ao estender):
//  - todo elemento que anima depois começa escondido: tl.set(opacity 0) em t=0 (hide);
//  - sempre fromTo explícito com immediateRender:false (nada de tl.to relativo);
//  - câmera global com ease 'none' atravessando os cortes (sem "travada" no fim de cada cena);
//  - cena entrante começa invisível e por cima, sobrepondo ~4 quadros da que sai;
//  - desfoque sobe e desce em rampa (nunca liga/desliga de um quadro para o outro).
(function () {
  window.Katana = function (opts) {
    opts = opts || {};
    const DUR = opts.dur;
    const W = opts.w || 1920, H = opts.h || 1080;
    const P = opts.perspective || 1800;
    const tl = gsap.timeline({ paused: true });
    const $ = (s) => document.querySelector(s);
    const sin = (id) => document.querySelector('#' + id + ' .sin');
    function el(tag, cls, parent, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; parent.appendChild(e); return e; }
    function pos(e, o) { for (const k in o) e.style[k] = (typeof o[k] === 'number') ? o[k] + 'px' : o[k]; return e; }
    let seed = opts.seed || 4242; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    function hide(e) { tl.set(e, { opacity: 0 }, 0); }
    function fx(e, t, from, to) { tl.fromTo(e, from, Object.assign({ immediateRender: false }, to), t); }

    // ---------- tipografia cinética
    // words: [[texto, tempo, classeExtra?]] — classeExtra 'ser' = serifa itálica laranja (ênfase)
    function line(parent, words, o) {
      const L = el('div', 'line ' + (o.cls || 'disp') + ' ' + (o.col || 'white'), parent);
      L.style.fontSize = (o.size || 160) + 'px';
      if (o.center) pos(L, { left: 0, width: W, textAlign: 'center', top: o.y }); else pos(L, { left: o.x, top: o.y });
      L._w = [];
      words.forEach(([tx, t, c], i) => {
        const w = el('span', 'w ' + (c || ''), L); const wi = el('span', 'wi', w, tx);
        if (i < words.length - 1) L.appendChild(document.createTextNode(' '));
        hide(wi);
        fx(wi, t - 0.04, { yPercent: 118, opacity: 0, filter: 'blur(14px)' }, { yPercent: 0, opacity: 1, filter: 'blur(0px)', duration: o.dur || 0.5, ease: 'expo.out' });
        L._w.push(wi);
      });
      return L;
    }
    function out(L, t, d) { tl.fromTo(L._w, { yPercent: 0 }, { yPercent: d || -118, duration: 0.26, ease: 'power3.in', stagger: 0.02, immediateRender: false }, t); }
    // letra por letra (palavra-título em caixa alta, ex.: 'SEGURANÇA')
    function letters(parent, text, t, o) {
      const L = el('div', 'line ' + (o.cls || 'cond') + ' ' + (o.col || 'white'), parent);
      L.style.fontSize = o.size + 'px';
      if (o.center) pos(L, { left: 0, width: W, textAlign: 'center', top: o.y }); else pos(L, { left: o.x, top: o.y });
      L._w = [];
      [...text].forEach((ch) => { const w = el('span', 'w', L); const wi = el('span', 'wi', w, ch === ' ' ? '&nbsp;' : ch); hide(wi); L._w.push(wi); });
      tl.fromTo(L._w, { yPercent: 120, opacity: 0, filter: 'blur(10px)' }, { yPercent: 0, opacity: 1, filter: 'blur(0px)', duration: 0.55, ease: 'expo.out', stagger: o.st || 0.026, immediateRender: false }, t - 0.04);
      return L;
    }
    // troca de palavra no mesmo lugar: items [[html, tempo]]
    function swapper(parent, items, o) {
      const box = el('div', 'slot', parent);
      pos(box, { left: o.center ? 0 : o.x, top: o.y, width: o.center ? W : (o.w || 1700), height: Math.round(o.size * 1.32) });
      items.forEach(([html, t], i) => {
        const it = el('div', 'slotit ' + (o.cls || 'disp') + ' ' + (o.col || 'white'), box, html);
        it.style.fontSize = o.size + 'px';
        if (o.center) pos(it, { width: W, textAlign: 'center' });
        hide(it);
        fx(it, t - 0.04, { yPercent: 110, opacity: 0, filter: 'blur(10px)' }, { yPercent: 0, opacity: 1, filter: 'blur(0px)', duration: 0.5, ease: 'expo.out' });
        const nx = items[i + 1];
        if (nx) tl.fromTo(it, { yPercent: 0 }, { yPercent: -110, duration: 0.24, ease: 'power3.in', immediateRender: false }, nx[1] - 0.22);
      });
      return box;
    }

    // ---------- telas reais (cartões recortados de uma captura)
    // crop = [x, y, w, h] em pixels da captura no tamanho de referência (shotW, padrão 1440 = captura 2x de 1440x900)
    function shot(parent, img, crop, s, left, top, o) {
      o = o || {};
      const [x, y, w, h] = crop;
      const c = el('div', 'card', parent);
      pos(c, { left, top, width: Math.round(w * s), height: Math.round(h * s) });
      if (o.radius != null) c.style.borderRadius = o.radius + 'px';
      const ci = el('div', 'ci', c);
      const im = el('img', '', ci); im.src = 'assets/img/' + img;
      pos(im, { left: -x * s, top: -y * s, width: (o.shotW || opts.shotW || 1440) * s });
      el('div', 'gloss', c);
      return { c, ci, x, y, w, h, s, left, top, cur: { scale: 1, x: 0, y: 0 } };
    }
    // zoom dentro do cartão até um retângulo (coordenadas da captura)
    function zoomTo(S, rect, t, dur, ease, pad) {
      const [rx, ry, rw, rh] = rect; const Wc = S.w * S.s, Hc = S.h * S.s;
      const k = Math.min(Wc / (rw * S.s), Hc / (rh * S.s)) * (pad || 0.88);
      const cx = (rx + rw / 2 - S.x) * S.s, cy = (ry + rh / 2 - S.y) * S.s;
      const to = { scale: k, x: Wc / 2 - k * cx, y: Hc / 2 - k * cy };
      tl.fromTo(S.ci, Object.assign({}, S.cur), Object.assign({ duration: dur, ease: ease || 'expo.inOut', immediateRender: false }, to), t);
      S.cur = to;
    }
    function zoomBack(S, t, dur, ease) { const to = { scale: 1, x: 0, y: 0 }; tl.fromTo(S.ci, Object.assign({}, S.cur), Object.assign({ duration: dur, ease: ease || 'expo.inOut', immediateRender: false }, to), t); S.cur = to; }
    // ponto da captura -> ponto na tela (para cursor, clique, caixa de destaque)
    function pt(S, px, py) { return [S.left + S.cur.x + S.cur.scale * (px - S.x) * S.s, S.top + S.cur.y + S.cur.scale * (py - S.y) * S.s]; }
    // entrada 3D: chega rápido (expo) e fica num ângulo de repouso
    function fly(e, t, from, rest, d) {
      hide(e);
      fx(e, t, Object.assign({ transformPerspective: P, opacity: 0, filter: 'blur(18px)' }, from), Object.assign({ transformPerspective: P, opacity: 1, filter: 'blur(0px)', duration: d || 0.75, ease: 'expo.out' }, rest));
    }
    // deriva lenta depois da entrada (rampa de velocidade: rápido -> devagar)
    function move(e, t, from, to, d, ease) { tl.fromTo(e, Object.assign({ transformPerspective: P }, from), Object.assign({ transformPerspective: P, duration: d, ease: ease || 'none', immediateRender: false }, to), t); }
    // caixa de destaque laranja sobre um retângulo da captura
    function highlight(parent, S, rect, t, tOff) {
      const [rx, ry, rw, rh] = rect; const a = pt(S, rx, ry), b = pt(S, rx + rw, ry + rh);
      const hl = el('div', 'hl', parent); pos(hl, { left: a[0], top: a[1], width: b[0] - a[0], height: b[1] - a[1] });
      hide(hl);
      fx(hl, t, { opacity: 0, scale: 1.15 }, { opacity: 1, scale: 1, duration: 0.3, ease: 'expo.out' });
      if (tOff != null) tl.fromTo(hl, { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, tOff);
      return hl;
    }

    // ---------- marca montada em fatias, com batida
    // o.img = arquivo da marca em assets/img (PNG branco, transparente); o.ar = proporção largura/altura; o.word = palavra ao lado (ex.: 'Chat')
    function logo(parent, cx, cy, mw, tHit, o) {
      o = o || {};
      const AR = o.ar || opts.logoAR || (1820 / 750);
      const tWord = o.wordT || tHit + 0.06;
      const mh = mw / AR, wSize = Math.round(mh * 0.78), gap = mh * 0.22, wW = o.word ? wSize * (o.wordW || 2.0) : 0;
      const total = mw + (o.word ? gap + wW : 0);
      const L = el('div', 'logo', parent);
      pos(L, { left: cx - total / 2, top: cy - mh / 2, width: total, height: mh });
      const g = el('div', 'glow', L); pos(g, { left: -total * 0.25, top: -mh * 1.2, width: total * 1.5, height: mh * 3.4 });
      hide(g);
      fx(g, tHit, { opacity: 0, scale: 0.6 }, { opacity: 0.95, scale: 1.15, duration: 0.18, ease: 'power2.out' });
      tl.fromTo(g, { opacity: 0.95 }, { opacity: 0.35, duration: 1.2, ease: 'power2.out', immediateRender: false }, tHit + 0.18);
      const mk = el('div', 'mk', L); pos(mk, { width: mw, height: mh });
      const N = 16, sw = mw / N;
      for (let i = 0; i < N; i++) {
        const s = el('div', 'strip', mk);
        pos(s, { left: i * sw - 0.5, width: sw + 1, height: mh, backgroundImage: 'url(assets/img/' + (o.img || opts.logoImg || 'marca_branca.png') + ')', backgroundSize: mw + 'px ' + mh + 'px', backgroundPosition: (-i * sw + 0.5) + 'px 0px' });
        hide(s);
        const d = 0.42 + rnd() * 0.3;
        fx(s, tHit - d, { x: (rnd() - 0.5) * 1400, y: (rnd() - 0.5) * 900, rotation: (rnd() - 0.5) * 90, scale: 0.4 + rnd() * 1.4, opacity: 0, filter: 'blur(12px)' },
                        { x: 0, y: 0, rotation: 0, scale: 1, opacity: 1, filter: 'blur(0px)', duration: d, ease: 'expo.in' });
      }
      tl.fromTo(mk, { scale: 1.12 }, { scale: 1, duration: 0.5, ease: 'expo.out', immediateRender: false }, tHit);
      let wd = null;
      if (o.word) {
        // folga à esquerda: letras como o W do Newsreader passam da borda e a máscara cortava ("Vork")
        const pad = Math.round(wSize * 0.12);
        const cw = el('div', '', L); pos(cw, { position: 'absolute', left: mw + gap - pad, top: (mh - wSize * 1.15) / 2 + mh * 0.06, width: wW + 40 + pad, height: wSize * 1.25, overflow: 'hidden', paddingLeft: pad });
        wd = el('div', 'chat', cw, o.word); wd.style.fontSize = wSize + 'px'; wd.style.left = pad + 'px';
        hide(wd);
        fx(wd, tWord, { xPercent: -105, opacity: 0, filter: 'blur(8px)' }, { xPercent: 0, opacity: 1, filter: 'blur(0px)', duration: 0.6, ease: 'expo.out' });
      }
      return { L, mk, word: wd, g };
    }

    // ---------- cursor, clique, efeitos de tela (precisam dos elementos #cursor, #rip1, #flash, #white, #wipe, #fade no HTML)
    const cursor = $('#cursor'); hide(cursor); hide('#rip1');
    hide('#flash'); hide('#white'); hide('#wipe'); hide('#fade');
    function cur(t, a, b, d) { fx(cursor, t, { x: a[0], y: a[1], opacity: 1, scale: 1 }, { x: b[0], y: b[1], duration: d || 0.5, ease: 'expo.out' }); }
    function click(t, p) {
      tl.fromTo(cursor, { scale: 1 }, { scale: 0.78, duration: 0.07, ease: 'power2.out', yoyo: true, repeat: 1, immediateRender: false }, t);
      fx('#rip1', t, { x: p[0], y: p[1], scale: 0.2, opacity: 1 }, { x: p[0], y: p[1], scale: 2.4, opacity: 0, duration: 0.5, ease: 'expo.out' });
    }
    function curOff(t) { tl.fromTo(cursor, { opacity: 1 }, { opacity: 0, duration: 0.12, immediateRender: false }, t); }
    function flash(t, a) { fx('#flash', t, { opacity: a || 0.9 }, { opacity: 0, duration: 0.55, ease: 'power2.out' }); }
    function whiteHit(t, a) { fx('#white', t, { opacity: a || 0.85 }, { opacity: 0, duration: 0.35, ease: 'power2.out' }); }
    function fadeOut(t, d) { fx('#fade', t, { opacity: 0 }, { opacity: 1, duration: d || 0.65, ease: 'power1.in' }); }

    // ---------- transições (as quatro do estilo, já corrigidas)
    // varredura: painel cobre (0,28 s), segura 2 quadros — O CORTE (data-start da cena nova) FICA EM t+0,28 —, sai revelando (0,34 s)
    function wipe(t) {
      fx('#wipe', t, { x: -2800, skewX: -12, opacity: 1 }, { x: 0, skewX: -12, opacity: 1, duration: 0.28, ease: 'power3.in' });
      tl.fromTo('#wipe', { x: 0, skewX: -12, opacity: 1 }, { x: 2800, skewX: -12, opacity: 1, duration: 0.34, ease: 'power3.out', immediateRender: false }, t + 0.34);
    }
    // whip pan: as duas cenas andam juntas por 0,5 s; borrão em rampa. A cena b precisa começar (data-start) <= t.
    function pan(a, b, t, dx, dy) {
      dx = dx == null ? -W : dx; dy = dy || 0; const D = 0.5;
      tl.set(sin(b), { x: -dx, y: -dy }, 0);
      tl.fromTo(sin(a), { x: 0, y: 0 }, { x: dx, y: dy, duration: D, ease: 'power3.inOut', immediateRender: false }, t);
      tl.fromTo(sin(b), { x: -dx, y: -dy }, { x: 0, y: 0, duration: D, ease: 'power3.inOut', immediateRender: false }, t);
      [a, b].forEach((id, k) => {
        tl.fromTo(sin(id), { filter: 'blur(' + (k ? 30 : 0) + 'px)' }, { filter: 'blur(30px)', duration: D / 2, ease: 'sine.in', immediateRender: false }, t);
        tl.fromTo(sin(id), { filter: 'blur(30px)' }, { filter: 'blur(0px)', duration: D / 2, ease: 'sine.out', immediateRender: false }, t + D / 2);
      });
    }
    // zoom-through: a câmera entra num ponto (ox, oy) da cena a e sai na b.
    // Cena b: data-start = t+0,14; cena a: termina em t+0,4 ou depois.
    function zoomThrough(a, b, t, ox, oy) {
      tl.set(sin(b), { scale: 1.5, opacity: 0, filter: 'blur(24px)' }, 0);
      tl.fromTo(sin(a), { scale: 1, opacity: 1, transformOrigin: ox + 'px ' + oy + 'px' }, { scale: 7, opacity: 0, duration: 0.4, ease: 'power2.in', immediateRender: false, transformOrigin: ox + 'px ' + oy + 'px' }, t);
      tl.fromTo(sin(a), { filter: 'blur(0px)' }, { filter: 'blur(20px)', duration: 0.4, ease: 'sine.in', immediateRender: false }, t);
      tl.fromTo(sin(b), { scale: 1.5, opacity: 0, filter: 'blur(24px)' }, { scale: 1, opacity: 1, filter: 'blur(0px)', duration: 0.55, ease: 'expo.out', immediateRender: false }, t + 0.14);
    }
    // corte seco com punch-in (a cena nova chega 14% maior e assenta)
    function punch(id, t, from) { tl.fromTo(sin(id), { scale: from || 1.14 }, { scale: 1, duration: 0.55, ease: 'expo.out', immediateRender: false }, t); }

    // ---------- câmera global e grão (chamar uma vez)
    function camera() {
      tl.fromTo('#cam', { rotation: -0.5, scale: 1.05 }, { rotation: 0.5, scale: 1.085, duration: DUR, ease: 'none' }, 0);
      for (let i = 0, t = 0; t < DUR; i++, t += 4) tl.fromTo('#cam', { x: i % 2 ? 40 : -40 }, { x: i % 2 ? -40 : 40, duration: Math.min(4, DUR - t), ease: 'none', immediateRender: false }, t);
      for (let i = 0, t = 0; t < DUR; i++, t += 5) tl.fromTo('#cam', { y: i % 2 ? 22 : -22 }, { y: i % 2 ? -22 : 22, duration: Math.min(5, DUR - t), ease: 'none', immediateRender: false }, t);
      tl.fromTo('#grain', { x: 0, y: 0 }, { x: 48, y: -36, duration: DUR, ease: 'steps(' + Math.floor(DUR * 12) + ')' }, 0);
    }
    function register() { window.__timelines = window.__timelines || {}; window.__timelines['main'] = tl; }

    return { tl, DUR, W, H, P, $, sin, el, pos, rnd, hide, fx, line, out, letters, swapper, shot, zoomTo, zoomBack, pt, fly, move, highlight,
             logo, cur, click, curOff, flash, whiteHit, fadeOut, wipe, pan, zoomThrough, punch, camera, register };
  };
})();
