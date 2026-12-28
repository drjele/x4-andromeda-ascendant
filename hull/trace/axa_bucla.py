# usage: nt_venv/bin/python axa_bucla.py <ref.npz of dump_piese.py> <date dir with ASAMBLAT_NOU.npz> <out.npz>   (2026-12-28) centre line and half axes of the reference rear loop (169_C, x > 0), found from our confirmed arm's centre line by repeated re-centring in planes across it
import sys, numpy as np, trimesh
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
R = np.load(sys.argv[1], allow_pickle=True); i = [str(q) for q in R["n"]].index("R002 169_C"); T = R["v"][R["t"][R["o"] == i]]; T = T[T[:, :, 0].min(1) > 20]; np.random.seed(0)
P = trimesh.sample.sample_surface(trimesh.Trimesh(T.reshape(-1, 3), np.arange(3 * len(T)).reshape(-1, 3), process=False), 400000, seed=0)[0]
d = np.load(sys.argv[2] + "/ASAMBLAT_NOU.npz"); V = d["v"][np.unique(d["t"][d["o"] == list(d["n"]).index("an_brat_spate_S")])]; G = V[:1288 * 96].reshape(1288, 96, 3) * [-1, 1, 1]; C = G.mean(1)
def rs(C, n=700): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; q = np.linspace(0, s[-1], n); return np.stack([np.interp(q, s, C[:, k]) for k in range(3)], 1)
C = C[C[:, 1] < -300]; c = rs(C); t = cKDTree(P)
for it in range(14):
    tg = np.gradient(gaussian_filter1d(c, 6, axis=0, mode="nearest"), axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; new = c.copy(); A = np.full((len(c), 2), np.nan); D = np.zeros((len(c), 3)); rad = 150 if it < 5 else 85
    for k, (a, h) in enumerate(zip(c, tg)):
        q = P[t.query_ball_point(a, rad)]; q = q[np.abs((q - a) @ h) < 5]
        if len(q) < 30: continue
        u = np.cross(h, [0, 0, 1.]); u /= np.linalg.norm(u); w = np.cross(u, h); x, z = (q - a) @ u, (q - a) @ w; m = [(np.percentile(e, 1) + np.percentile(e, 99)) / 2 for e in (x, z)]; new[k] = a + u * m[0] + w * m[1]; A[k] = [np.ptp(np.percentile(e, [1, 99])) / 2 for e in (x, z)]
    c = rs(gaussian_filter1d(new, 5 if it < 10 else 2, axis=0, mode="nearest"))
s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; print("lungime", s[-1].round(), "varf y", c[:, 1].min().round(1))
for k in range(0, 700, 20): print(np.round(c[k]).astype(int).tolist(), np.round(A[k], 1).tolist())
np.savez(sys.argv[3], c=c, a=A); q = C[::25]; print("a noastra:"); print(np.round(q).astype(int).tolist())
