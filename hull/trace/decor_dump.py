# Decorations in relief, stage 1: for each pair <reference decoration>:<host piece>, the reference piece's triangles (REFERINTA, ship coords)
# and the host's triangles (NAVA_COMPLETA, root offset removed) to one npz per pair, for decor_relief.py. Frame 1.
# Usage: blender -b <scene> --python decor_dump.py -- <out_dir> <ref:host> ...
import bpy, sys, os, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; OD = a[0]; os.makedirs(OD, exist_ok=True); bpy.context.scene.frame_set(1); OX = bpy.data.objects["nava"].location.x
def tri(o, dx):
    me = o.data; M = o.matrix_world; v = np.array([M @ x.co for x in me.vertices]) - [dx, 0, 0]; t = [(p.vertices[0], p.vertices[i], p.vertices[i + 1]) for p in me.polygons for i in range(1, len(p.vertices) - 1)]; return v, np.array(t)
for pair in a[1:]:
    r, h = pair.split(":"); rv, rt = tri(bpy.data.objects[r], 0); hv, ht = tri(bpy.data.objects[h], OX)
    fn = os.path.join(OD, r.split()[-1] + "__" + h + ".npz"); np.savez(fn, rv=rv, rt=rt, hv=hv, ht=ht, ref=r, host=h); print("DUMP", fn, len(rt), len(ht))
