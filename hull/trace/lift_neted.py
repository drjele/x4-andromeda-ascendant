# usage: .temp/nt_venv/bin/python lift_neted.py <lift.npz> <ghidaj_deschidere.npz> <out_lift.npz>   env GROW=8 AFT=2 YC=-421 [AFT=3 BASE=<proba fara lift> K=40 RW=100 REF= PREV=]
# (2026-12-28, v349) the LIFT table of pilot_ai_deformare.py without its ridges: the inside of the U (grown by GROW m), which was filled with the
# nearest cell, is solved again as a thin plate (biharmonic) from the values around it, so the lip keeps its lift and slope; aft of YC
# (the crescent) the YC column is faded to 0 with a C2 step over the whole way to the trailing edge (AFT=1) or to the tip, y -578 (AFT=2, chosen: no hollow before the edge). Prints the largest slope step between neighbouring cells, before / after.
import os, sys
import numpy as np
import scipy.sparse as sp
from matplotlib.path import Path
from scipy.ndimage import binary_dilation, gaussian_filter1d
from scipy.sparse.linalg import spsolve

FL, FU, OUT = sys.argv[1:4]; E = lambda k, d: float(os.environ.get(k, d))
z = np.load(FL); gx, gy, L0 = z["gx"], z["gy"], z["L"]; dx = gx[1] - gx[0]; X, Y = np.meshgrid(gx, gy, indexing="ij")
U = np.load(FU)["deschidere"][:, :2]; inU = Path(np.vstack([U, U[:1]])).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
bad = binary_dilation(inU, iterations=int(round(E("GROW", 8) / dx))); m, n = L0.shape
D = lambda k: sp.diags([np.ones(k - 1), np.r_[-1, -2 * np.ones(k - 2), -1], np.ones(k - 1)], [-1, 0, 1]); lap = sp.kron(D(m), sp.eye(n)) + sp.kron(sp.eye(m), D(n)); A = (lap.T @ lap).tocsr()
i, o = np.where(bad.ravel())[0], np.where(~bad.ravel())[0]; L = L0.copy().ravel(); L[i] = spsolve(A[i][:, i].tocsc(), -A[i][:, o] @ L[o]); L = np.clip(L.reshape(m, n), 0, None)
s5 = lambda t: t ** 3 * (t * (t * 6 - 15) + 10); AFT, YC, YTIP = int(E("AFT", 2)), E("YC", -421), -578.0
tc = np.clip((-gx - 200) / 290, 0, 1); yt = -580 + 145 * tc - 20 * np.sin(np.pi * tc)     # the approved trailing edge (nava_neteda8.py GAI: G_TE0, G_TE1, G_TEB, G_A0, G_A1)
col = gaussian_filter1d(L[:, np.argmin(np.abs(gy - YC))], 4); y0 = yt if AFT == 1 else np.full(len(gx), YTIP)
S = col[:, None] * s5(np.clip((Y - y0[:, None]) / np.maximum(YC - y0, 20)[:, None], 0, 1)); w = s5(np.clip((YC - Y) / 24, 0, 1))
S2 = S
if AFT == 3:                                                               # the underside held level from YC until it meets the unlifted tip curve (BASE), joined over K m; REF = a probe made with the previous table (PREV) corrects it
    from scipy.interpolate import griddata
    from scipy.ndimage import gaussian_filter
    def low(f): q = np.load(f); k = (q["g"][:, 2] < -.12) & (q["v"][:, 1] < -392); P = q["v"][k] * [-1, 1, 1]; a, b = griddata(P[:, :2], P[:, 2], (X, Y)), griddata(P[:, :2], P[:, 2], (X, Y), method="nearest"); return np.where(np.isnan(a), b, a), ~np.isnan(a)
    b0, ok = low(os.environ["BASE"]); lev = gaussian_filter1d((b0 + L)[:, np.argmin(np.abs(gy - YC))], 4)[:, None]; k = E("K", 40); h = np.clip(k - np.abs(lev - b0), 0, None) / k; T = np.maximum(lev, b0) + h ** 3 * k / 6 * np.clip(col / 12, 0, 1)[:, None]; S = T - b0
    if os.environ.get("REF"): S = np.load(os.environ["PREV"])["L"] + np.where(ok, T - low(os.environ["REF"])[0], 0)
    S = gaussian_filter(np.clip(S, 0, None), 3) * s5(np.clip(col / 3, 0, 1))[:, None]; q = s5(np.clip((YC - Y) / E("RW", 100), 0, 1)); S = S2 * (1 - q) + S * q   # entered over RW m from the AFT=2 form, no step at YC
L = (L * (1 - w) + S * w) * s5(np.clip((Y - YTIP) / 40, 0, 1))                 # exactly 0 at the approved tip
def step(T): g = [np.degrees(np.arctan(np.diff(T, axis=k) / dx)) for k in (0, 1)]; return [float(np.abs(np.diff(q, axis=k)).max().round(1)) for k, q in enumerate(g)]
print("celule refacute", len(i), "| salt de panta max (grade, x / y):", step(L0), "->", step(L), "| L max", L0.max().round(1), "->", L.max().round(1), "| in afara U-ului si a semilunii schimbat max", np.abs(L - L0)[~bad & (w == 0)].max().round(3))
np.savez(OUT, gx=gx, gy=gy, L=L)
