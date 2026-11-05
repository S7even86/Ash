"""U3a Aufgabe a2: Welche Symbole und Modelle brauchen die umziehenden Gegenstände, mit allen Abhängigkeiten?
Liest .uasset-Bytes (kein Editor), folgt /Game/-Pfaden in G:/Game/Ash/Content. ESRPG-Pfade werden nicht verfolgt.
Schreibt Tools/ash_tables/u3_assets.json: kopieren (fehlen in H:/ASH), schon_da, esrpg (wer braucht ESRPG), fehlt_quelle.
Aufruf: python -I Tools/ash_tables/u3_assets.py [--kopieren]   (--kopieren legt die Dateien in H:/ASH/Content ab, überschreibt nichts)
"""
import runpy, sys, io, contextlib, os, re, json, shutil, collections, csv
HIER = os.path.dirname(os.path.abspath(__file__))
QUELLE, ZIEL = "G:/Game/Ash/Content", "H:/ASH/Content"
ESRPG = "/Game/EasySurvivalRPG"
PFAD = re.compile(rb"/Game/[A-Za-z0-9_\-./]+")
UMLEITUNG = {"/Game/Weapon_Pack/": "/Game/Vendor/Weapon_Pack/", "/Game/MAEOakForest/": "/Game/Vendor/MAEOakForest/"}
kopieren = "--kopieren" in sys.argv
sys.argv = ["x", os.devnull]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(HIER, "u3_umfang.py"))
items, mit = g["items"], g["mit"]

def datei(pkg, wurzel):
    p = os.path.join(wurzel, pkg[len("/Game/"):])
    for ext in (".uasset", ".umap"):
        if os.path.exists(p + ext): return p + ext
    return None

saat = collections.defaultdict(set)   # Paket -> Gegenstände
for k in mit:
    r = items[k]
    for p in re.findall(r"(/Game/[^'\".]+)\.", r["Icon"] + " " + r["StaticMeshes"]):
        saat[p].add(k)
# Weltmodell-Tausch 05.11.: Ash-eigene Modelle aus u3_weltmodelle_tausch.csv als weitere Startpunkte
for r in csv.DictReader(open(os.path.join(HIER, "u3_weltmodelle_tausch.csv"), encoding="utf-8-sig")):
    if r["mesh"].startswith("/Game/Ash/Items/"): saat[r["mesh"].split(".")[0]].add(r["id"])

seen, todo, copy, da, esrpg, fehlt = set(), list(saat), [], [], collections.defaultdict(set), []
wer = {p: set(v) for p, v in saat.items()}
while todo:
    pkg = todo.pop()
    if pkg in seen: continue
    seen.add(pkg)
    if pkg.startswith(ESRPG):
        for k in wer.get(pkg, ()): esrpg[k].add(pkg)
        continue
    src = datei(pkg, QUELLE)
    if datei(pkg, ZIEL): da.append(pkg)
    elif src: copy.append(pkg)
    else:
        fehlt.append(pkg); continue
    data = open(src or datei(pkg, ZIEL), "rb").read()
    for m in set(PFAD.findall(data)):
        d = m.decode().rstrip("./")
        d = d.split(".")[0]
        for alt, neu in UMLEITUNG.items():   # Wildcard-Umleitungen aus G:/Game/Ash/Config/DefaultEngine.ini, auch in H:/ASH eingetragen
            if d.startswith(alt): d = neu + d[len(alt):]
        if d == pkg or d.startswith("/Game/__"): continue
        wer.setdefault(d, set()).update(wer.get(pkg, ()))
        todo.append(d)

# Engine-/Skriptpfade und Ordnernamen ohne Datei aussortieren
fehlt = sorted(p for p in fehlt if datei(p, QUELLE) is None and not p.endswith("/"))
ordner = collections.Counter("/".join(p.split("/")[:4]) for p in copy)
print(f"Pakete gesamt {len(seen)}: kopieren {len(copy)}, schon in H:/ASH {len(da)}, ESRPG-Verweise bei {len(esrpg)} Gegenständen, ohne Quelle {len(fehlt)}")
print("kopieren nach Ordner:", ", ".join(f"{k} {v}" for k, v in ordner.most_common(25)))
groesse = sum(os.path.getsize(datei(p, QUELLE)) for p in copy)
print(f"Größe {groesse / 1e6:.0f} MB")
json.dump({"kopieren": sorted(copy), "schon_da": sorted(da), "esrpg": {k: sorted(v) for k, v in sorted(esrpg.items())},
           "fehlt_quelle": fehlt}, open(os.path.join(HIER, "u3_assets.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
if kopieren:
    n = 0
    for p in copy:
        src = datei(p, QUELLE)
        dst = os.path.join(ZIEL, os.path.relpath(src, QUELLE))
        if os.path.exists(dst): continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(src, dst); n += 1
    print(f"kopiert: {n}")
