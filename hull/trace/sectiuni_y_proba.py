# usage: nt_venv/bin/python sectiuni_y_proba.py <out.png> <ref.npz> <y,y,...> <probe.npz> ...   (2026-12-28, v350) y-sections of box probes (proba_hangar.py) over the REFERINTA body, |x|
import sys, numpy as np, trimesh, os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
d = np.load(sys.argv[2], allow_pickle=True); n = [str(q) for q in np.array(d["n"])]; v, t, o = d["v"], d["t"], d["o"]; t = t[np.isin(o, [i for i, q in enumerate(n) if "084_D" in q])]
t = t[(v[t][:, :, 1].min(1) < -400)]; M = [("REFERINTA", trimesh.Trimesh(v, t, process=False))]
for f in sys.argv[4:]: z = np.load(f); M.append((os.path.basename(f)[2:-4], trimesh.Trimesh(z["v"], z["t"], process=False)))
Y = [float(q) for q in sys.argv[3].split(",")]; fig, ax = plt.subplots(2, (len(Y) + 1) // 2, figsize=(26, 15)); C = ["k", "tab:red", "tab:orange", "tab:green", "tab:blue", "tab:purple"]
for y, a in zip(Y, ax.ravel()):
    for (l, m), c in zip(M, C): s = trimesh.intersections.mesh_plane(m, [0, 1, 0], [0, y, 0])[:, :, [0, 2]].copy(); s[..., 0] = np.abs(s[..., 0]); a.add_collection(LineCollection(s, colors=c, lw=1.8, label=l))
    a.set_title(f"y = {y:g}"); a.set_xlim(0, 330); a.set_ylim(-80, 230); a.set_aspect("equal"); a.grid(alpha=.3)
ax.ravel()[0].legend(fontsize=16); fig.tight_layout(); fig.savefig(sys.argv[1], dpi=60)
