# mapa.json — chaves

Tempo: segundos ou `"@palavra"`, `"@palavra#2"` (2ª vez), `"@palavra+0.3"`. Cores em hex. Lugares: nome da cidade ou `[lon,lat]`. Exemplos completos em `../modelo/*.json`.

| Chave | Valores |
|---|---|
| `duracao, fps, largura, altura` | 1920×1080 ou 1080×1920 |
| `estilo` | cronicas, atlas, papel, grafite |
| `cores` | troca cores do estilo |
| `projecao` | mercator, globo |
| `relevo` | `exagero, zoomMax, ligado, sombra` |
| `camadas` | `paises, rios, lagos, costa` (true/false) |
| `fundoDoMar` | relevo do fundo do mar |
| `palavras`, `inicioFala` | JSON `[["palavra",t0,t1],…]` ou objeto com `caps[].w` (o `EP` de `epNN/assets/episodio.js`, salvo como JSON puro) |
| `camera[]` | `t, centro, zoom, pitch, bearing, modo (flyTo/easeTo/corte), dur, ease (linear/suave/saida/quint), deriva{lon,lat,zoom,pitch,bearing por s}` |
| `areas[]` | `paises:[ADM0_A3]` ou `poligono` ou `arquivo` ou `quadros[{t,poligono}]`; `cor, opacidade, altura, pulsa, reto, entra, sai, frente{vertices:[a,b],cor,espessura}` |
| `frentes[]` | linha que se move: `quadros[{t,pontos}], cor, espessura, entra` |
| `rotas[]` | `pontos` ou `arquivo`; `tipo:"arco", reto, cor, espessura, tracejada, previa, icone (ponto/seta/navio/aviao/tanque/trem/camelo/false), tamanho, km, fica, entra, dur, sai` |
| `setas[]` | seta de ataque: `pontos, largura (km), cor, entra, dur, sai` |
| `circulos[]` | alcance: `nome/lonlat, km, cor, entra, dur` |
| `cidades[]` | `nome/lonlat, busca, pais, rotulo, sub, lado (direita/esquerda/cima/baixo), destaque, cor, entra, sai` |
| `rotulos[]` | texto solto: `texto, lonlat, tamanho, cor, giro, entra, sai` |
| `pulsos[]` | `nome/lonlat, cor, entra, sai` |
| `datas[]` | `t, texto` (canto da tela) |
