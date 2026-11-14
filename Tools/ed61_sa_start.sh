#!/bin/bash
S=/h/ASH/Saved
[ -e $S/ash_pie.lock ] && { echo "ash_pie.lock"; exit 3; }
touch $S/ash_pie.lock
(cd $S/SaveGames && md5sum * > /tmp/ed61_sa_vorher.md5)
cp -a $S/SaveGames $S/SaveGames_ed61_orig
"/g/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "H:/ASH/Ash.uproject" -game -windowed -ResX=1280 -ResY=720 -log -nosplash -ForceLogFlush > /dev/null 2>&1 &
echo gestartet
