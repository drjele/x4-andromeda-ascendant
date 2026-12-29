# usage: nt_venv/bin/python ghidaj_as_tv.py <ship.npz> <out dir>   (2026-12-29) guides proposed for the foot nava_AS from the TV views: back (x, z) and side (y, z) beside the present section extremes; writes ghidaj_as.npz and foaie_as.png, the ship is not touched
import sys, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from scipy.interpolate import PchipInterpolator
from PIL import Image
f, O = sys.argv[1:3]; R = "/home/adrian/Documents/Andromeda/references/"
G = {"interior": [(170, 20), (174, 45), (184, 68), (200, 85), (222, 95), (245, 99), (268, 106), (290, 124)], "exterior": [(168, 196), (180, 172), (198, 157), (222, 151), (245, 153), (268, 165), (290, 190)],   # z, x
     "fata": [(168, -300), (180, -340), (200, -372), (222, -390), (245, -398), (268, -404), (290, -408)], "spate": [(112, -745), (140, -722), (170, -704), (200, -694), (230, -690), (260, -696), (290, -712)]}   # z, y
C = {k: (lambda z: np.c_[z, PchipInterpolator(*np.array(v, float).T)(z)])(np.linspace(v[0][0], v[-1][0], 80)) for k, v in G.items()}; np.savez(O + "/ghidaj_as.npz", **C)
d = np.load(f, allow_pickle=True); v, t, o, n = d["v"], d["t"], d["o"], [str(q) for q in d["n"]]; T = v[t[np.isin(o, [i for i, q in enumerate(n) if q.startswith(("nava_AS_D", "nava_CORP", "nava_BS_D", "nava_AI_D"))])]]
def cut(ax, c, keep):
    s = T[:, :, ax] - c; k = (s.min(1) < 0) & (s.max(1) > 0); L = []
    for tr, si in zip(T[k], s[k]):
        p = [tr[m] + (tr[(m + 1) % 3] - tr[m]) * si[m] / (si[m] - si[(m + 1) % 3]) for m in range(3) if si[m] * si[(m + 1) % 3] < 0]
        if len(p) == 2: L.append([p[0][keep], p[1][keep]])
    return LineCollection(L, colors="0.35", lw=1.4)
fig, A = plt.subplots(2, 2, figsize=(20, 14))
im = np.array(Image.open(R + "12_Andromedaorthographicback.jpg")); a = A[0, 0]; a.imshow(im[10:180, 280:540], interpolation="bicubic"); a.set_title("SERIAL, din spate: coloana, fund de U larg"); a.axis("off")
im = np.array(Image.open(R + "16_Andromedaorthographicside.jpg")).astype(float); a = A[0, 1]; q = np.clip((im[5:110, 440:640] - 8) * 3.2, 0, 255).astype(np.uint8); a.imshow(q, interpolation="bicubic"); a.set_title("SERIAL, din lateral (luminozitate marita): semnele albastre sunt pe picior"); a.axis("off")
a = A[1, 0]; a.add_collection(cut(1, -450, [0, 2])); a.plot(C["interior"][:, 1], C["interior"][:, 0], "r", lw=3); a.plot(C["exterior"][:, 1], C["exterior"][:, 0], "r", lw=3); a.set_xlim(-10, 330); a.set_ylim(90, 340); a.set_aspect("equal"); a.set_title("din spate (x, z), taietura y -450: gri = nava, rosu = ghidaje propuse"); a.grid(alpha=.3)
a = A[1, 1]; a.add_collection(cut(0, 125, [1, 2])); a.plot(C["fata"][:, 1], C["fata"][:, 0], "r", lw=3); a.plot(C["spate"][:, 1], C["spate"][:, 0], "r", lw=3); a.set_xlim(-200, -820); a.set_ylim(60, 340); a.set_aspect("equal"); a.set_title("din lateral (y, z), taietura x 125: gri = nava, rosu = ghidaje propuse"); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig(O + "/foaie_as.png", dpi=75)
