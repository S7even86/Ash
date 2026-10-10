#!/usr/bin/env bash
# Große Prüfrunde (10.10.2026 nachts): alle Prüfungen, die das Testgelände betreffen, nacheinander; Tal-Prüfungen bleiben weg
# (Tal wird am Schluss neu gebaut). Vor jeder Play-Prüfung wird L_AshTests geladen (nur wenn keine Karte ungespeichert ist –
# nie speichern). Ergebnis: eine Zeile je Prüfung in Ash/Saved/pruefrunde_<Datum>.txt, Fehlerzeilen eingerückt darunter.
# Aufruf (Git Bash, Repo-Wurzel, Editor offen, kein Play): bash Tools/pruefrunde.sh [Filter]   (Filter = Teil des Namens, optional)
#   AB=<Teil des Namens> (Umgebung): erst ab dieser Prüfung starten (nach einem Abbruch).
#   Grafikspeicher: liegt er vor einer Prüfung über 12 GB, wird der Editor frisch gestartet (Tools/editor_neustart.ps1) – nachts
#   lief er nach rund 15 Play-Läufen voll („Out of video memory“).
cd /g/Game || exit 1
out="Ash/Saved/pruefrunde_$(date +%Y%m%d_%H%M).txt"
py="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
only="${1:-}"
reached=""; [ -z "${AB:-}" ] && reached=1
wait_editor() {
  for _ in $(seq 1 90); do
    "$py" Tools/ue_remote.py G:/Game/Tools/load_testgelaende.py --project Ash --timeout 20 2>&1 | grep -q "ASH-LOAD" && return 0
    sleep 10
  done
  return 1
}
vram_guard() {
  used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1 | tr -d ' ')
  if [ -n "$used" ] && [ "$used" -gt 12000 ]; then
    echo "    (Grafikspeicher ${used} MB – Editor neu gestartet)" >> "$out"
    powershell -NoProfile -File G:/Game/Tools/editor_neustart.ps1 >/dev/null
    sleep 60; wait_editor || { echo "ABBRUCH: Editor kam nach Neustart nicht hoch" >> "$out"; exit 2; }
  fi
}
tests_map() {
  "$py" Tools/ue_remote.py G:/Game/Tools/load_testgelaende.py --project Ash --timeout 180 2>&1 | grep -a "ASH-LOAD" | tail -1
}
run() {   # run <Skript mit Teil> <TAG>
  [ -n "$only" ] && ! echo "$1" | grep -q "$only" && return
  [ -z "$reached" ] && { echo "$1" | grep -q "$AB" && reached=1 || return; }
  vram_guard
  echo "$(date +%H:%M) $1" >> "$out.progress"
  m=$(tests_map)
  res=$(bash Tools/run_check.sh "$1" "$2" 2>&1 | tail -40)
  verdict=$(echo "$res" | grep -a -E "$2 (PASSED|FAILED)|EDITOR ABGESTÜRZT|KEIN URTEIL" | tail -1 | cut -c1-300)
  echo "$1 :: ${verdict:-KEIN URTEIL}" >> "$out"
  echo "$verdict" | grep -q PASSED || echo "$res" | grep -a -E "FEHLER|Fehler|Error|Traceback" | head -8 | sed 's/^/    /' | cut -c1-300 >> "$out"
  echo "$m" | grep -q "ungespeichert: \[\]" || echo "    (Karte: $m)" >> "$out"
  if echo "$verdict" | grep -q "ABGESTÜRZT\|KEIN URTEIL"; then
    # Editor weg oder hängt (z. B. Grafikspeicher): frisch starten und mit der nächsten Prüfung weitermachen
    if ! "$py" Tools/ue_remote.py G:/Game/Tools/load_testgelaende.py --project Ash --timeout 20 2>&1 | grep -q "ASH-LOAD"; then
      echo "    (Editor reagiert nicht – Neustart)" >> "$out"
      powershell -NoProfile -File G:/Game/Tools/editor_neustart.ps1 >/dev/null
      sleep 60; wait_editor || { echo "ABBRUCH: Editor kam nach Neustart nicht hoch" >> "$out"; exit 2; }
    fi
  fi
}
echo "Prüfrunde $(date '+%d.%m. %H:%M')" > "$out"
run Tools/check_windows.py ASH-WINDOWS
run Tools/check_windows2.py ASH-WINDOWS2
run Tools/check_menus.py ASH-MENUS
run "Tools/check_menus.py --karte" ASH-MENUS
run Tools/check_klappen.py ASH-KLAPP
run Tools/check_item_sync.py ASH-ITEMSYNC
run Tools/check_tod_zweimal.py ASH-TOD2
run Tools/check_test_tisch.py ASH-TISCHCHECK
run Tools/check_test_beruf.py ASH-BERUFCHECK
for p in mischen mischen_zuwenig mehrstufig nachlernen_tod koop_merkliste anzeige behaelter_rezepte reparatur_knopf reparatur_knopf_host \
         reparatur_einzeln reparatur_inv reparatur qualitaet bauplan auto figur station_xp abbrechen lernen beruf aufstieg; do
  run "Tools/check_crafting.py $p" ASH-CRAFTCHECK
done
for p in becken aufheben tod ausdauer naesse kaelte benutzen trinken krug behaelter gecraftet schlauch_leck brunnen_knopf \
         brunnen_knopf_host trinken_koop unterwasser sprung; do
  run "Tools/check_water.py $p" ASH-WATERCHECK
done
run Tools/check_combat.py ASH-COMBATCHECK
run Tools/check_combat_view.py ASH-CVIEWCHECK
run Tools/check_combat_anims.py ASH-CANIMCHECK
run Tools/check_dodge_release.py ASH-DODGERELEASE
run Tools/check_kampfecke.py ASH-KAMPFECKECHECK
run Tools/check_uebungsplatz.py ASH-UEBUNGCHECK
run Tools/check_build_refund.py ASH-BUILDREFUNDCHECK
run Tools/check_build_items.py ASH-BUILDITEMSCHECK
run Tools/check_campfire_damage.py ASH-FIREDMGCHECK
# 10.10. Archiv: Spike-Prüfung, Probe-Funktion wurde nach Paket 7a Task 1 planmäßig entfernt
# run Tools/check_server_rpc.py ASH-RPCCHECK
run Tools/check_lumen_option.py ASH-LUMENCHECK
run Tools/check_message_expire.py ASH-MSGEXPIRECHECK
run Tools/check_sleep_fade.py ASH-SLEEPFADECHECK
run Tools/check_weather.py ASH-WEATHERCHECK
run Tools/check_weather_control.py ASH-WCTRLCHECK
run Tools/check_weather_fx.py ASH-WFXCHECK
run Tools/check_fog.py ASH-FOGCHECK
run Tools/check_survival.py ASH-SURVIVALCHECK
run Tools/check_first_person.py ASH-FPCHECK
run Tools/check_fp_holdpose.py ASH-HOLDCHECK
run Tools/check_player_hair.py ASH-HAIRCHECK
run Tools/check_hud.py ASH-HUD
# 10.10. Archiv: abgelöst durch check_windows.py
# run Tools/check_hud_shell.py ASH-HUDSHELL
run Tools/check_temperature.py ASH-TEMPCHECK
if [ -z "$only" ] || echo "bandits" | grep -q "$only"; then
  echo "$(date +%H:%M) check_bandits_all" >> "$out.progress"
  tests_map >/dev/null
  bash Tools/check_bandits_all.sh 2>&1 | grep -a -E "^== |FEHLER|ABBRUCH" | sed 's/^== /check_bandits.py /' | cut -c1-300 >> "$out"
fi
tests_map >/dev/null
echo "Ende $(date '+%H:%M')" >> "$out"
echo "$out"
