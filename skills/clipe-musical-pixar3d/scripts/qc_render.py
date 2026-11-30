# QC dentro do render: para cada plano, 6 quadros grandes do PRIMEIRO ao ÚLTIMO. Uso:
#   python3 STORYBOARD/qc_render.py EXPORT/x_v5.mp4 15.4 [S081 S087 ...]   (15.4 = OFF do render; sem ids = todos os planos)
# Saída: STORYBOARD/_qc_render/<id>.jpg. Abra UM POR UM; a folha de contato do filme todo não serve para rótulo, braço e texto.
import cv2,json,os,sys,numpy as np
J=os.path.dirname(os.path.abspath(__file__)); vid,off=sys.argv[1],float(sys.argv[2]); ids=set(sys.argv[3:])
D=J+"/_qc_render"; os.makedirs(D,exist_ok=True); c=cv2.VideoCapture(vid); fps=c.get(5); tot=int(c.get(7)); n=0
if not tot: sys.exit("não abriu "+vid)
for s in json.load(open(J+"/storyboard.json")):
    if ids and s['id'] not in ids: continue
    a,b=round((s['t0']-off)*fps)+1,min(round((s['t1']-off)*fps)-2,tot-1)
    if b<=0: continue
    ims=[]
    for f in np.linspace(max(a,0),b,6).astype(int):
        c.set(1,int(f)); ok,im=c.read()
        if ok: ims.append(cv2.resize(im,(540,960),interpolation=cv2.INTER_AREA))
    if len(ims)<6: print(s['id'],"só",len(ims),"quadros"); continue
    cv2.imwrite(f"{D}/{s['id']}.jpg",np.vstack([np.hstack(ims[:3]),np.hstack(ims[3:])]),[1,90]); n+=1
print(n,"planos em",D)
