# Crafting Task 3: schreibt die Rezeptlisten (DT_CraftingLists, Spalte Blueprints) neu: jede Liste enthält danach genau ihre
# Start-Rezepte aus Tools/ash_tables/ash_recipe_info.csv, in der bisherigen Reihenfolge. Task 10: Start-Rezepte, die noch fehlen
# (neue Rezepte, z. B. Stroh), werden hinten angehängt – nur wenn es die Rezeptzeile in DT_Blueprints gibt, sonst Abbruch. Gesperrte (Beruf, Fund) und gestrichene
# (Raus) Rezepte verschwinden nur aus den Listen – Rezept- und Gegenstandszeilen bleiben. Vorher Sicherung der alten Tabelle
# nach Tools/ash_tables/backup/DT_CraftingLists_<Zeit>.csv. Alle anderen Spalten bleiben unverändert, sonst neu laden und abbrechen.
# Zurück: dieselbe Sicherung mit "restore <Datei>" einspielen.
# Aufruf im laufenden Editor (kein Play): <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/apply_crafting_lists.py [restore <Datei>]"
import csv
import io
import os
import sys
import time
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = unreal.DataTableFunctionLibrary
TAG = "ASH-CRAFTLISTS"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_CraftingLists")
src = LIB.export_data_table_to_csv_string(dt)


def revert(why):
    unreal.EditorLoadingAndSavingUtils.reload_packages([dt.get_outermost()], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
    raise RuntimeError(f"{TAG}: {why} – neu geladen, nichts gespeichert")


if len(sys.argv) > 2 and sys.argv[1] == "restore":
    data = open(sys.argv[2], encoding="utf-8").read()
    if not LIB.fill_data_table_from_csv_string(dt, data):
        revert("Wiederherstellen fehlgeschlagen")
    unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False)
    print(f"{TAG} wiederhergestellt aus {sys.argv[2]}, gespeichert")
else:
    os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
    backup = os.path.join(HERE, "backup", f"DT_CraftingLists_{time.strftime('%Y%m%d_%H%M%S')}.csv")
    open(backup, "w", encoding="utf-8", newline="").write(src)
    start = {}
    for r in csv.DictReader(open(os.path.join(HERE, "ash_recipe_info.csv"), encoding="utf-8")):
        if r["Unlock"] == "Start":
            for l in r["List"].split("/"):
                start.setdefault(l, []).append(r["Row"])
    recipes_live = {r["---"] for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(
        unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints"))))}
    BPS_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints.DT_Blueprints'"
    unknown = [l for l in start if l not in {r["---"] for r in csv.DictReader(io.StringIO(src))}]
    if unknown:
        raise RuntimeError(f"{TAG}: Listen aus ash_recipe_info.csv fehlen in DT_CraftingLists: {unknown}")
    header = next(csv.reader(io.StringIO(src)))
    before = list(csv.DictReader(io.StringIO(src)))
    rows, report = [], []
    for r in before:
        r = dict(r)
        entries = r["Blueprints"].strip()[1:-1]
        parts = [p for p in entries.split("),(") if p]
        parts = [p if p.startswith("(") else "(" + p for p in parts]
        parts = [p if p.endswith(")") else p + ")" for p in parts]
        keep = [p for p in parts if p.split('RowName="')[1].split('"')[0] in start.get(r["---"], [])]
        have = {p.split('RowName="')[1].split('"')[0] for p in keep}
        add = [x for x in dict.fromkeys(start.get(r["---"], [])) if x not in have]
        missing = [x for x in add if x not in recipes_live]
        if missing:
            raise RuntimeError(f"{TAG}: Start-Rezepte für {r['---']} fehlen in DT_Blueprints: {missing} (erst apply_recipes.py)")
        keep += [f'(DataTable="{BPS_REF}",RowName="{x}")' for x in add]
        report.append((r["---"], len(parts), len(keep), add))
        r["Blueprints"] = "(" + ",".join(keep) + ")"
        rows.append(r)
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    if not LIB.fill_data_table_from_csv_string(dt, buf.getvalue()):
        revert("Import fehlgeschlagen")
    after = list(csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(dt))))
    if len(after) != len(before):
        revert("Zeilenzahl geändert")
    for a, b in zip(after, before):
        if any(a[k] != b[k] for k in header if k != "Blueprints"):
            revert(f"andere Spalten der Zeile {b['---']} haben sich geändert")
    unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False)
    for name, n0, n1, add in report:
        print(f"{TAG} {name}: {n0} -> {n1} Rezepte" + (f" (+{len(add)}: {add})" if add else ""))
    print(f"{TAG} gespeichert; Sicherung {backup}")
