#!/bin/bash
# Standalone (-game) fuer die Einstellungs-Pruefung, 1920x1080 im Fenster. Sichert Spielstaende wie ed60_sa_start.sh. Stop: ed60_sa_stop.sh
S=/h/ASH/Saved
[ -e $S/ash_pie.lock ] && { echo "ash_pie.lock"; exit 3; }
touch $S/ash_pie.lock
(cd $S/SaveGames && md5sum * > /tmp/ed60_sa_vorher.md5)
cp -a $S/SaveGames $S/SaveGames_ed60_orig
"/g/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" "H:/ASH/Ash.uproject" -game -windowed -ResX=${1:-1920} -ResY=${2:-1080} -log -nosplash -ForceLogFlush > /dev/null 2>&1 &
echo gestartet
