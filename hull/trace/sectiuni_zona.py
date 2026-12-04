# Planar sections y = const of two blocks over one zone (night 2026-12-03, hangar guides groundwork): for each station, the segments where
# every mesh of REFERINTA (at x 0) and of a ship block (root offset removed) cuts the plane, kept inside the x / z box, S side only.
# Output npz: ref_<y> / nava_<y> = (n, 2, 2) segments in (x, z), ship coords. Plot with sectiuni_plansa.py.
# Usage: blender -b <scene> --python sectiuni_zona.py -- <out.npz>   env COL=NAVA_COMPLETA XOFF=-4800 Y=-150,-250,...,-750 BOX=-650,-120,-200,220
#   AX=x (12-04): planes x = const instead (Y lists the x values, BOX = y0,y1,z0,z1), segments in (y, z)
import bpy, sys, os, numpy as np
OUT = sys.argv[sys.argv.index("--") + 1]; E = os.environ.get; XO = float(E("XOFF", -4800))
YS = [float(t) for t in E("Y", "-150,-250,-350,-450,-550,-650,-750").split(",")]; x0, x1, z0, z1 = map(float, E("BOX", "-650,-120,-200,220").split(","))
AX = 0 if E("AX", "y") == "x" else 1; U = 1 if AX == 0 else 0
dg = bpy.context.evaluated_depsgraph_get(); bpy.context.scene.frame_set(1); R = {}
def tri(col, xo):
    V, T = [], []; n = 0
    for o in bpy.data.collections[col].all_objects:
        if o.type != "MESH": continue
        me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); M = o.matrix_world
        v = np.array([M @ x.co for x in me.vertices], float); v[:, 0] -= xo
        t = np.array([lt.vertices[:] for lt in me.loop_triangles], int).reshape(-1, 3); V.append(v); T.append(t + n); n += len(v); o.evaluated_get(dg).to_mesh_clear()
    return np.concatenate(V), np.concatenate(T)
for key, col, xo in (("ref", "REFERINTA", 0.0), ("nava", E("COL", "NAVA_COMPLETA"), XO)):
    v, t = tri(col, xo); P = v[t]
    for y in YS:
        d = P[:, :, AX] - y; s = np.sign(d); m = (s.min(1) < 0) & (s.max(1) > 0); Q, D = P[m], d[m]; seg = []
        for q, dd in zip(Q, D):
            pts = []
            for i, j in ((0, 1), (1, 2), (2, 0)):
                if dd[i] * dd[j] < 0: f = dd[i] / (dd[i] - dd[j]); p = q[i] + f * (q[j] - q[i]); pts.append((p[U], p[2]))
            if len(pts) == 2: seg.append(pts)
        seg = np.array(seg).reshape(-1, 2, 2)
        if len(seg): c = seg.mean(1); seg = seg[(c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > z0) & (c[:, 1] < z1)]
        R[f"{key}_{int(y)}"] = seg; print("SECT", key, int(y), len(seg))
np.savez_compressed(OUT, **R); print("SALVAT", OUT)
