# Interface Task 3 (Paket 13): eigene Zustands-Symbole in ESRPG DT_StatusEffects – nur die Spalte Icon der drei Ash-Zeilen
# Ash_Cold -> T_AshIcon_UI_Kalt, Ash_Freezing -> T_AshIcon_UI_Erfrierend, Ash_Exhausted -> T_AshIcon_UI_Erschoepft (Symbole aus
# Task 1, Tools/archiv-altes-ash/render_ui_brushes.py; Anzeige im HUD als runde Zustands-Symbole rechts neben den Statuskreisen).
# Über CSV, nicht über die MCP-Tabellenwerkzeuge (die überschreiben bei Tabellen mit Spalte "Name" die Anzeigenamen). Vor dem
# Speichern wird geprüft, dass alle anderen Zeilen und Spalten unverändert sind; sonst wird nichts gespeichert.
# Sicherung der Tabelle als CSV: Ash/Saved/VendorBackup/2026-10-07-hud/DT_StatusEffects.csv (nur beim ersten Lauf).
# Reihenfolge: nach Tools/ash_tables/apply_paket6.py (das legt die Ash-Zeilen mit ESRPG-Symbolen an).
# Aufruf (Editor offen, kein Play): <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/apply_hud_icons.py --project Ash
# Änderung steht in docs/esrpg-changes.md.
import csv
import io
import os
import unreal

TAG = "ASH-HUDICONS"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
LIB = unreal.DataTableFunctionLibrary
PATH = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StatusEffects"
BACKUP = "G:/Game/Ash/Saved/VendorBackup/2026-10-07-hud"
ICONS = {"Ash_Cold": "Kalt", "Ash_Freezing": "Erfrierend", "Ash_Exhausted": "Erschoepft"}


def icon(name):
    n = f"T_AshIcon_UI_{name}"
    if not unreal.EditorAssetLibrary.does_asset_exist(f"/Game/Ash/UI/Icons/{n}"):
        raise RuntimeError(f"{TAG}: Symbol {n} fehlt")
    return f"/Script/Engine.Texture2D'/Game/Ash/UI/Icons/{n}.{n}'"


dt = unreal.load_asset(PATH)
src = LIB.export_data_table_to_csv_string(dt)
os.makedirs(BACKUP, exist_ok=True)
if not os.path.exists(f"{BACKUP}/DT_StatusEffects.csv"):
    open(f"{BACKUP}/DT_StatusEffects.csv", "w", encoding="utf-8", newline="").write(src)
    print(f"{TAG} Sicherung {BACKUP}/DT_StatusEffects.csv")
header = next(csv.reader(io.StringIO(src)))
before = {r["---"]: r for r in csv.DictReader(io.StringIO(src))}
missing = [k for k in ICONS if k not in before]
if missing:
    raise RuntimeError(f"{TAG}: Zeilen fehlen {missing} – erst Tools/ash_tables/apply_paket6.py")
rows = {k: dict(v) for k, v in before.items()}
changed = []
for row, name in ICONS.items():
    want = icon(name)
    if rows[row]["Icon"] != want:
        rows[row]["Icon"] = want
        changed.append(row)
if not changed:
    print(f"{TAG} schon gesetzt: {', '.join(ICONS)}")
else:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
    w.writeheader()
    w.writerows(rows.values())
    dt.modify()
    if not LIB.fill_data_table_from_csv_string(dt, buf.getvalue()):
        raise RuntimeError(f"{TAG}: Tabelle nicht gefüllt")
    after = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(dt)))}
    bad = [k for k in before if k not in ICONS and after.get(k) != before[k]]
    bad += [f"{k}.{c}" for k in ICONS for c in header if c != "Icon" and after[k][c] != before[k][c]]
    bad += [k for k in ICONS if after[k]["Icon"] != icon(ICONS[k])]
    if bad or set(after) != set(before):
        raise RuntimeError(f"{TAG}: unerwartete Änderung {bad[:6]} – NICHT gespeichert (Editor ohne Speichern schließen)")
    if not unreal.EditorAssetLibrary.save_loaded_asset(dt, only_if_is_dirty=False):
        raise RuntimeError(f"{TAG}: DT_StatusEffects nicht gespeichert")
    print(f"{TAG} Symbole gesetzt: {', '.join(f'{k} -> T_AshIcon_UI_{ICONS[k]}' for k in changed)}; {len(before) - len(ICONS)} andere Zeilen unverändert")
