#!/bin/bash
# Standalone auf Karte $1 (Standard L_AshTests), sichert Spielstaende (md5 + Kopie). Stop: ed63_sa_stop.sh
S=/h/ASH/Saved
[ -e $S/ash_pie.lock ] && { echo "ash_pie.lock"; exit 3; }
touch $S/ash_pie.lock
(cd $S/SaveGames && md5sum * > /tmp/ed63_sa_vorher.md5)
cp -a $S/SaveGames $S/SaveGames_ed63_orig
"/g/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "H:/ASH/Ash.uproject" ${1:-/Game/Ash/World/Maps/L_AshTests} -game -windowed -ResX=1280 -ResY=720 -log -nosplash -ForceLogFlush > /dev/null 2>&1 &
echo gestartet
