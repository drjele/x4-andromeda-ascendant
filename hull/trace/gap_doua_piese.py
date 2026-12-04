# Where two pieces meet: the vertices of A within R m of B, binned along y, with the distance to B (gap) per bin and whether the nearest
# face of B looks towards A; tells a seam that leaves a slit (dark dotted line) from one that is closed.
# Usage: blender -b <scene> --python gap_doua_piese.py -- <A> <B> [R=15] [frame=1]
import bpy, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; A, B = a[0], a[1]; R = float(a[2]) if len(a) > 2 else 15; bpy.context.scene.frame_set(int(a[3]) if len(a) > 3 else 1); dg = bpy.context.evaluated_depsgraph_get()
def mesh(n):
    o = bpy.data.objects[n]; e = o.evaluated_get(dg); me = e.to_mesh(); V = [o.matrix_world @ v.co for v in me.vertices]; F = [p.vertices[:] for p in me.polygons]; e.to_mesh_clear(); return np.array(V), BVHTree.FromPolygons(V, F)
VA, _ = mesh(A); VB, TB = mesh(B); rows = []
for p in VA:
    r = TB.find_nearest(Vector(p), R)
    if r[0] is not None: rows.append((*p, r[3]))
r = np.array(rows); print("GAP", A, B, "varfuri la <", R, "m:", len(r))
if len(r):
    for y0 in np.arange(np.floor(r[:, 1].min() / 25) * 25, r[:, 1].max() + 25, 25):
        m = (r[:, 1] >= y0) & (r[:, 1] < y0 + 25)
        if m.sum(): q = r[m]; print(f"  y {y0:6.0f}..{y0 + 25:5.0f}: {m.sum():5d} varfuri, x {q[:, 0].min():7.1f}..{q[:, 0].max():7.1f}, z {q[:, 2].min():6.1f}..{q[:, 2].max():6.1f}, dist min {q[:, 3].min():.2f} med {np.median(q[:, 3]):.2f} max {q[:, 3].max():.2f}")
