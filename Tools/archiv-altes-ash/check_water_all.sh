#!/usr/bin/env bash
# Wasser: alle Teile von Tools/check_water.py, jeder in einer eigenen Play-Sitzung (frischer Zustand).
# Aufruf (Git Bash, Repo-Wurzel): Tools/check_water_all.sh   – Exit 0 nur, wenn alle Teile PASSED
ini="G:/Game/Ash/Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini"
if ! grep -q "^PlayNumberOfClients=2" "$ini"; then
  echo "ASH-WATERCHECK ABBRUCH: Play steht nicht auf 2 Spieler ($(grep "^PlayNumberOfClients" "$ini")) – Editor > Play > Number of Players = 2"; exit 2
fi
fail=0
for part in becken trinken krug behaelter schlauch_leck brunnen_knopf brunnen_knopf_host benutzen trinken_koop naesse kaelte ausdauer tod sprung unterwasser tal_naht tal_ufer tal_koop tal_fluss tal_luft tal_teich; do
  out=$(Tools/run_check.sh "Tools/check_water.py $part" ASH-WATERCHECK "FEHLER" 2>&1 | tail -4)
  verdict=$(echo "$out" | grep -a "ASH-WATERCHECK \(PASSED\|FAILED\)" | tail -1)
  echo "== $part: ${verdict:-KEIN URTEIL}"
  echo "$out" | grep -a "FEHLER" | sed 's/^/   /'
  echo "$verdict" | grep -q PASSED || fail=1
done
[ $fail -eq 0 ] && echo "ASH-WATERCHECK ALLE TEILE PASSED" || echo "ASH-WATERCHECK MINDESTENS EIN TEIL FAILED"
exit $fail
