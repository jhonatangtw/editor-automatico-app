import json,os,glob,html
sb=json.load(open('storyboard.json'))
def img(s):
    if 'reuso' in s: return "../"+s['reuso']
    g=glob.glob(f"QUADROS/{s['id']}.*"); return g[0] if g else ""
def tc(x): return f"{int(x//60)}:{x%60:04.1f}"
cards=[]
for s in sb:
    i=img(s)
    pic=f'<img src="{html.escape(i)}" loading="lazy">' if i else '<div class="vazio">gerando…</div>'
    cards.append(f'''<article><div class="q">{pic}<span class="id">{s["id"]}</span></div>
<div class="t">{tc(s["t0"])}–{tc(s["t1"])} · {s["t1"]-s["t0"]:.1f}s</div>
<p class="l">{html.escape(s["letra"])}</p><p class="c">{html.escape(s["cena"])}</p><p class="cam">🎥 {html.escape(s.get("camera",""))}</p></article>''')
open('storyboard.html','w').write(f'''<!doctype html><meta charset="utf-8"><title>Storyboard Produto</title>
<style>:root{{--bg:#111;--card:#1c1c1c;--tx:#eee;--mut:#9a9a9a;--ac:#f2b544}}
body{{margin:0;background:var(--bg);color:var(--tx);font:14px/1.4 -apple-system,system-ui,sans-serif}}
header{{padding:20px 16px}}h1{{margin:0;font-size:22px}}header p{{color:var(--mut);margin:6px 0 0}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:14px;padding:0 16px 40px}}
article{{background:var(--card);border-radius:10px;overflow:hidden}}.q{{position:relative;aspect-ratio:9/16;background:#000}}
.q img{{width:100%;height:100%;object-fit:cover;display:block}}.vazio{{display:grid;place-items:center;height:100%;color:var(--mut)}}
.id{{position:absolute;top:6px;left:6px;background:#000a;padding:2px 6px;border-radius:4px;font-weight:600}}
.t{{color:var(--ac);font-weight:600;padding:8px 10px 0}}.l{{font-style:italic;margin:4px 10px}}.c{{margin:4px 10px;color:#ccc}}.cam{{margin:4px 10px 10px;color:var(--mut);font-size:12px}}</style>
<header><h1>Produto · "Musica1" · Storyboard v2</h1><p>{len(sb)} planos · 401,6 s · Pixar 3D 9:16 · um plano por verso da letra</p></header><main>{"".join(cards)}</main>''')
print("ok")
