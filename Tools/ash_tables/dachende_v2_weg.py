# Einmalig (02.11., Handtest S7even: „von den dachabschluss braucht es variante 2 nicht, bitte aus allen ressourcenarten holz,stein stroh entfernen“):
# löscht Dachende links/rechts Variante 2 in allen drei Stufen aus DT_BuildingObjects, DT_Items und DT_Blueprints (Rezepte, Aufwerten). Vorher die Listen leeren:
# ue_remote.py "G:/Game/Tools/ash_tables/apply_streichen.py ash_dachv2_streichen.csv". Die Klassen BP_AshBuild_RoofEnd_L2/_R2 und die sechs Symbole blieben zunächst liegen, gelöscht am 02.11. nach Ja von S7even.
# Vor dem Löschen Sicherung nach Tools/ash_tables/backup; alle übrigen Zeilen müssen gleich bleiben. Aufruf: ue_remote.py "G:/Game/Tools/ash_tables/dachende_v2_weg.py" --project Ash --timeout 120
import csv
import io
import os
import re
import time
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-DACHV2"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
ZEIT = time.strftime("%Y%m%d_%H%M%S")
TEILE = ("RoofEnd_L2", "RoofEnd_R2")
WEG = {"DT_BuildingObjects": [f"Building_Ash_{s}_{t}" for s in ("Prim", "Holz", "Stein") for t in TEILE],
       "DT_Items": [f"Ash_Build_{v}{t}" for v in ("Prim_", "", "Stone_") for t in TEILE],
       "DT_Blueprints": [f"Ash_Recipe_Build_{v}{t}" for v in ("Prim_", "", "Stone_") for t in TEILE] + [f"Ash_Upgrade_{s}_{t}" for s in ("Prim", "Holz") for t in TEILE]}
MUSTER = re.compile(r"RoofEnd_[LR]2")
for name, zeilen in WEG.items():
    t = Table(name)
    fehlt = [k for k in zeilen if k not in t.rows]
    if fehlt:
        raise RuntimeError(f"{TAG} {name}: fehlt {fehlt}")
    open(f"{HERE}/backup/{name}_DachV2_{ZEIT}.csv", "w", encoding="utf-8", newline="").write(LIB.export_data_table_to_csv_string(t.dt))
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
