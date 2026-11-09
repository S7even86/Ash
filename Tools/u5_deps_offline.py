# U5 u2 (09.11.): Hülle für den Umzug der Figur-Pakete von G:\Game nach H:\ASH ohne Editor bestimmen.
# Liest die .uasset-Dateien der Quellordner als Bytes, sammelt alle „/Game/…“-Verweise (Namenstabelle, weiche und harte),
# folgt ihnen innerhalb von G:\Game und schreibt: fehlende Pakete je Tabellenzeile (Größe), alle Verweise auf
# /MetaHumanCharacter/ und /Game/EasySurvivalRPG. Nichts wird verändert.
# Aufruf: python -I Tools/u5_deps_offline.py [--kopieren]   (Ausgabe: Saved-Listen unter H:/ASH/Saved/u5_u2/)
import os
import re
import shutil
import sys

QUELLE, ZIEL = "G:/Game/Ash/Content", "H:/ASH/Content"
AUSGABE = "H:/ASH/Saved/u5_u2"
PFAD = re.compile(rb"/Game/[A-Za-z0-9_\-./]+")
FREMD = re.compile(rb"/(?:MetaHumanCharacter|Game/EasySurvivalRPG)/[A-Za-z0-9_\-./]*")
# zieht nicht um (U5-Plan, hängt an ESRPG): weder als Saat noch als Verweis verfolgen
AUSSCHLUSS = ("AC_AshKleidung", "AC_AshFigur", "WBP_AshCharacterPick", "BP_AshPlayerCharacter", "BP_AshPlayerCharacter_F", "ABP_AshFigur", "SG_AshFigur",
              # Creator-Quellassets (Klasse MetaHumanCharacter, nur mit Plugin ladbar, nicht fürs Spiel): bleiben in G:\Game
              "MH_Ash_M", "MH_Ash_F", "MH_Ash_M_K1", "MH_Ash_M_K2", "MH_Ash_M_K3", "MH_Ash_M_K4", "MH_Ash_F_K1")
import csv
FREMD_KLEIDUNG = sorted({r["mesh"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_kleidung.csv", encoding="utf-8"))
                         if r["mesh"] and r["mesh"].startswith("/Game/Vendor/")})   # Fremd-Kleidung der 36 Stücke (Plan-Zeile „nur benutzte Dateien“)
ZEILEN = {  # Tabelle „Bestand Ash“ im U5-Plan
    "Fremd-Kleidung": FREMD_KLEIDUNG,
    "MH_Ash_M": ["/Game/MetaHumans/MH_Ash_M"],
    "Common": ["/Game/MetaHumans/Common"],
    "Characters/MetaHumans": ["/Game/Ash/Characters/MetaHumans"],
    "Kleidung": ["/Game/Ash/Characters/Player/Kleidung"],
    "Figur": ["/Game/Ash/Characters/Player/Figur"],
}
NUR_ERGAENZEN = ("/Game/MetaHumans/Common",)   # dort nichts überschreiben
ERLAUBT = ("/Game/MetaHumans/", "/Game/Ash/Characters/MetaHumans/", "/Game/Ash/Characters/Player/Kleidung/",
           "/Game/Ash/Characters/Player/Figur/", "/Game/Vendor/")   # Verweise nur in diese Wurzeln verfolgen, Rest = „außen“


def datei(pkg, wurzel):
    p = os.path.join(wurzel, pkg[len("/Game/"):])
    for ext in (".uasset", ".umap"):
        if os.path.exists(p + ext):
            return p + ext
    return None


def groesse(f):
    return sum(os.path.getsize(f[:-7] + e) for e in (".uasset", ".uexp", ".ubulk", ".uptnl") if os.path.exists(f[:-7] + e))


def pakete_in(ordner):
    out = []
    for wurzel, _, dateien in os.walk(os.path.join(QUELLE, ordner[len("/Game/"):])):
        for d in dateien:
            if d.endswith((".uasset", ".umap")):
                rel = os.path.relpath(os.path.join(wurzel, d), QUELLE).replace("\\", "/")
                out.append("/Game/" + rel.rsplit(".", 1)[0])
    return out


os.makedirs(AUSGABE, exist_ok=True)
kopieren = "--kopieren" in sys.argv
gesamt_neu, fremd = {}, {}
for zeile, ordner in ZEILEN.items():
    seeds = [p for o in ordner for p in (pakete_in(o) if datei(o, QUELLE) is None else [o])]
    seen, todo, fehlt, aussen = set(), list(seeds), [], set()
    while todo:
        pkg = todo.pop()
        if pkg in seen:
            continue
        if not pkg.startswith(ERLAUBT) or pkg.rsplit("/", 1)[-1] in AUSSCHLUSS:
            aussen.add(pkg)
            continue
        seen.add(pkg)
        f = datei(pkg, QUELLE)
        if f is None:
            fehlt.append(pkg)
            continue
        with open(f, "rb") as h:
            daten = h.read()
        for m in FREMD.findall(daten):
            fremd.setdefault(m.decode().rstrip("/"), set()).add(pkg)
        for m in PFAD.findall(daten):
            ref = m.decode().split(".")[0].rstrip("/")
            if ref != pkg and ref not in seen and not ref.endswith("_BuiltData"):
                todo.append(ref)
    vorhanden = sorted(p for p in seen if datei(p, QUELLE))
    neu = [p for p in vorhanden if not datei(p, ZIEL)]
    direkt = [p for p in neu if any(p.startswith(o + "/") or p == o for o in ordner)]
    huelle = [p for p in neu if p not in direkt]
    mb = sum(groesse(datei(p, QUELLE)) for p in neu) / 2**20
    print(f"U5-DEPS {zeile}: {len(seeds)} Pakete im Ordner, {len(vorhanden)} erreichbar, {len(neu)} fehlen in H:\\ASH ({mb:.0f} MB: {len(direkt)} im Ordner, {len(huelle)} Hülle), {len(fehlt)} Verweise ins Leere")
    with open(f"{AUSGABE}/{zeile.replace('/', '_')}.txt", "w", encoding="utf-8") as h:
        h.write("\n".join(neu) + "\n")
    with open(f"{AUSGABE}/{zeile.replace('/', '_')}_leer.txt", "w", encoding="utf-8") as h:
        h.write("\n".join(sorted(fehlt)) + "\n")
    for p in huelle:
        gesamt_neu.setdefault(p, []).append(zeile)
    for p in direkt:
        gesamt_neu.setdefault(p, []).append(zeile)

huelle_fremd = sorted(p for p in gesamt_neu if not any(p.startswith(o + "/") or p == o for z in ZEILEN.values() for o in z))
from collections import Counter
praefix = Counter("/".join(p.split("/")[:4]) for p in gesamt_neu)
print(f"U5-DEPS gesamt eindeutig: {len(gesamt_neu)} Pakete, {sum(groesse(datei(p, QUELLE)) for p in gesamt_neu) / 2**20:.0f} MB; je Wurzel: " + ", ".join(f"{k} {v}" for k, v in praefix.most_common()))
with open(f"{AUSGABE}/gesamt.txt", "w", encoding="utf-8") as h:
    h.write(chr(10).join(sorted(gesamt_neu)) + chr(10))
# verschiedene Plugin-Zielpfade und ob H:/ASH ein Gegenstück unter /Game/MetaHumans/Common hat
ziele = {}
for ref, von in fremd.items():
    pkg = ref.split(".")[0]
    if not pkg.startswith("/MetaHumanCharacter/"):
        continue
    gegen = "/Game/MetaHumans/Common" + pkg[len("/MetaHumanCharacter"):]
    ziele[pkg] = (datei(gegen, ZIEL) is not None, len(von))
print(f"U5-DEPS Plugin-Zielpfade: {len(ziele)}, davon mit Gegenstück in Common: {sum(1 for d, _ in ziele.values() if d)}")
for pkg, (da, n) in sorted(ziele.items()):
    print(f"  {pkg}  -> Common in H:/ASH vorhanden: {'ja' if da else 'NEIN'} ({n} Pakete)")
with open(f"{AUSGABE}/fremde_verweise.txt", "w", encoding="utf-8") as h:
    for ref in sorted(fremd):
        h.write(ref + chr(9) + ", ".join(sorted(fremd[ref])) + chr(10))
# Welche Pakete brauchen Plugin-Pfade ohne Gegenstück?
nein_pakete = set()
for ref, von in fremd.items():
    pkg = ref.split(".")[0]
    if pkg in ziele and not ziele[pkg][0]:
        nein_pakete |= von
print(f"U5-DEPS Pakete, die Plugin-Pfade ohne Gegenstück brauchen: {len(nein_pakete)}; je Ordner: "
      + ", ".join(f"{k} {v}" for k, v in Counter("/".join(p.split("/")[:5]) for p in nein_pakete).most_common()))
with open(f"{AUSGABE}/brauchen_plugin.txt", "w", encoding="utf-8") as h:
    h.write(chr(10).join(sorted(nein_pakete)) + chr(10))
# Option b: Hülle der fehlenden Plugin-Pfade innerhalb des Plugin-Inhalts
PLUGIN = "G:/Unreal Engine/UE_5.8/Engine/Plugins/MetaHuman/MetaHumanCharacter/Content"
PF = re.compile(rb"/MetaHumanCharacter/[A-Za-z0-9_\-./]+")
def pdatei(pkg):
    q = os.path.join(PLUGIN, pkg[len("/MetaHumanCharacter/"):]) + ".uasset"
    return q if os.path.exists(q) else None
pseen, ptodo, pfehlt = set(), [k for k, (d, _) in ziele.items() if not d], []
while ptodo:
    pkg = ptodo.pop()
    if pkg in pseen:
        continue
    pseen.add(pkg)
    fl = pdatei(pkg)
    if not fl:
        pfehlt.append(pkg)
        continue
    with open(fl, "rb") as h:
        for m in PF.findall(h.read()):
            r = m.decode().split(".")[0].rstrip("/")
            if r != pkg and r not in pseen:
                ptodo.append(r)
pmb = sum(groesse(pdatei(p)) for p in pseen if pdatei(p)) / 2**20
print(f"U5-DEPS Option b (Plugin-Inhalt nach Common kopieren): {len(pseen) - len(pfehlt)} Pakete, {pmb:.0f} MB; {len(pfehlt)} ohne Datei (Ordner/Fehlalarm): {pfehlt[:6]}")

if kopieren:
    ohne_plugin = "--ohne-plugin-bedarf" in sys.argv   # Pakete mit Plugin-Pfaden ohne Gegenstück zurückstellen
    n = 0
    kopiert, ergaenzt_common = [], []
    for p in sorted(gesamt_neu):
        if ohne_plugin and p in nein_pakete:
            continue
        f = datei(p, QUELLE)
        for e in (".uasset", ".uexp", ".ubulk", ".uptnl"):
            q = f[:-7] + e
            if not os.path.exists(q):
                continue
            z = os.path.join(ZIEL, os.path.relpath(q, QUELLE))
            if os.path.exists(z) and any(p.startswith(o + "/") for o in NUR_ERGAENZEN):
                continue
            os.makedirs(os.path.dirname(z), exist_ok=True)
            shutil.copy2(q, z)
            n += 1
            kopiert.append(z)
            if p.startswith(NUR_ERGAENZEN):
                ergaenzt_common.append(p)
    with open(f"{AUSGABE}/kopiert.txt", "a", encoding="utf-8") as h:
        h.write(chr(10).join(kopiert) + chr(10))
    print(f"U5-DEPS KOPIERT {n} Dateien nach {ZIEL} (Liste {AUSGABE}/kopiert.txt); in Common ergänzt: {len(set(ergaenzt_common))} Pakete")
    for p in sorted(set(ergaenzt_common))[:80]:
        print("  Common +", p)
