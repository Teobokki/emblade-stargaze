#!/bin/bash
# Windows build via Wine: PyInstaller onedir + Inno Setup installer + onefile portable (plain .exe, no zip)
set -e
export PATH=/workspace/wine-portable/current/bin:/workspace/wine-portable/wine-11.21-amd64-wow64/bin:$PATH WINEPREFIX=/workspace/exwifi/.wine WINEDEBUG=-all
cd "$(dirname "$0")"
PY='C:\Python311\python.exe'
wine "$PY" -m PyInstaller --noconfirm "EMBLADE STARGAZE.spec" > build_dir.log 2>&1; echo DIR_DONE
wine "C:\\InnoSetup\\ISCC.exe" installer.iss > build_iss.log 2>&1; echo ISS_DONE
wine "$PY" -m PyInstaller --noconfirm --workpath build_onefile --distpath dist_onefile "EMBLADE STARGAZE onefile.spec" > build_1f.log 2>&1
cp "dist_onefile/EMBLADE STARGAZE.exe" dist/EMBLADE-STARGAZE-Portable.exe; echo ONEFILE_DONE
ls -la dist
