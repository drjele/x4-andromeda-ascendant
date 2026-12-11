# usage: python compara_v347.py <base.npz> <out_dir> <name>=<other.npz> ...   (2026-12-11) surface distance both ways between the base ship and each
# other ship (all in the ship frame, from corelare_export.py), per component zone (CONFIRMAT/zone/componente_v288.npz); writes <out>/abateri.json,
# <out>/abateri.md and per-sample distances <out>/d_<name>.npz for the heat-map sheets. Point-to-surface distance is exact (closest point on triangle).
import json
import sys

import numpy as np
import trimesh
from scipy.spatial import cKDTree

ZONES = "/home/adrian/Documents/Andromeda/CONFIRMAT/zone/componente_v288.npz"; N = int(__import__("os").environ.get("N", 200000)); rng = np.random.default_rng(0)


def load(f):
    d = np.load(f); return trimesh.Trimesh(d["v"], d["t"], process=False)


def sample(m, n):
    p, _ = trimesh.sample.sample_surface(m, n, seed=1); return p


def dist(p, m):
    q = trimesh.proximity.ProximityQuery(m); out = np.empty(len(p))
    for i in range(0, len(p), 20000):
        _, d, _ = q.on_surface(p[i:i + 20000]); out[i:i + 20000] = d
    return out


z = np.load(ZONES); zc = z["T"].mean(1); zt = cKDTree(zc); zn = z["zone"]


def zone_of(p):
    _, i = zt.query(p); return zn[i]


def stats(d):
    return {"n": int(len(d)), "med": round(float(np.median(d)), 2), "p90": round(float(np.percentile(d, 90)), 2), "max": round(float(d.max()), 2),
            "pct_sub_5m": round(100 * float((d < 5).mean()), 1)}


base = load(sys.argv[1]); out = sys.argv[2]; pb = sample(base, N); zb = zone_of(pb); R = {}
for arg in sys.argv[3:]:
    name, f = arg.split("="); o = load(f); po = sample(o, N); zo = zone_of(po)
    d_bo, d_ob = dist(pb, o), dist(po, base)
    r = {"baza_spre_alt": stats(d_bo), "alt_spre_baza": stats(d_ob), "zone": {}}
    for zz in sorted(set(zn)):
        a, b = d_bo[zb == zz], d_ob[zo == zz]
        r["zone"][zz] = {"baza_spre_alt": stats(a) if len(a) else None, "alt_spre_baza": stats(b) if len(b) else None}
    R[name] = r; np.savez(f"{out}/d_{name}.npz", pb=pb.astype(np.float32), d_bo=d_bo.astype(np.float32), po=po.astype(np.float32), d_ob=d_ob.astype(np.float32))
    print(name, r["baza_spre_alt"], r["alt_spre_baza"], flush=True)
json.dump(R, open(f"{out}/abateri.json", "w"), indent=1, ensure_ascii=False)
with open(f"{out}/abateri.md", "w") as f:
    f.write("# Abateri față de bază (m): mediană / p90 / max, % sub 5 m. „baza→alt” = cât de departe e baza de celălalt; „alt→baza” = invers\n\n")
    for name, r in R.items():
        f.write(f"## {name}\n\n| zona | baza→alt med | p90 | max | <5 m % | alt→baza med | p90 | max | <5 m % |\n|---|---|---|---|---|---|---|---|---|\n")
        for zz, s in [("TOT", {"baza_spre_alt": r["baza_spre_alt"], "alt_spre_baza": r["alt_spre_baza"]})] + list(r["zone"].items()):
            a, b = s["baza_spre_alt"] or {}, s["alt_spre_baza"] or {}
            f.write(f"| {zz} | {a.get('med', '')} | {a.get('p90', '')} | {a.get('max', '')} | {a.get('pct_sub_5m', '')} | {b.get('med', '')} | {b.get('p90', '')} | {b.get('max', '')} | {b.get('pct_sub_5m', '')} |\n")
        f.write("\n")
