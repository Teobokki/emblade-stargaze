#!/bin/bash
# usage: run_native.sh <testscript> [ENV=val ...]   (native Linux Panda3D, Xvfb :1, software GL)
script=$1; shift
export HOME=/workspace/emblade-stargaze-home; mkdir -p $HOME
export ALSOFT_DRIVERS=null DISPLAY=${DISPLAY:-:1} FS_DATA_DIR=/workspace/emblade-stargaze-home/data
cd /workspace/emblade-stargaze
env "$@" FS_TESTSCRIPT=$script timeout ${TMO:-300} /workspace/.venv-dv/bin/python -c "
from panda3d.core import loadPrcFileData; loadPrcFileData('', 'audio-library-name null\nsync-video false')
import emblade_stargaze as m; m.main()" > /workspace/emblade-stargaze-home/last.log 2>&1
echo exit $?
grep -E "RESULT|TESTERR|Traceback|Error|SHOT" /workspace/emblade-stargaze-home/last.log | grep -v inotify | head -60
