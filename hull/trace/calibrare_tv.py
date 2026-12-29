# usage: nt_venv/bin/python calibrare_tv.py <out dir> fit <ship.npz>  |  <out dir> foaie <name=ship.npz> ...   (2026-12-29) perspective cameras fitted to the TV views
# fit: per view (lateral, jos, sus, spate, fata) a pinhole camera (3 small turns, distance, focal, 2 shifts) by trimmed two-way chamfer between the TV mask and the ship's silhouette -> cam_<view>.npz
# foaie: the outlines of the given ships through those cameras over the TV pictures -> tv_<view>.png. EXC=<regex> pieces left out of the fit
import os, re, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy.ndimage import binary_closing, binary_dilation, binary_erosion, binary_fill_holes, binary_opening, distance_transform_edt, label
from scipy.optimize import minimize
from scipy.spatial.transform import Rotation as Rot
REF = "/home/adrian/Documents/Andromeda/references/"
# rows: image right, image down, depth away from the camera, in ship axes (y ahead, z up, +x = D)
VIEWS = {"lateral": ("16_Andromedaorthographicside.jpg", [[0, -1, 0], [0, 0, -1], [1, 0, 0]]), "jos": ("13_Andromedaorthographicbottom.jpg", [[0, -1, 0], [1, 0, 0], [0, 0, 1]]), "sus": ("14_Andromedaorthographictop.jpg", [[0, -1, 0], [1, 0, 0], [0, 0, -1]]),
         "spate": ("12_Andromedaorthographicback.jpg", [[1, 0, 0], [0, 0, -1], [0, 1, 0]]), "fata": ("15_Andromedaorthographicfront.jpg", [[1, 0, 0], [0, 0, -1], [0, -1, 0]])}
def tv(view):
    im = np.array(Image.open(REF + VIEWS[view][0]).convert("RGB")).astype(int); bg = np.median(np.vstack([im[:6].reshape(-1, 3), im[-6:].reshape(-1, 3)]), axis=0); m = np.abs(im - bg).max(2) > 9   # unlit hull is blacker than the grey background
    m = binary_opening(binary_closing(m, iterations=1), iterations=1); L, n = label(m, np.ones((3, 3))); s = np.bincount(L.ravel()); s[0] = 0; return im, np.isin(L, np.flatnonzero(s > 60))
def proj(p, q, view, wh):
    B = np.array(VIEWS[view][1], float); c = (p - np.array([0, 20, 0])) @ B.T; c = c @ Rot.from_euler("xyz", q[:3], degrees=True).as_matrix().T; d = np.exp(q[3]) * 1000 + c[:, 2]
    f = np.exp(q[4]) * np.exp(q[3]) * 1000; return np.stack([c[:, 0] / d * f + wh[0] / 2 + q[5], c[:, 1] / d * f + wh[1] / 2 + q[6]], 1)
def mask(p, q, view, wh):
    u = np.round(proj(p, q, view, wh)).astype(int); k = (u >= 0).all(1) & (u[:, 0] < wh[0]) & (u[:, 1] < wh[1]); m = np.zeros((wh[1], wh[0]), bool); m[u[k, 1], u[k, 0]] = True; return binary_closing(np.pad(m, 4), iterations=2)[4:-4, 4:-4]
edge = lambda m: m & ~binary_erosion(m, border_value=1)
def load(f, exc=None):
    d = np.load(f, allow_pickle=True); k = np.ones(len(d["t"]), bool)
    if exc: k = ~np.array([bool(re.search(exc, str(q))) for q in d["n"]])[d["o"]]
    T = d["v"][d["t"][k]]; a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); r = np.random.default_rng(1); i = r.choice(len(T), 700000, p=a / a.sum()); w = r.dirichlet([1, 1, 1], len(i)); return (T[i] * w[:, :, None]).sum(1)
def fit(a):
    view, p = a; im, m = tv(view); wh = (m.shape[1], m.shape[0]); e = edge(m); D = np.minimum(distance_transform_edt(~e), 25); ys, xs = np.where(m); L = {"lateral": 2800, "jos": 2800, "sus": 2800}.get(view, 1400); s0 = np.log((xs.max() - xs.min()) / L)
    def cost(q, full=False):
        k = edge(mask(p, q, view, wh)); 
        if k.sum() < 50: return 99.
        x = D[k]; y = np.minimum(distance_transform_edt(~k), 25)[e]; r = np.concatenate([x, y]); return (np.median(r), np.percentile(r, 75), np.percentile(r, 90)) if full else np.sort(r)[:int(.8 * len(r))].mean() + .02 * abs(q[:3]).mean()
    best = None
    for dist in (3.5, 7., 15.):
        q0 = np.array([0, 0, 0, np.log(dist), s0, (xs.min() + xs.max() - wh[0]) / 2, (ys.min() + ys.max() - wh[1]) / 2]); S = np.vstack([q0, q0 + np.diag([4, 4, 2, .4, .05, 8, 8])]); r = minimize(cost, q0, method="Nelder-Mead", options=dict(initial_simplex=S, maxfev=420, xatol=.01, fatol=.002))
        if best is None or r.fun < best.fun: best = r
    return view, best.x, best.fun, cost(best.x, True), np.exp(best.x[4])
if __name__ == "__main__":
    out, mode = sys.argv[1:3]
    if mode == "fit":
        p = load(sys.argv[3], os.environ.get("EXC"))
        with ProcessPoolExecutor(5) as ex:
            for view, q, c, st, s in ex.map(fit, [(v, p) for v in VIEWS]): np.savez(f"{out}/cam_{view}.npz", q=q); print("CAM", view, "turns", q[:3].round(1), "dist m", round(np.exp(q[3]) * 1000), "m/px", round(1 / s, 2), "| chamfer px med/p75/p90", np.round(st, 1), flush=True)
    else:
        S = [(a.split("=")[0], load(a.split("=")[1])) for a in sys.argv[3:]]; K = [(255, 70, 60), (60, 230, 255), (255, 220, 40), (90, 255, 90)]
        for view in VIEWS:
            im, m = tv(view); g = np.repeat(np.repeat(im, 2, 0), 2, 1).astype(np.uint8); wh = (m.shape[1], m.shape[0]); q = np.load(f"{out}/cam_{view}.npz")["q"]
            for (n, p), c in zip(S, K): 
                e = edge(binary_closing(np.repeat(np.repeat(mask(p, q, view, wh), 2, 0), 2, 1), iterations=1)); g[e] = c
            Image.fromarray(g).save(f"{out}/tv_{view}.png")
        print("FOI", [(n, c) for (n, _), c in zip(S, K)])
