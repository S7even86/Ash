"""Prüft den Endstand der QA-Tabellenbehebungen in H:/ASH (nur lesen) und legt einen Auszug nach H:/ASH/Saved/qa/ist."""
import csv, io, os, unreal
csv.field_size_limit(10**8)
LIB, EAL, P = unreal.DataTableFunctionLibrary, unreal.EditorAssetLibrary, "/Game/Ash/Core/Data/Inventory/"
os.makedirs("H:/ASH/Saved/qa/ist", exist_ok=True)
T = {}
for a in EAL.list_assets(P, recursive=False):
    n = a.rsplit("/", 1)[1].split(".")[0]
    if not n.startswith(("DT_Crafting_", "DT_ItemData", "DT_ItemSpawner_", "DT_ShopList")): continue
    s = LIB.export_data_table_to_csv_string(EAL.load_asset(P + n)); open(f"H:/ASH/Saved/qa/ist/{n}.csv", "w", encoding="utf-8", newline="").write(s)
    r = list(csv.reader(io.StringIO(s))); T[n] = {z[0]: dict(zip(r[0], z)) for z in r[1:]}
I, ok = T["DT_ItemData"], []
def chk(name, cond): ok.append(cond); print("QACHECK", "OK " if cond else "NEIN", name)
chk("Stoffbeutel Verkauf < 100", int(I["Ash_Bag_Cloth"]["Sell Price"]) < 100)
chk("Planke Verkauf 0", I["Ash_Plank"]["Sell Price"] == "0")
chk("Wurfklinge Stapel 1", I["Ash_ThrowingBlade"]["Maximum Stack"] == "1")
chk("Beutel ohne Tear", all('"Tear"' not in I[b]["Actions"] for b in ("Ash_Backpack", "Ash_Bag_Cloth")))
chk("Beutel Schutz 0", all("Armor Protection Percent=0.000000" in I[b]["Armor Properties"] for b in ("Ash_Backpack", "Ash_Bag_Cloth")))
for z in T["DT_ShopList"].values():
    chk(f"Händler {z['---']} kein Gewinn", int(I[z["Item ID"]]["Sell Price"]) * int(z["Amount"]) <= int(z["Buy Price"]) / 2)
B = T["DT_Crafting_Building"]
chk("Steinwand liefert StoneWall", B["StoneWall"]["Crafted Item ID"] == "StoneWall" and "StoneWall" in I)
chk("Steintürrahmen liefert StoneDoorFrame", B["StoneDoorFrame"]["Crafted Item ID"] == "StoneDoorFrame")
chk("Garage/Selbstschuss raus", not ({"GarageFrame", "GarageDoors", "StoneGarageFrame", "Turret"} & set(B)))
chk("Paket-Verband/Pfeil raus", not ({"Bandage", "Arrow"} & set(T["DT_Crafting_Player"])) and "Arrow" not in T["DT_Crafting_Workbench"])
chk("Axe Haltbarkeit 1", T["DT_Crafting_Player"]["Axe"]["Durability"] == "1.000000")
chk("Hühnertrog ohne Schaufel", "Ash_Shovel" not in T["DT_Crafting_Workbench"]["Ash_Farm_ChickenFeeder"]["Recipe Items"])
chk("Ausdauertränke raus", not ({"Ash_Drink_Blue", "Ash_StaminaPotion_2", "Ash_StaminaPotion_3"} & set(T["DT_Crafting_AlchemyTable"])))
chk("Verbranntes Fleisch raus", "Ash_Meat_Burned" not in T["DT_Crafting_CookingPot"])
chk("Spawner tote Zeilen raus", "Bread" not in T["DT_ItemSpawner_LootBox"] and "Apple" not in T["DT_ItemSpawner_Common"])
alle_ids = set(I)
for n, rows in T.items():  # jedes Rezept-Ergebnis und jede Zutat hat eine Zeile
    if n.startswith("DT_Crafting_"):
        for k, z in rows.items():
            if z.get("Crafted Item ID") and z["Crafted Item ID"] not in alle_ids: chk(f"{n}.{k} Ergebnis fehlt", False)
print("QACHECK", "ALLES OK" if all(ok) else "FEHLER", sum(ok), "/", len(ok))
