# Crafting Task 10: spielt nur ausgewählte Rezepte aus ash_recipes_slice.csv in DT_Blueprints ein – ohne Listen, ohne andere
# Zeilen (apply_slice.py als Ganzes setzt die Erfahrung zurück und hängt gesperrte Rezepte wieder an die Werkbank).
# Felder wie apply_slice.py Abschnitt 2 (Name, Text, Symbol und Kennzeichen vom Ergebnis-Gegenstand), aber:
#   Experience immer 0 (Berufs-Erfahrung steht in ash_recipe_info.csv), Spalte result_charges = Schlucke/Ladungen des Ergebnisses
#   (leer = -1 = voll; 0 = leer, z. B. neuer Trinkschlauch). Listen schreibt apply_crafting_lists.py.
# Ersetzte Zeilen werden vorher nach backup/DT_Blueprints_Rezepte_<Zeit>.csv gesichert.
# Aufruf: ue_remote.py "G:/Game/Tools/ash_tables/apply_recipes.py Zeile1,Zeile2 [--dry]"
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_recipes: Play läuft")
wanted = sys.argv[1].split(",")
dry = "--dry" in sys.argv


def same(a, b):
    """gleich, auch wenn eine Zahl anders geschrieben ist (0.2 / 0.200000)"""
    if a == b:
        return True
    try:
        return float(a) == float(b)
    except (TypeError, ValueError):
        return False
items_now = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(unreal.load_asset(P + "DT_Items"))))}
bps = Table("DT_Blueprints")
found = []
for r in read_source("ash_recipes_slice.csv"):
    if r["row"] not in wanted:
        continue
    res = items_now.get(r["result"])
    if not res:
        raise RuntimeError(f"ASH Ergebnis {r['result']} von {r['row']} fehlt in DT_Items")
    for p in r["required"].split(";"):
        if p.split(":")[0] not in items_now:
            raise RuntimeError(f"ASH Zutat {p} in {r['row']} fehlt in DT_Items")
    charges = (r.get("result_charges") or "").strip() or "-1"
    result = stack(r["result"], r["amount"]).replace("Charges=-1", f"Charges={int(charges)}", 1)
    row = dict(bps.before.get(r["row"]) or {h: "" for h in bps.header})
    row.update({
        "ID": r["row"], "Name": text(f"{r['row']}.Name", shown(res["Name"])),
        "Description": text(f"{r['row']}.Desc", shown(res["Description"])), "Icon": res["Icon"],
        "ResultItems": "(" + result + ")",
        "RequiredItems": "(" + ",".join(stack(*p.split(":")) for p in r["required"].split(";")) + ")",
        "RequiredTime": r["time"], "Experience": "0.000000", "Tags": res["ItemTags"],
    })
    old = bps.before.get(r["row"])
    diff = [k for k in bps.header if k != "---" and not same(old.get(k, ""), row.get(k, ""))] if old else ["(neu)"]
    print(f"ASH apply_recipes {r['row']}: {'neu' if not old else str(len(diff)) + ' Spalten anders'} {diff if old else ''}")
    for k in diff if old else []:
        print(f"ASH     {k}: {old.get(k, '')[:160]}  ->  {row.get(k, '')[:160]}")
    found.append(r["row"])
    if not dry:
        bps.upsert(r["row"], row)
missing = [w for w in wanted if w not in found]
if missing:
    raise RuntimeError(f"ASH apply_recipes: nicht in ash_recipes_slice.csv: {missing}")
if dry:
    print("ASH apply_recipes --dry: nichts eingespielt")
else:
    backup_rows = [bps.before[k] for k in found if k in bps.before]
    if backup_rows:
        os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
        path = os.path.join(HERE, "backup", f"DT_Blueprints_Rezepte_{time.strftime('%Y%m%d_%H%M%S')}.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=bps.header, lineterminator="\n")
            w.writeheader()
            w.writerows(backup_rows)
        print(f"ASH apply_recipes Sicherung {path}")
    bps.commit()
