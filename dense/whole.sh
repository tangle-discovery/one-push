#!/bin/bash
# the whole engine as it stands, two quick plain looks through the queue: bash dense/whole.sh [out folder]
D=$(cd "$(dirname "$0")"; pwd); O=${1:-$D/shots}; mkdir -p $O; N=bedplate,frame,shaft,running,block,piston,cover,valve,fuel,turbo,air,exhaust,gallery,pipes,wiring
bash $D/look.sh $N --cam=-21000,-13000,9500 --at=0,9500,4200 --fov 42 --w 1200 --h 750 --spp 10 --out $O/whole_fuel.png &
bash $D/look.sh $N --cam=23000,-13000,9500 --at=600,9500,4200 --fov 42 --w 1200 --h 750 --spp 10 --out $O/whole_exhaust.png & wait
