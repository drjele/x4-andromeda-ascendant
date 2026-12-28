#!/bin/bash
# usage: [SERIAL=1: one Blender at a time] verif_versiune.sh <out dir> <version> <scene.blend> <old=npz>...   (2026-12-28) one new ship version checked in parallel (~1 min): renders of <out>/vederi.txt
# to <out>/r/<version>, mesh export to <out>/npz_<version>, crease zones, block audit (free / non-manifold edges), then distances against the references and the old versions
O=$1; V=$2; S=$3; shift 3; A=/home/adrian/Documents/Andromeda; cd "$(dirname "$0")" || exit 1; mkdir -p $O/r/$V $O/npz_$V
B="env -u DISPLAY -u WAYLAND_DISPLAY nice -n 10 blender -b"; P=/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/nt_venv/bin/python
COL=NAVA_COMPLETA XOFF=-4800 RES=800 CAV=0 OUTLINE=0 $B $S --python render_lista.py -- $O/r/$V $O/vederi.txt > $O/r_$V.log 2>&1 & [ -n "$SERIAL" ] && wait
$B $S --python cute_zone.py -- $O/cute_$V.json > $O/cute_$V.log 2>&1 & [ -n "$SERIAL" ] && wait
$B $S --python audit_nava.py -- NAVA_COMPLETA $O/audit_$V.json 100 > $O/audit_$V.log 2>&1 & [ -n "$SERIAL" ] && wait
( $B $S --python corelare_export.py -- $O/npz_$V NAVA_COMPLETA=-4800 > $O/exp_$V.log 2>&1
  $P masura_versiuni.py $A/2026-11-25-corelare/date/REFERINTA.npz $A/2026-11-25-corelare/date/moreno_v17_al.npz "$@" $V=$O/npz_$V/NAVA_COMPLETA.npz > $O/masura_$V.txt 2>&1 ) &
wait; cat $O/masura_$V.txt; grep ZONE $O/cute_$V.log; tail -n 25 $O/audit_$V.log | cut -c1-200
