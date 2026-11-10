# Charakter-Erstellung (Plan docs/superpowers/plans/2026-10-25-charakter-erstellung-teil1.md, Aufgabe 0/1/2): Teile, Farben und
# Groom-Bindungen in die Listen des Bauteils AC_AshFigur einspielen (Muster apply_kleidung.py; Listen statt eigener Strukturen,
# weil Struktur-Glieder nur über die Oberfläche anlegbar sind).
# Quellen (Tools/ash_tables):
#   ash_figur_teile.csv     art,row,name_de,name_en,geschlecht,asset,reihenfolge   art ∈ Kopf/Haar/Bart/Brauen; asset leer = „keins“
#   ash_figur_farben.csv    art,row,name_de,name_en,hex,p1,p2                      art ∈ Hautton/Haarfarbe/Augenfarbe
#   ash_figur_bindungen.csv kopf,groom,binding                                     Bindung je Kopf × Groom
#   ash_figur_grooms.csv    kopf,groom,asset,materialien                           vom Creator an den Kopf angepasste Groom-Kopie (figur_grooms_build.py)
# Ziel: gleichlange Listen am Vorgabe-Objekt von AC_AshFigur:
#   TeileArt/TeileZeile (Name), TeileName (String, Deutsch), TeileGeschlecht (Name), TeileAsset (Object)
#   FarbenArt/FarbenZeile (Name), FarbenName (String), FarbenFarbe (LinearColor), FarbenP1/FarbenP2 (float)
#   BindKopf/BindGroom (Name), BindAsset (Object = Bindung), BindGroomAsset (Object = angepasste Groom-Kopie des Kopfes; leer = Groom aus TeileAsset)
# Feldfolge der Wahl (Index = Feld), gleichlautend in check_figur.py, add_figur.mjs, add_figur_menu.mjs:
FELDER = ["Kopf", "Hautton", "Haar", "Haarfarbe", "Bart", "Bartfarbe", "Brauen", "Augenfarbe", "Narbe", "Taetowierung", "Sommersprossen", "Alter", "Schmutz",
          "Taetowierung2", "Taetowierung3", "Tattoofarbe", "Tattoofarbe2", "Tattoofarbe3"]   # 27.10.: drei Tattoos, je eigene Farbe
# Material-Parameter (Aufgabe 3 Schritt 1 prüft die Namen am Haar-Material):
HAAR_PARAM = {"p1": "Melanin", "p2": "Redness"}
AUGEN_PARAM = {"p1": "Iris Primary Color Hue", "p2": "Iris Primary Color Value"}
HAUT_PARAM = "Basecolor Global Multiply Post-Bake"
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/ash_tables/apply_figur.py [--dry] [--check]"
#   --dry:   zeigt je Zeile, was eingespielt würde, ändert nichts (geht auch ohne Bauteil).
#   --check: prüft nur (Dateien vorhanden, Listen im Bauteil = CSV) -> ASH-FIGUR PASSED/FAILED.
import csv
import os
import sys

import unreal

TAG = "ASH-FIGUR"
HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = "/Game/Ash/Characters/Player/Figur"
AC = f"{FOLDER}/AC_AshFigur"
ARTEN_TEILE = ("Kopf", "Haar", "Bart", "Brauen", "Narbe", "Taetowierung", "Sommersprossen", "Alter", "Schmutz")  # Teil 2: Auflagen (asset = Maske, staerke)
ARTEN_FARBEN = ("Hautton", "Haarfarbe", "Augenfarbe", "Tattoofarbe")
eal = unreal.EditorAssetLibrary
dry, check = "--dry" in sys.argv, "--check" in sys.argv

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")


def lies(name):
    return list(csv.DictReader(open(os.path.join(HERE, name), encoding="utf-8")))


def hex_farbe(h):
    h = h.strip().lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    # sRGB -> linear, damit die Kachel im Fenster so aussieht wie der Hex-Wert
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return unreal.LinearColor(lin(r), lin(g), lin(b), 1.0)


teile = sorted(lies("ash_figur_teile.csv"), key=lambda r: (ARTEN_TEILE.index(r["art"]), int(r["reihenfolge"] or 0)))
farben = lies("ash_figur_farben.csv")
bind = lies("ash_figur_bindungen.csv")
grooms_kopf = {(g["kopf"], g["groom"]): g["asset"] for g in lies("ash_figur_grooms.csv")} if os.path.exists(os.path.join(HERE, "ash_figur_grooms.csv")) else {}
# H:\ASH (10.11.): die Plugin-Grooms (/MetaHumanCharacter/…) gibt es dort nicht; als Grundlage dient die K1-Kopie aus ash_figur_grooms.csv
# (Anwenden nimmt ohnehin BindGroomAsset je Kopf, TeileAsset ist nur der Rückfall).
for r in teile:
    if r["asset"].startswith("/MetaHumanCharacter/") and not eal.does_asset_exist(r["asset"]):
        ersatz = grooms_kopf.get(("Kopf_K1", r["row"]), "")
        print(f"{TAG} {r['row']}: Plugin-Groom fehlt -> {ersatz or 'leer'}")
        r["asset"] = ersatz
bad = [r["row"] for r in teile if r["art"] not in ARTEN_TEILE or r["geschlecht"] not in ("M", "F", "MF")]
bad += [r["row"] for r in farben if r["art"] not in ARTEN_FARBEN]
if bad:
    raise RuntimeError(f"{TAG}: Zeilen mit falscher art/geschlecht: {bad}")
zeilen_teile = {r["row"] for r in teile}
# "Wimpern" ist keine Teile-Zeile: feste Wimpern je Kopf aus dem Kopf-Bake (AC_AshFigur.Anwenden sucht "<Kopf>+Wimpern")
bad = [(b["kopf"], b["groom"]) for b in bind if b["kopf"] not in zeilen_teile or (b["groom"] not in zeilen_teile and b["groom"] != "Wimpern")]
if bad:
    raise RuntimeError(f"{TAG}: Bindungen mit unbekannten Zeilen: {bad}")
fehlt = [(r["row"], r["asset"]) for r in teile if r["asset"] and not eal.does_asset_exist(r["asset"])]
fehlt += [(r["row"], r["material"]) for r in teile if r.get("material") and not eal.does_asset_exist(r["material"])]
fehlt += [(f"{b['kopf']}×{b['groom']}", b["binding"]) for b in bind if not eal.does_asset_exist(b["binding"])]
fehlt += [(f"{k}×{g}", a) for (k, g), a in grooms_kopf.items() if not eal.does_asset_exist(a)]

if dry:
    for r in teile:
        print(f"{TAG} {r['art']:6} {r['row']:22} {r['name_de']:16} {r['geschlecht']:2} -> {r['asset'] or '-'}")
    for r in farben:
        print(f"{TAG} {r['art']:10} {r['row']:22} {r['name_de']:12} {r['hex']} p1={r['p1']} p2={r['p2']}")
    for b in bind:
        print(f"{TAG} Bindung {b['kopf']} × {b['groom']} -> {b['binding']}")
    print(f"{TAG} dry: {len(teile)} Teile, {len(farben)} Farben, {len(bind)} Bindungen, fehlende Dateien: {fehlt or 'keine'}")
    sys.exit(0)

bp = eal.load_asset(AC) if eal.does_asset_exist(AC) else None
if bp is None:
    print(f"{TAG} {'FAILED: ' if check else ''}AC_AshFigur fehlt – erst setup_combat_components.py AC_AshFigur und add_figur.mjs vars")
    sys.exit(0 if check else 1)
cdo = unreal.get_default_object(bp.generated_class())
soll = {
    "TeileArt": [r["art"] for r in teile],
    "TeileZeile": [r["row"] for r in teile],
    "TeileName": [r["name_de"] for r in teile],
    "TeileGeschlecht": [r["geschlecht"] for r in teile],
    "TeileAsset": [r["asset"] for r in teile],
    "TeileStaerke": [float(r.get("staerke") or 0.0) for r in teile],
    "TeileMaterial": [r.get("material", "") for r in teile],
    "FarbenArt": [r["art"] for r in farben],
    "FarbenZeile": [r["row"] for r in farben],
    "FarbenName": [r["name_de"] for r in farben],
    "FarbenP1": [float(r["p1"]) for r in farben],
    "FarbenP2": [float(r["p2"]) for r in farben],
    "BindKopf": [b["kopf"] for b in bind],
    "BindGroom": [b["groom"] for b in bind],
    "BindAsset": [b["binding"] for b in bind],
    "BindGroomAsset": [grooms_kopf.get((b["kopf"], b["groom"]), "") for b in bind],
    "BindSchluessel": [f"{b['kopf']}+{b['groom']}" for b in bind],
    # geordnete Zeilen je Art: Index 0 = Standardfigur; die Indizes werden in ESRPGs vier Anpassungszahlen gepackt
    # (HairTypeIndex = Haar*100+Haarfarbe, HairColorIndex = Bart*100+Bartfarbe, PantsColorIndex = Brauen*100+Augen, SkinColorIndex = Kopf*100+Hautton)
    "KopfZeilen": [r["row"] for r in teile if r["art"] == "Kopf"],
    "HaarZeilen": [r["row"] for r in teile if r["art"] == "Haar"],
    "BartZeilen": [r["row"] for r in teile if r["art"] == "Bart"],
    "BrauenZeilen": [r["row"] for r in teile if r["art"] == "Brauen"],
    "HauttonZeilen": [r["row"] for r in farben if r["art"] == "Hautton"],
    "HaarfarbeZeilen": [r["row"] for r in farben if r["art"] == "Haarfarbe"],
    "AugenZeilen": [r["row"] for r in farben if r["art"] == "Augenfarbe"],
    # Teil 2 (Felder 8–12 der Wahl)
    "NarbeZeilen": [r["row"] for r in teile if r["art"] == "Narbe"],
    "TaetowierungZeilen": [r["row"] for r in teile if r["art"] == "Taetowierung"],
    "SommersprossenZeilen": [r["row"] for r in teile if r["art"] == "Sommersprossen"],
    "AlterZeilen": [r["row"] for r in teile if r["art"] == "Alter"],
    "SchmutzZeilen": [r["row"] for r in teile if r["art"] == "Schmutz"],
    "TattoofarbeZeilen": [r["row"] for r in farben if r["art"] == "Tattoofarbe"],   # 27.10.
}
farbwerte = [hex_farbe(r["hex"]) for r in farben]


def ist(name):
    v = cdo.get_editor_property(name)
    out = []
    for x in v:
        if hasattr(x, "get_path_name"):
            out.append(x.get_path_name().split(".")[0])
        elif isinstance(x, float):
            out.append(round(x, 4))
        else:
            out.append(str(x) if x is not None else "")
    return out


def gleich(k):
    a, b = ist(k), soll[k]
    if k in ("FarbenP1", "FarbenP2", "TeileStaerke"):
        return [round(x, 4) for x in b] == a
    return a == b


if check:
    probleme = [f"fehlt: {m}" for m in fehlt]
    for k in soll:
        try:
            if not gleich(k):
                probleme.append(f"{k}: {ist(k)[:6]}… ≠ CSV")
        except Exception as e:
            probleme.append(f"{k}: {str(e)[:60]}")
    try:
        fv = cdo.get_editor_property("FarbenFarbe")
        if len(fv) != len(farbwerte) or any(abs(a.r - b.r) + abs(a.g - b.g) + abs(a.b - b.b) > 0.01 for a, b in zip(fv, farbwerte)):
            probleme.append("FarbenFarbe ≠ CSV")
    except Exception as e:
        probleme.append(f"FarbenFarbe: {str(e)[:60]}")
    print(f"{TAG} {'FAILED: ' + '; '.join(probleme) if probleme else 'PASSED'}")
    sys.exit(0)

if fehlt:
    raise RuntimeError(f"{TAG}: Dateien fehlen: {fehlt}")
bp.modify()
for k in ("TeileArt", "TeileZeile", "TeileGeschlecht", "FarbenArt", "FarbenZeile", "BindKopf", "BindGroom", "BindSchluessel", "KopfZeilen", "HaarZeilen", "BartZeilen", "BrauenZeilen", "HauttonZeilen", "HaarfarbeZeilen", "AugenZeilen", "NarbeZeilen", "TaetowierungZeilen", "SommersprossenZeilen", "AlterZeilen", "SchmutzZeilen", "TattoofarbeZeilen"):
    cdo.set_editor_property(k, [unreal.Name(x) for x in soll[k]])
for k in ("TeileName", "FarbenName"):
    cdo.set_editor_property(k, list(soll[k]))
for k in ("FarbenP1", "FarbenP2", "TeileStaerke"):
    cdo.set_editor_property(k, list(soll[k]))
for k in ("TeileAsset", "TeileMaterial", "BindAsset", "BindGroomAsset"):
    cdo.set_editor_property(k, [eal.load_asset(x) if x else None for x in soll[k]])
cdo.set_editor_property("FarbenFarbe", farbwerte)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
eal.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} AC_AshFigur: {len(teile)} Teile, {len(farben)} Farben, {len(bind)} Bindungen eingespielt; Abgleich",
      "gleich" if all(gleich(k) for k in soll) else "ABWEICHUNG")
