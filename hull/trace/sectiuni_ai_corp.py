# usage: python sectiuni_ai_corp.py <out_png> <v347.npz> <REFERINTA.npz> <moreno.npz>   (2026-12-11, nava_AI pilot) y sections of the S lower wing:
# v347 nava_AI_S (orange) and its hangar pieces (grey), the reference BODIES only (REFERINTA R001 084_D blue, moreno Cube green, thick lines) and the
# reference hangar / detail objects in the same window (thin dashed): what is body and what is hangar insert under the wing
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh

OUT, F347, FREF, FMOR = sys.argv[1:5]; YS = (-500, -450, -400, -350, -300, -250, -200, -150, -100, -50, 0, 50)


def objs(f, keep):
    d = np.load(f); n = np.array(d["n"]); sel = np.isin(n[d["o"]], keep) if keep is not None else np.ones(len(d["o"]), bool)
    return d, trimesh.Trimesh(d["v"], d["t"][sel], process=False), trimesh.Trimesh(d["v"], d["t"][~sel], process=False)


def cut(m, y):                                                              # direct triangle/plane segments: trimesh.section dropped most of the reference bodies
    seg = trimesh.intersections.mesh_plane(m, [0, 1, 0], [0, y, 0]); return list(seg)


_, ai, rest = objs(F347, ["nava_AI_S"]); _, rb, ro = objs(FREF, ["R001 084_D"]); _, mb, mo = objs(FMOR, ["Cube"])
fig, ax = plt.subplots(2, 6, figsize=(42, 14), facecolor="white"); ax = ax.ravel()
for k, y in enumerate(YS):
    x = ax[k]
    for m, col, lw, ls in ((ro, "#1f6fd1", .7, "--"), (mo, "#2ca02c", .7, "--"), (rest, "#999999", .8, "-"), (rb, "#1f6fd1", 2.4, "-"), (mb, "#2ca02c", 1.8, "-"), (ai, "#ff7f0e", 2.0, "-")):
        for s in cut(m, y):
            if s[:, 0].max() < -150: x.plot(s[:, 0], s[:, 2], color=col, lw=lw, ls=ls)
    x.set_xlim(-620, -150); x.set_ylim(-230, 230); x.set_aspect("equal"); x.grid(alpha=.3); x.set_title(f"y = {y}", fontsize=15)
fig.suptitle("nava_AI_S (portocaliu, gros) | corpul REFERINTA 084 (albastru gros) | corpul moreno Cube (verde gros) | piese de hangar / detalii ale referințelor (punctat) | restul v347 (gri)", fontsize=17)
fig.tight_layout(); fig.savefig(OUT, dpi=50); print("GATA", OUT)
