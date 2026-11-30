# Regras do clipe musical Pixar 3D

Cada regra traz o caso real que a criou e como conferir. Os casos são da Carol ("Musica2"), salvo indicação. Leia antes do storyboard e de novo antes da entrega.

## A. Dinheiro e processo
| # | Regra | Caso / como conferir |
|---|---|---|
| A1 | Mostrar o custo e esperar o "ok" antes de cada gasto. Um "ok" vale só para aquele lote. | Refação de US$1,03 só rodou depois do "pode fazer". |
| A2 | Job que não terminou: `status`, nunca gerar de novo. | Recusa do Seedance não cobra; geração duplicada cobra. |
| A3 | Consertar de graça antes de pagar: CROP/INI/LIMPO, ida-e-volta, `limpa_texto.py`, `rotulo.py`. Pagar só o que sobrou. | S081, S131, S133 (rótulo) e S052, S090, S100 (texto) saíram sem custo. |
| A4 | Nunca imprimir o token do HWStudio nem salvá-lo em script. | Os scripts leem do `~/.claude.json`. |
| A5 | Mídia na pasta do job. Versão antiga vai para `_old/`, nunca se apaga nem sobrescreve. | `render.py` recusa nome existente. |
| A6 | Ver o disco antes de renderizar (um master de 9 min tem ~0,8 GB, mais os temporários). | `render.py` para com menos de 4 GB. Apagar versão velha só com ok do usuário. |
| A7 | Só dizer "corrigido" depois de ver no render, até o fim do plano. Erro próprio se conta ao usuário, com a causa. | S087 foi dado como corrigido na v3 e não estava. |

## B. Elenco
| # | Regra | Caso / como conferir |
|---|---|---|
| B1 | Ator real só define TIPO físico. Nome fora do prompt, foto fora de `image_urls`. | Walt: o usuário mandou um ator como referência; a ficha saiu "not a likeness of any real person". |
| B2 | Etnia e idade definidas antes da 1ª ficha e escritas em todo `CAST`. | Carol: todos brancos. Frank: afro-americanos. |
| B3 | Protagonista primeiro; aprovada, vira âncora de estilo das outras fichas. | Sem âncora o modelo deriva para fotorreal. |
| B4 | Parente parecido leva a ficha do outro como referência. | Jenny leva a ficha da Carol. |
| B5 | Todo rosto que aparece tem ficha. Homem ou figurante sem ficha gera "quem é esse?". | Pergunta real do usuário na revisão. |
| B6 | Flashback mantém o rosto e muda idade e cenário do jeito que a história diz. | Bebê de 10 meses na cadeirinha amarela (S106–S108). |

## C. História: quem está e com quem fala
| # | Regra | Caso / como conferir |
|---|---|---|
| C1 | `refs` lista todos os que estão em cena E quem é citado como presente. | S051 tinha só D+W (faltava a Carol, é ela quem narra); S052 sem Walt; S090 sem Walt. `confere_storyboard.py` avisa parte disso. |
| C2 | Fala dirigida a alguém: os dois no quadro e o olhar no alvo. Escrever no prompt "looking directly at X". | S108: a bebê diz "Gamma" e parecia chamar a mãe. |
| C3 | Se o médico ignora a Carol, ela aparece ignorada; se ele se vira para ela, o plano mostra a virada. | S051/S052 contra S090/S091. |
| C4 | Plano literal à letra: objeto, lugar, quantidade. | "Five of them" = cinco; "bottle from her handbag" = bolsa. |
| C5 | Antes de gerar, contar a história em 5 linhas ao usuário. Se ele perguntar "a história conta o quê?", o storyboard não está claro. | Pergunta real na revisão. |
| C6 | Todo prompt diz lugar, hora do dia e luz, mesmo em close. Plano da mesma cena leva um quadro certo dela como ÚLTIMA referência (`amb` no storyboard.json). | "It's Me, Dad": S029 sem lugar no prompt virou lago de dia no meio da sala à noite; 15 planos refeitos (US$0,99). |
| C7 | A referência de ambiente faz o modelo copiar também o enquadramento. Pedir ângulo e plano diferentes por extenso, ou variar com crop no render. | S050/S052/S053/S060/S064 saíram quase com o mesmo quadro. |

## D. Corpo e objetos
| # | Regra | Caso / como conferir |
|---|---|---|
| D1 | Contar braços e mãos de cada pessoa, no começo e no FIM do plano. | S097: perdeu o braço na dança. |
| D2 | Objeto mole solto (luva, pano) perto das mãos vira braço extra. Não pedir junto com "hands on her heart". | S108: a luva virou terceiro braço. |
| D3 | Grupo: "normal body proportions, heads about 1/5 of body height", sem lente grande-angular. | S100/S101 esticados. |
| D4 | Ação de objeto que abre, fecha ou sai de dentro de outro deforma. Pedir o estado final (livro já fechado no colo, frasco já na mão) e animar rosto e respiração. | S087 (fechar o livro) e S081 (frasco saindo da bolsa). |
| D5 | Dança e abraço: movimento pequeno, sem giro, braços visíveis no quadro inicial. | S097. |
| D6 | Acessório pendurado (óculos no cordão) duplica quando vai ao rosto. O quadro já nasce com ele no lugar final. | S002: óculos no rosto e no peito. |

## E. Produto, texto e gosto
| # | Regra | Caso / como conferir |
|---|---|---|
| E1 | Frasco PEQUENO, cerca de 10 cm, na mão, menos de 4% do quadro. PNG real sempre em `image_urls`. | Frasco gigante reprovado (T2 do Frank). |
| E2 | Rótulo conferido recortado em 3× em TODO plano com frasco. Nome ou ícone errado → `rotulo.py`. | S081 saiu "Reardine" com folha; S131 e S133 errados. Os três passaram na folha de contato. |
| E3 | `rotulo.py` lê o clipe ORIGINAL 720×1280; nunca rodar sobre clipe já corrigido. Guardar o original em `VIDEOS/_old/`. | O script recusa altura diferente de 1280. Conferir a borda da faixa azul e os dedos na frente. |
| E3b | Se o QUADRO já tem o rótulo certo, o caminho mais limpo é colar o rótulo do quadro 2K no clipe, movido pelo rastreio: `rotulo_quadro.py` (listas `SEMPELE` = sem dedo na frente, `DEDO` = com máscara de mão; editar `R` e as listas por job). Limite absoluto de cor para pele/faixa falha em luz quente ou fria: usar limite relativo. | Musical 3: S061, S062, S065, S085, S094, S096, S097. No S085/S097 a faixa repintada deixava resto do texto velho; a colagem com máscara de mão resolveu. |
| E4 | Nenhum texto além do rótulo: cartaz, diploma, prancheta, livro e geladeira em branco. | S052, S090, S100. Pedir "no posters, no certificates, blank book covers". |
| E5 | Sem sangue, sem gore. Arma nunca apontada à câmera ou a alguém sem avisar o copywriter. | Regra fixa. |
| E6 | Kit mostrado = oferta da letra. | S132 "buy two get third free" pede o kit de 3 (`03-`). |

## F. Vídeo e render
| # | Regra | Caso / como conferir |
|---|---|---|
| F1 | Seedance 2.0 Mini é o motor; Wan 3.0 só quando o Seedance recusa por "rosto de pessoa real". | S012, S022, S080 e S127 saíram no Wan. |
| F2 | Storyboard sem buraco: `t1` de um plano = `t0` do seguinte. | S011→S012 tinha 0,3 s de buraco: toda a imagem dali em diante ficou 9 quadros adiantada da v1 à v5. `confere_storyboard.py` e `render.py` barram. |
| F3 | Nº de quadros do render = duração esperada × 30. | v1–v5 tinham 16635, o certo era 16644. `render.py` imprime. |
| F4 | Refrão cortado a cada 3 batidas, punch-in alternado. Sem intro instrumental. | Aprovado pelo copywriter no Frank. |
| F5 | Clipe com defeito: primeiro INI+CROP; depois ida-e-volta; congelar só trecho curto. | S002 resolveu com INI+CROP; aparar o fim não bastava. |
| F6 | Desacelerar até ~0,66× e só em movimento pequeno; mais que isso faz blocos. | minterpolate reprovado. |
| F7 | Clipe trocado = conferir de novo o plano dentro do render, e os dois vizinhos. | `qc_render.py`. |

## G. Conferência
| # | Regra |
|---|---|
| G1 | Folha de contato serve para achar colagem e deriva. Não serve para rótulo, texto, braço e fim de plano. |
| G2 | `qc_render.py` gera 6 quadros por plano, do primeiro ao último. Abrir um por um nos planos com frasco, com grupo, com objeto na mão e nos refeitos. |
| G3 | Último quadro já é o plano seguinte? Então há dessincronia: parar e medir (F2/F3). Foi assim que o buraco apareceu. |
| G4 | Depois de refazer quadro, atualizar `storyboard.json` (refs, prompt) e rodar `montar_pagina.py`. Correção feita só no vídeo não aparece na página: dizer isso ao usuário. |
| G5 | Na entrega, listar o que ficou imperfeito (plano, tempo, custo de refazer) em vez de esconder. |
| G6 | Comparar cada plano lado a lado com os vizinhos da mesma cena: lugar, hora, luz, figurino e porta/janela. Rosto e mão certos não bastam. S029 passou na conferência e quem viu foi o usuário. |
| G7 | Refez um plano? Reconferir a cena inteira, inclusive os que ficaram de fora. S059 parecia certo e destoou depois que os vizinhos foram refeitos. |
| G8 | Rótulo em close: não repor o rótulo todo (deixa emenda e halo). Manter o gerado e acrescentar só o que falta do PNG. S061, `QUADROS/corrige_s061.py` do Musical 3. |
