# Textured close-ups (EEVEE, the materials as in Blender's Material preview): same views file as render_lista.py, lines
# "name x,y,z width dir frame" (ship coords, XOFF added); orthographic, a sun from above-front plus a grey world, other blocks hidden.
# Usage: blender -b <scene> --python render_eevee.py -- <out_dir> <views.txt>   env COL=NAVA_COMPLETA XOFF=-4800 RES=1100 SUN=3
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; OD = a[0]; V = [l.split() for l in open(a[1]) if l.strip() and l[0] != "#"]
XO = float(os.environ.get("XOFF", -4800)); sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT"; sc.render.resolution_x = sc.render.resolution_y = int(os.environ.get("RES", 1100))
col = {o for c in os.environ.get("COL", "NAVA_COMPLETA").split(",") for o in bpy.data.collections[c].all_objects}
for o in sc.objects: o.hide_render = o not in col and o.type != "LIGHT"
w = sc.world or bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.05, .05, .055, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
s = bpy.data.lights.new("sun", "SUN"); s.energy = float(os.environ.get("SUN", 3)); so = bpy.data.objects.new("sun", s); sc.collection.objects.link(so); so.rotation_euler = (math.radians(50), 0, math.radians(200))
sc.view_settings.view_transform = "AgX"; cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co; cam.clip_end = 50000; cam.type = "ORTHO"
DV = {"ojos": (-.5, .5, -.7), "osus": (-.5, -.5, .7), "osusF": (-.5, .5, .7), "lat": (-1, 0, 0), "fata": (0, 1, 0), "spate": (0, -1, 0), "jos": (0, 0, -1), "sus": (0, 0, 1), "oblic": (.5, -.5, -.7), "oblicS": (-.5, -.5, -.7), "oblicF": (-.5, .5, -.7), "oblicI": (.5, .5, -.7), "x+": (1, 0, 0), "x-": (-1, 0, 0), "y-": (0, -1, 0), "y+": (0, 1, 0)}
for v in V:
    C = Vector([float(t) for t in v[1].split(",")]); C.x += XO; d = Vector(DV[v[3]]).normalized(); sc.frame_set(int(v[4]))
    cam.ortho_scale = float(v[2]); co.location = C + d * 3000; co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.render.filepath = os.path.join(OD, v[0] + ".png"); bpy.ops.render.render(write_still=True)
