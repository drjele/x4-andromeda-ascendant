# usage: python harta_abateri.py <comparatii_dir> <name> ...   (2026-12-11) compara_v347.py samples kept only where seen from outside (first hit in one of the
# 6 orthographic directions, CELL m bins), heat-map sheet per view (the visible point per pixel) 0..40 m, and per-zone stats of the visible samples -> vizibil.md
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial import cKDTree

O = sys.argv[1]; CELL = float(os.environ.get("CELL", 4)); z = np.load("/home/adrian/Documents/Andromeda/CONFIRMAT/zone/componente_v288.npz"); zt = cKDTree(z["T"].mean(1)); zn = z["zone"]
VIEWS = (("sus", 0, 1, 2, 1), ("jos", 0, 1, 2, -1), ("lat S", 1, 2, 0, -1), ("lat D", 1, 2, 0, 1), ("fata", 0, 2, 1, -1), ("spate", 0, 2, 1, 1))


def first_hit(p, a, b, c, s):
    k = np.floor(p[:, a] / CELL).astype(np.int64) * 100000 + np.floor(p[:, b] / CELL).astype(np.int64); o = np.lexsort((-s * p[:, c], k))
    first = np.r_[True, k[o][1:] != k[o][:-1]]; m = np.zeros(len(p), bool); m[o[first]] = True; return m


def visible(p):
    m = np.zeros(len(p), bool)
    for _, a, b, c, s in VIEWS: m |= first_hit(p, a, b, c, s)
    return m


def st(d):
    return f"{np.median(d):.1f} | {np.percentile(d, 90):.1f} | {100 * (d < 5).mean():.0f}" if len(d) > 50 else " | | "


rep = ["# Abateri pe suprafața VIZIBILĂ din afară (m): mediană | p90 | % sub 5 m\n", "v347→X = unde v347 e departe de X; X→v347 = ce are X și lipsește la v347\n"]
for name in sys.argv[2:]:
    d = np.load(f"{O}/d_{name}.npz"); pb, db, po, do = d["pb"], d["d_bo"], d["po"], d["d_ob"]; vb, vo = visible(pb), visible(po)
    _, ib = zt.query(pb); _, io = zt.query(po); zb, zo = zn[ib], zn[io]
    rep.append(f"\n## {name} (vizibile: v347 {vb.mean() * 100:.0f} %, {name} {vo.mean() * 100:.0f} % din eșantion)\n\n| zona | v347→X med | p90 | <5 m % | X→v347 med | p90 | <5 m % |\n|---|---|---|---|---|---|---|\n")
    rep.append(f"| TOT | {st(db[vb])} | {st(do[vo])} |\n")
    for zz in sorted(set(zn)): rep.append(f"| {zz} | {st(db[vb & (zb == zz)])} | {st(do[vo & (zo == zz)])} |\n")
    fig, ax = plt.subplots(2, 6, figsize=(36, 12), facecolor="black")
    for row, (p, dd, t) in enumerate(((pb, db, f"v347→{name}"), (po, do, f"{name}→v347"))):
        for col, (lab, a, b, c, s) in enumerate(VIEWS):
            m = first_hit(p, a, b, c, s); x = ax[row, col]; sc = x.scatter(p[m, a], p[m, b], c=np.minimum(dd[m], 40), s=1.2, cmap="turbo", vmin=0, vmax=40)
            x.set_aspect("equal"); x.set_facecolor("black"); x.set_title(f"{t}  {lab}", color="w", fontsize=11); x.tick_params(colors="w")
    fig.colorbar(sc, ax=ax, shrink=.6).ax.tick_params(colors="w")
    fig.savefig(f"{O}/harta_{name}.png", dpi=70, facecolor="black"); plt.close(fig); print("HARTA", name, flush=True)
open(f"{O}/vizibil.md", "w").write("".join(rep))
