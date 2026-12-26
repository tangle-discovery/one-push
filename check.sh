#!/bin/sh
# Recompute the headline numbers and fail if one has moved. Under a minute on a quiet laptop, a few minutes on a busy one.
# ./check.sh          physics, evidence files and page
cd "$(dirname "$0")" || exit 1
T=$(mktemp -d) || exit 1; trap 'rm -rf "$T"' EXIT
run() { n=$1; shift; ( "$@" > "$T/$n.log" 2>&1; echo $? > "$T/$n.rc" ) & }
run cycle    node analysis/cycle/check.mjs
run alone    node analysis/cycle/defaults.mjs
run dynamics node analysis/check_dynamics.mjs
run edge     node analysis/edge/check.mjs
run edge2    node analysis/edge2/check.mjs
run edge3    node analysis/edge3/check.mjs
run quotes   python3 sources/check_rows.py
run page     node page/app/check.mjs
wait; bad=0
for f in "$T"/*.rc; do n=$(basename "$f" .rc); if [ "$(cat "$f")" = 0 ]; then echo "ok    $n"; else echo "FAIL  $n"; bad=1; tail -20 "$T/$n.log" | sed 's/^/      /'; fi; done
exit $bad
