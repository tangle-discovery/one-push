#!/usr/bin/env bash
# bash flow/run.sh [shapes|lid|t50|engine|view|check]: would rebuild everything the flow is meant to deliver, or one stage of it. Not all of it was ever run: see "How far it got" in README.md. Hours to days on tens of processors.
# Runs go on from where they stand when asked again. On a big machine set FARM_CPUS to its processors; without it one process works.
set -eo pipefail; if [ -f ~/shop/env.sh ]; then . ~/shop/env.sh; fi; cd "$(dirname "$0")"; w=${1:-all}; is(){ [ $w = all ] || [ $w = $1 ]; }; say(){ echo "== $(date +%H:%M) $*"; }
if is shapes; then say "shapes from dense/out and boundary pressures from the cycle model, one minute"; python3 geometry.py > /dev/null; node boundary.mjs; python3 validation/geometry_t50.py > /dev/null; python3 validation/digitise.py > /dev/null; python3 validation/fit_opening.py > /dev/null; bash lib/build.sh; fi
if is lid; then say "friction the same in three orientations, two minutes"; python3 validation/lid.py; fi
if is t50; then for m in rough coarse medium; do say "experiment, $m mesh"; bash farm/run.sh t50 v-$m $m 600 --co 5; done; fi
if is engine; then
 say "engine, rough mesh, two turns: the second shows how much the guessed start matters"; bash farm/run.sh engine e-rough rough 1500 --co 6 --turns 2
 for m in coarse; do say "engine, $m mesh, one turn from the same start"; bash farm/run.sh engine e-$m $m 3000 --co 6; done
fi
if is view; then say "files for the page, pictures, volumes for the film, ten minutes"; python3 reduce.py runs/e-coarse --name e-coarse --view > /dev/null; python3 plots.py; for m in rough coarse; do python3 breathing.py runs/e-$m $m > /dev/null; done; python3 film.py runs/e-coarse view/film; fi
if is check; then say "checks, seconds"; python3 check.py; fi
