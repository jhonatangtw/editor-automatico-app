#!/usr/bin/env python3
# bbkatana — mixagem: voz + trilha (com ducking sob a voz) + SFX em cada transição -> hyperframes/assets/mix.wav a -14 LUFS.
# Uso: mix.py <projeto>
# Lê:  voz/VOZ.wav, katana.json ("duracao", "musica", "musica_offset", "musica_vol"), hyperframes/sfx_cues.json
# sfx_cues.json = lista de [tempo, arquivo_em_assets/sfx, volume] ou [tempo, arquivo, volume, inicio_no_arquivo, duracao]
# SFX da skill: whoosh_curto.wav, whoosh-short.mp3, fast_swish.wav, clique.wav, impacto.wav, impact-bass-1.mp3,
#               cartoon_pop.wav, riser.mp3, glitch_transition.wav  (whoosh nas transições, impact-bass na batida da marca,
#               clique em cada click(), pop quando pílula/chip aparece, riser antes de abertura/fechamento, glitch em corte seco)
import os, sys, json, re, subprocess

proj = os.path.abspath(sys.argv[1])
cfg = json.load(open(os.path.join(proj, "katana.json"), encoding="utf-8"))
H = os.path.join(proj, "hyperframes")
VOZ = os.path.join(proj, "voz", "VOZ.wav")
DUR = float(cfg["duracao"])
MUS = os.path.expanduser(cfg.get("musica", ""))
MUS_OFF = cfg.get("musica_offset", 0); MUS_VOL = cfg.get("musica_vol", 0.42)
C = json.load(open(os.path.join(H, "sfx_cues.json")))
X = lambda f: os.path.join(H, "assets", "sfx", f)

inp = ["-i", VOZ]
tem_musica = bool(MUS) and os.path.exists(MUS)
if tem_musica: inp += ["-ss", str(MUS_OFF), "-t", str(DUR), "-i", MUS]
base = 2 if tem_musica else 1
fl = []
for k, c in enumerate(C):
    t, f, v = c[0], c[1], c[2]
    if len(c) > 3: inp += ["-ss", str(c[3]), "-t", str(c[4])]
    inp += ["-i", X(f)]
    ms = int(t * 1000)
    fl.append(f"[{k + base}:a]aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={ms}|{ms}[x{k}]")
n = len(C)
if n: fl.append("".join(f"[x{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={DUR}[sfx]")
fl.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[voz][sc]")
partes = "[voz]"; m = 1
if tem_musica:
    fl.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={MUS_VOL},afade=t=in:d=0.3,afade=t=out:st={DUR - 2.6}:d=2.6[m0]")
    fl.append("[m0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=15:release=320:makeup=1[mus]")
    partes += "[mus]"; m += 1
else:
    fl.append("[sc]anullsink")
if n: partes += "[sfx]"; m += 1
fl.append(f"{partes}amix=inputs={m}:normalize=0:duration=longest,apad=whole_dur={DUR},atrim=0:{DUR}[mix]")
os.makedirs(os.path.join(H, "assets"), exist_ok=True)
pre = os.path.join(H, "assets", "mix_pre.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fl), "-map", "[mix]", "-ar", "48000", "-c:a", "pcm_s24le", pre], check=True)

# loudnorm em 2 passadas (linear) para -14 LUFS, pico -1.5 dBTP
r = subprocess.run(["ffmpeg", "-i", pre, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
j = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r).group(0))
af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
out = os.path.join(H, "assets", "mix.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pre, "-af", af + ",aresample=48000", "-c:a", "pcm_s16le", out], check=True)
os.remove(pre)
# ajuste fino: o modo linear fica abaixo do alvo quando o pico limita -> ganho + limitador
I = None
for _ in range(3):
    r = subprocess.run(["ffmpeg", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    if abs(I + 14) <= 0.2: break
    tmp = out.replace(".wav", "_tmp.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out, "-af", f"volume={-14 - I + 0.05:.2f}dB,alimiter=limit=0.84:attack=3:release=60:level=disabled,aresample=48000", "-c:a", "pcm_s16le", tmp], check=True)
    os.replace(tmp, out)
print("mix.wav pronto:", out, "| LUFS", I, "| cues", n, "| música", "sim" if tem_musica else "NÃO (caminho vazio/inexistente)")
