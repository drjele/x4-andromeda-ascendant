#!/bin/bash
# usage: KPI=24 v322_lant.sh <tag>   (2026-12-04) the whole current ship from the builder: v316_lant (rounded stern, plate grid), the blue strips
# of albastre_v2, then the circuit tree (rhombic arrows, CPU on the deck) over the grid; renders the PI | BJ joint views
set -e
TAG=${1:-v322}; T=/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/trace; R=/home/adrian/Documents/Andromeda/2026-10-26-contururi/referinte; X=/home/adrian/Documents/Andromeda/2026-12-04-texturi
B="env -u DISPLAY -u WAYLAND_DISPLAY nice -n 19 blender -b"; cd $T
HARD=1 HMIN=6 REC_DEP=0 TEX=$X/v6_copac/grila bash v316_lant.sh ${TAG}_c0
$B $R/A_scena_${TAG}_c0.blend --python decor_place.py -- $X/${TAG}_c1.blend $X/albastre_v2/relief/*_relief.npz > $X/$TAG.log 2>&1
TILE=512 MET=${MET:-0.65} VAL=${VAL:-0} RS=0.7 BUMP=0.3 CIRC=${CIRC:-$X/v8_copac_romb/circuit_copac_8192.png} CT=0.3 CC=0,-380,100 CS=3600 $B $X/${TAG}_c1.blend --python nava_textura_circuit.py -- $X/v6_copac/grila $R/A_scena_${TAG}.blend >> $X/$TAG.log 2>&1
$B $R/A_scena_${TAG}.blend --python eticheta_versiune.py -- $R/A_scena_${TAG}_et.blend ${TAG%%_*} "$ETX" >> $X/$TAG.log 2>&1
rm -f $X/${TAG}_c1.blend $R/A_scena_${TAG}_c0.blend
COL=NAVA_COMPLETA XOFF=-4800 RES=900 $B $R/A_scena_${TAG}.blend --python render_eevee.py -- $X/eevee_$TAG $X/v_pi_bj.txt >> $X/$TAG.log 2>&1
echo "GATA $R/A_scena_${TAG}.blend"
