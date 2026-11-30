#!/usr/bin/env python3
# bbkatana — gera a locução frase a frase no ElevenLabs, com tempo por caractere.
# Uso:
#   gerar_voz.py <projeto>                 -> todas as frases de voz/roteiro.txt
#   gerar_voz.py <projeto> 1 2 7           -> só essas frases (refazer)
#   gerar_voz.py <projeto> --amostra nome "texto"   -> voz/amostras/nome.mp3 (+ .json)
# Config em <projeto>/katana.json (voz_id, modelo, idioma, pronuncia).
# A chave vem do ambiente: rode com  defina ELEVENLABS_API_KEY (a chave da aba Contas do Editor Automático)  — NUNCA imprima a chave.
import os, sys, json, base64, urllib.request

proj = os.path.abspath(sys.argv[1])
cfg = json.load(open(os.path.join(proj, "katana.json"), encoding="utf-8"))
VOZ = cfg.get("voz_id") or sys.exit("Ponha o id da sua voz do ElevenLabs em katana.json (voz_id).")
MODELO = cfg.get("modelo", "eleven_v4")
IDIOMA = cfg.get("idioma", "pt")
PRON = cfg.get("pronuncia", {})          # {"": "eitch and dâbliu"} — escrito -> falado
chave = os.environ.get("ELEVENLABS_API_KEY")
if not chave:
    sys.exit("ELEVENLABS_API_KEY ausente: rode  defina ELEVENLABS_API_KEY (a chave da aba Contas do Editor Automático)")

frases = [l.strip() for l in open(os.path.join(proj, "voz", "roteiro.txt"), encoding="utf-8") if l.strip()]
def falado(t):
    for k, v in PRON.items(): t = t.replace(k, v)
    return t
tts = [falado(f) for f in frases]

def gerar(texto, destino, prev=None, nxt=None):
    corpo = {"text": texto, "model_id": MODELO, "language_code": IDIOMA}
    if prev: corpo["previous_text"] = prev
    if nxt: corpo["next_text"] = nxt
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{VOZ}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(corpo).encode(), headers={"xi-api-key": chave, "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=180))
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    open(destino + ".mp3", "wb").write(base64.b64decode(r["audio_base64"]))
    json.dump({"texto": texto, "alinhamento": r.get("alignment") or r.get("normalized_alignment")},
              open(destino + ".json", "w"), ensure_ascii=False)
    print(os.path.basename(destino), "ok", len(texto), "caracteres")

if len(sys.argv) > 2 and sys.argv[2] == "--amostra":
    gerar(falado(sys.argv[4]), os.path.join(proj, "voz", "amostras", sys.argv[3]))
else:
    alvo = [int(x) for x in sys.argv[2:]] or list(range(1, len(tts) + 1))
    for i in alvo:
        gerar(tts[i - 1], os.path.join(proj, "voz", "frases", f"frase{i:02d}"),
              tts[i - 2] if i > 1 else None, tts[i] if i < len(tts) else None)
    print("total", sum(len(tts[i - 1]) for i in alvo), "caracteres")
