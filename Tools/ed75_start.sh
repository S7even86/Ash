#!/bin/bash
# ed73: Standalone starten, warten bis das Startbild steht (Bildhelligkeit), Klick -> Hauptmenue. Danach ed60_sa_stop.sh.
cd /g/Game; I="powershell -NoProfile -File Tools/ed75_in.ps1"
bash Tools/ed60_sa_start.sh
sleep 15
for n in $(seq 1 40); do
  $I -Cmd shot -A _poll >/dev/null 2>&1
  m=$(python -c "from PIL import Image,ImageStat;im=Image.open('H:/ASH/Saved/qa/ui75/_poll.png').convert('L').crop((300,300,1000,600));print(int(ImageStat.Stat(im).mean[0]))" 2>/dev/null || echo 0)
  [ "$m" -gt 25 ] && break
  sleep 3
done
sleep 4
$I -Cmd click -A "640,400"; sleep 8
$I -Cmd click -A "640,400"; sleep 6
echo menue $m
