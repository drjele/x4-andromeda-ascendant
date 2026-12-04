# Decorations in relief, stage 2 (asked 2026-11-29: "decorations with clean lines and surfaces, a little in relief, like the ones on
# nava_capac_086"): the reference decoration seen along its own plane normal (PCA), its triangles rasterised at RES m, closed, holes filled,
# the largest part kept; the outline = the 0.5 level of the mask blurred SIG m (one continuous smooth curve, no steps), resampled every DS m.
# The top: H m over the host at full width, a rounded rim of width RIM (smoothstep on the distance to the outline), rim SINK m inside the
# host so there is no slit; every point laid on OUR host (ray along the plane normal, the host's own normal for the relief); the bottom 1 m
# under the host, closed at the outline. One closed solid (S side); the D side is its mirror when placed.
# REG=1 (default): each separate part (area > MINA m2) made regular - a strip of straight-tapered width on a smoothed centre line with round
# ends when it is long, else the ellipse of its moments (asked: regular shapes, not identical copies). All parts go in one object.
# REG=2 (2026-12-04, blue strips "watertight, variable width"): the strip keeps the reference's own width along its centre line, smoothed over
# WSIG of its length, scaled WS and held in [WMIN, WMAX] full width (necks / panels). The side wall follows the true border of the top mesh, so
# the solid is closed (the outline-indexed wall left slits where Delaunay cut the concave outline: v315 "etans False").
# Usage: python decor_relief.py <dump.npz> <out.npz>   env WS=1.3 WMIN=12 WMAX=46 WSIG=0.06 REG=1 MINA=40 H=3 RIM=2.5 SINK=0.15 RES=0.25 SIG=2.5 DS=1.0 GRID=1.5 CLOSE=3
import sys, os, numpy as np, trimesh
from scipy import ndimage
from scipy.spatial import Delaunay
from skimage import measure, draw
from skimage.morphology import skeletonize
from scipy.ndimage import gaussian_filter1d
from matplotlib.path import Path
Z = np.load(sys.argv[1]); OUT = sys.argv[2]; E = lambda k, d: float(os.environ.get(k, d))
REG, MINA = int(E("REG", 1)), E("MINA", 40); WS, WMIN, WMAX, WSIG = E("WS", 1.3), E("WMIN", 12), E("WMAX", 46), E("WSIG", .06)
H, RIM, SINK, RES, SIG, DS, GRID, CL = E("H", 3.0), E("RIM", 2.5), E("SINK", .15), E("RES", .25), E("SIG", 2.5), E("DS", 1.0), E("GRID", 1.5), E("CLOSE", 3)
rv, rt = Z["rv"], Z["rt"]; host = trimesh.Trimesh(Z["hv"], Z["ht"], process=False)
c = rv.mean(0); U, S, Vt = np.linalg.svd(rv - c, full_matrices=False); e1, e2, n = Vt
_, _, tid = host.nearest.on_surface([c]); n = n if np.dot(n, host.face_normals[tid[0]]) > 0 else -n; e2 = np.cross(n, e1)
uv = np.c_[(rv - c) @ e1, (rv - c) @ e2]; lo = uv.min(0) - 4 * SIG - RIM; shape = np.ceil((uv.max(0) + 4 * SIG + RIM - lo) / RES).astype(int) + 1
mask = np.zeros(shape, bool)
for t in rt:
    p = (uv[t] - lo) / RES; rr, cc = draw.polygon(p[:, 0], p[:, 1], shape); mask[rr, cc] = True
mask = ndimage.binary_closing(mask, iterations=int(CL / RES)); mask = ndimage.binary_fill_holes(mask); lab, k = ndimage.label(mask)
X, Y = np.meshgrid(lo[0] + np.arange(shape[0]) * RES, lo[1] + np.arange(shape[1]) * RES, indexing="ij")
def regular(m):                                                                 # REG: the part as a regular shape - a strip of linear width on a smooth centre line, or an ellipse
    d = ndimage.distance_transform_edt(m) * RES; sk = skeletonize(m); pts = np.argwhere(sk)
    if len(pts) < 3: return m, "pata"
    G = {tuple(p): [] for p in pts}
    for p in pts:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                q = (p[0] + dx, p[1] + dy)
                if (dx or dy) and q in G: G[tuple(p)].append(q)
    def far(a):
        dist = {a: 0}; prev = {a: None}; fr = [a]
        while fr:
            nx = []
            for u in fr:
                for w in G[u]:
                    if w not in dist: dist[w] = dist[u] + 1; prev[w] = u; nx.append(w)
            fr = nx
        b = max(dist, key=dist.get); return b, prev
    a, _ = far(tuple(pts[0])); b, prev = far(a); path = [b]
    while prev[path[-1]] is not None: path.append(prev[path[-1]])
    P = np.array(path, float); C = lo + P * RES; w = d[tuple(P.astype(int).T)]; L = np.sum(np.linalg.norm(np.diff(C, axis=0), axis=1)); wm = np.median(w)
    if L < 3 * 2 * wm:                                                          # compact: the ellipse of the same second moments
        q = np.c_[X[m], Y[m]]; c0 = q.mean(0); ev, V = np.linalg.eigh(np.cov((q - c0).T)); r = 2 * np.sqrt(ev); u = (np.c_[X.ravel(), Y.ravel()] - c0) @ V
        return ((u[:, 0] / r[0]) ** 2 + (u[:, 1] / r[1]) ** 2 <= 1).reshape(X.shape), "elipsa"
    seg = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; t = np.arange(0, seg[-1] + 1e-9, .5); C = np.c_[np.interp(t, seg, C[:, 0]), np.interp(t, seg, C[:, 1])]; w = np.interp(t, seg, w)
    sg = max(5.0, seg[-1] / 10) / .5; C = np.c_[gaussian_filter1d(C[:, 0], sg, mode="nearest"), gaussian_filter1d(C[:, 1], sg, mode="nearest")]
    if REG == 2: wl = np.clip(gaussian_filter1d(w, max(4.0, WSIG * seg[-1]) / .5, mode="nearest") * WS, WMIN / 2, WMAX / 2)   # own width, smoothed, bounded
    else: k1, k0 = np.polyfit(t, w, 1); wl = np.clip(k0 + k1 * t, .6 * wm, None)    # width: a straight taper, never pinched
    e0 = (C[0] - C[3]) / np.linalg.norm(C[0] - C[3]); e1 = (C[-1] - C[-4]) / np.linalg.norm(C[-1] - C[-4])
    C = np.vstack([C[0] + e0 * wl[0] * .5, C, C[-1] + e1 * wl[-1] * .5]); wl = np.r_[wl[0], wl, wl[-1]]
    F = np.full(X.shape, np.inf)
    for (cx, cy), r in zip(C[::2], wl[::2]): F = np.minimum(F, np.hypot(X - cx, Y - cy) - r)
    return F <= 0, "fasie"
parts = []
for i in range(1, k + 1):
    m = lab == i
    if m.sum() * RES * RES < MINA: continue
    if REG: m, kind = regular(m)
    else: kind = "liber"
    f = ndimage.gaussian_filter(m.astype(float), SIG / RES); cs = max(measure.find_contours(f, .5), key=len); o = lo + cs * RES
    sg_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; tt = np.arange(0, sg_[-1], DS); o = np.c_[np.interp(tt, sg_, o[:, 0]), np.interp(tt, sg_, o[:, 1])]
    if np.sum(o[:-1, 0] * o[1:, 1] - o[1:, 0] * o[:-1, 1]) < 0: o = o[::-1]
    parts.append((o, kind, sg_[-1]))
VS, FS, info, off = [], [], [], 0
for ol, kind, per in parts:
    inside = Path(ol).contains_points; fm = inside(np.stack(np.meshgrid(lo[0] + np.arange(shape[0]) * RES, lo[1] + np.arange(shape[1]) * RES, indexing="ij"), -1).reshape(-1, 2)).reshape(shape)
    dist = ndimage.distance_transform_edt(fm) * RES
    gx, gy = np.meshgrid(np.arange(ol[:, 0].min(), ol[:, 0].max(), GRID), np.arange(ol[:, 1].min(), ol[:, 1].max(), GRID), indexing="ij"); g = np.c_[gx.ravel(), gy.ravel()]
    dg = ndimage.map_coordinates(dist, ((g - lo) / RES).T, order=1); g = g[(dg > .6 * GRID) & inside(g)]
    P2 = np.vstack([ol, g]); tri = Delaunay(P2).simplices; cen = P2[tri].mean(1); tri = tri[inside(cen)]
    d2 = np.r_[np.zeros(len(ol)), ndimage.map_coordinates(dist, ((g - lo) / RES).T, order=1)]; s = np.clip(d2 / RIM, 0, 1); hgt = H * s * s * (3 - 2 * s) - SINK
    O = c + P2[:, :1] * e1 + P2[:, 1:] * e2; best = np.full(len(O), np.inf); hp = np.zeros((len(O), 3)); hn = np.zeros((len(O), 3))
    for k0 in range(0, len(O), 2000):                                              # rays in batches: all at once peaked 32 GB on 12-04
        hit, ray, tri_id = host.ray.intersects_location(O[k0:k0 + 2000] + n * 300, np.tile(-n, (len(O[k0:k0 + 2000]), 1)), multiple_hits=True)
        for p, r, ti in zip(hit, ray + k0, tri_id):
            dd = abs(np.dot(p - O[r], n))
            if dd < best[r]: best[r] = dd; hp[r] = p; hn[r] = host.face_normals[ti]
    miss = ~np.isfinite(best)
    if miss.any(): q, _, ti = host.nearest.on_surface(O[miss]); hp[miss] = q; hn[miss] = host.face_normals[ti]
    nv = trimesh.Trimesh(hp, tri, process=False).vertex_normals; nv = np.where((nv * hn).sum(1, keepdims=True) < 0, -nv, nv)
    top = hp + nv * hgt[:, None]; bot = hp - nv * 1.0; m = len(P2); B = len(ol)
    ed = np.sort(np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]]), 1); u_, cnt = np.unique(ed, axis=0, return_counts=True); bd = {tuple(q) for q in u_[cnt == 1]}
    be = [(a, b) for t_ in tri for a, b in ((t_[0], t_[1]), (t_[1], t_[2]), (t_[2], t_[0])) if (min(a, b), max(a, b)) in bd]   # border edges, top orientation
    side = np.array([q for a, b in be for q in ((b, a, m + a), (b, m + a, m + b))])
    F = np.vstack([tri, tri[:, ::-1] + m, side]); V = np.vstack([top, bot]); me = trimesh.Trimesh(V, F, process=False); me.fix_normals()   # no vertex merge: two border points landing on one host point made it non-manifold
    VS.append(me.vertices); FS.append(me.faces + off); off += len(me.vertices); info.append((kind, round(per), bool(me.is_watertight)))
    print(f"RELIEF {os.path.basename(sys.argv[1])}: contur {B} pct ({per:.0f} m), {len(F)} fete, etans {me.is_watertight}, volum {me.volume:.0f} m3, raze ratate {int(miss.sum())}, inaltime max {hgt.max():.2f} m")
V, F = np.vstack(VS), np.vstack(FS)
print('PIESA', os.path.basename(sys.argv[1]), 'parti', info)
np.savez(OUT, v=V, f=F, ref=str(Z['ref']), host=str(Z['host']))
