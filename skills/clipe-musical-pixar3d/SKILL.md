---
name: clipe-musical-pixar3d
description: Produz um CRIATIVO MUSICAL em Pixar 3D (clipe 9:16 de uma música-história DR, nutra EUA) do áudio ao mp4 final, no padrão aprovado da casa — ficha de personagens com âncora de estilo, storyboard plano a plano ancorado na letra (Whisper), quadros Nano Banana 2.1, vídeos Seedance 2.0 Mini, QC e render com punch-in de refrão na batida. Use quando o usuário/copywriter mandar uma música (mp3) + letra de produto e pedir "criativo musical", "clipe da música", "storyboard da música em Pixar", "faz a música virar vídeo 3D". Não use para AD falado com avatar (samurai-ad), para personagem antropomórfico narrando VSL (storyboard-viral-3d) nem para prompt avulso (pixar3d).
---

<!-- editor-automatico:portao-de-credito -->
> **No Editor Automático:** gerar imagem, vídeo, avatar ou voz que gasta crédito é feito **só pelas etapas do pipeline do app** (ferramenta `etapa_rodar` do MCP `editor`), que mostram o preço e esperam a aprovação do aluno. Os comandos de geração citados nesta skill (`higgsfield generate`, `heygen`, `mmx`) ficam bloqueados na Conversa — use-os só como referência de modelo, prompt e parâmetros. Preço e saldo: `motores_listar`.

# Clipe musical Pixar 3D

Música de 4–10 min contando a história de um personagem 60+ (problema → fundo do poço → mentor → produto → volta por cima → oferta). Cada linha da letra vira 1 plano de 3–8 s. Tudo gerado no **seu gerador de IA** (pelas etapas do app).

Responder ao usuário **em português**; prompts **em inglês**.

## Regras fixas (nunca quebrar)

**Leia `referencias/REGRAS.md` inteiro antes do storyboard e antes da entrega**: são as regras A–G com o caso real e o jeito de conferir. Abaixo, o mínimo.

1. **Dinheiro:** antes de qualquer `hwstudio_gerar` mostre o custo e espere o "ok". Cada gasto novo (refação, lote extra) = confirmação nova. Job que não terminou → `hwstudio_status`, **nunca** gerar de novo. Nunca imprimir o token do HWStudio.
2. **Ator real = só tipo.** Quando o usuário manda foto/nome de ator ("o Walt é o ator do Thor"), descreva o TIPO físico (altura, maxilar, cabelo, barba, olhos, envelhecido para a idade do papel). **O nome nunca entra no prompt e a foto nunca vai em `image_urls`.** Todo prompt leva "not a likeness of any real person". Se o Seedance recusar por rosto real, mais estilização / costas / só mãos (recusa não cobra).
3. **Elenco:** pergunte etnia se não vier dita (Carol = todos brancos; Frank = afro-americanos). Voz/cantor é americano.
4. **Sem sangue, sem gore, sem texto no quadro** (só o rótulo do produto). Folhetos, livros, placas = "no readable text / blank cover".
5. **Frasco do produto PEQUENO:** "SMALL, real supplement size about 10 cm, enclosed by fingers, <4% of frame, label copied exactly from the reference". Sempre com `PRODUTO/01-<produto>.png` em `image_urls`. Frasco gigante foi reprovado (T2 do Frank).
6. **Mídia vai na pasta do job**, nunca no scratchpad. Versão antiga não se apaga: vai para `_old/`.
7. **Compliance — avisar o copywriter** (não decidir sozinho): arma apontada para pessoa, oferta da letra ≠ kit mostrado ("buy 2 get 1" precisa do kit de 3), personagem que parece gente real, promessa médica.

## Pipeline

### 0. Pasta do job
`<pasta de trabalho>/Demanda <Mês>/Criativo <Cliente> - Musical N - <Título>/` com `EXPORT, MEDIA/AUDIO, PERSONAGENS, PRODUTO, PROJECT, STORYBOARD/{QUADROS,REFS,VIDEOS}`. Copie para `STORYBOARD/` os scripts de `scripts/` desta skill e edite o topo de cada um (os valores são exemplos da Carol). Produto: frasco único + kits (`02`…`12-<produto>.png`).

### 1. Áudio → letra com tempo + batidas
- Whisper na música inteira **com** `--condition-on-previous-text False --hallucination-silence-threshold 2` (sem isso ele entra em loop repetindo um verso a música toda). Confira contra a letra colada pelo usuário.
- Batidas: librosa `beat_track` → `beats.npy` (usado no render dos refrões). Anote o BPM. librosa não está no Python global: crie uma venv.

### 2. Ficha de personagens (`FICHA_PERSONAGENS.md`)
Modelo: a ficha do seu último clipe aprovado. Bloco de estilo de ficha (16:9, turnaround à esquerda + 6 expressões à direita, "NOT A PHOTOGRAPH… not a likeness of any real person… NO text"). Por personagem: quem é na história, visual em PT, 6 expressões do arco, prompt EN. Figurantes em grupo = uma ficha só em lineup. Personagem parecido com outro (filha/mãe) → passe a ficha do outro como referência.

**Ordem:** gere o PROTAGONISTA primeiro (≈ US$0,039, Nano Banana 2.1 `or:google/gemini-nano-banana-2.1`, 2K, 16:9), mostre e aprove. Todas as outras fichas levam a ficha dele em `image_urls` como **âncora de estilo** — sem âncora o modelo deriva para fotorreal.

### 3. Storyboard (`storyboard.json`)
Escreva um `storyboard_src.py` com tuplas `(t0, t1, letra, cena PT, câmera, refs, prompt EN)` → gera `[{id,t0,t1,letra,cena,camera,refs,prompt}]`. Regras:
- Planos de 3–8 s colados nos tempos do Whisper; cobrir a música inteira sem buraco.
- Variáveis de cenário reaproveitadas (sala, cozinha, consultório…) para manter continuidade.
- `refs`: códigos dos personagens (letra) + `P` (frasco) / `P3` (kit de 3). Todo plano com gente tem ao menos uma ficha 3D como referência.
- Literal na letra: se a letra diz "bottle from her handbag", mostra isso. Flashback com mesma cara, idade mudada.
- Intro instrumental: proponha cortar (o copywriter pediu no Frank).
- Para o refrão, planos curtos de impacto; o render ainda divide no ritmo.

`montar_pagina.py` gera `storyboard.html` (cartões 9:16 com letra/cena/câmera) para o usuário revisar.

**Trava antes de gastar:** `python3 STORYBOARD/confere_storyboard.py` (edite `NOMES` e `PROT`) aponta buraco de tempo, plano longo, pessoa citada fora das refs, frasco sem `P` e já soma o custo. É filtro por palavra: resolva os avisos e mesmo assim leia a letra de cada plano com gente (REGRAS C1–C5).

### 4. Orçamento (mostrar e esperar o ok)
- Fichas: N × US$0,039.
- Quadros: nº de planos × US$0,039 (Nano Banana, 9:16).
- Vídeos: Seedance 2.0 Mini `or:bytedance/seedance-2.0-mini`, **US$0,0756/s, mínimo 4 s**, 720p 9:16 → Σ max(4, duração) × 0,0756. Uma música de 9,5 min com ~137 planos ≈ 633 s ≈ US$48.
- Reserve ~10% para refações.

### 5. Quadros (Nano Banana)
`build_prompts.py` monta `f"{STYLE} {cast} SCENE: {prompt}{prod} {TAIL}"` → `prompts.json` + `quadros/spec.json`. Edite no topo: `CAST` (descrição curta por código), `REF` (caminho da ficha; o lote envia sozinho) e `PROD` (descrição do frasco). Cenário com geografia fixa ou plano reaproveitado: veja `GEO`/`reuso` em `referencias/build_prompts_exemplo_frank.py`. STYLE = "A SINGLE FULL-BLEED VERTICAL 9:16 FRAME FROM A PIXAR 3D ANIMATED FEATURE FILM… NOT A PHOTOGRAPH… Use the reference images ONLY for character identity, wardrobe and style; do NOT copy the reference sheet layout". TAIL = lente/luz/Octane + "NO text, NO letters, NO logos, NO watermark, NO blood".
Gere em lote no seu gerador (HWStudio, Higgsfield ou fal), uma key por plano, e baixe para `quadros/`.

### 6. QC dos quadros (antes de animar!)
Use o agente `qc-visual` ou contact sheet: colagem/painéis, texto queimado, fotorreal, deriva de rosto/figurino, frasco grande, cópia do layout da ficha. Refaça só os reprovados (key nova).

Confira ampliado (zoom 2–3×), não só na folha de contato. Reprovações reais da Carol:
- **Proporção esticada** (grupo em sofá/pé, S100/S101): no prompt, "normal body proportions, heads about 1/5 of body height".
- **Conte os braços.** Nunca peça luva/pano/objeto na mão junto com "hands on her heart": a luva solta no colo virou terceiro braço (S108).
- **Consultório/biblioteca/sala:** cartaz, diploma, prancheta e capa de livro saem com texto inventado. Peça "no posters, no certificates, blank book covers". Se escapar, `scripts/limpa_texto.py` apaga de graça no clipe pronto (rastreio + fundo).
- **Rótulo em TODO plano com frasco:** recorte e amplie 3× (S081 saiu "Reardine" com folha, S131 e S133 errados, e passaram na folha de contato). Nome/ícone errado corrige de graça com `scripts/rotulo.py` (rastreia o frasco, apaga a tinta errada, multiplica a do PNG real; editar `R` com 3 pontos por frasco; lê o clipe ORIGINAL 720×1280, nunca rodar sobre clipe já corrigido). Confira a borda da faixa azul e os dedos na frente.
- **Quem está na cena:** refs do storyboard têm que listar todos (S051/S052/S090 saíram sem a Carol ou o Walt). Flashback mantém idade e cenário da história.
- **Com quem fala:** se a letra é dirigida a alguém, os dois no quadro e o olhar no alvo (S108).

### 7. Vídeos (Seedance 2.0 Mini, image-to-video)
`build_videos.py` gera `videos_lote/spec.json` e o custo a partir do storyboard; plano cujo quadro mudou leva a ação nova em `OV`. Prompt curto por plano (escrito à mão): ação + câmera + "Pixar 3D animated film style, smooth natural motion, every character keeps the exact same face, skin tone and clothes as the image. No scene change, no text on screen." `duration = max(4, ceil(t1-t0))`, `generate_audio: false`. Câmera travada: `end_image` = o mesmo quadro. **Não usar Wan 3.0 como motor principal** (reprovado no Frank: deformava e mudava cena). **Plano B para recusa do Seedance** ("rosto de pessoa real", recusa não cobra): `or:alibaba/wan-3.0`, US$0,10/s, 720p, `generate_audio: false`. Os 4 recusados da Carol passaram no QC. O MiniMax H3 Max não tem provedor no OpenRouter (confira com `curl https://openrouter.ai/api/v1/models/<id>/endpoints` antes de orçar).
QC: `ffmpeg -vf "fps=2,scale=270:-2,tile=8x1"` por clipe; corte de cena interno `select='gt(scene,0.3)',showinfo`; preto `blackdetect`.

### 8. Montagem e render
`python3 STORYBOARD/render.py vN` (edite o bloco CONFIG: nome, áudio, OFF, refrões, LIMPO/INI/CROP). Para se houver buraco no storyboard, versão já existente ou menos de 4 GB livres, e no fim confere o nº de quadros (ffmpeg puro, 1080×1920 30 fps, cada plano aparado no seu t0–t1, clone do último quadro se o clipe for curto, áudio da música por cima, AAC 320k). Padrão aprovado pelo copywriter (v2/v3 do Frank):
- **Sem intro instrumental** (começa no primeiro verso/hook).
- **Refrões cortados a cada 3 batidas** com punch-in alternado (escalas 1.0→1.07, 1.28→1.34, 1.12→1.05, 1.22→1.30).
- Inserts de depoimento ("Thanks to <produto>") quando a letra cita outras pessoas usando.
- Planos com defeito no clipe: `LIMPO` (apara o fim e congela, com push-in), `INI` (pula o começo) e `CROP` (fecha o quadro para tirar o defeito). Prefira INI+CROP a congelar vários segundos. Confira o plano no render, não só no clipe cru (óculos duplicado do S002 da Carol passou porque o corte estava no lugar errado).
- Clipe bom só no começo: corte o trecho e use ida-e-volta (forward + reverse). Desacelere pouco (até ~0,66×) e só em movimento pequeno; esticar mais que isso com minterpolate faz blocos. Confira o trecho até o FIM do plano no render (o S087 foi dado como corrigido e o livro ainda abria no final).
- Salvar em `EXPORT/<Produto>_<Titulo>_9x16_vN.mp4` (nunca sobrescrever versão anterior). Se o Premiere estiver aberto, salvar também o .prproj em `PROJECT/`.

### 9. QC dentro do render
`python3 STORYBOARD/qc_render.py EXPORT/<arquivo>.mp4 <OFF> [ids]` → 6 quadros grandes por plano, do primeiro ao último, em `_qc_render/`. Abra um por um. Checklist:
- [ ] nº de quadros = esperado; último quadro de cada plano ainda é daquele plano (senão há dessincronia)
- [ ] quem está em cena e para quem olha batem com a letra
- [ ] braços, mãos e proporção no começo e no fim
- [ ] rótulo ampliado 3× em todo plano com frasco; frasco pequeno
- [ ] nenhum texto além do rótulo; sem sangue
- [ ] óculos e acessórios sem duplicar; objeto que abre ou fecha sem deformar
- [ ] nenhum plano parado nem preto; loudness perto de −14 LUFS
- [ ] kit da oferta = letra

### 10. Rodada de revisão do usuário/copywriter
1. Passe cada queixa para plano + tempo (**tempo na saída = tempo do storyboard − OFF**) e abra o plano ampliado. Se ele mandou print, ache o quadro exato.
2. Procure o mesmo defeito nos outros planos antes de responder.
3. Separe: **de graça** (A3) e **pago** (quadro US$0,039 + vídeo US$0,0756/s, mín. 4 s). Mostre a tabela com o total e espere o ok só do pago.
4. Refeito: corrija `refs`/prompt no `storyboard.json` (a causa), key nova no lote, original para `_old/` com hora no nome.
5. QC do clipe → instala em `VIDEOS/` → `render.py vN+1` → `qc_render.py` nos planos mexidos e vizinhos → versão anterior para `EXPORT/_old/`.
6. Atualize a página (`montar_pagina.py`) e responda plano a plano: o que mudou, o que ficou imperfeito, o que eu deixei passar e por quê.

### 11. Entrega
Abrir a pasta EXPORT, listar ao usuário: duração, nº de planos, custo gasto, defeitos que ficaram e pendências de compliance para o copywriter.

### 12. Legenda Apple (só quando pedirem; grátis, local)
Scripts em `scripts/legenda/` (copiar para a pasta do job; a fonte vem de LEGENDA_FONTE/LEGENDA_FAMILIA ou cai na Arial Bold). Trabalhar sobre o EXPORT final aprovado; saída `..._legendado.mp4` ao lado, sem tocar no original.
1. Áudio do EXPORT em WAV → Whisper com tempo por palavra (`NOME.json`, `--condition-on-previous-text False`) + letra verdadeira em `letra_NOME.txt`.
2. `alinha.py NOME` casa a letra com o Whisper (difflib) e lista o que não casou: conferir à mão, inclusive refrão repetido.
3. `gera_ass.py NOME` → `NOME.ass` + `NOME_blocos.txt`. SF Pro Bold 92 px, 2 a 4 palavras, palavra entra desfocada→nítida, já cantada a 62%, sombra suave, Y=1400.
4. `folha.sh` no vídeo INTEIRO antes de queimar. Onde a legenda cobrir rosto, rótulo ou texto da cena, pôr `[t0,t1,y]` em `NOME_y.json` (Y 520 a 720 = em cima; 1570 a 1720 = embaixo) e gerar de novo.
5. `queima.sh` (ffmpeg-full com libass; exige 4,5 GB livres; um por vez). Conferir nº de quadros igual ao original e 32 amostras do arquivo queimado contra o `_blocos.txt`.

