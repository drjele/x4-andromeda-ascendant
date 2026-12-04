# usage: python ghidaje_ai.py <out_dir> [sections.npz]   env TE0=-580 TE1=-435 TEB=20 A0=200 A1=490 LK=0.4 (roof rounding, of the thickness) LB=1.1 (underside sweep) ZK=0.6 NE=2.4
# Guides for the aft end of the lower wing (12-04 round, Adrian: "first the guides, clean them, then rebuild the wings"): seen from above
# the trailing edge one crescent arc from the body (A0) to the lower arm (A1), bowed aft by TEB; in each x = const plane the aft closure a
# quarter super-ellipse from the roof through the rounded tip to the underside (exponent NE, length LK of the thickness, tip at ZK of the
# height). S half (x < 0); D is its mirror. Writes ghidaje_ai.npz (polylines) and ghidaje_ai.png (plan + sections over the current ship).
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from scipy.interpolate import PchipInterpolator
OD = sys.argv[1]; E = lambda k, d: float(os.environ.get(k, d)); TE0, TE1, TEB, A0, A1, LK, ZK, NE = (E(k, d) for k, d in (("TE0", -580), ("TE1", -435), ("TEB", 20), ("A0", 200), ("A1", 490), ("LK", .4), ("ZK", .6), ("NE", 2.4))); LB = E("LB", 1.1)
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
def cv(d, sig=35):                                                             # the builder's curve(): the guides use the same wing roof / underside
    x = np.array(sorted(d)); f = PchipInterpolator(x, [d[k] for k in x]); s = np.arange(x[0] - 200, x[-1] + 201, 2.0); v = gaussian_filter1d(f(np.clip(s, x[0], x[-1])), sig / 2, mode="nearest")
    h = CubicSpline(s[::3], v[::3]); return lambda t: h(np.clip(t, s[0], s[-1] - 6))
at = cv({160: 174, 200: 158, 250: 135, 310: 97, 370: 48, 430: -5, 490: -66, 540: -128, 580: -174, 640: -228}, 40); ab = cv({160: -74, 250: -74, 310: -74, 370: -86, 430: -122, 490: -180, 540: -222, 580: -246, 640: -280}, 30)
te_c = lambda a: (lambda t: TE0 + (TE1 - TE0) * t - TEB * np.sin(np.pi * t))(np.clip((a - A0) / (A1 - A0), 0, 1))
G = {}; A = np.linspace(A0, A1, 60); G["plan"] = np.c_[-A, te_c(A), np.full_like(A, 0.0)]
ST = [240, 300, 360, 420, 480]
for a in ST:
    t, b = float(at(a)), float(ab(a)); H = t - b; zc = b + ZK * H; yt = te_c(a); th = np.linspace(0, np.pi, 80); Lq = np.where(th < np.pi / 2, LK * H, LB * H)
    ys = yt + Lq - Lq * np.abs(np.sin(th)) ** (2 / NE); zs = zc + np.where(th < np.pi / 2, t - zc, zc - b) * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** (2 / NE)
    G[f"x{a}"] = np.c_[np.full_like(ys, -a), ys, zs]
np.savez(f"{OD}/ghidaje_ai.npz", **G)
fig, ax = plt.subplots(1, len(ST) + 1, figsize=(5 * (len(ST) + 1), 5))
p = G["plan"]; ax[0].plot(p[:, 0], p[:, 1], "b", lw=2); ax[0].set_title("plan (de sus): muchia din spate AI_S"); ax[0].set_aspect("equal"); ax[0].grid(lw=.3); ax[0].set_xlabel("x"); ax[0].set_ylabel("y")
S = np.load(sys.argv[2]) if len(sys.argv) > 2 else None
for k, a in enumerate(ST, 1):
    g = G[f"x{a}"]; q = ax[k]
    if S is not None and f"nava_-{a}" in S.files: q.add_collection(LineCollection(S[f"nava_-{a}"], colors="r", linewidths=.8))
    if S is not None and f"ref_-{a}" in S.files: q.add_collection(LineCollection(S[f"ref_-{a}"], colors="k", linewidths=.5))
    q.plot(g[:, 1], g[:, 2], "b", lw=2); q.autoscale(); q.set_aspect("equal"); q.grid(lw=.3); q.set_title(f"x = -{a}: albastru ghidaj, roșu nava, negru REF"); q.set_xlabel("y"); q.set_ylabel("z")
fig.tight_layout(); fig.savefig(f"{OD}/ghidaje_ai.png", dpi=100); print("GHIDAJE", list(G), OD)
