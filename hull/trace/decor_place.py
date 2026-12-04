# Decorations in relief, stage 3: each relief npz of decor_relief.py as two separate objects in NAVA_COMPLETA (nava_dec_<code>_S = as built,
# _D = exact mirror), parented to the ship root; colour = the mean colour of the reference piece's main material image (by area), smooth
# shading with the outline and the bottom kept sharp (angle > 50 deg).
# Usage: blender -b <scene> --python decor_place.py -- <out.blend> <relief.npz> ...
import bpy, bmesh, sys, os, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; assert not os.path.exists(OUT); root = bpy.data.objects["nava"]; col = bpy.data.collections["NAVA_COMPLETA"]
def colour(ref):
    o = bpy.data.objects[ref]; A = {}
    for p in o.data.polygons:
        s = o.material_slots[p.material_index].material if p.material_index < len(o.material_slots) else None
        if s: A[s] = A.get(s, 0) + p.area
    m = max(A, key=A.get); im = next((n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image), None) if m.use_nodes else None
    c = np.array(im.pixels[:]).reshape(-1, 4)[:, :3].mean(0) if im else np.array(m.diffuse_color[:3]); return m.name, c
for path in a[1:]:
    Z = np.load(path); ref = str(Z["ref"]); code = ref.split()[-1][:-2]; mname, c = colour(ref)
    if mname == "Material_8" and "nava_corp_v3" in bpy.data.materials: mat = bpy.data.materials["nava_corp_v3"]; c = np.array(mat.diffuse_color[:3])   # hull-coloured decorations wear the hull
    else:
        mat = bpy.data.materials.get("nava_decor_" + mname) or bpy.data.materials.new("nava_decor_" + mname); mat.use_nodes = True; b = mat.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .45; b.inputs["Metallic"].default_value = .2; mat.diffuse_color = (*c, 1)
    for sd, sg in (("S", 1), ("D", -1)):
        n = f"nava_dec_{code}_{sd}"
        if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
        v = Z["v"] * [sg, 1, 1]; f = Z["f"] if sg > 0 else Z["f"][:, ::-1]; me = bpy.data.meshes.new(n); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(mat); uvl = me.uv_layers.new(name="UVMap"); lv = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lv); P = v[lv]; uvl.data.foreach_set("uv", (np.c_[np.abs(P[:, 0]), P[:, 1]] / 2000).ravel().astype(np.float32))
        bm = bmesh.new(); bm.from_mesh(me)
        for q in bm.faces: q.smooth = True
        for e in bm.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > .87: e.smooth = False
        bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(n, me); o.parent = root; o.color = (*c, 1); col.objects.link(o)
    print("DECOR", code, "pe", str(Z["host"]), "material", mname, "culoare", np.round(c, 3), len(f), "fete")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("SALVAT", OUT)
