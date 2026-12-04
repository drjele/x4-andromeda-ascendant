# usage: blender -b <scene> --python netezeste_pliuri.py -- <out.blend> <piece>[,<piece>...]   env RING=3 IT=30 DOT=-0.2 SYM=0.15
# (2026-12-04 clean pass) small folds left by marching cubes (dark slits on the deck's aft top edge): a face whose normal points against the
# mean of its neighbours' is a fold; the fold and RING rings around it are relaxed (Laplacian, patch border fixed); a centre piece is then
# made exactly symmetric again (each x > 0 vertex on the mirror of its nearest x < 0 partner within SYM m). Confirmed pieces are not touched.
import bpy, bmesh, sys, os, numpy as np
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]; assert not os.path.exists(OUT); E = lambda k, d: float(os.environ.get(k, d))
RING, IT, DOT, SYM = int(E("RING", 3)), int(E("IT", 30)), E("DOT", -.2), E("SYM", .15)
for nm in a[1].split(","):
    o = bpy.data.objects[nm]; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bm.verts.ensure_lookup_table()
    bad = [f for f in bm.faces if (lambda nb: nb and sum((g.normal for g in nb), f.normal * 0).length > 0 and f.normal.dot(sum((g.normal for g in nb), f.normal * 0).normalized()) < DOT)([g for e in f.edges for g in e.link_faces if g is not f])]
    V = {v.index for f in bad for v in f.verts}
    for _ in range(RING): V |= {w.index for i in list(V) for e in bm.verts[i].link_edges for w in e.verts}
    inner = [i for i in V if all(w.index in V for e in bm.verts[i].link_edges for w in e.verts)]
    centre = nm in ("nava_CORP", "nava_CORP_etaj", "nava_PI"); pair = {}
    if centre:                                                             # partners taken BEFORE the relax, so the snap never moves a vertex onto a stranger
        L = [v for v in bm.verts if v.co.x < 0]; kd = KDTree(len(L))
        for k, v in enumerate(L): kd.insert((-v.co.x, v.co.y, v.co.z), L[k].index)
        kd.balance()
        for i in V:
            v = bm.verts[i]
            if v.co.x > 0:
                c, j, d = kd.find(v.co)
                if d is not None and d < SYM: pair[i] = j
    for _ in range(IT):
        new = {i: sum((e.other_vert(bm.verts[i]).co for e in bm.verts[i].link_edges), bm.verts[i].co * 0) / len(bm.verts[i].link_edges) for i in inner}
        for i, c in new.items(): bm.verts[i].co = c
    for i, j in pair.items(): c = bm.verts[j].co; bm.verts[i].co = (-c.x, c.y, c.z)
    ns = len(pair)
    bm.normal_update(); left = sum(1 for f in bm.faces if (lambda nb: nb and sum((g.normal for g in nb), f.normal * 0).length > 0 and f.normal.dot(sum((g.normal for g in nb), f.normal * 0).normalized()) < DOT)([g for e in f.edges for g in e.link_faces if g is not f]))
    bm.to_mesh(o.data); o.data.update(); print("PLIURI", nm, "gasite", len(bad), "netezite varfuri", len(inner), "simetrie", ns, "ramase", left)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
