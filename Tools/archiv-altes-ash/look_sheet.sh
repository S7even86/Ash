#!/usr/bin/env bash
# Startet den Wetter-Bilder-Spike (Tools/run_look.sh) und setzt die Fotos mit Szenen-Namen zu einem Bogen zusammen.
# Aufruf (Git Bash, Repo-Wurzel): Tools/look_sheet.sh <ausgabe.jpg> [Spalten] [Breite]
out="$1"; cols="${2:-3}"; width="${3:-620}"
shots="G:/Game/Ash/Saved/Screenshots/WindowsEditor"
tmp="G:/Game/Ash/Saved/Screenshots/Ash_Vergleich/_bogen"
mkdir -p "$tmp"
before=$(ls "$shots" | grep -c HighresScreenshot)
log=$(Tools/run_look.sh 2>&1)
echo "$log"
mapfile -t names < <(echo "$log" | grep -a "ASH-LOOK shot" | sed -E 's/.*shot ([0-9]+) (.*) @.*/\1 \2/')
mapfile -t files < <(ls "$shots" | grep HighresScreenshot | sort | tail -n +$((before + 1)))
args=()
for i in "${!names[@]}"; do
  [ -z "${files[$i]}" ] && break
  dst="$tmp/$(echo "${names[$i]}" | tr -d '/:*?"<>|').png"
  cp "$shots/${files[$i]}" "$dst"
  args+=("$dst")
done
powershell -NoProfile -File G:/Game/Tools/sheet.ps1 -Out "$out" -Cols "$cols" -Width "$width" "${args[@]}"
