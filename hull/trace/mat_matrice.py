# Material test grid on one scene (Codex C0006 proposal): the hull material nava_circuit rendered for every Metallic x roughness pair, same
# views, two sun directions, nothing saved in the scene. Roughness = the map (mean ~0.54) times RS, so RS = target / 0.54.
# Usage: blender -b <scene> --python mat_matrice.py -- <out_dir> <views.txt>   env COL=NAVA_COMPLETA XOFF=-4800 RES=600 MET=0.65,0.85 RO=0.28,0.38,0.48
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; OD = a[0]; V = [l.split() for l in open(a[1]) if l.strip() and l[0] != "#"]; E = os.environ.get
XO = float(E("XOFF", -4800)); sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.render.resolution_x = sc.render.resolution_y = int(E("RES", 600))
col = {o for c in E("COL", "NAVA_COMPLETA").split(",") for o in bpy.data.collections[c].all_objects}
for o in sc.objects: o.hide_render = o not in col and o.type != "LIGHT"
w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .05, .055, 1)
s = bpy.data.lights.new("sun", "SUN"); s.energy = 3; so = bpy.data.objects.new("sun", s); sc.collection.objects.link(so)
sc.view_settings.view_transform = "AgX"; cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; cam.clip_end = 50000; cam.type = "ORTHO"
m = bpy.data.materials["nava_circuit"]; b = m.node_tree.nodes["Principled BSDF"]; rm = [n for n in m.node_tree.nodes if n.type == "MATH" and n.operation == "MULTIPLY"][0]
DV = {"osus": (-.5, -.5, .7), "ojos": (-.5, .5, -.7), "oblicS": (-.5, -.5, -.7), "lat": (-1, 0, 0), "y-": (0, -1, 0)}
SUNS = {"A": (50, 0, 200), "B": (65, 0, 120)}
for met in map(float, E("MET", "0.65,0.85").split(",")):
    for ro in map(float, E("RO", "0.28,0.38,0.48").split(",")):
        b.inputs["Metallic"].default_value = met; rm.inputs[1].default_value = ro / .54
        for sn, r in SUNS.items():
            so.rotation_euler = tuple(math.radians(t) for t in r)
            for v in V:
                C = Vector([float(t) for t in v[1].split(",")]); C.x += XO; d = Vector(DV[v[3]]).normalized(); sc.frame_set(int(v[4]))
                cam.ortho_scale = float(v[2]); co.location = C + d * 3000; co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
                sc.render.filepath = os.path.join(OD, f"{v[0]}_M{met:.2f}_R{ro:.2f}_{sn}.png"); bpy.ops.render.render(write_still=True)
print("MATRICE gata")
