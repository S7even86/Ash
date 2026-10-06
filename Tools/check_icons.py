# Prüfung Asset-Leiter Stufe 1, Symbole (Tools/render_icons.py + Tools/ash_tables/apply_icons.py): jede getauschte Zeile
# (Block A: Tools/ash_tables/ash_meshes.csv, Block B: Tools/building_meshes_plan.py) zeigt in DT_Items (und bei Bauobjekten in
# DT_BuildingObjects) ein eigenes Symbol /Game/Ash/UI/Icons/T_AshIcon_<Zeile>, 256×256, UI-Gruppe, sRGB, ohne Mipmaps.
# Aufruf: ue_remote.py "G:/Game/Tools/check_icons.py"   (Editor offen; kein Play nötig)
import csv
import io
import unreal

TAG = "ASH-ICONCHECK"
exec(open("G:/Game/Tools/building_meshes_plan.py", encoding="utf-8").read())
ICONS = "/Game/Ash/UI/Icons/"
eal = unreal.EditorAssetLibrary
rows_a = [r["row"] for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_meshes.csv", encoding="utf-8"))]
rows_b = list(PLAN.keys())
errs = []


def err(t):
    errs.append(t)
    print(f"{TAG} FEHLER {t}")


def table(name):
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/" + name)
    return {r["---"]: r for r in csv.DictReader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)))}


items, buildings = table("DT_Items"), table("DT_BuildingObjects")
for row in rows_a + rows_b:
    path = ICONS + "T_AshIcon_" + row
    ref = "/Script/Engine.Texture2D'" + path + ".T_AshIcon_" + row + "'"
    if not eal.does_asset_exist(path):
        err(f"{row}: Symbol {path.split('/')[-1]} fehlt")
    else:
        t = unreal.load_asset(path)
        if (t.blueprint_get_size_x(), t.blueprint_get_size_y()) != (256, 256):
            err(f"{row}: Symbol {t.blueprint_get_size_x()}×{t.blueprint_get_size_y()} statt 256×256")
        if t.get_editor_property("lod_group") != unreal.TextureGroup.TEXTUREGROUP_UI or not t.get_editor_property("srgb"):
            err(f"{row}: Symbol nicht UI-Gruppe/sRGB")
        if t.get_editor_property("mip_gen_settings") != unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS:
            err(f"{row}: Symbol hat Mipmaps")
    if row in items and items[row]["Icon"] != ref:
        err(f"{row}: DT_Items Icon {items[row]['Icon'].split('/')[-1][:40]} statt T_AshIcon_{row}")
    if row in rows_b and buildings[row]["Icon"] != ref:
        err(f"{row}: DT_BuildingObjects Icon {buildings[row]['Icon'].split('/')[-1][:40]} statt T_AshIcon_{row}")
# Durchsicht 07.10. (Befund 4): die Rezeptliste zeigt DT_Blueprints.Icon/Name – jedes Rezept, dessen erstes Ergebnis eine
# getauschte Zeile ist, zeigt dasselbe Symbol; das Flaggen-Rezept heißt „Flagge“
import re as _re
bps = table("DT_Blueprints")
n_bp = 0
for name, r in bps.items():
    res = _re.findall(r'RowName="([^"]+)"', r["ResultItems"])
    if not res or res[0] not in rows_a + rows_b:
        continue
    n_bp += 1
    want = "/Script/Engine.Texture2D'" + ICONS + "T_AshIcon_" + res[0] + ".T_AshIcon_" + res[0] + "'"
    if r["Icon"] != want:
        err(f"Rezept {name}: Icon {r['Icon'].split('/')[-1][:40]} statt T_AshIcon_{res[0]}")
    if res[0] == "Building_Totem" and '"Flagge")' not in r["Name"]:
        err(f"Rezept {name} heißt nicht Flagge")
print(f"{TAG} {'PASSED' if not errs else 'FAILED'} ({len(errs)} Fehler, {len(rows_a) + len(rows_b)} Zeilen, {n_bp} Rezepte)")
