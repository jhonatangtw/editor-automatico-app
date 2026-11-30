# Troca nome+icone do rotulo pelo do PNG real: rastreia o frasco (ECC afim), apaga a tinta errada e multiplica a certa.
# uso: python3 rotulo.py S081 S131 S133  -> _qc_r5/<id>_rotulo.mp4 (1080x1920)
import cv2, numpy as np, subprocess as sp, sys
PNG="../PRODUTO/01-Produto.png"
# pontos no PNG reduzido a 900 px de altura: meio-esq do nome, meio-dir do nome, topo do icone
A0=np.float32([[572,538],[867,538],[719,329]])
CX=(548,308,892,594)          # area do rotulo trocada (nome+icone+linha fina), acima da faixa azul
R={ # plano: (quadro ref, 1o quadro, [pontos de cada frasco])
"S081":(84,42,[[(543.3,578),(590.8,580.8),(569.2,543)]]),
"S131":(24,0,[[(192.5,622),(252.5,620),(219.7,576.7)]]),
"S133":(24,0,[[(410.7,1077.9),(454,1065.7),(425,1040)],[(470.4,1045.7),(513.9,1046.4),(491.4,1015.3)],[(535.4,1052.1),(579.3,1063.1),(562.1,1025.4)]]),
}
S=1.5
p=cv2.imread(PNG,-1); k=900/p.shape[0]; p=cv2.resize(p,(int(p.shape[1]*k),900),interpolation=cv2.INTER_AREA)
al=p[...,3:4]/255.; p=(p[...,:3]*al+255*(1-al)).astype(np.float32)
bg=cv2.GaussianBlur(cv2.morphologyEx(p,cv2.MORPH_CLOSE,np.ones((61,61))),(0,0),6)
ink=np.clip(p/bg,0,1); H,W=ink.shape[:2]
box=np.zeros((H,W),np.float32); x0,y0,x1,y1=CX; box[y0:y1,x0:x1]=1; box[y0:490,:610]=0; box[y0:490,830:]=0   # icone estreito, nome largo
ink[box==0]=1
larg=np.zeros((H,W),np.float32); larg[300:592,512:928]=1     # papel branco do rotulo: de onde sai o tom do fundo
fx=np.zeros((H,W),np.float32); fx[625:700,540:900]=1             # miolo da faixa azul
corpo=np.zeros((H,W),np.uint8); corpo[25:800,495:945]=255       # frasco inteiro p/ rastrear
corpo[500:600,540:900]=0                                         # menos o nome (muda de quadro p/ quadro)
def pele(f):
    f=cv2.GaussianBlur(f,(0,0),.8).astype(np.float32); return np.clip((f[...,2]-f[...,0]-38)/22,0,1)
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
    for b in bs:
        A=cv2.getAffineTransform(A0,np.float32(b))
        h3=lambda X: np.vstack([X,[0,0,1]]).astype(np.float64)
        def masc(X,i):      # frasco no quadro i (X = ref->i), sem a mao
            m=cv2.warpAffine(corpo,(h3(X)@h3(A))[:2],(w,h)); m[pele(fr[i])>.2]=0; return m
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
        if s=="S081": M[41]=M[42].copy(); M[41][:,2]+=(-8.3,14)   # 1o quadro usado no render: borrado demais p/ rastrear
        # suaviza so o tremor (parado); no movimento rapido usa o bruto
        ks=sorted(M); arr=np.stack([M[i] for i in ks])
        sm=np.stack([arr[max(0,j-1):j+2].mean(0) if 0<j<len(ks)-1 else arr[j] for j in range(len(ks))])
        for j,i in enumerate(ks):
            mv=np.hypot(*(arr[min(j+1,len(ks)-1),:,2]-arr[max(j-1,0),:,2]))/2
            X=sm[j] if mv<2.5 else arr[j]
            T=np.vstack([X,[0,0,1]])@np.vstack([A,[0,0,1]]); T=np.diag([S,S,1])@T
            T=T[:2]
            red=np.hypot(T[0,0],T[1,0]); sg=.42/red
            q=cv2.GaussianBlur(ink,(0,0),sg)
            I=cv2.warpAffine(q,T,(int(w*S),int(h*S)),flags=cv2.INTER_LINEAR,borderValue=(1,1,1))
            B=cv2.warpAffine(box,T,(int(w*S),int(h*S))); LG=cv2.warpAffine(larg,T,(int(w*S),int(h*S))); FX=cv2.warpAffine(fx,T,(int(w*S),int(h*S)))
            if mv>3:
                d=(arr[min(j+1,len(ks)-1),:,2]-arr[max(j-1,0),:,2])/2*S*.35; L=int(np.ceil(np.hypot(*d)))|1
                K=np.zeros((L+2,L+2),np.float32); cc_=(L+1)/2
                for t in np.linspace(-.5,.5,L*4): K[int(round(cc_+d[1]*t)),int(round(cc_+d[0]*t))]+=1
                I=cv2.filter2D(I,-1,K/K.sum())
            ys,xs=np.where(B>.5)
            if not len(ys): continue
            a0,a1,b0,b1=max(0,ys.min()-60),ys.max()+60,max(0,xs.min()-60),xs.max()+60
            sl=np.s_[a0:a1,b0:b1]; pt=out[i][sl]
            kk=int(190*red)|1; pf=pt.astype(np.float32)
            cl=cv2.morphologyEx(pt,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kk,kk))).astype(np.float32)
            dif=cv2.GaussianBlur((cl-pf).max(2),(0,0),.8)
            pl=cv2.dilate(pele(pt),np.ones((3,3)))
            # faixa azul (o que for ciano e ligado ao miolo dela) nao e tinta a apagar
            _,lb=cv2.connectedComponents(((pf[...,0]-pf[...,2])>22).astype(np.uint8)); ids=np.unique(lb[(FX[sl]>.5)&(lb>0)])
            fz=np.isin(lb,ids).astype(np.uint8); e_=max(9,int(70*red))|1          # fecha selo e textos dentro da faixa
            fz=cv2.copyMakeBorder(fz,e_,e_,e_,e_,cv2.BORDER_CONSTANT); fz=cv2.morphologyEx(fz,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(130*red)|1,int(130*red)|1)))[e_:-e_,e_:-e_]
            faixa=cv2.dilate(cv2.morphologyEx(fz,cv2.MORPH_OPEN,np.ones((7,11))),np.ones((7,3)))
            m=((dif>13)&(faixa==0)&(B[sl]>.5)&(pl<.5)).astype(np.uint8)
            m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))*(1-faixa)
            v=((LG[sl]>.9)&(m==0)&(faixa==0)&(cv2.dilate(pl,np.ones((7,7)))<.15)&(dif<40)).astype(np.float32)
            num=0;den=0
            for sg,p_ in ((5,1),(11,.05),(24,.003)):
                num=num+p_*cv2.GaussianBlur(pf*v[...,None],(0,0),sg); den=den+p_*cv2.GaussianBlur(v,(0,0),sg)
            fundo=num/np.maximum(den,1e-6)[...,None]
            mf=(cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)*(1-pl))[...,None]
            base=pf*(1-mf)+fundo*mf
            bb_=(cv2.GaussianBlur(cv2.dilate(B[sl],np.ones((3,3))),(0,0),1)*(1-cv2.GaussianBlur(pl,(0,0),.8)))[...,None]
            out[i][sl]=np.clip(base*(1-bb_+bb_*I[sl]),0,255).astype(np.uint8)
    pr=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{int(w*S)}x{int(h*S)}","-r","24","-i","-","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",f"_qc_r5/{s}_rotulo.mp4"],stdin=sp.PIPE)
    for f in out: pr.stdin.write(f.tobytes())
    pr.stdin.close(); pr.wait()
