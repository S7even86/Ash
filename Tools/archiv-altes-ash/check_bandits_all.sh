#!/usr/bin/env bash
# Paket 7b: alle Teile von Tools/check_bandits.py, jeder in einer eigenen Play-Sitzung (frischer Zustand).
# Aufruf (Git Bash, Repo-Wurzel): Tools/check_bandits_all.sh   – Exit 0 nur, wenn alle Teile PASSED
ini="G:/Game/Ash/Saved/Config/WindowsEditor/EditorPerProjectUserSettings.ini"
if ! grep -q "^PlayNumberOfClients=2" "$ini"; then   # Teile mit Mitspieler-Fenster (aussehen) und Zeitwerte (verteilen, fluss) brauchen 2 Spieler
  echo "ASH-BANDITCHECK ABBRUCH: Play steht nicht auf 2 Spieler ($(grep "^PlayNumberOfClients" "$ini")) – Editor > Play > Number of Players = 2"; exit 2
fi
fail=0
for part in ki aussehen werte rollen_nah rollen_chef bogen taumeln flucht alarm ansturm ansturm_flucht ansturm_pariert verteilen fluss ausholen fuesse fuesse_chef fuesse_bogen pfeile; do
  out=$(Tools/run_check.sh "Tools/check_bandits.py $part" ASH-BANDITCHECK "FEHLER" 2>&1 | tail -4)
  verdict=$(echo "$out" | grep -a "ASH-BANDITCHECK \(PASSED\|FAILED\)" | tail -1)
  echo "== $part: ${verdict:-KEIN URTEIL}"
  echo "$out" | grep -a "FEHLER" | sed 's/^/   /'
  echo "$verdict" | grep -q PASSED || fail=1
done
[ $fail -eq 0 ] && echo "ASH-BANDITCHECK ALLE TEILE PASSED" || echo "ASH-BANDITCHECK MINDESTENS EIN TEIL FAILED"
exit $fail
