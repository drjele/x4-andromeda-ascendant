# usage: python deformare_sectiuni.py <deformed.npz> <nava.npz> <out.png>   (2026-12-11) lengthwise sections (x = const) of the deformed nava_AI_S (green)
# over the original nava_AI_S (orange)
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from matplotlib.collections import LineCollection

FD, FN, OUT = sys.argv[1:4]; d = np.load(FD); m = trimesh.Trimesh(d["v_S"], d["t_S"], process=False)
v = np.load(FN); n = list(np.array(v["n"])); m0 = trimesh.Trimesh(v["v"], v["t"][v["o"] == n.index("nava_AI_S")], process=False)
f, a = plt.subplots(2, 4, figsize=(32, 12), facecolor="white")
for x, ax in zip([-450, -400, -350, -300, -275, -250, -225, -200], a.ravel()):
    for mm, c, lw in ((m0, "#ff7f0e", 1), (m, "g", 1.6)):
        s = trimesh.intersections.mesh_plane(mm, [1, 0, 0], [x, 0, 0]); ax.add_collection(LineCollection(s[:, :, [1, 2]], colors=c, linewidths=lw))
    ax.set_title(f"x = {x}: original portocaliu, deformat verde"); ax.set_xlim(-600, 0); ax.set_ylim(-200, 200); ax.set_aspect("equal"); ax.grid(alpha=.3)
f.tight_layout(); f.savefig(OUT, dpi=50); print("GATA", OUT)
