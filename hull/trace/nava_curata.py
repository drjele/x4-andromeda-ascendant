# Safety pass repairs on the complete ship (asked 2026-11-29; found by the independent check, fable/RAPORT.md):
#  1. viewport depth precision: every 3D view clip CS..CE m (was 1..100000, which drew dotted lines on every border where two surfaces lie
#     centimetres apart along the view);
#  2. pleats: faces whose shading normals point against the face (folded layers, the black zig-zag on BS at y -206) wider than PW m², grown
#     RING rings, the vertices relaxed (boundary of the grown patch fixed), their corner normals taken from the relaxed surface;
#  3. surfaces lying on each other (groove PS | BS at y -52, comb tip | arm at y 1078..1097): the vertices of the piece that may move sunk
#     DEPTH m along their inward normal where they are within D0 m of the other piece and face the same way, fading to 0 at D1 m;
#  4. centre pieces made exactly symmetric: each x > 0 vertex put on the mirror of its x < 0 partner (nearest, within SYM m).
# Confirmed pieces are never moved. Usage: blender -b <scene> --python nava_curata.py -- <out.blend>
#   env CS=10 CE=30000 PW=0.01 RING=3 IT=20 D0=0.06 D1=0.6 DEPTH=0.35 SYM=0.15
import bpy, bmesh, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
OUT = sys.argv[sys.argv.index("--") + 1]; assert not os.path.exists(OUT); E = lambda k, d: float(os.environ.get(k, d))
CS, CE, PW, RING, IT, D0, D1, DEPTH, SYM = E("CS", 10), E("CE", 30000), E("PW", .01), int(E("RING", 3)), int(E("IT", 20)), E("D0", .06), E("D1", .6), E("DEPTH", .35), E("SYM", .15)
sc = bpy.context.scene; sc.frame_set(1); O = bpy.data.objects
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == "VIEW_3D": sp.clip_start, sp.clip_end = CS, CE
print("CLIP", CS, CE)
def corner_normals(me): cn = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get("vector", cn); return cn.reshape(-1, 3)
def set_normals(me, cn): me.normals_split_custom_set(cn.tolist())
def pleats(o):
    me = o.data; cn = corner_normals(me); lt = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lt); bad = []
    for p in me.polygons:
        if p.area > PW and np.dot(cn[p.loop_start:p.loop_start + p.loop_total].sum(0), p.normal) < 0: bad.append(p.index)
    if not bad: print("PLIURI", o.name, 0); return
    cn0 = corner_normals(me); bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); reg = {bm.faces[i] for i in bad}
    for _ in range(RING): reg |= {g for f in list(reg) for v in f.verts for g in v.link_faces}
    vin = {v for f in reg for v in f.verts}; inner = [v for v in vin if all(g in reg for g in v.link_faces)]
    for _ in range(IT): bmesh.ops.smooth_vert(bm, verts=inner, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); vn = {v.index: v.normal.copy() for v in vin}; ids = {f.index for f in reg}; bm.to_mesh(me); bm.free()
    cn = cn0.copy(); lt = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lt)
    for p in me.polygons:
        if p.index in ids:
            for l in p.loop_indices: cn[l] = vn[lt[l]]
    set_normals(me, cn); me.update()
    c2 = corner_normals(me); left = sum(1 for p in me.polygons if p.area > PW and np.dot(c2[p.loop_start:p.loop_start + p.loop_total].sum(0), p.normal) < 0)
    print("PLIURI", o.name, "fete", len(bad), "zona", len(ids), "varfuri relaxate", len(inner), "ramase", left)
def bvh_world(o):
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); M = o.matrix_world; t = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear(); return t
def sink(a, b):
    A, B = O[a], O[b]; tb = bvh_world(B); me = A.data; M = A.matrix_world; Mi = M.inverted(); R = M.to_3x3(); n = 0; mx = 0.0
    cn0 = corner_normals(me); vn = np.zeros((len(me.vertices), 3)); lt = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lt); np.add.at(vn, lt, cn0); vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    for i, v in enumerate(me.vertices):
        p = M @ v.co; r = tb.find_nearest(p, D1)
        if r[0] is None: continue
        nw = (R @ Vector(vn[i])).normalized()
        if nw.dot(r[1]) < .5: continue
        w = 1.0 if r[3] <= D0 else (D1 - r[3]) / (D1 - D0); co[i] = Mi @ (p - nw * DEPTH * w); n += 1; mx = max(mx, DEPTH * w)
    me.vertices.foreach_set("co", co.ravel()); set_normals(me, cn0); me.update(); print("SCUFUNDAT", a, "sub", b, "varfuri", n, "max", round(mx, 3), "m")
def symmetric(nm):
    o = O[nm]; me = o.data; cn0 = corner_normals(me); co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    neg = np.where(co[:, 0] < -1e-4)[0]; kd = KDTree(len(neg))
    for j, i in enumerate(neg): kd.insert(co[i] * [-1, 1, 1], j)
    kd.balance(); n = 0; mx = 0.0
    for i in np.where(co[:, 0] > 1e-4)[0]:
        q, j, d = kd.find(co[i])
        if d < SYM: mx = max(mx, d); co[i] = q; n += 1
    me.vertices.foreach_set("co", co.ravel()); set_normals(me, cn0); me.update(); print("SIMETRIC", nm, "varfuri", n, "abatere max", round(mx, 4))
for s in ("S", "D"):
    pleats(O[f"nava_BS_{s}"]); sink(f"nava_BS_{s}", "nava_PS"); sink(f"nava_brat_fata_{s}", f"nava_brat_fata_varf_{s}")
for nm in ("nava_CORP", "nava_CORP_etaj", "nava_PI"): symmetric(nm)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("CURATA", OUT)
