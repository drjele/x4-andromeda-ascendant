# The hangar decks as pieces (asked 2026-11-29): each outline of h_etaje.py resampled every ST m, made a flat plate TH m thick centred on its
# level, edges rounded (bevel R m, SEG segments), smooth shaded, a separate closed object per level and side (nava_H_etaj_<n>_D = the outline,
# _S = its exact mirror), parented to the ship root, material of nava_H. Writes a new scene.
# Usage: blender -b <scene> --python h_etaje_piese.py -- <etaje.npz> <out.blend>   env TH=5 R=2 SEG=3 ST=2
import bpy, bmesh, sys, os, numpy as np
from mathutils import Vector
NPZ, OUT = sys.argv[sys.argv.index("--") + 1:][:2]; assert not os.path.exists(OUT); TH, R, SEG, ST = (float(os.environ.get(k, d)) for k, d in (("TH", 5), ("R", 2), ("SEG", 3), ("ST", 2)))
E = np.load(NPZ); root = bpy.data.objects["nava"]; OX = root.location.x; col = bpy.data.collections["NAVA_COMPLETA"]; ref = bpy.data.objects["nava_H_S"]
def resample(c):
    c = np.vstack([c, c[:1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; t = np.arange(0, s[-1], ST); return np.c_[np.interp(t, s, c[:, 0]), np.interp(t, s, c[:, 1])]
for i, k in enumerate(sorted(E.files, key=lambda q: float(q[1:])), 1):
    z = float(k[1:]); c = resample(E[k])
    for side, sg in (("S", 1), ("D", -1)):
        bm = bmesh.new(); pts = c if sg > 0 else c[::-1] * [-1, 1]
        vs = [bm.verts.new((x, y, z - TH / 2)) for x, y in pts]; f = bm.faces.new(vs)
        ex = bmesh.ops.extrude_face_region(bm, geom=[f]); top = [g for g in ex["geom"] if isinstance(g, bmesh.types.BMVert)]
        for v in top: v.co.z += TH
        bm.normal_update(); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        rim = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .8]
        bmesh.ops.bevel(bm, geom=rim, offset=R, segments=int(SEG), affect="EDGES", profile=.5, clamp_overlap=True)
        bmesh.ops.triangulate(bm, faces=[q for q in bm.faces if len(q.verts) > 4], quad_method="BEAUTY", ngon_method="BEAUTY")
        for q in bm.faces: q.smooth = True
        n = f"nava_H_etaj_{i}_{side}"; me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = abs(p.normal.z) < .99                  # flat tops and bottoms stay flat-shaded, the rounded rim smooth
        me.materials.append(ref.data.materials[0]); o = bpy.data.objects.new(n, me); col.objects.link(o); o.parent = root; o.color = ref.color
        bme = bmesh.new(); bme.from_mesh(me); fr = sum(1 for e in bme.edges if len(e.link_faces) != 2); vol = bme.calc_volume(signed=True); bme.free()
        print(f"ETAJ {n}: z {z:g}, {len(me.polygons)} fete, muchii nu-2 {fr}, volum {vol:.0f} m3")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("ETAJE", OUT)
