# Einmalig (31.10., Ja von S7even): löscht die alte Zucht am Trog: Tabellenzeilen Ash_Zucht_*, Ash_Build_Zucht_*, Ash_Recipe_Zucht_* und die Klassen BP_AshZucht_<Art>. BP_AshZuchtBase bleibt, BP_AshStall erbt davon.
# Vor dem Löschen Sicherung nach Tools/ash_tables/backup; alle übrigen Zeilen müssen gleich bleiben. Aufruf: ue_remote.py "G:/Game/Tools/zucht_alt_loeschen.py" --project Ash --timeout 120   (kein Play)
import csv
import io
import os
import time
HERE = "G:/Game/Tools/ash_tables"
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))

TAG = "ASH-ALT"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
ZEIT = time.strftime("%Y%m%d_%H%M%S")
for name, vorsilbe in (("DT_BuildingObjects", "Ash_Zucht_"), ("DT_Items", "Ash_Build_Zucht_"), ("DT_Blueprints", "Ash_Recipe_Zucht_")):
    t = Table(name)
    weg = [k for k in t.rows if k.startswith(vorsilbe)]
    open(f"{HERE}/backup/{name}_ZuchtAlt_{ZEIT}.csv", "w", encoding="utf-8", newline="").write(LIB.export_data_table_to_csv_string(t.dt))
    for k in weg:
        del t.rows[k]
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
    print(TAG, name, "gelöscht", weg, "Zeilen", len(t.before), "->", len(nach))
for art in ("Huhn", "Schwein", "Rind", "Schaf", "Ziege"):
    print(TAG, art, unreal.EditorAssetLibrary.delete_asset(f"/Game/Ash/Systems/Farming/BP_AshZucht_{art}"))
