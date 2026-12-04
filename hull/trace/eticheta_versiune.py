# Puts the version on the ship's label (asked 2026-12-04: the label still said "NAVA V2" on every variant): eticheta_NAVA_COMPLETA_sus gets
# "NAVA <version>" plus an optional second line, saved as a new scene (never over the old one).
# Usage: blender -b <scene> --python eticheta_versiune.py -- <out.blend> <version> [second line]
import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; OUT, VER = a[0], a[1]; assert not os.path.exists(OUT)
o = bpy.data.objects["eticheta_NAVA_COMPLETA_sus"]; o.data.body = f"NAVA {VER}" + (f"\n{a[2]}" if len(a) > 2 and a[2] else "")
print("ETICHETA", repr(o.data.body)); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("SALVAT", OUT)
