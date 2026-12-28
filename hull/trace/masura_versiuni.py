# usage: nt_venv/bin/python masura_versiuni.py <ref.npz> <moreno.npz> <name>=<ship.npz>...   env PC=nava_AI_S YMIN=-570 YMAX=-210 N=20000   (2026-12-28)
# one piece in several ship versions: underside / roof distance to the reference bodies (R001 084_D, moreno Cube; m, med / p90), open and non-manifold edges, S = D
# deviation; then every object of the last version against the one before it (largest vertex distance to the other surface), to see what else moved.
import os, sys
import numpy as np, trimesh
from scipy.spatial import cKDTree
PC, Y0, Y1, N = os.environ.get("PC", "nava_AI_S"), float(os.environ.get("YMIN", -570)), float(os.environ.get("YMAX", -210)), int(os.environ.get("N", 20000))
def piece(d, k, clean=False): n = list(np.array(d["n"])); return trimesh.Trimesh(d["v"], d["t"][d["o"] == n.index(k)], process=clean)
def ref(f):
    d = np.load(f, allow_pickle=True); n = [str(q) for q in np.array(d["n"])]; b = [i for i, q in enumerate(n) if "084_D" in q or q.lower().startswith("cube")]; print("referinta", os.path.basename(f), [n[i] for i in b][:4]); return trimesh.Trimesh(d["v"], d["t"][np.isin(d["o"], b)] if b else d["t"], process=False)
R = [ref(f) for f in sys.argv[1:3]]; S = [(a.split("=")[0], np.load(a.split("=")[1])) for a in sys.argv[3:]]
for nm, d in S:
    m = piece(d, PC); np.random.seed(0); p, f = trimesh.sample.sample_surface(m, N * 3, seed=0); z = m.face_normals[f][:, 2]; k = (p[:, 1] > Y0) & (p[:, 1] < Y1); r = []
    for lab, s in (("dedesubt", z < -.3), ("acoperis", z > .3)): q = p[k & s][:N // 2]; r.append(lab + " " + " | ".join("%.1f / %.1f" % tuple(np.percentile(trimesh.proximity.closest_point(b, q)[1], [50, 90])) for b in R))
    w = piece(d, PC, True); _, c = np.unique(np.sort(np.vstack([w.faces[:, [0, 1]], w.faces[:, [1, 2]], w.faces[:, [2, 0]]]), 1), axis=0, return_counts=True)
    vd = piece(d, PC[:-1] + "D", True).vertices * [-1, 1, 1]; print(nm, "; ".join(r), "| libere", int((c == 1).sum()), "ne-manifold", int((c > 2).sum()), "| S-D max", cKDTree(vd).query(w.vertices)[0].max().round(4))
(a, da), (b, db) = S[-2:]; print("schimbat", a, "->", b)
for k in np.array(db["n"]):
    if k not in np.array(da["n"]): print("  nou", k); continue
    v, u = (np.unique(piece(q, k).triangles.reshape(-1, 3).round(3), axis=0) for q in (db, da)); e = cKDTree(u).query(v)[0]
    if e.max() > .05: print("  ", k, "varfuri mutate", int((e > .5).sum()), "max", e.max().round(1))
