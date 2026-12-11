# usage: python curatenie_inventar.py [root] [manifest]   (2026-12-11) classify Documents/Andromeda into PASTRAT / MUTAT with a reason; writes the manifest only, moves nothing
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "/home/adrian/Documents/Andromeda"
OUT = sys.argv[2] if len(sys.argv) > 2 else f"{ROOT}/_DE_STERS/MANIFEST.tsv"
REF = "2026-10-26-contururi/referinte"
KEEP_TREES = (
    "CONFIRMAT", "references", "externe", "Andromeda_Clean_LowPoly", "textures-gen", "2026-12-11-cercetare",
    "2026-10-24-trace", "2026-10-25-tableta-v14", "2026-10-29-imbinari/piese", "2026-11-25-evaluare", "2026-12-04-runda",
    "2026-11-25-corelare/date", "2026-11-25-corelare/date_v2", "2026-11-25-corelare/date_v3", "2026-11-25-corelare/date_v4",
    "2026-11-25-corelare/date_v335_neted_c0", "2026-11-25-corelare/date_v344_ai_ghidaje_c0", "2026-11-25-corelare/date_v345_netezire_c0",
    "2026-11-25-corelare/date_v347_baza_c0",
    "2026-11-29-finisaje/h_interior", "2026-11-29-finisaje/decor", "2026-11-29-finisaje/fable",
    "2026-12-03-texturi/v4_harti", "2026-12-03-texturi/x4", "2026-12-03-texturi/ref", "2026-12-03-texturi/cmp/ref",
    "2026-12-04-texturi/v6_copac", "2026-12-04-texturi/v8_copac_romb", "2026-12-04-texturi/v9_copac_gx", "2026-12-04-texturi/albastre_v2",
    f"{REF}/punct_undo_2026-11-04_v270", f"{REF}/punct_undo_2026-11-25_V1", f"{REF}/punct_undo_2026-11-25_v301",
    f"{REF}/punct_undo_2026-12-04_v335_corp", f"{REF}/punct_undo_2026-12-04_v344", f"{REF}/punct_undo_2026-12-04_v345",
    f"{REF}/punct_undo_2026-12-04_v345_baza", f"{REF}/punct_undo_2026-12-04_v347_baza",
)
KEEP_REF_FILES = {
    "A_scena_v270_lame_muchie.blend", "A_scena_v293_nava_neteda_4.blend", "A_scena_v296_nava_completa.blend", "A_scena_v301_nava.blend",
    "A_scena_v335_neted_et.blend", "A_scena_v344_ai_ghidaje_et.blend", "A_scena_v345_netezire_et.blend", "A_scena_v347_baza_et.blend",
    "A_original_asamblat.blend",
}
DATA = {".md", ".txt", ".json", ".npz", ".npy", ".py", ".sh", ".csv", ".tsv", ".xml", ".obj", ".zip"}
KEPT_TAG = re.compile(r"(^|[^0-9a-z])(v270|v296|v301|v335|v344|v345|v347)([^0-9]|$)")


def under(rel, tree):
    return rel == tree or rel.startswith(tree + "/")


def classify(rel):
    if under(rel, "_DE_STERS"):
        return None
    for t in KEEP_TREES:
        if under(rel, t):
            return "PASTRAT", f"arbore pastrat {t}"
    name = os.path.basename(rel)
    if under(rel, REF):
        if "/" in rel[len(REF) + 1:]:
            return "MUTAT", "punct de undo intermediar"
        if name in KEEP_REF_FILES:
            return "PASTRAT", "scena versiunii pastrate / dependenta lantului v347"
        if name.lower().endswith((".md",)):
            return "PASTRAT", "text"
        return "MUTAT", "scena intermediara"
    if under(rel, "2026-10-26-contururi"):
        return "PASTRAT", "contururi / desene / zone"
    if re.match(r"2026-11-25-corelare/date_v3\d\d", rel):
        return "MUTAT", "date intermediare ale lantului"
    ext = os.path.splitext(name)[1].lower()
    if ext in DATA:
        return "PASTRAT", "date / text"
    if KEPT_TAG.search(name):
        return "PASTRAT", "foaie a unei versiuni pastrate"
    return "MUTAT", "randare / scena intermediara"


rows = []
for dp, dns, fns in os.walk(ROOT):
    for fn in fns:
        p = os.path.join(dp, fn); rel = os.path.relpath(p, ROOT); c = classify(rel)
        if c:
            rows.append((rel, os.path.getsize(p), *c))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    f.write("stare\tmarime\tcale\tmotiv\n")
    for rel, sz, st, why in sorted(rows):
        f.write(f"{st}\t{sz}\t{rel}\t{why}\n")
tot = {}
for rel, sz, st, why in rows:
    top = rel.split("/")[0] if not under(rel, REF) else REF + ("/punct_undo" if "/" in rel[len(REF) + 1:] else "")
    a = tot.setdefault(top, {"PASTRAT": [0, 0], "MUTAT": [0, 0]}); a[st][0] += 1; a[st][1] += sz
for k in sorted(tot):
    a = tot[k]; print(f"{k:45s} pastrat {a['PASTRAT'][0]:6d} {a['PASTRAT'][1] / 1e9:8.2f} GB   mutat {a['MUTAT'][0]:6d} {a['MUTAT'][1] / 1e9:8.2f} GB")
P = sum(r[1] for r in rows if r[2] == "PASTRAT"); M = sum(r[1] for r in rows if r[2] == "MUTAT")
print(f"TOTAL pastrat {P / 1e9:.2f} GB, mutat {M / 1e9:.2f} GB, manifest {OUT}")
