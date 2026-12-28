# The hull material after the series and the 2003 promo sheet (2026-12-28, replaces the circuit tree Adrian rejected): satin silver almost without pattern, sparse engraved hairlines
# (gen_gravuri.py, relief only, laid triplanar by |x| so S = D), and the slate blue only where the reference ship has its Material_7 pieces, projected on our hull.
# Usage: blender -b <scene with REFERINTA + NAVA_COMPLETA> --python nava_material_original.py -- <gravuri.png> <out.blend>
#   env NERV=1 (clean ribs from nervuri.py, the sheet is ignored) ARD=<base of the gen_ardezie.py sheets> MET=.92 RGH=.25 BASE=.50,.495,.525 SLATE=.115,.115,.19 (linear) GH=.7 (engraving depth, m) GD=.95 (darkening in the grooves) M=3600 CC=0,-380,100 FAR=30 (m, how far above the hull a slate piece may sit)
import bpy, sys, os, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
PNG, OUT = sys.argv[sys.argv.index("--") + 1:][:2]; assert not os.path.exists(OUT), OUT
E = lambda k, d: float(os.environ.get(k, d)); V = lambda k, d: [float(q) for q in os.environ.get(k, d).split(",")]
root = bpy.data.objects["nava"]; OX = root.matrix_world.translation.x; bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
SKIP = tuple(q + " " for q in os.environ.get("SKIP", "R013,R014,R088,R122,R131,R104,R111,R050,R178").split(","))   # R013, R014: already on the ship as relief pieces, R088, R122, R131 too; the others are raised pieces in the original (stage B), flat they read as blots
PC = []
for o in bpy.data.collections["REFERINTA"].all_objects:
    if o.type != "MESH" or not o.data.polygons or o.name.startswith(SKIP): continue
    me = o.data; ar = {}
    for p in me.polygons: q = me.materials[p.material_index] if me.materials else None; k = q.name.split(".")[0] if q else ""; ar[k] = ar.get(k, 0) + p.area
    if ar.get("Material_7", 0) < .5 * sum(ar.values()): continue
    co = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices]); T = [tuple(p.vertices) for p in me.polygons]
    if co[:, 0].mean() > 30: continue
    PC.append((o.name, BVHTree.FromPolygons([Vector(c) for c in co], T), co.min(0) - 40, co.max(0) + 40))
print("ARDEZIE piese", len(PC), [q[0] for q in PC])
FAR = E("FAR", 30); HULL = ("nava_circuit", "nava_corp", "nava_Material_8", "nava_original"); tot = 0
m = bpy.data.materials.new("nava_original"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]
for o in bpy.data.collections["NAVA_COMPLETA"].all_objects:
    if o.type != "MESH" or not any(q and q.name.startswith(HULL) for q in o.data.materials): continue
    if o.data.users > 1: o.data = o.data.copy()
    me = o.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); no = np.empty(n * 3, np.float32); me.vertices.foreach_get("normal", no)
    Mw = np.array(o.matrix_world); P = co.reshape(-1, 3) @ Mw[:3, :3].T + Mw[:3, 3] - [OX, 0, 0]; Q = no.reshape(-1, 3) @ np.linalg.inv(Mw[:3, :3]); Q /= np.linalg.norm(Q, axis=1)[:, None] + 1e-9; f = P[:, 0] > 0; P[f, 0] *= -1; Q[f, 0] *= -1; a = np.zeros(n, np.float32)
    for _, bv, lo, hi in PC:
        for i in np.nonzero(((P > lo) & (P < hi)).all(1))[0]:
            h, hn, _, d = bv.find_nearest(Vector(P[i]), 60)
            if h is None: continue
            dv = np.array(h) - P[i]; al = dv @ Q[i]
            if abs(al) > FAR: continue
            t = np.linalg.norm(dv - al * Q[i]); a[i] = max(a[i], 1 - min(t / 16, 1))
    if a.any():                                                                  # smoothed along the mesh, the edge itself is cut in the shader: no 3 m teeth
        ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", ed); ed = ed.reshape(-1, 2); dg = np.bincount(ed.ravel(), minlength=n) + 1.0
        for _ in range(int(E("SM", 3))): a = ((a + np.bincount(ed[:, 0], a[ed[:, 1]], n) + np.bincount(ed[:, 1], a[ed[:, 0]], n)) / dg).astype(np.float32)
    at = me.attributes.get("ardezie") or me.attributes.new("ardezie", "FLOAT", "POINT"); at.data.foreach_set("value", a); tot += int((a > .5).sum())
    for i, q in enumerate(me.materials):
        if q and q.name.startswith(HULL): me.materials[i] = m
print("ARDEZIE varfuri", tot)
if E("NERV", 0) > 0:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import nervuri; nervuri.add([o for o in bpy.data.collections["NAVA_COMPLETA"].all_objects if o.type == "MESH" and any(q == m for q in o.data.materials)], OX)
def nn(t, **k):
    q = N.new(t)
    for x, v in k.items(): setattr(q, x, v)
    return q
def mth(op, x, y=None, z=None):
    q = nn("ShaderNodeMath", operation=op)
    for i, v in enumerate((x, y, z)):
        if v is None: continue
        if isinstance(v, (int, float)): q.inputs[i].default_value = v
        else: L.new(v, q.inputs[i])
    return q.outputs[0]
MM = E("M", 3600); CC = V("CC", "0,-380,100"); img = bpy.data.images.load(PNG); img.colorspace_settings.name = "Non-Color"; img.pack()
tc = nn("ShaderNodeTexCoord"); tc.object = root; sp = nn("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0]); X = [mth("ABSOLUTE", sp.outputs["X"]), sp.outputs["Y"], sp.outputs["Z"]]; U = [mth("MULTIPLY_ADD", x, 1 / MM, .5 - c / MM) for x, c in zip(X, CC)]
ge = nn("ShaderNodeNewGeometry"); vt = nn("ShaderNodeVectorTransform", vector_type="NORMAL", convert_from="WORLD", convert_to="OBJECT"); L.new(ge.outputs["Normal"], vt.inputs[0]); ns = nn("ShaderNodeSeparateXYZ"); L.new(vt.outputs[0], ns.inputs[0]); w = [mth("POWER", mth("ABSOLUTE", ns.outputs[q]), 6) for q in "XYZ"]; tw = mth("ADD", mth("ADD", w[0], w[1]), w[2]); g = pl = None
for (u, v), k in zip(((U[2], U[1]), (U[0], U[2]), (U[0], U[1])), w):         # sides see (z, y): the long lines keep following the ship
    c = nn("ShaderNodeCombineXYZ"); L.new(u, c.inputs[0]); L.new(v, c.inputs[1]); t = nn("ShaderNodeTexImage", image=img); L.new(c.outputs[0], t.inputs[0]); se = nn("ShaderNodeSeparateColor"); L.new(t.outputs["Color"], se.inputs[0]); k = mth("DIVIDE", k, tw); q = mth("MULTIPLY", se.outputs[0], k); g = q if g is None else mth("ADD", g, q)
    q = mth("MULTIPLY", se.outputs[1], k); pl = q if pl is None else mth("ADD", pl, q)          # pale lines (gen_gravuri.py STIL=1; a grey sheet: E PALE=0)
gate = mth("GREATER_THAN", nn("ShaderNodeAttribute", attribute_name="ardezie").outputs["Fac"], .12)   # gate: within ~14 m of a slate piece; the outline itself comes from the sheets (gen_ardezie.py)
sx = mth("SIGN", sp.outputs["X"]); acc = None
for ax, (u, v), k, f in (("x", (U[2], U[1]), w[0], mth("MULTIPLY", ns.outputs["X"], sx)), ("z", (U[0], U[1]), w[2], ns.outputs["Z"])):
    im = bpy.data.images.load(os.environ["ARD"] + "_" + ax + ".png"); im.colorspace_settings.name = "Non-Color"; im.pack(); c = nn("ShaderNodeCombineXYZ"); L.new(u, c.inputs[0]); L.new(v, c.inputs[1]); t = nn("ShaderNodeTexImage", image=im); L.new(c.outputs[0], t.inputs[0]); se = nn("ShaderNodeSeparateColor"); L.new(t.outputs["Color"], se.inputs[0])
    up = mth("GREATER_THAN", f, 0.0); q = mth("ADD", mth("MULTIPLY", se.outputs[0], up), mth("MULTIPLY", se.outputs[1], mth("SUBTRACT", 1.0, up))); q = mth("MULTIPLY", q, mth("DIVIDE", k, mth("ADD", mth("ADD", w[0], w[2]), 1e-4))); acc = q if acc is None else mth("ADD", acc, q)
mr = nn("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); L.new(mth("MULTIPLY", acc, gate), mr.inputs[0]); mr.inputs[1].default_value = .42; mr.inputs[2].default_value = .58; sl = mr.outputs[0]
def noise(scale, det): q = nn("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = scale; q.inputs["Detail"].default_value = det; c = nn("ShaderNodeCombineXYZ"); [L.new(x, c.inputs[i]) for i, x in enumerate(X)]; L.new(c.outputs[0], q.inputs["Vector"]); return q.outputs["Fac"]
big, fine = noise(1 / 220, 2), noise(1 / 5, 3)
def mix(f, a_, b_, bt="MIX"):
    q = nn("ShaderNodeMix", data_type="RGBA", blend_type=bt); L.new(f, q.inputs["Factor"]) if not isinstance(f, (int, float)) else setattr(q.inputs["Factor"], "default_value", f)
    for i, c in ((6, a_), (7, b_)):
        if isinstance(c, tuple): q.inputs[i].default_value = c
        else: L.new(c, q.inputs[i])
    return q.outputs[2]
B, S = V("BASE", ".50,.495,.525"), V("SLATE", ".115,.115,.19")
silver = mix(big, (*[q * .93 for q in B], 1), (*[q * 1.05 for q in B], 1)); col = mix(sl, silver, (*S, 1))
if E("NERV", 0) > 0:                                                             # clean ribs along the ship (nervuri.py) instead of the drawn sheet
    aw = nn("ShaderNodeAttribute", attribute_name="nv_w").outputs["Fac"]; ad = mth("ABSOLUTE", nn("ShaderNodeAttribute", attribute_name="nv_d").outputs["Fac"]); q = nn("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); L.new(mth("SUBTRACT", aw, ad), q.inputs[0]); q.inputs[1].default_value = -.25; q.inputs[2].default_value = .55
    g = mth("MULTIPLY", q.outputs[0], mth("GREATER_THAN", aw, .05)); pl = mth("MULTIPLY", g, 0.0)
g_ = mth("SUBTRACT", g, mth("MULTIPLY", pl, E("PALE", 1))); col = mix(mth("MULTIPLY", pl, .75 * E("PALE", 1)), col, (.80, .80, .84, 1)); col = mix(mth("MULTIPLY", g_, E("GD", .95)), col, (.018, .018, .024, 1)); L.new(col, b.inputs["Base Color"])
b.inputs["Metallic"].default_value = E("MET", .92); L.new(mth("ADD", mth("MULTIPLY", g_, .4), mth("ADD", mth("MULTIPLY", sl, .1), mth("MULTIPLY_ADD", big, .08, E("RGH", .25) - .04))), b.inputs["Roughness"])   # grooves dull and dark: they read as lines, not as glints
bu = nn("ShaderNodeBump"); bu.inputs["Strength"].default_value = 1; bu.inputs["Distance"].default_value = 1; L.new(mth("ADD", mth("MULTIPLY", g, -E("GH", .7)), mth("MULTIPLY", mth("MULTIPLY", fine, sl), .5)), bu.inputs["Height"]); L.new(bu.outputs["Normal"], b.inputs["Normal"])
ms = bpy.data.materials.new("nava_ardezie"); ms.use_nodes = True; q = ms.node_tree.nodes["Principled BSDF"]; q.inputs["Base Color"].default_value = (*S, 1); q.inputs["Metallic"].default_value = E("MET", .92); q.inputs["Roughness"].default_value = E("RGH", .25) + .1; ms.diffuse_color = (.35, .38, .52, 1)
for o in bpy.data.collections["NAVA_COMPLETA"].all_objects:                  # the relief pieces wear the same slate
    if o.type == "MESH":
        for s_ in o.material_slots:
            if s_.material and s_.material.name.startswith("Material_7"): s_.material = ms
m.diffuse_color = (.62, .62, .65, 1); bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False); print("SALVAT", OUT)
