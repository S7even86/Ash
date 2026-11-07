"""QA-Prüfung 07.11.: Tabellen-Befunde in H:/ASH beheben (Bericht docs/analysis/2026-11-07-qa-pruefung.md). Im Editor, kein Play.
Befunde: A1/A2/A9/B1/B18/B22 Preise (qa_preise.py), A3 Wurfklinge Stapel 1, A5 Steinwand/Steintürrahmen liefern Richtiges,
A6 Paket-Axt Haltbarkeit 1, A10/B5 Paket-Verband und Paket-Pfeil raus, B10 Lederwams an der Werkbank raus, B11 Garage und Selbstschussgerät raus,
A12/C12 Zerreißen der Beutel raus, C13 Beutel ohne Schutz, A13 tote Spawner-Zeilen, B14 Blasebalg/Löschtrog/Schleifstein raus,
B15 Ausdauertränke raus, B16 verbranntes Fleisch raus, B20 Hühnertrog verbraucht keine Schaufel.
Ablauf je Tabelle wie m0_tabellen.py: Plattenstand nach H:/ASH/Saved/qa/vorher, füllen, neu exportieren, mit Soll vergleichen, nur bei Gleichheit speichern.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/qa_tabellen.py [--probe]" --timeout 180"""
import csv, io, os, re, sys, unreal
sys.path.insert(0, "G:/Game/Tools/ash_tables")
import qa_preise as QP
csv.field_size_limit(10**8)
TAG = "ASH-QATAB"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject"), unreal.Paths.get_project_file_path()
PROBE = "--probe" in sys.argv
P, AUS = "/Game/Ash/Core/Data/Inventory/", "H:/ASH/Saved/qa"
LIB, EAL = unreal.DataTableFunctionLibrary, unreal.EditorAssetLibrary
RAUS = {
    "DT_Crafting_Player": ["Bandage", "Arrow", "Ash_Build_Bellows", "Ash_Build_Grindstone", "Ash_Build_QuenchTrough"],
    "DT_Crafting_Workbench": ["Arrow", "Ash_Cloth_Leather_Body", "GarageFrame", "GarageDoors",
                              "Ash_Build_Bellows", "Ash_Build_Grindstone", "Ash_Build_QuenchTrough"],
    "DT_Crafting_Building": ["GarageFrame", "GarageDoors", "StoneGarageFrame", "Turret"],
    "DT_Crafting_AlchemyTable": ["Ash_Drink_Blue", "Ash_StaminaPotion_2", "Ash_StaminaPotion_3"],
    "DT_Crafting_CookingPot": ["Ash_Meat_Burned"],
    "DT_ItemSpawner_LootBox": ["Bread"], "DT_ItemSpawner_Common": ["Apple"],
}
SETZEN = {  # Tabelle: {Zeile: {Spalte: Wert oder Funktion(alt)->neu}}
    "DT_Crafting_Building": {"StoneWall": {"Crafted Item ID": "StoneWall"}, "StoneDoorFrame": {"Crafted Item ID": "StoneDoorFrame"}},
    "DT_Crafting_Player": {"Axe": {"Durability": "1.000000"}},
    "DT_Crafting_Workbench": {"Ash_Farm_ChickenFeeder": {"Recipe Items": lambda a: re.sub(r'\(ID="Ash_Shovel",[^)]*\),?', "", a, count=1)}},
    "DT_ItemSpawner_Food": {"WaterBottle": {"Maximum Spawn Amount": "1"}},
    "DT_ItemData": {"Ash_ThrowingBlade": {"Maximum Stack": "1"},
                    **{b: {"Actions": lambda a: a.replace('"Tear",', ""),
                           "Armor Properties": lambda a: a.replace("Armor Protection Percent=10.000000", "Armor Protection Percent=0.000000")}
                       for b in ("Ash_Backpack", "Ash_Bag_Cloth")}},
}
if "--runde2" in sys.argv:  # S7even 07.11. (Seite QA-Entscheidungen): B4 Planke nur an der Werkbank 1:1, B3 Paket-Axt -> Steinbeil, C21 Namen
    STEIN = {"StoneWall": "Stone Wall", "StoneFloor": "Stone Floor", "StoneFoundation": "Stone Foundation", "StoneWallEdge": "Stone Wall Edge",
             "StoneDoorFrame": "Stone Door Frame", "StoneStairs": "Stone Stairs", "StoneStairsCurved": "Curved Stone Stairs",
             "StoneWindowFrame": "Stone Window Frame", "StoneFoundationAngled": "Stone Angled Foundation", "StoneFloorAngled": "Stone Angled Floor",
             "StoneHalfWall": "Stone Half Wall", "StoneGarageFrame": "Stone Garage Frame", "WoodenHalfWall": "Wooden Half Wall",
             **{f"Ash_Farm_Fence_Large_00{i}": f"Large Fence {r}" for i, r in ((1, "I"), (2, "II"), (3, "III"))},
             **{f"Ash_Farm_Fence_Short_00{i}": f"Short Fence {r}" for i, r in ((1, "I"), (2, "II"))}}
    hatchet = lambda sp: {"Axe": {sp: "Ash_Hatchet_Stone"}}
    RAUS = {"DT_Crafting_Player": ["WoodenPlank", "Axe"]}
    SETZEN = {
        "DT_Crafting_Workbench": {"Ash_Plank": {"Recipe Items": lambda a: a.replace('ID="Ash_Wood",Amount=2', 'ID="Ash_Wood",Amount=1')}},
        "DT_Crafting_Player": {"Workbench": {"Recipe Items": lambda a: re.sub(r'\(ID="Ash_Plank",[^)]*\),?', "", a.replace('ID="Ash_Wood",Amount=1', 'ID="Ash_Wood",Amount=7'))}},
        "DT_ShopList": hatchet("Item ID"),
        **{f"DT_ItemSpawner_{s}": hatchet("ID") for s in ("Common", "LootBox", "ToolBox", "Weapons")},
        "DT_ItemData": {k: {"Name": v} for k, v in STEIN.items()},
    }
REZEPTE = sorted({a.rsplit("/", 1)[1].split(".")[0] for a in EAL.list_assets(P, recursive=False) if "DT_Crafting_" in a and "Repair" not in a})
ALLE = sorted(set(RAUS) | set(SETZEN) | set(REZEPTE) | {"DT_ItemData", "DT_ShopList"})

def schreib(t, n, kopf, alle, alt):
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n"); w.writerow(kopf)
    for z in alle.values(): w.writerow(z)
    soll = out.getvalue()
    if QP.tabelle(soll)[1] == QP.tabelle(alt)[1]: return "unverändert"
    if PROBE: return "PROBE"
    open(f"{AUS}/vorher/{n}.csv", "w", encoding="utf-8", newline="").write(alt)
    ok = LIB.fill_data_table_from_csv_string(t, soll)
    ki, ist = QP.tabelle(LIB.export_data_table_to_csv_string(t)); _, s = QP.tabelle(soll)
    abw = [k for k in s if ist.get(k) != s[k]] + [k for k in ist if k not in s]
    if ok and not abw and ki == kopf:
        EAL.save_loaded_asset(t, only_if_is_dirty=False)
        open(f"{AUS}/nachher/{n}.csv", "w", encoding="utf-8", newline="").write(soll)
        return "gespeichert"
    for k in abw[:4]: print(TAG, "  Abweichung", k, [(kopf[i], x[:200], y[:200]) for i, (x, y) in enumerate(zip(s.get(k) or [], ist.get(k) or [])) if x != y])
    LIB.fill_data_table_from_csv_string(t, alt)
    fehler.append(f"{n}: {len(abw)} Abweichungen, alter Stand zurück"); return "FEHLER"

os.makedirs(AUS + "/vorher", exist_ok=True); os.makedirs(AUS + "/nachher", exist_ok=True)
fehler, stand = [], {}
for n in ALLE:  # Schritt 1: Zeilen raus und Felder setzen (im Speicher)
    t = EAL.load_asset(P + n)
    if not t: fehler.append(n + " fehlt"); continue
    alt = LIB.export_data_table_to_csv_string(t)
    kopf, alle = QP.tabelle(alt)
    for k in RAUS.get(n, []):
        if alle.pop(k, None) is None: fehler.append(f"{n}: Zeile {k} fehlt")
    for k, felder in SETZEN.get(n, {}).items():
        if k not in alle: fehler.append(f"{n}: Zeile {k} fehlt"); continue
        for sp, v in felder.items():
            i = kopf.index(sp); neu = v(alle[k][i]) if callable(v) else v
            if neu == alle[k][i]: fehler.append(f"{n}.{k}.{sp} schon so / Muster passt nicht")
            alle[k][i] = neu
    stand[n] = (t, kopf, alle, alt)
# Schritt 2: Preise aus dem neuen Rezeptstand
def txt(n):
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n"); w.writerow(stand[n][1]); w.writerows(stand[n][2].values())
    return out.getvalue()
kopf_i, items = stand["DT_ItemData"][1:3]
W = QP.werte(LIB.export_data_table_to_csv_string(stand["DT_ItemData"][0]), [txt(n) for n in REZEPTE])
sp = kopf_i.index("Sell Price"); pv = 0
for k, z in items.items():
    if k in W and str(QP.verkauf(W[k])) != z[sp]: z[sp] = str(QP.verkauf(W[k])); pv += 1
ks, shop = stand["DT_ShopList"][1:3]
for z in shop.values(): z[ks.index("Buy Price")] = str(QP.einkauf(W[z[1]], int(z[2])))
for z in shop.values(): assert QP.verkauf(W[z[1]]) * int(z[2]) <= 0.5 * int(z[ks.index("Buy Price")]), z
print(TAG, "Verkaufspreise geändert", pv, "| Händler", {z[0]: z[3] for z in shop.values()})
for n, (t, kopf, alle, alt) in stand.items(): print(TAG, n, schreib(t, n, kopf, alle, alt))
print(TAG, "PROBE" if PROBE else "", "FERTIG" if not fehler else "FEHLER " + "; ".join(fehler))
