# usage: python pilot_ai_masura.py <proba_dir> <v347.npz> <REFERINTA.npz> <moreno.npz>   (2026-12-11, nava_AI pilot) the pilot stretch (YMIN..YMAX) of v347 nava_AI_S
# and of the pilot surfaces A / B, each sampled and split into roof (normal up) / underside (normal down): distance (m, median / p90) to the reference
# bodies (REFERINTA R001 084_D, moreno Cube) and, for the roof, to v347's own roof (it must stay put). Writes masura.md in the proba dir.
import os
import sys

import numpy as np
import trimesh

PD, F347, FREF, FMOR = sys.argv[1:5]; YMIN, YMAX = float(os.environ.get("YMIN", -415)), float(os.environ.get("YMAX", -210))


def body(f, names):
    d = np.load(f); n = np.array(d["n"]); return trimesh.Trimesh(d["v"], d["t"][np.isin(n[d["o"]], names)], process=False)


def sample(m, k=20000):
    p, fi = trimesh.sample.sample_surface_even(m, k * 3, seed=1); keep = (p[:, 1] > YMIN) & (p[:, 1] < YMAX); return p[keep], m.face_normals[fi[keep]]


ai = body(F347, ["nava_AI_S"]); R = {"REFERINTA": body(FREF, ["R001 084_D"]), "moreno": body(FMOR, ["Cube"])}; Q = {k: trimesh.proximity.ProximityQuery(m) for k, m in R.items()}
out = ["| variantă | parte | față de REFERINTA med / p90 | față de moreno med / p90 | față de acoperișul v347 med / max |", "|---|---|---|---|---|"]
S = {"v347": ai, **{k: trimesh.Trimesh(np.load(f"{PD}/{k}.npz")["v"], np.load(f"{PD}/{k}.npz")["t"], process=False) for k in "AB"}}
qa = trimesh.proximity.ProximityQuery(ai); dist = lambda q, x: q.on_surface(x)[1]
for k, m in S.items():
    p, nn = sample(m)
    if k != "v347" and np.median(nn[:, 2] * np.sign(p[:, 2])) < 0: nn = -nn               # pilot tubes: orient normals outward (roof up)
    for part, sel in (("acoperiș", nn[:, 2] > .3), ("dedesubt", nn[:, 2] < -.3)):
        q = p[sel]; d = [dist(Q[r], q) for r in R]; row = f"| {k} | {part} | " + " | ".join(f"{np.median(x):.1f} / {np.percentile(x, 90):.1f}" for x in d)
        da = dist(qa, q) if part == "acoperiș" and k != "v347" else None
        row += f" | {np.median(da):.1f} / {da.max():.1f} |" if part == "acoperiș" and k != "v347" else " | — |"; out.append(row)
open(f"{PD}/masura.md", "w").write(f"Pilot nava_AI_S, y {YMIN:.0f}…{YMAX:.0f} (fără capete), distanțe în m\n\n" + "\n".join(out) + "\n"); print("\n".join(out))
