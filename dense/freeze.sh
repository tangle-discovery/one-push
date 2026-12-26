# read by shoot.sh and shoot_film.sh, which set D (this folder) and N (name of the job).
# freeze [solids]: lays the frozen solids and the scripts of this moment into the folder $B/$N that travels with the job; `solids` first takes a new freeze of dense/out and drops the solids that earlier jobs still hold here, so that there is only ever one copy
# send GET COMMAND: does COMMAND in that folder, on the farm if there is one (command `farm`), else on this computer
[ -f ~/shop/env.sh ] && . ~/shop/env.sh
B=${PICTURES:-$D/out_cut/pictures}; mkdir -p "$B/frozen/out"
freeze() {
  [[ "$N" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ && "$N" != frozen ]] || { echo "a job needs a plain name, not '$N'"; exit 1; }
  if [ "$1" = solids ] || [ ! -f "$B/frozen/out/commit" ]; then rm -rf "${B:?}"/*/dense/out; cp --remove-destination $D/out/*.npz $D/out/*_lights.json "$B/frozen/out/" || exit 1; (cd $D/..; git rev-parse --short HEAD; git status --short dense/subs dense/layout.py dense/kit.py | sed 's/^/changed since: /') > "$B/frozen/out/commit"; fi
  local J="${B:?}/${N:?}"; rm -rf "${B:?}/${N:?}"; mkdir -p "$J"/{shots,params,dense/out_cut,dense/order}; cp -al "$B/frozen/out" "$J/dense/out"; cp $D/*.py $D/motion.json "$J/dense/"; cp $D/../params/*.json "$J/params/"; cp $D/order/order.json $D/order/unit.json "$J/dense/order/"
  (cd "$J/dense/out" && sha256sum *.npz > ../../solids.sha); CHECK="(cd dense/out && sha256sum --quiet -c ../../solids.sha)"
}
send() {
  local X="rm -rf dense/out dense/out_cut flow"; case "$1" in *shots/\*) ;; *) X="$X; rm -f shots/*.exr";; esac
  local C="cd $N || exit 1; trap '$X' EXIT; $2"                       # large files go at the end, also when the job stops early; what is fetched stays
  if command -v farm > /dev/null; then (cd "$B" && farm run $N --gpus ${G:-1} --cpus $((8*${G:-1})) --hours ${HOURS:-1} --send $N --get "$1" -- "$C"); else (cd "$B" && bash -c "$C"); echo "results: $B/$N/shots"; fi
}
fetch() { if command -v farm > /dev/null; then farm wait $N | tail -2; cp ${FARM_DONE:-~/lane/farm/done}/$N/$N/shots/* "$B/$N/shots/"; fi; }
