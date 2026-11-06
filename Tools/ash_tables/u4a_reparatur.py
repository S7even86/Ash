"""U4a: Reparaturkosten für Ash-Werkzeuge und -Waffen in DT_Crafting_Repair (H:/ASH), S7even 06.11. „Ja“ (Hälfte der Herstellkosten).
Je Werkzeug/Waffe mit Herstellrezept eine Zeile: Zeilenname = Gegenstands-ID, Zutaten = Hälfte des Rezepts (aufgerundet, mind. 1),
Dauer = halbe Herstellzeit (mind. 2 s), Durability 1.0. Werkzeug/Waffe wie W_Inventory.AshCatOfID: Typ Range/Melee Weapon oder
Werkzeug-Stichwort im Namen, ohne Bauteile und Fackeln. Vorhandene Zeilen bleiben. Vorher Sicherung nach Tools/ash_tables/backup/.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u4a_reparatur.py" --timeout 300"""
import csv
import io
import math
import time
import unreal

TAG = "ASH-REPARATUR"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
D = "/Game/Ash/Core/Data/Inventory/"
REP = unreal.load_asset(D + "DT_Crafting_Repair")
LIB = unreal.DataTableFunctionLibrary
TOOLS = ("Hatchet", "Pickaxe", "Shovel", "Knife", "Torch", "Mallet", "Hammer", "Sickle", "Saw", "Chisel", "Rod", "Scythe", "Hoe", "Axe")


def rows(dt):
    return list(csv.DictReader(io.StringIO(LIB.export_data_table_to_csv_string(dt))))


items = {r["---"]: r for r in rows(unreal.load_asset(D + "DT_ItemData"))}


def art(iid):
    it = items.get(iid)
    if not it:
        return None
    typ, hold = it.get("Item Type", ""), it.get("Holdable Class", "")
    if "Building" in hold or "Building" in typ:
        return None
    if typ.endswith(("NewEnumerator2", "NewEnumerator5")) or "Weapon" in typ:
        return "waffe"
    if any(k in iid for k in TOOLS) and hold not in ("", "None"):
        return "werkzeug"
    return None


alt = LIB.export_data_table_to_csv_string(REP)
open(f"G:/Game/Tools/ash_tables/backup/DT_Crafting_Repair_{time.strftime('%Y%m%d_%H%M%S')}.csv", "w", encoding="utf-8").write(alt)
vorhanden = {r["---"] for r in rows(REP)}
kopf = alt.splitlines()[0]
neu = []
for name in ("Player", "Workbench", "Anvil", "MasonBench", "TailorBench", "Furnace", "Mortar", "TanningRack"):
    dt = unreal.load_asset(D + "DT_Crafting_" + name)
    if not dt:
        continue
    for r in rows(dt):
        iid = r["Crafted Item ID"]
        if not iid.startswith("Ash_") or "Torch" in iid or iid in vorhanden or art(iid) is None:
            continue
        teile = []
        for m in __import__("re").finditer(r'ID="([^"]+)",Amount=(\d+)', r["Recipe Items"]):
            teile.append((m.group(1), max(1, math.ceil(int(m.group(2)) / 2))))
        if not teile:
            continue
        rec = ",".join(f'(ID=""{i}"",Amount={a},Cached Index=0,Inventory Reference=None,Durability=1.000000,Data Keys=,Data Values=)' for i, a in teile)
        t = max(2.0, float(r.get("Crafting Time") or 0) / 2)
        neu.append(f'{iid},"{iid}","1","({rec})","{t:.6f}","1.000000"')
        vorhanden.add(iid)
if neu:
    ok = LIB.fill_data_table_from_csv_string(REP, alt.rstrip("\n") + "\n" + "\n".join(neu) + "\n")
    unreal.EditorAssetLibrary.save_loaded_asset(REP, False)
    print(TAG, "neu", len(neu), "ok", ok)
print(TAG, "FERTIG", len(rows(REP)), "Zeilen:", sorted(r["---"] for r in rows(REP))[:60])
