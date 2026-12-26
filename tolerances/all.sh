#!/bin/bash
# Fits, chains of sizes, weights, the check of the check, the check, the drawings: everything again from the solids of the moment.   bash tolerances/all.sh
# exit code: 0 all inside, 1 something lies outside its fit (named), 2 it could not measure or draw, 3 the check itself no longer catches planted faults
cd "$(dirname "$0")/.." || exit 2
[ -f ~/shop/env.sh ] && . ~/shop/env.sh
# the solids are built again while this runs: work on a copy of one moment (some 200 MB in the temporary folder, gone at the end)
export FITS_OUT=$(mktemp -d); trap 'rm -rf "$FITS_OUT"' EXIT; cp -p dense/out/*.npz "$FITS_OUT"/ || exit 2
python tolerances/fits.py > /dev/null && python tolerances/stacks.py || exit 2
python tolerances/check.py --test || exit 3
[ -f drawings/draw.py ] && { python drawings/draw.py || exit 2; }
python tolerances/weights.py; w=$?; [ $w = 2 ] && exit 2; python tolerances/weights.py --test || exit 3
python tolerances/check.py; c=$?; [ $c = 0 ] && exit $w; exit $c
