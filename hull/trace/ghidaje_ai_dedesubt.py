# usage: python ghidaje_ai_dedesubt.py <out_dir> <v347.npz> <REFERINTA.npz> <moreno.npz>   (2026-12-11, nava_AI pilot; Adrian: "dedesubtul după referințe")
# Profile guides of nava_AI_S in y = const planes over the stretch without the hangar cavity (Y0..Y1): the roof is v347's (it matches the references);
# the underside between the two ends is ONE circular arc fitted to the reference bodies' underside (REFERINTA R001 084_D + moreno Cube, no decorations),
# the arc's centre / radius smoothed across the stations, joined back into v347's underside over EDGE m outboard and EDGR m into the body joint (C2).
# Aft: between AFT0 and AFT1 the AFT1 station's lift is faded in (smoothstep) across the crescent (Adrian 12-11).
# Adrian 12-11: the closed hangar cavity behind the U opening goes away, so each profile is ONE outer loop (roof + arc), no inner loop. Writes
# ghidaje_ai_dedesubt.npz (key y<station>: closed planar loop, S half), ghidaje_ai_dedesubt.png (per station: v347, references, proposed guide).
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter1d

OD, F347, FREF, FMOR = sys.argv[1:5]; E = lambda k, d: float(os.environ.get(k, d))
YS = np.arange(E("Y0", -500), E("Y1", -199), E("DY", 25)); EDGE, EDGR, DX, BAND, LEAD = E("EDGE", 45), E("EDGR", 80), E("DX", 2), E("BAND", 45), E("LEAD", 60)   # EDGR: long C2 run into the body joint (no hook)


def body(f, names):
    d = np.load(f); n = np.array(d["n"]); return trimesh.Trimesh(d["v"], d["t"][np.isin(n[d["o"]], names)], process=False)


def pts(m, y):                                                             # direct triangle/plane segments (trimesh.section dropped reference faces)
    seg = trimesh.intersections.mesh_plane(m, [0, 1, 0], [0, y, 0]); return np.zeros((0, 2)) if not len(seg) else np.vstack(seg)[:, [0, 2]]


def circle(p):                                                             # algebraic (Kasa) fit; the branch (above / below the centre) is the one the points lie on
    A = np.c_[2 * p, np.ones(len(p))]; b = (p ** 2).sum(1); c = np.linalg.lstsq(A, b, rcond=None)[0]; return c[0], c[1], np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2), np.sign(np.median(p[:, 1] - c[1]))


ai = body(F347, ["nava_AI_S"]); refs = body(FREF, ["R001 084_D"]), body(FMOR, ["Cube"]); ST = []
for y in YS:
    P = pts(ai, y); x0, x1 = P[:, 0].min(), P[:, 0].max(); xs = np.arange(np.ceil(x0), np.floor(x1) + 1e-9, DX)
    col = [P[np.abs(P[:, 0] - x) < DX, 1] for x in xs]; top = np.array([c.max() if len(c) else np.nan for c in col]); bot = np.array([c.min() if len(c) else np.nan for c in col])
    R = np.vstack([pts(r, y) for r in refs]); u = []
    for x, b, t in zip(xs, bot, top):                                      # reference underside: the lowest reference point under the roof, within BAND of ours
        if np.isnan(b) or x < x0 + LEAD or x > x1 - 8: continue
        c = R[(np.abs(R[:, 0] - x) < DX) & (R[:, 1] > b - 20) & (R[:, 1] < b + BAND) & (R[:, 1] < t - 20), 1]
        if len(c): u.append((x, c.min()))
    ST.append(dict(y=y, xs=xs, top=top, bot=bot, R=R, u=np.array(u), fit=circle(np.array(u)) if len(u) > 10 else None, P=P))
ok = np.array([s["fit"] is not None for s in ST]); F = np.array([s["fit"] if s["fit"] is not None else (np.nan,) * 4 for s in ST])
for j in range(3):                                                         # smooth centre / radius across the stations (no jumps from station to station)
    F[ok, j] = gaussian_filter1d(F[ok, j], 1.2, mode="nearest")
A0, A1 = E("AFT0", -500), E("AFT1", -425)                                 # Adrian 12-11: the raised underside fades into the crescent, 0 at AFT0 (approved tip untouched), full at AFT1
kr = int(np.argmin(np.abs(YS - A1))); LIFT = {}
G = {}; fig, ax = plt.subplots(2, (len(ST) + 1) // 2, figsize=(6.5 * ((len(ST) + 1) // 2), 13), facecolor="white"); ax = ax.ravel()
for k in [kr] + [i for i in range(len(ST)) if i != kr]:                  # the AFT1 station first: its lift feeds the crescent stations
    s = ST[k]; xs, top, bot = s["xs"], s["top"], s["bot"]; keep = ~np.isnan(top) & ~np.isnan(bot); nb = bot.copy()
    if ok[k] and not A0 <= s["y"] < A1:
        cx, cz, r, sg = F[k]; arc = cz + np.sign(sg) * np.sqrt(np.maximum(r * r - (xs - cx) ** 2, 0)); wl = np.clip((xs - xs[keep][0] - LEAD + EDGE) / EDGE, 0, 1); wr = np.clip((xs[keep][-1] - xs) / EDGR, 0, 1)
        w = np.minimum(wl * wl * (3 - 2 * wl), wr ** 3 * (wr * (wr * 6 - 15) + 10)); nb = np.where(np.abs(xs - cx) < r, bot + w * (arc - bot), bot); nb = np.minimum(np.maximum(nb, bot), top - 6)
    if A0 <= s["y"] < A1:                                                  # crescent stretch: the AFT1 station's lift, mapped across the underside (outboard lower corner -> body wall), faded
        rx, rl = LIFT[kr]; lo = xs[keep][np.argmin(bot[keep])]; xn = (xs - lo) / (xs[keep][-1] - lo); f = np.clip((s["y"] - A0) / (A1 - A0), 0, 1); f = f * f * (3 - 2 * f)
        nb = np.minimum(bot + f * np.where(xn >= 0, np.interp(xn, rx, rl, left=0, right=0), 0), top - 6)
    if k == kr: LIFT[kr] = ((xs[keep] - xs[keep][np.argmin(bot[keep])]) / (xs[keep][-1] - xs[keep][np.argmin(bot[keep])]), (nb - bot)[keep])
    loop = np.vstack([np.c_[xs[keep], top[keep]], np.c_[xs[keep], nb[keep]][::-1]]); G[f"y{int(s['y'])}"] = np.c_[loop[:, 0], np.full(len(loop), s["y"]), loop[:, 1]]
    x = ax[k]; x.plot(s["R"][:, 0], s["R"][:, 1], ".", ms=1.2, color="#1f6fd1"); x.plot(s["P"][:, 0], s["P"][:, 1], ".", ms=1, color="#ff7f0e")
    if len(s["u"]): x.plot(s["u"][:, 0], s["u"][:, 1], "x", ms=3, color="#2ca02c")
    x.plot(np.r_[loop[:, 0], loop[0, 0]], np.r_[loop[:, 1], loop[0, 1]], color="k", lw=2)
    lift = (nb - bot)[keep]; x.set_xlim(xs[0] - 40, xs[-1] + 40); x.set_ylim(-230, 230); x.set_aspect("equal"); x.grid(alpha=.3)
    x.set_title(f"y = {int(s['y'])}: urcat max {lift.max():.0f} m" + (f", arc R {F[k, 2]:.0f}" if ok[k] else ", fără arc"), fontsize=12)
for j in range(len(ST), len(ax)): ax[j].axis("off")
fig.suptitle("Ghidaje propuse nava_AI_S (negru): acoperișul v347 (portocaliu), dedesubtul = un arc potrivit pe corpurile referințelor (albastru; x verzi = punctele folosite), racordat în v347 la capete", fontsize=15)
fig.tight_layout(); fig.savefig(f"{OD}/ghidaje_ai_dedesubt.png", dpi=55); np.savez(f"{OD}/ghidaje_ai_dedesubt.npz", **G); print("GATA", len(G), "statii")
