# usage: nt_venv/bin/python gen_gravuri.py <out.png>   env N=8192 M=3600 SEED=7 DENS=1 STIL=0 (1 = curved contours, R = line, G = pale line) WK=1 (line width factor)   (2026-12-28) the hull's engraved lines after the 2003 promo sheet (ref 02): sparse
# hairlines about 1 m wide, cut in the metal, never coloured: long lines that follow the ship's length, short angular strokes in loose groups, a few loops; most of the
# hull stays plain. One sheet for the whole ship (M metres), y along the image height, laid by |x| so S = D. No grid, no plates, no circuit.
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
E = lambda k, d: float(os.environ.get(k, d)); N, M = int(E("N", 8192)), E("M", 3600); r = np.random.default_rng(int(E("SEED", 7))); px = N / M; DENS, WK = E("DENS", 1), E("WK", 1)
im = Image.new("L", (N, N), 0); dr = ImageDraw.Draw(im); used = []
def rnd(P, c=4.0):                                                         # corners rounded over c metres
    P = np.asarray(P, float); out = [P[0]]
    for a, b, d in zip(P[:-2], P[1:-1], P[2:]):
        u, v = a - b, d - b; k = min(c, np.hypot(*u) * .45, np.hypot(*v) * .45); p0, p1 = b + u / np.hypot(*u) * k, b + v / np.hypot(*v) * k
        out += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * b + t * t * p1 for t in np.linspace(0, 1, 7)]
    return np.array(out + [P[-1]])
def line(P, w, g): dr.line([tuple(q) for q in np.asarray(P) * px], fill=int(g), width=max(2, round(w * WK * px)), joint="curve")
def free(c, rad): return all(np.hypot(*(c - q)) > rad + s for q, s in used)
def put(rad, tries=60):
    for _ in range(tries):
        c = r.uniform(rad, M - rad, 2)
        if free(c, rad): used.append((c, rad)); return c
for _ in range(int(70 * DENS)):                                            # long flowing lines along the ship, gently bent
    c = put(60)
    if c is None: continue
    L = r.uniform(120, 420); t = np.linspace(-.5, .5, 60); b = r.normal(0, .06) * L; s = r.normal(0, .05); P = np.c_[c[0] + s * L * t + b * (4 * t * t), c[1] + L * t]; line(P, .9, r.uniform(120, 200))
    if r.random() < .35: line(P[8:-14] + [r.choice([-1, 1]) * r.uniform(5, 10), 0], .8, 130)
for _ in range(int(150 * DENS)):                                           # loose groups of short angular strokes
    c = put(46)
    if c is None: continue
    for _ in range(r.integers(1, 4)):
        p = c + r.normal(0, 20, 2); th = r.choice([90, 90, 90, 70, 110, 45]) + r.normal(0, 8); sg = r.choice([-1, 1]); P = [p]
        for _ in range(r.integers(1, 4)): P.append(P[-1] + r.uniform(14, 62) * np.array([np.cos(np.radians(th)), np.sin(np.radians(th))])); sg = -sg; th += sg * r.choice([22, 35, 45, 60])   # zigzag, never closing into a letter or a box
        line(rnd(P, 9) if len(P) > 2 else P, r.uniform(.8, 1.2), r.uniform(130, 235))
for _ in range(int(22 * DENS)):                                            # leaf loops, long along the ship, one inside the other
    c = put(50)
    if c is None: continue
    a, b = r.uniform(9, 18), r.uniform(26, 46); t = np.linspace(0, 2 * np.pi * r.uniform(.7, 1), 90)
    for k in ([1, .72] if r.random() < .5 else [1]): line(np.c_[c[0] + a * k * np.sin(t) * (1 - .35 * np.cos(t)), c[1] + b * k * np.cos(t)], .9, 170)
if E("STIL", 0) > 0:                                                         # STIL=1 (12-28, after the review against ref 02): long closed curved contours, nested, gathered around features; a third of them pale; arms (|x| > 430) nearly plain
    im = Image.new("L", (N, N), 0); lt = Image.new("L", (N, N), 0); used = []; dl = ImageDraw.Draw(lt); dk = ImageDraw.Draw(im)
    def line(P, w, g, pale=False):
        q = [tuple(c) for c in np.asarray(P) * px]; k = max(2, round(w * WK * px)); dk.line(q, fill=int(g), width=k, joint="curve")
        if pale: dl.line(q, fill=int(g), width=k, joint="curve")
    def leaf(c, a, b, th, sh, wob, t): y = b * np.cos(t); x = a * np.sin(t) * (1 - .45 * sh * np.cos(t)) * (1 + wob[0] * np.cos(2 * t + wob[1])) + wob[2] * (y / b) ** 2 * a; q = np.radians(th); return np.c_[c[0] + x * np.cos(q) - y * np.sin(q), c[1] + x * np.sin(q) + y * np.cos(q)]
    hub = r.uniform([M * .5, M * .1], [M * .5 + 420, M * .9], (int(34 * DENS), 2))
    for h in hub:
        pale = r.random() < .34
        for _ in range(r.integers(4, 9)):
            c = h + r.normal(0, [44, 80]); kind = r.choice(["leaf", "pair", "comb", "ring", "long"], p=[.26, .24, 0, .03, .47]); rad = {"leaf": 55, "pair": 42, "comb": 14, "ring": 15, "long": 24}[kind]
            if not free(c, rad) or (abs(c[0] - M / 2) > 430 and r.random() < .7): continue
            used.append((c, rad)); sx = r.choice([-1, 1])
            if kind == "leaf":
                b = r.uniform(38, 90); a = b * r.uniform(.16, .3); wob = (r.uniform(0, .14), r.uniform(0, 6.3), r.normal(0, .4)); th, sh, t0 = r.normal(0, 9), r.uniform(-1, 1), r.uniform(0, 6.3)
                for k in (1, .7)[:r.choice([1, 2])]: line(leaf(c, a * k, b * (1 - (1 - k) * .5), th, sh, wob, t0 + np.linspace(0, 6.3 if r.random() < .5 else r.uniform(3.4, 5.2), 160)), 1.0, 215, pale)
            elif kind == "pair":                                             # one or two long cuts with a soft S bend; short repeated zigzags read as a chip (rejected)
                L1, L2, L3, dx, g = r.uniform(40, 120), r.uniform(26, 50), r.uniform(30, 110), sx * r.uniform(8, 22), r.uniform(5, 8); P = np.array([[0, -L1], [0, 0], [dx, L2 * .6], [dx, L2 * .6 + L3]])
                for q in range(r.choice([1, 1, 2])): line(rnd(P * [1, 1 - .25 * q] + c + [q * g * sx, 0], 24), 1.0, 215, pale)
            elif kind == "comb":
                H, g = r.uniform(9, 17), r.uniform(4, 5.5)
                for q in range(r.integers(3, 6)): line(np.array([[q * g, 0], [q * g, H]]) + c, 1.1, 205, pale)
            elif kind == "ring":
                t = np.linspace(0, 6.3, 60); a = r.uniform(4, 6)
                for k in range(1, r.integers(2, 5)): line(np.c_[c[0] + a * k * .8 * np.sin(t), c[1] + a * k * np.cos(t)], .9, 190, pale)
            else: L = r.uniform(110, 380); y = np.linspace(-.5, .5, 50); line(np.c_[c[0] + r.normal(0, .1) * L * 4 * y * y + r.normal(0, .06) * L * y, c[1] + L * y], .9, 190, pale)
    im, lt = (q.filter(ImageFilter.GaussianBlur(.6)) for q in (im, lt)); Image.merge("RGB", (im, lt, Image.new("L", (N, N), 0))).save(sys.argv[1]); print("acoperire % (jumatatea navei)", round((np.asarray(im)[:, N // 2:N // 2 + int(620 * px)] > 60).mean() * 100, 2), "motive", len(used)); sys.exit()
im = im.filter(ImageFilter.GaussianBlur(.6)); im.save(sys.argv[1]); print("acoperire %", round((np.asarray(im) > 60).mean() * 100, 2), "motive", len(used))
