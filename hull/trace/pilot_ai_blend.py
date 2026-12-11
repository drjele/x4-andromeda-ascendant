# usage: blender -b --python pilot_ai_blend.py -- <v347.npz> <proba_dir> <ghidaje_ai_dedesubt.npz> <out.blend>   (2026-12-11, nava_AI pilot)
# Small scene for the pilot: v347 (grey, its nava_AI_S cut out over the pilot stretch YMIN..YMAX), the pilot pieces as their own objects
# (pilot_B_occt_S + pilot_B_pupa_S = the chosen method with the lifted crescent; pilot_A_cusca_S kept hidden, reference only), the guide loops as curves; workbench renders of v347 / A / B from below and from the
# side next to the .blend (<out>_<variant>_<view>.png).
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

F347, PD, FG, OUT = sys.argv[sys.argv.index("--") + 1:][:4]; YMIN, YMAX = float(os.environ.get("YMIN", -425)), float(os.environ.get("YMAX", -200))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene


def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); return c


def mesh(name, v, t, c, color):
    me = bpy.data.meshes.new(name); me.from_pydata(v.tolist(), [], t.tolist()); me.validate(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); c.objects.link(o); o.color = color; return o


d = np.load(F347); n = np.array(d["n"]); V, T, O = d["v"], d["t"], d["o"]; ctx = coll("v347"); ai = coll("v347_AI_S_pilot_zona")
for k, name in enumerate(n):
    sel = O == k
    if not sel.any(): continue
    tt = T[sel]
    if name == "nava_AI_S":
        cy = V[tt].mean(1)[:, 1]; inz = (cy > YMIN) & (cy < YMAX); u, inv = np.unique(tt[inz], return_inverse=True); mesh("nava_AI_S_zona", V[u], inv.reshape(-1, 3), ai, (1, .55, .15, 1)); tt = tt[~inz]
    u, inv = np.unique(tt, return_inverse=True); mesh(str(name), V[u], inv.reshape(-1, 3), ctx, (.62, .62, .66, 1))
pc = coll("pilot_ai"); obA = mesh("pilot_A_cusca_S", np.load(f"{PD}/A.npz")["v"], np.load(f"{PD}/A.npz")["t"], pc, (.25, .55, 1, 1))
obB = mesh("pilot_B_occt_S", np.load(f"{PD}/B.npz")["v"], np.load(f"{PD}/B.npz")["t"], pc, (.2, .8, .35, 1))
obP = mesh("pilot_B_pupa_S", np.load(f"{PD}/pupa.npz")["v"], np.load(f"{PD}/pupa.npz")["t"], pc, (.2, .8, .35, 1)) if os.path.exists(f"{PD}/pupa.npz") else None; gc = coll("ghidaje_ai"); G = np.load(FG)
for k in G.files:
    if not YMIN <= int(k[1:]) <= YMAX: continue
    cu = bpy.data.curves.new(k, "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .6; sp = cu.splines.new("POLY"); p = G[k]; sp.points.add(len(p) - 1)
    for i, q in enumerate(p): sp.points[i].co = (*q, 1)
    sp.use_cyclic_u = True; gc.objects.link(bpy.data.objects.new(f"ghidaj_ai_{k}", cu))
sc.render.engine = "BLENDER_WORKBENCH"; sh = sc.display.shading; sh.light = "STUDIO"; sh.color_type = "OBJECT"; sh.show_cavity = False; sh.show_specular_highlight = True
sc.render.resolution_x, sc.render.resolution_y = 1600, 1100; sc.render.film_transparent = False; sc.world = bpy.data.worlds.new("w"); sc.world.color = (1, 1, 1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 640; cam.data.clip_end = 5000
tgt = Vector((-350, -380, -20)); VIEWS = {"sus": Vector((-.35, -.25, -1)), "jos": Vector((.35, -.3, 1)), "spate": Vector((-.25, -1, -.35)), "jos_spate": Vector((.3, -1, .45))}   # view = camera looking along the vector
VAR = {"v347": (False, True, True), "B": (False, False, True)}
for var, (showA, showAI, _) in VAR.items():
    obA.hide_render = not (var == "A"); obB.hide_render = not (var == "B")
    if obP: obP.hide_render = not (var == "B")
    for o in ai.objects: o.hide_render = not showAI
    for o in gc.objects: o.hide_render = True
    for vn, dv in VIEWS.items():
        cam.location = tgt - dv.normalized() * 1500; cam.rotation_euler = (-dv).to_track_quat("Z", "Y").to_euler(); sc.render.filepath = f"{OUT[:-6]}_{var}_{vn}.png"
        bpy.ops.render.render(write_still=True)
obA.hide_render = obB.hide_render = False
for o in ai.objects: o.hide_render = False
obA.hide_set(True)
bpy.ops.wm.save_as_mainfile(filepath=OUT); print("GATA", OUT)
