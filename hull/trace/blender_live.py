# One Blender window for the whole session (asked: reopen in the same window, not a new one each time): started once with
# this script, it watches a request file; writing a .blend path into it makes this window open that file (UI kept), so a
# finished step shows up where Adrian is already looking. Start: env -u WAYLAND_DISPLAY blender -p 0 0 4096 2560 <file>
# --python blender_live.py ; open: echo <file.blend> > .temp/trace/blender_live.req
import bpy, os
from bpy.app.handlers import persistent
REQ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "blender_live.req")
seen = [os.path.getmtime(REQ) if os.path.exists(REQ) else 0.0]
def watch():
    try:
        t = os.path.getmtime(REQ)
        if t > seen[0]:
            seen[0] = t; fn = open(REQ).read().strip()
            if fn and os.path.exists(fn): bpy.ops.wm.open_mainfile(filepath=fn, load_ui=False); print("LIVE deschis", fn)
    except Exception as e: print("LIVE", e)
    return 1.0
def focus():                                                              # asked 2026-12-29: the board opens looking at our ship (NAVA_COMPLETA), not at the reference beside it
    from mathutils import Vector
    c = bpy.data.collections.get("NAVA_COMPLETA"); obs = [o for o in c.all_objects if o.type == "MESH" and o.name.startswith("nava_")] if c else []
    if not obs: return
    bpy.context.view_layer.update(); P = [o.matrix_world @ Vector(b) for o in obs for b in o.bound_box]; lo, hi = (Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)); n = 0
    for scr in bpy.data.screens:
        for ar in scr.areas:
            for sp in ar.spaces:
                if sp.type == "VIEW_3D" and sp.region_3d: r = sp.region_3d; r.view_location = (lo + hi) / 2; r.view_distance = (hi - lo).length * 1.1; r.view_perspective = "PERSP"; n += 1
    print("FOCUS NAVA_COMPLETA", len(obs), "obiecte, centru", [round(x) for x in (lo + hi) / 2], "vederi", n)
def light():                                                              # 2026-12-29: the default studio light comes from one side and made a mirror-exact ship look uneven; here equal lamps left and right, for this window only (preferences not saved)
    P = bpy.context.preferences; P.use_preferences_save = False; S = P.system; S.use_studio_light_edit = True; S.light_ambient = (.12, .12, .13)
    for l, (d, c, sp, sm) in zip(S.solid_lights, (((0, .55, .83), .62, .45, .25), ((.8, .1, .59), .3, .15, .35), ((-.8, .1, .59), .3, .15, .35), ((0, -.9, .43), .1, .05, .5))): l.use = True; l.direction = d; l.diffuse_color = (c,) * 3; l.specular_color = (sp,) * 3; l.smooth = sm
@persistent
def again(_):
    focus(); light()
    for scr in bpy.data.screens:                                         # asked: models seen normally, never half-transparent
        for ar in scr.areas:
            for sp in ar.spaces:
                if sp.type == "VIEW_3D": sp.shading.show_xray = False; sp.shading.light = "STUDIO"; sp.shading.show_shadows = False; sp.clip_start, sp.clip_end = 10.0, 30000.0   # clip 1 m drew dotted lines on every border
    if not bpy.app.timers.is_registered(watch): bpy.app.timers.register(watch, first_interval=1.0, persistent=True)
bpy.app.handlers.load_post.append(again); bpy.app.timers.register(watch, first_interval=1.0, persistent=True)
again(None)
