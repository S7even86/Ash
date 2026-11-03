# Einmalig (03.11., Handtest Bauteile Punkt 8, S7even: Strohbüschel komplett entfernen): löscht Thatch Clump 1 bis 3 aus DT_BuildingObjects, DT_Items und DT_Blueprints.
# Vorher die Listen leeren: ue_remote.py "G:/Game/Tools/ash_tables/apply_streichen.py ash_strohbueschel_streichen.csv". Klassen BP_AshBuild_ThatchClump1–3 und Symbole bleiben auf der Platte (Löschliste an S7even).
# Vor dem Löschen Sicherung nach Tools/ash_tables/backup; alle übrigen Zeilen müssen gleich bleiben. Aufruf: ue_remote.py "G:/Game/Tools/ash_tables/strohbueschel_weg.py" --project Ash --timeout 120
import csv
import io
import os
import re
import time
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-STROHBUESCHEL"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
ZEIT = time.strftime("%Y%m%d_%H%M%S")
TEILE = ("ThatchClump1", "ThatchClump2", "ThatchClump3")
WEG = {"DT_BuildingObjects": [f"Building_Ash_Prim_{t}" for t in TEILE],
       "DT_Items": [f"Ash_Build_Prim_{t}" for t in TEILE],
       "DT_Blueprints": [f"Ash_Recipe_Build_Prim_{t}" for t in TEILE]}
MUSTER = re.compile(r"ThatchClump[123]")
for name, zeilen in WEG.items():
    t = Table(name)
    fehlt = [k for k in zeilen if k not in t.rows]
    if fehlt:
        raise RuntimeError(f"{TAG} {name}: fehlt {fehlt}")
    open(f"{HERE}/backup/{name}_Strohbueschel_{ZEIT}.csv", "w", encoding="utf-8", newline="").write(LIB.export_data_table_to_csv_string(t.dt))
    for k in zeilen:
        del t.rows[k]
    rest = [k for k, r in t.rows.items() if MUSTER.search(";".join(r.values()))]
    if rest:
        raise RuntimeError(f"{TAG} {name}: andere Zeilen zeigen noch auf die Variante: {rest}")
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=t.header, lineterminator="\n")
    w.writeheader()
    w.writerows(t.rows.values())
    if not LIB.fill_data_table_from_csv_string(t.dt, buf.getvalue()):
        t.revert("Import fehlgeschlagen")
    nach = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(t.dt)))}
    if nach != t.rows:
        t.revert("Prüfung fehlgeschlagen: andere Zeilen verändert")
    save_checked(t.dt, name)
    print(TAG, name, "gelöscht", zeilen, "Zeilen", len(t.before), "->", len(nach))
# Kontrolle über alle Tabellen des Ordners
ar = unreal.AssetRegistryHelpers.get_asset_registry()
filt = unreal.ARFilter(package_paths=["/Game/EasySurvivalRPG/Blueprints/DataTables"], recursive_paths=True, class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "DataTable")])
rest = [str(d.package_name) for d in ar.get_assets(filt) if MUSTER.search(LIB.export_data_table_to_csv_string(unreal.load_asset(str(d.package_name))))]
print(TAG, "Tabellen mit Resten", rest)
print(TAG, "ungespeichert", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
