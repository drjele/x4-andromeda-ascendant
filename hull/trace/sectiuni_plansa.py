# Sheet of the sections from sectiuni_zona.py: one panel per station, REFERINTA black, ship block red, equal axes in metres, grid 25 m.
# Usage: python sectiuni_plansa.py <sections.npz> <out.png> [title]
import sys, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
AXN = __import__('os').environ.get('AX', 'y'); HX = 'y' if AXN == 'x' else 'x'   # AX=x: sections x = const, horizontal axis y
z = np.load(sys.argv[1]); ys = sorted({int(k.split("_")[1]) for k in z.files}, reverse=True); n = len(ys); c = 4; r = (n + c - 1) // c
fig, ax = plt.subplots(r, c, figsize=(6 * c, 5 * r), squeeze=False)
for a, y in zip(ax.flat, ys):
    for k, col, lw in (("ref", "k", .6), ("nava", "r", .9)):
        s = z.get(f"{k}_{y}")
        if s is not None and len(s): a.add_collection(LineCollection(s, colors=col, linewidths=lw))
    a.autoscale(); a.set_aspect("equal"); a.set_title(f"{AXN} = {y} m   (negru REFERINTA, roșu nava)"); a.grid(True, lw=.3); a.set_xlabel(HX); a.set_ylabel("z")
    a.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(50)); a.yaxis.set_major_locator(matplotlib.ticker.MultipleLocator(50))
for a in ax.flat[n:]: a.axis("off")
fig.suptitle(sys.argv[3] if len(sys.argv) > 3 else "secțiuni"); fig.tight_layout(); fig.savefig(sys.argv[2], dpi=110); print("PLANSA", sys.argv[2])
