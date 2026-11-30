---
name: mapa-blackbelt
description: Cria mapas animados cinematográficos por código para vídeo (MapLibre GL + Natural Earth + relevo 3D + câmera flyTo/easeTo/pitch + rotas Turf.js) e entrega MP4 pronto para entrar no HyperFrames, Premiere ou After — campanha militar, frente de batalha que se move, rota de navio/avião/caravana, império crescendo, globo, círculo de alcance, seta de ataque, país destacado. Use quando o usuário pedir "mapa animado", "cria o mapa", "mapa da batalha", "rota no mapa", "mapa 3D", "zoom no mapa", "/mapa-blackbelt", e em todo episódio novo do Crônicas do Tempo que tiver cena de mapa. Não use para mapa interativo de site nem para gráfico de dados sem geografia.
---

# mapa-blackbelt

Motor local, gratuito, sem chave e sem login. Um `mapa.json` por cena → MP4 (H.264 bt709) determinístico, quadro a quadro.

`M=~/.claude/skills/mapa-blackbelt/scripts/mapa`

## Regras
1. **Só vale para vídeos novos.** Não refazer vídeo pronto, agendado ou publicado (pedido do usuário, 24/11/2026).
2. Um mapa por pasta, dentro do projeto do vídeo (ex.: `epNN/mapas/01-desembarque/`). Nunca no scratchpad.
3. **Fronteira do Natural Earth é a de hoje.** Em história, não usar país atual como se fosse da época: desenhar `poligono`/`quadros` com fonte conferida ou deixar `camadas.paises: false`. Não inventar linha de frente; na dúvida, seta larga e aproximada.
4. Evento ancorado na palavra da narração (`"@palavra"`), não em segundo chutado.
5. Olhar a folha de quadros **antes** de renderizar e ler os avisos (rótulo cortado ou sobreposto, relevo faltando).
6. `relevo` sem `--sim` só mostra a conta (blocos e MB). Baixar (`--sim`) é grátis, mas passar a conta ao usuário antes se passar de 100 MB: o disco vive cheio.
7. Crédito do relevo na descrição do vídeo: `referencias/creditos.md`.
8. Um render por vez.

## Fluxo
```bash
$M novo  "<pasta>" --modelo campanha   # ou globo | frente (9:16)
# editar <pasta>/mapa.json (chaves em referencias/config.md)
$M relevo "<pasta>"          # conta;  depois: --sim para baixar
$M quadros "<pasta>" --n 12  # folha em conferencia/folha.jpg — abrir e olhar
$M previa  "<pasta>"         # opcional: arrastar o tempo no navegador
$M render  "<pasta>" --saida mapa-01.mp4
```
Velocidade medida no Mac: ~0,26 s por quadro em 1080p (14 s a 30 fps ≈ 2 min). Trecho: `--de 3 --ate 6`. 4K: `--escala 2` (não medido).

## Direção (o que deixa cinematográfico)
- Câmera: abrir longe e de cima (pitch 0–20), chegar com `flyTo` de 3–5 s, terminar inclinado (pitch 45–60) com `deriva` leve. Nunca parar seco; no máximo um movimento grande por frase.
- Relevo só aparece de verdade com pitch ≥ 40 e montanha no quadro. `exagero` 1,3–2,2.
- Até 5 rótulos por quadro. Cidade `destaque` é só o assunto da frase.
- Ordem: lugar → quem domina (área) → movimento (rota/seta) → consequência (área nova, data).
- Cada mapa do vídeo com enquadramento e ideia próprios; não repetir o mesmo mapa.
- Terra girando: `projecao: "globo"`, zoom ≤ 3.

## Modelos e estilos
| Modelo | Para quê |
|---|---|
| `campanha` | 16:9, rota + seta + área + datas |
| `globo` | voo entre continentes com arcos |
| `frente` | 9:16, frente que se move ancorada na palavra |

Estilos: `cronicas` (escuro do canal), `atlas`, `papel` (pergaminho, antiguidade), `grafite` (moderno). Troca de cor: `cores{}`.

## Entrar no vídeo
- **HyperFrames:** `<video class="clip" src="mapas/01.mp4" data-start data-duration data-track-index muted playsinline>`; a duração do mapa é a da cena. Usar 30 fps igual ao projeto.
- **Premiere/After:** importar o MP4 da pasta do projeto. Texto editável: renderizar sem rótulos e pôr por cima.

## Armadilhas
- Em `areas[].frente`, todos os `quadros` precisam do mesmo número de vértices.
- `altura` (país em bloco 3D) encobre rotas e setas que passam por cima: usar só em cena sem rota ou fora da área.
- A rota segue os pontos dados (curva suave); não calcula estrada nem desvia de terra. Navio: pôr pontos no mar.
- Cidade ambígua ou antiga: usar `lonlat`, ou `pais` com o código de 3 letras. `lonlat` é sempre [longitude, latitude].
- Mudou a câmera? Rodar `relevo` de novo.
- Não testado: `fundoDoMar`, rota por `arquivo`, `--escala 2`.
- Chrome e ffmpeg precisam estar instalados; Node 24 em `/opt/homebrew/opt/node@24/bin`.
