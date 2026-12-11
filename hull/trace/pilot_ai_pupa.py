# usage: python pilot_ai_pupa.py <v347.npz> <ghidaje_ai_dedesubt.npz> <out_dir> [B.npz]   (2026-12-11, nava_AI pilot, aft end; Adrian: the raised underside fades into the
# crescent, the approved crescent itself unchanged). v347 nava_AI_S aft of YCUT (the crescent, v344 guides) kept as it is, only its underside lifted:
# each vertex moves up by lift(x, y) * fall(z), lift = the YCUT guide's lift at the same x (guide underside minus v347 underside) times a C2
# smootherstep in y, 0 at AFT0 (-578 = the crescent tip, Adrian 12-11), fall = 1 on the underside, smoothly 0 at 2 * lift above it, and never closer than 6 m to v347's roof (the roof and the
# outboard edge do not move; underside / roof envelopes from vertical rays on a DX grid).
# Cut exactly in the plane y = YCUT; with B.npz the cut rim is then snapped onto B's end guide row (ghidaje_randuri.npz next to B.npz), segment by segment between the same 4 corners, by arc length (nearest point in x-z) and the correction faded over SNAP m. Writes pupa.npz (v, t) and prints the largest move.
import os
import sys

import numpy as np
import trimesh

F347, FG, OD = sys.argv[1:4]; YCUT, DX = float(os.environ.get("YCUT", -425)), 2.0
d = np.load(F347); n = list(np.array(d["n"])); k = n.index("nava_AI_S"); G = np.load(FG)
cut = trimesh.intersections.slice_mesh_plane(trimesh.Trimesh(d["v"], d["t"][d["o"] == k], process=True), [0, -1, 0], [0, YCUT, 0]); cut.merge_vertices(digits_vertex=4); cut.update_faces(cut.nondegenerate_faces(height=1e-4)); cut.remove_unreferenced_vertices(); V = cut.vertices.copy(); T = cut.faces
YS = np.array(sorted(int(q[1:]) for q in G.files)); XS = np.arange(-600, -150, DX)


def arclen(p):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]


def columns(loop):                                                         # guide loop -> (top, bottom) per x column
    p = loop[:, [0, 2]]; c = [p[np.abs(p[:, 0] - x) < DX, 1] for x in XS]; return np.array([q.max() if len(q) else np.nan for q in c]), np.array([q.min() if len(q) else np.nan for q in c])


m = trimesh.Trimesh(d["v"], d["t"][d["o"] == k], process=False); L, B = [], []
for y in YS:                                                               # v347's own underside at the same stations (direct triangle/plane cut)
    seg = trimesh.intersections.mesh_plane(m, [0, 1, 0], [0, y, 0]); P = np.vstack(seg)[:, [0, 2]]
    b0 = np.array([P[np.abs(P[:, 0] - x) < DX, 1].min() if np.any(np.abs(P[:, 0] - x) < DX) else np.nan for x in XS]); _, b1 = columns(G[f"y{y}"])
    L.append(np.nan_to_num(np.clip(b1 - b0, 0, None))); B.append(b0)
L, B = np.array(L), np.array(B)


def interp_y(A, y):                                                        # station table (stations, XS) -> per vertex, linear in y and in x
    y = np.clip(y, YS[0], YS[-1]); i = np.clip(np.searchsorted(YS, y) - 1, 0, len(YS) - 2); f = (y - YS[i]) / (YS[i + 1] - YS[i])
    xi = np.clip((V[:, 0] - XS[0]) / DX, 0, len(XS) - 1.001); j = xi.astype(int); g = xi - j
    a = lambda r: A[r, j] * (1 - g) + A[r, np.minimum(j + 1, len(XS) - 1)] * g
    return a(i) * (1 - f) + a(i + 1) * f


A0 = float(os.environ.get("AFT0", -578)); kc = int(np.argmin(np.abs(YS - YCUT))); f = np.clip((V[:, 1] - A0) / (YCUT - A0), 0, 1); f = f ** 3 * (f * (f * 6 - 15) + 10)
xi = np.clip((V[:, 0] - XS[0]) / DX, 0, len(XS) - 1.001); j = xi.astype(int); g = xi - j; lift = f * (L[kc, j] * (1 - g) + L[kc, np.minimum(j + 1, len(XS) - 1)] * g)   # smooth in y (C2), same x
bot = interp_y(np.nan_to_num(B, nan=1e3), V[:, 1])
gx, gy = np.arange(-600, -148, DX), np.arange(-590, YCUT + DX, DX); X, Yg = np.meshgrid(gx, gy, indexing="ij")   # v347's own roof / underside envelope by vertical rays
o = np.c_[X.ravel(), Yg.ravel(), np.full(X.size, 600.0)]; loc, ir, _ = m.ray.intersects_location(o, np.tile([0, 0, -1.0], (len(o), 1)), multiple_hits=True)
top = np.full(len(o), np.nan); bo = np.full(len(o), np.nan); np.fmax.at(top, ir, loc[:, 2]); np.fmin.at(bo, ir, loc[:, 2])
from scipy.interpolate import RegularGridInterpolator
env = lambda A: RegularGridInterpolator((gx, gy), np.nan_to_num(A.reshape(X.shape), nan=np.nanmean(A)), bounds_error=False, fill_value=None)(V[:, :2])
top, bot = env(top), env(bo)
h = np.clip(1 - (V[:, 2] - bot) / np.maximum(2 * lift, 1e-6), 0, 1); fall = h * h * (3 - 2 * h)
V[:, 2] += np.minimum(lift * fall, np.maximum(0, top - 6 - V[:, 2]))      # never above the roof less 6 m: the thin crescent tip keeps its roof
if len(sys.argv) > 4:
    from scipy.spatial import cKDTree
    D = np.load(os.path.join(os.path.dirname(sys.argv[4]), "ghidaje_randuri.npz")); r0 = D["D"][np.argmin(np.abs(D["D"][:, 0, 1] - YCUT))][:, [0, 2]]; CORN = list(D["colturi"])
    SNAP = float(os.environ.get("SNAP", 25)); bm = trimesh.Trimesh(V, T, process=False); u_, c_ = np.unique(bm.edges_sorted, axis=0, return_counts=True)
    be = u_[c_ == 1]; be = be[np.all(np.abs(V[be][:, :, 1] - YCUT) < 1e-3, axis=1)]; nb = {}
    for a, b in be: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    loop = [be[0, 0]]; prev = -1                                           # the cut rim as one ordered loop
    while True:
        nx = [q for q in nb[loop[-1]] if q != prev][0]; prev = loop[-1]
        if nx == loop[0]: break
        loop.append(nx)
    loop = np.array(loop); p = V[loop][:, [0, 2]]
    if np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1]) < 0: loop, p = loop[::-1], p[::-1]
    p0 = int(np.argmax(p[:, 1])); loop, p = np.roll(loop, -p0), np.roll(p, -p0, axis=0); wall = p[:, 0] > p[:, 0].max() - 15
    cs = [0, int(np.argmin(p[:, 0])), int(np.argmin(p[:, 1])), int(np.where(wall)[0][np.argmin(p[wall, 1])]), len(p)]; assert cs == sorted(cs), cs
    tc = CORN + [len(r0)]; rr = np.vstack([r0, r0[:1]]); pp = np.vstack([p, p[:1]]); dr = np.zeros((len(p), 2))
    for i in range(4):                                                     # same 4 corners on both rims, each segment mapped by its arc-length fraction (order kept, nothing collapses)
        sp = arclen(pp[cs[i]:cs[i + 1] + 1]); sr = arclen(rr[tc[i]:tc[i + 1] + 1]); f_ = sp[:-1] / sp[-1] * sr[-1]
        tgt = np.c_[np.interp(f_, sr, rr[tc[i]:tc[i + 1] + 1, 0]), np.interp(f_, sr, rr[tc[i]:tc[i + 1] + 1, 1])]; dr[cs[i]:cs[i + 1]] = tgt - p[cs[i]:cs[i + 1]]
    from scipy.spatial import cKDTree
    near = cKDTree(p).query(V[:, [0, 2]])[1]; w = np.clip(1 - (YCUT - V[:, 1]) / SNAP, 0, 1); w = w * w * (3 - 2 * w)
    V[:, [0, 2]] += dr[near] * w[:, None]; print("lipit pe B: corectie max", round(float(np.linalg.norm(dr, axis=1).max()), 2), "m")
fm = trimesh.Trimesh(V, T, process=False); trimesh.repair.fill_holes(fm); V, T = fm.vertices, fm.faces   # two 3-edge holes on the body wall inherited from v347
np.savez(f"{OD}/pupa.npz", v=V, t=T); print("GATA pupa", len(T), "triunghiuri, urcat max", round(float((lift * fall).max()), 1), "m")
