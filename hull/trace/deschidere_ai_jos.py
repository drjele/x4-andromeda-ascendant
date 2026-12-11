# usage: python deschidere_ai_jos.py <out_png> <v347.npz> <REFERINTA.npz> <moreno.npz> <ghidaj_deschidere.npz>   (2026-12-11, nava_AI pilot) seen from below,
# S half: height of the lowest body surface per cell (v347 AI + CORP, REFERINTA 084, moreno Cube) and where a vertical ray from below first meets the wing
# roof / hangar ceiling instead of an underside (the open hangar), with the approved U guide of the opening on top
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

OUT, F347, FREF, FMOR, FG = sys.argv[1:6]; XS, YS = np.arange(-560, -150, 4), np.arange(-600, 120, 4)


def body(f, names):
    d = np.load(f); n = np.array(d["n"]); return trimesh.Trimesh(d["v"], d["t"][np.isin(n[d["o"]], names)], process=False)


def first_from_below(m):                                                   # z of the first hit and whether that face looks down (an underside) or up (a ceiling seen from inside)
    X, Y = np.meshgrid(XS, YS); o = np.c_[X.ravel(), Y.ravel(), np.full(X.size, -600.0)]; d = np.tile([0, 0, 1.0], (len(o), 1))
    loc, ir, it = m.ray.intersects_location(o, d, multiple_hits=True); z = np.full(len(o), np.nan); up = np.zeros(len(o), bool)
    order = np.lexsort((loc[:, 2], ir)); ir, it, loc = ir[order], it[order], loc[order]; first = np.r_[True, ir[1:] != ir[:-1]]
    z[ir[first]] = loc[first, 2]; up[ir[first]] = m.face_normals[it[first], 2] > 0.2; return z.reshape(X.shape), up.reshape(X.shape)


ships = (("v347 (AI + CORP + H)", body(F347, ["nava_AI_S", "nava_CORP", "nava_H_S"])), ("REFERINTA 084", body(FREF, ["R001 084_D"])), ("moreno Cube", body(FMOR, ["Cube"])))
g = np.load(FG)["deschidere"]; fig, ax = plt.subplots(1, 3, figsize=(24, 15), facecolor="white")
for x, (lab, m) in zip(ax, ships):
    z, up = first_from_below(m); im = x.imshow(np.where(np.isnan(z), np.nan, z), origin="lower", extent=(XS[0], XS[-1], YS[0], YS[-1]), cmap="viridis", vmin=-200, vmax=120)
    x.contourf(XS, YS, up.astype(float), levels=[.5, 1.5], colors="none", hatches=["////"]); x.contour(XS, YS, up.astype(float), levels=[.5], colors="r", linewidths=1.5)
    x.plot(g[:, 0], g[:, 1], color="w", lw=2.5); x.plot(g[:, 0], g[:, 1], color="k", lw=1, ls="--"); x.set_title(f"{lab}: z de jos (culoare); hașurat roșu = de jos se vede un tavan (deschis)", fontsize=12)
    x.set_aspect("equal"); x.grid(alpha=.3)
fig.colorbar(im, ax=ax, shrink=.5, label="z (m)"); fig.suptitle("Văzut de jos, jumătatea S: U-ul aprobat al deschiderii (alb)", fontsize=16); fig.savefig(OUT, dpi=55); print("GATA", OUT)
