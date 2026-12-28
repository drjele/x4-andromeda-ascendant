# usage: nt_venv/bin/python sectiuni_piese.py <out.png> <ax> <v,v,...> <x0,x1,y0,y1 of the panel> <name=file.npz[:regex]> ...   (2026-12-28) sections across axis ax (0 x, 1 y, 2 z) of dump_piese.py files, one panel per value, one colour per file
import sys, re, numpy as np, trimesh
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
out, ax, vs, lim = sys.argv[1], int(sys.argv[2]), [float(q) for q in sys.argv[3].split(",")], [float(q) for q in sys.argv[4].split(",")]; S = []
for a in sys.argv[5:]:
    n, f = a.split("=", 1); f, _, rx = f.partition(":"); d = np.load(f, allow_pickle=True); T = d["v"][d["t"]] if "o" not in d else d["v"][d["t"][np.array([bool(re.search(rx or ".", str(q))) for q in d["n"]])[d["o"]]]]; S.append((n, T))
j = [q for q in range(3) if q != ax]; nc = min(4, len(vs)); nr = -(-len(vs) // nc); fig, A = plt.subplots(nr, nc, figsize=(6 * nc, 6 * nc / nc * nr * (lim[3] - lim[2]) / (lim[1] - lim[0]) + nr * .5), squeeze=False)
for P, v in zip(A.flat, vs):
    for (n, T), c in zip(S, ("k", "r", "b", "g")):
        s = T[:, :, ax] - v; k = (s.min(1) < 0) & (s.max(1) >= 0); q, w = T[k], s[k]; L = []
        for t, e in zip(q, w):
            p = [t[i] + (t[(i + 1) % 3] - t[i]) * e[i] / (e[i] - e[(i + 1) % 3]) for i in range(3) if (e[i] < 0) != (e[(i + 1) % 3] < 0)]
            if len(p) == 2: L.append([p[0][j], p[1][j]])
        P.add_collection(LineCollection(L, colors=c, lw=.9))
    P.set_xlim(lim[0], lim[1]); P.set_ylim(lim[2], lim[3]); P.set_aspect("equal"); P.set_title("%s = %g" % ("xyz"[ax], v), fontsize=9); P.grid(alpha=.3)
fig.suptitle(" ".join("%s=%s" % q for q in zip(("negru", "rosu", "albastru", "verde"), (n for n, _ in S)))); fig.tight_layout(); fig.savefig(out, dpi=65)
