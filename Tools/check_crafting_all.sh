#!/usr/bin/env bash
# Crafting: alle Teile von Tools/check_crafting.py, jeder in einer eigenen Play-Sitzung (frischer Zustand), dazu die
# Tabellen-Prüfungen im Editor (check_inhalte, check_crafting_lists, check_quality) und offline check_recipe_info.
# Aufruf (Git Bash, Repo-Wurzel, Editor offen, kein Play, Editor im Vordergrund): Tools/check_crafting_all.sh
# Exit 0 nur, wenn alles PASSED. Wasser-Behälter stehen in Tools/check_water_all.sh; Speichern der Setup-Skripte prüft
# Tools/check_setup_saves.py.
ini="G:/Game/Ash/Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini"
if ! grep -q "^PlayNumberOfClients=2" "$ini"; then
  echo "ASH-CRAFTCHECK ABBRUCH: Play steht nicht auf 2 Spieler ($(grep "^PlayNumberOfClients" "$ini")) – Editor > Play > Number of Players = 2"; exit 2
fi
py="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
fail=0
v=$(python Tools/check_recipe_info.py | tail -1); echo "== check_recipe_info: $v"; echo "$v" | grep -q PASSED || fail=1
for c in "check_inhalte.py alle|ASH-INHALTE" "check_crafting_lists.py|ASH-CRAFTLISTS" "check_quality.py|ASH-QUALITY"; do
  script="${c%%|*}"; tag="${c##*|}"
  v=$("$py" Tools/ue_remote.py "G:/Game/Tools/$script" --project Ash --timeout 180 2>&1 | grep -a "$tag \(PASSED\|FAILED\)" | tail -1)
  echo "== $script: ${v:-KEIN URTEIL}"; echo "$v" | grep -q PASSED || fail=1
done
for part in spike lernen beruf aufstieg figur station_xp abbrechen auto bauplan qualitaet reparatur reparatur_inv reparatur_knopf reparatur_knopf_host behaelter_rezepte anzeige mehrstufig nachlernen_tod koop_merkliste; do
  out=$(Tools/run_check.sh "Tools/check_crafting.py $part" ASH-CRAFTCHECK "FEHLER" 2>&1 | tail -4)
  verdict=$(echo "$out" | grep -a "ASH-CRAFTCHECK \(PASSED\|FAILED\)" | tail -1)
  echo "== $part: ${verdict:-KEIN URTEIL}"
  echo "$out" | grep -a "FEHLER" | sed 's/^/   /'
  echo "$verdict" | grep -q PASSED || fail=1
done
[ $fail -eq 0 ] && echo "ASH-CRAFTCHECK ALLE TEILE PASSED" || echo "ASH-CRAFTCHECK MINDESTENS EIN TEIL FAILED"
exit $fail
