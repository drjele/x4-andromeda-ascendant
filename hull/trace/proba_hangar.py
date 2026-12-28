# usage: env <the v348_ai.sh recipe> [LIFT= LIFTC=1 NOLIP=1] nt_venv/bin/python proba_hangar.py <date dir> <out.npz>   (2026-12-28, v349)
# meshes only the hangar corner (x 200..460, y -270..-80, S side as +x) with the functions of nava_neteda8.py, no ship, no Blender. BOX=x0,y0,z0,x1,y1,z1 another box. NOLIP=1: the lift left out of the
# brow lean and of the hangar cavity. Prints the normal turn per metre over the down-facing edges: all, and away from the opening's own lip (> 12 m from the cavity).
import os, sys
import numpy as np
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nava_neteda8.py")).read(); head = src[:src.index('print("corp + etaj')]
if os.environ.get("NOLIP"):
    for a, b in (("fr = le(a) + (lt(a) - le(a)) * step((z - b) / (t - b), .15, .85)", "b_ = _ab2(a, y); fr = le(a) + (lt(a) - le(a)) * step((z - b_) / (t - b_), .15, .85)"), ("(ab2(a, y) + 16 - z) * slp(ab, a)", "(_ab2(a, y) + 16 - z) * slp(ab, a)"), ("+ ab2(a, y) + 16) / 2", "+ _ab2(a, y) + 16) / 2")): assert head.count(a) == 1, a; head = head.replace(a, b)
OUTF = sys.argv[2]; exec(compile(head, "nava_neteda8", "exec"))
f_all = eval(os.environ.get("F", "f_all")); v, t = mesh(f_all, *np.array([float(q) for q in os.environ.get("BOX", "200,-270,-260,460,-80,140").split(",")]).reshape(2, 3), float(os.environ.get("PAS", 2.5)))
g = np.stack([(f_all(v + dv) - f_all(v - dv)) for dv in np.eye(3) * .4], 1); g /= np.linalg.norm(g, axis=1)[:, None]
e = np.unique(np.sort(np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1), axis=0); ln = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); e, ln = e[ln > .5], ln[ln > .5]
ang = np.degrees(np.arccos(np.clip((g[e[:, 0]] * g[e[:, 1]]).sum(1), -1, 1))) / ln; dn = (g[e][:, :, 2] < -.3).all(1); far = dn & (f_h(v[e[:, 0]]) > 12)
print("REZ", os.path.basename(OUTF), "muchii in jos", int(dn.sum()), ">2/m", int((ang[dn] > 2).sum()), "| departe de buza: >2/m", int((ang[far] > 2).sum()), ">1/m", int((ang[far] > 1).sum()), "p99", np.percentile(ang[far], 99).round(2), "max", ang[far].max().round(2)); np.savez(OUTF, v=v, t=t, g=g)
