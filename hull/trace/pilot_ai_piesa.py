# usage: .temp/venv_occt/bin/python pilot_ai_piesa.py <v347.npz> <proba_dir>   (2026-12-11, nava_AI pilot) the whole nava_AI_S of the pilot as ONE welded mesh:
#   lifted crescent (pupa.npz, y < YCUT) + B sampled from its exact surface (B.brep) on a regular grid + v347's own nava_AI_S forward of YFRONT
#   (cut on the plane; not rebuilt yet: the U-rim end is the next step).
# Adrian 12-11: "suprafața AI nu este tocmai netedă": the OCCT mesher left 60 m slivers and the three parts were not welded (a shading line on each
# seam). So B is resampled as a grid (rows every DY m along y, columns = the crescent's own rim vertices by arc length between the 4 guide corners),
# its first row IS the crescent rim (welded), and its last row is zipped to the front rim with a strip, both rims ordered by polar angle (temporary: the front end is rebuilt next).
# Writes nava_AI_S.npz (ship-local coords).
import os
import sys

import numpy as np
import trimesh
from OCP.BRep import BRep_Builder
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepTools import BRepTools
from OCP.TopAbs import TopAbs_FACE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Shape

F347, P = sys.argv[1:3]; E = lambda k, d: float(os.environ.get(k, d)); YC, YF, DY = E("YCUT", -425), E("YFRONT", -200), E("DY", 3)


def arclen(p):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]


def rim(m, y):                                                             # boundary loop of m in the plane y: vertex ids, ccw in (x, z) from the roof peak, + the 4 corner positions
    u, c = np.unique(m.edges_sorted, axis=0, return_counts=True); be = u[c == 1]; be = be[np.all(np.abs(m.vertices[be][:, :, 1] - y) < 1e-3, axis=1)]; nb = {}
    big = max(trimesh.graph.connected_components(be), key=len); be = be[np.isin(be[:, 0], big)]   # the outer loop (at YFRONT v347 also cuts the old cavity: small loops)
    for a, b in be: nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    ends = [q for q in nb if len(nb[q]) == 1]; loop, prev = [ends[0] if ends else be[0, 0]], -1   # an open chain (a gap left by a removed sliver) is walked end to end
    while True:
        nx = [q for q in nb[loop[-1]] if q != prev]
        if not nx or nx[0] == loop[0]: break
        prev = loop[-1]; loop.append(nx[0])
    if ends: print("margine deschisă la y", y, ": gol de", round(float(np.linalg.norm(m.vertices[loop[0]] - m.vertices[loop[-1]])), 3), "m")
    loop = np.array(loop); p = m.vertices[loop][:, [0, 2]]
    if np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1]) < 0: loop, p = loop[::-1], p[::-1]
    k = int(np.argmax(p[:, 1])); loop, p = np.roll(loop, -k), np.roll(p, -k, axis=0); wall = p[:, 0] > p[:, 0].max() - 15
    cs = [0, int(np.argmin(p[:, 0])), int(np.argmin(p[:, 1])), int(np.where(wall)[0][np.argmin(p[wall, 1])])]; assert cs == sorted(cs), cs
    return loop, cs


def fractions(p, cs):                                                      # per vertex: (segment, arc-length fraction inside it)
    cs = cs + [len(p)]; pp = np.vstack([p, p[:1]]); out = []
    for i in range(4):
        s = arclen(pp[cs[i]:cs[i + 1] + 1]); out += [(i, f) for f in s[:-1] / s[-1]]
    return out


def clean(m):
    m.merge_vertices(digits_vertex=4); m.update_faces(m.nondegenerate_faces(height=1e-4)); m.remove_unreferenced_vertices(); return m


pupa = clean(trimesh.Trimesh(*[np.load(f"{P}/pupa.npz")[q] for q in "vt"], process=False)); d = np.load(F347); n = list(np.array(d["n"])); k = n.index("nava_AI_S")
front = clean(trimesh.intersections.slice_mesh_plane(trimesh.Trimesh(d["v"], d["t"][d["o"] == k], process=True), [0, 1, 0], [0, YF, 0]))
lp, csp = rim(pupa, YC); fr = fractions(pupa.vertices[lp][:, [0, 2]], csp)

sh = TopoDS_Shape(); BRepTools.Read_s(sh, f"{P}/B.brep", BRep_Builder()); faces = []; ex = TopExp_Explorer(sh, TopAbs_FACE)
while ex.More(): faces.append(BRepAdaptor_Surface(TopoDS.Face(ex.Current()))); ex.Next()
D = np.load(f"{P}/ghidaje_randuri.npz"); C0 = D["D"][0][D["colturi"]]                  # the 4 corners on the YCUT row
pt = lambda S, u, v: np.array(S.Value(u, v).Coord())
SEGF = {}
for S in faces:                                                            # which segment each face is, and its (u, v) orientation: v runs YCUT -> YFRONT, u from corner i to i+1
    u0, u1, v0, v1 = S.FirstUParameter(), S.LastUParameter(), S.FirstVParameter(), S.LastVParameter()
    if abs(pt(S, u0, v0)[1] - YC) > abs(pt(S, u0, v1)[1] - YC): v0, v1 = v1, v0
    a, b = pt(S, u0, v0), pt(S, u1, v0); i = int(np.argmin(np.linalg.norm(C0 - a, axis=1)))
    if np.linalg.norm(C0[(i + 1) % 4] - b) > np.linalg.norm(C0[(i + 1) % 4] - a): u0, u1 = u1, u0; i = int(np.argmin(np.linalg.norm(C0 - b, axis=1)))
    SEGF[i] = (S, u0, u1, v0, v1)
assert sorted(SEGF) == [0, 1, 2, 3], SEGF.keys()
NR = int(round((YF - YC) / DY)) + 1; rows = []
for j in range(NR):
    t = j / (NR - 1); row = []; iso = {}
    for i, (S, u0, u1, v0, v1) in SEGF.items():
        q = np.array([pt(S, u, v0 + t * (v1 - v0)) for u in np.linspace(u0, u1, 400)]); iso[i] = (q, arclen(q) / arclen(q)[-1])
    for i, f in fr:
        q, s = iso[i]; row.append([np.interp(f, s, q[:, c]) for c in range(3)])
    rows.append(row)
G = np.array(rows); G[0] = pupa.vertices[lp]                               # first row = the crescent rim itself (welded)
nv, nu = G.shape[:2]; ii, jj = np.meshgrid(np.arange(nv - 1), np.arange(nu), indexing="ij"); a = ii * nu + jj; b = ii * nu + (jj + 1) % nu
TB = np.vstack([np.c_[a.ravel(), b.ravel(), (b + nu).ravel()], np.c_[a.ravel(), (b + nu).ravel(), (a + nu).ravel()]]); VB = G.reshape(-1, 3)

ZIP = E("ZIP", 0) > 0                                                     # off: at YFRONT v347's section is the outer loop joined to the old cavity (open to the body wall)
lf, _ = rim(front, YF) if ZIP else (np.zeros(0, int), None); last = np.arange((nv - 1) * nu, nv * nu); off = len(VB)   # zip B's last row to the front rim, both ordered by polar angle around B's row
strip = []; i = j = 0; nf = len(lf)
if ZIP:
    c0 = G[-1][:, [0, 2]].mean(0); ang = lambda q: np.unwrap(np.arctan2(q[:, 1] - c0[1], q[:, 0] - c0[0]))                    # (the front's own corners differ: old cavity)
    A = ang(G[-1][:, [0, 2]]); Bk = ang(front.vertices[lf][:, [0, 2]]); A, Bk = A - A[0], Bk - A[0]; Bk -= 2 * np.pi * np.round((Bk[0]) / (2 * np.pi))
    sg = np.sign(A[-1] - A[0]); A, Bk = A * sg, Bk * sg;
while ZIP and (i < nu or j < nf):
    if j >= nf or (i < nu and A[i] <= Bk[j]): strip.append([last[i % nu], last[(i + 1) % nu], off + lf[j % nf]]); i += 1
    else: strip.append([last[i % nu], off + lf[(j + 1) % nf], off + lf[j % nf]]); j += 1
V = np.vstack([VB, front.vertices]); T = np.vstack([TB, front.faces + off] + ([np.array(strip)] if strip else []))
m = trimesh.util.concatenate([pupa, trimesh.Trimesh(V, T, process=False)]); m.merge_vertices(digits_vertex=4); m.update_faces(m.nondegenerate_faces(height=1e-5))
m.remove_unreferenced_vertices(); trimesh.repair.fix_winding(m); trimesh.repair.fix_inversion(m)
u, c = np.unique(m.edges_sorted, axis=0, return_counts=True); pb = m.vertices[u[c == 1]].mean(1)
print("GATA nava_AI_S", len(m.faces), "triunghiuri; muchii libere la y", YC, ":", int((np.abs(pb[:, 1] - YC) < 1).sum()), ", la y", YF, ":", int((np.abs(pb[:, 1] - YF) < 1).sum()), "; nemanifold", int((c > 2).sum()))
np.savez(f"{P}/nava_AI_S.npz", v=m.vertices, t=m.faces)
