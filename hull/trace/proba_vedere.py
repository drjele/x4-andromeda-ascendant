# usage: nt_venv/bin/python proba_vedere.py <out.png> <dir x,y,z> <probe.npz> ...   (2026-12-28) shaded orthographic views of box probes without Blender (point splat with a depth buffer)
import sys, os, numpy as np
from PIL import Image, ImageDraw
D = np.array([float(q) for q in sys.argv[2].split(",")]); D /= np.linalg.norm(D); R = np.cross([0, 0, 1], D); R /= np.linalg.norm(R); U = np.cross(D, R); K = D * .5 + U * .6 - R * .5; K /= np.linalg.norm(K); IM = []
for f in sys.argv[3:]:
    z = np.load(f); v, t, g = z["v"], z["t"], z["g"]; b = np.array([(i / 4, j / 4, 1 - (i + j) / 4) for i in range(5) for j in range(5 - i)]); P = np.einsum("kj,njc->nkc", b, v[t]).reshape(-1, 3); G = np.einsum("kj,njc->nkc", b, g[t]).reshape(-1, 3); G /= np.linalg.norm(G, axis=1)[:, None] + 1e-9
    k = G @ D > -.05; P, G = P[k], G[k]; x, y, d = P @ R, -(P @ U), P @ D; s = 700 / max(np.ptp(x), np.ptp(y)); i, j = ((x - x.min()) * s).astype(int), ((y - y.min()) * s).astype(int); o = np.argsort(d); I = np.zeros((701, 701)) + .15; h = G @ K; I[j[o], i[o]] = (.12 + .6 * np.clip(h, 0, 1) + .35 * np.clip(h, 0, 1) ** 24)[o]
    q = Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8)); ImageDraw.Draw(q).text((6, 4), os.path.basename(f), fill=255); IM.append(q)
s = Image.new("L", (701 * len(IM), 701)); [s.paste(q, (701 * i, 0)) for i, q in enumerate(IM)]; s.save(sys.argv[1])
