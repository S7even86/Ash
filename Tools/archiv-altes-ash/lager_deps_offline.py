# Alchemiestation (02.11., Kapitel 16): Abhängigkeiten ohne Editor ermitteln. Liest die .uasset-Dateien im Lager als Bytes und sammelt
# alle „/Game/…“-Pfade (Namenstabelle, weiche und harte Verweise), folgt ihnen innerhalb des Lagers und schreibt die in Ash fehlenden
# Pakete als Liste für Tools/lager_essen_kopie.py (Saved/<Liste.txt>). Lager und Ash dürfen zu oder offen sein, nichts wird verändert.
# Aufruf: python Tools/lager_deps_offline.py <Liste.txt> <Paketpfad> ...   z. B. /Game/Vendor/MedievalAlchemist/Meshes/BP_ALchemist_Table_001
import os
import re
import sys

LAGER, ASH = "G:/AshLager/AshLager/Content", "G:/Game/Ash/Content"
PFAD = re.compile(rb"/Game/[A-Za-z0-9_\-./]+")
liste, seeds = sys.argv[1], sys.argv[2:]


def datei(pkg, wurzel):
    p = os.path.join(wurzel, pkg[len("/Game/"):])
    for ext in (".uasset", ".umap"):
        if os.path.exists(p + ext):
            return p + ext
    return None


seen, todo, fehlt = set(), list(seeds), []
while todo:
    pkg = todo.pop()
    if pkg in seen:
        continue
    seen.add(pkg)
    f = datei(pkg, LAGER)
    if f is None:
        fehlt.append(pkg)
        continue
    with open(f, "rb") as h:
        daten = h.read()
    for m in PFAD.findall(daten):
        ref = m.decode().split(".")[0].rstrip("/")   # „Pfad.Name_C“ = Klasse, der Paketname steht vor dem Punkt; ein bloßes „T_x_C“ ist eine Farbtextur
        if ref != pkg and ref not in seen and not ref.endswith((".umap", "_BuiltData")):
            todo.append(ref)

im_lager = sorted(p for p in seen if datei(p, LAGER))
neu = [p for p in im_lager if not datei(p, ASH)]
os.makedirs("G:/AshLager/AshLager/Saved", exist_ok=True)
with open("G:/AshLager/AshLager/Saved/" + liste, "w", encoding="utf-8") as h:
    h.write("\n".join(neu) + "\n")
groesse = sum(os.path.getsize(datei(p, LAGER)) + sum(os.path.getsize(datei(p, LAGER)[:-7] + e) for e in (".uexp", ".ubulk")
              if os.path.exists(datei(p, LAGER)[:-7] + e)) for p in neu)
print(f"ASH-DEPS {len(im_lager)} Pakete im Lager, {len(neu)} fehlen in Ash ({groesse / 2**20:.0f} MB), {len(fehlt)} nicht im Lager")
for p in fehlt:
    print("  nicht im Lager:", p)
for p in neu:
    print("  neu:", p)
