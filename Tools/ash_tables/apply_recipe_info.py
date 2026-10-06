# Crafting Task 5: setzt in DT_Blueprints die Spalte Experience aller Rezepte auf 0 – Herstellen gibt nur noch Berufs-Erfahrung
# (Entscheidung S7even 05.10.; die Werte dafür stehen in Tools/ash_tables/ash_recipe_info.csv bzw. im Bauteil AC_AshProfessions).
# Alle anderen Spalten bleiben unverändert, sonst neu laden und abbrechen. Sicherung der alten Erfahrungswerte nach
# Tools/ash_tables/backup/DT_Blueprints_Experience_<Zeit>.csv (Zeile, Wert).
# Aufruf im laufenden Editor (kein Play): <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/apply_recipe_info.py
import csv
import io
import os
import time
import unreal

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = unreal.DataTableFunctionLibrary
TAG = "ASH-RECIPEINFO"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Blueprints")
src = LIB.export_data_table_to_csv_string(dt)
header = next(csv.reader(io.StringIO(src)))
before = list(csv.DictReader(io.StringIO(src)))
if "Experience" not in header:
    raise RuntimeError(f"{TAG}: Spalte Experience fehlt ({header})")
nonzero = [(r["---"], r["Experience"]) for r in before if float(r["Experience"]) != 0.0]
if not nonzero:
    print(f"{TAG} DT_Blueprints: alle {len(before)} Rezepte haben schon Erfahrung 0")
else:
    os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
    backup = os.path.join(HERE, "backup", f"DT_Blueprints_Experience_{time.strftime('%Y%m%d_%H%M%S')}.csv")
    with open(backup, "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows([("Row", "Experience")] + nonzero)
    rows = [dict(r, Experience="0.000000") for r in before]
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
    w.writeheader()
    w.writerows(rows)

    def revert(why):
        unreal.EditorLoadingAndSavingUtils.reload_packages([dt.get_outermost()], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
        raise RuntimeError(f"{TAG}: {why} – neu geladen, nichts gespeichert")

    if not LIB.fill_data_table_from_csv_string(dt, buf.getvalue()):
        revert("Import fehlgeschlagen")
    after = list(csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(dt))))
    if len(after) != len(before):
        revert("Zeilenzahl geändert")
    for a, b in zip(after, before):
        if any(a[k] != b[k] for k in header if k != "Experience"):
            revert(f"andere Spalten der Zeile {b['---']} haben sich geändert")
        if float(a["Experience"]) != 0.0:
            revert(f"Zeile {b['---']} hat noch Erfahrung")
    unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False)
    print(f"{TAG} DT_Blueprints: Erfahrung bei {len(nonzero)} von {len(before)} Rezepten auf 0 gesetzt, übrige Spalten unverändert, gespeichert; Sicherung {backup}")
