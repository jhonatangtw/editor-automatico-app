---
name: depoimentos-blackbelt
description: Depoimentos - Blackbelt. Faz criativos de DEPOIMENTO (testemunho de cliente, avatar falando para a câmera em casa) para nutra/saúde EUA, da copy ao vídeo com lipsync — persona por depoimento, imagem base fotorrealista no ChatGPT 2.6 Imagem, frasco na mão na escala certa, voz americana sob medida no ElevenLabs, voice changer, lipsync HeyGen Avatar 6 no seu gerador de IA e montagem. Use quando o usuário pedir "depoimentos", "testemunhos", "faz os 10 depoimentos da copy", "/depoimentos-blackbelt", ou mandar um doc de copy com DP1…DP10 / D01…D10. Não use para UGC com produto em destaque (receita-edicao-ugc), troca de avatar de AD pronto (samurai-troca-avatar) nem AD com body + hooks (samurai-ad).
---

<!-- editor-automatico:portao-de-credito -->
> **No Editor Automático:** gerar imagem, vídeo, avatar ou voz que gasta crédito é feito **só pelas etapas do pipeline do app** (ferramenta `etapa_rodar` do MCP `editor`), que mostram o preço e esperam a aprovação do aluno. Os comandos de geração citados nesta skill (`higgsfield generate`, `heygen`, `mmx`) ficam bloqueados na Conversa — use-os só como referência de modelo, prompt e parâmetros. Preço e saldo: `motores_listar`.

# Depoimentos - Blackbelt

Guarde num `referencias/` seu os prompts e as descrições de voz do primeiro job aprovado: viram o molde dos próximos.

Sempre responder em português. Nunca mostrar chave nem token em mensagem. Mídia vai para a pasta do job, nunca para o scratchpad.

## Estrutura do job

```
AUDIO/ (roteiros.json = {D01: texto, ...})   IMAGENS/vN/ + _folha_contato_vN.jpg
PRODUTO/ (frasco_ref, rotulo_close)          PROMPTS/ (prompts_vN.py + lotes .json)
LIPSYNC/   EXPORT/ (<job>_DXX_depoimento_1080p.mp4)   QA/
```

## 1. Ler a copy

- Cada depoimento vira uma persona: idade, etnia, região dos EUA, gênero e papel (avó, viúva, filha, filho).
- **Onde o produto aparece quem decide são os comentários do copywriter.** Há três casos:
  - "pote no cenário": o frasco fica apoiado e visível;
  - "na mão": o avatar segura o frasco;
  - "na mão depois que fala do produto": começa sem o frasco e depois aparece com ele.
- **Nunca pôr frasco na mão por conta própria.** Só onde a copy pede; o usuário já corrigiu isso.

## 2. Imagem base (uma por depoimento)

- **Modelo:** ChatGPT 2.6 Imagem = `or:openai/gpt-image-2.6-flare` no seu gerador de IA, com params `{"quality":"high","aspect_ratio":"9:16","output_format":"png"}`.
  - Sai em 864×1536 e custa uns US$ 0,04–0,06 por imagem. O orçamento costuma vir abaixo do custo real.
  - Se o nome do modelo pedido não existir, **avisar antes** de usar outro.
- **Cada depoimento com identidade visual própria.** Variar cenário, móveis, luz, enquadramento, posição da câmera, roupa e postura. Não repetir mesa nem ângulo: o usuário reprovou a rodada em que todos estavam parecidos.
- **Referência:** buscar no Pinterest retrato documental real (idoso em casa, luz lateral de janela, sujeito fora do centro, interiores americanos vividos, filme 35 mm). Criar personagens originais, sem copiar identidade.
- **Nada de microfone.** Sem lapela, sem fio.
- **Ordem do prompt (skill /photorealism-prompts):** cena → câmera e luz → LOOK → bloco anti-stock → trava de produto → frase final obrigatória.
  - LOOK = olhando direto para a lente, **boca fechada** (o lipsync precisa disso), sem microfone.
- **Referências para foto com frasco na mão:**
  1. a foto da própria persona, se houver;
  2. `frasco_ref`;
  3. `rotulo_close`.
  - Descrever o rótulo por extenso no prompt.
- **Escala do frasco na mão (calibrada no D04 em 30/11):**
  - v4 ficou grande demais (80% do rosto).
  - v4b ficou pequena demais (metade do rosto).
  - **Certo: a altura total, com a tampa, é cerca de 2/3 do rosto (do queixo à sobrancelha)**, um pouco maior que o dedo indicador. Dedos envolvendo o frasco, a mão claramente maior que ele, à altura do peito, rótulo de frente.
  - Para corrigir uma imagem só, passar a versão anterior como 1ª referência e dizer quanto aumentar ou diminuir (ex.: "35% BIGGER than in the first reference").
- **Nunca colar um frasco recortado na cena.** Se o lipsync estragar o rótulo, recolar o rótulo no vídeo.
- **Mesma pessoa numa 2ª foto** (parte com o frasco na mão): passar o id da 1ª imagem como referência e abrir o prompt com "IDENTITY: the SAME person as in the reference image — same face, skin, hair, clothes, room, light, camera position…".
- **Entrega para aprovação:**
  - folha de contato numerada (`IMAGENS/_folha_contato_vN.jpg`);
  - cada imagem avulsa;
  - link do Drive.

## 3. Voz — sempre americana, sempre natural

**O que funcionou: o ElevenLabs (conta própria).**
- **Chave:** `ELEVENLABS_API_KEY` (a mesma chave da aba Contas do Editor Automático). Nunca imprimir.
- **Plano Starter:**
  - `mp3_44100_128` (o 192 dá 403);
  - limite de 10 vozes customizadas. Apagar as antigas só com ok.
- **Voz sob medida por persona:**
  1. `POST /v1/text-to-voice/design` (eleven_ttv_v3) devolve 3 prévias;
  2. salvar a escolhida com `POST /v1/text-to-voice`;
  3. gerar a fala com `/v1/text-to-speech/{id}` e `model_id: eleven_v4` ("sai bem natural").
- **Descrição da voz:**
  - idade, etnia, região, timbre, jeito de falar;
  - mais o sufixo LIMPO (microfone de lapela, banda cheia, sem filtro de telefone).
  - **Nunca escrever "phone camera", "home recording" e afins:** a voz sai abafada, "falando no telefone" (energia acima de 4 kHz perto de −50 dB; voz boa fica entre −17 e −27 dB, medido com librosa).
- **Consertar voz abafada ou que não combina:** voice changer `/v1/speech-to-speech/{id}`, multipart, `model_id=eleven_multilingual_sts_v2`.
  - Ele mantém o tempo da fala, então dá para trocar o áudio num lipsync pronto com `ffmpeg -map 0:v -map 1:a -c:v copy`, sem refazer o lipsync.
- **Escolha de voz:** gerar uma amostra curta de cada candidata, o usuário ouve e apaga as que não gosta, e só então gerar os roteiros inteiros.

**Reprovados pelo usuário — não oferecer de novo:**
- vozes prontas (preset) do Higgsfield: "mais fake ainda";
- vozes do HWStudio sem desenho por persona: no D02 "a voz não tem nada a ver com ela";
- **Seed-TTS 3.0** (OpenRouter `bytedance-seed/seed-tts-3-0`, 502 vozes): "áudios ruins" (30/11).
  - Quase não há voz feminina idosa, nem fala afro-americana perceptível.
  - A nota de naturalidade dada pelo Gemini não garantiu nada.

## 4. Lipsync (seu gerador de IA)

- **Fluxo de gasto:** `enviar_arquivo`, depois `preparar_lote`, depois **mostrar o custo e esperar o ok**, e só então `gerar_lote(lote, custo_usd)` com o mesmo valor. O lote expira em 10 min.
  - `status(lote)`, com o parâmetro `lote`.
  - `baixar(arquivo)`: a URL vale 10 min. Usar a URL inteira, com `response-content-disposition`, no curl.
- **Item:** `{"tipo":"lipsync","motor":"fal-heygen-avatar-6-image-to-video","foto":ID,"audio":ID,"nome":...,"params":{"resolution":"1080p"}}`.
  - Sem campo `prompt` (dá 400).
  - O motor `avatar-6` (HeyGen direto) também serve.
- **Custo real ≈ US$ 0,10 por segundo de fala.** No `avatar-6` o orçamento mostra US$ 0,50 por item, mas a cobrança real é por segundo: avisar o usuário do valor real. O motor fal já cota certo.
- **Limites:**
  - no máximo 3 itens por lote; o resto volta "recusado_pelo_studio", sem cobrança. "recusado" também aparece quando o crédito da empresa acaba;
  - áudio de até cerca de 41 s por item. Roteiro maior se divide em a/b com a mesma foto.
- **Produto no meio do roteiro:**
  1. cortar o áudio no momento em que fala do produto;
  2. parte a com a foto sem frasco;
  3. parte b com a foto `_mao`;
  4. emendar em corte seco.
- **Espera:** `python3 -c "import time;time.sleep(N)"` (o `sleep` puro é bloqueado).

## 5. Montagem e entrega

- **Concatenação** com ffmpeg concat. Depois:
  - `loudnorm I=-14:TP=-1.5`;
  - libx264 crf 17 e aac 256k, em 1080×1920;
  - usar `-fps_mode`, nunca `-vsync`.
- **QA:** folha de quadros de cada vídeo, conferindo:
  - o rótulo legível;
  - o frasco na escala certa;
  - a boca sincronizada;
  - nenhum microfone.
- **Nomes:** `EXPORT/<job>_DXX_depoimento_1080p.mp4`. Subir no Drive e mandar o link.
- **Relatório final:** o custo de cada etapa, com o valor real e não o orçado.
