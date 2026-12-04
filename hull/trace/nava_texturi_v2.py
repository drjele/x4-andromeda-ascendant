# Textures, second pass (asked 2026-11-29: "do the textures so I can see it better, use every reference"): the V2 laws of nava_texturi_ref.py
# kept (Material_8 laid as on the reference piece each part comes from), the base image swapped for the high resolution set (albedo, normal,
# roughness; TEX dir) and the reference's coloured zones (blue Material_7, dark Material_6, cyan Material_10, red Material_13 / 12; on the
# reference they are separate decoration pieces) laid on our new pieces as a decal: per vertex the distance to the nearest reference face of
# that colour (S half, mirrored), weight 1 within D0 m, 0 past D1 m, stored in the colour attribute "decal" (r blue, g dark, b cyan, a red)
# and mixed in the shader over the base. The confirmed pieces keep their own materials. Prints the decal area per piece and colour.
# All pieces that wore V2's Material_8 get the new base; the tint of V2 kept (multiply).
# Usage: blender -b <v301> --python nava_texturi_v2.py -- <TEX dir> <out.blend>   env D0=3 D1=7 NS=0.6 (normal strength)
import bpy, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
TEX, OUT = sys.argv[sys.argv.index("--") + 1:][:2]; assert not os.path.exists(OUT); D0, D1, NS = (float(os.environ.get(k, d)) for k, d in (("D0", 3), ("D1", 7), ("NS", .6)))
sc = bpy.context.scene; sc.frame_set(1); bpy.context.view_layer.update(); OX = bpy.data.objects["nava"].location.x
NEW = ("CORP", "AI_", "AS_", "BJ_", "BS_", "H_", "PI", "brat_fata_varf")
CLS = {"blue": ("Material_7",), "dark": ("Material_6",), "cyan": ("Material_10",), "red": ("Material_13", "Material_12")}
def img(n):
    p = os.path.join(TEX, n); return bpy.data.images.load(p, check_existing=True) if os.path.exists(p) else None
BV = {}
for k, mats in CLS.items():                                                   # one tree per colour, reference S half folded onto x < 0
    V, F = [], []
    for o in bpy.data.collections["REFERINTA"].all_objects:
        if o.type != "MESH": continue
        ids = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name in mats]
        if not ids: continue
        M = o.matrix_world; b = len(V); V += [M @ v.co for v in o.data.vertices]; F += [[b + i for i in p.vertices] for p in o.data.polygons if p.material_index in ids]
    for v in V: v.x = -abs(v.x)
    BV[k] = BVHTree.FromPolygons(V, F) if F else None; print("DECAL sursa", k, len(F), "fete")
def mix_node(nt, base_col, base_rough, name, rgb_img, col_attr, chan, fallback):
    N, L = nt.nodes, nt.links
    a = N.new("ShaderNodeVertexColor"); a.layer_name = "decal"; sep = N.new("ShaderNodeSeparateColor"); L.new(a.outputs["Color"], sep.inputs[0])
    w = a.outputs["Alpha"] if chan == 3 else sep.outputs[chan]; mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = .35, .65; L.new(w, mr.inputs["Value"])
    mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; L.new(mr.outputs["Result"], mx.inputs["Factor"]); L.new(base_col, mx.inputs[6])
    if rgb_img: t = N.new("ShaderNodeTexImage"); t.image = rgb_img; L.new(N["UV Map"].outputs["UV"] if "UV Map" in N else t.inputs[0], t.inputs[0]); L.new(t.outputs["Color"], mx.inputs[7])
    else: mx.inputs[7].default_value = (*fallback, 1)
    return mx.outputs[2]
def hull_material(decal=True):
    m = bpy.data.materials.new("nava_corp_v2" if decal else "nava_corp_v2_confirmat"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]
    uv = N.new("ShaderNodeUVMap"); uv.name = "UV Map"; uv.uv_map = "UVMap"
    al = N.new("ShaderNodeTexImage"); al.image = img("corp_albedo_4k.png") or bpy.data.images["nava_Image_8"]; L.new(uv.outputs["UV"], al.inputs[0])
    tn = N.new("ShaderNodeMix"); tn.data_type = "RGBA"; tn.blend_type = "MULTIPLY"; tn.inputs["Factor"].default_value = 1; L.new(al.outputs["Color"], tn.inputs[6]); tn.inputs[7].default_value = (*[c ** 2.2 for c in (.94, .9435, .963)], 1); col = tn.outputs[2]   # V2's tint (reference seen whole is darker, bluer)
    ro = img("corp_roughness_4k.png")
    if ro: r = N.new("ShaderNodeTexImage"); r.image = ro; ro.colorspace_settings.name = "Non-Color"; L.new(uv.outputs["UV"], r.inputs[0]); L.new(r.outputs["Color"], b.inputs["Roughness"])
    nm = img("corp_normal_4k.png")
    if nm: t = N.new("ShaderNodeTexImage"); t.image = nm; nm.colorspace_settings.name = "Non-Color"; L.new(uv.outputs["UV"], t.inputs[0]); q = N.new("ShaderNodeNormalMap"); q.inputs["Strength"].default_value = NS; L.new(t.outputs["Color"], q.inputs["Color"]); L.new(q.outputs["Normal"], b.inputs["Normal"])
    for name, fn, ch, fb in (() if not decal else (("blue", "albastru_2k.png", 0, (.12, .16, .38)), ("dark", None, 1, (.05, .05, .06)), ("cyan", "nacela_cyan_2k.png", 2, (.27, .64, .68)), ("red", "rosu_2k.png", 3, (.45, .02, .05)))):
        col = mix_node(nt, col, None, name, img(fn) if fn else None, "decal", ch, fb)
    L.new(col, b.inputs["Base Color"]); m.diffuse_color = (.72, .72, .74, 1); return m
MAT, MAT0 = hull_material(), hull_material(False); tot = {}           # without the attribute EEVEE reads the decal as 1: the confirmed pieces get no decal nodes
for o in bpy.data.collections["NAVA_COMPLETA"].objects:
    n = o.name[5:]
    if o.type != "MESH": continue
    if not n.startswith(NEW) or n.startswith("nacela"):                      # confirmed pieces: same base image as the rest, no decal
        for i, q in enumerate(o.data.materials):
            if q and q.name.startswith("nava_Material_8"): o.data.materials[i] = MAT0
        continue
    me = o.data; M = o.matrix_world; W = np.zeros((len(me.vertices), 4))
    for j, k in enumerate(("blue", "dark", "cyan", "red")):
        if not BV[k]: continue
        for i, v in enumerate(me.vertices):
            p = M @ v.co; p.x = -abs(p.x - OX); r = BV[k].find_nearest(p, D1)
            if r[0] is not None: W[i, j] = np.clip((D1 - r[3]) / (D1 - D0), 0, 1)
    W[:, :3] = W[:, :3]; at = me.color_attributes.get("decal") or me.color_attributes.new("decal", "FLOAT_COLOR", "POINT"); at.data.foreach_set("color", W.ravel().astype(np.float32))
    for i in range(len(me.materials)): me.materials[i] = MAT
    tot[o.name] = (W > .5).sum(0).tolist(); print("DECAL", o.name, "varfuri albastru / inchis / cyan / rosu", tot[o.name])
for im in bpy.data.images:
    if im.filepath and not im.packed_file and os.path.exists(bpy.path.abspath(im.filepath)): im.pack()
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); sc.frame_set(100)
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == "VIEW_3D": sp.shading.type = "MATERIAL"; sp.shading.show_xray = False
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("TEXV2", OUT)
