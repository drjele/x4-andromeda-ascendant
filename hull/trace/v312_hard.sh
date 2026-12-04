#!/bin/bash
# usage: HARD=0.15 STERN=-560 v312_hard.sh <tag>   (night 2026-12-03) hard-surface stern + hangars on the v301 chain, then material v4, renders
set -e
TAG=${1:-v312_hard}; T=/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/trace; R=/home/adrian/Documents/Andromeda/2026-10-26-contururi/referinte
D=/home/adrian/Documents/Andromeda/2026-11-25-corelare/date_$TAG; O=/home/adrian/Documents/Andromeda/2026-12-03-texturi; PY=/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/nt_venv/bin/python
B="env -u DISPLAY -u WAYLAND_DISPLAY nice -n 19 blender -b"; mkdir -p $D; cp -n /home/adrian/Documents/Andromeda/2026-11-25-corelare/date_v3/ASAMBLAT_NOU.npz $D/
cd $T; nice -n 19 $PY nava_neteda8.py $D > $O/$TAG.log 2>&1; nice -n 19 $PY nava_solide.py $D >> $O/$TAG.log 2>&1
S1=$O/$TAG.c1.blend; S2=$O/$TAG.c2.blend; OUT=$R/A_scena_${TAG}.blend; rm -f $S1 $S2
$B $R/A_scena_v293_nava_neteda_4.blend --python nava_completa.py -- $D/solide.npz /home/adrian/Documents/Andromeda/2026-10-29-imbinari/piese/brat_fata_curat_v1.npz -4800 $S1 REFERINTA ASAMBLAT_NOU >> $O/$TAG.log 2>&1
$B $S1 --python nava_texturi_ref.py -- $S2 >> $O/$TAG.log 2>&1
TILE=512 MET=0.6 RS=0.6 BUMP=0.3 $B $S2 --python nava_textura_circuit.py -- $O/v4_harti $OUT >> $O/$TAG.log 2>&1
COL=NAVA_COMPLETA XOFF=-4800 RES=900 $B $OUT --python render_eevee.py -- $O/eevee_$TAG $O/v_eevee_cmp.txt >> $O/$TAG.log 2>&1
COL=NAVA_COMPLETA XOFF=-4800 KEEPCOL=1 RES=900 $B $OUT --python render_lista.py -- $O/cmp/$TAG $O/cmp/v.txt >> $O/$TAG.log 2>&1
rm -f $S1 $S2; echo "GATA $OUT"
