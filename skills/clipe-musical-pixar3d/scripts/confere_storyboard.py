# Confere storyboard.json antes de gastar. Uso: python3 STORYBOARD/confere_storyboard.py
# Aponta: buraco/sobreposição de tempo, plano longo, pessoa citada fora das refs, frasco sem P, plano com muita gente, custo.
# É um filtro por palavra: aviso não é reprovação, e silêncio não é aprovação. Leia a letra de cada plano com gente.
import json,os,math,re
J=os.path.dirname(os.path.abspath(__file__)); sb=json.load(open(J+'/storyboard.json'))
# EDITE por job: código -> palavras que denunciam a pessoa no prompt/cena/letra (exemplo = Carol)
NOMES={"C":r"\bcarol\b|grandmother","W":r"\bwalt\b|husband|marido","J":r"\bjenny\b|\bdaughter|\bfilha","A":r"\bavery\b|granddaughter|toddler|beb[eê]|neta",
       "O":r"\bopal\b","D":r"dr\.? hale|neurologist|\bdoctor\b|m[eé]dico","B":r"book-club|clube"}
PROT="C"   # quem canta em 1ª pessoa
PROD=r"bottle|frasco|capsule|c[aá]psula"
n=0
def av(s,m):
    global n; n+=1; print(s['id'],f"{s['t0']:.1f}-{s['t1']:.1f}",m,"|",s['letra'][:70])
for a,b in zip(sb,sb[1:]):
    if abs(a['t1']-b['t0'])>.05: av(a,f"BURACO/SOBREPOSIÇÃO de {b['t0']-a['t1']:+.2f}s até {b['id']}")
for s in sb:
    refs=s.get('refs',[]); d=s['t1']-s['t0']
    if d>8.2: av(s,f"plano de {d:.1f}s (>8)")
    cena=s['cena']+" "+s['prompt']; falta=[c for c,r in NOMES.items() if c not in refs and re.search(r,cena,re.I)]
    if falta: av(s,f"citado na cena e fora das refs {refs}: {falta}")
    extra=[c for c,r in NOMES.items() if c not in refs and c not in falta and re.search(r,s['letra'],re.I)]
    if extra: av(s,f"citado só na LETRA: {extra} precisa aparecer?")
    if PROT not in refs and re.search(r"\b(me|my|i)\b",s['letra'],re.I) and set(refs)-{'P','P3'}: av(s,f"letra em 1ª pessoa sem {PROT} nas refs {refs}: ela está na cena?")
    if re.search(PROD,cena,re.I) and not {"P","P3"}&set(refs): av(s,"frasco na cena sem P/P3")
    if len([r for r in refs if r not in("P","P3")])>=3: av(s,f"{len(refs)} refs: confira rosto, braços e proporção ampliados")
q=len(sb)*.039; v=sum(max(4,math.ceil(s['t1']-s['t0']-1e-6)) for s in sb)
print(f"\n{n} avisos | {len(sb)} planos | quadros US${q:.2f} + vídeos {v}s US${v*.0756:.2f} = US${q+v*.0756:.2f} (+10% refação US${(q+v*.0756)*1.1:.2f})")
