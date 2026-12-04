# The hangar decks (asked 2026-11-29: "the hangars have no decks inside"): the reference has 4 plates across each hangar mouth (R062 115,
# R073 112, Plane.009, Plane.010; z -34, -11, 12, 34, 6 m thick). Per level, the hangar air at that height (not inside AI / H / CORP / etaj /
# BJ / AS, with the hangar roof above and floor below) on a 0.5 m grid, the region connected to a seed deep in the hangar, its front set back
# SB m from where the roof ends; the outline smoothed (gaussian SIG m) and pushed EMB m into the walls so the plate meets them without a slit.
# Usage: python h_etaje.py <h_dump.npz> <out.npz>   env Z=-34,-11,12,34 SB=6 SIG=6 EMB=1.0
import sys, os, numpy as np, trimesh
from scipy import ndimage
from skimage import measure
from matplotlib.path import Path
Zd = np.load(sys.argv[1]); OUT = sys.argv[2]; LV = [float(q) for q in os.environ.get("Z", "-34,-11,12,34").split(",")]; SB = float(os.environ.get("SB", 6)); SIG = float(os.environ.get("SIG", 6)); EMB = float(os.environ.get("EMB", 1.0)); G = float(os.environ.get("G", 1.0))
M = lambda n: trimesh.Trimesh(Zd[n + "|v"], Zd[n + "|t"], process=False)
SOL = [M(n) for n in ("nava_H_S", "nava_AI_S", "nava_CORP", "nava_CORP_etaj")]
ROOF = trimesh.util.concatenate([M("nava_H_S"), M("nava_AI_S")])
xs = np.arange(-470, -170, G); ys = np.arange(-400, float(os.environ.get("YMAX", 320)), G); X, Y = np.meshgrid(xs, ys, indexing="ij"); R = {}
for z in LV:
    P = np.c_[X.ravel(), Y.ravel(), np.full(X.size, z)]; solid = np.zeros(len(P), bool)
    for m in SOL:                                                            # inside = odd number of section loops around the point
        s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1]); cnt = np.zeros(len(P), int)
        for e in ([] if s is None else s.discrete): cnt += Path(e[:, :2]).contains_points(P[:, :2])
        solid |= cnt % 2 == 1
    up = np.zeros(len(P), bool); q = np.where(~solid)[0]; up[q] = ROOF.ray.intersects_any(P[q], np.tile([0, 0, 1.], (len(q), 1))); air = (~solid & up).reshape(X.shape)
    lab, _ = ndimage.label(air); seed = lab[np.argmin(abs(xs + 300)), np.argmin(abs(ys + 200))]
    if seed == 0: print("ETAJ", z, "samanta in afara aerului hangarului"); continue
    reg = lab == seed; front = ndimage.binary_erosion(reg, iterations=int(SB / G), border_value=0) | ndimage.binary_dilation(solid.reshape(X.shape), iterations=int(SB / G) + 2)
    reg = reg & front; reg = ndimage.binary_dilation(reg, iterations=int(EMB / G)) & (reg | solid.reshape(X.shape))   # into the walls only, never into open air
    f = ndimage.gaussian_filter(reg.astype(float), SIG / G); c = max(measure.find_contours(f, .5), key=len); c = np.c_[xs[0] + c[:, 0] * G, ys[0] + c[:, 1] * G]
    a = np.sum(c[:-1, 0] * c[1:, 1] - c[1:, 0] * c[:-1, 1]) / 2; R[f"z{z:g}"] = c[:-1] if a > 0 else c[-2::-1]
    print(f"ETAJ z {z:g}: arie {abs(a):.0f} m2, x {c[:, 0].min():.0f}..{c[:, 0].max():.0f}, y {c[:, 1].min():.0f}..{c[:, 1].max():.0f}, {len(c)} puncte")
np.savez(OUT, **R)
