# usage: blender -b <scene> --python render_poza.py -- <out_dir> <views.txt>   env COL XOFF=-4800 RES=1400,875 KEY=4 (2026-12-28) perspective EEVEE pictures lit like the series
# stills: a hard cool key light, soft strip panels for the reflections, black space. Views: "name camx,y,z tgtx,y,z fov"
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; XO = float(os.environ.get("XOFF", -4800)); sc = bpy.context.scene; r = sc.render; r.engine = "BLENDER_EEVEE_NEXT"; r.resolution_x, r.resolution_y = (int(q) for q in os.environ.get("RES", "1400,875").split(",")); r.resolution_percentage = 100
col = set(bpy.data.collections[os.environ.get("COL", "NAVA_COMPLETA")].all_objects)
for o in sc.objects: o.hide_render = o not in col
w = bpy.data.worlds.new("poza"); sc.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; bg = n["Background"]; tc = n.new("ShaderNodeTexCoord"); sp = n.new("ShaderNodeSeparateXYZ"); l.new(tc.outputs["Generated"], sp.inputs[0])
rp = n.new("ShaderNodeValToRGB"); mr = n.new("ShaderNodeMath"); mr.operation = "MULTIPLY_ADD"; mr.inputs[1].default_value = .5; mr.inputs[2].default_value = .5; l.new(sp.outputs["Z"], mr.inputs[0]); l.new(mr.outputs[0], rp.inputs[0]); e = rp.color_ramp.elements
e[0].position, e[0].color = 0, (.012, .012, .02, 1); e[1].position, e[1].color = 1, (.75, .76, .85, 1)
for p, c in ((.42, (.03, .03, .045, 1)), (.55, (.16, .16, .2, 1)), (.72, (.55, .55, .62, 1))): q = e.new(p); q.color = c
lp = n.new("ShaderNodeLightPath"); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; l.new(lp.outputs["Is Camera Ray"], mx.inputs["Factor"]); l.new(rp.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.004, .004, .008, 1); l.new(mx.outputs[2], bg.inputs[0])
s = bpy.data.lights.new("cheie", "SUN"); s.energy = float(os.environ.get("KEY", 4)); s.angle = .02; s.color = (1, .98, 1); so = bpy.data.objects.new("cheie", s); sc.collection.objects.link(so); so.rotation_euler = Vector((.35, -.75, -.75)).to_track_quat("-Z", "Y").to_euler()
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; c = bpy.data.cameras.new("c"); c.clip_end = 60000; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; sc.frame_set(int(os.environ.get("FRAME", 100)))
for v in (q.split() for q in open(a[1]) if q.strip() and q[0] != "#"):
    p, t = (Vector([float(x) for x in q.split(",")]) + Vector((XO, 0, 0)) for q in v[1:3]); c.angle = math.radians(float(v[3])); co.location = p; co.rotation_euler = (t - p).to_track_quat("-Z", "Y").to_euler(); r.filepath = os.path.join(a[0], v[0] + ".png"); bpy.ops.render.render(write_still=True)
