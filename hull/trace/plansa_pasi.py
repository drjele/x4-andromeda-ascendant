# One ship per step on one board (asked 2026-11-29: "a ship in Blender for every step"): the NAVA_COMPLETA of each step scene LINKED (read
# only, the step scenes stay frozen) as a collection instance at its own x, with a yellow label above it; the base scene keeps REFERINTA and
# ASAMBLAT_NOU, its own NAVA_COMPLETA is moved to the last slot. Clip of the 3D views kept tight (10..30000 m).
# Usage: blender -b <base scene = last step> --python plansa_pasi.py -- <out.blend> <label_of_base> <scene1>=<label1> <scene2>=<label2> ...
#   env X0=-4800 DX=-2600 (first slot and step between slots)
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; OUT, BASE_LAB, STEPS = a[0], a[1], [s.split("=", 1) for s in a[2:]]; assert not os.path.exists(OUT)
X0, DX = float(os.environ.get("X0", -4800)), float(os.environ.get("DX", -2600)); sc = bpy.context.scene; sc.frame_set(100)
root = bpy.data.objects["nava"]; SRC_X = root.location.x; board = bpy.data.collections.get("PASI") or bpy.data.collections.new("PASI"); sc.collection.children.link(board) if board.name not in sc.collection.children else None
def label(text, x):
    cu = bpy.data.curves.new("eticheta_" + text, "FONT"); cu.body = text; cu.size = 120; cu.align_x = "CENTER"; o = bpy.data.objects.new("eticheta_" + text, cu); o.location = (x, 1700, 400)
    m = bpy.data.materials.get("eticheta_galben") or bpy.data.materials.new("eticheta_galben"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (1, .85, 0, 1); b.inputs["Emission Strength"].default_value = 3; cu.materials.append(m); o.color = (1, .85, 0, 1); board.objects.link(o)
for o in list(bpy.data.objects):
    if o.name.startswith("eticheta_NAVA") : bpy.data.objects.remove(o, do_unlink=True)
for i, (path, lab) in enumerate(STEPS):
    with bpy.data.libraries.load(path, link=True, relative=False) as (src, dst): dst.collections = ["NAVA_COMPLETA"]
    c = dst.collections[0]; e = bpy.data.objects.new("pas_" + lab, None); e.instance_type = "COLLECTION"; e.instance_collection = c; x = X0 + DX * i; e.location = (x - SRC_X, 0, 0); board.objects.link(e); label(lab, x)
    print("PAS", i + 1, lab, os.path.basename(path), "x", x)
xl = X0 + DX * len(STEPS); root.location.x = xl; label(BASE_LAB, xl); print("PAS", len(STEPS) + 1, BASE_LAB, "(scena de baza) x", xl)
for scr in bpy.data.screens:
    for ar in scr.areas:
        for sp in ar.spaces:
            if sp.type == "VIEW_3D": sp.clip_start, sp.clip_end = 10, 30000; sp.shading.show_xray = False
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("PLANSA", OUT)
