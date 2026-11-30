# Render do clipe. EDITE o bloco CONFIG por job. Uso: python3 STORYBOARD/render.py vN (não sobrescreve versão existente).
# Sem intro, refrões cortados a cada 3 batidas com punch-in,
# planos aparados no trecho limpo (QC) com push-in lento, plano sem vídeo cai no quadro parado.
import json, os, subprocess as sp, numpy as np, sys
H = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(H)
V = H + "/VIDEOS/"; Q = H + "/QUADROS/"; T = H + "/_render_tmp"; os.makedirs(T, exist_ok=True)
VER = sys.argv[1] if len(sys.argv) > 1 else "v1"
FPS = 30; F = lambda s: int(round(s * FPS))
sb = json.load(open(H + "/storyboard.json"))
# ---- CONFIG (valores de exemplo = Carol) ----
NOME = "Produto_Musica2_9x16"; AUDIO = "/MEDIA/AUDIO/Musica2_musica.mp3"
PULA = {"S001"}                 # planos da intro instrumental cortada
OFF = 15.4                      # segundo em que a saída começa (tempo na saída = tempo do storyboard - OFF)
END = sb[-1]["t1"]
LIMPO = {}   # {"S025": 2.0}: usa só até 2.0 s do clipe, depois congela com push-in
INI = {}     # {"S002": 1.5}: pula o começo do clipe (s)
CROP = {}    # {"S002": (1.30, 1.38, .30)}: zoom ini, zoom fim, altura do corte (0 = topo)
# refrões (tempo do storyboard)
CH = [(124.4, 143.6), (199.3, 217.2), (372.0, 392.2), (459.0, 486.2), (550.4, 560.2)]
out = P + f"/EXPORT/{NOME}_{VER}.mp4"
if os.path.exists(out): sys.exit("já existe " + out)
import shutil
if shutil.disk_usage(P).free < 4e9: sys.exit("menos de 4 GB livres: avise o usuário antes de renderizar")
# buraco no storyboard adianta toda a imagem dali em diante (Carol v1–v5: 0,3 s). Conserta o storyboard, não o render.
for x, y in zip(sb, sb[1:]):
    if F(x["t1"]) != F(y["t0"]): sys.exit(f"buraco/sobreposição {x['id']} {x['t1']} -> {y['id']} {y['t0']}: feche antes de renderizar")
beats = np.load(H + "/beats.npy")
cuts = set()
for a, z in CH:
    bb = [x for x in beats if a <= x < z]; cuts |= {F(x) for x in bb[::3]}
inch = lambda fr: any(F(a) <= fr < F(z) for a, z in CH)

pcs = []   # [ini, fim, id, in_frame]
for s in sb:
    if s["id"] in PULA: continue
    pcs.append([F(s["t0"]), F(s["t1"]), s["id"], F(INI.get(s["id"], 0))])
sp2 = []
for s, e, i, a in pcs:
    pts = [s] + sorted(x for x in cuts if s < x < e) + [e]
    for x, y in zip(pts, pts[1:]): sp2.append([x, y, i, a + (x - s), s, e])

ZC = [(1.0, 1.07, .5), (1.28, 1.34, .35), (1.12, 1.05, .45), (1.22, 1.30, .40)]
def zoom(z0, z1, yf, D):
    return (f",scale=w='trunc(1080*({z0}+({z1}-{z0})*t/{D})/2)*2':h='trunc(1920*({z0}+({z1}-{z0})*t/{D})/2)*2'"
            f":eval=frame,crop=1080:1920:(iw-1080)/2:(ih-1920)*{yf}")
BASE = "fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
segs = []; n = 0; prev = None; faltando = []
for k, (s, e, sid, a, ps, pe) in enumerate(sp2):
    nfr = e - s; D = nfr / FPS; o = f"{T}/p{k:03d}.mp4"; segs.append(o)
    if inch(s):
        if sid != prev: n = 0
        z0, z1, yf = ZC[n % len(ZC)]; n += 1
    elif sid in CROP:
        L = (pe - ps) / FPS; ta, tb = (s - ps) / FPS, (e - ps) / FPS; c0, c1, yf = CROP[sid]
        z0, z1 = c0 + (c1 - c0) * ta / L, c0 + (c1 - c0) * tb / L
    elif sid in LIMPO or not os.path.exists(V + sid + ".mp4"):
        # push-in lento pela duração do PLANO inteiro, contínuo entre pedaços
        L = (pe - ps) / FPS; ta, tb = (s - ps) / FPS, (e - ps) / FPS
        z0, z1, yf = 1 + .08 * ta / L, 1 + .08 * tb / L, .45
    else:
        z0, z1, yf = 1, 1, .5
    prev = sid
    zf = zoom(z0, z1, yf, D) if (z0, z1) != (1, 1) else ""
    vid = V + sid + ".mp4"
    if os.path.exists(vid):
        lim = F(LIMPO[sid]) if sid in LIMPO else 10**9
        a2 = min(a, lim - 1) if sid in LIMPO else a
        cut = f",trim=end_frame={lim},setpts=PTS-STARTPTS" if sid in LIMPO else ""
        vf = f"{BASE}{cut},tpad=stop_mode=clone:stop=-1,trim=start_frame={a2}:end_frame={a2+nfr},setpts=PTS-STARTPTS{zf}"
        inp = ["-i", vid]
    else:
        faltando.append(sid)
        vf = f"{BASE},trim=end_frame={nfr},setpts=PTS-STARTPTS{zf}"
        inp = ["-loop", "1", "-framerate", "30", "-i", Q + sid + ".jpg"]
    sp.run(["ffmpeg", "-v", "error", "-y", *inp, "-vf", vf, "-frames:v", str(nfr), "-an", "-c:v", "libx264",
            "-crf", "16", "-preset", "fast", "-pix_fmt", "yuv420p", "-r", "30", o], check=True)
open(T + "/list.txt", "w").write("".join(f"file '{x}'\n" for x in segs))
sp.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", T + "/list.txt", "-ss", str(OFF),
        "-i", P + AUDIO, "-map", "0:v", "-map", "1:a", "-af", "afade=t=in:d=0.03",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-t", str(END - OFF), "-movflags", "+faststart", out], check=True)
print("FIM", out, len(segs), "peças; quadro parado:", sorted(set(faltando)))
nq = int(sp.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", out],
                capture_output=True, text=True).stdout.strip().strip(","))
print("quadros", nq, "esperado", F(END) - F(OFF), "OK" if abs(nq - F(END) + F(OFF)) <= 1 else "DIFERENTE: imagem fora da música")
