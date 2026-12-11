#!/bin/bash
# usage: curatenie_muta.sh [root]   (2026-12-11) move every MUTAT row of <root>/_DE_STERS/MANIFEST.tsv under <root>/_DE_STERS/ keeping its tree, then drop the empty folders left behind
set -euo pipefail
ROOT=${1:-/home/adrian/Documents/Andromeda}; M=$ROOT/_DE_STERS/MANIFEST.tsv; n=0
while IFS=$'\t' read -r st sz rel why; do
    [ "$st" = MUTAT ] || continue
    [ -e "$ROOT/$rel" ] || { echo "LIPSA $rel"; continue; }
    mkdir -p "$ROOT/_DE_STERS/$(dirname "$rel")"; mv -n "$ROOT/$rel" "$ROOT/_DE_STERS/$rel"; n=$((n+1))
done < "$M"
find "$ROOT" -mindepth 1 -depth -type d -empty -not -path "$ROOT/_DE_STERS*" -print -delete | wc -l | xargs echo "foldere goale sterse:"
echo "MUTATE $n"
