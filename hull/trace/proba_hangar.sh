#!/bin/bash
# usage: proba_hangar.sh <out dir> <new lift.npz>   (2026-12-28) six variants of the hangar corner in parallel (~25 s) and their sheet; the recipe is that of v348_ai.sh
A=/home/adrian/Documents/Andromeda; O=$1; NEW=$2; OLD=$A/2026-12-11-pilot-ai/proba/nava_AI_v348_lift.npz; D=$A/2026-11-25-corelare/date_v348_c0; P=/home/adrian/projects/drjele/x4-andromeda-ascendant/.temp/nt_venv/bin/python
cd "$(dirname "$0")" || exit 1
export KPI=24 ES_H=60 HARD=1 HMIN=6 REC_DEP=0 TEZ=0 TE_EXT=0 EU=1 EP=4 ASAI=40 ABJ2=1 ASC=40 G_LW=.05 GAI=1 AIC2=1 KAIR=80 HVS=0.8 HVA=0 KEY0=400 KEC=10 PIE=1 ASB=40 ASK=60 EUS=1 ECR=50 PIF=35 PIL=120 ESE=.15 EB=1 EC=0.5 EPU=5 EUH=15 ES_A=.08 ES_Z0=118 EY0=440 HEND=150 GC0=320 GS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
r() { t=$1; shift; env "$@" nice -n 10 $P proba_hangar.py $D $O/proba_$t.npz > $O/proba_$t.log 2>&1 || tail -2 $O/proba_$t.log; }
r fara_lift & r v348 LIFT=$OLD & r cubic LIFT=$OLD LIFTC=1 & r nou LIFT=$NEW LIFTC=1 & r nou_nolip LIFT=$NEW LIFTC=1 NOLIP=1 & r v348_nolip LIFT=$OLD NOLIP=1 & wait
grep -h REZ $O/proba_*.log; $P proba_hangar_foaie.py $O/foaie_probe.png $O/proba_{fara_lift,v348,cubic,nou,nou_nolip,v348_nolip}.npz
