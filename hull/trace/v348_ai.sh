#!/bin/bash
# usage: bash v348_ai.sh [tag]   (2026-12-11) v347 rebuilt from its recipe (NOTE.md of punct_undo_2026-12-04_v347_baza) with only the hangar end moved:
# Adrian 12-11 "the closed cavity behind the U goes away": HEND=150 (the blend radius carries the end ~44 m aft, so it closes at the U aft edge, y -190) and HVA=0 (the sideways-V end no longer reaching aft of it);
# LIFT=<grid npz> (pilot_ai_deformare.py *_lift.npz) raises the AI underside in the generator itself (Adrian 12-11, smooth by construction).
# then the 53/53 check of the confirmed pieces. Scene: referinte/A_scena_<tag>_et.blend
set -e
T=/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/trace; R=/home/adrian/Documents/Andromeda/2026-10-26-contururi/referinte; K=/home/adrian/Documents/Andromeda/CONFIRMAT/blend
B="env -u DISPLAY -u WAYLAND_DISPLAY nice -n 19 blender -b"; cd $T; v=${1:-v348_cav}
export ASAI=40 ABJ2=1 ASC=40 G_LW=.05 GAI=1 AIC2=1 KAIR=${KAIR:-80} HVS=0.8 HVA=${HVA:-0} KEY0=400 KEC=10 PIE=1 ASB=40 ASK=60 MET=0.4 VAL=1.3 CIRC=$R/punct_undo_2026-12-04_v347_baza/harti/v9_copac_gx/circuit_copac_8192.png EUS=1 ECR=50 PIF=${PIF:-35} PIL=120 ESE=.15 EB=1 EC=0.5 EPU=${EPU:-5} EUH=${EUH:-15} ES_A=.08 ES_Z0=${ES_Z0:-118} EY0=440 HEND=${HEND:-150} GC0=320 GS=1
env KPI=24 ES_H=${ES_H:-60} EUH=$EUH GC0=$GC0 GS=$GS TEZ=0 TE_EXT=0 HEND=$HEND EU=1 EP=4 EB=$EB EC=$EC EPU=$EPU EY0=$EY0 ETX="${ETX:-v348 hangar pana la U}" bash v322_lant.sh $v; F=$R/A_scena_${v}_et.blend
$B $F --python scoate_piese.py -- $F.tmp.blend "nava_dec_,nava_decor_R060_" 2>&1 | grep SCOASE && mv $F.tmp.blend $F
$B $F --python confirmat_verifica.py -- $K/nava_noua_v270.json 2>&1 | grep 'VERIF ident'
