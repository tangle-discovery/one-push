#!/bin/bash
# Two geometry jobs at a time:  bash dense/build.sh NAME        runs subs/NAME.py;   bash dense/build.sh --run COMMAND...   anything else that is heavy
[ -f ~/shop/env.sh ] && . ~/shop/env.sh; D=$(cd "$(dirname "$0")"; pwd); Q=$D/slot.py
[ "$1" = --run ] && { shift; case "$*" in *app/pack*|*section.py*) export SLOT_PRIO=1;; esac; exec python3 $Q geo "$@"; }; exec env SLOT_PRIO=1 python3 $Q geo python3 $D/subs/$1.py
