# Circuit as a tree from the ship centre (asked 2026-12-04: "a CPU in the centre of the ship and every trace of the circuit reaches it, like the
# branches of a tree; only the circuit is printed"): one image for the whole ship, not a tile. Branches grow from the CPU pins by space
# colonisation (attractor points pull the tips, a tip stops near its attractors), every step snapped to 0 / 45 / 90 deg so it reads as a circuit;
# thickness by Leonardo's rule (r^2 = sum of the children's r^2), so trunks are thick at the CPU and twigs thin at the ends; pads at the tips.
# The left half is grown, the right half is its mirror. Writes circuit_copac_<N>.png (mask, white = trace) and a preview.
# Usage: python gen_copac.py <out_dir>   env N=8192 SEED=5 NA=700 STEP=40 INF=900 KILL=160 CPU=420 RTIP=3.5 KEEP=0.55 (straight-run hold) RMAX=22 GX=1
import sys, os, numpy as np
# The tips end in rhombic hunting-arrow heads pointing away from the CPU (ARL px from the widest point to the tip).
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
OD = sys.argv[1]; os.makedirs(OD, exist_ok=True); E = lambda k, d: os.environ.get(k, d)
N, SEED, NA, STEP, INF, KILL, CPU, RTIP = int(E("N", 8192)), int(E("SEED", 5)), int(E("NA", 700)), float(E("STEP", 40)), float(E("INF", 900)), float(E("KILL", 160)), int(E("CPU", 420)), float(E("RTIP", 3.5)); KEEP = float(E("KEEP", .55)); ARL = float(E("ARL", 34)); RMAX = float(E("RMAX", 22)); GX = float(E("GX", 1))   # RMAX / GX (12-04 round): trunk cap; width ~ r^GX, GX > 1 thickens the trunks only, so the tree reads from afar
rng = np.random.default_rng(SEED); C = N / 2; DIRS = np.array([(np.cos(a), np.sin(a)) for a in np.arange(8) * np.pi / 4])
A = rng.uniform([C * .03, N * .03], [C - CPU * .3, N * .97], (NA, 2))        # attractors over the left half, clear of the centre line
A = A[np.hypot(A[:, 0] - C, A[:, 1] - C) > CPU * 1.2]
P, par = [], []                                                              # nodes (x, y) and parent index; roots = CPU pins
for t in np.linspace(-.8, .8, 7): P.append((C - CPU / 2, C + t * CPU / 2)); par.append(-1)                   # left edge pins
for t in np.linspace(-.8, -.2, 4): P += [(C + t * CPU / 2, C - CPU / 2), (C + t * CPU / 2, C + CPU / 2)]; par += [-1, -1]   # top / bottom pins, left half
P = [np.array(p) for p in P]; par_dir = [-1] * len(P); alive = np.ones(len(A), bool)
for it in range(400):
    T = cKDTree(np.array(P)); d, k = T.query(A[alive], distance_upper_bound=INF); idx = np.where(alive)[0]; grow = {}
    for a, dd, kk in zip(idx, d, k):
        if np.isfinite(dd): grow.setdefault(kk, []).append(A[a] - P[kk])
    if not grow: break
    n0 = len(P)
    for kk, vs in grow.items():
        v = np.sum([q / np.linalg.norm(q) for q in vs], 0); v /= np.linalg.norm(v) + 1e-9
        dj = np.argmax(DIRS @ v); pk = par_dir[kk]
        if pk >= 0 and DIRS[pk] @ v > KEEP: dj = pk                             # keep the run straight while the pull allows: long runs, no staircase
        q = P[kk] + DIRS[dj] * STEP                                            # snapped to the 8 circuit directions
        if q[0] > C - CPU * .3 or not (0 < q[1] < N) or (abs(q[0] - C) < CPU * .5 and abs(q[1] - C) < CPU * .5): continue
        if T.query(q)[0] < STEP * .5: continue                                 # no stacking on an existing node
        P.append(q); par.append(kk); par_dir.append(dj)
    if len(P) == n0: break
    T2 = cKDTree(np.array(P[n0:])); dk, _ = T2.query(A[alive]); alive[idx[dk < KILL]] = False
P = np.array(P); par = np.array(par); n = len(P); ch = [[] for _ in range(n)]
for i, p in enumerate(par):
    if p >= 0: ch[p].append(i)
r = np.zeros(n)
for i in range(n - 1, -1, -1): r[i] = RTIP if not ch[i] else np.sqrt(sum(r[c] ** 2 for c in ch[i]))
img = Image.new("L", (N // 2, N), 0); dr = ImageDraw.Draw(img); w = lambda i: max(4, int(min(RTIP * (r[i] / RTIP) ** GX, RMAX) * 2))
for i in range(n):
    if par[i] >= 0: dr.line([tuple(P[par[i]]), tuple(P[i])], fill=255, width=w(i)); h = w(i) / 2; dr.ellipse([P[i][0] - h, P[i][1] - h, P[i][0] + h, P[i][1] + h], fill=255)
    if not ch[i] and par[i] >= 0:                                              # tip = an arrow head pointing outwards (asked 12-04: arrows, not rings)
        d = P[i] - P[par[i]]; d /= np.linalg.norm(d); o = np.array([-d[1], d[0]]); L_, B_ = ARL, ARL * .55
        dr.polygon([tuple(P[i] - d * L_ * .8), tuple(P[i] + o * B_), tuple(P[i] + d * L_), tuple(P[i] - o * B_)], fill=255)   # rhombus: the line widens into a hunting-arrow head
for i in range(n):
    if par[i] < 0: dr.line([tuple(P[i]), (P[i][0] + (CPU * .15 if abs(P[i][0] - (C - CPU / 2)) < 1 else 0), P[i][1] + (0 if abs(P[i][0] - (C - CPU / 2)) < 1 else (CPU * .15 if P[i][1] < C else -CPU * .15)))], fill=255, width=w(i))
h = CPU * .35; dr.rectangle([C - h, C - h, C, C + h], outline=255, width=14); dr.rectangle([C - h * .55, C - h * .55, C, C + h * .55], fill=255)   # CPU (left half)
a = np.asarray(img); a = np.concatenate([a, a[:, ::-1]], 1); Image.fromarray(a).save(f"{OD}/circuit_copac_{N}.png")
Image.fromarray(255 - a).resize((1024, 1024), Image.LANCZOS).save(f"{OD}/previzualizare_copac.png")
print("COPAC noduri", n, "varfuri", sum(1 for c in ch if not c), "radacini", int((par < 0).sum()), "atractori ramasi", int(alive.sum()), "oglinda", int(np.abs(a.astype(int) - a[:, ::-1]).max()))
