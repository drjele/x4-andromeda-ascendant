# usage: nt_venv/bin/python nava_vederi.py <out.png> <name=nava_<v>.npz>...   env VED="az,el;..." PX=1 BOX=x0,y0,z0,x1,y1,z1 PIESE=nava_BS,nava_AS (prefixes; default all) TINT=nava_BS,... (2026-12-29) shaded orthographic views of a built ship (faces, z-buffer), tinted pieces to see the borders; az 0 from aft, 90 from D side
import os, sys, numpy as np
from PIL import Image, ImageDraw
VED = [[float(x) for x in q.split(",")] for q in os.environ.get("VED", "0,5;90,5;35,30").split(";")]; PX = float(os.environ.get("PX", 1)); B = np.array([float(q) for q in os.environ.get("BOX", "-700,-1400,-400,700,1450,400").split(",")]).reshape(2, 3); PI = tuple(q for q in os.environ.get("PIESE", "nava_").split(",")); TI = os.environ.get("TINT", "").split(","); C = np.array([[1, .72, .5], [.55, .8, 1], [.65, 1, .65], [1, .95, .5], [1, .6, .9]]); rows = []
for a in sys.argv[2:]:
    n, f = a.split("=", 1); d = np.load(f, allow_pickle=True); v, t, o, N = d["v"], d["t"], d["o"], [str(q) for q in d["n"]]; ok = np.array([q.startswith(PI) for q in N])[o]; t, o = t[ok], o[ok]; m = v[t[:, 0]]; ok = ((m > B[0]) & (m < B[1])).all(1); t, o = t[ok], o[ok]
    col = np.ones((len(N), 3))
    for i, q in enumerate(N):
        for j, z in enumerate(TI):
            if z and q.rsplit("_", 1)[0] == z or q == z: col[i] = C[j % 5]
    T = v[t]; nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(nr, axis=1); nr /= np.maximum(ar, 1e-9)[:, None]
    vn = np.zeros_like(v); [np.add.at(vn, t[:, k], nr * ar[:, None]) for k in range(3)]; vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]
    r = np.random.default_rng(0); i = r.choice(len(t), int(os.environ.get("NP", 5000000)), p=ar / ar.sum()); w = r.dirichlet([1, 1, 1], len(i))[:, :, None].astype(np.float32); P = (T[i] * w).sum(1); G = (vn[t[i]] * w).sum(1); O = o[i]; R = []
    for az, el in VED:
        A, E = np.radians([az, el]); fw = np.array([-np.sin(A) * np.cos(E), np.cos(A) * np.cos(E), -np.sin(E)]); rt = np.array([np.cos(A), np.sin(A), 0]); up = np.cross(rt, fw)
        u, w_ = P @ rt / PX, -P @ up / PX; u = (u - u.min()).astype(int); w_ = (w_ - w_.min()).astype(int); W, H = u.max() + 1, w_.max() + 1; q = np.argsort(-(P @ fw)); I = np.full(H * W, -1); I[w_[q] * W + u[q]] = q; k = I >= 0
        g = G[I[k]]; g /= np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]; g *= np.sign(-(g @ fw))[:, None]; L = -fw * .5 + up * .7 + rt * -.5; L /= np.linalg.norm(L); h = L - fw; h /= np.linalg.norm(h); c = .1 + .6 * np.clip(g @ L, 0, 1) + .35 * np.clip(g @ h, 0, 1) ** 30
        im = np.full((H * W, 3), 30, np.uint8); im[k] = ((c[:, None] * col[O[I[k]]]).clip(0, 1) * 255).astype(np.uint8); M = Image.fromarray(im.reshape(H, W, 3)); ImageDraw.Draw(M).text((6, 4), f"{n} az {az:g} el {el:g}", fill=(255, 255, 0)); R.append(np.array(M))
    h = max(q.shape[0] for q in R); rows.append(np.hstack([np.pad(q, ((0, h - q.shape[0]), (0, 8), (0, 0)), constant_values=30) for q in R]))
w = max(q.shape[1] for q in rows); Image.fromarray(np.vstack([np.pad(q, ((0, 8), (0, w - q.shape[1]), (0, 0)), constant_values=30) for q in rows])).save(sys.argv[1])
