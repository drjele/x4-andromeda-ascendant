# usage: python abateri_obiecte.py <out_dir> <base.npz> <name>=<other.npz> ...   (2026-12-11) per-object distance base -> other on the surface seen from outside:
# samples carry their own triangle (object, S/D merged); a sample is visible when it is within TOL m of the nearest surface in its CELL m pixel of a
# depth map built from DENSE base samples, in one of the 6 orthographic directions (Fable check: 12 m first-hit bins leaked buried walls) -> obiecte.md
import os
import re
import sys

import numpy as np
import trimesh

CELL, TOL, N, DENSE = (float(os.environ.get(k, d)) for k, d in (("CELL", 3), ("TOL", 1.5), ("N", 150000), ("DENSE", 6000000)))
VIEWS = ((0, 1, 2, 1), (0, 1, 2, -1), (1, 2, 0, -1), (1, 2, 0, 1), (0, 2, 1, -1), (0, 2, 1, 1))
O, B = sys.argv[1], np.load(sys.argv[2]); names = np.array([re.sub(r"_[SD]$", "", s) for s in B["n"]])
base = trimesh.Trimesh(B["v"], B["t"], process=False)


def key(p, a, b):
    return np.floor(p[:, a] / CELL).astype(np.int64) * 1000000 + np.floor(p[:, b] / CELL).astype(np.int64)


def visible(p, dense):
    m = np.zeros(len(p), bool)
    for a, b, c, s in VIEWS:
        kd = key(dense, a, b); u, inv = np.unique(kd, return_inverse=True); top = np.full(len(u), -np.inf); np.maximum.at(top, inv, s * dense[:, c])
        kp = key(p, a, b); i = np.searchsorted(u, kp); ok = (i < len(u)) & (u[np.minimum(i, len(u) - 1)] == kp)
        m[ok] |= s * p[ok, c] >= top[i[ok]] - TOL
    return m


dense, _ = trimesh.sample.sample_surface(base, int(DENSE), seed=7); p, fi = trimesh.sample.sample_surface(base, int(N), seed=3)
vis = visible(p, dense); obj = names[B["o"][fi]]; print(f"vizibile {vis.mean() * 100:.0f} %", flush=True)
rep = [f"# v347 → X pe obiecte, doar suprafața vizibilă din afară (hartă de adâncime {CELL:g} m, toleranță {TOL:g} m, {int(N)} puncte; vizibile {vis.mean() * 100:.0f} %): mediană | p90 | % sub 5 m\n"]
for arg in sys.argv[3:]:
    name, f = arg.split("="); d = np.load(f); q = trimesh.proximity.ProximityQuery(trimesh.Trimesh(d["v"], d["t"], process=False)); pv = p[vis]; dd = np.empty(len(pv))
    for i in range(0, len(pv), 20000): dd[i:i + 20000] = q.on_surface(pv[i:i + 20000])[1]
    ov = obj[vis]; rows = []
    for k in set(ov):
        x = dd[ov == k]
        if len(x) > 100: rows.append((np.median(x), f"| {k} | {np.median(x):.1f} | {np.percentile(x, 90):.1f} | {100 * (x < 5).mean():.0f} | {len(x)} |\n"))
    rep.append(f"\n## {name}  (TOT {np.median(dd):.1f} / {np.percentile(dd, 90):.1f})\n\n| obiect | med | p90 | <5 m % | puncte |\n|---|---|---|---|---|\n")
    rep += [r for _, r in sorted(rows, reverse=True)]; print(name, "gata", flush=True)
open(f"{O}/obiecte.md", "w").write("".join(rep)); print("".join(rep))
