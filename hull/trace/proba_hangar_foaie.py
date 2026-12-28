# usage: nt_venv/bin/python proba_hangar_foaie.py <out.png> <proba.npz>...   (2026-12-28) the hangar corner of each proba_hangar.py mesh seen from below, shaded by its own normals under a grazing light
import os, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from matplotlib.collections import PolyCollection
F = sys.argv[2:]; k = (len(F) + 1) // 2; fig, ax = plt.subplots(2, k, figsize=(7 * k, 11)); l = np.array([.75, .45, -.48]); l /= np.linalg.norm(l)
for x, f in zip(ax.ravel(), F):
    z = np.load(f); v, t, g = z["v"], z["t"], z["g"]; q = g[t].mean(1); s = q[:, 2] < 0; t, q = t[s], q[s]; o = np.argsort(-v[t][:, :, 2].mean(1)); c = np.clip(.12 + .88 * np.clip(q[o] @ l, 0, 1), 0, 1)
    x.add_collection(PolyCollection(v[t[o]][:, :, :2], facecolors=np.repeat(c[:, None], 3, 1), edgecolors="face", linewidths=.2)); x.autoscale(); x.set_aspect("equal"); x.set_title(os.path.basename(f)[6:-4])
fig.tight_layout(); fig.savefig(sys.argv[1], dpi=75)
