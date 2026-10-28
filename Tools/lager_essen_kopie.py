# 27.10. Essen-Umzug Aufgabe 2 (docs/superpowers/plans/2026-10-27-essen-umzug.md): kopiert die Pakete aus der Liste von
# lager_essen_deps.py (Saved/lager_essen_umzug.txt) vom Lager nach Ash – gleiche Pfade in beiden Projekten, nur Dateien, die in Ash
# noch fehlen (nie überschreiben), mit Begleitdateien (.uexp/.ubulk). Läuft ohne Editor (normales Python), Ash darf offen sein.
# Aufruf: python Tools/lager_essen_kopie.py [--probe] [Liste.txt in AshLager/Saved, 28.10. Tränke]
import os
import shutil
import sys

LAGER, ASH = "G:/AshLager/AshLager/Content", "G:/Game/Ash/Content"
LISTE = "G:/AshLager/AshLager/Saved/lager_essen_umzug.txt"
probe = "--probe" in sys.argv
LISTE = next(("G:/AshLager/AshLager/Saved/" + a for a in sys.argv[1:] if a.endswith(".txt")), LISTE)
kopiert, da, fehlt = [], [], []
for pkg in [l.strip() for l in open(LISTE, encoding="utf-8") if l.strip()]:
    rel = pkg[len("/Game/"):]
    quellen = [f"{LAGER}/{rel}{e}" for e in (".uasset", ".umap", ".uexp", ".ubulk") if os.path.exists(f"{LAGER}/{rel}{e}")]
    if not quellen:
        fehlt.append(pkg)   # tote Verweise des Herstellers (z. B. /Game/ScavengerPack/…), nichts zu kopieren
        continue
    for q in quellen:
        z = ASH + q[len(LAGER):]
        if os.path.exists(z):
            da.append(z)
            continue
        if not probe:
            os.makedirs(os.path.dirname(z), exist_ok=True)
            shutil.copy2(q, z)
        kopiert.append(z)
print(f"ASH-KOPIE {'(Probe) ' if probe else ''}kopiert={len(kopiert)} schon_da={len(da)} ohne_quelle={fehlt}")
