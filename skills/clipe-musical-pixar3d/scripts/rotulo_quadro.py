# Troca nome+icone do rotulo pelo do PNG real: rastreia o frasco (ECC afim), apaga a tinta errada e multiplica a certa.
# uso: python3 rotulo.py S081 S131 S133  -> _qc_rot/<id>_rotulo.mp4 (1080x1920)
import cv2, numpy as np, subprocess as sp, sys
PNG="../PRODUTO/01-Produto.png"
# pontos no PNG reduzido a 900 px de altura: meio-esq do nome, meio-dir do nome, topo do icone
A0=np.float32([[572,538],[867,538],[719,329]])
CX=(548,308,892,594)          # area do rotulo trocada (nome+icone+linha fina), acima da faixa azul
R={
"S060":(0,0,[((364.4, 677.1), (391.3, 674.7), (376.1, 657.4))]),
"S061":(0,0,[((177.6, 730.8), (276.1, 730.8), (226.7, 663.2))]),
"S062":(0,0,[((473.4, 891.2), (549.9, 892.3), (510.9, 837.2))]),
"S064":(0,0,[((336.5, 661.3), (362.8, 663.1), (350.5, 644.0))]),
"S065":(0,0,[((542.1, 1079.2), (576.6, 1079.2), (559.8, 1058.5))]),
"S085":(0,0,[((496.3, 772.2), (571.0, 773.8), (535.5, 719.1))]),
"S087":(0,0,[((247.2, 849.9), (320.1, 849.4), (283.9, 798.4))]),
"S089":(0,0,[((455.5, 781.3), (510.5, 789.0), (487.3, 747.4))]),
"S094":(0,0,[((252.7, 919.4), (314.6, 918.2), (284.1, 879.4))]),
"S096":(0,0,[((342.8, 965.8), (392.6, 965.8), (367.2, 932.7)), ((285.1, 947.4), (334.9, 947.4), (308.9, 915.9)), ((403.2, 947.4), (453.1, 947.4), (429.2, 915.9))]),
"S097":(0,0,[((480.3, 695.8), (530.7, 695.8), (506.3, 661.6))]),
}
S=1.5
p=cv2.imread(PNG,-1); k=900/p.shape[0]; p=cv2.resize(p,(int(p.shape[1]*k),900),interpolation=cv2.INTER_AREA)
al=p[...,3:4]/255.; p=(p[...,:3]*al+255*(1-al)).astype(np.float32)
bg=cv2.GaussianBlur(cv2.morphologyEx(p,cv2.MORPH_CLOSE,np.ones((61,61))),(0,0),6)
ink=np.clip(p/bg,0,1); H,W=ink.shape[:2]
box=np.zeros((H,W),np.float32); x0,y0,x1,y1=CX; box[y0:y1,x0:x1]=1; box[y0:490,:610]=0; box[y0:490,830:]=0   # icone estreito, nome largo
ink[box==0]=1
apaga=box.copy(); apaga[498:622,530:912]=1; apaga[318:505,622:818]=1
larg=np.zeros((H,W),np.float32); larg[300:592,512:928]=1     # papel branco do rotulo: de onde sai o tom do fundo
fx=np.zeros((H,W),np.float32); fx[625:700,540:900]=1             # miolo da faixa azul
corpo=np.zeros((H,W),np.uint8); corpo[25:800,495:945]=255       # frasco inteiro p/ rastrear
corpo[500:600,540:900]=0                                         # menos o nome (muda de quadro p/ quadro)
def pele(f):
    f=cv2.GaussianBlur(f,(0,0),.8).astype(np.float32); return np.clip((f[...,2]-f[...,0]-38)/22,0,1)
# faixa azul: texto branco (alfa), tinta escura (razao) e selo do PNG
_e=lambda v:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(v,v))
fb=np.zeros((H,W),np.float32); fb[606:786,486:954]=1; cv2.ellipse(fb,(720,786),(234,40),0,0,180,1,-1)   # fundo curvo: inclui 30 CAPSULES
pb=p.copy(); pm=cv2.GaussianBlur(cv2.morphologyEx(cv2.morphologyEx(p[590:815],cv2.MORPH_OPEN,_e(27)),cv2.MORPH_CLOSE,_e(35)),(0,0),5)
ref=np.repeat(cv2.GaussianBlur(np.median(p[726:734],0)[None],(0,0),12),240,0)
selo=np.zeros((H,W),np.float32); cv2.ellipse(selo,(582,673),(50,54),0,0,360,1,-1); selo=cv2.GaussianBlur(selo,(0,0),.8)
dd=np.zeros((H,W),np.float32); dd[590:830]=p[590:830].mean(-1)-ref.mean(-1)
alfa=np.clip((dd-16)/70,0,1)*fb*(selo<.5); alfa[:606]=0
esc=np.clip((-dd-18)/55,0,1)*fb*(selo<.5); esc[:628]=0; esc[722:]=0; esc[:,:640]=0; esc[:,905:]=0
SEMPELE={"S061","S062","S065","S094","S096"}; SEMFAIXA={"S060","S064","S065","S096"}; DEDO={"S085","S097"}   # DEDO: cola do quadro com mascara de mao
def pele_(s,f): return np.zeros(f.shape[:2],np.float32) if s in SEMPELE else pele(f)
corpo2=np.zeros((H,W),np.uint8); corpo2[15:180,520:920]=255; corpo2[170:885,478:962]=255
for s in sys.argv[1:]:
    c=cv2.VideoCapture(f"VIDEOS/{s}.mp4"); fr=[]
    if int(c.get(4))!=1280: sys.exit(f"{s}: altura {int(c.get(4))}, não é o clipe original 720x1280 (já corrigido?). Nada feito.")
    while True:
        ok,f=c.read()
        if not ok: break
        fr.append(f)
    h,w=fr[0].shape[:2]; rf,f0,bs=R[s]; n=len(fr)
    G=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in fr]
    out=[cv2.resize(f,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC) for f in fr]
    TT={}
    for nb,b in enumerate(bs):
        A=cv2.getAffineTransform(A0,np.float32(b))
        h3=lambda X: np.vstack([X,[0,0,1]]).astype(np.float64)
        def masc(X,i):      # frasco no quadro i (X = ref->i), sem a mao
            m=cv2.warpAffine(corpo,(h3(X)@h3(A))[:2],(w,h)); m[pele_(s,fr[i])>.2]=0; return m
        def passo(k,i,X,q0):   # movimento do quadro k para o i dentro da mascara
            m=masc(X,k); ys,xs=np.where(m>0); best=(-1,None)
            if len(ys)<200: return best
            inis=[q0]
            pts=cv2.goodFeaturesToTrack(G[k],200,.005,2,mask=m)
            if pts is not None and len(pts)>=6:
                p1,st,_=cv2.calcOpticalFlowPyrLK(G[k],G[i],pts,None,winSize=(21,21),maxLevel=4)
                p0,st2,_=cv2.calcOpticalFlowPyrLK(G[i],G[k],p1,None,winSize=(21,21),maxLevel=4)
                ok=(np.linalg.norm(p0-pts,axis=2)[:,0]<.8)&(st[:,0]>0)
                if ok.sum()>=6:
                    q,_=cv2.estimateAffinePartial2D(pts[ok],p1[ok],ransacReprojThreshold=1.2)
                    if q is not None: inis.append(q.astype(np.float32))
            # recorte ampliado 2x: frasco pequeno precisa de pixel
            x0_,x1_,y0_,y1_=max(0,xs.min()-50),min(w,xs.max()+50),max(0,ys.min()-50),min(h,ys.max()+50)
            U=2; off=np.array([[U,0,-U*x0_],[0,U,-U*y0_],[0,0,1]],float); sz=((x1_-x0_)*U,(y1_-y0_)*U)
            ga=cv2.warpAffine(G[k],off[:2],sz,flags=cv2.INTER_CUBIC); ma=cv2.warpAffine(m,off[:2],sz,flags=cv2.INTER_NEAREST)
            gb=cv2.warpAffine(G[i],off[:2],sz,flags=cv2.INTER_CUBIC)
            for q in inis:
                z=(off@h3(q)@np.linalg.inv(off))[:2].astype(np.float32)
                try: r,z=cv2.findTransformECC(ga,gb,z,cv2.MOTION_AFFINE,(3,60,1e-5),ma,5)
                except cv2.error: continue
                z=(np.linalg.inv(off)@h3(z)@off)[:2]
                d=np.linalg.det(z[:,:2])
                if .8<d<1.25 and r>best[0]: best=(r,z)
            if best[0]<.6 and len(inis)>1: best=(.6,inis[1].astype(float))
            return best
        M={rf:np.eye(2,3)}; cc={rf:1}
        for seq in (range(rf+1,n),range(rf-1,f0-1,-1)):
            k=rf; X=np.eye(2,3); q=np.eye(2,3,dtype=np.float32)
            for i in seq:
                ant=i-1 if seq.step>0 else i+1
                r,z=passo(k,i,X,q)
                if r<.965 and k!=ant:
                    k=ant; X=M[ant]; r2,z2=passo(k,i,X,np.eye(2,3,dtype=np.float32))
                    if z2 is not None: r,z=r2,z2
                if z is None: print(s,"perdeu",i); break
                M[i]=(h3(z)@h3(X))[:2]; cc[i]=r; q=np.float32(z)
        print(s,"quadros",min(M),max(M),"cc min",round(min(cc.values()),3),[(i,round(x,2)) for i,x in cc.items() if x<.93][:30])
        # suaviza so o tremor (parado); no movimento rapido usa o bruto
        ks=sorted(M); arr=np.stack([M[i] for i in ks])
        sm=np.stack([arr[max(0,j-1):j+2].mean(0) if 0<j<len(ks)-1 else arr[j] for j in range(len(ks))])
        for j,i in enumerate(ks):
            mv=np.hypot(*(arr[min(j+1,len(ks)-1),:,2]-arr[max(j-1,0),:,2]))/2
            X=sm[j] if mv<2.5 else arr[j]
            T=np.vstack([X,[0,0,1]])@np.vstack([A,[0,0,1]]); T=np.diag([S,S,1])@T
            T=T[:2]; TT[nb,i]=T
            if s in SEMPELE|DEDO: continue
            red=np.hypot(T[0,0],T[1,0]); sg=sg0=.42/red
            q=cv2.GaussianBlur(ink,(0,0),sg)
            I=cv2.warpAffine(q,T,(int(w*S),int(h*S)),flags=cv2.INTER_LINEAR,borderValue=(1,1,1))
            B=cv2.warpAffine(box,T,(int(w*S),int(h*S))); LG=cv2.warpAffine(larg,T,(int(w*S),int(h*S))); FX=cv2.warpAffine(fx,T,(int(w*S),int(h*S)))
            if mv>3:
                d=(arr[min(j+1,len(ks)-1),:,2]-arr[max(j-1,0),:,2])/2*S*.15; L=int(np.ceil(np.hypot(*d)))|1
                K=np.zeros((L+2,L+2),np.float32); cc_=(L+1)/2
                for t in np.linspace(-.5,.5,L*4): K[int(round(cc_+d[1]*t)),int(round(cc_+d[0]*t))]+=1
                I=cv2.filter2D(I,-1,K/K.sum())
            ys,xs=np.where(B>.5)
            if not len(ys): continue
            a0,a1,b0,b1=max(0,ys.min()-60),ys.max()+60,max(0,xs.min()-60),xs.max()+60
            sl=np.s_[a0:a1,b0:b1]; pt=out[i][sl]
            kk=max(7,int(85*red))|1; pf=pt.astype(np.float32)
            cl=cv2.morphologyEx(pt,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kk,kk))).astype(np.float32)
            dif=cv2.GaussianBlur((cl-pf).max(2),(0,0),.8)
            pl=cv2.dilate(pele_(s,pt),np.ones((3,3)))
            az=cv2.GaussianBlur(pf[...,0]-pf[...,2],(0,0),.8); thr=(np.median(az[FX[sl]>.5])+np.median(az[(LG[sl]>.9)]))/2
            # faixa azul (o que for ciano e ligado ao miolo dela) nao e tinta a apagar
            _,lb=cv2.connectedComponents((az>thr).astype(np.uint8)); ids=np.unique(lb[(FX[sl]>.5)&(lb>0)])
            fz=np.isin(lb,ids).astype(np.uint8); e_=max(9,int(70*red))|1          # fecha selo e textos dentro da faixa
            fz=cv2.copyMakeBorder(fz,e_,e_,e_,e_,cv2.BORDER_CONSTANT); fz=cv2.morphologyEx(fz,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(130*red)|1,int(130*red)|1)))[e_:-e_,e_:-e_]
            faixa=cv2.dilate(cv2.morphologyEx(fz,cv2.MORPH_OPEN,np.ones((7,11))),np.ones((7,3)))
            oc=np.zeros(pl.shape,np.float32)
            if nb and (0,i) in TT: oc=cv2.dilate(cv2.warpAffine(corpo2,TT[0,i],(int(w*S),int(h*S)))[sl],np.ones((3,3)))/255.
            pl=np.maximum(pl,oc.astype(np.float32))
            BA=cv2.warpAffine(apaga,T,(int(w*S),int(h*S)))[sl]
            m=((dif>11)&(faixa==0)&(BA>.5)&(pl<.5)).astype(np.uint8)
            m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))*(1-faixa)
            v=((LG[sl]>.9)&(m==0)&(faixa==0)&(cv2.dilate(pl,np.ones((7,7)))<.15)&(dif<25)).astype(np.float32)
            num=0;den=0
            es=max(1,red/.3)
            for sg,p_ in ((5*es,1),(11*es,.05),(24*es,.003),(60*es,1e-4)):
                num=num+p_*cv2.GaussianBlur(pf*v[...,None],(0,0),sg); den=den+p_*cv2.GaussianBlur(v,(0,0),sg)
            fundo=num/np.maximum(den,1e-6)[...,None]
            mf=(cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)*(1-pl))[...,None]
            base=pf*(1-mf)+fundo*mf
            bb_=(cv2.GaussianBlur(cv2.dilate(B[sl],np.ones((3,3))),(0,0),1)*(1-cv2.GaussianBlur(pl,(0,0),.8)))[...,None]
            res=base*(1-bb_+bb_*I[sl])
            if s not in SEMFAIXA:
                wp=lambda a:cv2.warpAffine(cv2.GaussianBlur(a,(0,0),sg0),T,(int(w*S),int(h*S)))[sl]
                fm=(wp(fb)>.5)&(cv2.erode(fz,np.ones((5,5)))>0)&(pl<.3)
                if fm.sum()>200:
                    Lm=pf.mean(2); nor=(fz>0)&(pl<.15)&(az>thr)
                    med=cv2.GaussianBlur(Lm*nor,(0,0),20*es)/np.maximum(cv2.GaussianBlur(nor.astype(np.float32),(0,0),20*es),1e-4)
                    vb=(nor&(np.abs(Lm-med)<9)).astype(np.float32)
                    nu=0;de=0
                    for sgb,p_ in ((4*es,1),(9*es,.06),(22*es,.004),(60*es,1e-4)):
                        nu=nu+p_*cv2.GaussianBlur(pf*vb[...,None],(0,0),sgb); de=de+p_*cv2.GaussianBlur(vb,(0,0),sgb)
                    bz=nu/np.maximum(de,1e-7)[...,None]
                    mk=(cv2.GaussianBlur(fm.astype(np.float32),(0,0),1.2)*(1-pl))[...,None]
                    # papel branco da cena = tom do texto
                    br=np.median(pf[(v>0)],0) if (v>0).sum()>50 else np.float32([225,225,228])
                    luz=np.clip(br*.97,0,255); aw=wp(alfa)[...,None]*.95; ae=wp(esc)[...,None]*.85
                    g=(bz/np.float32([190,165,95])).mean(-1,keepdims=True).clip(.45,1.2)
                    novo=bz*(1-aw)+luz*aw; novo=novo*(1-ae)+bz*np.float32([.42,.48,.35])*ae
                    ase=wp(selo)[...,None]; cs=cv2.warpAffine(cv2.GaussianBlur(p,(0,0),sg0),T,(int(w*S),int(h*S)))[sl]
                    novo=novo*(1-ase)+np.clip(cs*g,0,255)*ase
                    res=res*(1-mk)+novo*mk
            out[i][sl]=np.clip(res,0,255).astype(np.uint8)
    if s in SEMPELE|DEDO:   # sem dedo no rotulo: cola o rotulo do QUADRO corrigido (2K), movido pelo rastreio
        st=cv2.imread(f"QUADROS/{s}.jpg"); OW,OH=int(w*S),int(h*S)
        ko=np.array([[OW/st.shape[1],0,0],[0,OH/st.shape[0],0],[0,0,1]],float)
        rot=np.zeros((H,W),np.float32); rot[296:792,494:946]=1
        if s in ("S061","S062","S094","S085","S097"): cv2.ellipse(rot,(720,792),(226,38),0,0,180,1,-1)   # fundo curvo: cobre a linha 30 CAPSULES
        if s=="S065": rot[:]=0; rot[300:792,522:912]=1
        for i in range(n):
            for nb in list(range(1,len(bs)))+[0]:
                if (nb,i) not in TT: continue
                Ti=h3(TT[nb,i]); T0=h3(TT[nb,0]); X=Ti@np.linalg.inv(T0)@ko
                q=np.hypot(X[0,0],X[1,0]); stb=cv2.GaussianBlur(st,(0,0),max(.3,.42/q)) if q<.9 else st
                I=cv2.warpAffine(stb,X[:2],(OW,OH),flags=cv2.INTER_LINEAR).astype(np.float32)
                red=np.hypot(Ti[0,0],Ti[1,0]); mk=cv2.warpAffine(rot,Ti[:2],(OW,OH))
                if nb:
                    cb=cv2.warpAffine(corpo2,TT[0,i],(OW,OH)); mk[cv2.dilate(cb,np.ones((5,5)))>0]=0
                if s in DEDO:
                    e_=np.ones((7,7)); pp=lambda z: cv2.morphologyEx((pele(z)>.35).astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)))
                    mk=np.where((cv2.dilate(pp(out[i]),e_)>0)|(cv2.dilate(pp(np.clip(I,0,255).astype(np.uint8)),e_)>0),0,mk)
                duro=(mk>.5).astype(np.float32); mk=cv2.erode(duro,np.ones((3,3))); mk=cv2.GaussianBlur(mk,(0,0),1.6)*duro
                f=out[i].astype(np.float32); sg=max(8,70*red)
                bl=lambda z: cv2.GaussianBlur(z*duro[...,None],(0,0),sg)/np.maximum(cv2.GaussianBlur(duro,(0,0),sg),1e-3)[...,None]
                g=np.clip(bl(f)/np.maximum(bl(I),1),.6,1.5); g=cv2.GaussianBlur(g,(0,0),3)
                out[i]=np.clip(f*(1-mk[...,None])+I*g*mk[...,None],0,255).astype(np.uint8)
    pr=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{int(w*S)}x{int(h*S)}","-r","24","-i","-","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",f"_qc_rot/{s}_rotulo.mp4"],stdin=sp.PIPE)
    for f in out: pr.stdin.write(f.tobytes())
    pr.stdin.close(); pr.wait()
