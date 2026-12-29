# usage: nt_venv/bin/python ghidaj_etaj_tv.py <nava_<v>.npz> <back view crop.png, 1500 px wide, ship axis in the middle> <out.png>   (2026-12-29) guides for the aft deck read off the official back view: shoulders, saddle, one U band; ours cut at two y. Local scale from the leg spacing: an estimate, not a calibrated camera
import sys, numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from scipy.interpolate import PchipInterpolator as PI
S, Z0 = .613, 360.; d = np.load(sys.argv[1], allow_pickle=True); v, t, o, n = d["v"], d["t"], d["o"], [str(q) for q in d["n"]]; im = plt.imread(sys.argv[2])
um = np.array([[0, 524], [120, 526], [210, 519], [280, 490], [335, 458], [380, 442], [430, 434], [490, 450], [540, 490], [570, 540], [650, 600], [745, 668]], float)   # body crest, px from the axis / from the top, both sides averaged
ui = np.array([[0, 440], [80, 438], [118, 422], [141, 385], [150, 330], [154, 260], [168, 185], [205, 125], [270, 85]], float); ue = np.array([[0, 489], [100, 492], [190, 512], [240, 505], [300, 470], [345, 438], [300, 385], [262, 330], [256, 260], [275, 180], [320, 130]], float)
m = lambda q: np.c_[q[:, 0] * S, Z0 - q[:, 1] * S]
def sm(q):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; w = np.linspace(0, s[-1], 300); return np.c_[PI(s, q[:, 0])(w), PI(s, q[:, 1])(w)]
fig, ax = plt.subplots(1, 3, figsize=(27, 9)); ax[0].imshow(im, extent=(-750 * S, 750 * S, Z0 - im.shape[0] * S, Z0)); C = {"nava_CORP": "k", "nava_CORP_etaj": "tab:orange", "nava_AS": "tab:blue", "nava_BS": "tab:green", "nava_AI": ".5"}
for A, y in ((ax[1], -620), (ax[2], -500)):
    for k, c in C.items():
        ids = [i for i, q in enumerate(n) if q == k or q.rsplit("_", 1)[0] == k and q[-2:] in ("_S", "_D")]; T = v[t[np.isin(o, ids)]]; a = T[:, :, 1] - y; T, a = T[(a.min(1) < 0) & (a.max(1) > 0)], a[(a.min(1) < 0) & (a.max(1) > 0)]; seg = []
        for i, j in ((0, 1), (1, 2), (2, 0)): h = a[:, i] * a[:, j] < 0; w = a[:, i] / np.where(h, a[:, i] - a[:, j], 1); seg.append(np.where(h[:, None], T[:, i] + w[:, None] * (T[:, j] - T[:, i]), np.nan)[:, [0, 2]])
        q = np.vstack(seg); A.plot(q[:, 0], q[:, 1], ".", ms=1.5, color=c, label=k)
    A.set_title(f"v354 taiata la y {y}, peste ea ghidajele propuse")
for A in ax:
    for g, c, l in ((um, "red", "corpul: umeri + sa"), (ui, "magenta", "U, interior"), (ue, "purple", "U, exterior")):
        q = sm(m(g)); A.plot(q[:, 0], q[:, 1], color=c, lw=2.5, label=l); A.plot(-q[:, 0], q[:, 1], color=c, lw=2.5)
    A.set(aspect="equal", xlim=(-460, 460), ylim=(-150, 370)); A.legend(loc="lower left", markerscale=6)
ax[0].set_title("vederea oficiala din spate + ghidajele"); plt.tight_layout(); plt.savefig(sys.argv[3], dpi=70)
