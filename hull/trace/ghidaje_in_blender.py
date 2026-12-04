# usage: blender -b <scene> --python ghidaje_in_blender.py -- <guides.npz> <out.blend> [collection]   env XOFF=-4800 BEV=1.5
# Puts guide polylines (ship coords, S half) into the scene as curve objects, S and the mirrored D, in their own collection, at the ship's offset.
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; G = np.load(a[0]); OUT = a[1]; CN = a[2] if len(a) > 2 else "GHIDAJE_AI"; assert not os.path.exists(OUT)
XO, BEV = float(os.environ.get("XOFF", -4800)), float(os.environ.get("BEV", 1.5))
col = bpy.data.collections.new(CN); bpy.context.scene.collection.children.link(col)
m = bpy.data.materials.new(CN + "_mat"); m.diffuse_color = (.1, .4, 1, 1)
for k in G.files:
    for side, sg in (("S", 1), ("D", -1)):
        P = G[k] * [sg, 1, 1] + [XO, 0, 0]; cu = bpy.data.curves.new(f"gh_ai_{k}_{side}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = BEV
        sp = cu.splines.new("POLY"); sp.points.add(len(P) - 1)
        for i, p in enumerate(P): sp.points[i].co = (*p, 1)
        o = bpy.data.objects.new(cu.name, cu); o.data.materials.append(m); o.color = m.diffuse_color; col.objects.link(o)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("GHIDAJE in", OUT, len(G.files) * 2)
