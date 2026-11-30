# folha.sh VIDEO ASS SAIDA fps t0 t1 cols
FF=/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg
n=$(python3 -c "import math;print(math.ceil(($6-$5)*$4/$7))")
s=$(python3 -c "print(max(0,$5-6))")
$FF -v error -y -ss $s -i "$1" -t $(python3 -c "print($6-$s)") -vf "setpts=PTS+$s/TB,ass=$2:fontsdir=fontes,trim=$5:$6,setpts=PTS-STARTPTS,fps=$4,scale=216:-1,tile=$7x$n" -frames:v 1 $3
