# The circuit board hull texture (asked 2026-11-29: symmetric about the ship axis, continuous, no baked shadows, a bit darker grey): one
# material for every hull piece that wore the V2 base (with or without decal), projected in ship space - position relative to the ship root,
# x folded to |x| so S and D match, box projection (blend BL) with a tile of TILE m, so the pattern runs across the piece borders without
# seams or stretching; relief from the height map through a Bump node (works with any projection); roughness from its map. The painted
# decals are dropped (the decorations come as pieces in relief). Usage: blender -b <scene> --python nava_textura_circuit.py -- <tex dir> <out>
#   env TILE=256 BL=0.25 BUMP=0.35 DIST=0.6 MET=0.15 RS=1 (roughness map scale) VAL=1 (base colour factor)
#   CIRC=<mask png> (2026-12-04, the circuit tree from gen_copac.py, one image for the whole ship): laid over the tiled maps, centred on CC
#   (x,y,z ship coords) over CS m, triplanar by hand from |x| so S and D stay mirror images (the box node flips the -X faces); CT = trace lightening,
#   CH = trace height, CP = triplanar sharpness
import bpy, sys, os
TEX, OUT = sys.argv[sys.argv.index("--") + 1:][:2]; assert not os.path.exists(OUT); E = lambda k, d: float(os.environ.get(k, d)); TILE, BL, BUMP, DIST = E("TILE", 256), E("BL", .25), E("BUMP", .35), E("DIST", .6); MET, RS = E("MET", .15), E("RS", 1); CIRC = os.environ.get("CIRC"); CS, CT, CH, CP = E("CS", 3200), E("CT", .18), E("CH", .35), E("CP", 4); CC = [float(q) for q in os.environ.get("CC", "0,160,-20").split(",")]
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
if CIRC:                                                                         # circuit tree over the tiled grid
    def nn(t, **k):
        q = N.new(t)
        for a, v in k.items(): setattr(q, a, v)
        return q
    def mth(op, a, b2=None):
        q = nn("ShaderNodeMath", operation=op)
        for i, x in enumerate((a, b2)):
            if x is None: continue
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: L.new(x, q.inputs[i])
        return q.outputs[0]
    ci = img(os.path.basename(CIRC), True) if os.path.dirname(CIRC) == TEX else bpy.data.images.load(CIRC); ci.colorspace_settings.name = "Non-Color"; ci.pack()
    co = [mth("MULTIPLY_ADD", c, 1 / CS) for c in (ab.outputs[0], sp.outputs["Y"], sp.outputs["Z"])]
    for c, cc in zip(co, CC): c.node.inputs[1].default_value = 1 / CS; c.node.inputs[2].default_value = .5 - cc / CS
    gm = nn("ShaderNodeNewGeometry"); vt = nn("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="OBJECT")
    L.new(gm.outputs["Normal"], vt.inputs[0]); ns = nn("ShaderNodeSeparateXYZ"); L.new(vt.outputs[0], ns.inputs[0])
    wts = [mth("POWER", mth("ABSOLUTE", ns.outputs[a]), CP) for a in "XYZ"]; tot = mth("ADD", mth("ADD", wts[0], wts[1]), wts[2])
    acc = None
    for (u, v), w in zip(((co[1], co[2]), (co[0], co[2]), (co[0], co[1])), wts):    # X faces see (y, z), Y faces (|x|, z), Z faces (|x|, y)
        uv = nn("ShaderNodeCombineXYZ"); L.new(u, uv.inputs[0]); L.new(v, uv.inputs[1]); t = nn("ShaderNodeTexImage", image=ci, extension="CLIP"); L.new(uv.outputs[0], t.inputs[0])
        k = mth("MULTIPLY", t.outputs["Color"], mth("DIVIDE", w, tot)); acc = k if acc is None else mth("ADD", acc, k)
    col = b.inputs["Base Color"].links[0].from_socket; mx = nn("ShaderNodeMix", data_type="RGBA", blend_type="SCREEN"); L.new(mth("MULTIPLY", acc, CT), mx.inputs["Factor"])
    L.new(col, mx.inputs[6]); mx.inputs[7].default_value = (.55, .7, 1, 1); L.new(mx.outputs[2], b.inputs["Base Color"])
    hs = bu.inputs["Height"].links[0].from_socket; L.new(mth("ADD", hs, mth("MULTIPLY", acc, CH)), bu.inputs["Height"])
    print("CIRCUIT copac", CIRC, "CS", CS, "CC", CC)
if E("VAL", 0) > 0:                                                              # VAL (12-04 round): base colour lightness factor, the hull read dark graphite
    mu = N.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs["Factor"].default_value = 1; v = E("VAL", 1)
    L.new(b.inputs["Base Color"].links[0].from_socket, mu.inputs[6]); mu.inputs[7].default_value = (v, v, v, 1); L.new(mu.outputs[2], b.inputs["Base Color"])
b.inputs["Metallic"].default_value = MET; m.diffuse_color = (.56, .565, .58, 1); n = 0
for o in bpy.data.collections["NAVA_COMPLETA"].all_objects:
    if o.type != "MESH": continue
    for i, q in enumerate(o.data.materials):
        if q and q.name.startswith(("nava_corp_v3", "nava_corp_v2", "nava_Material_8", "nava_circuit")): o.data.materials[i] = m; o.color = m.diffuse_color; n += 1
print("CIRCUIT sloturi", n)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("SALVAT", OUT)
