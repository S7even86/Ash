"""Alte Animationsnamen in Skripten, Tabellen-Vorlagen und Docs durch die neuen ersetzen (Tools/anim_namen.json aus anim_ordnung.py).
Nur ganze Namen (Wortgrenzen), längste zuerst. Ausgenommen: die Ordnungs-Skripte selbst und die Namensliste.
Aufruf: python Tools/anim_namen_ersetzen.py [--probe]   (Probe: nur zählen)"""
import glob
import json
import re
import sys

NAMEN = json.load(open("G:/Game/Tools/anim_namen.json", encoding="utf-8"))
AUS = {"Tools/anim_ordnung.py", "Tools/anim_ordnung_editor.py", "Tools/anim_namen_ersetzen.py", "Tools/anim_namen.json"}
dateien = [f.replace("\\", "/") for f in glob.glob("G:/Game/Tools/*.py") + glob.glob("G:/Game/Tools/*.mjs") + glob.glob("G:/Game/Tools/*.sh")
           + glob.glob("G:/Game/Tools/ash_tables/*.csv") + glob.glob("G:/Game/docs/**/*.md", recursive=True) + glob.glob("G:/Game/.claude/**/*.md", recursive=True)]
dateien = [f for f in dateien if f[len("G:/Game/"):] not in AUS and not any(f[len("G:/Game/"):].startswith(h) for h in ("docs/superpowers/", "docs/analysis/", "docs/tests/"))]   # Verlauf bleibt, wie er war (Zuordnung alt->neu: docs/reference/animationen.md)
muster = [(re.compile(r"(?<![A-Za-z0-9_])" + re.escape(alt) + r"(?![A-Za-z0-9_])"), neu) for alt, neu in sorted(NAMEN.items(), key=lambda kv: -len(kv[0]))]
probe = "--probe" in sys.argv
gesamt, geaendert = 0, []
for f in dateien:
    try:
        t = open(f, encoding="utf-8").read()
    except UnicodeDecodeError:
        continue
    n, t2 = 0, t
    for m, neu in muster:
        t2, k = m.subn(neu, t2)
        n += k
    if n:
        gesamt += n
        geaendert.append((f[len("G:/Game/"):], n))
        if not probe:
            open(f, "w", encoding="utf-8", newline="\n").write(t2)
print("Ersetzungen", gesamt, "in", len(geaendert), "Dateien", "(Probe)" if probe else "")
for f, n in sorted(geaendert, key=lambda x: -x[1])[:25]:
    print(f"  {n:4d}  {f}")
