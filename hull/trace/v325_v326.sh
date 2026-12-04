#!/bin/bash
# usage: v325_v326.sh   (2026-12-04) the two aft variants Adrian asked for side by side: v325 = rounder deck aft + AI root trailing edge
# aft (options 1 + 2), v326 = the same + the hangar's aft end filled (option 3); then checks and the coloured joint views of both
set -e
T=/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/trace; R=/home/adrian/Documents/Andromeda/2026-10-26-contururi/referinte; O=/home/adrian/Documents/Andromeda/2026-12-04-texturi/etaj_spate; K=/home/adrian/Documents/Andromeda/CONFIRMAT/blend
B="env -u DISPLAY -u WAYLAND_DISPLAY nice -n 19 blender -b"; cd $T
env KPI=24 ES_H=60 EAFT=1 TE_EXT=120 ETX="optiunile 1+2: etaj rotund, bord AI prelungit" bash v322_lant.sh v325_opt12
env KPI=24 ES_H=60 EAFT=1 TE_EXT=120 HEND=300 ETX="optiunile 1+2+3: si capat hangar umplut" bash v322_lant.sh v326_opt123
for v in v325_opt12 v326_opt123; do F=$R/A_scena_${v}_et.blend
  $B $F --python /tmp/claude-1000/s/649520852979/scratchpad/fan.py 2>/dev/null | grep FAN; $B $F --python confirmat_verifica.py -- $K/nava_noua_v270.json 2>&1 | grep 'VERIF ident'
  PCOL='nava_CORP_etaj:1,.55,.1;nava_AI_S:.2,.55,1;nava_CORP:.3,.8,.35;nava_AI_D:.2,.55,1' COL=NAVA_COMPLETA XOFF=-4800 RES=900 $B $F --python render_lista.py -- $O/piese_$v $O/v2.txt > /dev/null 2>&1
  ONLY=nava_AI_S,nava_CORP_etaj,nava_CORP PCOL='nava_CORP_etaj:1,.55,.1;nava_AI_S:.2,.55,1;nava_CORP:.3,.8,.35' COL=NAVA_COMPLETA XOFF=-4800 RES=800 $B $F --python render_lista.py -- $O/ai_$v $O/v3.txt > /dev/null 2>&1
done; echo GATA
