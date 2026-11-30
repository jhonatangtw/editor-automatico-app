#!/bin/bash
# queima.sh ENTRADA ASS SAIDA QUADROS : não sobrescreve; exige 4 GB livres
set -e
[ -e "$3" ] && { echo "já existe $3"; exit 1; }
[ $(df -k . | tail -1 | awk '{print $4}') -lt 4500000 ] && { echo "pouco disco"; exit 1; }
/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg -v error -n -i "$1" -vf "ass=$2:fontsdir=fontes" -map 0:v -map 0:a -c:v libx264 -preset medium -crf 17 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a copy -movflags +faststart "$3"
n=$(ffprobe -v error -select_streams v -show_entries stream=nb_frames -of csv=p=0 "$3")
echo "FIM $3 quadros $n esperado $4"; ls -la "$3"
