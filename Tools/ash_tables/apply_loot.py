# Spielt nur die Beute-Listen aus ash_loot_slice.csv in DT_LootLists ein (04.10., Stein-Felsen) – ohne die übrigen Tabellen
# aus apply_slice.py anzufassen (die haben spätere Skripte wie apply_paket6/apply_combat zum Teil weitergeschrieben).
# Gleiche Sicherung wie apply_slice.py: alle übrigen Zeilen müssen unverändert bleiben, sonst neu laden und abbrechen.
# Aufruf im laufenden Editor: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/apply_loot.py [Zeile1,Zeile2]"
#   mit Zeilen: nur diese Beute-Listen aus der Datei (Task 10: Ash_Debug_Wasser), sonst alle
import csv
import io
import os
import sys
import unreal

ONLY = set(sys.argv[1].split(",")) if len(sys.argv) > 1 and sys.argv[1] else set()

HERE = os.path.dirname(os.path.abspath(__file__))
P = "/Game/EasySurvivalRPG/Blueprints/DataTables/"
LIB = unreal.DataTableFunctionLibrary
ITEMS_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items.DT_Items'"
LOOT_REF = "/Script/Engine.DataTable'/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists.DT_LootLists'"
_src = open(os.path.join(HERE, "apply_slice.py"), encoding="utf-8").read()
exec(_src[_src.index("def save_checked"):_src.index("class Table:")])   # gemeinsame Speicher-Prüfung (28.10.)


def handle(ref, row):
    return f'(DataTable="{ref}",RowName="{row}")'


items = {r["---"] for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(unreal.load_asset(P + "DT_Items"))))}
dt = unreal.load_asset(P + "DT_LootLists")
src = LIB.export_data_table_to_csv_string(dt)
header = next(csv.reader(io.StringIO(src)))
before = {r["---"]: r for r in csv.DictReader(io.StringIO(src))}
rows = {k: dict(v) for k, v in before.items()}
touched = set()
with open(os.path.join(HERE, "ash_loot_slice.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        if ONLY and r["row"] not in ONLY:
            continue
        entries = []
        for part in filter(None, r["items"].split(";")):   # leere Zeile = Beute-Liste leeren (Bäume fällen Task 3: _Hit/_Destruct)
            # Zeile:Chance:Min-Max[:HaltbarkeitMin-HaltbarkeitMax] (Paket 7c: beschädigte Waffen als Banditen-Beute, absolute Werte)
            bits = part.split(":")
            row, chance, amounts = bits[:3]
            dlo, dhi = (bits[3].split("-") if len(bits) > 3 else ("-1", "-1"))
            lo, hi = amounts.split("-")
            if row not in items:
                raise RuntimeError(f"ASH Beute {row} in {r['row']} fehlt in DT_Items")
            entries.append(f"(ItemHandle={handle(ITEMS_REF, row)},LootChance={float(chance):.6f},MinAmount={lo},MaxAmount={hi},"
                           f"MinCharges=-1,MaxCharges=-1,MinDurability={float(dlo):.6f},MaxDurability={float(dhi):.6f},MinDecay=-1.000000,MaxDecay=-1.000000)")
        base = rows.get(r["row"]) or {h: "" for h in header}
        base.update({"---": r["row"], "LootHandle": handle(LOOT_REF, r["row"]), "LootItems": "(" + ",".join(entries) + ")"})
        rows[r["row"]] = base
        touched.add(r["row"])
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=header, lineterminator="\n")
w.writeheader()
w.writerows(rows.values())


def revert(why):
    unreal.EditorLoadingAndSavingUtils.reload_packages([dt.get_outermost()], unreal.ReloadPackagesInteractionMode.ASSUME_POSITIVE)
    raise RuntimeError(f"ASH DT_LootLists: {why} – neu geladen, nichts gespeichert")


if not LIB.fill_data_table_from_csv_string(dt, buf.getvalue()):
    revert("Import fehlgeschlagen")
after = {r["---"]: r for r in csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(dt)))}
changed = [k for k, v in before.items() if k not in touched and after.get(k) != v]
if changed or any(k not in after for k in touched) or len(after) != len(rows):
    revert(f"veränderte Altzeilen {changed[:5]}")
save_checked(dt, "DT_LootLists")
new = [k for k in touched if k not in before]
print(f"ASH DT_LootLists: {len(before)} -> {len(after)} Zeilen, neu {new}, übrige unverändert, gespeichert")
