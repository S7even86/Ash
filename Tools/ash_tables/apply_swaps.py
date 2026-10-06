# Crafting Task 10: tauscht einen Gegenstand gegen einen anderen in den Zutaten von Rezepten (DT_Blueprints, Spalte RequiredItems)
# oder in Beute-Listen (DT_LootLists, Spalte LootItems). Quelle: Tools/ash_tables/ash_swaps.csv (table,row,column,from,to,skip,note).
#   row = Zeilenname oder * (alle Zeilen, deren Zelle den Gegenstand from enthält); skip = Zeilen, getrennt mit ;
# Regeln, in dieser Reihenfolge:
#   1. Andere Spalten als RequiredItems/LootItems -> Abbruch. ResultItems wird nie angefasst.
#   2. Qualitätsrezepte (*_Gut, *_Meister) entstehen aus dem Grundrezept (apply_quality.py danach laufen lassen):
#      bei row = * still übersprungen, ausdrücklich genannt -> Abbruch.
#   3. Steht from nicht (mehr) in der Zelle: nichts zu tun (zweiter Lauf meldet 0 Änderungen).
#   4. Stehen from UND to in der Zelle -> Abbruch (sonst doppelte Zutat).
#   5. Ersetzt wird nur RowName="from" -> RowName="to" in dieser einen Zelle, Mengen bleiben.
# Vorher Sicherung backup/<Tabelle>_Swaps_<Zeit>.csv (Zeile, Spalte, alte Zelle); nachher Prüfung, dass sich in den berührten Zeilen
# nur diese Spalte geändert hat (sonst neu laden, nichts speichern). Danach: apply_quality.py, setup_crafting.py.
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/ash_tables/apply_swaps.py [--dry]"
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_swaps: Play läuft")
ALLOWED = {"DT_Blueprints": "RequiredItems", "DT_LootLists": "LootItems"}
dry = "--dry" in sys.argv
swaps = read_source("ash_swaps.csv")
items_now = {r["---"] for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(unreal.load_asset(P + "DT_Items"))))}
for s in swaps:
    if ALLOWED.get(s["table"]) != s["column"]:
        raise RuntimeError(f"ASH apply_swaps: Spalte {s['table']}.{s['column']} nicht erlaubt ({s})")
    if s["to"] not in items_now:
        raise RuntimeError(f"ASH apply_swaps: {s['to']} fehlt in DT_Items ({s})")
for name in dict.fromkeys(s["table"] for s in swaps):
    t = Table(name)
    col = ALLOWED[name]
    backup, changed = [], {}
    for s in [s for s in swaps if s["table"] == name]:
        skip = {x for x in (s.get("skip") or "").split(";") if x}
        rows = list(t.rows) if s["row"] == "*" else [s["row"]]
        n = 0
        for row in rows:
            if row not in t.rows:
                raise RuntimeError(f"ASH apply_swaps: Zeile {row} fehlt in {name}")
            if row in skip:
                continue
            if name == "DT_Blueprints" and (row.endswith("_Gut") or row.endswith("_Meister")):
                if s["row"] == "*":
                    continue
                raise RuntimeError(f"ASH apply_swaps: {row} ist ein Qualitätsrezept – Grundrezept tauschen, dann apply_quality.py")
            cell = t.rows[row][col]
            src_key, dst_key = f'RowName="{s["from"]}"', f'RowName="{s["to"]}"'
            if src_key not in cell:
                continue
            if dst_key in cell:
                raise RuntimeError(f"ASH apply_swaps: {name}.{row} enthält schon {s['to']} und {s['from']} – von Hand klären")
            if row not in changed:
                backup.append({"row": row, "column": col, "old": cell})
            t.rows[row] = dict(t.rows[row])
            t.rows[row][col] = cell.replace(src_key, dst_key)
            t.touched.add(row)
            changed[row] = changed.get(row, []) + [f"{s['from']}->{s['to']}"]
            n += 1
        print(f"ASH apply_swaps {name} {s['row']}: {s['from']} -> {s['to']}: {n} Zeilen{' (übersprungen: ' + s['skip'] + ')' if s.get('skip') else ''}")
    print(f"ASH apply_swaps {name}: {len(changed)} Zeilen zu ändern")
    if dry or not changed:
        continue
    os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
    path = os.path.join(HERE, "backup", f"{name}_Swaps_{time.strftime('%Y%m%d_%H%M%S')}.csv")
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["row", "column", "old"], lineterminator="\n")
        w.writeheader()
        w.writerows(backup)
    # wie Table.commit, aber vor dem Speichern zusätzlich: in den berührten Zeilen hat sich nur diese Spalte geändert
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=t.header, lineterminator="\n")
    w.writeheader()
    w.writerows(t.rows.values())
    if not LIB.fill_data_table_from_csv_string(t.dt, buf.getvalue()):
        t.revert("Import fehlgeschlagen")
    after = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(t.dt)))}
    if len(after) != len(t.before):
        t.revert(f"Zeilenzahl {len(t.before)} -> {len(after)}")
    for row, old in t.before.items():
        if row not in changed and after.get(row) != old:
            t.revert(f"unberührte Zeile {row} hat sich geändert")
    for row in changed:
        other = [k for k in t.header if k not in ("---", col) and after[row].get(k) != t.before[row].get(k)]
        if other or after[row][col] != t.rows[row][col]:
            t.revert(f"in {row} haben sich auch {other} geändert oder {col} kam anders an")
    unreal.EditorAssetLibrary.save_loaded_asset(t.dt, only_if_is_dirty=False)
    print(f"ASH apply_swaps {name}: {len(changed)} Zeilen geändert, alle übrigen unverändert, gespeichert; Sicherung {path}")
print(f"ASH apply_swaps {'--dry: nichts eingespielt' if dry else 'fertig'}")
