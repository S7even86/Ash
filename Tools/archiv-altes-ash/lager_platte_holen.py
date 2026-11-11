# Kleidung 27.10.: Kleidungs-/Rüstungsteile aus fremden UE-Projekten auf der Platte ins AshLager holen (S7even: „auch die Sachen von meinen Platten“).
# Kopiert die Start-Dateien und alles, worauf sie verweisen (Pakete /Game/<...> aus den .uasset-Texten, rekursiv), pfadgleich nach
# G:/AshLager/AshLager/Content – so bleiben Material-, Skelett- und Physik-Verweise heil (Muster der Cultist-Kopie vom 25.10.).
# Nur bei geschlossenem Lager laufen lassen. Vorhandene Dateien im Lager werden nicht überschrieben.
# Aufruf: python Tools/lager_platte_holen.py <Content-Ordner des Quellprojekts> <Regex auf den relativen Pfad der Start-Dateien> [--trocken]
import os
import re
import shutil
import sys

QUELLE, MUSTER = sys.argv[1].replace("\\", "/").rstrip("/"), re.compile(sys.argv[2])
TROCKEN = "--trocken" in sys.argv
ZIEL = "G:/AshLager/AshLager/Content"
VERWEIS = re.compile(rb"/Game/([A-Za-z0-9_\-/ .]+?)(?=[\x00.\"'])")

start = []
for d, _, fs in os.walk(QUELLE):
    for f in fs:
        if f.endswith(".uasset"):
            rel = os.path.relpath(os.path.join(d, f), QUELLE).replace("\\", "/")
            if MUSTER.search(rel):
                start.append(rel)
offen, alle = list(start), set()
while offen:
    rel = offen.pop()
    if rel in alle:
        continue
    p = f"{QUELLE}/{rel}"
    if not os.path.exists(p):
        continue
    alle.add(rel)
    daten = open(p, "rb").read()
    for m in VERWEIS.finditer(daten):
        pk = m.group(1).decode("latin-1").strip("/")
        for kand in (pk + ".uasset", pk + ".umap"):
            if os.path.exists(f"{QUELLE}/{kand}") and kand not in alle:
                offen.append(kand)

dateien, groesse, neu = [], 0, 0
for rel in sorted(alle):
    basis = rel.rsplit(".", 1)[0]
    for ext in (".uasset", ".uexp", ".ubulk", ".uptnl", ".umap"):
        q = f"{QUELLE}/{basis}{ext}"
        if os.path.exists(q):
            dateien.append((q, f"{ZIEL}/{basis}{ext}"))
            groesse += os.path.getsize(q)
for q, z in dateien:
    if os.path.exists(z):
        continue
    neu += 1
    if not TROCKEN:
        os.makedirs(os.path.dirname(z), exist_ok=True)
        shutil.copy2(q, z)
print(f"Start {len(start)}, mit Verweisen {len(alle)} Pakete, {len(dateien)} Dateien, {groesse / 1e9:.2f} GB, neu {'zu kopieren' if TROCKEN else 'kopiert'}: {neu}")
