# outline of our ship (orthographic) over Jason T's sheet (top, side) and Dunkelbier's top/side; scaled on the ship's length only
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_erosion
Z="/home/adrian/Documents/Andromeda/references/zip2_2026-12-29/"; D="/home/adrian/Documents/Andromeda/2026-12-28-v351-ref/"
def pts(f):
    d=np.load(f,allow_pickle=True); n=[str(q) for q in d["n"]]; k=np.isin(d["o"],[i for i,q in enumerate(n) if q.startswith("nava_") and "dec" not in q]); T=d["v"][d["t"][k]]; r=np.random.default_rng(0); A=np.linalg.norm(np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]),axis=1); i=r.choice(len(T),3000000,p=A/A.sum()); w=r.dirichlet([1,1,1],len(i)); return (T[i]*w[:,:,None]).sum(1)
P=pts(D+"nava_v354.npz"); y0,y1=-1373,1419
J=Image.open(Z+"01_Planse/Unusualsuspex_JasonT_ortho.jpg").convert("RGB"); B="05_SciFi_Forum/Blueprints_Dunkelbier/"
def fit(im,x0,x1,cy,flip,kind,out,K=1):
    A=np.array(im).copy(); s=(x1-x0)/(y1-y0); u=x0+(y1-P[:,1])*s if not flip else x0+(P[:,1]-y0)*s; w=P[:,0] if kind=="sus" else P[:,2]; zc=(w.max()+w.min())/2; v=cy-(w-zc)*s; M=np.zeros(A.shape[:2],bool); a,b=u.round().astype(int),v.round().astype(int); k=(a>=0)&(b>=0)&(a<M.shape[1])&(b<M.shape[0]); M[b[k],a[k]]=1; M=binary_closing(np.pad(M,9),iterations=3)[9:-9,9:-9]; E=M&~binary_erosion(M,iterations=max(1,int(K))); A[E]=(255,60,60); print(out,"m/px",round(1/s,2),"inaltimea noastra px",round((w.max()-w.min())*s)); return A
a=fit(J,216,2041,596,False,"sus","jason sus",3); b=fit(J,215,2041,1456,False,"lateral","jason lateral",3)
def bmp(n,rot):
    im=Image.open(Z+B+n).convert("RGB"); im=im.rotate(rot,expand=True) if rot else im; m=np.array(im).max(2)>100; xs=np.where(m.any(0))[0]; ys=np.where(m.any(1))[0]; print(n,im.size,xs[0],xs[-1],ys[0],ys[-1]); k=3 if im.size[0]<800 else 2; return im.resize((im.size[0]*k,im.size[1]*k),0),xs[0]*k,xs[-1]*k,(ys[0]+ys[-1])/2*k
t,x0,x1,cy=bmp("top.bmp",-90); c=fit(t,x0,x1,cy,False,"sus","dunk sus",2); t,x0,x1,cy=bmp("right.bmp",0); e=fit(t,x0,x1,cy,False,"lateral","dunk lateral",2)
S="/tmp/claude-1000/s/087507622590/scratchpad/"; O=[Image.fromarray(a[40:1150,190:2070]),Image.fromarray(b[1190:1730,190:2070]),Image.fromarray(c),Image.fromarray(e)]; W=1880; O=[q.resize((W,int(q.size[1]*W/q.size[0]))) for q in O]; H=sum(q.size[1] for q in O[:2]); C=Image.new("RGB",(W*2,max(H,O[2].size[1]+O[3].size[1]))); C.paste(O[0],(0,0)); C.paste(O[1],(0,O[0].size[1])); C.paste(O[2],(W,0)); C.paste(O[3],(W,O[2].size[1])); C.save("/home/adrian/Documents/Andromeda/2026-12-29-tv/verif_v354/peste_referinte.png"); C.resize((C.size[0]*2//3,C.size[1]*2//3)).save(S+"ref4.png")
