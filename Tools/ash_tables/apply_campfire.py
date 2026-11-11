# Bautabelle: neu gebaute Lagerfeuer sind BP_AshCampfire (Kind von BP_Building_Campfire mit Feuerschaden, 03.10.2026,
# Tools/archiv-altes-ash/setup_ash_campfire.py). Nur die Spalte „Class“ der Zeile Building_Campfire ändert sich (wie beim Bett, apply_paket6.py).
# Über CSV; vor dem Speichern wird geprüft, dass alle anderen Zeilen unverändert sind. Änderung → docs/esrpg-changes.md.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/ash_tables/apply_campfire.py   (Editor offen, kein Play)
import csv
import io
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-CAMPFIRETAB: Play läuft – erst beenden")
LIB = unreal.DataTableFunctionLibrary
NEW = "/Script/Engine.BlueprintGeneratedClass'/Game/Ash/Items/BP_AshCampfire.BP_AshCampfire_C'"
dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
src = LIB.export_data_table_to_csv_string(dt)
header = next(csv.reader(io.StringIO(src)))
before = {r["---"]: r for r in csv.DictReader(io.StringIO(src))}
rows = {k: dict(v) for k, v in before.items()}
print("ASH-CAMPFIRETAB Klasse vorher:", rows["Building_Campfire"]["Class"].split(".")[-1])
rows["Building_Campfire"]["Class"] = NEW
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
w.writeheader()
w.writerows(rows.values())
if not LIB.fill_data_table_from_csv_string(dt, buf.getvalue()):
    raise RuntimeError("ASH-CAMPFIRETAB: Import fehlgeschlagen")
after = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(dt)))}
changed = [k for k, v in before.items() if k != "Building_Campfire" and after.get(k) != v]
if changed or len(after) != len(before):
    unreal.EditorLoadingAndSavingUtils.reload_packages([dt.get_outermost()], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
    raise RuntimeError(f"ASH-CAMPFIRETAB: andere Zeilen verändert {changed[:5]} – Tabelle neu geladen, nichts gespeichert")
dt.modify()
unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False)
print("ASH-CAMPFIRETAB Klasse jetzt:", after["Building_Campfire"]["Class"].split(".")[-1], f"– {len(after) - 1} andere Zeilen unverändert, gespeichert")
