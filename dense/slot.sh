#!/bin/bash
# One real render at a time on this small box:  bash dense/slot.sh COMMAND...   P=1 goes to the front (picture-maker, lead)
Q=$(dirname "$0")/slot.py; [ -n "$P" ] && export SLOT_PRIO=1; exec python3 $Q render "$@"
