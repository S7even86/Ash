# ed67 Punkt 3: Alt-Zeilen (ESRPG) mit Jacken-Symbol in Kopf/Haende/Fuesse/Beine -> Symbol des passenden Platzes (Ash-Leder-Symbole)
import csv, io, unreal
csv.field_size_limit(10 ** 8)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
A = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
rows = list(csv.DictReader(io.StringIO(A))); kopf = list(rows[0].keys())
P = "/Game/Ash/UI/Icons/T_AshIcon_Ash_Cloth_Leather_%s.T_AshIcon_Ash_Cloth_Leather_%s"
def platz(n):
    l = n.lower()
    if l.endswith(("_head", "bandana_red", "bandana_yellow")): return "Head"
    if l.endswith("_hands"): return "Hands"
    if l.endswith(("_feet", "_boots")) or l == "ash_cloth_boots": return "Feet"
    if l.endswith(("_legs", "pants", "bluepants")): return "Legs"
    return None
g = []
for r in rows:
    if "T_Jacket_01" in r["Item Icon"]:
        p = platz(r["---"])
        if p:
            r["Item Icon"] = r["Item Icon"].replace("/Game/Ash/Shared/BaseAssets/Assets/Art/ItemIcons/T_Jacket_01.T_Jacket_01", P % (p, p)); g.append((r["---"], p))
print("Beispiel Format:", rows[0]["Item Icon"][:120])
print("gesetzt:", len(g), g)
out = io.StringIO(); w = csv.DictWriter(out, fieldnames=kopf, lineterminator="\n"); w.writeheader(); w.writerows(rows)
ok = unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
B = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
ra = list(csv.DictReader(io.StringIO(A))); rb = list(csv.DictReader(io.StringIO(B)))
diff = {}
for x, y in zip(ra, rb):
    for k in kopf:
        if x[k] != y.get(k): diff[k] = diff.get(k, 0) + 1
print("Import", ok, "Zeilen", len(ra), len(rb), "Abweichungen", diff)
open("H:/ASH/Saved/qa/ui67/dt_vorher.csv", "w", encoding="utf-8", newline="").write(A)
if set(diff) - {"Item Icon"} or diff.get("Item Icon", 0) != len(g):
    print("ABWEICHUNG -> zurueck", unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, A))
else:
    print("save", unreal.EditorAssetLibrary.save_loaded_asset(dt, False))
