# Clean engraved ribs along the ship (2026-12-28, asked by Adrian: clean lines, symmetric, few, along the length, no ovals). Used by nava_material_original.py (NERV=1): add(col, OX) writes
# two vertex attributes on every hull piece, computed on |x| so S = D exactly: nv_d = signed distance (m) to the nearest rib, nv_w = its half width there (0 away from ribs, tapered at both
# ends). The shader cuts the line from them, so its edge does not depend on the 3 m mesh. A rib = a constant angle round the piece's own spine (0 = up, 90 = outboard, 180 = down) or, on the
# wing, a constant share of its span. LINES: piece group -> (coordinate, start, end along the piece in m, half width).
import numpy as np
W0 = 1.15
LINES = {"corp": [(20, 440, 1010, 1), (47, -640, 880, 1), (72, 140, 1040, 1), (104, 330, 1000, 1), (132, -560, 960, 1), (158, -250, 1040, 1)],
         "bj": [(35, -900, 900, 1), (80, -1050, 1180, 1), (125, -700, 1050, 1)], "fata": [(5, 330, 1300, 1), (50, 200, 1330, 1), (120, 420, 1650, 1)],
         "bs": [(35, 180, 1300, 1), (85, 330, 1380, 1)], "ai": [(.22, -520, 60, 1), (.46, -500, 90, 1), (.70, -470, 120, 1)]}
GROUP = lambda n: ("corp" if n in ("CORP", "CORP_etaj") else "bj" if n.startswith("BJ") else "fata" if n.startswith("brat_fata") else "bs" if n.startswith("BS") else "ai" if n.startswith("AI") else None)
S5 = lambda x: (lambda t: t * t * t * (t * (6 * t - 15) + 10))(np.clip(x, 0, 1))
def smooth(a, k):
    g = np.exp(-.5 * (np.arange(-3 * k, 3 * k + 1) / k) ** 2); g /= g.sum(); return np.stack([np.convolve(np.pad(c, 3 * k, mode="reflect", reflect_type="odd"), g, "valid") for c in a.T], 1)
def along(g, P): return P[:, 1] + np.abs(P[:, 0]) if g == "fata" else -P[:, 1] if g == "bs" else P[:, 1]
def spine(g, P):                                                             # centre of the section box every 12 m, smoothed
    s = along(g, P); b = np.arange(s.min() + 8, s.max() - 8, 12.0); C, ok = [], []
    for q in b:
        k = P[np.abs(s - q) < 9]
        if len(k) > 20: C.append((k.min(0) + k.max(0)) / 2); ok.append(q)
    C = np.array(C); ok = np.array(ok)
    if g == "corp": C[:, 0] = 0
    return ok, smooth(C, 6)
def add(objs, OX):
    G = {}
    for o in objs:
        n = o.name[5:].replace("_S", "").replace("_D", ""); g = GROUP(n)
        if not g: continue
        me = o.data; k = len(me.vertices); co = np.empty(k * 3, np.float32); me.vertices.foreach_get("co", co); no = np.empty(k * 3, np.float32); me.vertices.foreach_get("normal", no); M = np.array(o.matrix_world)
        P = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3] - [OX, 0, 0]; N = no.reshape(-1, 3) @ np.linalg.inv(M[:3, :3]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; f = P[:, 0] > 0; P[f, 0] *= -1; N[f, 0] *= -1; G.setdefault(g, []).append((me, P, N))
    for g, L in G.items():
        A = np.vstack([q[1] for q in L])
        if g == "ai": yb = np.arange(-560, 176, 12.0); e = np.array([[np.abs(A[np.abs(A[:, 1] - y) < 9, 0]).min(), np.abs(A[np.abs(A[:, 1] - y) < 9, 0]).max()] for y in yb]); e = smooth(e, 8)
        else:
            sb, C = spine(g, A); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
        for me, P, N in L:
            s = along(g, P)
            if g == "ai":
                a0, a1 = np.interp(P[:, 1], yb, e[:, 0]), np.interp(P[:, 1], yb, e[:, 1]); c = (-P[:, 0] - a0) / (a1 - a0); grad = np.zeros_like(P); grad[:, 0] = -1 / (a1 - a0)
            else:
                c0 = np.stack([np.interp(s, sb, C[:, i]) for i in range(3)], 1); t = np.stack([np.interp(s, sb, T[:, i]) for i in range(3)], 1); t /= np.linalg.norm(t, axis=1)[:, None]
                up = np.array([0, 0, 1.0]) - t * t[:, 2:3]; up /= np.linalg.norm(up, axis=1)[:, None]; ou = np.cross(up, t); ou *= np.where(ou[:, :1] > 0, -1, 1) if g != "fata" else np.where((ou @ [-1, .6, 0])[:, None] < 0, -1, 1); q = P - c0; u, w = (q * up).sum(1), (q * ou).sum(1); r2 = u * u + w * w + 1e-6; c = np.degrees(np.arctan2(w, u)); grad = np.degrees((ou * u[:, None] - up * w[:, None]) / r2[:, None])
            gs = np.linalg.norm(grad - N * (grad * N).sum(1)[:, None], axis=1) + 1e-6; D = np.full(len(P), 1e4); H = np.zeros(len(P)); D2 = np.full(len(P), 1e4)
            for c1, s0, s1, w1 in LINES[g]:
                d = (c - c1) / gs; k = np.abs(d) < np.abs(D); h = W0 * w1 * S5((s - s0) / 150) * S5((s1 - s) / 150) ; D2 = np.where(k, np.abs(D), np.minimum(D2, np.abs(d))); D[k] = d[k]; H[k] = h[k]   # the sign of d kept far from the rib too: a jump to a constant crossed zero and drew ghost lines
            H[np.abs(D) > np.minimum(13, .3 * (np.abs(D) + D2))] = 0                # each rib counts only well inside its half of the gap: between two close ribs the sign flips
            for nm, val in (("nv_d", D), ("nv_w", H)): at = me.attributes.get(nm) or me.attributes.new(nm, "FLOAT", "POINT"); at.data.foreach_set("value", np.clip(val, -40, 40).astype(np.float32))
        print("NERVURI", g, len(LINES[g]))
