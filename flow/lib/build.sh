#!/bin/bash
# compiles flowEngine.C (motion, burning, records) and transpose.C (friction correction, see there) against the installed OpenFOAM 2412 (needs only a C++17 compiler)
set -e; cd "$(dirname "$0")"; F=${FOAM_ENV:-$HOME/shop/mamba/envs/foam}; S=$F/include/OpenFOAM-2412/src; O=../case/libflowEngine.so; mkdir -p ../case
I=""; for d in thermophysicalModels/basic thermophysicalModels/thermophysicalProperties thermophysicalModels/specie transportModels/compressible OpenFOAM OSspecific/POSIX finiteVolume meshTools dynamicMesh dynamicFvMesh fvOptions sampling fileFormats surfMesh; do I="$I -I$S/$d/lnInclude"; done
make(){ [ $2 -nt $1 ] && return; ${CXX:-g++} -std=c++17 -O2 -fPIC -shared -DOPENFOAM=2412 -DWM_DP -DWM_LABEL_SIZE=32 -DWM_ARCH_OPTION=64 -Dlinux64 -DNoRepository -ftemplate-depth-100 -w $I $1 -o $2 -L$F/lib -lfiniteVolume -ldynamicMesh -lfvOptions -lOpenFOAM -Wl,--allow-shlib-undefined; }
make flowEngine.C $O; make transpose.C ../case/foam-transpose.so
