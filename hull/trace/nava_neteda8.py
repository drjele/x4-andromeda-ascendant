# The missing components as smooth, decoration-free surfaces in the confirmed ship's frame (S half, mirrored): the arm BS + BJ is one
# sweep that starts as the confirmed arm row by row (tube) and turns into a flat bar; CORP and the deck (etaj) are sections of rounded
# half-planes whose sizes run smoothly along y; AI, AS, PI + ARCU are smooth solids that carry the tangent blend to their neighbours, so
# the neighbours stay untouched. Implicit pieces are meshed at CELL m and every vertex put exactly on the surface.
# Second variant (on v289): the hangar ceiling (brow) belongs to AI, deep hangars tapering to the hull, softer joints, BJ blended into BF.
# Third variant (on v290): AS flares into BS from below, lips and roots tangent, the roof follows the deck, normals from the surfaces themselves.
# Fourth variant (on v291): BF and BJ run into one blunt rounded tip with a common blend; the deck never wider than the hull (the rest is AI).
# Fifth: the forms of v293 as closed solids (inner walls on the borders, 1 m under the skin, stitched), parts joined ring to ring.
# Sixth (on V1): the arm tip as neck, bulb and cone (between the confirmed arm and the reference R004 022_S), everything else as V1.
# Seventh: the rear arm a straight taper from PS (one way, thick to thin), BJ enters the bulb at full size, blue nacelles on ARCU and PI.
# Eighth (2026-12-03, closer to the series): hard-surface stern and hangars - the same tables, but the rounding radii of CORP / etaj aft of
# y STERN scaled by HARD (chamfered edges instead of soft blends), the hangar cut by HH, the AI | hull joint along the hangars by HJ.
# Usage: python nava_neteda8.py <dir with npz>  -> neteda5.npz (v__<piece>, f__<piece>)   env HARD=0.15 STERN=-560 HMIN=3 HJ=1 HJW=20 (AI | hull joint factor in the hangar band, ramp half width) REC_DEP=0 REC_RIM=25 (stern recess) HH=1 (hangar cut radii factor; < 1 left fans in AI on 12-03) KPI=62 (PI | BJ blend) ES_H=0 ES_Z0=90 ES_L=85 ES_A=0.25 KEC=32 KAIR=0 (aft deck|hull blend, aft AI|body joint) EW=0 (1: deck wider aft, REFERINTA) EU=0 EZB=30 EP=4 EB=0 EC=0.3 EY0=470 (EB=1: bulging sides, widest at base+EC*height; U blended in from y -EY0 aft) (1: aft deck section an upside-down U, base z EZB, superellipse power EP) EAFT=0 (1: rounder deck aft) TE_EXT=0 (AI root trailing edge aft, m) HEND=372 (hangar aft end, -y) (deck rear taper: top z = Z0 - A|x| + H sqrt((y+785)/L); H=60 matches REFERINTA)
import sys, numpy as np
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
import os
D = sys.argv[1]; CELL = 3.0; OUT = {}; HARD, STERN, HMIN, HJ = (float(os.environ.get(k, d)) for k, d in (("HARD", .15), ("STERN", -560), ("HMIN", 3), ("HJ", 1))); HJW = float(os.environ.get("HJW", 20)); REC_DEP, REC_RIM = float(os.environ.get("REC_DEP", 0)), float(os.environ.get("REC_RIM", 25)); HH = float(os.environ.get("HH", 1)); EW = float(os.environ.get("EW", 0)); EU, EZB, EP = (float(os.environ.get(k, d)) for k, d in (("EU", 0), ("EZB", 30), ("EP", 4))); EB, EC, EY0 = (float(os.environ.get(k, d)) for k, d in (("EB", 0), ("EC", .3), ("EY0", 470))); EPU = float(os.environ.get("EPU", 2.5)); TEZ = float(os.environ.get("TEZ", 0)); ESE = float(os.environ.get("ESE", 0)); ECR = float(os.environ.get("ECR", 0)); EUS = int(os.environ.get("EUS", 0)); EUH, GC0, GS = (float(os.environ.get(k, d)) for k, d in (("EUH", 0), ("GC0", 230), ("GS", .3))); EAFT, TE_EXT, HEND = float(os.environ.get("EAFT", 0)), float(os.environ.get("TE_EXT", 0)), -float(os.environ.get("HEND", 372)); ES_Z0, ES_H, ES_L, ES_A = (float(os.environ.get(k, d)) for k, d in (("ES_Z0", 90), ("ES_H", 0), ("ES_L", 85), ("ES_A", .25)))
def curve(d, sig=35):                                                       # smooth function through a table (monotone, then softened)
    x = np.array(sorted(d)); f = PchipInterpolator(x, [d[k] for k in x]); s = np.arange(x[0] - 200, x[-1] + 201, 2.0); v = f(np.clip(s, x[0], x[-1])); v = gaussian_filter1d(v, sig / 2, mode="nearest")
    h = CubicSpline(s[::3], v[::3]); return lambda t: h(np.clip(t, s[0], s[-1] - 6))                     # cubic, so the normals have no steps
def smax(p, q, k): h = np.maximum(k - np.abs(p - q), 0) / k; return np.maximum(p, q) + h * h * k / 4
def smin(p, q, k): return -smax(-p, -q, k)
def smin3(p, q, k): h = np.maximum(k - np.abs(p - q), 0) / k; return np.minimum(p, q) - h ** 3 * k / 6   # C2 blend (12-04 round): no curvature jump at the fillet's edge, the C1 one showed a swirl
# --- arm: BS (confirmed rows) -> BJ
d = np.load(f"{D}/ASAMBLAT_NOU.npz"); n = list(d["n"]); V = d["v"][np.unique(d["t"][d["o"] == n.index("an_brat_spate_S")])]
G = V[:1288 * 96].reshape(1288, 96, 3) * [-1, 1, 1]; C = G.mean(1)
yv = C[:, 1]; up_ = (yv > -520) & (C[:, 2] > 250); lat = np.array([g_[:, 0].min() for g_ in G]), np.array([g_[:, 0].max() for g_ in G]); ye = -440.0; q0, q1 = [np.interp(-ye, -yv[up_], e_[up_]) for e_ in lat]; sl = [(np.interp(460, -yv[up_], e_[up_]) - np.interp(420, -yv[up_], e_[up_])) / 40 for e_ in lat]
ks = np.arange(52, 521, 2.0); ed = []                                        # inner and outer edge: straight from the PS wall to y -440, then the arm's own lines, the corner softened
for e0, e1, s1 in ((lat[0][0], q0, sl[0]), (lat[1][0], q1, sl[1])): L_ = np.where(ks < -ye, e0 + (e1 - e0) * (ks - 52) / (-ye - 52), e1 + s1 * (ks + ye)); sm_ = gaussian_filter1d(L_, 18, mode="nearest"); w_ = np.clip((ks - 60) / 90, 0, 1); ed.append(L_ * (1 - w_) + sm_ * w_)
for i in np.where(up_)[0]:
    a0, a1 = lat[0][i], lat[1][i]; n0, n1 = np.interp(-yv[i], ks, ed[0]), np.interp(-yv[i], ks, ed[1]); f_ = np.clip((-yv[i] - 500) / 20, 0, 1); n0, n1 = n0 * (1 - f_) + a0 * f_, n1 * (1 - f_) + a1 * f_; G[i, :, 0] = n0 + (G[i, :, 0] - a0) * (n1 - n0) / (a1 - a0)
C = G.mean(1); wd_ = [g_[:, 0].max() - g_[:, 0].min() for g_ in G[up_]]; print("BS latime la PS -> y -440:", round(wd_[0], 1), "->", round(wd_[-1], 1), "| creste undeva cu", round(float(np.max(np.diff(wd_))), 3)); i0 = np.where((C[:, 1] < -1200) & (C[:, 2] < 168))[0][0]; i1 = np.where((np.arange(1288) > i0) & (C[:, 1] > -1080))[0][0]; i2 = np.where((np.arange(1288) > i0) & (C[:, 1] > -640))[0][0]
BSE = float(os.environ.get("BSE", 0))   # BSE (12-04 round, variant): the rear loop eased from a paperclip to the references' ellipse - aft of y -900 rows sink (to -BDZ at the apex) and the apex comes forward BDY m
if BSE > 0:
    _sm = lambda x, lo, hi: (lambda q: q * q * (3 - 2 * q))(np.clip((x - lo) / (hi - lo), 0, 1)); _y = G[..., 1].copy(); BDZ, BDY = float(os.environ.get("BDZ", 50)), float(os.environ.get("BDY", 66))
    G[..., 2] -= BSE * BDZ * _sm(-_y, 900, 1300); G[..., 1] += BSE * BDY * _sm(-_y, 1100, 1448) ** 2; C = G.mean(1); print("BSE bucla: varf y", round(float(C[:, 1].min()), 1))
LRU, LRL, LRK = (float(os.environ.get(k, d)) for k, d in (("LRU", 1050), ("LRL", 760), ("LRK", 940))); LRW = [float(q) for q in os.environ.get("LRW", "95,104").split(",")]   # LOOPR blends: upper / lower leg length, where the lower arm starts to flatten, its widths at y -800 and -640
LOOPR = os.environ.get("LOOPR")                                            # LOOPR=<npz of axa_bucla.py> (12-28, v351, Adrian: the rear loop on the reference): the rows aft of y -440 (upper) / -470 (lower) moved onto the
if LOOPR:                                                                  # reference centre line and half axes, the PS end and the lower arm ahead as before; row count and point order kept
    _r = np.load(LOOPR); _s3 = lambda x, lo, hi: (lambda q: q ** 3 * (q * (6 * q - 15) + 10))(np.clip((x - lo) / (hi - lo), 0, 1)); _rc = gaussian_filter1d(_r["c"], 5, axis=0, mode="nearest")
    def _fr(c): h = np.gradient(gaussian_filter1d(c, 3, axis=0, mode="nearest"), axis=0); h /= np.linalg.norm(h, axis=1)[:, None]; e = np.array([1., 0, 0]) - h * h[:, :1]; e /= np.linalg.norm(e, axis=1)[:, None]; return e, np.cross(h, e)
    _al = lambda c: np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; ia = np.where(up_ & (C[:, 1] < -440))[0][0]; ib = np.where((np.arange(1288) > i0) & (C[:, 1] > -470))[0]; ib = ib[0] if len(ib) else 1287
    _C = C[ia:ib + 1]; _E, _F = _fr(_C); _ap = np.argmin(_C[:, 1]); _ra = np.argmin(_rc[:, 1]); _N = np.empty_like(_C); _sr, _so = _al(_rc), _al(_C)
    for sl_, rl_ in ((slice(0, _ap + 1), slice(0, _ra + 1)), (slice(_ap, None), slice(_ra, None))):   # each leg by its share of the way from y -440 to the apex
        a_, b_ = _rc[rl_], _sr[rl_]; o_ = _so[sl_]; f_ = (o_ - o_[0]) / (o_[-1] - o_[0]); lo_ = b_[np.argmin(np.abs(a_[:, 1] + 440))] if sl_.start == 0 else b_[0]; hi_ = b_[-1] if sl_.start == 0 else b_[np.argmin(np.abs(a_[:, 1] - max(-470, a_[-1, 1])))]
        _N[sl_] = np.stack([np.interp(lo_ + f_ * (hi_ - lo_), _sr, _rc[:, k_]) for k_ in range(3)], 1)
    _w = np.where(np.arange(len(_C)) <= _ap, _s3(-_C[:, 1], 440, LRU), _s3(-_C[:, 1], 470, LRL))[:, None]; _N = _C * (1 - _w) + _N * _w; _N[:] = gaussian_filter1d(_N, 4, axis=0, mode="nearest") * _w + _N * (1 - _w); _e, _f = _fr(_N)
    X_ = G[ia:ib + 1] - _C[:, None]; xe, xf = (X_ * _E[:, None]).sum(2), (X_ * _F[:, None]).sum(2); xe, xf = (gaussian_filter1d(q_ / np.maximum(np.ptp(q_, axis=1), 1)[:, None] * 2, 1, axis=0) for q_ in (xe, xf)); q_ = _al(_N); q_ = q_ / q_[-1]; m_ = q_[_ap]
    ha0, hb0 = np.ptp((X_ * _E[:, None]).sum(2), axis=1) / 2, np.ptp((X_ * _F[:, None]).sum(2), axis=1) / 2; ha1 = PchipInterpolator([0, m_ - .1, m_, m_ + .1, 1], [35.5, 34.5, 36.5, 33, 34])(q_); hb1 = PchipInterpolator([0, m_ - .12, m_, m_ + .14, 1], [28.5, 26.5, 32, 44.5, 49])(q_)
    ha, hb = ha0 * (1 - _w[:, 0]) + ha1 * _w[:, 0], hb0 * (1 - _w[:, 0]) + hb1 * _w[:, 0]; n_ = np.hypot(xe, xf); cu, su = xe / n_, xf / n_; ell = _N[:, None] + (cu * ha[:, None])[..., None] * _e[:, None] + (su * hb[:, None])[..., None] * _f[:, None]
    old = _N[:, None] + xe[..., None] * ha[:, None, None] * _e[:, None] + xf[..., None] * hb[:, None, None] * _f[:, None]; G[ia:ib + 1] = old * (1 - _w[..., None]) + ell * _w[..., None]; C = G.mean(1)
    i0 = np.where((C[:, 1] < -1200) & (C[:, 2] < 168))[0][0]; i1 = np.where((np.arange(1288) > i0) & (C[:, 1] > -1080))[0][0]; i2 = np.where((np.arange(1288) > i0) & (C[:, 1] > -640))[0][0]; print("LOOPR bucla: randuri", ia, ib, "varf y", round(float(G[..., 1].min()), 1), "i0 i1 i2", i0, i1, i2)
ctrl = np.array([[577, -450, -221], [591, -300, -241], [599, -150, -258], [602, 0, -270], [598, 150, -279], [590, 300, -283], [579, 450, -281], [566, 600, -276], [550, 750, -270], [527, 900, -264], [502, 1050, -259], [479, 1200, -255], [467, 1270, -257], [455, 1330, -263]], float)
P = np.vstack([C[i0:i2:20], ctrl]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; cs = CubicSpline(s, P); ss = np.arange(0, s[-1], 4.0); path = cs(ss); sm = gaussian_filter1d(path, 30, axis=0, mode="nearest")
w = np.clip((path[:, 1] + 800) / 250, 0, 1) * np.clip((s[-1] - ss) / 250, 0, 1); w = w * w * (3 - 2 * w); path = path * (1 - w)[:, None] + sm * w[:, None]
tan = np.gradient(path, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]
out = np.array([1.0, 0, 0]); e1 = out - tan * tan[:, :1]; e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(tan, e1)
kt = cKDTree(C[i0:]); near = i0 + kt.query(path)[1]
def axes(row):                                                             # wide axis, half sizes of a confirmed row
    X = row - row.mean(0); u, sv, vt = np.linalg.svd(X); return vt[0], np.ptp(X @ vt[0]) / 2, np.ptp(X @ vt[1]) / 2
A0, B0, ph = np.zeros(len(path)), np.zeros(len(path)), np.zeros(len(path))
for i, r in enumerate(near): wd, A0[i], B0[i] = axes(G[r]); ph[i] = np.arctan2(wd @ e2[i], wd @ e1[i])
ph = np.unwrap(2 * ph) / 2; k1 = np.where(path[:, 1] > (-LRK if LOOPR else -1080))[0]; k1 = k1[k1 > 20][0]; A0[k1:], B0[k1:], = A0[k1], B0[k1]; ph[k1:] = ph[k1]
tgt = np.array([.80, 0, -.60]); pt = np.arctan2(e2 @ tgt, e1 @ tgt); pt = pt + np.pi * np.round((ph[k1] - pt) / np.pi); pt = np.unwrap(2 * pt) / 2; pt += np.pi * np.round((ph[k1] - pt[k1 + 80]) / np.pi)
step = lambda x, lo, hi: (lambda q: q ** 3 * (q * (6 * q - 15) + 10))(np.clip((x - lo) / (hi - lo), 0, 1))
y = path[:, 1]; b = step(ss, ss[k1], ss[k1] + 640); phi = ph * (1 - b) + pt * b; print("rasucire BJ grade", np.degrees(phi[k1]).round(1), "->", np.degrees(phi[-1]).round(1))
Wt = curve({-1100: 2 * A0[k1], -800: LRW[0] if LOOPR else 80, -640: LRW[1] if LOOPR else 98, -550: 120, -450: 148, -300: 172, -150: 186, 0: 190, 150: 168, 300: 140, 450: 120, 600: 108, 750: 99, 900: 94, 1050: 90, 1200: 84, 1270: 80, 1332: 74}, 60); Tt = curve({-1100: 2 * B0[k1], -640: 60, -450: 78, -300: 92, -150: 100, 0: 106, 150: 100, 300: 92, 450: 82, 600: 75, 750: 70, 900: 67, 1050: 64, 1200: 60, 1270: 56, 1332: 52}, 60)
bb = step(ss, ss[k1], ss[k1] + 350); A = A0 * (1 - bb) + Wt(y) / 2 * bb; B = B0 * (1 - bb) + Tt(y) / 2 * bb; N = 2 + 2.2 * step(ss, ss[k1], ss[k1] + 700)
U = e1 * np.cos(phi)[:, None] + e2 * np.sin(phi)[:, None]; W = np.cross(tan, U)
def sweep(path, U, W, A, B, N, th):
    c, sn = np.cos(th), np.sin(th); q = 2 / N[:, None]; X = A[:, None] * np.sign(c) * np.abs(c) ** q; Y = B[:, None] * np.sign(sn) * np.abs(sn) ** q
    return path[:, None] + X[..., None] * U[:, None] + Y[..., None] * W[:, None]
r0 = G[near[k1]] - path[k1]; th = np.arctan2(r0 @ W[k1] / B[k1], r0 @ U[k1] / A[k1]); S = sweep(path, U, W, A, B, N, th)
pre = G[i0:near[k1]]; blend = np.arange(near[k1], 1288); print("BJ rand de legatura: abatere fata de bratul confirmat", np.abs(S[k1] - G[near[k1]]).max().round(3), "m")
off = G[near[k1]] - S[k1]; wo = 1 - step(ss[k1:], ss[k1], ss[k1] + 200); BJ = np.concatenate([pre, S[k1:] + off[None] * wo[:, None, None]]); BS = G[:i0 + 1]
def tube(R, capa, capb):
    m, nn = R.shape[:2]; i, j = np.meshgrid(np.arange(m - 1), np.arange(nn), indexing="ij"); a0 = i * nn + j; a1 = i * nn + (j + 1) % nn; f = np.concatenate([np.stack([a0, a1, a1 + nn], -1).reshape(-1, 3), np.stack([a0, a1 + nn, a0 + nn], -1).reshape(-1, 3)]); v = R.reshape(-1, 3); e = []
    for flag, r, rev in ((capa, 0, 1), (capb, m - 1, 0)):
        if flag: v = np.vstack([v, R[r].mean(0)]); k = np.arange(nn) + r * nn; t = np.stack([np.full(nn, len(v) - 1), k, np.roll(k, -1)], 1); e.append(t[:, ::-1] if rev else t)
    return v, np.concatenate([f] + e)
class Sweep:                                                               # first-order distance to a swept superellipse
    def __init__(s, path, U, W, A, B, N): s.p, s.U, s.W, s.A, s.B, s.N, s.t = path, U, W, A, B, N, cKDTree(path); s.T0 = (path[4] - path[0]) / np.linalg.norm(path[4] - path[0]); s.T1 = (path[-1] - path[-5]) / np.linalg.norm(path[-1] - path[-5])
    def __call__(s, p):                                                     # frame and sizes interpolated along the path (no jumps from sample to sample)
        i = s.t.query(p, workers=4)[1]; m = len(s.p); d0 = s.p[np.minimum(i + 1, m - 1)] - s.p[np.maximum(i - 1, 0)]; x = i + ((p - s.p[i]) * d0).sum(1) / (d0 * d0).sum(1) * (np.minimum(i + 1, m - 1) - np.maximum(i - 1, 0))
        x = np.clip(x, 0, m - 1.000001); j = x.astype(int); w = (x - j); lp = lambda X: X[j] + (X[j + 1] - X[j]) * (w if X.ndim == 1 else w[:, None])
        r = p - lp(s.p); A, B, nn = lp(s.A), lp(s.B), lp(s.N); u = np.abs((r * lp(s.U)).sum(1)) / A; v = np.abs((r * lp(s.W)).sum(1)) / B
        u, v = np.maximum(u, 1e-6), np.maximum(v, 1e-6); q = (u ** nn + v ** nn) ** (1 / nn); g = np.hypot((u / q) ** (nn - 1) / A, (v / q) ** (nn - 1) / B); e0 = -((p - s.p[0]) * s.T0).sum(1); e1 = ((p - s.p[-1]) * s.T1).sum(1); return np.maximum((q - 1) / g, np.maximum(e0, e1))
fine = lambda X: np.stack([np.interp(np.arange(0, len(X) - 1, .25), np.arange(len(X)), X[:, k]) for k in range(X.shape[1])], 1) if X.ndim > 1 else np.interp(np.arange(0, len(X) - 1, .25), np.arange(len(X)), X)
f_bj = Sweep(*map(fine, (path, U, W, A, B, N)))
jb = np.arange(0, i0, 2); cb = C[jb]; tb = np.gradient(cb, axis=0); tb /= np.linalg.norm(tb, axis=1)[:, None]; ax = [axes(G[j]) for j in jb]; Ub = np.array([q[0] for q in ax]); Ub *= np.sign((Ub * Ub[0]).sum(1))[:, None]; f_bs = Sweep(cb, Ub, np.cross(tb, Ub), np.array([q[1] for q in ax]), np.array([q[2] for q in ax]), np.full(len(jb), 2.0))
# --- CORP
zt = curve({-780: 50, 60: 48, 120: 38, 180: 34, 300: 27, 420: 20, 540: 12, 660: 5, 780: -3, 900: -16, 1020: -33, 1107: -55}, 30); zb = curve({-800: 46, -720: 6, -660: -14, -600: -37, -540: -60, -480: -79, -420: -95, -360: -112, -300: -128, -240: -144, -180: -156, -120: -166, -60: -175, 0: -184, 60: -193, 120: -201, 180: -207, 240: -211, 360: -217, 480: -220, 660: -220, 780: -209, 900: -196, 1020: -172, 1107: -130}, 40)
wh = curve({-790: 128, -720: 148, -660: 172, -600: 203, -540: 235, -480: 252, -420: 240, -300: 226, -180: 226, -60: 244, 0: 256, 60: 254, 120: 243, 180: 223, 240: 205, 300: 192, 360: 186, 480: 172, 600: 157, 720: 139, 840: 119, 960: 98, 1040: 74, 1107: 40}, 35); wl = curve({-790: 84, -720: 104, -660: 118, -600: 122, -540: 126, -480: 130, -300: 142, -180: 150, 0: 152, 180: 147, 360: 133, 600: 115, 780: 103, 900: 92, 1020: 66, 1107: 25}, 35)
kh = lambda y, k: np.maximum(k * (1 - (1 - HARD) * step(-y, -STERN, -STERN + 80)), HMIN)   # rounding radius, hard aft of STERN
CSP, CSR, CSC = (float(os.environ.get(k, d)) for k, d in (("CSP", 0), ("CSR", 45), ("CSC", 40)))   # CSP=0..1 (12-29, v353, Adrian: the aft hull too narrow): aft of y -520 the hull wider and thicker on the TV views (it stays wide to a blunt round end), CSR its edge radius there, CSC the end's
CSB = float(os.environ.get("CSB", 0))                                      # CSB: the aft belly lower by this much more
if CSP > 0:
    _mix = lambda f, g: (lambda y, _f=f, _g=g: _f(y) + CSP * step(-y, 480, 620) * (_g(y) - _f(y)))
    zb = _mix(zb, curve({-800: 4 - CSB, -760: -4 - CSB, -720: -16 - CSB, -660: -36 - CSB, -600: -57 - CSB * .7, -540: -74 - CSB * .2, -480: -86, -420: -97}, 30)); wl = _mix(wl, curve({-800: 118, -720: 137, -660: 150, -600: 156, -540: 154, -480: 145, -420: 136}, 30)); wh = _mix(wh, curve({-800: 136, -720: 154, -660: 178, -600: 206, -540: 236, -480: 252, -420: 240}, 30))
    _kh0 = kh; kh = lambda y, k: np.maximum(_kh0(y, k), CSP * CSR * step(-y, 500, 620) * np.minimum(np.asarray(k) / 60, 1))
NOS = float(os.environ.get("NOS", 0))                                      # NOS=c (12-29, v353): the nose round across x = 0 (|x| left a crease, 45 deg in 6 m at y 1100)
def f_corp(p):
    a, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; t, bt, h, l = zt(y), zb(y), wh(y), wl(y); H = np.maximum(t - bt, 20)
    if NOS > 0: c_ = NOS * step(y, 850, 1030) + 1e-6; h_ = np.maximum((h + l) / 2, 5); a = (np.sqrt(a * a + c_ * c_) - c_) * h_ / (np.sqrt(h_ * h_ + c_ * c_) - c_)
    nx, nz = H, -(h - l); L = np.hypot(nx, nz); side = ((a - l) * nx + (z - bt) * nz) / L
    f = smax(side, bt + .07 * (np.sqrt(a * a + 4900) - 70) - z, kh(y, 60)); f = smax(f, z - t, kh(y, np.interp(y, [150, 450], [22, 55]))); f = smax(f, y - 1152, 130); return f if CSP > 0 else smax(f, -786 - y, kh(y, 60))
# --- etaj
et = curve({-780: 138, -720: 150, -600: 161, -480: 168, -360: 166, -240: 160, -120: 148, 0: 138, 60: 135, 120: 128, 180: 113, 240: 95, 300: 75, 360: 53, 420: 30, 470: 8, 520: -20}, 30); we = curve({-780: 82, -720: 106, -660: 133, -600: 158, -540: 179, -480: 190, -420: 200, -240: 200, -120: 196, 0: 190, 60: 182, 120: 170, 180: 154, 240: 137, 300: 122, 360: 105, 480: 88}, 35)
wr = curve({-780: 97, -720: 122, -660: 146, -600: 174, -540: 197, -480: 209, -420: 214, -300: 214, -180: 222, -60: 226, 0: 234, 60: 236, 120: 224, 180: 206, 240: 190, 300: 178, 360: 160, 420: 143, 520: 120}, 35); wc = curve({60: 14, 100: 22, 180: 45, 240: 63, 300: 70, 420: 80, 520: 90}, 25)
wu = curve({-800: 118, -760: 132, -720: 146, -660: 180, -600: 210, -540: 238, -500: 245, -460: 245}, 30)   # aft U base half width (REFERINTA widest, 12-04)
wr2 = curve({-800: 128, -760: 140, -720: 150, -660: 188, -600: 212, -540: 214, -480: 214}, 30)   # aft mid-height half width read off REFERINTA (12-04)
if CSP > 0: wu = _mix(wu, curve({-800: 130, -760: 141, -720: 153, -660: 181, -600: 210, -540: 238, -500: 245, -460: 245}, 30)); wr = _mix(wr, curve({-800: 104, -720: 126, -660: 148, -600: 175, -540: 197, -480: 209}, 30))
eb = curve({-800: 28, -400: 28, -200: 38, -60: 38, 0: 34, 60: 30, 120: 22, 180: 18, 300: 12, 420: 5, 520: -5}, 30)
ek = curve({-800: 0, -380: 0, -220: .06, 40: .06, 160: .25, 520: .25}, 40)
EFL = float(os.environ.get("EFL", 0))
EALW = float(os.environ.get("EALW", 0))                                        # EALW: near the hull (|x| < 300, gone at 380) the change of length spread over this much of the half height, G_LW left a toothed line
EAX, EAXW = float(os.environ.get("EAX", 0)), float(os.environ.get("EAXW", 15))   # EAX (12-28, v350): off the wing tip the field falls by one length above and below its edge line; two lengths (G_LK / G_LB) made the AI | body fillet jump there, a crescent ledge at z ~50
ETV = os.environ.get("ETV")                                                 # ETV="y:z,..." (12-29, v352, Adrian: the aft crescent too high): the deck's top aft on the TV side view; the section itself gets lower and stays round (ES_H cut it flat), ES_H=0 with it
if ETV: _etv = curve({float(q.split(":")[0]): float(q.split(":")[1]) for q in ETV.split(",")}, 24)
def f_etaj(p):
    a, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; t, e, r = et(y), we(y), wr(y); zr = np.minimum(62, t - 8)
    if EW > 0:                                                             # 12-04 (REFERINTA y-sections): aft the deck is wider at mid height, no narrow top over a wide lip (the "L")
        w2 = EW * step(-y, 520, 600); r = r + w2 * (wr2(y) - r); zr = np.minimum(62 + 30 * w2, t - 8)
    nx, nz = t - zr, r - e; L = np.hypot(nx, nz); slope = ((a - e) * nx + (z - t) * nz) / L
    q = EAFT * step(-y, 420, 560)                                          # 12-04 option 1: aft the deck is no box - rounder edges, a bottom that bulges down in the middle
    f = smax(z - t - .02 * (0 - a * 0), slope, kh(y, 30 + 40 * q)); f = smax(f, a - r, kh(y, 40 + 50 * q)); f = smax(f, eb(y) - 26 * q * (1 - np.minimum(a / np.maximum(r, 1), 1) ** 2) - z - ek(y) * np.maximum(0, r - np.sqrt(a * a + 900)), kh(y, 20 + 45 * q)); g2 = f; f = smax(f, -782 - y - (z - 60) * .10, kh(y, 50))
    if REC_DEP > 0: f = smax(f, -smax(g2 + REC_RIM, y - (-782 - (z - 60) * .10 + REC_DEP), HMIN), HMIN)     # stern recess in the deck's end face: its section shrunk by the rim, REC_DEP deep
    if EW > 0: f = smax(f, a - r + .45 * soft_(zr - z, 6) * step(-y, 520, 600) * EW, kh(y, 30))   # below its widest line the side draws in, as in the references
    if EU > 0:                                                             # 12-04: aft the deck section is an upside-down U, flat on top, shoulders and sides one convex curve down to
        t = t + EUH * step(-y, EY0, 600); t = t + (_etv(y) - t) * step(-y, 500, 600) if ETV else t; W = np.maximum(wr(y), wu(y)); H = np.maximum(t - EZB, 20); pz = np.maximum(z - EZB, 0)   # EUH: the aft deck taller (12-04 B)   # its widest line at the hull (no narrow top over a lip)
        if EB > 0:                                                         # 12-04 bis: sides bulge out (widest at zc = base + EC of the height), top power EPU (2.5: sides bulge all the way), round below (2)
            zc = EZB + EC * H; dz = z - zc; Hz = np.where(dz > 0, np.maximum(t - zc, 10), 2 * EC * H); pq = np.where(dz > 0, EPU, 2.0)
            if EFL > 0: dz = np.where(dz < 0, dz * (1 - EFL), dz)             # EFL (12-28, v350): below its widest line the side runs on down to the hull (the references have one side line there; tucked in, it left a crescent ledge at z ~60)
            fu = (np.power(np.power(a / W, 2.0) + np.power(np.abs(dz) / Hz, pq), .5) - 1) * np.minimum(W, np.maximum(t - zc, 10) if EUS else Hz)   # EUS (12-04 clean): one scale above and below zc; Hz jumped there and left a 5 m step on the aft end at z ~92
        else: fu = (np.power(np.power(a / W, EP) + np.power(pz / H, EP), 1 / EP) - 1) * np.minimum(W, H)
        fu = smax(fu, eb(y) - z, kh(y, 20))                               # closed at the deck's own bottom (v327 had none: a wall down to the keel)
        f = f + EU * step(-y, EY0, EY0 + 100) * (fu - f)
        if ECR <= 0: f = smax(f, -782 - y - (z - 60) * .10, kh(y, 50))   # the end cap again over the U (ECR > 0: once, after the taper)
    if ES_H > 0: f = smax(f, z - (ES_Z0 - ES_A * a + ES_H * (np.sqrt(np.maximum(y + 785, 0) / ES_L + ESE) - np.sqrt(ESE))), 30)   # ESE (12-04 clean): no infinite slope at the end, it cracked the top edge   # rear taper (12-04, REFERINTA x-sections): the top falls to the end on a curve, no flat end wall
    if EU > 0 and ECR > 0 and CSP <= 0: f = smax(f, -782 - y - (z - 60) * .10, ECR)     # 12-04 clean: one round end cap after the taper (two blends left a ledge at z ~92)
    ch = smax(a - wc(y), 92 - y, 34); return smax(f, -ch, 18)
KY0 = float(os.environ.get("KY0", 420))                                    # KY0 (12-28, v351): where the AI | body fillet starts to grow to KAIR (full 100 m aft)
KEC, KAIR = float(os.environ.get("KEC", 32)), float(os.environ.get("KAIR", 0)); KEY0 = float(os.environ.get("KEY0", 480))   # KEY0 (12-04 round): where the small aft deck | hull radius starts (full 100 m later)   # 12-04: aft of y -480 the deck | hull blend grows to KEC; AI | body joint at least KAIR there (0 = as before)
f_body = lambda p: smin(f_corp(p), f_etaj(p), kh(p[:, 1], 18 + 14 * step(-p[:, 1], -110, 40) + (KEC - 32) * step(-p[:, 1], KEY0, KEY0 + 140 * (KEY0 == 480) + 100 * (KEY0 != 480))))
CSA = float(os.environ.get("CSA", 0)); CSY = float(os.environ.get("CSY", 470)); CSK, CSS = float(os.environ.get("CSK", 60)), float(os.environ.get("CSS", .35))   # CSP: deck and hull one body aft (blend CSK) with a single round end over both, its lower part drawn in by CSS (two ends left a groove between them)
if CSP > 0:
    _fb0 = f_body
    def f_body(p):
        y, z = p[:, 1], p[:, 2]; w = step(-y, CSY, CSY + 220); b = _fb0(p); f = b + w * (smin(f_corp(p), f_etaj(p), CSK) - b) if (w > 0).any() else b
        return smax(f, -784 - y + CSS * soft_(60 - z, 15) + p[:, 0] ** 2 * CSA, CSC)
# --- AI
at = curve({160: 174, 200: 158, 250: 135, 310: 97, 370: 48, 430: -5, 490: -66, 540: -128, 580: -174, 640: -228}, 40); ab = curve({160: -74, 250: -74, 310: -74, 370: -86, 430: -122, 490: -180, 540: -222, 580: -246, 640: -280}, 30)
le = curve({160: 10, 200: -78, 225: -122, 255: -141, 310: -130, 370: -99, 430: -70, 470: -36, 500: 4, 530: 48, 560: 88, 640: 170}, 22); te = curve({160: -512, 205: -496, 235: -484, 265: -473, 310: -463, 370: -449, 430: -441, 480: -447, 520: -458, 560: -476, 640: -508}, 26)
slp = lambda f, a: 1 / np.sqrt(1 + ((f(a + 1) - f(a - 1)) / 2) ** 2)
drop = lambda y: soft_(163 - et(y), 4)
soft_ = lambda x, r: r * np.logaddexp(0, x / r)
lt = curve({160: 190, 225: 150, 250: 104, 290: 36, 330: -22, 360: -60, 395: -83, 430: -76, 470: -38, 500: 4, 530: 48, 560: 88, 640: 170}, 26)
GW0, GW1, GCB = float(os.environ.get("GW0", 320)), float(os.environ.get("GW1", 480)), float(os.environ.get("GCB", 0))   # 12-04 round: golf-club span (full inboard of GW0, none outboard of GW1) and a mid-span bow GCB (crescent trailing edge seen from above)
ab2 = lambda a, y: ab(a) + soft_((-(GC0 + GCB * np.sin(np.pi * np.clip((a - 190) / 360, 0, 1))) - y) * GS, 12) * step(-a, -GW1, -GW0)   # GC0 / GS (12-04 golf club: flat aft, then a steep turn up into deck + hull; 230 / .3 before)                                 # the underside rises aft at the root, as in the references
LIFTF = os.environ.get("LIFT")                                            # LIFT (2026-12-11, Adrian: the AI underside raised onto the reference bodies): npz grid gx (S-side x), gy, L (m) from
if LIFTF:                                                                  # pilot_ai_deformare.py, added to the underside height (the hangar lip rises with it); off = v347 exactly
    from scipy.interpolate import RegularGridInterpolator as _RGI
    _lg = np.load(LIFTF); _li = _RGI((_lg["gx"], _lg["gy"]), _lg["L"], bounds_error=False, fill_value=0.0)
    def lift_ai(a, y):
        A, Yb = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float)); return _li(np.c_[-A.ravel(), Yb.ravel()]).reshape(A.shape)
    if int(os.environ.get("LIFTC", 0)):                                   # LIFTC=1 (2026-12-28, v349): the table read as a bicubic spline, no creases along its cells; 0 = linear, v348 exactly
        from scipy.interpolate import RectBivariateSpline as _RBS
        _lb = _RBS(_lg["gx"], _lg["gy"], _lg["L"])
        def lift_ai(a, y):
            A, Yb = np.broadcast_arrays(np.asarray(a, float), np.asarray(y, float)); q, r = -A, Yb; ok = (q >= _lg["gx"][0]) & (q <= _lg["gx"][-1]) & (r >= _lg["gy"][0]) & (r <= _lg["gy"][-1])
            return np.where(ok, np.maximum(_lb.ev(np.clip(q, _lg["gx"][0], _lg["gx"][-1]), np.clip(r, _lg["gy"][0], _lg["gy"][-1])), 0), 0.0)
else: lift_ai = lambda a, y: 0.0
_ab2 = ab2; ab2 = lambda a, y: _ab2(a, y) + lift_ai(a, y)
if os.environ.get("HFL"):                                                  # HFL (12-29, below): ahead of HFY the underside keeps its height, one surface to the front lip under deck 1; outboard (a > 440) as before
    HFY = float(os.environ.get("HFY", -185)); _ab3 = ab2
    def ab2(a, y): ye = HFY - soft_(HFY - np.asarray(y, float), 12); w = step(np.asarray(a, float), 390, 440); return _ab3(a, ye) * (1 - w) + _ab3(a, y) * w
GTR = int(os.environ.get("GTR", 0))                                         # GTR=1 (12-28, v351, Adrian: the wing's aft end on the reference): the trailing edge follows te (the reference edge, y -512 .. -441) instead of the longer crescent
GTA, GTB = float(os.environ.get("GTA", 240)), float(os.environ.get("GTB", 420))   # GTR=2 (12-29, v352): the crescent near the hull (no notch at the deck), the te_r edge from GTB outboard
te_r = curve({160: -575, 200: -548, 240: -512, 280: -477, 320: -460, 360: -446, 400: -439, 430: -437, 480: -441, 520: -452, 560: -474, 640: -508}, 26)   # read off the reference x-sections
GAB = float(os.environ.get("GAB", 20))                                     # GAB (12-29, v353): the wing's round aft end into its underside; 20 left a chine (40 deg in 10 m) at x 225..305
EAO = float(os.environ.get("EAO", 0))                                      # EAO=1 (12-29, v352): aft of the trailing edge the field passes gradually from the lower to the upper half (it jumped 19 -> 50 m outboard, a jagged groove in the wing | arm fillet); the wing itself unchanged
def f_ai0(p):                                                              # the leading edge leans forward from the lower lip (le) to the roof (lt, flush with the brow)
    a, y, z = p[:, 0], p[:, 1], p[:, 2]; b, t = ab2(a, y), at(a) - drop(y); fr = le(a) + (lt(a) - le(a)) * step((z - b) / (t - b), .15, .85)
    tr = te(a) - TE_EXT * (1 - step(a, 190, 330)) * (1 - TEZ * step(z, 70, 135))
    if TCD > 0: tc = np.clip((a - TC0) / (TC1 - TC0), 0, 1); tr = np.where((a > TC0) & (a < TC1), te(TC0) + (te(TC1) - te(TC0)) * tc - TCD * np.sin(np.pi * tc), tr)   # AIC2 (12-04 round): the AI | body fillet C2, no step where it ends (the shoulder seen from above)   # TCD (12-04 round): seen from above the trailing edge a crescent like the leading edge, one arc bowed aft between TC0 and TC1 (replaces te there)
    if TVD > 0: uv = np.clip(2 * (z - b) / np.maximum(t - b, 10) - 1, -1, 1); tr = tr - TVD * (1 - np.abs(uv) ** TVP)   # TVD / TVP (12-04 round): the trailing edge a V lying on its side, tip aft at mid height, rounded (no scoop)   # TEZ (12-04 bis): the extension only low down, no hump under the AS root                              # 12-04 option 2: the trailing edge runs aft at the root, into the deck, no groove
    f = smax((z - t) * slp(at, a), (y - fr) * slp(lt, a), 36); g = smax((b - z) * slp(ab, a), (tr - y) * slp(te, a), 80 + TE_EXT * .4 * (1 - step(a, 190, 330)))
    if GAI > 0:                                                            # GAI (12-04 round, guides approved): the aft end built from the guides - one crescent in plan,
        b0 = ab(a) + lift_ai(a, y); H = np.maximum(t - b0, 20); zc = b0 + G_ZK * H; hz = np.where(z > zc, t - zc, zc - b0)   # a super-ellipse in each x plane from the roof to the underside, tangent to both
        tc = np.clip((a - G_A0) / (G_A1 - G_A0), 0, 1); yt = te_r(a) if GTR == 1 else G_TE0 + (G_TE1 - G_TE0) * tc - G_TEB * np.sin(np.pi * tc); yt = yt + (te_r(a) - yt) * step(a, GTA, GTB) if GTR == 2 else yt; v = (z - zc) / hz
        glw = G_LW + (EALW - G_LW) * (1 - step(a, 300, 380)) if EALW > 0 else G_LW; glw = np.where(y < yt, np.maximum(glw, EAO), glw) if EAO > 0 else glw; Lq = H * (G_LK + (G_LB - G_LK) * step(-v, -glw, glw)); dy = np.maximum(yt - y, 0); dy = dy * dy / (dy + EAXW) * (EAX > 0) * (1 - step(a, 300, 380)); u = np.maximum(1 - (y - yt) / Lq + dy * (1 / (H * G_LK) - 1 / Lq), 0); F = (np.power(u ** G_NE + np.abs(v) ** G_NE, 1 / G_NE) - 1) * np.minimum(G_LK * H, (1 - G_ZK) * H) * .8
        F = smax(F, (b0 - z) * slp(ab, a), 20 + (GAB - 20) * step(-y, 400, 500)); return smax(smax(f, F, 24), smax(168 - a, a - 572, 1), 50)
    return smax(smax(f, g, 24 + (TRR - 24) * step(-y, 380, 440)), smax(168 - a, a - 572, 1), 50)   # TRR (12-04 round): aft, the roof | trailing edge rounded, no sharp rear edge
HVR = float(os.environ.get("HVR", 0))                                       # HVR (12-29): radius rounding the tip line of that V; a bare crease came out as saw teeth on the grid
def f_h(p):                                                                # hangar: under the wing skin, above the lower lip, narrowing to the hull aft
    a, y, z = p[:, 0], p[:, 1], p[:, 2]; hk = lambda k: max(k * HH, HMIN) if HH < 1 else k; f = smax((z - (at(a) - drop(y) - 34)) * slp(at, a), (ab2(a, y) + 16 - z) * slp(ab, a), hk(34)); f = smax(f, (a - hout(y)) * .9, hk(46)); f = smax(f, (262 - a - (55 - z) * 2.2) / 2.42, hk(40)); zmd = (at(a) - drop(y) - 34 + ab2(a, y) + 16) / 2; return smax(f, HEND - y + (HVS * (np.sqrt((z - zmd) ** 2 + HVR ** 2) - HVR) - HVA if HVS > 0 else 0), hk(70))   # HVS / HVA (12-04 round): the aft end of the hangar a V lying on its side, tip aft at mid height (no scoop)                     # HEND (12-04 option 3): the hangar's aft end, -372 before
hout = curve({-480: 235, -380: 250, -300: 300, -230: 355, -160: 408, -100: 438, 0: 450}, 40)

HGD = os.environ.get("HGD")                                                   # HGD (12-04, guide approved): the hangar's bottom opening clipped to the guide U (plan, near the underside)
if HGD:
    from matplotlib.path import Path as _Path
    from scipy.interpolate import RegularGridInterpolator as _RGI
    _g = np.load(HGD)["deschidere"][:, :2] * [-1, 1]; _poly = np.vstack([_g, [[_g[-1, 0], 80], [_g[0, 0], 80]]]); _pa = _Path(_poly)
    _ga, _gy = np.arange(150, 470, 2.0), np.arange(-260, 82, 2.0); _GA, _GY = np.meshgrid(_ga, _gy, indexing="ij"); _q = np.c_[_GA.ravel(), _GY.ravel()]
    _ins = _pa.contains_points(_q).reshape(_GA.shape); _dd = cKDTree(np.vstack([_g[np.linspace(0, len(_g) - 1, 2000).astype(int)] if False else _g])).query(_q)[0].reshape(_GA.shape)
    _sd = np.where(_ins, -_dd, _dd); _sd[_GY > -22] = -50; _fU = _RGI((_ga, _gy), _sd, bounds_error=False, fill_value=50.0)
    hgu = lambda a, y: _fU(np.c_[np.clip(a, 150, 468), np.clip(y, -260, 80)])
f_aic = lambda p: smax(f_ai0(p), -f_h(p), max(24 * HH, HMIN) if HH < 1 else 24)
HFL = os.environ.get("HFL")                                                 # HFL=<etaje npz> (12-29, v352, Adrian: no floor seen from below): the wing's underside runs on under hangar deck 1 to the deck's front edge,
if HFL:                                                                     # its top the plane of the deck's lower face (HFZ), its plan the deck's outline grown HFG m, a round front lip HFR; replaces the U opening below
    from matplotlib.path import Path as _PaH
    HFZ, HFG, HFR, HFT, HFS, HFK0, HFK1 = (float(os.environ.get(k, d)) for k, d in (("HFZ", -36.5), ("HFG", 4), ("HFR", 9), ("HFT", 5), ("HFS", .3), ("HFK0", 4), ("HFK1", 14))); HFX = [float(q) for q in os.environ.get("HFX", "440,470").split(",")]; HFC, HFO, HFM = (float(os.environ.get(k, d)) for k, d in (("HFC", 0), ("HFO", 0), ("HFM", 1))); _e = np.load(HFL); _c = _e[sorted(_e.files, key=lambda q: float(q[1:]))[0]] * [np.sign(_e[_e.files[0]][:, 0].mean()), 1]
    _s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([_c, _c[:1]]), axis=0), axis=1))]; _t = np.arange(0, _s[-1], 1.0); _c = np.c_[np.interp(_t, _s, np.r_[_c[:, 0], _c[0, 0]]), np.interp(_t, _s, np.r_[_c[:, 1], _c[0, 1]])]
    _hx, _hy = np.arange(120, 521, 2.0), np.arange(-400, 281, 2.0); _HQ = np.stack(np.meshgrid(_hx, _hy, indexing="ij"), -1).reshape(-1, 2); _hd = cKDTree(_c).query(_HQ)[0]; _hd = np.where(_PaH(_c).contains_points(_HQ), -_hd, _hd).reshape(len(_hx), len(_hy))
    from scipy.ndimage import gaussian_filter as _gfH
    from scipy.interpolate import RectBivariateSpline as _RBH
    _hs = _RBH(_hx, _hy, _gfH(_hd, 2.0)); hplan = lambda a, y: _hs.ev(np.clip(a, 120, 520), np.clip(y, -400, 280)) - HFG; hplan = lambda a, y, _h=hplan: smin(_h(a, y), smax(a - 440, y + 97, 15), 15)   # outboard the wall runs into the wing
    _faic = f_aic; _US = []
    def zund(a, y):                                                        # the wing's real underside aft of the hangar (its blends sit a few m above ab2), a table made at the first call
        if not _US:
            ua, uy = np.arange(150, 481, 3.0), np.arange(-290, HFY + 1, 5.0); UA, UY = [q.ravel() for q in np.meshgrid(ua, uy, indexing="ij")]; z0, z1 = np.full(len(UA), -200.0), np.full(len(UA), HFZ - 1.0)
            for _ in range(30): zm_ = (z0 + z1) / 2; in_ = _faic(np.c_[UA, UY, zm_]) < 0; z1 = np.where(in_, zm_, z1); z0 = np.where(in_, z0, zm_)
            _US.append(_RBH(ua, uy, _gfH(z1.reshape(len(ua), len(uy)), (2, 1), mode="nearest")))
        ae = 216 + soft_(a - 216, 5); return _US[0].ev(np.clip(ae, 150, 480), HFY - soft_(HFY - y, 8)) - .38 * (ae - a)   # inboard of 216 the root of the wing's own field turns up inside the hull: carried on straight instead
    hplan = lambda a, y, _h=hplan: smin(_h(a, y), smax(smax(a - 236, 150 - a, 5), y - 120, 15), 10)   # inboard the wall runs into the hull
    # HFO (12-29, v353): fillet where the wall meets the arm's inner face; a bare corner came out as saw teeth on the 3 m grid
    # HFC=2 (12-29, v353): the wall fades inside the hull; without it its field reached the keel and the fillet pulled the belly 13 m down
    def f_floor(p): a, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; return HFC * soft_(168 - a, 5) + smax(smax((zund(a, y) - z) * slp(ab, a), hplan(a, y), HFR), z - HFZ, HFT)
    def f_aic(p):                                                          # aft of -290 the wing as it was; ahead of -200 the old U lip shaved to one underside (as it was outboard of 480) and the wall added; between, where both agree, one field runs into the other
        a, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; f0 = _faic(p); w = step(y, -290, -200); f1 = smin3(smax(f0, (zund(a, y) - z - 45 * step(a, 435, 480)) * slp(ab, a), .3), f_floor(p), HFS + HFO * step(a, 340, 380) * (1 - step(a, *HFX)) * step(y, -170, -115) * (HFM + (1 - HFM) * step(z - zund(a, y), 0, 45))); return f0 + w * (f1 - f0)
hfk = (lambda p, q: 1 - (1 - q) * (1 - step(HFZ + HFK0 - p[:, 2], 0, HFK1))) if HFL else (lambda p, q: q)   # HFL: below deck 1 it is solid wing now, the AI | body radius grows gradually to the full one there
hj = lambda p: 1 - (1 - HJ) * step(-p[:, 1], 150 - HJW, 150 + HJW) * step(p[:, 1], -515 - HJW, -515 + HJW) * (1 - step(p[:, 2], 130 - HJW, 130 + HJW))   # hangar band: AI | hull joint scaled by HJ
def f_ai1(p): return (smin3 if ABJ2 else smin)((smin3 if AIC2 else smin)(f_aic(p), f_body(p), np.maximum(np.maximum((84 - (62 - 40 * step(-p[:, 1], 380, 480) - 14 * step(p[:, 1], -165, -95)) * step(p[:, 2], 20, 110)) * (.4 + .6 * hfk(p, step(f_h(p), -4, 14))) * hj(p), HMIN), KAIR * step(-p[:, 1], KY0, KY0 + 100))), f_bj(p), 80)   # ABJ2 (12-04 round): AI | lower arm fillet C2
def f_h(p, _f=f_h):
    h = _f(p)
    if not HGD: return h
    a, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; return smax(h, hgu(a, y) - 1000 * step(z - ab2(a, y), HGZ, HGZ + 30), 10)   # HGZ m above the underside the cavity is free again
def f_ai(p): return smax(f_ai1(p), -f_h(p), 8)
# --- AS
tz = lambda d: curve(d, 14)
asa = tz({110: 144, 150: 142, 175: 139, 200: 131, 225: 123, 250: 125, 275: 143, 295: 162, 320: 170}); asy = tz({110: -370, 170: -392, 200: -404, 225: -420, 250: -440, 275: -458, 300: -474, 320: -480}); hx = tz({110: 60, 170: 47, 200: 34, 225: 25, 245: 22, 270: 23, 290: 28, 320: 28}); hy = tz({110: 185, 170: 152, 200: 130, 225: 108, 248: 98, 268: 108, 288: 146, 320: 150}); sh = tz({110: 0, 215: 0, 290: .166, 320: .166})
ASG = float(os.environ.get("ASG", 0)); ASZ = float(os.environ.get("ASZ", 120)); ASH = float(os.environ.get("ASH", .17))   # ASG=0..1 (12-29, v354, guides approved): the leg moved from the old shape to the red guides of foaie_as.png (further aft, a wide U); under z 200 the guides are pulled in, the ASK fillet adds the flare; ASZ its lower end (inside the deck, which falls aft); ASH its top follows the upper arm outwards (so the AS | AI border at x 199 opens above z 200); ASWB 0..1 a wider foot
if ASG > 0:
    _gz = np.array([110, 140, 168, 184, 200, 222, 245, 268, 290, 320.]); _wb = float(os.environ.get("ASWB", 0)); _in = np.array([82 - 30 * _wb, 82 - 26 * _wb, 83 - 18 * _wb, 86 - 10 * _wb, 90 - 3 * _wb, 95, 99, 106, 124, 128.]); _ex = np.array([168 + 20 * _wb, 167 + 16 * _wb, 165 + 11 * _wb, 161 + 7 * _wb, 155 + 2 * _wb, 151, 153, 165, 190, 196.])
    _fr = np.array([-352, -356, -362, -368, -377, -390, -398, -404, -408, -408.]); _bk = np.array([float(q) for q in os.environ.get("ASBK", "-668,-677,-686,-690,-691").split(",")] + [ -690, -692, -699, -712, -716.]); _cy = (_fr + _bk) / 2; _sh = np.interp(_gz, [215, 285], [0, ASH])
    _new = {"asa": (_ex + _in) / 2 + _sh * (-450 - _cy), "asy": _cy, "hx": (_ex - _in) / 2, "hy": (_fr - _bk) / 2, "sh": _sh}   # asa: x of the leg at its own middle; the guides were drawn at y -450
    for _k, _q in _new.items(): globals()[_k] = tz(dict(zip(_gz, globals()[_k](_gz) * (1 - ASG) + _q * ASG)))
def f_as0(p):
    a, y, z = p[:, 0], p[:, 1], p[:, 2]; u = np.maximum(np.abs(a - asa(z) - sh(z) * -(y - asy(z))) / hx(z), 1e-6); v = np.maximum(np.abs(y - asy(z)) / hy(z), 1e-6); m = 2.3; q = (u ** m + v ** m) ** (1 / m); g = np.hypot((u / q) ** (m - 1) / hx(z), (v / q) ** (m - 1) / hy(z)); return smax((q - 1) / g, smax(ASZ - z, z - 289, 2), ASC)   # ASC (12-04 round): the AS top cap rounding (14 before; the flat cap under BS made the swirl)
ASB, ASK = float(os.environ.get("ASB", 0)), float(os.environ.get("ASK", 0)); ASC = float(os.environ.get("ASC", 14))   # 12-04 round: AS | BS blend radius (0 = 34, C1) and AS | deck radius (0 = 60, C1); set = C2 fillet
f_as = (lambda p: smin(smin(f_as0(p), f_body(p), 60), f_bs(p), 34)) if ASB <= 0 and ASK <= 0 else (lambda p: smin3(smin3(f_as0(p), f_body(p), ASK or 60), f_bs(p), ASB or 34))
ASAI, HGZ = float(os.environ.get("ASAI", 0)), float(os.environ.get("HGZ", 25))   # ASAI (12-04): the AS root blends into the lower wing too (C2, radius ASAI), no edge between AI and AS
if ASAI > 0: _fas = f_as; f_as = lambda p: smin3(_fas(p), f_ai1(p), ASAI)
# --- PI + ARCU: a plate of constant rounding over a plan outline, along a mid height; PI outline from grannyte
PIR = int(os.environ.get("PIR", 0))                                         # PIR=1 (12-28, v351, Adrian: the lower plate on the reference 146_C): a long pointed tongue to y 452 and two round tubes (32 x 41 m half axes) close under the hull; 0 = the grannyte plate
zm = curve({200: -322, 120: -326, 60: -323, 0: -319, -60: -310, -120: -298, -180: -287, -240: -280, -300: -272, -360: -259, -420: -239, -480: -214, -540: -186, -600: -152, -660: -119, -720: -96, -780: -84, -840: -80, -880: -76, -925: -65, -975: -48, -1010: -36}, 45); TH = curve({200: 60, 60: 70, 0: 70, -60: 68, -120: 63, -240: 56, -400: 52, -850: 52, -905: 44, -950: 24, -1000: 24}, 24)
if PIR:
    zm = curve({500: -312, 440: -312, 380: -311, 300: -307, 200: -306, 120: -306, 60: -304, 0: -297, -80: -273, -160: -244, -240: -211, -320: -177, -400: -147, -500: -121, -600: -108, -700: -101, -800: -98, -900: -92}, 45); TH = curve({470: 14, 452: 18, 440: 34, 410: 48, 380: 58, 300: 72, 200: 77, 60: 80, 0: 80, -900: 80}, 14)
cen = np.array([[0, -60], [52, -90], [97, -130], [116, -180], [128, -240], [141, -300], [155, -360], [170, -420], [189, -480], [212, -540], [243, -600], [282, -660], [323, -720], [370, -780], [414, -826], [452, -872], [478, -914], [492, -944]], float); cen = np.array([[92, 0], [112, -45], [130, -90], [155, -160], [181, -240], [210, -320], [240, -400], [281, -500], [337, -600], [407, -700], [466, -770], [506, -812]], float) if PIR else cen; cq = np.r_[0, np.cumsum(np.linalg.norm(np.diff(cen, axis=0), axis=1))]; ca = CubicSpline(cq, cen)(np.arange(0, cq[-1], 2)); ca = gaussian_filter1d(ca, 12, axis=0, mode="nearest"); hwid = np.interp(ca[:, 1], [-950, -900, -840, -600, -300, -180, -110], [12, 28, 35, 34, 34, 42, 56]); hwid = np.interp(ca[:, 1], [-812, -300, -160, -80, 0], [33, 32, 34, 40, 46]) if PIR else hwid; hwid = gaussian_filter1d(hwid, 14, mode="nearest"); ta = cKDTree(ca); tca = np.gradient(ca, axis=0); tca /= np.linalg.norm(tca, axis=1)[:, None]; hsl = np.gradient(hwid) / 2
pw = curve({-200: 160, -120: 151, -60: 136, 0: 119, 60: 99, 120: 73, 150: 55, 170: 38, 182: 22, 188: 4}, 8); pin = curve({-60: -40, -90: 10, -120: 40, -180: 72, -240: 94}, 25)
if PIR:                                                                     # plan outline of the tongue, a smooth curve through the reference's half widths, and its signed distance
    from matplotlib.path import Path as _PaT
    _ow = np.array([[0, 453], [10, 451], [21, 443], [32, 428], [45, 404], [57, 380], [70, 342], [84, 300], [107, 200], [127, 120], [140, 60], [148, 0], [150, -50], [146, -110], [130, -170], [80, -220], [0, -235]], float); _ow = np.vstack([_ow[:0:-1] * [-1, 1], _ow]); _oq = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_ow, axis=0), axis=1))]; _oc = PchipInterpolator(_oq, _ow)(np.arange(0, _oq[-1], 1.0)); _oc = gaussian_filter1d(_oc, 12, axis=0, mode="nearest"); _ot, _op = cKDTree(_oc), _PaT(_oc)
    def og_ref(a, y): q = np.stack([np.ravel(a), np.ravel(y)], 1); d_ = _ot.query(q, workers=4)[0]; return smax(np.where(_op.contains_points(q), -d_, d_), -8 - .55 * np.sqrt(q[:, 0] ** 2 + 3600) - q[:, 1], 40)
def d2(a, y):                                                              # plan distance, negative inside: arm bands joined to the PI ogive
    def arm(q):
        P2 = np.stack([q, y], 1); dd, i = ta.query(P2, workers=4); t2 = tca[i]; w2 = P2 - ca[i]; al = np.clip((w2 * t2).sum(1), -1.2, 1.2); al = np.where((i == 0) | (i == len(ca) - 1), np.minimum(np.maximum(al, np.where(i == 0, 0, -1.2)), np.where(i == 0, 1.2, 0)), al); return np.linalg.norm(w2 - t2 * al[:, None], axis=1) - (hwid[i] + al * hsl[i])
    u, w = np.maximum(a / 152, 1e-6), np.maximum(np.abs(y + 62) / 250, 1e-6); m = 1.9; q = (u ** m + w ** m) ** (1 / m); og = (q - 1) / np.hypot((u / q) ** (m - 1) / 152, (w / q) ** (m - 1) / 250)
    if PIR: return smin(smin(arm(a), arm(-a), 40), og_ref(a, y), 36)
    og = smax(og, -50 - .62 * np.sqrt(a * a + 4000) - y, 50); return smin(smin(arm(a), arm(-a), 60), og, 70)
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter
ga_, gy_ = np.arange(-120, 661, 2.0), np.arange(-1160, 511 if PIR else 281, 2.0); GA, GY = np.meshgrid(ga_, gy_, indexing="ij"); dg_ = d2(np.abs(GA).ravel(), GY.ravel()).reshape(GA.shape); spl = RectBivariateSpline(ga_, gy_, gaussian_filter(dg_, 2.6))      # the plan distance softened 5 m: no facets where the nearest point of the arm jumps
def d2(a, y): return spl.ev(np.clip(a, -118, 658), np.clip(y, -1158, 508 if PIR else 278))
_P2 = np.stack([np.abs(GA).ravel(), GY.ravel()], 1); _hw = hwid[ta.query(_P2, workers=4)[1]].reshape(GA.shape)      # 12-04 round (Fable S2): half width of the nearest U arm
_u, _w = np.maximum(np.abs(GA) / 152, 1e-6), np.maximum(np.abs(GY + 62) / 250, 1e-6); _og = ((_u ** 1.9 + _w ** 1.9) ** (1 / 1.9) - 1) * 152; _og = np.maximum(_og, -50 - .62 * np.sqrt(GA * GA + 4000) - GY); _og = og_ref(np.abs(GA), GY).reshape(GA.shape) if PIR else _og
spl_hw = RectBivariateSpline(ga_, gy_, gaussian_filter(_hw, 2.6)); spl_wa = RectBivariateSpline(ga_, gy_, gaussian_filter(np.clip(_og / 60, 0, 1), 3))   # weight 1 on the arms, 0 on the ogive plate

def f_pi0(p):
    a, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; s1 = (zm(y + 2) - zm(y - 2)) / 4; hz = TH(y) / 2 + (PIF / 2 * (1 - step(f_bj(p), 0, PIL)) if PIF > 0 else 0); R = np.minimum(36.0, hz) if PIR else 25.0; qx = d2(a, y) + R; qz = np.abs(z - zm(y)) / np.sqrt(1 + s1 * s1) - hz + R; fb = np.hypot(np.maximum(qx, 0), np.maximum(qz, 0)) + np.minimum(np.maximum(qx, qz), 0) - R
    if PIE <= 0: return fb
    ac, yc = np.clip(a, -118, 658), np.clip(y, -1158, 508 if PIR else 278); hw = np.maximum(spl_hw.ev(ac, yc), 8); wa = PIE * np.clip(spl_wa.ev(ac, yc), 0, 1)   # PIE (12-04 round): the U arms an ellipse, no flat top / bottom
    u = np.maximum(d2(a, y) + hw, 0) / hw; v = (np.abs(z - zm(y)) / np.sqrt(1 + s1 * s1)) / hz; fe = (np.sqrt(u * u + v * v) - 1) * np.minimum(hw, hz); return fb + wa * (fe - fb)
KPI = float(os.environ.get("KPI", 62)); PIF, PIL = float(os.environ.get("PIF", 0)), float(os.environ.get("PIL", 120)); PIE = float(os.environ.get("PIE", 0)); HVS, HVA = float(os.environ.get("HVS", 0)), float(os.environ.get("HVA", 30)); TVD, TVP = float(os.environ.get("TVD", 0)), float(os.environ.get("TVP", 1.4)); TRR = float(os.environ.get("TRR", 24)); AIC2 = int(os.environ.get("AIC2", 0)); GAI = int(os.environ.get("GAI", 0)); ABJ2 = int(os.environ.get("ABJ2", 0)); G_TE0, G_TE1, G_TEB, G_A0, G_A1, G_LK, G_LB, G_ZK, G_NE, G_LW = (float(os.environ.get(k, d)) for k, d in (("G_TE0", -580), ("G_TE1", -435), ("G_TEB", 20), ("G_A0", 200), ("G_A1", 490), ("G_LK", .4), ("G_LB", 1.1), ("G_ZK", .6), ("G_NE", 2.4), ("G_LW", .35))); TCD, TC0, TC1 = float(os.environ.get("TCD", 0)), float(os.environ.get("TC0", 190)), float(os.environ.get("TC1", 520))   # PIF / PIL (12-04): PI flares like a funnel / cone to the arm thickness within PIL m of BJ                                    # PI | BJ blend radius (12-04: 62 swelled the arm at the joint)   # G_*: guide values of ghidaje_ai.py (GAI)
f_pi = lambda p: smin(f_pi0(p), f_bj(p), KPI)
# --- meshing
def mesh(f, lo, hi, cell=CELL, sym=False):
    ax = [np.arange(l, h + cell, cell) for l, h in zip(lo, hi)]; X = np.stack(np.meshgrid(*ax, indexing="ij"), -1); shp = X.shape[:3]; X = X.reshape(-1, 3); F = np.concatenate([f(X[k:k + 400000]) for k in range(0, len(X), 400000)]).reshape(shp)
    v, t, _, _ = marching_cubes(F, 0.0, spacing=(cell,) * 3); v = v + lo; zero = (v[:, 0] < 1e-6) if sym else np.zeros(len(v), bool); e = .5
    for _ in range(6):
        g = np.stack([(f(v + dv) - f(v - dv)) / (2 * e) for dv in np.eye(3) * e], 1); g[zero, 0] = 0; m = (g * g).sum(1); st = (f(v) / np.maximum(m, .05))[:, None] * g; ln = np.linalg.norm(st, axis=1); v = v - st * np.minimum(1, cell / np.maximum(ln, 1e-9))[:, None]; v[zero, 0] = 0
    print("   rest pe suprafata max", np.abs(f(v)).max().round(3), "p99", np.percentile(np.abs(f(v)), 99).round(4)); return v, t
def clip(v, t, g):                                                         # keeps g > 0, triangles cut exactly where g = 0
    T = v[t]; s = g(v)[t]; keepT = [T[(s > 0).all(1)]]; k = (s > 0).any(1) & ~(s > 0).all(1); B, q = T[k], s[k]
    for i in range(3):
        a, b, c = B[:, i], B[:, (i + 1) % 3], B[:, (i + 2) % 3]; sa, sb, sc = q[:, i], q[:, (i + 1) % 3], q[:, (i + 2) % 3]; L = lambda p, r, x, w: p + (r - p) * (x / np.where(x == w, 1, x - w))[:, None]
        one = (sa > 0) & (sb <= 0) & (sc <= 0); keepT.append(np.stack([a, L(a, b, sa, sb), L(a, c, sa, sc)], 1)[one]); two = (sa <= 0) & (sb > 0) & (sc > 0); ab, acx = L(a, b, sa, sb), L(a, c, sa, sc); keepT += [np.stack([ab, b, c], 1)[two], np.stack([ab, c, acx], 1)[two]]
    T = np.concatenate(keepT); vv, inv = np.unique(T.reshape(-1, 3).round(4), axis=0, return_inverse=True); f = inv.reshape(-1, 3); return vv, f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
def fast(f, lo, hi, cell, sym):                                             # coarse pass first, the fine grid only near the surface
    c = cell * 4; ax = [np.arange(l, h + c, c) for l, h in zip(lo, hi)]; X = np.stack(np.meshgrid(*ax, indexing="ij"), -1); F = np.concatenate([f(q) for q in np.array_split(X.reshape(-1, 3), 8)]).reshape(X.shape[:3])
    from scipy.ndimage import map_coordinates
    af = [np.arange(l, x[-1] + cell / 2, cell) for l, x in zip(lo, ax)]; shp = [len(q) for q in af]; I = np.stack(np.meshgrid(*[np.arange(m) / 4 for m in shp], indexing="ij"), 0).reshape(3, -1); g = map_coordinates(F, I, order=1, mode="nearest"); k = np.abs(g) < c * 2.2
    Y = np.stack([af[j][(I[j][k] * 4 + .5).astype(int)] for j in range(3)], 1); g[k] = np.concatenate([f(q) for q in np.array_split(Y, 12)]); g = g.reshape(shp)
    v, t, _, _ = marching_cubes(g, 0.0, spacing=(cell,) * 3); v = v + lo; zero = (v[:, 0] < 1e-6) if sym else np.zeros(len(v), bool); e = .5
    for _ in range(6):
        gr = np.stack([(f(v + dv) - f(v - dv)) / (2 * e) for dv in np.eye(3) * e], 1); gr[zero, 0] = 0; m = (gr * gr).sum(1); st = (f(v) / np.maximum(m, .05))[:, None] * gr; ln = np.linalg.norm(st, axis=1); v = v - st * np.minimum(1, cell / np.maximum(ln, 1e-9))[:, None]; v[zero, 0] = 0
    r = np.abs(f(v)); print("   pe suprafata max", r.max().round(3), "p99,9", np.percentile(r, 99.9).round(4), "varfuri", len(v)); return v, t
def join(*m):
    V, F, Q, n = [], [], [], 0
    for x in m: v, t = x[:2]; V.append(v); F.append(t + n); Q.append(x[2] if len(x) > 2 else areal(v, t)); n += len(v)
    return np.vstack(V), np.vstack(F), np.vstack(Q)
def areal(v, t):                                                            # vertex normals of a swept grid
    c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); q = np.zeros_like(v)
    for i in range(3): np.add.at(q, t[:, i], c)
    return q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]
def grad(f, m, sym=False):                                                  # the surface's own normals, faces turned outwards
    v, t = m[:2]; q = np.stack([f(v + dv) - f(v - dv) for dv in np.eye(3) * .4], 1)
    if sym: q[v[:, 0] < 1e-3, 0] = 0
    q /= np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]; c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); bad = (c * q[t].sum(1)).sum(1) < 0; t = t.copy(); t[bad] = t[bad][:, ::-1]; return v, t, q
def swp(R, capa, capb):                                                     # a swept part with outward normals
    v, t = tube(R, capa, capb); c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); m = t.max() // 96; ctr = R.mean(1)[np.minimum(t[:, 0] // R.shape[1], len(R) - 1)]; t = t if ((v[t].mean(1) - ctr) * c).sum() > 0 else t[:, ::-1]; return v, t, areal(v, t)
def plane(pp, tt): return lambda p: (p - pp) @ tt
soft = lambda x, r: r * np.logaddexp(0, x / r)                              # confirmed borders (zone_curate.py)
u_ = lambda p: .77 * p[:, 0] - .64 * p[:, 2]
b_bj = lambda p: np.minimum(u_(p) - (500 + 15 * np.clip((p[:, 1] + 225) / 225, -1, 1) - np.maximum(p[:, 1] - 130, 0) - soft(-470 - p[:, 1], 8) * 1.5), p[:, 0] - 300)
b_ai = lambda p: p[:, 0] - (185 - 3 * (p[:, 2] + 70) / 220) - np.minimum(soft((p[:, 1] + 160) * 2.6, 22) + soft((-512 - p[:, 1]) * 1.4, 18), 235)
b_et = lambda p: p[:, 2] - (50 - .065 * soft(p[:, 1] - 70, 25))
R3 = len(pre); ra, rb = np.argmin(np.abs(path[:, 1] + 655)), np.argmin(np.abs(path[:, 1] - 420)); pa, pb = k1 + 3, np.argmin(np.abs(path[:, 1] + 690))
# BBK (12-29, v355): where the blended part of the upper arm hands over to its own rows; with the leg further aft (ASG) the blend still swells the arm 1.5 m at 760 (a ring), nothing past 804
ba, bbk = np.argmin(np.abs(C[:i0, 1] + 210)), np.argmin(np.abs(C[:i0, 1] + float(os.environ.get("BBK", 760)))); tC = np.gradient(C, axis=0); tC /= np.linalg.norm(tC, axis=1)[:, None]
row = lambda i: R3 + (i - k1)                                               # path index -> BJ row
ASV, ASVB = float(os.environ.get("ASV", 0)), float(os.environ.get("ASVB", 60))   # ASV (12-28, v351): the AS foot | deck fillet C2 with this radius, ASVB the AS top | BS one (f_as above never reached the surface)
def f_all(p): return smin3(smin3(f_ai1(p), f_as0(p), ASV), f_bs(p), ASVB) if ASV > 0 else smin(smin(f_ai1(p), f_as0(p), 62), f_bs(p), 50)
print("corp + etaj + AI + AS + racordari"); v, t = fast(f_all, np.array([0, -832, -384.]), np.array([732, 1184, 352.]), CELL, True)
v, t = v, t; pB = lambda p: np.minimum(plane(C[ba], tC[ba])(p), plane(C[bbk], -tC[bbk])(p)); pJ = lambda p: np.minimum(plane(path[ra], tan[ra])(p), plane(path[rb], -tan[rb])(p))
isBS = lambda p: np.minimum(f_as0(p), f_body(p)) - f_bs(p)
def part(m, g): return clip(*m, g), clip(*m, lambda p: -g(p))
hfl = (lambda p: p[:, 2] - HFZ + 1) if HFL else (lambda p: np.full(len(p), 1e3))   # HFL: everything below deck 1 is the wing's
H, rest = part((v, t), lambda p: np.minimum(np.minimum(np.minimum(np.minimum(-f_h(p) - f_ai0(p), f_body(p) - f_aic(p)), p[:, 1] + 480), hfl(p)), (at(p[:, 0]) - drop(p[:, 1]) - 52 - p[:, 2]))); bsm, rest = part(rest, isBS); bsm = clip(*bsm, lambda p: pB(p) - 1.5); bjm, rest = part(rest, b_bj); bjm = clip(*bjm, lambda p: pJ(p) - 1.5)
asm, rest = part(rest, lambda p: np.minimum(np.minimum(np.minimum(f_body(p), f_ai0(p)) - f_as0(p), p[:, 2] - 125), 199 + ASG * 60 * step(p[:, 2], 200, 240) - p[:, 0])); b_st = lambda p: p[:, 0] - (185 - 3 * (p[:, 2] + 70) / 220) - soft((p[:, 1] - 10) * .16, 12)   # deck | hangar roof: one plane, bent outwards ahead
def b_aib(p): w, q = step(p[:, 1], -300, -150), step(p[:, 2], 0, 40); return (1 - w) * b_ai(p) + w * (q * b_st(p) + (1 - q) * (f_body(p) - f_aic(p)))   # aft the confirmed plane, ahead and low the middle of the fillet
aim, rest = part(rest, b_aib); etm, com = part(rest, lambda p: (lambda w: (f_corp(p) - f_etaj(p)) * w + (p[:, 2] - 34) * (1 - w))(step(p[:, 1], -330, -200)))
OUT.update({k: grad(f_all, q, True) for k, q in (("H", H), ("AS", asm), ("AI", aim), ("CORP etaj", etm), ("CORP", com))}); bsm, bjm = grad(f_all, bsm), grad(f_all, bjm)
print("PI + ARCU"); v, t = fast(f_pi, np.array([0, -1104, -380.]), np.array([640, 520 if PIR else 220, 60.]), CELL, True); bj2, pim = part((v, t), lambda p: f_pi0(p) - f_bj(p)); pQ = lambda p: np.minimum(plane(path[pa], tan[pa])(p), plane(path[pb], -tan[pb])(p)); bj2 = clip(*bj2, lambda p: pQ(p) - 1.5); OUT["PI (ARCU)"] = grad(f_pi, pim, True); bj2 = grad(f_pi, bj2)
BSr = BS[:ba + 1].copy(); vb_ = BSr.reshape(-1, 3); gb_ = np.stack([f_bs(vb_ + dv) - f_bs(vb_ - dv) for dv in np.eye(3) * .5], 1); gb_ /= np.maximum(np.linalg.norm(gb_, axis=1), 1e-9)[:, None]; BSr = (vb_ - (f_bs(vb_) * step(-vb_[:, 1], 135, 200))[:, None] * gb_).reshape(BSr.shape)      # the rows run into the implicit part without a step
PARTS = {"BS": [swp(BSr, True, False), bsm, swp(BS[bbk:], False, False)]}
qv = d["v"][np.unique(d["t"][d["o"] == n.index("an_brat_fata_S")])] * [-1, 1, 1]; ys = np.arange(880, 1246, 15.0); pc = np.array([(qv[np.abs(qv[:, 1] - t_) < 5].max(0) + qv[np.abs(qv[:, 1] - t_) < 5].min(0)) / 2 for t_ in ys]); fit = [np.polyfit(ys, pc[:, k], 3) for k in range(3)]
for _ in range(3):                                                          # centres and half axes of the arm in planes across it, smooth cubics along y
    pc = np.stack([np.polyval(f_, ys) for f_ in fit], 1); tq = np.gradient(pc, axis=0); tq /= np.linalg.norm(tq, axis=1)[:, None]; ce, ha, hb, ua = [], [], [], []
    for c_, t_ in zip(pc, tq):
        k = (np.abs((qv - c_) @ t_) < 5) & (np.linalg.norm(qv - c_, axis=1) < 95); X = qv[k] - c_; X -= np.outer(X @ t_, t_); w_ = np.array([.82, .08, -.56]); w_ -= t_ * (w_ @ t_); w_ /= np.linalg.norm(w_); n_ = np.cross(t_, w_); xx, yy = X @ w_, X @ n_; ce.append(c_ + w_ * (xx.max() + xx.min()) / 2 + n_ * (yy.max() + yy.min()) / 2); ha.append(np.ptp(xx) / 2); hb.append(np.ptp(yy) / 2)
    fit = [np.polyfit(ys, np.array(ce)[:, k], 3) for k in range(3)]
fa, fb = np.polyfit(ys, ha, 2), np.polyfit(ys, hb, 2); print("BF semiaxe la y 1000 / 1200:", np.polyval(fa, 1000).round(1), np.polyval(fb, 1000).round(1), "/", np.polyval(fa, 1200).round(1), np.polyval(fb, 1200).round(1))
yb = np.arange(900, 1226, 15.0); Pf = np.vstack([np.stack([np.polyval(f_, yb) for f_ in fit], 1), [[474, 1276, -246], [464, 1300, -258], [454, 1340, -269], [443, 1384, -283], [428, 1440, -298]]]); sf = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Pf, axis=0), axis=1))]; st = np.arange(0, sf[-1], 2.0); pf = gaussian_filter1d(CubicSpline(sf, Pf)(st), 9, axis=0, mode="nearest"); tf = np.gradient(pf, axis=0); tf /= np.linalg.norm(tf, axis=1)[:, None]; Uf = np.array([.82, .08, -.56]) - tf * (tf @ np.array([.82, .08, -.56]))[:, None]; Uf /= np.linalg.norm(Uf, axis=1)[:, None]
ky = [900, 1000, 1100, 1200, 1238, 1262, 1284, 1306, 1328, 1350, 1372, 1394, 1410, 1440]; ka = [np.polyval(fa, q) for q in (900, 1000, 1100, 1200)]; kb = [np.polyval(fb, q) for q in (900, 1000, 1100, 1200)]
g1 = PchipInterpolator(ky, ka + [42, 43.5, 49, 52.5, 49, 42, 33.5, 24, 17, 10]); g2 = PchipInterpolator(ky, kb + [26, 32, 43, 49.5, 47, 40.5, 32.5, 23.5, 17, 10])
Lc = 16.0; Af, Bf = gaussian_filter1d(g1(np.clip(pf[:, 1], 900, 1440)), 6, mode="nearest"), gaussian_filter1d(g2(np.clip(pf[:, 1], 900, 1440)), 6, mode="nearest"); s0 = (np.argmin(np.abs(pf[:, 1] - 1419)) * 2.0 - Lc); Wf = np.cross(tf, Uf); tp = cKDTree(pf); ix = np.arange(len(pf)); CP_, CU_, CW_, CA_, CB_ = [CubicSpline(ix, q) for q in (pf, Uf, Wf, Af, Bf)]
def f_sw(p):                                                                # the arm's ellipse closed by an ogive along its own path, one formula (no ring), cubic along the path
    i = tp.query(p, workers=4)[1]; x = np.clip(i + ((p - pf[i]) * tf[i]).sum(1) / 2.0, 0, len(pf) - 1.0)
    for _ in range(2): c_ = CP_(x); t_ = CP_(x, 1); x = np.clip(x + ((p - c_) * t_).sum(1) / (t_ * t_).sum(1), 0, len(pf) - 1.0)
    r_ = p - CP_(x); A_, B_ = CA_(x), CB_(x); u, v, h = np.abs((r_ * CU_(x)).sum(1)) / A_, np.abs((r_ * CW_(x)).sum(1)) / B_, np.maximum((x * 2.0 - s0) / Lc, 0); q = np.maximum(np.sqrt(u * u + v * v + h * h), 1e-6); g = np.sqrt((u / A_) ** 2 + (v / B_) ** 2 + (h / Lc) ** 2) / q + 1e-9; return (q - 1) / g
bt = d["t"][d["o"] == n.index("an_brat_fata_S")]; q = d["v"][bt] * [-1, 1, 1]; q = q[(q[:, :, 1].min(1) > 940)]; cb_ = q.mean(1); nb = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ok = (np.linalg.norm(nb, axis=1) > 1e-6) & (f_sw(cb_) > -4); cb_, nb = cb_[ok], nb[ok] / np.linalg.norm(nb[ok], axis=1)[:, None]; core = pf[cKDTree(pf).query(cb_)[1]]; nb *= np.sign(((cb_ - core) * nb).sum(1))[:, None]; tb_ = cKDTree(cb_)
def f_mesh(p): dd, i = tb_.query(p, k=10, workers=4); w = 1 / (dd + 1.0) ** 2; w /= w.sum(1)[:, None]; return (((p[:, None] - cb_[i]) * nb[i]).sum(2) * w).sum(1)
iy = np.argmin(np.abs(pf[:, 1] - 1216)); CUT = (pf[iy], tf[iy])
def f_bf(p): w = step((p - CUT[0]) @ CUT[1], 0, 52); return f_mesh(p) * (1 - w) + f_sw(p) * w
ie = np.argmin(np.abs(path[:, 1] - 1328)); f_bje = lambda p: smax(f_bj(p), plane(path[ie], tan[ie])(p), 112)                 # BJ closes round inside the tip
f_tip = lambda p: smin(f_bje(p), f_bf(p), 14 + 54 * step(p[:, 1], 1084, 1192) - 26 * step(p[:, 1], 1192, 1330))
rc = np.argmin(np.abs(path[:, 1] - 1020)); v, t = fast(f_tip, np.array([372, 984, -372.]), np.array([612, 1440, -96.]), 2.0, False)
v, t = clip(v, t, lambda p: plane(path[rc], tan[rc])(p) - 1.5); bfm, bj3 = part((v, t), lambda p: f_bje(p) - f_bf(p)); beyond = plane(*CUT); skin = clip(*bfm, lambda p: plane(path[rc], tan[rc])(p) - 60)
OUT["BF varf"] = grad(f_tip, skin[:2]); bj3 = grad(f_tip, bj3); print("BF: abatere suprafata noua fata de brat la taietura", np.percentile(np.abs(f_sw(cb_[np.abs(cb_[:, 1] - 1205) < 8])), [50, 95, 100]).round(2))
PARTS["BJ"] = [swp(BJ[:row(pa) + 1], False, False), bj2, swp(BJ[row(pb):row(ra) + 1], False, False), bjm, swp(BJ[row(rb):row(rc) + 1], False, False), bj3]
print("BS: abatere suprafata racordata fata de randurile confirmate (y -230..-300, -700..-750)", [np.abs(f_bs(G[i])).max().round(3) for i in (ba + 5, ba + 40, bbk - 40, bbk - 5)])
# inner walls: the border surface of each piece, 1 m under the skin
L_h = lambda p: np.minimum(np.minimum(np.minimum(np.minimum(-f_h(p) - f_ai0(p), f_body(p) - f_aic(p)), p[:, 1] + 480), hfl(p)), at(p[:, 0]) - drop(p[:, 1]) - 52 - p[:, 2])
L_as = lambda p: np.minimum(np.minimum(np.minimum(f_body(p), f_ai0(p)) - f_as0(p), p[:, 2] - 125), 199 + ASG * 60 * step(p[:, 2], 200, 240) - p[:, 0])
L_et = lambda p: (lambda w: (f_corp(p) - f_etaj(p)) * w + (p[:, 2] - 34) * (1 - w))(step(p[:, 1], -330, -200))
LAB = {"H": lambda p: L_h(p), "BS": lambda p: np.minimum(-L_h(p), isBS(p)), "BJ": lambda p: np.minimum(np.minimum(-L_h(p), -isBS(p)), b_bj(p))}
rest_ = lambda p: np.minimum(np.minimum(-L_h(p), -isBS(p)), -b_bj(p))
LAB["AS"] = lambda p: np.minimum(rest_(p), L_as(p)); LAB["AI"] = lambda p: np.minimum(np.minimum(rest_(p), -L_as(p)), b_aib(p))
LAB["CORP etaj"] = lambda p: np.minimum(np.minimum(np.minimum(rest_(p), -L_as(p)), -b_aib(p)), L_et(p)); LAB["CORP"] = lambda p: np.minimum(np.minimum(np.minimum(rest_(p), -L_as(p)), -b_aib(p)), -L_et(p))
def wall(L, f, m, sym, cell=3.0, dep=1.0):
    lo, hi = m[0].min(0) - 9, m[0].max(0) + 9; lo[0] = 0 if sym else lo[0]; ax = [np.arange(l, h + cell, cell) for l, h in zip(lo, hi)]; X = np.stack(np.meshgrid(*ax, indexing="ij"), -1); g = np.concatenate([L(q) for q in np.array_split(X.reshape(-1, 3), 24)]).reshape(X.shape[:3])
    if g.min() >= 0 or g.max() <= 0: return np.zeros((0, 3)), np.zeros((0, 3), int)
    v, t, _, _ = marching_cubes(g, 0.0, spacing=(cell,) * 3); v += lo; zero = (v[:, 0] < 1e-6) if sym else np.zeros(len(v), bool); e = .5
    for _ in range(5):
        gr = np.stack([(L(v + dv) - L(v - dv)) / (2 * e) for dv in np.eye(3) * e], 1); gr[zero, 0] = 0; q = (gr * gr).sum(1); st = (L(v) / np.maximum(q, .05))[:, None] * gr; ln = np.linalg.norm(st, axis=1); v = v - st * np.minimum(1, .7 * cell / np.maximum(ln, 1e-9))[:, None]; v[zero, 0] = 0
    return clip(v, t, lambda p: -f(p) - dep)
ALL = {k: ([OUT[k]], []) for k in ("H", "AS", "AI", "CORP etaj", "CORP", "PI (ARCU)", "BF varf")}; ALL["BS"] = (PARTS["BS"], []); ALL["BJ"] = (PARTS["BJ"], [])
for k in ("H", "AS", "AI", "CORP etaj", "CORP"): ALL[k][1].append(wall(LAB[k], f_all, OUT[k], True))
ALL["BS"][1].append(wall(LAB["BS"], f_all, bsm, False)); ALL["BJ"][1].append(wall(LAB["BJ"], f_all, bjm, False))
L_pi = lambda p: f_bj(p) - f_pi0(p); ALL["PI (ARCU)"][1].append(wall(L_pi, f_pi, OUT["PI (ARCU)"], True)); ALL["BJ"][1].append(wall(lambda p: -L_pi(p), f_pi, bj2, False))
L_tp = lambda p: f_bje(p) - f_bf(p); ALL["BF varf"][1].append(wall(lambda p: np.minimum(L_tp(p), plane(path[rc], tan[rc])(p) - 60), f_tip, OUT["BF varf"], False, 2.0)); ALL["BJ"][1].append(wall(lambda p: -L_tp(p), f_tip, bj3, False, 2.0))
# blue nacelles: ribs on the surface itself (rounded, 1.6 m proud, 2.5 m deep) over a dark strip
def onto(f, p):
    for _ in range(8): g_ = np.stack([f(p + dv) - f(p - dv) for dv in np.eye(3) * .5], 1); p = p - (f(p) / np.maximum((g_ * g_).sum(1), .05))[:, None] * g_
    g_ = np.stack([f(p + dv) - f(p - dv) for dv in np.eye(3) * .5], 1); return p, g_ / np.linalg.norm(g_, axis=1)[:, None]
def slab(P, N_, hi, lo):                                                    # closed slab over a grid of surface points: top at hi(u, v), bottom at lo
    m, k = P.shape[:2]; T_, B_ = P + N_ * hi[..., None], P + N_ * lo; v = np.vstack([T_.reshape(-1, 3), B_.reshape(-1, 3)]); I = np.arange(m * k).reshape(m, k); q = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); o_ = m * k; t = [q[:, [0, 1, 2]], q[:, [0, 2, 3]], q[:, [0, 2, 1]] + o_, q[:, [0, 3, 2]] + o_]; b = np.r_[I[:, 0], I[-1, 1:], I[::-1, -1][1:], I[0, ::-1][1:-1]]; bn = np.roll(b, -1); t += [np.stack([b, b + o_, bn], 1), np.stack([bn, b + o_, bn + o_], 1)]; return v, np.concatenate(t)
def band(f, pos, L, w, pitch, rib, n0=9):                                   # pos(s, c) -> first guess, s along 0..L, c across -1..1; half width w(s)
    R_, B_ = [], []
    for k in range(int((L - 4) // pitch)):
        a0 = 4 + k * pitch; u, c = np.meshgrid(np.linspace(0, 1, 7), np.linspace(-1, 1, n0), indexing="ij"); P, N_ = onto(f, pos((a0 + u * rib).ravel(), c.ravel() * w(a0 + u * rib).ravel())); h = 1.6 * (1 - (2 * u - 1) ** 4) * (1 - .55 * c ** 6); R_.append(slab(P.reshape(7, n0, 3), N_.reshape(7, n0, 3), h, -2.5))
    ss_ = np.linspace(0, L, int(L // 5) + 2); u, c = np.meshgrid(ss_, np.linspace(-1, 1, n0), indexing="ij"); P, N_ = onto(f, pos(u.ravel(), c.ravel() * (w(u).ravel() + 1.5))); B_.append(slab(P.reshape(len(ss_), n0, 3), N_.reshape(len(ss_), n0, 3), np.full((len(ss_), n0), .35), -2.5))
    def jn(M): V, T_, o_ = [], [], 0; [None for v, t in M if not (V.append(v), T_.append(t + o_))]; return M
    def cat(M):
        V, T_, o_ = [], [], 0
        for v, t in M: V.append(v); T_.append(t + o_); o_ += len(v)
        return np.vstack(V), np.concatenate(T_)
    return cat(R_), cat(B_)
sa = np.arange(len(ca)) * 2.0; ka0 = np.argmin(np.abs(ca[:, 1] + 150)); ka1 = np.argmin(np.abs(ca[:, 1] + (720 if PIR else 800))); La = (ka1 - ka0) * 2.0; nca = np.stack([-tca[:, 1], tca[:, 0]], 1); nca *= np.sign(nca[ka0:ka1, 0].mean())
def pos_a(u, c): x = sa[ka0] + u; a_, y_ = np.interp(x, sa, ca[:, 0]), np.interp(x, sa, ca[:, 1]); nx, ny = np.interp(x, sa, nca[:, 0]), np.interp(x, sa, nca[:, 1]); hw = np.interp(x, sa, hwid); th = c / 25.0; e_ = hw - 25 + 25 * np.cos(th); return np.stack([a_ + nx * e_, y_ + ny * e_, zm(y_) + 25 * np.sin(th)], 1)
wa = lambda u: 14.5 * np.sqrt(np.clip(np.minimum(u, La - u) / 40 + .12, 0, 1))
NA = band(f_pi, pos_a, La, wa, 15.0, 9.0)
ang = np.radians(np.linspace(0, 122, 400)); ocx, ocy = 0.0, -30.0; RR = []    # PI: lines at constant distance from the outline
for q in ang:
    rr = np.arange(30, 500 if PIR else 260, 1.0); dd_ = d2(rr * np.sin(q) + ocx, rr * np.cos(q) + ocy); RR.append([rr[np.argmax(dd_ > -dm)] for dm in (46., 32., 18.)])
RR = np.array(RR); RR = np.stack([gaussian_filter1d(RR[:, j], 8, mode="nearest") for j in range(3)], 1); mid = np.stack([RR[:, 1] * np.sin(ang), ocy + RR[:, 1] * np.cos(ang)], 1); sp = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]; Lp = float(np.interp(20, -mid[:, 1] + 60, sp)) if False else float(sp[np.argmax(mid[:, 1] < 20)])
def pos_p(u, c): x = np.clip(u, 0, sp[-1]); q = np.interp(x, sp, ang); r_ = np.interp(x, sp, RR[:, 1]) + c; a_, y_ = np.abs(r_ * np.sin(q)), ocy + r_ * np.cos(q); return np.stack([np.maximum(a_, .3), y_, zm(y_) + TH(y_) / 2 - 2], 1)
wp = lambda u: 13.0 * np.sqrt(np.clip((Lp - u) / 60 + .05, 0, 1))
NP = band(f_pi, pos_p, Lp, wp, 9.0, 6.6)
NAC = {"nacela_cyan_arcu": (NA[0], NA[1]), "nacela_cyan_PI": (NP[0], NP[1])}; print("nacele cyan: ARCU", round(La), "m, PI", round(Lp), "m pe jumatate;", [len(v[0][0]) for v in NAC.values()])
S2 = {"tip_p": path[rc] + tan[rc] * 60, "tip_t": tan[rc], "cut_p": CUT[0], "cut_t": CUT[1], "names": np.array(list(ALL))}
for k, ((v0, t0), (v1, t1)) in NAC.items(): S2[f"NAC|{k}|v"], S2[f"NAC|{k}|t"], S2[f"NAC|{k}_fond|v"], S2[f"NAC|{k}_fond|t"] = v0, t0, v1, t1
for k, (sk, wl) in ALL.items():
    S2[f"{k}|ns"], S2[f"{k}|nw"] = len(sk), len(wl)
    for i, m in enumerate(sk): S2[f"{k}|s{i}v"], S2[f"{k}|s{i}t"], S2[f"{k}|s{i}n"] = m[0], m[1], m[2]
    for i, m in enumerate(wl): S2[f"{k}|w{i}v"], S2[f"{k}|w{i}t"] = m[0], m[1]
    print(k, "parti", [len(m[0]) for m in sk], "pereti", [len(m[0]) for m in wl])
np.savez(f"{D}/neteda5.npz", **S2)
