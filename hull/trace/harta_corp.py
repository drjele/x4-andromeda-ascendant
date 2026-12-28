# usage: nt_venv/bin/python harta_corp.py <out.png> <ship.npz> <ref.npz> <moreno.npz>   env N=250000 MAX=40 (2026-12-28)
# distance of the outside of our body to the nearest of the source models (and which way: + ours is outside), per object and as a colour map; and the reference parts we do not have
import sys, os, numpy as np, trimesh
from scipy.spatial import cKDTree
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
N, MX = int(os.environ.get("N", 250000)), float(os.environ.get("MAX", 40)); rng = np.random.default_rng(0)
def smp(d, keep, n):
    k = keep[d["o"]]; t = d["v"][d["t"][k]]; o = d["o"][k]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(c, axis=1); i = rng.choice(len(t), n, p=a / a.sum()); u, v = rng.random((2, n, 1)); s = u + v > 1; u, v = np.where(s, 1 - u, u), np.where(s, 1 - v, v)
    return t[i, 0] + u * (t[i, 1] - t[i, 0]) + v * (t[i, 2] - t[i, 0]), c[i] / (a[i, None] + 1e-9), o[i]
def seen(p, pall, cell=5, tol=6):   # within tol of the first surface in one of 6 directions
    r = np.zeros(len(p), bool)
    for ax in range(3):
        for sg in (1, -1):
            j = [q for q in range(3) if q != ax]; key = lambda q: (np.floor(q[:, j[0]] / cell).astype(int) + 1000) * 4000 + np.floor(q[:, j[1]] / cell).astype(int) + 1000
            ka = key(pall); M = np.full(4000 * 2500, -1e9); np.maximum.at(M, ka, sg * pall[:, ax]); r |= sg * p[:, ax] > M[key(p)] - tol
    return r
S, R, M = (np.load(f, allow_pickle=True) for f in sys.argv[2:5]); sn, rn, mn = ([str(q) for q in d["n"]] for d in (S, R, M))
body = np.array([n.split("nava_")[1].split("_S")[0] in ("AI_D", "AI", "AS", "AS_D", "BJ", "BJ_D", "BS", "BS_D", "CORP", "CORP_etaj", "PI", "PS", "PS_rama", "PS_carena", "brat_fata", "brat_fata_D", "brat_fata_varf", "brat_fata_varf_D", "ureche", "ureche_D", "capac_086") for n in sn])
red = np.array(["Circle" not in n and "Plane" not in n for n in rn]); mk = np.array([not n.startswith(("Circle.0", "NurbsPath.043", "NurbsPath.041")) for n in mn])
ps, ns, os_ = smp(S, body, N); al = smp(S, np.ones(len(sn), bool), N * 3)[0]; k = seen(ps, al); ps, ns, os_ = ps[k], ns[k], os_[k]
pr, nr, or_ = smp(R, red, N * 6); pm = smp(M, mk, N * 6)[0]
dr, ir = cKDTree(pr).query(ps, workers=8); dm = cKDTree(pm).query(ps, workers=8)[0]; sg = np.sign(((ps - pr[ir]) * ns).sum(1)); d = np.minimum(dr, dm) * sg
print("%-26s %6s %6s %6s | fata de oricare model: med p90 max | semn" % ("obiect", "REF med", "p90", "MOR med"))
for i, n in enumerate(sn):
    q = os_ == i
    if q.sum() > 50 and not n.endswith("_D"): e = np.abs(d[q]); print("%-26s %6.1f %6.1f %6.1f | %5.1f %5.1f %5.1f | %+.1f" % (n, np.median(dr[q]), np.percentile(dr[q], 90), np.median(dm[q]), np.median(e), np.percentile(e, 90), e.max(), np.median(d[q])))
b = np.abs(d) > 15; c = np.stack([np.abs(ps[:, 0]) // 80, ps[:, 1] // 80, ps[:, 2] // 80], 1)[b]; u, w = np.unique(c, axis=0, return_counts=True); print("zone > 15 m (|x| y z centru, cate, semn, obiecte):")
for i in np.argsort(-w)[:22]:
    q = np.where(b)[0][(c == u[i]).all(1)]; print(np.round((u[i] + .5) * 80).astype(int).tolist(), w[i], round(float(np.median(d[q])), 1), sorted({sn[j].replace("nava_", "") for j in np.unique(os_[q]) if not sn[j].endswith("_D")}))
k = seen(pr, pr); pr, or_ = pr[k], or_[k]; dq = cKDTree(al).query(pr, workers=8)[0]; print("piese din referinta departe de noi (p50 > 10 m):")
for i, n in enumerate(rn):
    q = or_ == i
    if q.sum() > 40 and np.median(dq[q]) > 10 and not n.endswith("_D"): print("  ", n, round(float(np.median(dq[q])), 1), np.round(np.median(pr[q], 0)).astype(int).tolist())
fig, A = plt.subplots(2, 2, figsize=(20, 15), facecolor="#1c1c1c")
for ax, (t, i, j, m, s) in zip(A.flat, (("sus", 1, 0, 2, 1), ("jos", 1, 0, 2, -1), ("lateral (S)", 1, 2, 0, -1), ("spate", 0, 2, 1, -1))):
    o = np.argsort(s * ps[:, m]); o = o[(ns[o, m] * s) > .05] if t != "x" else o; h = ax.scatter(ps[o, i], ps[o, j], c=d[o], s=1.5, cmap="RdBu_r", vmin=-MX, vmax=MX, lw=0); ax.set_aspect("equal"); ax.set_facecolor("#1c1c1c"); ax.set_title(t, color="w"); ax.tick_params(colors="w")
fig.colorbar(h, ax=A, shrink=.5).ax.tick_params(colors="w"); fig.suptitle("rosu = nava noastra iese in afara fata de modele, albastru = e inauntru (m)", color="w"); fig.savefig(sys.argv[1], dpi=80)
