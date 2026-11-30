# letra verdadeira -> tempo por palavra do Whisper. Uso: python3 alinha.py frank|carol|dad  -> NOME_palavras.json + relatório do que não casou
import json,re,sys,difflib,os
n=sys.argv[1]
L=[l.strip() for l in open(f"letra_{n}.txt") if l.strip() and not l.startswith("[")]
N={"38":"thirty eight","91":"ninety one","412":"four twelve","14":"fourteen","12":"twelve","20":"twenty","33":"thirty three","90":"ninety","1":"one","2":"two","3":"three","65":"sixty five","68":"sixty eight","71":"seventy one","81":"eighty one","79":"seventy nine","1994":"nineteen ninety four","47":"forty seven"}
nz=lambda w:re.sub(r"[^a-z0-9]","",w.lower().replace("’","'"))
W=[]
for s in json.load(open(n+".json"))["segments"]:
    for w in s["words"]:
        for p in re.split(r"[\s\-]+",w["word"].strip()):
            if nz(p):W.append([nz(p),w["start"],w["end"],p])
T=[]  # palavra,linha
for i,l in enumerate(L):
    for p in l.replace("...","… ").split():
        if nz(p):T.append([p,i])
# subtokens (hífen) para casar
A=[];
for k,(p,i) in enumerate(T):
    for q in re.split(r"[\-—]",p):
        z=nz(q)
        for r in (N.get(z,z)).split(): A.append((r,k))
B=[]
for k,w in enumerate(W):
    for r in N.get(w[0],w[0]).split(): B.append((r,k))
sm=difflib.SequenceMatcher(None,[a[0] for a in A],[b[0] for b in B],autojunk=False)
st={};en={};rel=[]
def put(k,a,b):
    st[k]=min(st.get(k,a),a); en[k]=max(en.get(k,b),b)
for op,a0,a1,b0,b1 in sm.get_opcodes():
    if op=="equal":
        for x,y in zip(range(a0,a1),range(b0,b1)):
            w=W[B[y][1]];put(A[x][1],w[1],w[2])
    else:
        rel.append((op," ".join(a[0] for a in A[a0:a1])," ".join(b[0] for b in B[b0:b1]),round(W[B[b0][1]][1],2) if b0<len(B) else -1))
        if op=="replace":
            t0=W[B[b0][1]][1];t1=W[B[b1-1][1]][2];c=a1-a0
            if c==b1-b0:
                for x,y in zip(range(a0,a1),range(b0,b1)):
                    w=W[B[y][1]];put(A[x][1],w[1],w[2])
            else:
                for j,x in enumerate(range(a0,a1)):put(A[x][1],t0+(t1-t0)*j/c,t0+(t1-t0)*(j+1)/c)
# buracos: interpola entre vizinhos
k=0;sem=[]
while k<len(T):
    if k in st:k+=1;continue
    j=k
    while j<len(T) and j not in st:j+=1
    a=en[k-1] if k else 0; b=st[j] if j<len(T) else a+.4*(j-k)
    if b-a<.13*(j-k) and j in en and en[j]-st[j]>.4:   # palavra vizinha engoliu as que faltam: divide o tempo dela
        b=a+(en[j]-a)*(j-k)/(j-k+1); st[j]=b
    d=min((b-a)/(j-k),.45) if b>a else .12
    for m in range(k,j): st[m]=a+d*(m-k);en[m]=st[m]+d
    sem.append((round(a,2),round(b,2)," ".join(T[m][0] for m in range(k,j))));k=j
out=[]
for k,(p,i) in enumerate(T):
    s=st[k]
    if out and s<out[-1]["s"]+.05:s=out[-1]["s"]+.05
    out.append(dict(w=p,l=i,s=round(s,3),e=round(max(en[k],s+.08),3)))
json.dump(dict(linhas=L,palavras=out),open(n+"_palavras.json","w"),ensure_ascii=False,indent=0)
print(n,len(T),"palavras; whisper",len(W))
for r in rel:print(r)
print("SEM TEMPO:");[print(" ",s) for s in sem]
