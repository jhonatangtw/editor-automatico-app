#!/usr/bin/env python3
# bbkatana — junta as frases numa trilha só (voz/VOZ.wav) e gera voz/palavras.json com o tempo GLOBAL de cada palavra.
# Uso: montar_voz.py <projeto>
# katana.json: "inicio" (s antes da 1ª frase, padrão 1.5 — deixa a abertura da marca), "gap" (respiro padrão 0.3),
#              "gaps": {"8": 0.55} (respiro antes da frase n), "pronuncia" (o falado volta a ser o escrito no palavras.json).
import os, sys, json, subprocess, unicodedata

proj = os.path.abspath(sys.argv[1])
cfg = json.load(open(os.path.join(proj, "katana.json"), encoding="utf-8"))
INICIO = cfg.get("inicio", 1.5); GAP = cfg.get("gap", 0.3); GAPS = {int(k): v for k, v in cfg.get("gaps", {}).items()}
PRON = cfg.get("pronuncia", {})
pasta = os.path.join(proj, "voz", "frases")
n = len([l for l in open(os.path.join(proj, "voz", "roteiro.txt"), encoding="utf-8") if l.strip()])

def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())
def norm(s): return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn" and c.isalnum())

t = INICIO; frases = []; palavras = []
for i in range(1, n + 1):
    if i > 1: t += GAPS.get(i, GAP)
    mp3 = os.path.join(pasta, f"frase{i:02d}.mp3"); d = dur(mp3)
    al = json.load(open(os.path.join(pasta, f"frase{i:02d}.json"), encoding="utf-8"))
    a = al["alinhamento"]; ch, st, en = a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]
    w = ""; ws = pe = 0
    for c, s, e in zip(ch, st, en):
        if c.isspace():
            if w: palavras.append({"f": i, "w": w, "s": round(t + ws, 3), "e": round(t + pe, 3)}); w = ""
            continue
        if not w: ws = s
        w += c; pe = e
    if w: palavras.append({"f": i, "w": w, "s": round(t + ws, 3), "e": round(t + pe, 3)})
    frases.append({"n": i, "inicio": round(t, 3), "fim": round(t + d, 3), "mp3": mp3, "texto": al["texto"]})
    t += d
total = t

# pronúncia -> escrita: "eitch and dâbliu" (3 palavras faladas) volta a ser uma palavra "" no lettering
for escrito, fal in PRON.items():
    alvo = [norm(x) for x in fal.split()]; k = len(alvo); m = []; j = 0
    while j < len(palavras):
        bloco = palavras[j:j + k]
        if len(bloco) == k and [norm(p["w"]) for p in bloco[:-1]] == alvo[:-1] and norm(bloco[-1]["w"]).startswith(alvo[-1]):
            ultimo = bloco[-1]["w"]; suf = "".join(c for c in ultimo if not c.isalnum() and c not in "âêôáéíóúãõç")
            m.append({"f": bloco[0]["f"], "w": escrito + suf, "s": bloco[0]["s"], "e": bloco[-1]["e"]}); j += k
        else:
            m.append(palavras[j]); j += 1
    palavras = m
    for fr in frases:
        fr["texto"] = fr["texto"].replace(fal, escrito).replace(fal[:1].upper() + fal[1:], escrito)

json.dump({"frases": [{k: v for k, v in f.items() if k != "mp3"} for f in frases], "palavras": palavras, "fim_voz": round(total, 3)},
          open(os.path.join(proj, "voz", "palavras.json"), "w"), ensure_ascii=False, indent=1)

inputs = []; filt = []
for k, fr in enumerate(frases):
    inputs += ["-i", fr["mp3"]]
    ms = int(fr["inicio"] * 1000)
    filt.append(f"[{k}:a]aresample=48000,adelay={ms}|{ms}[a{k}]")
filt.append("".join(f"[a{k}]" for k in range(len(frases))) + f"amix=inputs={len(frases)}:normalize=0,apad=whole_dur={total + 3}[out]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[out]", "-ac", "2", "-ar", "48000",
                os.path.join(proj, "voz", "VOZ.wav")], check=True)
for fr in frases: print(f'{fr["n"]:2d}  {fr["inicio"]:7.3f} -> {fr["fim"]:7.3f}  {fr["texto"][:70]}')
print("fim da voz", round(total, 3), "s  | duração sugerida do vídeo:", round(total + 1.6, 1), "s")
