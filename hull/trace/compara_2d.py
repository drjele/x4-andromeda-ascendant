# usage: python compara_2d.py <out_dir> <name>=<ship.npz> ...   (2026-12-11) orthographic silhouettes (sus, lat, fata) of ships in the ship frame,
# rasterised at RES m/px on one shared grid; per view vs the first ship: IoU and the symmetric edge Chamfer in m (distance transform), plus an overlay sheet
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, binary_erosion
from skimage.draw import polygon

RES = float(os.environ.get("RES", 2.0)); VIEWS = {"sus": (0, 1), "lat": (1, 2), "fata": (0, 2)}  # ortho: jos = sus, spate = fata
BOX = {0: (-760, 760), 1: (-1500, 1500), 2: (-430, 430)}


def sil(v, t, ax):
    a, b = ax; W = int((BOX[a][1] - BOX[a][0]) / RES); H = int((BOX[b][1] - BOX[b][0]) / RES); m = np.zeros((H, W), bool)
    P = np.stack([(v[:, a] - BOX[a][0]) / RES, (BOX[b][1] - v[:, b]) / RES], 1)
    for tri in P[t]:
        rr, cc = polygon(tri[:, 1], tri[:, 0], (H, W)); m[rr, cc] = True
        if len(rr) == 0:
            c = tri.mean(0).astype(int)
            if 0 <= c[1] < H and 0 <= c[0] < W: m[c[1], c[0]] = True
    return m


def edge(m):
    return m & ~binary_erosion(m)


out = sys.argv[1]; ships = [a.split("=") for a in sys.argv[2:]]; S = {}
for name, f in ships:
    d = np.load(f); v, t = d["v"], d["t"]; S[name] = {k: sil(v, t, ax) for k, ax in VIEWS.items()}; print("SIL", name, flush=True)
base = ships[0][0]; R = {}
for name, _ in ships[1:]:
    R[name] = {}
    for k in VIEWS:
        a, b = S[base][k], S[name][k]; iou = (a & b).sum() / max((a | b).sum(), 1)
        ea, eb = edge(a), edge(b); da, db = distance_transform_edt(~ea) * RES, distance_transform_edt(~eb) * RES
        ch = np.concatenate([db[ea], da[eb]])
        R[name][k] = {"iou": round(float(iou), 3), "chamfer_med_m": round(float(np.median(ch)), 1), "chamfer_p90_m": round(float(np.percentile(ch, 90)), 1)}
        img = np.zeros(a.shape + (3,), np.uint8); img[a & b] = (150, 150, 150); img[a & ~b] = (230, 120, 30); img[b & ~a] = (40, 140, 230)
        Image.fromarray(img).save(f"{out}/sil_{base}_vs_{name}_{k}.png")
    print(name, R[name], flush=True)
json.dump(R, open(f"{out}/siluete.json", "w"), indent=1)
