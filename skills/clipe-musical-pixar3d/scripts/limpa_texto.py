# Apaga texto de cartaz/livro/papel: rastreia a regiao (LK + afim) e troca a letra pela cor do fundo, com borda suave.
import cv2, numpy as np, subprocess as sp, sys, os, time
R={ # plano: [(roi_rastreio, poligono_texto(quadro 0), modo, kernel)]
"S052":[((185,145,335,400),[(214,164),(326,186),(326,208),(214,186)],"claro",17),
        ((185,145,560,300),[(434,192),(522,180),(522,284),(434,292)],"claro",19),
        ((300,930,540,1010),[(312,968),(436,981),(434,993),(312,981)],"claro",13)],
"S090":[((175,255,285,420),[(196,278),(276,288),(276,306),(196,298)],"claro",15),
        ((315,255,420,420),[(330,284),(402,274),(402,296),(330,306)],"claro",15)],
"S100":[((440,1055,630,1160),[(484,1094),(534,1066),(542,1074),(494,1106)],"escuro",15)],
}
for s in sys.argv[1:]:
    src=f"VIDEOS/{s}.mp4"; tmp=f"_qc_r5/{s}_limpo.mp4"
    c=cv2.VideoCapture(src); fr=[]
    while True:
        ok,f=c.read()
        if not ok: break
        fr.append(f)
    G=[cv2.cvtColor(f,cv2.COLOR_BGR2GRAY) for f in fr]; h,w=G[0].shape
    for (x0,y0,x1,y1),poly,modo,k in R[s]:
        M=np.eye(3); roi=np.float32([[x0,y0],[x1,y0],[x1,y1],[x0,y1]])
        for i in range(len(fr)):
            if i:
                q=cv2.transform(roi[None],M[:2])[0]
                m=np.zeros((h,w),np.uint8); cv2.fillConvexPoly(m,q.astype(np.int32),255)
                p=cv2.goodFeaturesToTrack(G[i-1],150,.005,4,mask=m)
                n,st,_=cv2.calcOpticalFlowPyrLK(G[i-1],G[i],p,None,winSize=(21,21))
                b,st2,_=cv2.calcOpticalFlowPyrLK(G[i],G[i-1],n,None,winSize=(21,21))
                ok=(st.ravel()==1)&(np.abs(b-p).reshape(-1,2).max(1)<.7)
                A,_=cv2.estimateAffinePartial2D(p[ok],n[ok],ransacReprojThreshold=1.0)
                if A is not None: M=np.vstack([A,[0,0,1]])@M
            t=cv2.transform(np.float32(poly)[None],M[:2])[0]
            m=np.zeros((h,w),np.float32); cv2.fillConvexPoly(m,t.astype(np.int32),1.)
            m=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),1.6)[...,None]
            a,b_=np.maximum(0,t.min(0).astype(int)-50),t.max(0).astype(int)+50
            sl=np.s_[a[1]:b_[1],a[0]:b_[0]]; pt=fr[i][sl]
            # fundo: percentil local de cada canal (letra some, sombra do papel fica)
            K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
            f=cv2.morphologyEx(pt,cv2.MORPH_CLOSE if modo=="claro" else cv2.MORPH_OPEN,K)
            f=cv2.GaussianBlur(f,(0,0),2)
            fr[i][sl]=(f*m[sl]+pt*(1-m[sl])).astype(np.uint8)
        print(s,"deslocou",np.round(M[:2,2],1),"esc",round(float(np.hypot(M[0,0],M[1,0])),3))
    pr=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{w}x{h}","-r","24","-i","-","-c:v","libx264","-crf","12","-pix_fmt","yuv420p",tmp],stdin=sp.PIPE)
    for f in fr: pr.stdin.write(f.tobytes())
    pr.stdin.close(); pr.wait()
