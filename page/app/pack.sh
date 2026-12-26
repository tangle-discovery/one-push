#!/bin/bash
# One command: dense/out and dense/order/order.json -> page/app/out/places.bin, shapes.bin and facts.json -> page/index.html.   bash page/app/pack.sh
# SOLIDS: another folder of solids, as seen from dense/. Needs python3 with numpy and numba, node 20, and the solids (bash make.sh). RAW, PACK, OUT: other places for the files between and for the page; MB: how large the shapes may become.
# New opening pictures, after the machine has changed: node page/test/poster.mjs page/index.html, then this again (minutes without a graphics card).
[ -f ~/shop/env.sh ] && . ~/shop/env.sh; H=$(cd "$(dirname "$0")"; pwd); [ -z "$SLOT_HELD" ] && exec bash $H/../../dense/build.sh --run bash $H/pack.sh "$@"
R=${RAW:-$H/out/raw}; W=$H/out/new; O=${PACK:-$H/out}; mkdir -p $R $W $O; [ -d $H/../node_modules/esbuild ] || (cd $H/.. && npm install --no-audit --no-fund) || exit 1
# one state of the solids for the whole build, though others go on building: second names of the same files (kit.py puts a new file in place of the old one), so it takes no room
[ -n "$SOLIDS" ] || { S=$H/out/solids; mkdir -p $S; ln -f $H/../../dense/out/*.npz $S/ && export SOLIDS=../page/app/out/solids; } || exit 1
python3 $H/pack.py $R "$@" && python3 $H/facts.py $W/facts.json && node $H/pack.mjs $R $W ${MB:-4.3} && cp $W/places.bin $W/shapes.bin $W/facts.json $O/ && node $H/../test/data.mjs $O --gate && python3 $H/sight.py $O/asks.json $O/sight.json && PACK=$O node $H/build.mjs ${OUT:-$H/../index.html}
