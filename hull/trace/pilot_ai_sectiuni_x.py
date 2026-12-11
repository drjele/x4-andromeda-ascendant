# usage: python pilot_ai_sectiuni_x.py <v347.npz> <proba_dir> <out.png>   (2026-12-11, nava_AI pilot) lengthwise sections (x = const) through v347 nava_AI_S
# (orange), the lifted crescent pupa.npz (green) and the pilot surface B.npz (blue), to see the underside along y and the seam at YCUT
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.collections import LineCollection

F347, P, OUT = sys.argv[1:4]; d = np.load(F347); n = list(np.array(d["n"])); k = n.index("nava_AI_S"); m0 = trimesh.Trimesh(d["v"], d["t"][d["o"] == k], process=False)
ms = [(m0, "#ff7f0e", 1)] + [(trimesh.Trimesh(*[np.load(f"{P}/{f}.npz")[q] for q in "vt"], process=False), c, 1.8) for f, c in (("pupa", "g"), ("B", "b"))]
f, a = plt.subplots(2, 4, figsize=(32, 12), facecolor="white")
for x, ax in zip([-450, -400, -350, -300, -275, -250, -225, -200], a.ravel()):
    for m, c, lw in ms:
        s = trimesh.intersections.mesh_plane(m, [1, 0, 0], [x, 0, 0])
        if len(s): ax.add_collection(LineCollection(s[:, :, [1, 2]], colors=c, linewidths=lw))
    ax.set_title(f"x = {x} (y orizontal / z): v347 portocaliu, pupa verde, B albastru"); ax.set_xlim(-600, -150); ax.set_ylim(-200, 200); ax.set_aspect("equal"); ax.grid(alpha=.3)
f.tight_layout(); f.savefig(OUT, dpi=50); print("GATA", OUT)
