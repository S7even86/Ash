#!/usr/bin/env bash
# Unreal-Lokalisierung für Ash ohne Editor-Fenster (Kommandozeile, ohne Grafik). Darf laufen, während der Editor offen ist (liest nur).
# Aufruf (Git Bash, Repo-Wurzel):
#   bash Tools/sprache/lokalisierung.sh sammeln      Texte sammeln -> Content/Localization/Game/{en,de}/Game.po
#   bash Tools/sprache/lokalisierung.sh uebersetzen  gefüllte .po einlesen -> Game.locres je Sprache (wirkt nach Editor-/Spielstart)
# Dazwischen: python Tools/sprache/po_fuellen.py (trägt woerterbuch.csv und ash_ui_strings.csv in die .po ein).
set -e
case "$1" in
  sammeln) cfg="Config/Localization/Game_Gather.ini" ;;
  uebersetzen) cfg="Config/Localization/Game_Compile.ini" ;;
  *) echo "Aufruf: $0 sammeln|uebersetzen"; exit 1 ;;
esac
exe="/g/Unreal Engine/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
log="G:/Game/Ash/Saved/Logs/Lokalisierung_$1.log"
"$exe" "G:/Game/Ash/Ash.uproject" -run=GatherText -config="$cfg" -nullrhi -unattended -nosplash -nop4 -nosound -abslog="$log" >/dev/null 2>&1 || true
grep -a -E "LogGatherText.*(Error|Warning)|Commandlet->Main return|GatherText completed|Error:" "$log" | tail -15
