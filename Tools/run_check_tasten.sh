#!/usr/bin/env bash
# Wie run_check.sh, drückt aber zusätzlich echte Tasten im Gast-Fenster, sobald die Prüfung „<TAG> TASTE <Taste>“ ins Log schreibt
# (Koop-Wege, die Python nicht übers Netz auslösen kann). Aufruf: bash Tools/run_check_tasten.sh Tools/check_kisten_koop.py ASH-KISTENKOOP
# Findet es das Fenster nicht: Warnung, Play beenden, Exit 5.
# Dritter Wert (optional): Fenster-Muster für pie_taste.ps1, Vorgabe „*Client*“; mit einem Spieler läuft Play im Editor-Fenster: „*Unreal Editor*“.
script="$1"; tag="$2"; fenster="${3:-*Client*}"
log=$(ls -t G:/Game/Ash/Saved/Logs/Ash.log G:/Game/Ash/Saved/Logs/Ash_2.log 2>/dev/null | head -1)
before=$(grep -a -c "$tag TASTE" "$log")
bash G:/Game/Tools/run_check.sh "$script" "$tag" &
pid=$!
while kill -0 $pid 2>/dev/null; do
  now=$(grep -a -c "$tag TASTE" "$log")
  while [ "$now" -gt "$before" ]; do
    before=$((before + 1))
    key=$(grep -a "$tag TASTE" "$log" | sed -n "${before}p" | sed 's/.*TASTE //' | tr -d '\r')
    aus=$(powershell -NoProfile -File G:/Game/Tools/pie_taste.ps1 -Taste "$key" -Fenster "$fenster")
    echo "$aus"
    case "$aus" in
      *"KEIN FENSTER"*)   # 02.11.: Tasten kommen nie an, die Prüfung würde 45 s lang falsch rot; Play beenden, nicht weiterwarten
        echo "ABBRUCH: kein Fenster \"$fenster\" gefunden, Taste $key nicht gedrückt. Mit einem Spieler als dritten Wert \"*Unreal Editor*\" angeben."
        kill $pid 2>/dev/null
        rm -f G:/Game/Ash/Saved/ash_pie.lock
        "/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" G:/Game/Tools/ue_remote.py "import unreal; unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).editor_request_end_play()" >/dev/null 2>&1
        exit 5;;
    esac
  done
  sleep 0.3
done
wait $pid
