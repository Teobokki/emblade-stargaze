#!/bin/bash
B=~/apps/blender-4.5.14-linux-x64/blender
cd /workspace/emblade-stargaze
OUTFIT=default $B -b -P blender/game_char.py > /workspace/emblade-stargaze-home/gc_default.log 2>&1
(cd assets/models && /workspace/.venv-dv/bin/gltf2bam heroine.glb heroine.bam > /dev/null 2>&1 && echo BAM default) >> /workspace/emblade-stargaze-home/chars.status
OUTFIT=bikini $B -b -P blender/game_char.py > /workspace/emblade-stargaze-home/gc_bikini.log 2>&1
(cd assets/models && /workspace/.venv-dv/bin/gltf2bam heroine_bikini.glb heroine_bikini.bam > /dev/null 2>&1 && echo BAM bikini) >> /workspace/emblade-stargaze-home/chars.status
echo CHARS_DONE >> /workspace/emblade-stargaze-home/chars.status
