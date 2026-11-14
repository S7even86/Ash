# ed64 Befund 7: DT_ItemData Spalte Name = Zeilenname (alle 589; vor 12.11. Anzeigenamen wie "Cloth Cap"). Anzeigenamen aus dem Abzug
# H:/ASH/Saved/m0/ist/DT_ItemData.csv zurueck (Rezeptnamen/Zutaten/Inventar suchen src:<Name> in ST_AshUI). Rundlauf-Pruefung, sonst zurueck.
import csv, io, unreal
csv.field_size_limit(10 ** 8)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play laeuft")
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
A = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
rows = list(csv.DictReader(io.StringIO(A)))
snap = {r["---"]: r["Name"] for r in csv.DictReader(open("H:/ASH/Saved/m0/ist/DT_ItemData.csv", encoding="utf-8-sig", newline=""))}
kopf = list(rows[0].keys())
n_neu = 0
for r in rows:
    s = snap.get(r["---"])
    if s and r["Name"] == r["---"] and s != r["Name"]:
        r["Name"] = s; n_neu += 1
out = io.StringIO(); w = csv.DictWriter(out, fieldnames=kopf, lineterminator="\n"); w.writeheader(); w.writerows(rows)
print("Namen zu setzen:", n_neu, "von", len(rows))
ok = unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
print("Import:", ok)
B = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
rb = list(csv.DictReader(io.StringIO(B)))
diff = {}
if len(rb) != len(rows) and len(rb) != len(list(csv.DictReader(io.StringIO(A)))):
    diff["__anzahl__"] = len(rb)
ra = list(csv.DictReader(io.StringIO(A)))
for x, y in zip(ra, rb):
    for k in kopf:
        if k != "Name" and x[k] != y.get(k): diff[k] = diff.get(k, 0) + 1
    if x["---"] != y["---"]: diff["__reihenfolge__"] = diff.get("__reihenfolge__", 0) + 1
print("Abweichungen ausser Name:", diff, "Zeilen", len(ra), len(rb))
nm = {y["---"]: y["Name"] for y in rb}
print("Beispiele:", nm.get("Cap"), "|", nm.get("Ash_Pickaxe_Stone"), "|", nm.get("ClothShirt"), "| gleich Zeilenname noch:", sum(1 for k, v in nm.items() if k == v))
if diff:
    print("ABWEICHUNG -> zurueck")
    print("zurueck:", unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, A))
else:
    open("H:/ASH/Saved/qa/ui64_dt_vorher.csv", "w", encoding="utf-8", newline="").write(A)
