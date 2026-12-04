#!/bin/bash
# usage: n5_albastre.sh <base scene> <out tag> <ref:host> ...   (night 2026-12-03) the slate-blue reference strips as decorations in relief
# (decor_dump -> decor_relief -> decor_place) on one component, then EEVEE + Workbench views next to REFERINTA
set -e   # decor_relief on long strips peaks ~20 GB RSS: run under heavy-run --mem 22000
BASE=$1; TAG=$2; shift 2; T=/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/trace; R=/home/adrian/Documents/Andromeda/2026-10-26-contururi/referinte
O=/home/adrian/Documents/Andromeda/2026-12-03-texturi/$TAG; PY=/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/nt_venv/bin/python; B="env -u DISPLAY -u WAYLAND_DISPLAY nice -n 19 blender -b"
mkdir -p $O/dump $O/relief; cd $T
$B $BASE --python decor_dump.py -- $O/dump "$@" > $O/log.txt 2>&1
for f in $O/dump/*.npz; do nice -n 19 $PY decor_relief.py $f $O/relief/$(basename $f .npz)_relief.npz >> $O/log.txt 2>&1; done
OUT=$R/A_scena_${TAG}.blend; $B $BASE --python decor_place.py -- $OUT $O/relief/*_relief.npz >> $O/log.txt 2>&1
cat > $O/v.txt <<'E'
bj_jos -560,0,-250 1400 jos 100
bj_lat -560,0,-250 1400 lat 100
bj_ojos -560,0,-250 900 ojos 100
E
COL=NAVA_COMPLETA XOFF=-4800 RES=900 $B $OUT --python render_eevee.py -- $O/eevee $O/v.txt >> $O/log.txt 2>&1
COL=NAVA_COMPLETA XOFF=-4800 KEEPCOL=1 RES=900 $B $OUT --python render_lista.py -- $O/wb $O/v.txt >> $O/log.txt 2>&1
COL=REFERINTA XOFF=0 KEEPCOL=1 RES=900 $B $OUT --python render_lista.py -- $O/ref $O/v.txt >> $O/log.txt 2>&1
echo "GATA $OUT"
