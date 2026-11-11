# Kapitel 15 Farming (Plan docs/superpowers/plans/2026-10-28-farming.md, Aufgaben 4 und 6): hängt die Farming-Zeilen der Bau-Tabelle
# auf die Ash-Klassen (Tools/archiv-altes-ash/farming_klassen.py) um, setzt die Gießkanne auf 20 Güsse und nimmt sie in die Wasserbehälter von
# AC_AshWater auf (E halten am Wasser füllt sie). Alle übrigen Spalten und Zeilen bleiben; Sicherung backup/DT_*_Farming_<Zeit>.csv.
# Aufruf im laufenden Editor: ue_remote.py "G:/Game/Tools/ash_tables/apply_farming.py [--dry]"
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_farming: Play läuft")
dry = "--dry" in sys.argv
DIR = "/Game/Ash/Systems/Farming"
KLASSEN = {f"Building_Farming_CropPlot_{g}": f"BP_AshCropPlot_{g}" for g in ("Small", "Medium", "Large")}
KLASSEN.update({f"Building_Farming_Plant_{s}": f"BP_AshPlant_{s}" for s in ("Beet", "Cabbage", "Pepper", "Corn", "Pumpkin")})
KLASSEN["Building_CompostBin"] = "BP_AshCompostBin"
CHARGES = 20


def sichern(t, zeilen):
    os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
    path = os.path.join(HERE, "backup", f"{t.name}_Farming_{time.strftime('%Y%m%d_%H%M%S')}.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=t.header, lineterminator="\n")
        w.writeheader()
        w.writerows([t.before[z] for z in zeilen])
    print(f"ASH Sicherung {path}")


bo = Table("DT_BuildingObjects")
geaendert = []
for zeile, klasse in KLASSEN.items():
    if zeile not in bo.before:
        raise RuntimeError(f"ASH apply_farming: Zeile {zeile} fehlt")
    if not unreal.EditorAssetLibrary.does_asset_exist(f"{DIR}/{klasse}"):
        raise RuntimeError(f"ASH apply_farming: Klasse {klasse} fehlt (erst farming_klassen.py)")
    neu = f"/Script/Engine.BlueprintGeneratedClass'{DIR}/{klasse}.{klasse}_C'"
    if bo.before[zeile]["Class"] != neu:
        print(f"ASH apply_farming {zeile}: {bo.before[zeile]['Class'][-60:]} -> {klasse}")
        geaendert.append(zeile)
        bo.upsert(zeile, {"Class": neu})

items = Table("DT_Items")
kanne = items.before["Usable_WateringCan"]
kanne_neu = float(kanne["MaxCharges"] or 0) != CHARGES
if kanne_neu:
    print(f"ASH apply_farming Usable_WateringCan MaxCharges {kanne['MaxCharges']} -> {CHARGES}")
    items.upsert("Usable_WateringCan", {"MaxCharges": str(CHARGES)})

water = unreal.load_asset("/Game/Ash/Systems/Water/AC_AshWater")
wcdo = unreal.get_default_object(water.generated_class())
ids = [str(x) for x in wcdo.get_editor_property("ContainerIDs")]
water_neu = "Usable_WateringCan" not in ids
print(f"ASH apply_farming AC_AshWater ContainerIDs {ids}{' + Usable_WateringCan' if water_neu else ''}")

if dry:
    print(f"ASH apply_farming: --dry, {len(geaendert)} Bau-Zeilen, Kanne {kanne_neu}, Wasser {water_neu} – nichts eingespielt")
    raise SystemExit(0)
if geaendert:
    sichern(bo, geaendert)
    bo.commit()
if kanne_neu:
    sichern(items, ["Usable_WateringCan"])
    items.commit()
if water_neu:
    wcdo.set_editor_property("ContainerIDs", [unreal.Name(x) for x in ids + ["Usable_WateringCan"]])
    unreal.BlueprintEditorLibrary.compile_blueprint(water)
    unreal.EditorAssetLibrary.save_loaded_asset(water, only_if_is_dirty=False)
    print("ASH AC_AshWater gespeichert")
print("ASH apply_farming fertig")
