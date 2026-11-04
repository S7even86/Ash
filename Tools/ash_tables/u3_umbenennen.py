"""U3a: neue Ash-Namen für alle umziehenden Gegenstände ohne Ash_-Präfix (ESRPG-Zeilen) und für die UMPS-Zeilen, die bleiben.
Schreibt Tools/ash_tables/u3_umbenennen.csv (alt, neu, de, en, herkunft). Nur lesend in den Tabellen.
Schema wie die vorhandenen Ash-IDs: Ash_<Sache>_<Art/Material> (Ash_Knife_Copper, Ash_Ore_Copper, Ash_Herb_Moss).
Aufruf: python -I Tools/ash_tables/u3_umbenennen.py
"""
import runpy, sys, io, contextlib, csv, re, os

HIER = os.path.dirname(os.path.abspath(__file__))
sys.argv = ["x", os.devnull]
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(os.path.join(HIER, "u3_umfang.py"))
items, mit = g["items"], g["mit"]
en = {}
with open(os.path.join(HIER, "..", "sprache", "texte.csv"), encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f):
        if r["tabelle"] == "DT_Items" and r["spalte"] == "Name": en[r["zeile"]] = r["en"]
with open(os.path.join(HIER, "..", "sprache", "u3_namen_en.csv"), encoding="utf-8-sig", newline="") as f:
    for r in csv.DictReader(f): en.setdefault(r["zeile"], r["en"])

# Einzelfälle: wo die Regel kein gutes Ergebnis gibt oder Ash schon ein Muster hat
FEST = {
    "Ammo_Arrow": "Ash_Arrow_Flint", "Ammo_Worms": "Ash_Bait_Worms",
    "Building_Totem": "Ash_Build_Flag", "Building_BuildingPlan": "Ash_BuildingPlan",
    "Building_Metaldoorlock": "Ash_Build_DoorLock_Metal", "Building_Simpledoorlock": "Ash_Build_DoorLock_Simple",
    "Building_Decoration_Standing_Torch": "Ash_Deco_Torch_Standing", "Building_Decoration_Wall_Torch": "Ash_Deco_Torch_Wall",
    "Component_Coal": "Ash_Charcoal", "Component_IronOre": "Ash_Ore_Iron", "Component_IronIngot": "Ash_Iron_Ingot",
    "Component_GoldIngot": "Ash_Gold_Ingot", "Component_GoldPlate": "Ash_Gold_Plate",
    "Component_BlueFlowers": "Ash_Flower_Blue", "Component_RedFlowers": "Ash_Flower_Red",
    "Component_ShreddedCorn": "Ash_Corn_Shredded", "Component_LockPick": "Ash_Lockpick",
    "Component_Metallock": "Ash_MetalLock", "Component_Ancientknowledge": "Ash_AncientKnowledge",
    "Equipment_Backpack_Backpack": "Ash_Backpack", "Equipment_Backpack_Bag": "Ash_Bag_Cloth",
    "Equipment_Body": "Ash_Cloth_Jacket", "Equipment_Feet": "Ash_Cloth_Boots", "Equipment_Pants": "Ash_Cloth_Pants",
    "Equipment_BluePants": "Ash_Cloth_BluePants",
    "Equipment_DarkLeatherBoots": "Ash_Cloth_DarkLeather_Feet", "Equipment_DarkLeatherGloves": "Ash_Cloth_DarkLeather_Hands",
    "Equipment_DarkLeatherPants": "Ash_Cloth_DarkLeather_Legs", "Equipment_LightLeatherBoots": "Ash_Cloth_LightLeather_Feet",
    "Equipment_LightLeatherGloves": "Ash_Cloth_LightLeather_Hands", "Equipment_LightLeatherPants": "Ash_Cloth_LightLeather_Legs",
    "Equipment_GoldHat": "Ash_Cloth_Gold_Head", "Equipment_GoldJacket": "Ash_Cloth_Gold_Body",
    "Equipment_MetalHat": "Ash_Cloth_Metal_Head", "Equipment_MetalJacket": "Ash_Cloth_Metal_Body",
    "Equipment_RopeGloves": "Ash_Cloth_Rope_Hands", "Equipment_RopePants": "Ash_Cloth_Rope_Legs",
    "Equipment_RopeShoes": "Ash_Cloth_Rope_Feet", "Equipment_WoodenHat": "Ash_Cloth_Wood_Head",
    "Equipment_Head_Bandana1": "Ash_Cloth_Bandana_Red", "Equipment_Head_Bandana2": "Ash_Cloth_Bandana_Yellow",
    "Equipment_BigClub": "Ash_Club_Huge", "Equipment_ElegantCutlass": "Ash_Sword_Cutlass",
    "Equipment_RoughIronSword": "Ash_Sword_RoughIron",
    "Tool_Mallet": "Ash_Mallet", "Tool_SharpStone": "Ash_SharpStone", "Tool_Shovel": "Ash_Shovel",
    "Usable_RawMeat": "Ash_Meat_Raw", "Usable_CookedMeat": "Ash_Meat_Cooked", "Usable_BurnedMeat": "Ash_Meat_Burned",
    "Usable_Fish_1": "Ash_Fish_Blue", "Usable_Fish_2": "Ash_Fish_Orange",
    "Usable_CookedFish_1": "Ash_Fish_Blue_Cooked", "Usable_CookedFish_2": "Ash_Fish_Orange_Cooked",
    "Usable_HerbalDrink": "Ash_HerbalPotion_1", "Usable_FortifiedHerbalDrink": "Ash_HerbalPotion_2",
    "Usable_BlueDrink": "Ash_Drink_Blue", "Usable_RedDrink": "Ash_Drink_Red",
    "Usable_DistilledEssence": "Ash_Essence_Distilled", "Usable_WaterJar": "Ash_GlassBottle",
    "Usable_Bookofknowledge": "Ash_BookOfKnowledge",
    "Weapon_Sword": "Ash_Sword_Curved", "Weapon_Sword_002": "Ash_Sword_Rapier", "Weapon_Sword_003": "Ash_Sword",
    "Weapon_Bow": "Ash_Bow", "Weapon_Crossbow": "Ash_Crossbow_Heavy", "Weapon_Crossbow_002": "Ash_Crossbow_Bone",
    "Weapon_Bone_Hammer": "Ash_Hammer_Bone", "Weapon_Bone_Polearm": "Ash_Polearm_Bone",
    "Weapon_BoneWeapon_001": "Ash_Club_BoneLeg", "Weapon_BoneWeapon_002": "Ash_Club_BoneArm",
    "Weapon_Club_001": "Ash_Club_Wood", "Weapon_MetalSpear": "Ash_Spear_Metal", "Weapon_WoodenSpear": "Ash_Spear_Wood",
    "Weapon_Metal_Axe": "Ash_Axe_Metal", "Weapon_Metal_Hammer": "Ash_Warhammer_Metal",
    "Weapon_Metal_Polearm": "Ash_Polearm_Metal", "Weapon_ThrowingBlade": "Ash_ThrowingBlade", "Weapon_Torch": "Ash_Torch",
    "RepairKit_Light": "Ash_RepairKit", "Resource_Coins": "Ash_Coins",
}
# UMPS-Zeilen, die bleiben und einen Ash-Namen bekommen (Plan, Aufgabe a1)
UMPS = {"Carrot": ("Ash_Carrot", "Karotte", "Carrot"), "CarrotSeeds": ("Ash_Seeds_Carrot", "Karottensamen", "Carrot Seeds"),
        "Wheat": ("Ash_Wheat", "Weizen", "Wheat"), "WheatSeeds": ("Ash_Seeds_Wheat", "Weizensamen", "Wheat Seeds"),
        "HerbSeeds": ("Ash_Seeds_Herb", "Kräutersamen", "Herb Seeds"), "Apple": ("Ash_Apple", "Apfel", "Apple"),
        "Bread": ("Ash_Bread", "Brot", "Bread"), "BuildingPlan": ("Ash_BuildingPlan", "Bauplan", "Building Plan")}

MAT = "Copper|Iron|Steel|Stone|Metal"
def regel(k):
    if k in FEST: return FEST[k]
    m = re.fullmatch(r"Ammo_Arrow_(\w+)", k)
    if m: return f"Ash_Arrow_{m[1]}"
    if k.startswith("Building_Farming_Seeds_"): return "Ash_Seeds_" + k[23:]
    if k.startswith("Building_Farming_"): return "Ash_Farm_" + k[17:]
    if k.startswith("Building_Decoration_"): return "Ash_Deco_" + k[20:]
    if k.startswith("Building_"): return "Ash_Build_" + k[9:]
    if k.startswith("Component_"): return "Ash_" + k[10:]
    m = re.fullmatch(rf"Tool_({MAT})(\w+)", k)
    if m: return f"Ash_{m[2]}_{m[1]}"
    if k.startswith(("Usable_", "Ammo_")): return "Ash_" + k.split("_", 1)[1]
    m = re.fullmatch(r"Weapon_Sword_(\w+)", k)
    if m: return f"Ash_Sword_{m[1]}"
    raise SystemExit(f"keine Regel für {k}")

zeilen = []
for k in sorted(x for x in mit if not x.startswith("Ash_")):
    zeilen.append((k, regel(k), g["name"](k), en.get(k, ""), "ESRPG"))
for k, (neu, de, e) in UMPS.items():
    zeilen.append((k, neu, de, e, "UMPS"))

# Prüfungen: neu eindeutig, kein Zusammenstoß mit bestehenden Ash-IDs, Schema eingehalten
neu = [z[1] for z in zeilen]
doppelt = {n for n in neu if neu.count(n) > 1} - {"Ash_BuildingPlan"}   # ESRPG- und UMPS-Bauplan werden eins
assert not doppelt, doppelt
stoss = sorted(set(neu) & {k for k in items if k.startswith("Ash_")})
assert not stoss, stoss
assert all(re.fullmatch(r"Ash_[A-Za-z0-9_]+", n) for n in neu)
assert not any(re.search(r"(?i)umps|umse|umsp|dreamrise|esrpg|easyrpg", n) for n in neu)

with open(os.path.join(HIER, "u3_umbenennen.csv"), "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["alt", "neu", "de", "en", "herkunft"])
    w.writerows(zeilen)
print(f"{len(zeilen)} Zeilen ({sum(1 for z in zeilen if z[4] == 'ESRPG')} ESRPG, {len(UMPS)} UMPS), Prüfungen grün")
