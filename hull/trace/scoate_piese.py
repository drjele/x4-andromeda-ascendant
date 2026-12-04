# usage: blender -b <scene> --python scoate_piese.py -- <out.blend> <prefix>[,<prefix>...]   (2026-12-04) removes the objects whose names start
# with any prefix (decorations not on the nava_PS assembly) and saves a new file
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; pref = tuple(a[1].split(",")); n = 0
for o in list(bpy.data.objects):
    if o.name.startswith(pref): bpy.data.objects.remove(o, do_unlink=True); n += 1
bpy.ops.wm.save_as_mainfile(filepath=a[0]); print("SCOASE", n, "->", a[0])
