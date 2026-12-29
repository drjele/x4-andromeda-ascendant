# usage: nt_venv/bin/python zona_vederi.py <out.png> <name=proba.npz>...   env VED="az,el;az,el" PX=1.6 (2026-12-29) shaded orthographic views of box probes (proba_hangar.py), own normals, z-buffer, mirrored half; az 0 from aft, 90 from D side, el -90 from below
import os, sys, numpy as np
from PIL import Image, ImageDraw
VED = [[float(x) for x in q.split(",")] for q in os.environ.get("VED", "35,25;90,5;0,10;35,-35").split(";")]; PX = float(os.environ.get("PX", 1.6)); rows = []
for a in sys.argv[2:]:
    n, f = a.split("="); d = np.load(f); v, g, t = d["v"], d["g"], d["t"]; T = v[t]; ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); r = np.random.default_rng(0); i = r.choice(len(t), 2500000, p=ar / ar.sum()); w = r.dirichlet([1, 1, 1], len(i))[:, :, None].astype(np.float32); P = (T[i] * w).sum(1); N = (g[t[i]] * w).sum(1)
    if os.environ.get("MIR", "1") == "1": P = np.vstack([P, P * [-1, 1, 1]]); N = np.vstack([N, N * [-1, 1, 1]])
    R = []
    for az, el in VED:
        A, E = np.radians([az, el]); fw = np.array([-np.sin(A) * np.cos(E), np.cos(A) * np.cos(E), -np.sin(E)]); rt = np.array([np.cos(A), np.sin(A), 0]); up = np.cross(rt, fw); u, w_, z = P @ rt / PX, -P @ up / PX, P @ fw; u = (u - u.min()).astype(int); w_ = (w_ - w_.min()).astype(int); W, H = u.max() + 1, w_.max() + 1
        o = np.argsort(-z); I = np.full(H * W, -1); I[w_[o] * W + u[o]] = o; k = I >= 0; L = -fw * .6 + up * .65 + rt * -.45; L /= np.linalg.norm(L); nn = N[I[k]]; nn /= np.linalg.norm(nn, axis=1)[:, None]; h = L - fw; h /= np.linalg.norm(h); c = .12 + .6 * np.clip(nn @ L, 0, 1) + .35 * np.clip(nn @ h, 0, 1) ** 30; c[(nn @ -fw) < 0] *= .5
        im = np.full(H * W, 30, np.uint8); im[k] = (c.clip(0, 1) * 255).astype(np.uint8); m = Image.fromarray(im.reshape(H, W)); ImageDraw.Draw(m).text((6, 4), f"{n} az {az:g} el {el:g}", fill=255); R.append(np.array(m))
    h = max(q.shape[0] for q in R); rows.append(np.hstack([np.pad(q, ((0, h - q.shape[0]), (0, 8)), constant_values=30) for q in R]))
w = max(q.shape[1] for q in rows); Image.fromarray(np.vstack([np.pad(q, ((0, 8), (0, w - q.shape[1])), constant_values=30) for q in rows])).save(sys.argv[1])
