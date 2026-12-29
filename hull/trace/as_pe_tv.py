# usage: nt_venv/bin/python as_pe_tv.py <out.png> name=nava.npz ...   (2026-12-29) leg AS + upper arm + aft hull outlined on the TV side and back views through the calibrated cameras, dark parts lifted
import sys, numpy as np
sys.path.insert(0,"/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/trace")
from PIL import Image, ImageDraw
import calibrare_tv as C
from scipy.ndimage import binary_closing
W="/home/adrian/Documents/Andromeda/2026-12-29-tv"; K=6; R=[]
for v,box in (("lateral",(420,0,650,120)),("spate",(280,10,540,200))):
    row=[]
    for a in ["serial="]+sys.argv[2:]:
        n,f=a.split("=",1); im,m=C.tv(v); wh=(m.shape[1],m.shape[0]); I=np.clip((np.asarray(im,float)-8)*3.2,0,255).astype(np.uint8); I=np.array(Image.fromarray(I).crop(box).resize(((box[2]-box[0])*K,(box[3]-box[1])*K),3))
        if f:
            d=np.load(f,allow_pickle=True); nm=[str(q) for q in d["n"]]; q=np.load(f"{W}/cam_{v}.npz")["q"]
            for G,c in ((("nava_CORP_etaj","nava_CORP"),(80,160,255)),(("nava_BS_D","nava_BS_S"),(90,220,90)),(("nava_AS_D","nava_AS_S"),(255,60,60))):
                T=d["v"][d["t"][np.isin(d["o"],[nm.index(g) for g in G])]]; r=np.random.default_rng(1); A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); i=r.choice(len(T),700000,p=A/A.sum()); w=r.dirichlet([1,1,1],len(i)); u=C.proj((T[i]*w[:,:,None]).sum(1),q,v,wh)+.5
                u=((u-[box[0],box[1]])*K).round().astype(int); k=(u>=0).all(1)&(u[:,0]<I.shape[1])&(u[:,1]<I.shape[0]); M=np.zeros(I.shape[:2],bool); M[u[k,1],u[k,0]]=1; M=binary_closing(np.pad(M,9),iterations=5)[9:-9,9:-9]; I[C.edge(M)]=c
        J=Image.fromarray(I); ImageDraw.Draw(J).text((6,6),v+" "+n,fill=(255,255,120)); row.append(np.array(J))
    R.append(Image.fromarray(np.hstack(row)))
w=max(r.size[0] for r in R); O=Image.new("RGB",(w,sum(r.size[1] for r in R))); y=0
for r in R: O.paste(r,(0,y)); y+=r.size[1]
O.save(sys.argv[1])
