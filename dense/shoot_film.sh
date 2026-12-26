#!/bin/bash
# A film on four cards:  bash dense/shoot_film.sh NAME [w=1920] [spp=192] [step=1]     -> renders/film_NAME.mp4 at 60 frames a second. step=60 gives one frame of every second, to judge it by
#   CARDS=1 draws it on one card instead of four.  trial=1 draws although solids, motion or order do not belong together: only ever W/try.mp4, never renders/
#   GAS=1 (film cylinder) shows the solved gas. Only once the ways of fuel and gas are open in the frozen solids: flow/check.py must pass, flow/README.md must not say RESULTS_PENDING, and dense/through.py must find no shut mouth in the job. through.py does not see the bore from the top of an injector to its needle: ask the owner of dense/subs/fuel.py first. Without GAS=1 the cylinder is empty
#   JOIN=1 sends nothing: it fetches the jobs sent before and joins them (after an interruption)
# It is drawn from the freeze that the pictures are drawn from (shoot.sh ... solids).
D=$(cd "$(dirname "$0")"; pwd); FILM=$1; [ -n "$FILM" ] || { sed -n 2,3p "$0"; exit 1; }; shift; OPT="$*"; . $D/freeze.sh; HOURS=8; W="$B/film_$FILM"; mkdir -p "$W"
TRY=False; for a in $OPT; do [ $a = trial=1 ] && TRY=True; done; C=${CARDS:-4}; [[ $C =~ ^[1-8]$ ]] || { echo "CARDS=1..8"; exit 1; }
say() { (cd $D/..; python -c "import sys; sys.path.insert(0, 'dense'); import film; F = film.FILMS['$FILM']; print($1)" | tail -1); }
L=$(say "film.Apart(F['list'], '$B/frozen/out', trial=$TRY).length() if 'list' in F else F['n']"); CUT=$(say "'python dense/'+F['cut']+';' if F.get('cut') else ''"); S=1; for a in $OPT; do case $a in step=*) S=${a#step=};; esac; done
[ -n "$L" ] && [[ $L =~ ^[0-9]+$ ]] || { echo "no film: $L"; exit 1; }
bash "$D/fits.sh" "$B/frozen/out" || [ $TRY = True ] || exit 1
MOVE=; [ $TRY = True ] && MOVE='python dense/motion.py --write;'
OPEN=; if [ "$GAS" = 1 ] && [ -z "$JOIN" ]; then
  [ $FILM = cylinder ] && ls $D/../flow/view/film/*.npz > /dev/null 2>&1 && ! grep -q RESULTS_PENDING $D/../flow/README.md && python $D/../flow/check.py > "$W/flow.txt" || { echo "no gas: not solved, not final, or solved for other shapes"; exit 1; }
  OPT="$OPT gas=1"; OPEN="python dense/through.py --jobs 8 --only fuel,cover,valve,block,exhaust,air > open.txt 2>&1 || { tail -30 open.txt; echo a way is shut: no film of a flow; exit 1; };"
fi
[ -n "$JOIN" ] || echo "${GAS:-0}" > "$W/gas"                           # what the caption has to say
rm -f "${W:?}"/*.jpg
[ -n "$JOIN" ] || for ((k=0; k<C; k++)); do
  N=pic-film-$FILM-$k; a=$(( (L/S*k/C)*S )); b=$(( (L/S*(k+1)/C)*S-1 )); freeze; [ "$GAS" = 1 ] && { mkdir -p "$B/$N/flow/view"; cp -r $D/../flow/view/film "$B/$N/flow/view/"; }
  send "$N/shots/*.jpg" "$CHECK && { $OPEN $MOVE $CUT blender -b -P dense/film.py -- $FILM $a $b shots $OPT 2>&1 | grep --line-buffered -v '^Fra:\|^Saved\|^ Time\|^LOADED'; }"
done
for ((k=0; k<C; k++)); do N=pic-film-$FILM-$k; fetch; cp "$B/$N/shots/"*.jpg "$W/"; done
n=$(ls "$W" | grep -c 'jpg$'); [ $n = $((L/S)) ] || { echo "$n frames of $((L/S)) came back: not joined"; exit 1; }
OUT="$W/try.mp4"; [ $S = 1 ] && [ $TRY = False ] && OUT=$D/../renders/film_$FILM.mp4
TEXT=$(cd $D/..; python -c "import sys; sys.path.insert(0, 'dense'); import film; print(film.says('$FILM', '$(cat "$W/gas" 2>/dev/null)' == '1'))"); echo "$TEXT" > "${OUT%.mp4}.txt"
ffmpeg -nostdin -y -framerate $((60/S > 0 ? 60/S : 1)) -pattern_type glob -i "$W/*.jpg" -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -movflags +faststart -metadata comment="$TEXT" "$OUT"
