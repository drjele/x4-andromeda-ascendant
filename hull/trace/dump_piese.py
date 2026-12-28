# usage: blender -b <scene> --python dump_piese.py -- <out.npz> <COLLECTION> [xoff]   (2026-12-28) all evaluated meshes of a collection in one npz: v, t, o (object index), n (names), m (material name per triangle)
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; X = float(a[2]) if len(a) > 2 else 0; V, T, O, N, M = [], [], [], [], []; k = 0; dg = bpy.context.evaluated_depsgraph_get()
for o in sorted(bpy.data.collections[a[1]].all_objects, key=lambda o: o.name):
    if o.type != "MESH": continue
    e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get("co", v); w = np.array(o.matrix_world); v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3] - [X, 0, 0]
    t = np.empty(len(m.loop_triangles) * 3, int); m.loop_triangles.foreach_get("vertices", t); mi = np.empty(len(m.loop_triangles), int); m.loop_triangles.foreach_get("material_index", mi)
    ms = [s.material.name if s.material else "" for s in o.material_slots] or [""]; V.append(v); T.append(t.reshape(-1, 3) + k); O.append(np.full(len(mi), len(N))); N.append(o.name); M.append(np.array(ms)[np.minimum(mi, len(ms) - 1)]); k += len(v)
np.savez(a[0], v=np.vstack(V), t=np.vstack(T), o=np.concatenate(O), n=np.array(N), m=np.concatenate(M)); print("DUMP", a[0], len(N), k)
