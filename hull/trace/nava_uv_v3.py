# One real UV map for the whole hull (asked 2026-11-29: the look of nava_brat_fata_D on the whole ship, symmetric about the axis): every
# piece that wears the hull material gets UVMap from ship space (root removed), x folded to |x|, each face projected on the plane of its
# dominant normal axis (box), scale 1/TILE m - the same law on every piece and on both sides, so Solid / Material preview / export agree.
# Material: texture v3 (albedo, roughness, tangent normal map) through UVMap. Usage: blender -b <scene> --python nava_uv_v3.py -- <tex dir> <out>
#   env TILE=2000 NS=1.0
import bpy, sys, os, numpy as np
TEX, OUT = sys.argv[sys.argv.index("--") + 1:][:2]; assert not os.path.exists(OUT); TILE, NS = float(os.environ.get("TILE", 2000)), float(os.environ.get("NS", 1.0))
root = bpy.data.objects["nava"]; R = root.matrix_world.inverted()
def img(n, data): i = bpy.data.images.load(os.path.join(TEX, n), check_existing=True); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; i.pack(); return i
m = bpy.data.materials.new("nava_corp_v3"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]
uvn = N.new("ShaderNodeUVMap"); uvn.uv_map = "UVMap"
def tex(n, data): t = N.new("ShaderNodeTexImage"); t.image = img(n, data); L.new(uvn.outputs["UV"], t.inputs[0]); return t
L.new(tex("corp_v3_albedo.png", False).outputs["Color"], b.inputs["Base Color"]); L.new(tex("corp_v3_roughness.png", True).outputs["Color"], b.inputs["Roughness"])
nm = N.new("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nm.inputs["Strength"].default_value = NS; L.new(tex("corp_v3_normal.png", True).outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], b.inputs["Normal"])
b.inputs["Metallic"].default_value = .15; m.diffuse_color = (.58, .585, .6, 1); n = 0
for o in bpy.data.collections["NAVA_COMPLETA"].all_objects:
    if o.type != "MESH" or not any(q and q.name.startswith(("nava_circuit", "nava_corp_v2", "nava_Material_8")) for q in o.data.materials): continue
    me = o.data; M = np.array(R @ o.matrix_world); co = np.empty(len(me.vertices) * 3); (me.shape_keys.key_blocks[0].data if me.shape_keys else me.vertices).foreach_get("co", co); v = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    fn = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("normal", fn); fn = fn.reshape(-1, 3) @ M[:3, :3].T
    ls = np.empty(len(me.polygons), int); me.polygons.foreach_get("loop_start", ls); lt = np.empty(len(me.polygons), int); me.polygons.foreach_get("loop_total", lt); lv = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lv)
    face = np.repeat(np.arange(len(me.polygons)), lt); ax = np.argmax(np.abs(fn), 1)[face]; p = v[lv]; ax_ = np.abs(p[:, 0]); y, z = p[:, 1], p[:, 2]
    uv = np.where((ax == 0)[:, None], np.c_[y, z], np.where((ax == 1)[:, None], np.c_[ax_, z], np.c_[ax_, y])) / TILE
    for Lr in list(me.uv_layers): me.uv_layers.remove(Lr)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.ravel().astype(np.float32))
    for i, q in enumerate(me.materials):
        if q and q.name.startswith(("nava_circuit", "nava_corp_v2", "nava_Material_8")): me.materials[i] = m
    o.color = m.diffuse_color; n += 1
print("UV3 piese", n); bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("SALVAT", OUT)
