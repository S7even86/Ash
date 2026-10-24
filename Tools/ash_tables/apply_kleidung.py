# Kleidung (Plan docs/superpowers/plans/2026-10-25-kleidung.md, Aufgabe 0/3): Zuordnung Gegenstand -> sichtbares Modell am MetaHuman.
# Quelle: Tools/ash_tables/ash_kleidung.csv (row, slot, mesh, mask, material, note)
#   row      = Gegenstands-Zeile in DT_Items (z. B. Ash_Cloth_Leather_Body), wird Zeilenname in DT_AshKleidung
#   slot     = Body | Legs | Feet  (Bauteile AshCloth_Body/Legs/Feet; ESRPG-Slots Body/Pants/Feet)
#   mesh     = Skelett-Modell (/Game/...), mask = Ausblend-Maske in der Körper-UV (Texture2D, leer = weiß), material = eigene
#              Material-Instanz fürs Modell (leer = Material des Modells), note = nur für Menschen
# Ziel: Struktur S_AshKleidung (Glieder Slot:Name, Mesh:SoftObject SkeletalMesh, Mask:SoftObject Texture2D, Material:SoftObject
#   MaterialInterface – legt add_kleidung.mjs struktur an, hier entsteht nur die leere Struktur) und Tabelle DT_AshKleidung unter
#   /Game/Ash/Characters/Player/Kleidung. Gefüllt per fill_data_table_from_csv_string, die Tabelle wird jedes Mal ganz neu geschrieben
#   (Quelle der Wahrheit ist die CSV).
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/ash_tables/apply_kleidung.py [--dry] [--check]"
#   --dry:   zeigt je Zeile, was eingespielt würde, legt nichts an.
#   --check: prüft nur (Struktur hat alle Glieder, Modelle/Masken/Materialien vorhanden, Tabelle = CSV) -> ASH-KLEIDUNG PASSED/FAILED.
import csv
import os
import sys

import unreal

TAG = "ASH-KLEIDUNG"
HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = "/Game/Ash/Characters/Player/Kleidung"
STRUCT = f"{FOLDER}/S_AshKleidung"
TABLE = f"{FOLDER}/DT_AshKleidung"
SLOTS = ("Body", "Legs", "Feet")
COLUMNS = ("Slot", "Mesh", "Mask", "Material")
eal = unreal.EditorAssetLibrary
dry, check = "--dry" in sys.argv, "--check" in sys.argv

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")


def rows():
    out = list(csv.DictReader(open(os.path.join(HERE, "ash_kleidung.csv"), encoding="utf-8")))
    bad = [r["row"] for r in out if r["slot"] not in SLOTS or not r["mesh"].startswith("/Game/")]
    if bad:
        raise RuntimeError(f"{TAG}: Zeilen mit falschem slot oder mesh: {bad}")
    return out


def ref(path):
    """Soft-Verweis als Text für den CSV-Import; leer bleibt leer (= None)."""
    return f"{path}.{path.rsplit('/', 1)[1]}" if path else ""


def csv_text(rs):
    lines = ["---," + ",".join(COLUMNS)]
    for r in rs:
        lines.append(",".join([r["row"], r["slot"], ref(r["mesh"]), ref(r["mask"]), ref(r["material"])]))
    return "\n".join(lines) + "\n"


def missing_assets(rs):
    return [(r["row"], k, r[k]) for r in rs for k in ("mesh", "mask", "material") if r[k] and not eal.does_asset_exist(r[k])]


def table_matches(dt, rs):
    names = sorted(str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt))
    if names != sorted(r["row"] for r in rs):
        return False, f"Zeilen {names} ≠ CSV"
    live = unreal.DataTableFunctionLibrary.get_data_table_as_csv_string(dt) if hasattr(unreal.DataTableFunctionLibrary, "get_data_table_as_csv_string") else ""
    for r in rs:
        for k in ("mesh", "mask", "material"):
            if r[k] and live and r[k].rsplit("/", 1)[1] not in live:
                return False, f"{r['row']}: {k} {r[k]} nicht in der Tabelle"
    return True, "gleich"


rs = rows()
fehlt = missing_assets(rs)
if dry:
    for r in rs:
        print(f"{TAG} {r['row']}: {r['slot']} -> {r['mesh']} | Maske {r['mask'] or '-'} | Material {r['material'] or '-'}")
    print(f"{TAG} dry: {len(rs)} Zeilen, fehlende Dateien: {fehlt or 'keine'}")
    sys.exit(0)

struct = eal.load_asset(STRUCT) if eal.does_asset_exist(STRUCT) else None
dt = eal.load_asset(TABLE) if eal.does_asset_exist(TABLE) else None

if check:
    probleme = [f"fehlt: {m}" for m in fehlt]
    if struct is None:
        probleme.append("S_AshKleidung fehlt")
    if dt is None:
        probleme.append("DT_AshKleidung fehlt")
    else:
        cols = [str(c) for c in unreal.DataTableFunctionLibrary.get_data_table_column_export_names(dt)]
        if not set(COLUMNS) <= set(cols):
            probleme.append(f"Spalten {cols} ohne {COLUMNS}")
        ok, grund = table_matches(dt, rs)
        if not ok:
            probleme.append(grund)
    print(f"{TAG} {'FAILED: ' + '; '.join(probleme) if probleme else 'PASSED'}")
    sys.exit(0)

if fehlt:
    raise RuntimeError(f"{TAG}: Dateien fehlen (erst Umzug/Aufgabe 1): {fehlt}")
tools = unreal.AssetToolsHelpers.get_asset_tools()
if struct is None:
    struct = tools.create_asset("S_AshKleidung", FOLDER, unreal.UserDefinedStruct, unreal.StructureFactory())
    eal.save_loaded_asset(struct, only_if_is_dirty=False)
    print(f"{TAG} S_AshKleidung leer angelegt – jetzt `node Tools/add_kleidung.mjs struktur`, dann dieses Skript noch einmal")
    sys.exit(0)
if dt is None:
    fac = unreal.DataTableFactory()
    fac.set_editor_property("struct", struct)
    dt = tools.create_asset("DT_AshKleidung", FOLDER, unreal.DataTable, fac)
cols = [str(c) for c in unreal.DataTableFunctionLibrary.get_data_table_column_export_names(dt)]
if not set(COLUMNS) <= set(cols):
    raise RuntimeError(f"{TAG}: S_AshKleidung hat noch nicht alle Glieder ({cols}); erst add_kleidung.mjs struktur")
dt.modify()
if not unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, csv_text(rs)):
    raise RuntimeError(f"{TAG}: DT_AshKleidung nicht gefüllt")
eal.save_loaded_asset(dt, only_if_is_dirty=False)
ok, grund = table_matches(dt, rs)
print(f"{TAG} DT_AshKleidung: {len(unreal.DataTableFunctionLibrary.get_data_table_row_names(dt))} Zeilen, Abgleich {grund}")
