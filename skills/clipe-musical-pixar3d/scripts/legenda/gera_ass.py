# legenda Apple (SF Bold, palavra entra desfocada->nítida subindo, ativa branca, já cantadas a 62%). python3 gera_ass.py NOME
import json,re,sys,os
from PIL import ImageFont
n=sys.argv[1]; D=json.load(open(n+"_palavras.json")); P=D["palavras"]
CFG=json.load(open(n+"_y.json")) if os.path.exists(n+"_y.json") else []   # [[t0,t1,y],...] sobe/desce a legenda
FS_EM=92; Y0=1400; W=1080; MAXC=19; MAXW=4; FIM=float(sys.argv[2]) if len(sys.argv)>2 else 1e9
# fonte: LEGENDA_FONTE (arquivo .ttf) e LEGENDA_FAMILIA (nome), senão a 1ª que existir
FONTE=os.environ.get("LEGENDA_FONTE") or next((x for x in ("fontes/LegendaSF-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf","/Library/Fonts/Arial Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf") if os.path.exists(x)),"fontes/LegendaSF-Bold.ttf")
FAM=os.environ.get("LEGENDA_FAMILIA") or ("Legenda SF" if "LegendaSF" in FONTE else "Arial")
f=ImageFont.truetype(FONTE,FS_EM)
from fontTools.ttLib import TTFont
t=TTFont(FONTE); FS=round(FS_EM*(t["OS/2"].usWinAscent+t["OS/2"].usWinDescent)/t["head"].unitsPerEm,1)
lim=lambda w:re.sub(r'["“”]',"",w)
FRACA=set("a an the my his her our your their this that to of in on at by for from with and or but i he she we they it its i'm i'd he'd was is are who what be as so if like when no not every one same me him them".split())
for p in P:p["t"]=lim(p["w"])
def custo(b,ult):
    c=" ".join(x["t"] for x in b); n_=len(b); d=b[-1]["e"]-b[0]["s"]; k=0
    if n_>1 and (len(c)>21 or n_>5): return 1e6
    if n_>4:k+=3
    if len(c)>MAXC:k+=2
    if n_==1: k+=1.5 if b[0]["t"][-1] in ",.?!" and d>.45 else 6
    if d<.42:k+=5
    if d>2.6:k+=2
    for i in range(n_-1):
        if b[i]["t"][-1] in ",.?!:;…" : k+=4 if len(b[i]["t"])>2 else 0
        if b[i+1]["s"]-b[i]["e"]>.6:k+=8
    fim=b[-1]["t"]
    if not ult:
        if fim[-1] in ",.?!:;…":k-=1
        elif re.sub(r"[^a-z']","",fim.lower()) in FRACA:k+=2.5
    return k+1.2
bl=[];i=0
while i<len(P):
    j=i
    while j<len(P) and P[j]["l"]==P[i]["l"]:j+=1
    L=P[i:j];m=len(L);best=[(0,[])]+[None]*m
    for q in range(1,m+1):
        for r in range(max(0,q-5),q):
            if best[r] is None:continue
            c=best[r][0]+custo(L[r:q],q==m)
            if best[q] is None or c<best[q][0]:best[q]=(c,best[r][1]+[L[r:q]])
    bl+=best[m][1];i=j
def T(x):
    x=max(0,round(x*100));return f"{x//360000}:{x//6000%60:02d}:{x//100%60:02d}.{x%100:02d}"
def ypos(x):
    for a,b,y in CFG:
        if a<=x<b:return y
    return Y0
ev=[]
for k,b in enumerate(bl):
    s0=b[0]["s"]; fim=b[-1]["e"]+.45
    if k+1<len(bl): fim=min(fim,bl[k+1][0]["s"]-.01) if bl[k+1][0]["s"]-b[-1]["e"]<1.2 else fim
    # pausa curta: segura o bloco até o próximo
    if k+1<len(bl) and bl[k+1][0]["s"]-b[-1]["e"]<.6: fim=bl[k+1][0]["s"]-.01
    fim=max(min(fim,FIM),s0+.2)
    for j,x in enumerate(b):
        x["v"]=x["t"]
    if len(b)>=1: b[-1]["v"]=b[-1]["t"] if b[-1]["t"].lower() in("a.m.","p.m.","mrs.","mr.","dr.") else re.sub(r"[,.:;]+$","",b[-1]["t"])
    tx=[x["v"] for x in b]
    full=" ".join(tx); larg=f.getlength(full); x0=(W-larg)/2; y=ypos(s0)
    for j,x in enumerate(b):
        pre=" ".join(tx[:j])+(" " if j else "")
        cx=x0+f.getlength(pre); c=cx+f.getlength(tx[j])/2
        s=x["s"]-.04; nx=b[j+1]["s"]-.04 if j+1<len(b) else None
        s=max(0,s)
        dur=lambda q:int((q-s)*1000)
        dim=f"\\t({dur(nx)},{dur(nx)+160},\\1a&H62&)" if nx else ""
        mv=f"\\an5\\move({c:.1f},{y+16},{c:.1f},{y},0,180)"
        ev.append(f"Dialogue: 0,{T(s)},{T(fim)},S,,0,0,0,,{{{mv}\\fad(160,70)}}{tx[j]}")
        ev.append(f"Dialogue: 1,{T(s)},{T(fim)},A,,0,0,0,,{{{mv}\\fad(140,70)\\blur10\\t(0,200,\\blur0.6){dim}}}{tx[j]}")
h=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: A,{FAM},{FS},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1
Style: S,{FAM},{FS},&HFF000000,&HFF000000,&H70000000,&HFF000000,-1,0,0,0,100,100,0,0,1,5,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
h=h+"\n".join(e.replace("S,,0,0,0,,{","S,,0,0,0,,{\\blur9") if ",S,," in e else e for e in ev)
open(n+".ass","w").write(h)
mx=max((f.getlength(" ".join(x["v"] for x in b)), " ".join(x["v"] for x in b)) for b in bl)
curto=[(round(b[0]["s"],2)," ".join(x["v"] for x in b)) for k,b in enumerate(bl[:-1]) if bl[k+1][0]["s"]-b[0]["s"]<.35]
print(n,len(bl),"blocos; mais largo",mx,"; rápidos <0,35s:",curto)
open(n+"_blocos.txt","w").write("\n".join(f'{b[0]["s"]:7.2f} {b[-1]["e"]:7.2f}  '+" ".join(x["v"] for x in b) for b in bl))
