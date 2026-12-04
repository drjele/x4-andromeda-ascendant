# The circuit board hull texture (asked 2026-11-29: symmetric about the ship axis, continuous, no baked shadows, a bit darker grey): one
# material for every hull piece that wore the V2 base (with or without decal), projected in ship space - position relative to the ship root,
# x folded to |x| so S and D match, box projection (blend BL) with a tile of TILE m, so the pattern runs across the piece borders without
# seams or stretching; relief from the height map through a Bump node (works with any projection); roughness from its map. The painted
# decals are dropped (the decorations come as pieces in relief). Usage: blender -b <scene> --python nava_textura_circuit.py -- <tex dir> <out>
#   env TILE=256 BL=0.25 BUMP=0.35 DIST=0.6 MET=0.15 RS=1 (roughness map scale)
import bpy, sys, os
TEX, OUT = sys.argv[sys.argv.index("--") + 1:][:2]; assert not os.path.exists(OUT); E = lambda k, d: float(os.environ.get(k, d)); TILE, BL, BUMP, DIST = E("TILE", 256), E("BL", .25), E("BUMP", .35), E("DIST", .6); MET, RS = E("MET", .15), E("RS", 1)
root = bpy.data.objects["nava"]
def img(n, data):
    i = bpy.data.images.load(os.path.join(TEX, n), check_existing=True); i.colorspace_settings.name = "Non-Color" if data else "sRGB"; i.pack(); return i
m = bpy.data.materials.new("nava_circuit"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); tc.object = root                               # ship space (root origin), so S / D and every piece share it
sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(sp.outputs["X"], ab.inputs[0])
cm = N.new("ShaderNodeCombineXYZ"); L.new(ab.outputs[0], cm.inputs["X"]); L.new(sp.outputs["Y"], cm.inputs["Y"]); L.new(sp.outputs["Z"], cm.inputs["Z"])
sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = 1 / TILE; L.new(cm.outputs[0], sc.inputs[0])
def box(image):
    t = N.new("ShaderNodeTexImage"); t.image = image; t.projection = "BOX"; t.projection_blend = BL; L.new(sc.outputs[0], t.inputs[0]); return t
L.new(box(img("circuit_albedo_4096.png", False)).outputs["Color"], b.inputs["Base Color"]); rm = N.new("ShaderNodeMath"); rm.operation = "MULTIPLY"; rm.inputs[1].default_value = RS; L.new(box(img("circuit_roughness_4096.png", True)).outputs["Color"], rm.inputs[0]); L.new(rm.outputs[0], b.inputs["Roughness"])
bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = BUMP; bu.inputs["Distance"].default_value = DIST; L.new(box(img("circuit_height_4096.png", True)).outputs["Color"], bu.inputs["Height"]); L.new(bu.outputs["Normal"], b.inputs["Normal"])
b.inputs["Metallic"].default_value = MET; m.diffuse_color = (.56, .565, .58, 1); n = 0
for o in bpy.data.collections["NAVA_COMPLETA"].all_objects:
    if o.type != "MESH": continue
    for i, q in enumerate(o.data.materials):
        if q and q.name.startswith(("nava_corp_v3", "nava_corp_v2", "nava_Material_8")): o.data.materials[i] = m; o.color = m.diffuse_color; n += 1
print("CIRCUIT sloturi", n)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("SALVAT", OUT)
