#!/bin/bash
# usage: BOX=x0,y0,z0,x1,y1,z1 proba_zone.sh <out.npz> [VAR=val ...]   (2026-12-28, v351) one box probe (proba_hangar.py) of the v350b recipe plus the given variables; F=f_pi another surface function
A=/home/adrian/Documents/Andromeda; O=$1; shift; cd "$(dirname "$0")" || exit 1; eval "$(grep '^export KPI' proba_hangar.sh)"
export LIFT=$A/2026-12-28-v349/lift_v349c.npz LIFTC=1 EUH=-6 ES_Z0=104 ES_H=75 EAX=1 EAXW=4 EALW=1; env "$@" nice -n 10 ../nt_venv/bin/python proba_hangar.py $A/2026-11-25-corelare/date_v348_c0 $O 2>&1 | grep -E 'REZ|LOOPR|Error|line' ; true
