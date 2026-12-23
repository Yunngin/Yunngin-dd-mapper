#!/bin/bash
# Makes work/: links to the packs, the asset catalog and empty caches. Slow the first time (reads every pack).
set -e
cd "$(dirname "$0")"
W="${DD_WORK:-$PWD/work}"; BIN="${DD_BIN:-$HOME}"
PACKS="${DD_PACKS:-$HOME/mnt/Dungeondraft Assets/_Built Packs}"; INSTALL="${DD_INSTALL:-$HOME/mnt/Program Files--Dungeondraft}"
mkdir -p "$W"/{all,libs/empty,plans,sz,out,out2}
for f in "$PACKS"/*.dungeondraft_pack; do ln -sfn "$f" "$W/all/$(basename "$f")"; done
"$BIN/dd-mapper" catalog --limit 1000000 --library "$PACKS" --packs "$INSTALL" --output "$W/out" > "$W/cat.new"
mv "$W/cat.new" "$W/cat.txt"
echo "$(ls "$W/all" | wc -l) packs, $(wc -l < "$W/cat.txt") assets"
