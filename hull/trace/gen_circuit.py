# Hull texture with a subtle circuit board pattern (asked 2026-11-29: "no baked shadows, symmetric, a bit darker but still grey, a subtle
# circuit board pattern, symmetric about the ship's axis"): a uniform grey ground (no large-scale light/dark), traces on a CELL px grid at
# 0 / 45 / 90 deg with chamfered turns, round pads at the ends, vias, parallel bus bands; the left half drawn, the right half its mirror, so
# the tile is mirror symmetric; traces wrap vertically and the mirror closes the sides, so it tiles without seams. Writes albedo, height
# (16 bit), roughness and a preview; prints the checks (block uniformity, mirror error, edge match, mean colour).
# Usage: python gen_circuit.py <out_dir>   env N=4096 CELL=32 SEED=7 BASE=145,146,148 TR=7 (trace brightness +) NTR=900 NBUS=40
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OD = sys.argv[1]; os.makedirs(OD, exist_ok=True); E = lambda k, d: os.environ.get(k, d)
N, CELL, SEED, TR, NTR, NBUS = int(E("N", 4096)), int(E("CELL", 32)), int(E("SEED", 7)), float(E("TR", 7)), int(E("NTR", 900)), int(E("NBUS", 40)); BASE = np.array([float(q) for q in E("BASE", "145,146,148").split(",")])
rng = np.random.default_rng(SEED); S = 2; W, H = N // 2 * S, N * S; G = CELL * S                    # left half, drawn at 2x for clean edges
hi = Image.new("L", (W, H), 0); d = ImageDraw.Draw(hi); vias = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(vias)
DIRS = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
def line(pts, w):
    for k in (-1, 0, 1):                                                       # vertical wrap: draw the copies above / below
        d.line([(x, y + k * H) for x, y in pts], fill=255, width=w, joint="curve")
def pad(x, y, r, img=None, fill=255):
    for k in (-1, 0, 1): (img or d).ellipse([x - r, y + k * H - r, x + r, y + k * H + r], fill=fill)
def walk(x, y, n, w):
    pts = [(x, y)]; di = rng.integers(0, 8)
    for _ in range(n):
        if rng.random() < .25: di = (di + rng.choice([-1, 1])) % 8                # 45 deg turns only (chamfered corners)
        dx, dy = DIRS[di]; nx, ny = x + dx * G, y + dy * G
        if not (G <= nx <= W - G): di = (di + 4) % 8; continue                     # stay inside the half (the mirror closes the side)
        x, y = nx, ny; pts.append((x, y))
    return pts
for _ in range(NTR):
    x = int(rng.integers(1, W // G - 1)) * G; y = int(rng.integers(0, H // G)) * G; w = int(rng.choice([2, 3, 3, 4])) * S
    pts = walk(x, y, int(rng.integers(4, 24)), w); line(pts, w); r = w * 1.8
    for q in (pts[0], pts[-1]):
        if rng.random() < .7: pad(*q, r)
for _ in range(NBUS):                                                          # bus: 3..7 parallel straight runs with 45 deg ends
    n = int(rng.integers(3, 8)); x = int(rng.integers(2, W // G - 12)) * G; y = int(rng.integers(0, H // G)) * G; L = int(rng.integers(6, 20)) * G; vert = rng.random() < .5
    for i in range(n):
        o = i * G // 2
        pts = [(x + o, y), (x + o, y + L), (x + o + G, y + L + G)] if vert else [(x, y + o), (x + L, y + o), (x + L + G, y + o + G)]
        line(pts, 2 * S); pad(*pts[-1], 3 * S)
for _ in range(NTR // 2):
    x = int(rng.integers(1, W // G)) * G; y = int(rng.integers(0, H // G)) * G; pad(x, y, 5 * S, dv); pad(x, y, 2 * S, dv, 0)
h = np.asarray(hi.resize((N // 2, N), Image.LANCZOS), float) / 255; v = np.asarray(vias.resize((N // 2, N), Image.LANCZOS), float) / 255
h = np.hstack([h, h[:, ::-1]]); v = np.hstack([v, v[:, ::-1]])                    # mirror: the tile is left-right symmetric
fine = rng.normal(0, 1, (N, N // 2)); fine = np.hstack([fine, fine[:, ::-1]])         # very fine grain, symmetric too, no large-scale variation
height = .5 + .06 * h + .05 * v - .02 * np.asarray(Image.fromarray((v * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), float) / 255
alb = BASE[None, None] + (TR * h + .6 * TR * v)[..., None] + fine[..., None] * .6
rough = .55 - .1 * h - .05 * v
Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8)).save(f"{OD}/circuit_albedo_{N}.png")
Image.fromarray((np.clip(height, 0, 1) * 65535).astype(np.uint16)).save(f"{OD}/circuit_height_{N}.png")
Image.fromarray((np.clip(rough, 0, 1) * 255).astype(np.uint8)).save(f"{OD}/circuit_roughness_{N}.png")
B = alb.mean(2).reshape(N // 256, 256, N // 256, 256).mean((1, 3)); print("CIRCUIT medie RGB", alb.reshape(-1, 3).mean(0).round(1), "| blocuri 256 px: abatere max", round(float(np.abs(B - B.mean()).max()), 2),
      "| oglinda max", float(np.abs(alb - alb[:, ::-1]).max()), "| margini sus/jos", round(float(np.abs(alb[0] - alb[-1]).mean()), 2), "| acoperire trasee", round(float((h > .5).mean()), 3))
p = Image.fromarray(np.clip(alb, 0, 255).astype(np.uint8)); t = Image.new("RGB", (2 * N, 2 * N))
for i in range(2):
    for j in range(2): t.paste(p, (i * N, j * N))
t.resize((2048, 2048)).save(f"{OD}/preview_tile_2x2.png"); p.crop((0, 0, 1024, 1024)).save(f"{OD}/preview_crop_1024.png")
