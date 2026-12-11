# usage: python sectiuni_ai_ref.py <out_png> <v347.npz> <REFERINTA.npz> <moreno.npz>   (2026-12-11, nava_AI pilot) planar sections of the S lower wing
# region (v347 nava_AI_S in orange, the rest of v347 grey, REFERINTA blue, moreno green) at y and x stations: where the wing differs from both references
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

OUT, F347, FREF, FMOR = sys.argv[1:5]
YS = (-550, -450, -350, -250, -150, -50, 50, 150); XS = (-220, -280, -340, -400, -460, -520)


def load(f, only=None, skip=None):
    d = np.load(f); t, o, n = d["t"], d["o"], list(d["n"])
    if only is not None: t = t[np.isin(o, [n.index(k) for k in only])]
    if skip is not None: t = t[~np.isin(o, [n.index(k) for k in skip])]
    return trimesh.Trimesh(d["v"], t, process=False)


def cut(m, ax, c):
    n = np.zeros(3); n[ax] = 1; o = np.zeros(3); o[ax] = c; s = m.section(plane_origin=o, plane_normal=n)
    return [] if s is None else s.discrete


ai = load(F347, only=["nava_AI_S"]); rest = load(F347, skip=["nava_AI_S", "nava_AI_D"]); ref = load(FREF); mor = load(FMOR)
fig, ax = plt.subplots(2, 8, figsize=(48, 13), facecolor="white")
for j, (stations, axis, (a, b), win, lab) in enumerate(((YS, 1, (0, 2), ((-620, -120), (-260, 260)), "y"), (XS, 0, (1, 2), ((-650, 250), (-260, 260)), "x"))):
    for i, c in enumerate(stations):
        x = ax[j, i]
        for m, col, lw in ((ref, "#1f6fd1", 1.6), (mor, "#2ca02c", 1.2), (rest, "#888888", .8), (ai, "#ff7f0e", 2.0)):
            for seg in cut(m, axis, c): x.plot(seg[:, a], seg[:, b], color=col, lw=lw)
        x.set_xlim(*win[0]); x.set_ylim(*win[1]); x.set_aspect("equal"); x.grid(alpha=.3); x.set_title(f"{lab} = {c}", fontsize=14)
    for i in range(len(stations), 8): ax[j, i].axis("off")
fig.suptitle("nava_AI_S (portocaliu) vs REFERINTA (albastru), moreno (verde); restul v347 gri. Sus: secțiuni y (x orizontal, z vertical). Jos: secțiuni x (y orizontal, z vertical).", fontsize=16)
fig.tight_layout(); fig.savefig(OUT, dpi=55); print("GATA", OUT)
