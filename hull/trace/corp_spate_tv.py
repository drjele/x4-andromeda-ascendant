# usage: nt_venv/bin/python corp_spate_tv.py <tv dir with cam_*.npz> <out dir> <name=ship.npz> ...   (2026-12-29) aft hull only (CORP + CORP_etaj) outlined over the TV bottom / side / back views, 5x, with a metre grid
import sys, numpy as np
from PIL import Image, ImageDraw
from calibrare_tv import proj, tv, edge, VIEWS
from scipy.ndimage import binary_closing
W,O=sys.argv[1:3]; K=5; COL=[(60,230,255),(255,80,70),(255,220,40)]
BOX={"jos":(540,130,720,320),"lateral":(520,40,720,150),"spate":(300,90,510,300)}
GR={"jos":([[x,y,-20] for x in range(-300,301,50) for y in (-300,-820)],[[x,y,-20] for y in range(-300,-821,-50) for x in (-300,300)]),"lateral":([[0,y,z] for y in range(-300,-851,-50) for z in (-200,200)],[[0,y,z] for z in range(-200,201,50) for y in (-300,-850)]),"spate":([[x,-750,z] for x in range(-300,301,50) for z in (-200,200)],[[x,-750,z] for z in range(-200,201,50) for x in (-300,300)])}
S=[]
for a in sys.argv[3:]:
    n,f=a.split("="); d=np.load(f,allow_pickle=True)
    if "o" not in d.files: v=d["v"]; T=np.vstack([v[d["t"]],v[d["t"]]*[-1,1,1]]); T=T[(T[:,:,1].mean(1)<-640)&(abs(T[:,:,0]).max(1)<235)]
    else: nm=[str(q) for q in d["n"]]; T=d["v"][d["t"][np.isin(d["o"],[nm.index("nava_CORP"),nm.index("nava_CORP_etaj")])]]
    T=T[T[:,:,1].mean(1)<-640]; r=np.random.default_rng(1); A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); i=r.choice(len(T),900000,p=A/A.sum()); w=r.dirichlet([1,1,1],len(i)); S.append((n,(T[i]*w[:,:,None]).sum(1)))
for v,(x0,y0,x1,y1) in BOX.items():
    im,m=tv(v); wh=(m.shape[1],m.shape[0]); y1=min(y1,wh[1]); q=np.load(f"{W}/cam_{v}.npz")["q"]; I=Image.fromarray(np.clip((np.clip((im-8)*float(__import__("os").environ.get("AMP","1.6")),0,255)),0,255).astype(np.uint8)).crop((x0,y0,x1,y1)).resize(((x1-x0)*K,(y1-y0)*K),3); d=ImageDraw.Draw(I); to=lambda P:(proj(np.array(P,float),q,v,wh)+.5-[x0,y0])*K
    for G,ax in zip(GR[v],(0,1)):
        g=to(G).reshape(-1,2,2)
        for (a,b),p in zip(g,np.array(G)[::2]):
            c={"jos":(0,1),"lateral":(1,2),"spate":(0,2)}[v][ax]; val=int(p[c]); d.line([*a,*b],fill=(150,150,60) if val%100==0 else (75,75,45)); val%100==0 and d.text((min(max(a[0],2),I.size[0]-34),min(max(a[1],2),I.size[1]-12)),str(val),fill=(255,255,120))
    A=np.array(I)
    for (n,p),c in zip(S,COL):
        u=to(p).round().astype(int); k=(u>=0).all(1)&(u[:,0]<I.size[0])&(u[:,1]<I.size[1]); M=np.zeros(A.shape[:2],bool); M[u[k,1],u[k,0]]=True; M=binary_closing(np.pad(M,9),iterations=5)[9:-9,9:-9]; A[edge(M)]=c
    Image.fromarray(A).save(f"{O}/corp_{v}.png")
