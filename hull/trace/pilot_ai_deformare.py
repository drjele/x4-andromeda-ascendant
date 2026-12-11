# usage: .temp/venv_occt/bin/python pilot_ai_deformare.py <nava.npz> <B.npz> <ghidaj_deschidere.npz> <out.npz>   (2026-12-11, nava_AI; Adrian: "deformez
# suprafața v347": no stitched pieces, v347's own AI surface, only its underside raised, smooth in x and y, onto the guide surface B as the target)
# Lift field L(x, y) on a DX grid (ship-local, S half): YB0..YB1 = B's lowest surface minus AI's lowest surface (vertical rays, >= 0); aft of YB0 the YB0
# column faded by a C2 smootherstep to 0 at the crescent tip YTIP (Adrian 12-11); forward of YB1 faded to 0 over FWD m; inside the U opening the lift and the underside level
# are taken from just outside (the rim and the lower walls rise, the hangar ceiling far above does not); faded to 0 over FE m at the wing's plan outline; L smoothed (gaussian SIG cells). Each vertex of nava_AI_S moves up by
# L * fall(z), fall = 1 on the underside and smoothly 0 at 2 L above it, never closer than 6 m to the roof. nava_AI_D = the S result mirrored.
# Writes out.npz with v, t for nava_AI_S and nava_AI_D (keys v_S, t_S, v_D, t_D) and prints the largest move.
import os
import sys

import numpy as np
import trimesh
from matplotlib.path import Path
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter

FN, FB, FU, OUT = sys.argv[1:5]; E = lambda k, d: float(os.environ.get(k, d))
DX, YTIP, YB0, YB1, FWD, SIG = E("DX", 2), E("YTIP", -578), E("YB0", -425), E("YB1", -200), E("FWD", 80), E("SIG", 2)
d = np.load(FN); n = list(np.array(d["n"])); ai = trimesh.Trimesh(d["v"], d["t"][d["o"] == n.index("nava_AI_S")], process=False); ai.remove_unreferenced_vertices()
B = trimesh.Trimesh(np.load(FB)["v"], np.load(FB)["t"], process=False); U = np.load(FU)["deschidere"][:, :2]
gx, gy = np.arange(-600, -148, DX), np.arange(YTIP - 4, 200, DX); X, Y = np.meshgrid(gx, gy, indexing="ij")


def low_high(m):                                                           # lowest / highest surface z per grid cell (vertical rays)
    o = np.c_[X.ravel(), Y.ravel(), np.full(X.size, 600.0)]; loc, ir, _ = m.ray.intersects_location(o, np.tile([0, 0, -1.0], (len(o), 1)), multiple_hits=True)
    lo = np.full(len(o), np.nan); hi = np.full(len(o), np.nan); np.fmin.at(lo, ir, loc[:, 2]); np.fmax.at(hi, ir, loc[:, 2]); return lo.reshape(X.shape), hi.reshape(X.shape)


a_lo, a_hi = low_high(ai); b_lo, _ = low_high(B)
L = np.where((Y >= YB0 + 4) & (Y <= YB1 - 4), np.clip(np.nan_to_num(b_lo - a_lo, nan=0), 0, None), 0.0)
j0, j1 = int(np.argmax(gy >= YB0 + 4)), int(np.where(gy <= YB1 - 4)[0][-1]);   # 4 m inside B: rays on its very edge miss it
s5 = lambda t: t ** 3 * (t * (t * 6 - 15) + 10)
aft = Y < YB0 + 4; L[aft] = (L[:, [j0]] * np.ones_like(L))[aft] * s5(np.clip((Y[aft] - YTIP) / (YB0 + 4 - YTIP), 0, 1))
fw = Y > YB1 - 4; L[fw] = (L[:, [j1]] * np.ones_like(L))[fw] * (1 - s5(np.clip((Y[fw] - YB1 + 4) / FWD, 0, 1)))
inU = Path(np.vstack([U, U[:1]])).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
from scipy.ndimage import distance_transform_edt
fill = lambda A, bad: A[tuple(distance_transform_edt(bad, return_distances=False, return_indices=True))]   # each bad cell takes its nearest good cell
wing = ~np.isnan(a_lo); L = fill(np.where(inU, 0, L), inU | ~wing)       # inside the U the rays hit the hangar ceiling: lift and underside level come from just outside
a_lo = np.where(inU, fill(np.nan_to_num(a_lo), inU | ~wing), a_lo)        # so the rim and the walls' lower part rise with the underside, the ceiling (far above) stays
edge = distance_transform_edt(wing) * DX; L = gaussian_filter(L, SIG) * s5(np.clip(edge / E("FE", 25), 0, 1))   # faded to 0 over FE m at the wing's plan outline (outer edges keep their shape)
itp = lambda A, p: RegularGridInterpolator((gx, gy), np.nan_to_num(A, nan=np.nanmean(A)), bounds_error=False, fill_value=0)(p)
V = ai.vertices.copy(); lift, bot, top = itp(L, V[:, :2]), itp(a_lo, V[:, :2]), itp(a_hi, V[:, :2])
h = np.clip(1 - (V[:, 2] - bot) / np.maximum(2 * lift, 1e-6), 0, 1); dz = np.minimum(lift * h * h * (3 - 2 * h), np.maximum(0, top - 6 - V[:, 2])); V[:, 2] += dz
np.savez(OUT[:-4] + "_lift.npz", gx=gx, gy=gy, L=L)                         # the same lift as a grid, for the generator (nava_neteda8.py LIFT=)
np.savez(OUT, v_S=V, t_S=ai.faces, v_D=V * [-1, 1, 1], t_D=ai.faces[:, ::-1]); print("GATA deformare: urcat max", round(float(dz.max()), 1), "m, vârfuri mutate", int((dz > .05).sum()), "din", len(V))
