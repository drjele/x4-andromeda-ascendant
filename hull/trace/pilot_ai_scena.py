# usage: blender -b <scene.blend> --python pilot_ai_scena.py -- <nava_AI npz> <out.blend> [mesh tag]   (2026-12-11, nava_AI pilot) the full v347 scene (blade
# animation, materials, labels) with nava_AI_S / nava_AI_D replaced by the pilot piece (D = S mirrored in x), saved as a NEW file next to it; same
# objects, names, parent ("nava") and materials; the npz coordinates are already the ship's local frame (the circuit texture is projected from object "nava", so it needs no UVs)
import sys

import bpy
import numpy as np

F, OUT = sys.argv[sys.argv.index("--") + 1:][:2]; d = np.load(F)
for side, sx in (("S", 1), ("D", -1)):                                     # npz: v / t of the S half (D mirrored here), or v_S, t_S, v_D, t_D
    o = bpy.data.objects[f"nava_AI_{side}"]; old = o.data
    v, t = (d[f"v_{side}"], d[f"t_{side}"]) if f"v_{side}" in d.files else (d["v"] * [sx, 1, 1], d["t"] if sx > 0 else d["t"][:, ::-1])
    me = bpy.data.meshes.new(f"nava_AI_{side}_" + sys.argv[sys.argv.index("--") + 3] if len(sys.argv) > sys.argv.index("--") + 3 else f"nava_AI_{side}_v348"); me.from_pydata(v.tolist(), [], t.tolist()); me.validate()
    for m in old.materials: me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [old.polygons[0].use_smooth] * len(me.polygons)); o.data = me
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("GATA", OUT)
