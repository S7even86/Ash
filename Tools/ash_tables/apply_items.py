# Spielt nur ausgewählte Gegenstände aus ash_items_slice.csv in DT_Items ein (04.10., Ash_Stick) – ohne die übrigen Tabellen
# oder anderen Ash-Zeilen anzufassen (spätere Skripte haben manche weitergeschrieben). Nutzt die Helfer aus apply_slice.py,
# auch item_row: es werden alle Spalten der Slice-Datei geschrieben (Haltbarkeit, Verfall, Kennzeichen, Ladungen, Modell …).
# Ersetzte Zeilen werden vorher nach backup/DT_Items_<Zeit>.csv gesichert.
# Aufruf: ue_remote.py "G:/Game/Tools/ash_tables/apply_items.py Zeile1,Zeile2 [--dry]"
#   --dry: zeigt je Zeile die Spalten, die sich gegenüber dem Live-Stand ändern würden, und spielt nichts ein.
import os
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH apply_items: Play läuft")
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
items = Table("DT_Items")
found = []
for i in read_source("ash_items_slice.csv"):
    if i["row"] not in wanted:
        continue
    row = item_row(items.before, i)
    old = items.before.get(i["row"])
    diff = [k for k in items.header if k != "---" and not same((old or {}).get(k, ""), row.get(k, ""))] if old else ["(neu)"]
    print(f"ASH apply_items {i['row']}: {'neu' if not old else str(len(diff)) + ' Spalten anders'} {diff if old else ''}")
    for k in diff if old else []:
        print(f"ASH     {k}: {old.get(k, '')[:160]}  ->  {row.get(k, '')[:160]}")
    found.append(i["row"])
    if not dry:
        items.upsert(i["row"], row)
missing = [w for w in wanted if w not in found]
if missing:
    raise RuntimeError(f"ASH apply_items: nicht in ash_items_slice.csv: {missing}")
if dry:
    print("ASH apply_items --dry: nichts eingespielt")
else:
    backup_rows = [items.before[k] for k in found if k in items.before]
    if backup_rows:
        os.makedirs(os.path.join(HERE, "backup"), exist_ok=True)
        path = os.path.join(HERE, "backup", f"DT_Items_{time.strftime('%Y%m%d_%H%M%S')}.csv")
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=items.header, lineterminator="\n")
            w.writeheader()
            w.writerows(backup_rows)
        print(f"ASH apply_items Sicherung {path}")
    items.commit()
