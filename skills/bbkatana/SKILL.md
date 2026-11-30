---
name: bbkatana
description: Faz vídeo de lançamento/institucional no estilo "Higgsfield Katana" (motion em código, pegada app launch) com HyperFrames — tipografia gigante cinética, telas reais do produto em 3D com zoom e cursor, whip pan, zoom-through, varredura, marca montada em fatias com batida, SFX em cada transição e locução clonada sincronizada palavra a palavra. Use quando o usuário pedir "/bbkatana", "vídeo estilo Katana", "vídeo de lançamento do app/produto", "institucional nessa pegada" ou um novo vídeo igual ao do Chat. Não use para Reels 9:16 na gramática da casa (cartões creme, legenda palavra a palavra) — esses são outras skills.
---

<!-- editor-automatico:portao-de-credito -->
> **No Editor Automático:** gerar imagem, vídeo, avatar ou voz que gasta crédito é feito **só pelas etapas do pipeline do app** (ferramenta `etapa_rodar` do MCP `editor`), que mostram o preço e esperam a aprovação do aluno. Os comandos de geração citados nesta skill (`higgsfield generate`, `heygen`, `mmx`) ficam bloqueados na Conversa — use-os só como referência de modelo, prompt e parâmetros. Preço e saldo: `motores_listar`.

# bbkatana — vídeo estilo Katana (app/product launch)

Referência aprovada: **vídeo institucional do Chat v02 (20/10/2026)** —
o seu primeiro vídeo aprovado nesse estilo.
A composição completa dele está em `referencia/hwchat_v02_index.html` (18 cenas, 77 s) — abra quando precisar de um padrão
de cena que o modelo não tem (e-mail, VS Code, pílulas convergindo, conectores virando nó, swapper de segurança etc.).

Tudo é código (HyperFrames + GSAP). **Nenhuma geração paga de vídeo/imagem** — o único custo é a locução (centavos).
O Katana de verdade (Higgsfield via MCP no claude.ai) NÃO é usado: precisa do conector autorizado e créditos pagos.

## Antes de começar — pergunte só o que faltar
1. Produto/assunto e público (interno, cliente, redes).
2. Formato e duração (padrão: 16:9 1920×1080, 30 fps, 60–90 s). Para 9:16 adapte W/H e posições.
3. Voz (padrão: a sua voz clonada no ElevenLabs). Roteiro: escreva você uma proposta (≈2,4 palavras/s) e mostre antes de gerar a voz.
4. De onde vêm as telas (app local com dados demo, site, prints que o usuário mandar).

## Fluxo
```
SK=~/.claude/skills/bbkatana
P="<pasta de trabalho>/<Demanda do mês>/<Nome do vídeo>"   # sempre na pasta do projeto, nunca no scratchpad
bash $SK/scripts/init.sh "$P" "<Título>"
```
1. **Roteiro** → `voz/roteiro.txt`, uma frase por linha. Escreva "" normal; a pronúncia sai do `katana.json`.
2. **Voz** (ElevenLabs, sua voz clonada (id em `katana.json`), `eleven_v4`, /with-timestamps):
   ```
   defina ELEVENLABS_API_KEY (a chave da aba Contas do Editor Automático)      # nunca imprimir a chave
   python3 $SK/scripts/gerar_voz.py "$P"                  # todas; ou: gerar_voz.py "$P" 2 7  (refaz só essas)
   python3 $SK/scripts/montar_voz.py "$P"                 # voz/VOZ.wav + voz/palavras.json (tempo global por palavra)
   ```
   Ponha `"duracao"` no katana.json = fim da voz + ~1,6 s (o script sugere). Para escolher pronúncia:
   `gerar_voz.py "$P" --amostra A "Esse é o Chat"` (gera em voz/amostras/).
   **"" se fala em inglês** (`"pronuncia": {"": "eitch and dâbliu"}`) — o lettering continua mostrando "".
   Whisper sempre escreve "" e não prova a pronúncia: confira ouvindo, ou pela energia > 3,5 kHz (o "tch").
3. **Telas** → capturas reais em `telas/` e cópia em `hyperframes/assets/img/`.
   - App próprio: suba uma **instância separada com banco próprio e dados fictícios** (ex.: modo demo, outra porta);
     nunca filme a instância de uso real, nunca leia `.env` de credenciais.
   - Capture com Chrome headless próprio (playwright-core), janela do app 1440×900 em 2x. **Nunca gravar a tela inteira do Mac.**
   - Esconda por CSS (só no Chrome de captura) faixas de "modo demonstração", "respostas simuladas" etc. e mostre
     os itens que existem de verdade em produção (modelos, planos, preços).
   - Coisas que não dá pra capturar (e-mail, VS Code, outro app) → recrie em HTML fiel (ver `referencia/`).
   - Marca: PNG branco transparente em `assets/img/marca_branca.png`; ajuste `logoAR` (largura/altura).
4. **Composição** → edite `hyperframes/index.html` (o modelo tem 4 cenas de exemplo). Tempos de cada palavra vêm do
   `voz/palavras.json`; a palavra entra 0,04 s antes da fala (a biblioteca já desconta). Atualize as durações (`14`) em todo lugar.
5. **Som** → escreva `hyperframes/sfx_cues.json` (uma entrada por transição/clique/batida) e rode
   `python3 $SK/scripts/mix.py "$P"` → `assets/mix.wav` a −14 LUFS com a trilha abaixada sob a voz.
6. **Render** (Node ≥ 22):
   ```
   export PATH=/opt/homebrew/opt/node@24/bin:$PATH      # se der dyld/libsimdjson: brew reinstall node@24
   cd "$P/hyperframes" && npx hyperframes lint && npx hyperframes render --quality draft --output ../export/rascunho.mp4
   npx hyperframes render --quality delivery --output "../export/<Nome>_v01.mp4"
   ```
   Se o LUFS do MP4 sair fora (o render às vezes muda), troque a faixa sem reencodar o vídeo:
   `ffmpeg -i v.mp4 -i assets/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k v_ok.mp4`.
7. **QA obrigatório antes de mostrar**: `bash $SK/scripts/qa.sh "<mp4>" "<pasta>" <tempos das transições>`
   - congelamento: 0 trechos (fora respiro proposital);
   - áudio −14 LUFS (±0,3), pico ≤ −1 dBTP;
   - picos de variação > 0,30 que não são corte proposital = transição quebrada → abra a tira de 8 quadros e corrija;
   - extraia e OLHE quadros nas entradas de lettering e em cada cena (texto cortado, palavra fantasma, cartão cobrindo texto).
8. Entrega em `export/` com versão (`_v01`, `_v02` …); nunca sobrescrever versão anterior.

## A linguagem Katana (o que faz parecer Katana)
- **Ritmo:** corte ou transformação a cada 0,6–1,5 s; rampas de velocidade (entra rápido `expo.out` → deriva lenta `ease:'none'` → sai rápido `power3.in`). Nada de fade lento.
- **Tipografia enorme** ocupando o quadro: `line()` palavra a palavra com máscara + desfoque; `letters()` para a palavra-título em caixa alta; `swapper()` troca a palavra no mesmo lugar. Mistura: Inter Black (`disp`) + Archivo Narrow caixa alta (`cond`) + Newsreader itálico laranja (`ser`) em 1–2 palavras de ênfase.
- **UI como herói:** `shot()` recorta a captura em cartões; `fly()` entra em 3D (rotationY/X, z) e `move()` deriva; `zoomTo()` entra num detalhe; `cur()`+`click()` com ripple; `highlight()` caixa laranja. Explodir a tela em pedaços (pastas, chips, cartões) funciona muito bem.
- **Transições** (só estas quatro + corte seco com `punch()`): `pan()` whip com desfoque, `zoomThrough()` a câmera atravessa um elemento, `wipe()` varredura laranja, corte por forma (elemento cresce e vira a cena seguinte).
- **Palco:** escuro quase preto com brilho da cor de destaque (`bgd`) alternando com cenas claras do produto (`lt` + `bgc`). Abertura, trecho de segurança/confiança e fechamento no escuro.
- **Marca** montada em 16 fatias com batida (`logo()` + `flash()` + SFX impact-bass) na abertura, na apresentação do nome e no fechamento.
- **Som:** SFX em toda transição (whoosh), batida na marca, clique em cada `click()`, pop em chips/pílulas, riser antes da abertura e do fechamento; trilha com pulso, abaixada sob a voz. **Sem legenda queimada** (o lettering já é o texto).
- Proibido aqui: cartões creme editoriais e legenda palavra a palavra embaixo (gramática dos Reels da casa).

## Regras de tempo das cenas (o que causou "bug" na v01)
| Transição | `data-start` da cena nova | cena que sai precisa durar até |
|---|---|---|
| `zoomThrough(a,b,t)` | t + 0,14 | ≥ t + 0,4 |
| `pan(a,b,t)` | t | ≥ t + 0,5 |
| `wipe(t)` | t + 0,28 (o corte acontece com o painel cobrindo) | ≥ t + 0,3 |
| corte seco + `punch()` | t | t |
Cada cena num `data-track-index` próprio. Se a cena nova tem fundo opaco e entra por cima durante um corte por forma, só ligue o fundo depois que o elemento que cresce saiu (`tl.set(bg,{opacity:0},0)` e liga no tempo certo).

## Armadilhas (já resolvidas na biblioteca — não reintroduza)
- Elemento que anima depois **sem** `tl.set(opacity 0)` em t=0 aparece pronto, some e entra (pop). Use `hide()`/`fly()`/`fx()`.
- `tl.to` relativo quebra no render (que busca quadros fora de ordem) → sempre `fromTo` com `immediateRender:false`.
- Câmera com `sine.inOut` por cena dá "travada" antes do corte → a câmera global (`camera()`) é linear e atravessa os cortes.
- Cena parada só com texto congela no freezedetect → manter deriva (`move`, escala 1→1,07 com `ease:'none'`).
- Desfoque que liga/desliga num quadro parece bug → rampa (sobe na 1ª metade, desce na 2ª).
- Varredura rápida demais (0,6 s inteira) vira "pisca" → cobre 0,28 s, segura 2 quadros, revela 0,34 s.
- Zoom-through entrando de escala muito pequena mostra a borda do retângulo escuro → entrar de 1,5 → 1.
- Dois cartões semitransparentes um sobre o outro = imagem dupla → o que sai sai com desfoque rápido (0,22 s) antes do outro entrar.
- Lettering por cima de cartão: confira por quadro; afaste ou escureça a área (gradiente) antes de escrever.
- Mais detalhe: memória `hyperframes-tranco-e-lapso`.

## Biblioteca (`hyperframes/katana.js`) — resumo
`const K = Katana({dur, logoImg, logoAR, shotW})` · `K.camera()` no começo · no fim do script, literal: `window.__timelines["main"] = tl;` (o lint procura essa linha no HTML; `K.register()` sozinho dá erro de lint).
`line(parent, [[palavra, t, 'ser'?]…], {x|center, y, size, cls, col})` · `out(L, t)` · `letters(parent, 'TEXTO', t, {…})` ·
`swapper(parent, [[html, t]…], {…})` · `shot(parent, img, [x,y,w,h], escala, left, top, {radius})` · `zoomTo(S, rect, t, dur)` ·
`zoomBack` · `pt(S, x, y)` (ponto da captura → tela) · `fly(e, t, from, repouso, d)` · `move(e, t, from, to, d)` ·
`highlight(parent, S, rect, t, tOff)` · `logo(parent, cx, cy, largura, tBatida, {word, wordT, img, ar})` ·
`cur(t, de, para)` · `click(t, p)` · `curOff(t)` · `flash(t, a)` · `whiteHit(t)` · `fadeOut(t)` ·
`pan(a, b, t, dx, dy)` · `zoomThrough(a, b, t, ox, oy)` · `wipe(t)` · `punch(id, t)` · `sin(id)` = palco da cena.
