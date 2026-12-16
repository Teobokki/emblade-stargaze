#!/bin/bash
B=~/apps/blender-4.5.14-linux-x64/blender
cd /workspace/emblade-stargaze
H=/workspace/emblade-stargaze-home
run() { n=$1; shift; $B -b -P blender/cars_ny.py -- "$@" > $H/cars_$n.log 2>&1; for t in "$@"; do (cd assets/models && /workspace/.venv-dv/bin/gltf2bam car_$t.glb car_$t.bam >/dev/null 2>&1 && /workspace/.venv-dv/bin/gltf2bam car_${t}_lod.glb car_${t}_lod.bam >/dev/null 2>&1 && echo BAM $t >> $H/cars.status); done; }
run 1 taxi police suv evo &
run 2 gts sedan coupe hatch &
run 3 kei van ambulance &
wait
echo CARS_DONE >> $H/cars.status
