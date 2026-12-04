# usage: python ghidaj_deschidere.py <out_dir>   env RB=95 (half width of the aft U) YB=-192 (its bottom) RC=28 (lip corner radius) YC=-88 (lip corner y)
# Guide for the hangar's bottom opening (12-04, Adrian: guides first): seen from below, the opening's aft end a clean U - the body-side edge
# straight down |x| = 215, one arc round the aft end, up the outer side and a rounded corner into the lower lip (the leading edge of the
# lower wing, a straight diagonal to (292, -22)). Built from lines and circle arcs joined tangentially, so curvature is piecewise constant.
# Writes ghidaj_deschidere.npz (S half, ship coords at z 0) and a plan sheet over the current outline (contur_deschidere.npy if present).
import sys, os, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
OD = sys.argv[1]; E = lambda k, d: float(os.environ.get(k, d)); RB, YB, RC = E("RB", 95), E("YB", -192), E("RC", 28)
x0 = 215.0; cx, cy = x0 + RB, YB + RB                                         # aft U: left line, a half circle of radius RB, right line up
P = [np.c_[np.full(30, x0), np.linspace(60, cy, 30)]]
t = np.linspace(np.pi, 2 * np.pi, 90); P.append(np.c_[cx + RB * np.cos(t), cy + RB * np.sin(t)])
L1, L2 = np.array([x0 + 2 * RB, cy]), np.array([292.0, -22.0]); top = np.array([x0 + 2 * RB, max(E("YC", -88), cy + 12)])
d = L2 - top; d /= np.linalg.norm(d); u = np.array([0, 1.0]); ang = np.arccos(np.clip(u @ d, -1, 1)); k = RC / np.tan((np.pi - ang) / 2)   # fillet between the up line and the lip
a1, a2 = top - u * k, top + d * k; P.append(np.c_[np.full(20, L1[0]), np.linspace(L1[1], a1[1], 20)])
nrm = np.array([-1.0, 0]); c = a1 + nrm * RC; s0, s1 = np.arctan2(*(a1 - c)[::-1]), np.arctan2(*(a2 - c)[::-1]); s1 = s1 + 2 * np.pi * (s1 < s0 - np.pi) - 2 * np.pi * (s1 > s0 + np.pi)
ts = np.linspace(s0, s1, 30); P.append(np.c_[c[0] + RC * np.cos(ts), c[1] + RC * np.sin(ts)]); P.append(np.c_[np.linspace(a2[0], L2[0], 30), np.linspace(a2[1], L2[1], 30)])
G = np.vstack(P); np.savez(f"{OD}/ghidaj_deschidere.npz", deschidere=np.c_[-G[:, 0], G[:, 1], np.zeros(len(G))])
plt.figure(figsize=(6, 8)); f = f"{OD}/contur_deschidere.npy"
if os.path.exists(f): C = np.load(f); plt.plot(C[:, 0], C[:, 1], "r", lw=1, label="v345")
plt.plot(G[:, 0], G[:, 1], "b", lw=2.5, label="ghidaj"); plt.gca().set_aspect("equal"); plt.grid(lw=.3); plt.legend(); plt.xlabel("|x|"); plt.ylabel("y")
plt.title("deschiderea de dedesubt a hangarului, privit de jos"); plt.savefig(f"{OD}/ghidaj_deschidere.png", dpi=90); print("GHIDAJ", len(G), "colt buza la", top, "raza", RC)
