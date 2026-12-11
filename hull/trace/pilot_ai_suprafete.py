# usage: .temp/venv_occt/bin/python pilot_ai_suprafete.py <ghidaje_ai_dedesubt.npz> <out_dir>   (2026-12-11, nava_AI pilot)
# The lower-wing stretch between the profile guides (y stations) built two ways, each an open tube (S half, ends open):
#   B  (Adrian's choice) OCCT: each guide = 4 interpolating B-spline edges between its 4 corners, the surface skinned EXACTLY through all guides
#      (BRepOffsetAPI_ThruSections), so the corners stay sharp lines; tessellated with a chordal deflection DEF m and an angular one ANG rad
#   A  (reference only) cage / SubD limit = uniform bicubic B-spline surface (periodic around, clamped along y), least squares on the guide rows (NU x NV)
# Corners of every guide (Adrian 12-11: kept exact): roof peak (highest point), outboard upper edge (lowest x), outboard lower edge (lowest z), body-joint
# bottom (lowest z within 15 m of the body wall). Each segment between two corners is refitted as a clamped cubic spline with its ends pinned (the
# marching-cubes noise of the v347 roof filtered out, the corners untouched) and resampled by arc length to SEG points; SY: the rows then smoothed across
# the stations (gaussian, SY stations; 0 = off). YMIN / YMAX (default -425 / -200): the stations used; aft of -425 the approved crescent end stays v347.
# Writes B.brep (the exact surface, for pilot_ai_piesa.py), A.npz / B.npz (v, t), ghidaje_randuri.npz and metrics.json (fit to the guides, crease between triangles away from the end rims, longest edge).
import json
import os
import sys

import numpy as np
import trimesh
from scipy.interpolate import BSpline
from scipy.ndimage import gaussian_filter1d

G, OD = np.load(sys.argv[1]), sys.argv[2]; E = lambda k, d: float(os.environ.get(k, d)); NU, NV, DEF = int(E("NU", 24)), int(E("NV", 8)), E("DEF", .15)
SEG = [int(x) for x in os.environ.get("SEG", "36,6,30,24").split(",")]; N = sum(SEG)   # points per segment: roof, outboard edge, underside, body wall
keys = sorted((k for k in G.files if E("YMIN", -425) <= int(k[1:]) <= E("YMAX", -200)), key=lambda k: int(k[1:])); Y = np.array([int(k[1:]) for k in keys], float)


def basis_periodic(n, u):                                                  # cubic periodic B-spline basis, n control points, u in [0, 1)
    t = np.arange(-3, n + 4) / n; B = BSpline.design_matrix(np.mod(u, 1), t, 3, extrapolate=False).toarray()[:, :n + 3]; M = np.zeros((len(u), n))
    for k in range(n + 3): M[:, k % n] += B[:, k]
    return M


def basis_clamped(n, v):                                                   # cubic clamped B-spline basis, n control points, v in [0, 1]
    t = np.r_[[0] * 3, np.linspace(0, 1, n - 2), [1] * 3]; return BSpline.design_matrix(np.clip(v, 0, 1 - 1e-12), t, 3).toarray()


def arclen(p):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]


def segment(p, n):                                                         # open polyline -> clamped cubic spline, ends pinned, n points by arc length (last excluded)
    s = arclen(p); nc = max(4, int(s[-1] / E("LSEG", 12))); s = s / s[-1]; B = basis_clamped(nc, s); C = np.zeros((nc, 2)); C[0], C[-1] = p[0], p[-1]   # one control point per LSEG m
    rhs = p - B[:, [0]] * C[0] - B[:, [-1]] * C[-1]; C[1:-1] = np.linalg.lstsq(B[:, 1:-1], rhs, rcond=None)[0]
    d = basis_clamped(nc, np.linspace(0, 1, 400)) @ C; sd = arclen(d); t = np.linspace(0, sd[-1], n + 1)[:-1]; return np.c_[np.interp(t, sd, d[:, 0]), np.interp(t, sd, d[:, 1])]


def ring(loop):                                                            # closed guide (x, y, z) -> N points: 4 corners exact, the segments between them clean splines
    p = loop[:, [0, 2]]; p = p[np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-6]]
    if np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1]) < 0: p = p[::-1]
    q = np.vstack([p, p[:1]]); s = arclen(q); t = np.arange(0, s[-1], 1.0); r = np.c_[np.interp(t, s, q[:, 0]), np.interp(t, s, q[:, 1])]
    r = np.roll(r, -int(np.argmax(r[:, 1])), axis=0); wall = r[:, 0] > r[:, 0].max() - 15
    cs = [0, int(np.argmin(r[:, 0])), int(np.argmin(r[:, 1])), int(np.where(wall)[0][np.argmin(r[wall, 1])])]
    assert cs == sorted(cs), f"corner order {cs}"; cs.append(len(r)); rr = np.vstack([r, r[:1]])
    return np.vstack([segment(rr[a:b + 1], n) for a, b, n in zip(cs[:-1], cs[1:], SEG)])


R = np.array([ring(G[k]) for k in keys])
if E("SY", 1.0) > 0: R = gaussian_filter1d(R, E("SY", 1.0), axis=0, mode="nearest")
D = np.stack([R[:, :, 0], np.repeat(Y[:, None], N, 1), R[:, :, 1]], -1)   # (stations, N, 3); corner columns at 0, SEG[0], SEG[0]+SEG[1], ...
CORN = np.cumsum([0] + SEG[:-1])


def grid_mesh(P):                                                          # (nv, nu, 3) grid -> triangles, u periodic
    nv, nu, _ = P.shape; i, j = np.meshgrid(np.arange(nv - 1), np.arange(nu), indexing="ij"); a = i * nu + j; b = i * nu + (j + 1) % nu; c = a + nu; d = b + nu
    return P.reshape(-1, 3), np.vstack([np.c_[a.ravel(), b.ravel(), d.ravel()], np.c_[a.ravel(), d.ravel(), c.ravel()]])


# --- A (reference only): least squares control net (Kronecker of the two bases), evaluated dense; rounds the corners
u = np.arange(N) / N; v = (Y - Y[0]) / (Y[-1] - Y[0]); K = np.kron(basis_clamped(NV, v), basis_periodic(NU, u)); C = np.linalg.lstsq(K, D.reshape(-1, 3), rcond=None)[0]
fitA = np.linalg.norm(K @ C - D.reshape(-1, 3), axis=1); ud, vd = np.arange(4 * N) / (4 * N), np.linspace(0, 1, 121)
vA, tA = grid_mesh((np.kron(basis_clamped(NV, vd), basis_periodic(NU, ud)) @ C).reshape(len(vd), len(ud), 3))

# --- B: OCCT, 4 edges per guide, skinned exactly through every guide
from OCP.BRep import BRep_Tool
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeEdge, BRepBuilderAPI_MakeWire
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepOffsetAPI import BRepOffsetAPI_ThruSections
from OCP.collections import HArray1_gp_Pnt
from OCP.GeomAPI import GeomAPI_Interpolate
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pnt

loft = BRepOffsetAPI_ThruSections(False, False, 1e-6); loft.SetSmoothing(False); loft.CheckCompatibility(False)
for row in D:
    w = BRepBuilderAPI_MakeWire(); ends = list(CORN) + [N]
    for a, b in zip(ends[:-1], ends[1:]):
        pts = np.vstack([row[a:b], row[b % N][None]]); arr = HArray1_gp_Pnt(1, len(pts))
        for i, p in enumerate(pts): arr.SetValue(i + 1, gp_Pnt(*map(float, p)))
        it = GeomAPI_Interpolate(arr, False, 1e-6); it.Perform(); w.Add(BRepBuilderAPI_MakeEdge(it.Curve()).Edge())
    loft.AddWire(w.Wire())
loft.Build(); shape = loft.Shape(); from OCP.BRepTools import BRepTools; BRepTools.Write_s(shape, f"{OD}/B.brep"); BRepMesh_IncrementalMesh(shape, DEF, False, E("ANG", .04), True); VB, TB = [], []; base = 0; ex = TopExp_Explorer(shape, TopAbs_FACE)
while ex.More():
    f = TopoDS.Face(ex.Current()); loc = TopLoc_Location(); tri = BRep_Tool.Triangulation_s(f, loc)
    if tri is not None:
        tr = loc.Transformation(); VB.append(np.array([[*tri.Node(i).Transformed(tr).Coord()] for i in range(1, tri.NbNodes() + 1)]))
        TB.append(np.array([[*tri.Triangle(i).Get()] for i in range(1, tri.NbTriangles() + 1)]) - 1 + base); base += tri.NbNodes()
    ex.Next()
mB = trimesh.Trimesh(np.vstack(VB), np.vstack(TB), process=True); mB.merge_vertices(digits_vertex=4); vB, tB = mB.vertices, mB.faces


def quality(v, t, skip_corners=False):                                     # crease between neighbouring triangles (deg) away from the end rims (10 m) and, for B, off the 4 corner lines
    m = trimesh.Trimesh(v, t, process=True); ec = m.vertices[m.face_adjacency_edges].mean(1); a = np.degrees(m.face_adjacency_angles); keep = (ec[:, 1] > Y[0] + 10) & (ec[:, 1] < Y[-1] - 10)
    if skip_corners:
        cl = D[:, CORN]; near = np.min([np.hypot(ec[:, 0] - np.interp(ec[:, 1], Y, cl[:, k, 0]), ec[:, 2] - np.interp(ec[:, 1], Y, cl[:, k, 2])) for k in range(len(CORN))], axis=0)
        keep &= near > 3
    a = a[keep]; return {"triunghiuri": int(len(m.faces)), "cuta_max_grade": round(float(a.max()), 2), "cuta_p99_grade": round(float(np.percentile(a, 99)), 3), "muchie_max_m": round(float(m.edges_unique_length.max()), 2)}


dB = trimesh.proximity.ProximityQuery(mB).on_surface(D.reshape(-1, 3))[1]
M = {"B_occt_prin_ghidaje": {"abatere_ghidaje_med_m": round(float(np.median(dB)), 3), "abatere_ghidaje_max_m": round(float(dB.max()), 3), **quality(vB, tB, True)},
     "A_cusca_subd": {"abatere_ghidaje_med_m": round(float(np.median(fitA)), 3), "abatere_ghidaje_max_m": round(float(fitA.max()), 3), "puncte_control": NU * NV, **quality(vA, tA)}}
np.savez(f"{OD}/A.npz", v=vA, t=tA); np.savez(f"{OD}/B.npz", v=vB, t=tB); np.savez(f"{OD}/ghidaje_randuri.npz", D=D, colturi=CORN)
json.dump(M, open(f"{OD}/metrics.json", "w"), indent=1, ensure_ascii=False); print(json.dumps(M, indent=1, ensure_ascii=False))
