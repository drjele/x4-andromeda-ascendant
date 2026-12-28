# usage: nt_venv/bin/python gen_ardezie.py <REFERINTA.npz> <out base>   env N=8192 M=3600 CC=0,-380,100 (2026-12-28) outlines of the reference's slate pieces as sheets with the layout of
# gen_gravuri.py: <base>_z.png R = faces up, G = faces down (|x|, y); <base>_x.png R = faces outboard, G = inboard (z, y). Facets blurred over 3 m, the edge is cut at half in the shader, so
# it does not depend on the hull mesh. Pieces: PIECES (name parts); nava_material_original.py says where on the hull each sheet counts.
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
E = lambda k, d: os.environ.get(k, d); N, M = int(E("N", "8192")), float(E("M", "3600")); CC = [float(q) for q in E("CC", "0,-380,100").split(",")]; px = N / M
PIECES = E("PIECES", "R159,R140,R079,R037,R225,R077,R146,R027,R100,R031,R066,R054").split(",")
d = np.load(sys.argv[1], allow_pickle=True); n = [str(q) for q in np.array(d["n"])]; v, t, o = d["v"], d["t"], d["o"]; ids = [i for i, q in enumerate(n) if any(p + " " in q for p in PIECES)]; print("piese", len(ids), "din", len(PIECES))
T = v[t[np.isin(o, ids)]].astype(float); T = T[T[:, :, 0].mean(1) < 30]; nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nr /= np.linalg.norm(nr, axis=1)[:, None] + 1e-9; T[:, :, 0] = np.abs(T[:, :, 0]); nr[:, 0] *= -1   # S half as |x|: outboard = +
U = [(T[:, :, k] - c) * px + N / 2 for k, c in enumerate(CC)]
for ax, (u, w), f in (("z", (0, 1), nr[:, 2]), ("x", (2, 1), nr[:, 0])):
    ch = []
    for s in (1, -1):
        im = Image.new("L", (N, N), 0); dr = ImageDraw.Draw(im)
        for i in np.nonzero(f * s > .12)[0]: dr.polygon([(U[u][i, j], N - U[w][i, j]) for j in range(3)], fill=255, outline=255)   # image rows run down, V runs up
        ch.append(im.filter(ImageFilter.GaussianBlur(3 * px / 2)))
    Image.merge("RGB", ch + [Image.new("L", (N, N), 0)]).save(f"{sys.argv[2]}_{ax}.png")
