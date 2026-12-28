# usage: blender -b <ship.blend> --python modele_lut.py -- <out_dir> <views.txt>   env RES=1000,625 (2026-12-28)
# the source models and our ship in the same clay and the same cameras: Binkley, moreno, REFERINTA, ours; views as in render_poza.py
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; EX = "/home/adrian/Documents/Andromeda/externe/"; sc = bpy.context.scene; r = sc.render; r.engine = "BLENDER_WORKBENCH"; r.resolution_x, r.resolution_y = (int(q) for q in os.environ.get("RES", "1000,625").split(",")); r.resolution_percentage = 100; r.film_transparent = False
G = {}
for k in ("binkley", "moreno"):
    n = set(bpy.data.objects); bpy.ops.wm.obj_import(filepath=EX + k + "_in_V17.obj", forward_axis="Y", up_axis="Z"); G[k] = (set(bpy.data.objects) - n, 0)
G["referinta"] = (set(bpy.data.collections["REFERINTA"].all_objects), 0); G["nava"] = (set(bpy.data.collections["NAVA_COMPLETA"].all_objects), -4800)
s = sc.display.shading; s.light = "MATCAP"; s.studio_light = "metal_shiny.exr" if os.environ.get("MAT") == "metal" else "basic_grey.exr" if False else s.studio_light; s.color_type = "SINGLE"; s.single_color = (.8, .8, .8); s.show_cavity = True; s.cavity_type = "BOTH"; s.show_object_outline = False; s.show_backface_culling = False; s.show_xray = False; sc.display.render_aa = "8"
sc.world = sc.world or bpy.data.worlds.new("w"); sc.world.color = (0, 0, 0)
c = bpy.data.cameras.new("c"); c.clip_end = 60000; c.clip_start = 5; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co
for k, (g, xo) in G.items():
    for o in bpy.data.objects: o.hide_render = o not in g or o.type != "MESH"
    for v in (q.split() for q in open(a[1]) if q.strip() and q[0] != "#"):
        p, t = (Vector([float(x) for x in q.split(",")]) + Vector((xo, 0, 0)) for q in v[1:3]); c.angle = math.radians(float(v[3])); co.location = p; co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); r.filepath = os.path.join(a[0], k + "_" + v[0] + ".png"); bpy.ops.render.render(write_still=True)
