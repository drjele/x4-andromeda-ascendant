# Layered hull texture (asked 2026-12-04: "the circuit idea, but ONE complete circuit, not many little dashes; the base grid, over it the circuit,
# over that the decorations"): layer 1 = plate grid (panels split recursively, engraved seams), layer 2 = one connected circuit (a spanning tree
# over a coarse node lattice, short dead ends pruned, so every trace belongs to the same network; 0 / 45 / 90 deg runs, pads at the ends).
# The left half is drawn, the right half is its mirror (symmetric about the ship axis); the lattice wraps vertically and both halves meet at
# the centre line through a few crossing traces, so the tile repeats without seams. Writes the composite maps under the names
# nava_textura_circuit.py reads, plus each layer alone (strat_*) and previews. GR / CT set how strong each layer reads.
# Usage: python gen_straturi.py <out_dir>   env N=4096 SEED=3 BASE=160,158,170 GR=22 CT=28 NODE=256 PRUNE=2 PMIN=420 PMAX=1100
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OD = sys.argv[1]; os.makedirs(OD, exist_ok=True); E = lambda k, d: os.environ.get(k, d)
N, SEED, GR, CT, NODE, PRUNE = int(E("N", 4096)), int(E("SEED", 3)), float(E("GR", 22)), float(E("CT", 28)), int(E("NODE", 256)), int(E("PRUNE", 2))
PMIN, PMAX = int(E("PMIN", 420)), int(E("PMAX", 1100)); BASE = np.array([float(q) for q in E("BASE", "160,158,170").split(",")])
rng = np.random.default_rng(SEED); W, H = N // 2, N

# layer 1: plates (recursive split of the half, cuts snapped to 32 px so the seams line up into long runs)
seam = Image.new("L", (W, H), 0); ds = ImageDraw.Draw(seam); snap = lambda v: int(round(v / 32)) * 32
def split(x0, y0, x1, y1):
    w, h = x1 - x0, y1 - y0
    if max(w, h) < PMAX and (max(w, h) < PMIN * 1.6 or rng.random() < .35): return ds.rectangle([x0, y0, x1, y1], outline=255, width=3)
    if w > h * rng.uniform(.8, 1.25): c = snap(x0 + w * rng.uniform(.35, .65)); split(x0, y0, c, y1); split(c, y0, x1, y1)
    else: c = snap(y0 + h * rng.uniform(.35, .65)); split(x0, y0, x1, c); split(x0, c, x1, y1)
split(0, 0, W, H)

# layer 2: one connected circuit = spanning tree over the node lattice (torus in y), leaves pruned PRUNE times
nc, nr = W // NODE, H // NODE; nodes = [(i, j) for i in range(nc) for j in range(nr)]
def nb(i, j): return [(i + di, (j + dj) % nr) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + di < nc]
seen = {nodes[rng.integers(len(nodes))]}; front = [(seen.copy().pop(), q) for q in nb(*next(iter(seen)))]; edges = []
while front:
    a, b = front.pop(rng.integers(len(front)))
    if b in seen: continue
    seen.add(b); edges.append((a, b)); front += [(b, q) for q in nb(*b) if q not in seen]
for _ in range(PRUNE):
    deg = {}
    for a, b in edges: deg[a] = deg.get(a, 0) + 1; deg[b] = deg.get(b, 0) + 1
    edges = [(a, b) for a, b in edges if deg[a] > 1 and deg[b] > 1]
P = lambda n: (n[0] * NODE + NODE // 2, n[1] * NODE + NODE // 2)
tr = Image.new("L", (W, H), 0); dt = ImageDraw.Draw(tr)
def run(p, q, w):                                                             # orthogonal run with one 45 deg chamfer at the turn
    (x0, y0), (x1, y1) = p, q
    if abs(y1 - y0) > H / 2: y1 += H if y1 < y0 else -H                        # torus edge: go the short way, drawn on both copies
    dx, dy = x1 - x0, y1 - y0; c = min(abs(dx), abs(dy)); m = (x0 + np.sign(dx) * (abs(dx) - c), y0)
    pts = [(x0, y0), m, (x1, y1)]
    for k in (-1, 0, 1): dt.line([(x, y + k * H) for x, y in pts], fill=255, width=w, joint="curve")
deg = {}
for a, b in edges: deg[a] = deg.get(a, 0) + 1; deg[b] = deg.get(b, 0) + 1
for a, b in edges:
    w = 12 if deg.get(a, 0) > 2 and deg.get(b, 0) > 2 else 8; run(P(a), P(b), w)
    if w == 9: run((P(a)[0] + 16, P(a)[1] + 16), (P(b)[0] + 16, P(b)[1] + 16), 4)   # trunk lines carry a thin parallel bus
for n, k in deg.items():
    x, y = P(n); r = 14 if k == 1 else 8
    for s in (-1, 0, 1): dt.ellipse([x - r, y + s * H - r, x + r, y + s * H + r], outline=255, width=5, fill=0 if k == 1 else 255)
rim = [n for n in deg if n[0] == nc - 1]                                       # crossings to the mirrored half: the two trees become one
for k in rng.choice(len(rim), size=min(len(rim), max(2, nr // 4)), replace=False):
    x, y = P(rim[k]); dt.line([(x, y), (W, y)], fill=255, width=6)

def full(a): a = np.asarray(a, float) / 255; return np.concatenate([a, a[:, ::-1]], 1)
S, T = full(seam.filter(ImageFilter.GaussianBlur(1))), full(tr.filter(ImageFilter.GaussianBlur(1)))
alb = np.clip(BASE[None, None] - GR * S[..., None] + CT * T[..., None] * np.array([.6, .75, 1.2]), 0, 255).astype(np.uint8)
hgt = np.clip(32768 - 2400 * S + 1500 * T, 0, 65535).astype(np.uint16); rou = np.clip(140 + 20 * S - 25 * T, 0, 255).astype(np.uint8)
Image.fromarray(alb).save(f"{OD}/circuit_albedo_{N}.png"); Image.fromarray(hgt).save(f"{OD}/circuit_height_{N}.png"); Image.fromarray(rou).save(f"{OD}/circuit_roughness_{N}.png")
Image.fromarray((255 - 255 * S).astype(np.uint8)).save(f"{OD}/strat_1_grila.png"); Image.fromarray((255 - 255 * T).astype(np.uint8)).save(f"{OD}/strat_2_circuit.png")
Image.fromarray(alb).resize((1024, 1024)).save(f"{OD}/previzualizare.png")
print("STRATURI noduri", len(seen), "muchii", len(edges), "frunze", sum(k == 1 for k in deg.values()), "oglinda", float(np.abs(alb - alb[:, ::-1]).max()), "medie", alb.reshape(-1, 3).mean(0).round(1))
