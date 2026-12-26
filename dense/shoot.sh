#!/bin/bash
# Pictures:  bash dense/shoot.sh NAME JOBS.json [GPUS] [solids]      on the farm if there is one, else here; results in dense/out_cut/pictures/NAME/shots (or $PICTURES/NAME/shots)
# solids: take a new freeze of dense/out as it stands now (all pictures of one set are drawn from one freeze); without it the last freeze is used.  WAIT=1 waits for the farm and fetches.  ONLY="*.jpg" brings back the photographs without the linear light (trials).  MOTION=1 works the table of the motion out anew in the job, for trials from solids younger than motion.json.
# Every job carries its whole freeze in a folder of its own, checks it before it draws, and writes the commit it came from beside the pictures: the farm is more than one machine, and what an earlier job left there may be older.
D=$(cd "$(dirname "$0")"; pwd); N=$1; J=$2; G=${3:-1}; [ -f "$J" ] || { sed -n 2,4p "$0"; exit 1; }; . $D/freeze.sh; freeze $4; cp "$J" "$B/$N/jobs.json"; bash $D/fits.sh "$B/frozen/out" > "$B/$N/fits.txt"; tail -1 "$B/$N/fits.txt"
[ -n "$MOTION" ] && MOVE="python dense/motion.py --write | tail -1; echo 'motion written in this job from these solids, not the committed table: trial only. they belong together' > fits.txt;"
send "$N/shots/${ONLY:-*}" "$CHECK && { $MOVE cp dense/out/commit fits.txt shots/; $(python3 $D/views.py "$B/$N/jobs.json" | sed '/^$/d; s/$/;/' | tr '\n' ' ')blender -b -P dense/picture.py -- jobs.json shots 2>&1 | grep --line-buffered -v '^Fra:\|^Saved\|^ Time\|^LOADED' ; blender -b -P dense/develop.py -- jobs.json shots 2>&1 | grep --line-buffered -v ^Blender; }"
[ -n "$WAIT" ] && fetch
exit 0
