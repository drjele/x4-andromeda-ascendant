# Hull texture, third version (asked 2026-11-29: "like the original, uniform, symmetric about the axis, a circuit pattern you can see"):
# the original's veins as rebuilt without baked light (Codex C0002 corp_albedo_4k / corp_height_periodic), the left half mirrored so the tile
# is left-right symmetric, darkened DK, with the circuit of gen_circuit.py on top at a visible contrast (CT); one height map from both (veins
# sunk a little, traces raised), its OpenGL normal map and roughness. Prints mean colour, block uniformity, mirror error.
# Usage: python textura_v3.py <codex dir> <circuit dir> <out dir>   env DK=0.9 CT=18 NS=2 HB=1.5
import sys, os, numpy as np
from scipy import ndimage
from PIL import Image
Image.MAX_IMAGE_PIXELS = None; CX, CI, OD = sys.argv[1:4]; os.makedirs(OD, exist_ok=True); E = lambda k, d: float(os.environ.get(k, d)); DK, CT, NS = E("DK", .9), E("CT", 18), E("NS", 2)
sym = lambda a: np.concatenate([a[:, : a.shape[1] // 2], a[:, : a.shape[1] // 2][:, ::-1]], 1)
alb = sym(np.asarray(Image.open(f"{CX}/corp_albedo_4k.png").convert("RGB"), float)); vh = np.asarray(Image.fromarray(np.load(f"{CX}/corp_height_periodic.npy").astype(np.float32)).resize((4096, 4096), Image.BILINEAR), float); vh = sym((vh - vh.mean()) / (vh.std() + 1e-9))
ch = np.asarray(Image.open(f"{CI}/circuit_height_4096.png"), float) / 65535; tr = np.clip((ch - .5) / .11, 0, 1)                 # 0 ground .. 1 trace / pad
out = alb * DK + CT * tr[..., None] * np.array([1, 1, 1.04])
h = .5 + .035 * tr - .012 * np.clip(vh, 0, None); h = ndimage.gaussian_filter(h, E("HB", 1.5), mode="wrap")      # no pixel grain in the relief
gy, gx = np.gradient(h); nrm = np.dstack([-gx * NS * 255, gy * NS * 255, np.ones_like(h)]); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
rough = .55 - .12 * tr
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f"{OD}/corp_v3_albedo.png"); Image.fromarray((np.clip(h, 0, 1) * 65535).astype(np.uint16)).save(f"{OD}/corp_v3_height.png")
Image.fromarray(((nrm * .5 + .5) * 255).astype(np.uint8)).save(f"{OD}/corp_v3_normal.png"); Image.fromarray((rough * 255).astype(np.uint8)).save(f"{OD}/corp_v3_roughness.png")
N = out.shape[0]; B = out.mean(2).reshape(N // 256, 256, N // 256, 256).mean((1, 3))
print("V3 medie", out.reshape(-1, 3).mean(0).round(1), "| blocuri 256: abatere max", round(float(np.abs(B - B.mean()).max()), 2), "| oglinda max", float(np.abs(out - out[:, ::-1]).max()), "| trasee", round(float((tr > .5).mean()), 3))
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).crop((0, 0, 1024, 1024)).save(f"{OD}/preview_crop.png"); Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).resize((1024, 1024)).save(f"{OD}/preview_tile.png")
