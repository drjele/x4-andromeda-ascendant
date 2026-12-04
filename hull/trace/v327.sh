#!/bin/bash
# usage: v327.sh   (2026-12-04) v323 + the aft deck section an upside-down U, variant C (EU=1 EP=4, base widths off REFERINTA), then checks, y-sections and coloured views
set -e
T=/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/trace; R=/home/adrian/Documents/Andromeda/2026-10-26-contururi/referinte; O=/home/adrian/Documents/Andromeda/2026-12-04-texturi/etaj_spate; K=/home/adrian/Documents/Andromeda/CONFIRMAT/blend
B="env -u DISPLAY -u WAYLAND_DISPLAY nice -n 19 blender -b"; cd $T; v=${V:-v327_etaj_u}
env KPI=24 ES_H=60 EUH=${EUH:-0} GC0=${GC0:-230} GS=${GS:-.3} TEZ=${TEZ:-0} TE_EXT=${TE_EXT:-0} HEND=${HEND:-372} EU=1 EP=4 EB=${EB:-0} EC=${EC:-0.3} EPU=${EPU:-2.5} EY0=${EY0:-470} ETX="${ETX:-etaj la pupa profil U (C)}" bash v322_lant.sh $v; F=$R/A_scena_${v}_et.blend
[ -n "$DROP" ] && $B $F --python scoate_piese.py -- $F.tmp.blend "$DROP" 2>&1 | grep SCOASE && mv $F.tmp.blend $F
$B $F --python /tmp/claude-1000/s/649520852979/scratchpad/fan.py 2>/dev/null | grep FAN; $B $F --python confirmat_verifica.py -- $K/nava_noua_v270.json 2>&1 | grep 'VERIF ident'
Y=-480,-540,-600,-660,-720,-760 BOX=-320,5,-20,240 $B $F --python sectiuni_zona.py -- $O/sy_${v}.npz > /dev/null 2>&1
PCOL='nava_CORP_etaj:1,.55,.1;nava_AI_S:.2,.55,1;nava_CORP:.3,.8,.35;nava_AI_D:.2,.55,1;nava_AS_S:.7,.3,.9;nava_AS_D:.7,.3,.9' COL=NAVA_COMPLETA XOFF=-4800 RES=900 $B $F --python render_lista.py -- $O/piese_$v $O/v2.txt > /dev/null 2>&1; PCOL="$(grep -o "PCOL=.[^ ]*" v327.sh | head -1 | cut -d"'" -f2)" COL=NAVA_COMPLETA XOFF=-4800 RES=700 $B $F --python render_lista.py -- $O/as_$v $O/v4.txt > /dev/null 2>&1
echo GATA
