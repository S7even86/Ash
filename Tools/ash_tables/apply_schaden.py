# Kapitel 8 (Schaden an einer Stelle, Entwurf docs/superpowers/specs/2026-11-02-schaden-eine-stelle-design.md §2): schreibt
# Tools/ash_tables/ash_schaden.csv ins Spiel. Ein Lauf, Ausgabe je Wert „geschrieben“ / „unverändert“, danach speichern.
#   waffe, bogen, werkzeug, kleidung -> DT_Items (EquipmentAttributes, MaxDurability) samt vorhandener _Gut/_Meister-Zeilen
#       (Faktoren aus den stufe-Zeilen, gerundet wie apply_quality.py). Kopiert keine ganzen Zeilen: Modell, Symbol, Name bleiben.
#       Armor der Kleidung erst, wenn kleidung,_Formel,Gemessen = 1 (schaden_gegenstaende in schaden_csv.py).
#   gegner (Ash_*), tier            -> DT_AshEnemyAttributes (Leben, Grundschaden); alle übrigen Zeilen bleiben (kein Neu-Füllen wie setup_bandits.py)
#   spieler                         -> DT_AttributesPresets Character_Player_Base
#   zustand (Tabellen-Zeilen)       -> DT_StatusEffects
#   bau                             -> DT_BuildingObjects MaxDurability der Hausteile (haltbarkeit() aus hausteile_plan.py)
#   gegner AC_*, feuer, pfeil, rohstoff (Stein/Kupfer) -> Blueprint-Standardwerte (CDO), wie die Erzeuger-Skripte
# Nicht hier, sondern mit dem jeweiligen Erzeuger-Skript (lesen ihre Zahlen ebenfalls aus ash_schaden.csv), Liste am Ende des Laufs:
#   Baum-Leben/Stücke/Fall (baum_setup.py werte), Kampf-Faktoren (kampf_setup.py werte, schwert_kampf.py werte),
#   Tier-Biss am Bauteil (create_tiere.py tiere), Schärfen-Treffer (setup_sharpen.py), Wehrlos-Schwelle (DSL add_bandit.mjs, nur geprüft).
# Sicherung der geänderten Tabellenzeilen nach backup/<Tabelle>_Schaden_<Zeit>.csv. Table.commit prüft die übrigen Zeilen.
# Danach: Tools/check_schaden.py (Editor-Teil) muss grün sein.
# Aufruf (Editor offen, kein Play, keine ungespeicherten Tabellen): ue_remote.py "G:/Game/Tools/ash_tables/apply_schaden.py [--dry]" --project Ash --timeout 300
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
# apply_slice.py bindet schaden_csv.py schon ein (schaden, schaden_bereich, schaden_gegenstaende, SCHADEN_ZEILEN, set_equip_attr)
TAG = "ASH-SCHADEN"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
schmutzig = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if "/DT_" in p.get_name()]
if schmutzig:   # Table.revert lädt bei Fehlern neu – ungespeicherte fremde Tabellenänderungen gingen verloren (CLAUDE.md)
    raise RuntimeError(f"{TAG}: ungespeicherte Tabellen {schmutzig} – erst klären, nichts geändert")
dry = "--dry" in sys.argv
stamp = time.strftime("%Y%m%d_%H%M%S")
zaehler = {"geschrieben": 0, "unverändert": 0}


def gleich(a, b):
    try:
        return abs(float(a) - float(b)) < 1e-4
    except (TypeError, ValueError):
        return a == b


def melde(ort, alt, neu):
    art = "unverändert" if gleich(alt, neu) else "geschrieben"
    zaehler[art] += 1
    if art == "geschrieben":
        print(f"{TAG} {art}: {ort} {alt} -> {neu}")
    return art == "geschrieben"


def tag_wert(cell, endung):
    """(voller Tag, Wert) des einzigen Kennzeichens in cell, dessen Name auf .<endung> endet, sonst (None, None)"""
    treffer = []
    rest = cell or ""
    while 'TagName="' in rest:
        rest = rest.split('TagName="', 1)[1]
        tag = rest.split('"')[0]
        if tag.endswith("." + endung) and "Value=" in rest:
            treffer.append((tag, rest.split("Value=", 1)[1].split(")")[0].split(",")[0]))
    if len(treffer) > 1:
        raise RuntimeError(f"{TAG}: {endung} mehrdeutig {treffer}")
    return treffer[0] if treffer else (None, None)


def sichern(t):
    if dry or not t.touched:
        return
    os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
    path = os.path.join(HERE, "backup", f"{t.name}_Schaden_{stamp}.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=t.header, lineterminator="\n")
        w.writeheader()
        w.writerows([t.before[k] for k in sorted(t.touched) if k in t.before])
    print(f"{TAG} Sicherung {path}")
    t.commit()


# ---------------------------------------------------------------- 1) Gegenstände -> DT_Items
items = Table("DT_Items")
WIRKUNG = ("Damage", "WoodcuttingDamage", "MiningDamage", "Armor")   # Kennwerte, die die Stufe vervielfacht (apply_quality.py EFFECT)
STUFEN = [("", 1.0, 1.0)] + [(s, schaden(s, "HaltbarkeitFaktor"), schaden(s, "WirkungFaktor")) for s in ("_Gut", "_Meister")]
for zeile, werte in schaden_gegenstaende().items():
    if zeile not in items.rows:
        raise RuntimeError(f"{TAG}: {zeile} fehlt in DT_Items – erst apply_items.py bzw. apply_slice.py")
    for suf, hf, wf in STUFEN:
        name = zeile + suf
        if name not in items.rows:
            continue
        row = dict(items.rows[name])
        for wert, zahl in werte.items():
            if wert == "MaxDurability":
                neu = round(zahl * hf) if suf else zahl
                if melde(f"DT_Items/{name}.MaxDurability", row["MaxDurability"], neu):
                    row["MaxDurability"] = f"{neu:.6f}"
            else:
                tag = "EasyRPG.Attributes.Base." + wert
                neu = round(zahl * (wf if wert in WIRKUNG else 1.0), 2)   # wie apply_quality.py EFFECT: CriticalDamage bleibt
                alt = tag_wert(row["EquipmentAttributes"], wert)[1] if f'"{tag}"' in row["EquipmentAttributes"] else "(fehlt)"
                if melde(f"DT_Items/{name}.{wert}", alt, neu):
                    row["EquipmentAttributes"] = set_equip_attr(row["EquipmentAttributes"], tag, neu)
        if row != items.before[name]:
            items.upsert(name, row)
sichern(items)

# ---------------------------------------------------------------- 2) Spieler -> DT_AttributesPresets, Zustände -> DT_StatusEffects
for tabelle, bereiche in (("DT_AttributesPresets", ("spieler",)), ("DT_StatusEffects", ("zustand",))):
    t = Table(tabelle)
    for b in bereiche:
        for zeile, werte in schaden_bereich(b).items():
            if zeile not in t.rows:
                if zeile.startswith("AC_"):
                    continue   # Bauteil-Werte (AC_AshSharpen) setzt das Erzeuger-Skript
                raise RuntimeError(f"{TAG}: {tabelle}/{zeile} fehlt")
            row = dict(t.rows[zeile])
            for wert, zahl in werte.items():
                endung = wert.split(".")[-1]
                spalten = [k for k in row if k != "---" and tag_wert(row[k], endung)[0]]
                if len(spalten) != 1:
                    raise RuntimeError(f"{TAG}: {tabelle}/{zeile}.{wert} in {len(spalten)} Spalten gefunden")
                tag, alt = tag_wert(row[spalten[0]], endung)
                if not tag.endswith(wert):
                    raise RuntimeError(f"{TAG}: {tabelle}/{zeile}: {tag} passt nicht zu {wert}")
                if melde(f"{tabelle}/{zeile}.{wert}", alt, zahl):
                    row[spalten[0]] = set_equip_attr(row[spalten[0]], tag, zahl)
            if row != t.before[zeile]:
                t.upsert(zeile, row)
    sichern(t)

# ---------------------------------------------------------------- 3) Hausteile -> DT_BuildingObjects
exec(open("G:/Game/Tools/hausteile_plan.py", encoding="utf-8").read())   # teile, bauzeile, haltbarkeit (HALTBAR aus ash_schaden.csv)
bo = Table("DT_BuildingObjects")
for f, s in teile():
    r = bauzeile(f, s)
    if r not in bo.rows:
        print(f"{TAG} WARNUNG DT_BuildingObjects/{r} fehlt – erst apply_hausteile.py")
        continue
    if melde(f"DT_BuildingObjects/{r}.MaxDurability", bo.rows[r]["MaxDurability"], haltbarkeit(f, s)):
        bo.upsert(r, {"MaxDurability": f"{haltbarkeit(f, s):.6f}"})
sichern(bo)

# ---------------------------------------------------------------- 4) Gegner und Tiere -> DT_AshEnemyAttributes (alle Zeilen bleiben)
ENEMY = "/Game/Ash/Characters/Enemies/DT_AshEnemyAttributes"
dt = unreal.load_asset(ENEMY)
vorher = json.loads(LIB.export_data_table_to_json_string(dt))
by = {r["Name"]: json.loads(json.dumps(r)) for r in vorher}
ziele = {z: w for z, w in schaden_bereich("gegner").items() if z.startswith("Ash_")}
ziele.update({f"Ash_{z}": {"MaxHealth": w["MaxHealth"]} for z, w in schaden_bereich("tier").items()})   # Biss: create_tiere.py
geaendert = []
for zeile, werte in ziele.items():
    if zeile not in by:
        print(f"{TAG} WARNUNG DT_AshEnemyAttributes/{zeile} fehlt – erst setup_bandits.py bzw. create_tiere.py tiere")
        continue
    for wert, zahl in werte.items():
        feld = by[zeile]["InitialAttributesMapped"][wert]
        if melde(f"DT_AshEnemyAttributes/{zeile}.{wert}", feld["Value"], zahl):
            feld["Value"] = zahl
            geaendert.append(zeile)
if geaendert and not dry:
    if not LIB.fill_data_table_from_json_string(dt, json.dumps(list(by.values()))):
        raise RuntimeError(f"{TAG}: DT_AshEnemyAttributes Import fehlgeschlagen")
    nachher = {r["Name"]: r for r in json.loads(LIB.export_data_table_to_json_string(dt))}
    fremd = [r["Name"] for r in vorher if r["Name"] not in geaendert and nachher.get(r["Name"]) != r]
    if fremd or len(nachher) != len(vorher):
        unreal.EditorLoadingAndSavingUtils.reload_packages([dt.get_outermost()], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
        raise RuntimeError(f"{TAG}: DT_AshEnemyAttributes Prüfung fehlgeschlagen ({fremd[:5]}, {len(vorher)} -> {len(nachher)}) – neu geladen")
    os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
    json.dump([r for r in vorher if r["Name"] in geaendert], open(os.path.join(HERE, "backup", f"DT_AshEnemyAttributes_Schaden_{stamp}.json"), "w", encoding="utf-8"), indent=1)
    save_checked(dt, "DT_AshEnemyAttributes")

# ---------------------------------------------------------------- 5) Blueprint-Standardwerte (CDO)
eal = unreal.EditorAssetLibrary
RES = "/Game/Ash/Items/Resources"
steine = sorted(a.split(".")[0] for a in eal.list_assets(RES, recursive=False) if a.split("/")[-1].startswith("BP_AshMine_Stone_"))
CDO = [("/Game/Ash/Systems/Combat/AC_AshWolf", "AC_AshWolf", ("BiteDamage", "FleeBelowHealth")),
       ("/Game/Ash/Systems/Combat/AC_AshBandit", "AC_AshBandit", ("ChargeDamage", "FleeBelowHealth")),   # WehrlosBelowHealth: DSL, nur geprüft
       ("/Game/Ash/Items/BP_AshCampfire", "BP_AshCampfire", ("FireDamagePerSecond", "FireDamageInterval")),
       ("/Game/Ash/Items/Arrow/BP_AshArrowProjectile", "BP_AshArrowProjectile", ("BreakChanceWorld", "BreakChanceCharacter")),
       (f"{RES}/BP_AshMine_Copper", "BP_AshMine_Copper", ("MaxDurability",))]
CDO += [(p, "BP_AshMine_Stone_*", ("MaxDurability",)) for p in steine]
for pfad, ziel, werte in CDO:
    bp = unreal.load_asset(pfad)
    if not bp:
        print(f"{TAG} WARNUNG {pfad} fehlt")
        continue
    cdo = unreal.get_default_object(bp.generated_class())
    neu = {w: schaden(ziel, w) for w in werte}
    pfeil_neu = False
    if ziel == "BP_AshArrowProjectile":   # Pfeil-Faktoren als zwei Listen (setup_arrow.py)
        fk = schaden_gruppe(ziel, "Faktor_")
        alt_namen = [str(n) for n in cdo.get_editor_property("ArrowNames")]
        alt_fak = list(cdo.get_editor_property("ArrowFactors"))
        if alt_namen != list(fk) or any(not gleich(a, b) for a, b in zip(alt_fak, fk.values())) or len(alt_fak) != len(fk):
            print(f"{TAG} geschrieben: {ziel}.ArrowFactors {dict(zip(alt_namen, alt_fak))} -> {fk}")
            zaehler["geschrieben"] += 1
            pfeil_neu = True
            if not dry:
                cdo.set_editor_property("ArrowNames", [unreal.Name(n) for n in fk])
                cdo.set_editor_property("ArrowFactors", list(fk.values()))
        else:
            zaehler["unverändert"] += 1
    if "MaxDurability" in neu:
        neu["Durability"] = neu["MaxDurability"]   # Rohstoff startet voll
    anders = {w: z for w, z in neu.items() if melde(f"{pfad.split('/')[-1]}.{w}", cdo.get_editor_property(w), z)}
    if not dry and (anders or pfeil_neu):
        for w, z in anders.items():
            cdo.set_editor_property(w, z)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        bp.modify()
        print(f"{TAG} {pfad.split('/')[-1]} gespeichert {eal.save_loaded_asset(bp, only_if_is_dirty=False)}")

print(f"{TAG} {'--dry, nichts gespeichert: ' if dry else ''}{zaehler['geschrieben']} geschrieben, {zaehler['unverändert']} unverändert")
print(f"{TAG} Danach (lesen ebenfalls ash_schaden.csv, nur wenn sich dort etwas geändert hat): baum_setup.py werte · kampf_setup.py werte · "
      f"schwert_kampf.py werte · create_tiere.py tiere (Biss) · setup_sharpen.py · dann Tools/check_schaden.py")
