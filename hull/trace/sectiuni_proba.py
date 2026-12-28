# usage: nt_venv/bin/python sectiuni_proba.py <out.png> <x,x,...> <proba.npz>...   (2026-12-28) lengthwise sections (x = const) of proba_hangar.py meshes over each other
import os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, trimesh
from matplotlib.collections import LineCollection
X = [float(q) for q in sys.argv[2].split(",")]; fig, ax = plt.subplots(2, (len(X) + 1) // 2, figsize=(20, 11))
for f, c in zip(sys.argv[3:], ("tab:gray", "tab:orange", "tab:red", "tab:green", "tab:blue")):
    z = np.load(f); m = trimesh.Trimesh(z["v"], z["t"], process=False)
    for x, a in zip(X, ax.ravel()): s = trimesh.intersections.mesh_plane(m, [1, 0, 0], [x, 0, 0]); a.add_collection(LineCollection(s[:, :, 1:], colors=c, label=os.path.basename(f)[6:-4])); a.set_title(f"x = {x:.0f}"); a.autoscale(); a.set_aspect("equal"); a.grid(alpha=.3)
ax.ravel()[0].legend(); fig.tight_layout(); fig.savefig(sys.argv[1], dpi=60)
