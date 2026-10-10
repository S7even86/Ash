#!/usr/bin/env bash
# Paket 7d: alle Ein-Spieler-Teile von Tools/check_wolf.py, jeder in eigener Play-Sitzung (frischer Zustand), dazu `daten` ohne Play.
# Teil koop läuft getrennt mit 2 Spielern:  Tools/run_check.sh "Tools/check_wolf.py koop" ASH-WOLFCHECK
# Aufruf (Git Bash, Repo-Wurzel): Tools/check_wolf_all.sh   – Exit 0 nur, wenn alle Teile PASSED
# Spielerzahl stellt check_wolf.py je Lauf selbst um (1 Spieler; koop 2 Spieler + ListenServer) und danach zurück.
py="/g/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe"
fail=0
out=$("$py" G:/Game/Tools/ue_remote.py "G:/Game/Tools/check_wolf.py daten" --project Ash --timeout 120 2>&1 | grep -a "ASH-WOLFCHECK")
echo "== daten: $(echo "$out" | tail -1)"
echo "$out" | grep -q "ASH-WOLFCHECK PASSED" || fail=1
for part in aussehen ziele biss einkreisen flucht kadaver revier speichern; do
  out=$(Tools/run_check.sh "Tools/check_wolf.py $part" ASH-WOLFCHECK "FEHLER" 2>&1 | tail -6)
  verdict=$(echo "$out" | grep -a "ASH-WOLFCHECK \(PASSED\|FAILED\)" | tail -1)
  echo "== $part: ${verdict:-KEIN URTEIL}"
  echo "$out" | grep -a "FEHLER" | sed 's/^/   /'
  echo "$verdict" | grep -q PASSED || fail=1
done
[ $fail -eq 0 ] && echo "ASH-WOLFCHECK ALLE TEILE PASSED" || echo "ASH-WOLFCHECK MINDESTENS EIN TEIL FAILED"
exit $fail
