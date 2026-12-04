# The reference decorations whose main material (largest area) is MAT (default Material_7, the slate blue of the series): one line per
# piece, "DECALB <name> <area, object units> <share of MAT> c <centre> ext <size>", ship coords (REFERINTA at x 0), S side only (x < 0). For the blue
# strips probe (night 2026-12-03); the host mapping comes from decor_inventar.txt.
# Usage: blender -b <scene> --python decor_albastre.py -- <out.txt>   env MAT=Material_7 MIN=0.5
import bpy, sys, os, numpy as np
OUT = sys.argv[sys.argv.index("--") + 1]; MAT = os.environ.get("MAT", "Material_7"); MIN = float(os.environ.get("MIN", .5)); L = []
for o in bpy.data.collections["REFERINTA"].all_objects:
    if o.type != "MESH" or not o.data.polygons: continue
    me = o.data; M = o.matrix_world; ar = {}
    for p in me.polygons:
        q = me.materials[p.material_index] if me.materials else None; k = q.name.split(".")[0] if q else None; ar[k] = ar.get(k, 0) + p.area
    tot = sum(ar.values()); sh = ar.get(MAT, 0) / max(tot, 1e-9)
    if sh < MIN: continue
    v = np.array([M @ x.co for x in me.vertices]); c = (v.min(0) + v.max(0)) / 2
    if c[0] > 0: continue
    L.append(f"DECALB {o.name} {tot:.0f} {sh:.2f} c {np.round(c).tolist()} ext {np.round(v.max(0) - v.min(0)).tolist()}")
open(OUT, "w").write("\n".join(sorted(L)) + "\n"); print("DECALB", len(L), "piese")
