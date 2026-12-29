# usage: nt_venv/bin/python lista_decor.py <referinta.npz> <nava_<v>.npz> <out dir>   (2026-12-29) every relief piece of REFERINTA: the piece of our ship it falls on, its distance to our surface, what we already have; lista.tsv + harta.png
import sys, collections, numpy as np
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R, N, O = sys.argv[1:4]
def load(p):
    d = np.load(p, allow_pickle=True); return d["v"], d["t"], d["o"], [str(q) for q in d["n"]]
rv, rt, ro, rn = load(R); v, t, o, n = load(N); print("ref", rv.min(0).round(), rv.max(0).round(), len(rn), "nava", v.min(0).round(), v.max(0).round())
tri = v[t]; c = tri.mean(1); k = cKDTree(c); nr = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nr /= np.maximum(np.linalg.norm(nr, axis=1), 1e-9)[:, None]
big = {"R001", "R002", "R005", "R004", "R003", "R006", "R008"}; rows = []
for i, q in enumerate(rn):
    code = q.split()[0]
    if code in big or not code.startswith("R"): continue
    ids = np.unique(rt[ro == i]); p = rv[ids]
    if len(p) > 3000: p = p[:: len(p) // 3000 + 1]
    d, j = k.query(p, workers=4); s = ((p - c[j]) * nr[j]).sum(1); own = collections.Counter(n[a] for a in o[j]).most_common(1)[0]
    rows.append((code, q, own[0], own[1] / len(p), *np.percentile(s, [5, 50, 95]), float(np.median(d)), *(p.max(0) - p.min(0)), *((p.max(0) + p.min(0)) / 2)))
rows.sort(key=lambda r: (r[2].rsplit("_", 1)[0] if r[2][-2:] in ("_S", "_D") else r[2], -r[8] * r[9]))
with open(O + "/lista.tsv", "w") as f:
    f.write("cod\tobiect\tpiesa_noastra\tparte\toffset_p5\toffset_med\toffset_p95\tdist_med\tdx\tdy\tdz\tcx\tcy\tcz\n")
    for r in rows: f.write("\t".join(q if isinstance(q, str) else f"{q:.2f}" for q in r) + "\n")
g = collections.defaultdict(list)
for r in rows: g[r[2].rsplit("_", 1)[0] if r[2][-2:] in ("_S", "_D") else r[2]].append(r)
for a, l in sorted(g.items(), key=lambda q: -len(q[1])): print(f"{a}: {len(l)} | lipite(<6 m) {sum(r[7] < 6 for r in l)} | departe(>25 m) {sum(r[7] > 25 for r in l)} |", " ".join(f"{r[0]}({r[1].split()[1]};{r[7]:.0f})" for r in sorted(l, key=lambda r: -r[8] * r[9])[:14]))
fig, ax = plt.subplots(1, 2, figsize=(22, 17)); sub = c[:: max(1, len(c) // 150000)]; cm = plt.cm.tab20
for A, up in zip(ax, (1, -1)):
    A.plot(up * sub[:, 0], sub[:, 1], ",", color=".85"); A.set(aspect="equal", title="de sus" if up > 0 else "de jos")
    for z, (a, l) in enumerate(sorted(g.items())):
        for r in l:
            i = rn.index(r[1]); p = rv[np.unique(rt[ro == i])]
            if (np.median(p[:, 2]) > (0 if up > 0 else -1e9)) and (up > 0 or np.median(p[:, 2]) <= 0): A.plot(up * p[::3, 0], p[::3, 1], ".", ms=1, color=cm(z % 20)); A.text(up * r[11], r[12], r[0][1:], fontsize=6)
plt.tight_layout(); plt.savefig(O + "/harta.png", dpi=80)
