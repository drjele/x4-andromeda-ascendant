# Safety pass on a whole block (asked 2026-11-29: clean lines / surfaces per component and in total): per mesh, faces, free / non-manifold
# edges, degenerate faces, signed volume (inside-out), creases over 60 deg; per pair of meshes, faces lying on each other (z-fighting: face
# centre within ZF m of the other mesh, normals parallel or opposite) and crossing triangles; the z-fighting spots are written to json.
# Usage: blender -b <scene> --python audit_nava.py -- <COL> <out.json> [frame]   env ZF=0.25
import bpy, bmesh, sys, os, json, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; COL, OUT = a[0], a[1]; FR = int(a[2]) if len(a) > 2 else 1; ZF = float(os.environ.get("ZF", .25))
sc = bpy.context.scene; sc.frame_set(FR); dg = bpy.context.evaluated_depsgraph_get(); D = {}
for o in bpy.data.collections[COL].all_objects:
    if o.type != "MESH": continue
    e = o.evaluated_get(dg); me = e.to_mesh(); bm = bmesh.new(); bm.from_mesh(me); bm.transform(o.matrix_world); bm.normal_update()
    ed = [len(x.link_faces) for x in bm.edges]; free = sum(1 for c in ed if c == 1); nm = sum(1 for c in ed if c > 2)
    deg = sum(1 for f in bm.faces if f.calc_area() < 1e-6); cr = sum(1 for x in bm.edges if len(x.link_faces) == 2 and x.calc_face_angle(0) > math.radians(60))
    vol = bm.calc_volume(signed=True); V = [v.co.copy() for v in bm.verts]; F = [[v.index for v in f.verts] for f in bm.faces]
    C = np.array([f.calc_center_median() for f in bm.faces]); N = np.array([f.normal for f in bm.faces]); A = np.array([f.calc_area() for f in bm.faces])
    D[o.name] = dict(bvh=BVHTree.FromPolygons(V, F, epsilon=0.0), C=C, N=N, A=A, lo=np.min(np.array(V), 0), hi=np.max(np.array(V), 0))
    print(f"PIESA {o.name:34s} fete {len(F):7d} libere {free:5d} ne-manifold {nm:4d} degenerate {deg:4d} cute>60 {cr:5d} volum {vol / 1e6:9.3f} mil")
    bm.free(); e.to_mesh_clear()
names = sorted(D); spots = []
for i, p in enumerate(names):
    for q in names[i + 1:]:
        P, Q = D[p], D[q]
        if (P["lo"] > Q["hi"] + 1).any() or (Q["lo"] > P["hi"] + 1).any(): continue
        cross = len(P["bvh"].overlap(Q["bvh"]))
        zf = []; za = 0.0
        for k in np.where((P["C"] >= Q["lo"] - 1).all(1) & (P["C"] <= Q["hi"] + 1).all(1))[0]:
            r = Q["bvh"].find_nearest(Vector(P["C"][k]), ZF)
            if r[0] is not None and abs(Vector(P["N"][k]).dot(r[1])) > .95: zf.append(P["C"][k]); za += P["A"][k]
        if cross or zf:
            print(f"PERECHE {p} x {q}: triunghiuri care se taie {cross}, fete lipite {len(zf)} ({za:.0f} m2)")
            if zf: z = np.array(zf); spots.append(dict(a=p, b=q, n=len(zf), arie=round(za), lo=z.min(0).round(1).tolist(), hi=z.max(0).round(1).tolist(), pts=z[::max(len(z) // 400, 1)].round(2).tolist()))
json.dump(spots, open(OUT, "w")); print("AUDIT", COL, len(names), "piese, perechi cu fete lipite", len(spots))
