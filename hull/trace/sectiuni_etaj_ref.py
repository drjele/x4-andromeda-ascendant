# usage: nt_venv/bin/python sectiuni_etaj_ref.py <ship.npz> <REFERINTA.npz> <moreno.npz> <out.png>   (2026-12-28, v350 deck) cross sections (y = const) of nava_CORP_etaj + nava_CORP
# over the two reference bodies, S and D folded on |x|, for choosing the deck guides
import sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np, trimesh
from matplotlib.collections import LineCollection
def load(f, ok): d = np.load(f, allow_pickle=True); n = [str(q) for q in np.array(d["n"])]; return trimesh.Trimesh(d["v"], d["t"][np.isin(d["o"], [i for i, q in enumerate(n) if ok(q)])], process=False)
M = [(load(sys.argv[2], lambda q: "084_D" in q), "tab:blue", "REFERINTA"), (load(sys.argv[3], lambda q: q == "Cube"), "tab:green", "moreno"), (load(sys.argv[1], lambda q: q == "nava_CORP"), "0.6", "CORP"), (load(sys.argv[1], lambda q: q == "nava_CORP_etaj"), "tab:red", "etaj")]
fig, ax = plt.subplots(3, 5, figsize=(30, 17))
for y, a in zip(range(-760, 80, 57), ax.ravel()):
    for m, c, l in M:
        if not len(m.faces): continue
        s = trimesh.intersections.mesh_plane(m, [0, 1, 0], [0, y, 0]); s = s[:, :, [0, 2]]; s[..., 0] = np.abs(s[..., 0]); a.add_collection(LineCollection(s, colors=c, lw=1.4 if c != "tab:red" else 2.2, label=l))
    a.set_title(f"y = {y}"); a.set_xlim(0, 330); a.set_ylim(-60, 230); a.set_aspect("equal"); a.grid(alpha=.3)
ax[0, 0].legend(); fig.tight_layout(); fig.savefig(sys.argv[4], dpi=50); print([(l, len(m.faces)) for m, c, l in M])
