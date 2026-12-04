# usage: blender -b <scene> --python cute_zone.py -- <out.json> [pieces,comma]   env ANG=25 CELLZ=40 MIN=6 SEP=3 (hidden-seam distance)
# Clean-lines pass (12-04, Adrian: "a few places where lines are not clean, edges or curves going in random directions"): on the smooth body
# pieces every edge whose dihedral angle exceeds ANG deg is a crease; creases are grouped in CELLZ m cells (ship coords, S side) into zones,
# ranked by count, with centre, size and max angle. Writes the zones as json (and prints the top ones) for close-up renders.
import bpy, bmesh, sys, json, os, math, numpy as np
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]
PCS = a[1].split(",") if len(a) > 1 else ["nava_CORP", "nava_CORP_etaj", "nava_AI_S", "nava_AS_S", "nava_BS_S", "nava_BJ_S", "nava_PI"]
ANG, CZ, MIN = float(os.environ.get("ANG", 25)), float(os.environ.get("CELLZ", 40)), int(os.environ.get("MIN", 6)); xo = bpy.data.objects["nava"].matrix_world.translation.x
SEP = float(os.environ.get("SEP", 3))                                          # visible only: an edge on (within SEP m of) or inside another body piece is a hidden seam
TR = {}
for o in bpy.data.collections["NAVA_COMPLETA"].all_objects:
    if o.type == "MESH" and o.name.startswith("nava_") and not o.name.endswith("_D"):
        bm_ = bmesh.new(); bm_.from_mesh(o.data); bm_.transform(o.matrix_world); TR[o.name] = BVHTree.FromBMesh(bm_)
def hidden(nm, c):
    for k, t in TR.items():
        if k == nm: continue
        h = t.find_nearest(c)
        if h[0] is not None and (h[3] < SEP or (c - h[0]).dot(h[1]) < 0 and h[3] < 60): return True
    return False
Z = {}
for nm in PCS:
    o = bpy.data.objects.get(nm)
    if not o: continue
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); M = o.matrix_world
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        an = math.degrees(e.link_faces[0].normal.angle(e.link_faces[1].normal, 0))
        if an < ANG: continue
        c = M @ ((e.verts[0].co + e.verts[1].co) / 2); p = (c.x - xo, c.y, c.z)
        if nm.endswith("_D") or (nm in ("nava_CORP", "nava_CORP_etaj", "nava_PI") and p[0] > 0) or hidden(nm, c): continue
        k = (nm,) + tuple(int(math.floor(v / CZ)) for v in p); z = Z.setdefault(k, [0, 0.0, []]); z[0] += 1; z[1] = max(z[1], an); z[2].append(p)
R = []
for k, (n, mx, P) in Z.items():
    if n < MIN: continue
    P = np.array(P); R.append({"piesa": k[0], "n": n, "max_grade": round(mx, 1), "centru": [round(float(v)) for v in P.mean(0)], "marime": [round(float(v)) for v in np.ptp(P, 0)]})
R.sort(key=lambda r: -r["n"]); json.dump(R, open(OUT, "w"), indent=1)
for r in R[:30]: print("ZONA", r["piesa"], r["n"], r["max_grade"], r["centru"], r["marime"])
print("ZONE", len(R))
