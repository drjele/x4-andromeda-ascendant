# usage: blender -b --factory-startup --python plansa_corp.py -- <ship_et.blend> <out.blend>   env REFX=-3200 (2026-12-28) board for approving the plain body: only REFERINTA and NAVA_COMPLETA side by side, one plain satin silver on the ship
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; assert not os.path.exists(a[1]); bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(a[0]) as (f, t): t.collections = ["REFERINTA", "NAVA_COMPLETA"]   # appended into an empty file: nothing else comes along
for c in t.collections: bpy.context.scene.collection.children.link(c)
K = {o for c in t.collections for o in c.all_objects}
for o in bpy.data.objects:
    if o not in K and any(q in K for q in o.children): bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
m = bpy.data.materials.new("corp_simplu"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (.5, .495, .525, 1); b.inputs["Metallic"].default_value = .6; b.inputs["Roughness"].default_value = .4; m.diffuse_color = (.62, .62, .65, 1)
import re; P = re.compile(r"nava_(AI|AS|BJ|BS|CORP|CORP_etaj|PI|PS|PS_rama|PS_carena|brat_fata|brat_fata_varf|ureche|capac_086)(_[SD])?$"); n = 0
for o in list(bpy.data.collections["NAVA_COMPLETA"].all_objects):
    if o.type == "MESH" and P.match(o.name): o.data = o.data.copy() if o.data.users > 1 else o.data; o.data.materials.clear(); o.data.materials.append(m); n += 1
x = float(os.environ.get("REFX", -3200))
for o in list(bpy.data.collections["REFERINTA"].all_objects):
    if o.parent not in K: o.location.x += x
    o.hide_viewport = False
for _ in range(3): bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
print("PLANSA", [c.name for c in bpy.data.collections], len(bpy.data.objects), "piese simple", n); bpy.ops.wm.save_as_mainfile(filepath=a[1], compress=True)
