# Kurzfassung einer oder mehrerer Prüfrunden (Tools/pruefrunde.sh): letzte Urteile je Prüfung, grün/rot gezählt, rote aufgelistet.
# Aufruf: python Tools/pruefrunde_kurz.py [Datei ...]   (ohne Angabe: alle Dateien von heute, spätere Läufe überschreiben frühere)
import glob
import sys
import time

files = sys.argv[1:] or sorted(g for g in glob.glob(f"G:/Game/Ash/Saved/pruefrunde_{time.strftime('%Y%m%d')}_*.txt") if not g.endswith("progress"))
last, notes = {}, {}
for f in files:
    cur = None
    for line in open(f, encoding="utf-8", errors="replace").read().splitlines():
        if " :: " in line:
            cur, verdict = line.split(" :: ", 1)
            last[cur] = verdict
            notes[cur] = []
        elif line.startswith("check_bandits.py "):
            cur = line.split(":")[0]
            last[cur] = line
            notes[cur] = []
        elif line.startswith("    ") and cur:
            notes[cur].append(line.strip())
ok = [k for k, v in last.items() if "PASSED" in v]
bad = [k for k, v in last.items() if "PASSED" not in v]
print(f"{len(ok)} grün, {len(bad)} rot/ohne Urteil ({len(files)} Datei(en))")
for k in bad:
    print(f"  {k} :: {last[k][:180]}")
    for n in notes[k][:3]:
        print(f"      {n[:180]}")
