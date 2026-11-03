# Einmalig (03.11., zweiter Nachtest Bauteile, S7even: Kopfbänder und Pfeiler Variante 2 raus): löscht Wooden Brace, Brace Variant 2 und Pillar Variant 2
# (Stroh, Holz, Stein) aus DT_BuildingObjects, DT_Items und DT_Blueprints (Herstellen und Aufwerten). Vorher Listen und Kisten neu einspielen
# (apply_crafting_lists.py, apply_loot.py Ash_Debug_Bauteile_*), dann zeigt nichts mehr hierher. Klassen und Symbole bleiben auf der Platte (Löschliste an S7even);
# T_AshIcon_Ash_Build_Stone_Pillar2 nutzt auch der Stein-Zaunpfosten. Vor dem Löschen Sicherung nach Tools/ash_tables/backup; alle übrigen Zeilen bleiben gleich.
# Aufruf: ue_remote.py "G:/Game/Tools/ash_tables/kopfband_weg.py" --project Ash --timeout 120
import csv
import io
import os
import re
import time
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-KOPFBANDWEG"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
ZEIT = time.strftime("%Y%m%d_%H%M%S")
WEG = {"DT_BuildingObjects": ["Building_Ash_Prim_Pillar2", "Building_Ash_Holz_Pillar2", "Building_Ash_Stein_Pillar2", "Building_Ash_Holz_Brace", "Building_Ash_Holz_Brace2"],
       "DT_Items": ["Ash_Build_Prim_Pillar2", "Ash_Build_Pillar2", "Ash_Build_Stone_Pillar2", "Ash_Build_Brace", "Ash_Build_Brace2"],
       "DT_Blueprints": ["Ash_Recipe_Build_Prim_Pillar2", "Ash_Recipe_Build_Pillar2", "Ash_Recipe_Build_Stone_Pillar2", "Ash_Recipe_Build_Brace", "Ash_Recipe_Build_Brace2",
                         "Ash_Upgrade_Prim_Pillar2", "Ash_Upgrade_Holz_Pillar2"]}
# Zeilennamen der gestrichenen Teile, nicht das Symbol (das trägt der Stein-Zaunpfosten weiter)
MUSTER = re.compile(r"(?<!AshIcon_)\b(Building_Ash_(Prim|Holz|Stein)_|Ash_Build_(Prim_|Stone_)?|Ash_Recipe_Build_(Prim_|Stone_)?|Ash_Upgrade_(Prim|Holz)_)(Pillar2|Brace2?)\b")
for name, zeilen in WEG.items():
    t = Table(name)
    fehlt = [k for k in zeilen if k not in t.rows]
    if fehlt:
        raise RuntimeError(f"{TAG} {name}: fehlt {fehlt}")
    open(f"{HERE}/backup/{name}_Kopfband_{ZEIT}.csv", "w", encoding="utf-8", newline="").write(LIB.export_data_table_to_csv_string(t.dt))
    for k in zeilen:
        del t.rows[k]
    rest = [k for k, r in t.rows.items() if MUSTER.search(";".join(r.values()))]
    if rest:
        raise RuntimeError(f"{TAG} {name}: andere Zeilen zeigen noch auf die gestrichenen Teile: {rest}")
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
ar = unreal.AssetRegistryHelpers.get_asset_registry()
filt = unreal.ARFilter(package_paths=["/Game/EasySurvivalRPG/Blueprints/DataTables"], recursive_paths=True, class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "DataTable")])
rest = [str(d.package_name) for d in ar.get_assets(filt) if MUSTER.search(LIB.export_data_table_to_csv_string(unreal.load_asset(str(d.package_name))))]
print(TAG, "Tabellen mit Resten", rest)
print(TAG, "ungespeichert", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
