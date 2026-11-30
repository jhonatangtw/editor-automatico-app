#!/bin/bash
# bbkatana — conferência do MP4 antes de mostrar.
# Uso: qa.sh <video.mp4> [pasta_saida]          -> congelamento, LUFS/pico e lista de picos de variação entre quadros
#      qa.sh <video.mp4> <pasta_saida> t1 t2 …  -> também monta tiras de 8 quadros seguidos em volta de cada tempo
set -e
V="$1"; OUT="${2:-$(dirname "$V")/qa}"; shift; [ $# -gt 0 ] && shift
mkdir -p "$OUT"
echo "== duração"; ffprobe -v error -show_entries format=duration -of csv=p=0 "$V"
echo "== congelamento (freezedetect n=0.0005 d=0.25) — tem que dar 0 fora de respiro proposital"
FZ=$(ffmpeg -hide_banner -i "$V" -vf "freezedetect=n=0.0005:d=0.25" -map 0:v -f null - 2>&1 | grep -E "freeze_(start|duration)" | paste - - || true)
[ -n "$FZ" ] && echo "$FZ" || echo "  0 trechos"
echo "== áudio (alvo -14 LUFS, pico <= -1 dBTP)"
ffmpeg -hide_banner -i "$V" -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+(I:|Peak:)" | tail -2
echo "== picos de variação entre quadros (> 0,30). Os que NÃO são corte proposital = transição quebrada (pop, buraco, imagem dupla)"
ffmpeg -hide_banner -i "$V" -vf "select='gte(scene,0)',metadata=print:key=lavfi.scene_score:file=$OUT/scene.txt" -an -f null - >/dev/null 2>&1 || true
awk '/pts_time/{split($3,a,":"); t=a[2]} /scene_score/{split($1,b,"="); if (b[2]>0.30) printf "  %7.2f s  %.2f\n", t, b[2]}' "$OUT/scene.txt"
for t in "$@"; do
  s=$(python3 -c "print(max(0, $t - 4/30))")
  ffmpeg -v error -y -ss "$s" -i "$V" -frames:v 1 -vf "fps=30,scale=480:-1,tile=8x1" "$OUT/tira_${t}.jpg"
  echo "  tira: $OUT/tira_${t}.jpg"
done
