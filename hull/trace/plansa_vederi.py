# usage: blender -b <plansa_corp.blend> --python plansa_vederi.py -- <out_dir> <views.txt>   env RES=900,620 (2026-12-28) REFERINTA and our ship of a plansa_corp.py board in one plain clay, same cameras; views as in render_poza.py
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; sc = bpy.context.scene; r = sc.render; r.engine = "BLENDER_WORKBENCH"; r.resolution_x, r.resolution_y = (int(q) for q in os.environ.get("RES", "900,620").split(",")); r.resolution_percentage = 100
s = sc.display.shading; s.light = "STUDIO"; s.color_type = "SINGLE"; s.single_color = (.75, .76, .8); s.show_cavity = True; s.cavity_type = "BOTH"; s.show_shadows = True; sc.world = bpy.data.worlds.new("w"); sc.world.color = (.02, .02, .03); sc.display.render_aa = "8"
c = bpy.data.cameras.new("c"); c.clip_end = 60000; c.clip_start = 5; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co
for k, n, xo in (("referinta", "REFERINTA", -3200), ("nava", "NAVA_COMPLETA", -4800)):
    g = set(bpy.data.collections[n].all_objects)
    for o in list(sc.objects): o.hide_render = o not in g
    for v in (q.split() for q in open(a[1]) if q.strip() and q[0] != "#"):
        p, t = (Vector([float(x) for x in q.split(",")]) + Vector((xo, 0, 0)) for q in v[1:3]); c.angle = math.radians(float(v[3])); co.location = p; co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); r.filepath = os.path.join(a[0], "p_%s_%s.png" % (k, v[0])); bpy.ops.render.render(write_still=True)
