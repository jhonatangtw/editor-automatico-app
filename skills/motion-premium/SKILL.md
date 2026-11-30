---
name: motion-premium
description: Faz vídeo de motion premium 100% por código (HTML/CSS/WebGL → quadros → ffmpeg) em um dos 7 estilos gravados dos prompts do Zane Hoyer — Filme de Lançamento 3D, SaaS Neon Verde, SaaS Vidro Azul, Reels Vidro Azul, Reels Neon Verde, Documentário Câmera Contínua e Sound Design. Use quando o usuário digitar "/motion-premium <estilo>", colar um comando copiado do app Motion Premium, ou pedir "estilo lançamento 3D", "SaaS verde", "SaaS azul", "reels vidro azul", "reels neon verde", "estilo documentário câmera contínua", "documentário estilo Netflix por código" ou "coloca o sound design". Não use para o padrão visual do próprio usuário no After Effects (AE v07) nem para vídeo gerado por IA.
---

# Motion Premium

Sete prompts prontos, gravados **palavra por palavra** em `prompts/<slug>.md` (em inglês, como o autor escreveu). A skill só escolhe o prompt certo, preenche os campos com o que o usuário deu e segue o prompt.

## Os estilos e como chamar

| Chamar | Nome | O que é | O que o usuário precisa anexar |
|---|---|---|---|
| `/motion-premium lancamento-3d` | Filme de Lançamento 3D | Anúncio de software 16:9 4K ~30 s com objetos 3D e telas de vidro, guiado pelas referências | Imagens de referência (obrigatório) |
| `/motion-premium saas-verde` | SaaS Neon Verde | Promo de software, fundo quase preto + neon verde, 6 cenas ~44 s | Referências (opcional) |
| `/motion-premium saas-azul` | SaaS Vidro Azul | Lançamento de SaaS em vidro e cromo, símbolo herói + 3 funções, ~43 s | Referências (opcional) |
| `/motion-premium reels-azul` | Reels Vidro Azul | Reels 9:16 de pessoa falando: palavra atrás da cabeça, anel de vidro 3D, cartão final | A gravação; transcrição/SRT se tiver |
| `/motion-premium reels-verde` | Reels Neon Verde | Reels 9:16 de 6 cenas, número gigante, objetos 3D orbitando, grade no chão | A gravação |
| `/motion-premium documentario` | Documentário Câmera Contínua | 21:9, uma câmera sem cortes sobre um mundo (mapa/mesa/quadro), fotos reais como objetos | Locução, fotos reais, referências de estilo |
| `/motion-premium som` | Sound Design | Último passo: coloca e mixa os efeitos num vídeo pronto | O vídeo pronto + pasta de SFX |

Sem slug, ou com um nome aproximado ("o verde de reels"): mostre esta tabela em português e pergunte qual.

## Como executar

1. **Ler** `prompts/<slug>.md` inteiro. Ele é a especificação — não resumir, não reescrever, não trocar valores técnicos.
2. **Preencher os campos** (`[FILL IN]`, `[ ... ]`) com o que veio na mensagem. O app manda linhas `Rótulo: valor` em português; o mapa rótulo → campo está em `catalogo.json` do app Motion Premium (`campos`). Valor em português que vira texto na tela fica no idioma pedido em "Idioma do texto na tela" (padrão: português do Brasil).
3. **O que faltar**: se o prompt aceita `auto`/vazio, decidir e avisar; se é essencial (gravação do reels, locução do documentário, referências do lançamento 3D), pedir antes de começar. Uma rodada de perguntas, curta.
4. **Seguir a ordem do prompt**: análise → guia de estilo / tabela de batidas → quadros do storyboard → **PARAR e esperar o ok do usuário** → só então animar e renderizar. Nunca pular a parada.
5. **Falar com o usuário em português** (perguntas, storyboard comentado, status). Só o prompt é em inglês.
6. **Saída** na pasta do job dele (nunca no scratchpad), nome no padrão da casa. Conferir o MP4 por quadros antes de avisar que acabou.
7. No fim, oferecer o passo `som` se ele tiver pacote de efeitos.

## Regras da casa que valem por cima do prompt

- Marca/produto em tela de demonstração: nome fictício, a não ser que ele dê o produto real.
- Documentário para canal de YouTube comum: perguntar se é 21:9 (como no prompt) ou 16:9 3840x2160.
- Nada é publicado nem enviado sem o ok dele.

## App


Fonte: prompts de Zane Hoyer (documentos "Premium Animations Zane Hoyer" e "Continuous flowing claude prompt"; vídeos YouTube qgZsNSs5qX0 e e2Fykz51Nxg).
