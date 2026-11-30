#!/bin/bash
# bbkatana — cria a pasta de um vídeo novo no padrão: voz/, telas/, hyperframes/ (modelo + biblioteca + fontes + SFX), export/
# Uso: init.sh "<pasta do projeto>" "<Título>"
set -e
SK="$(cd "$(dirname "$0")/.." && pwd)"
P="$1"; T="${2:-Vídeo}"
[ -e "$P/hyperframes/index.html" ] && { echo "já existe $P/hyperframes/index.html — não sobrescrevo"; exit 1; }
mkdir -p "$P"/{voz/frases,voz/amostras,telas,export,hyperframes/assets/img,hyperframes/assets/sfx,hyperframes/fonts}
cp "$SK/template/katana.js" "$P/hyperframes/"
sed "s/{{TITULO}}/$T/" "$SK/template/index.html" > "$P/hyperframes/index.html"
cp "$SK"/assets/fonts/* "$P/hyperframes/fonts/"
[ -d "$SK/assets/sfx" ] && cp "$SK"/assets/sfx/* "$P/hyperframes/assets/sfx/"   # SFX: use os seus (ou o real-sfx)
echo '[]' > "$P/hyperframes/sfx_cues.json"
[ -e "$P/katana.json" ] || cat > "$P/katana.json" <<'EOF'
{
  "voz_id": "",
  "modelo": "eleven_v4",
  "idioma": "pt",
  "pronuncia": { "": "eitch and dâbliu" },
  "inicio": 1.5,
  "gap": 0.3,
  "gaps": {},
  "duracao": 0,
  "musica": "",
  "musica_offset": 0,
  "musica_vol": 0.42
}
EOF
[ -e "$P/voz/roteiro.txt" ] || printf '%s\n' "Uma frase por linha. Escreva normalmente; a pronúncia vem do katana.json." > "$P/voz/roteiro.txt"
echo "pronto: $P"
echo "próximo: escrever voz/roteiro.txt, pôr a marca em hyperframes/assets/img/marca_branca.png e as capturas em telas/ (+ cópia em hyperframes/assets/img/)"
