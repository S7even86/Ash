"""Crafting, roter Faden (05.10.): ordnet alle Rezepte aus Tools/ash_tables/DT_Blueprints.json Gruppen zu und schreibt
docs/analysis/crafting-gruppen.json (für die Abstimm-Seite docs/proposals/ash-crafting-rezepte.html und spätere Werkzeuge).
Nur ein Vorschlag zum Abstimmen – ändert keine Spieltabellen. Aufruf: python Tools/crafting_gruppen.py"""
import collections
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = json.load(open(os.path.join(ROOT, "Tools/ash_tables/frozen/DT_Blueprints_vor_Task3.json"), encoding="utf-8"))
C = json.load(open(os.path.join(ROOT, "Tools/ash_tables/frozen/DT_CraftingLists_vor_Task3.json"), encoding="utf-8"))

# (Kennung, Titel, Kurz-Zeile, Vorschlag, Rezept-Namen bzw. Präfixe mit *)
G = [
 ("g01", "Grundwerkzeug und erste Waffen", "Stufe 1 · Hand · Beruf Holz · von Anfang an",
  "Bleibt alles. Das sind die Start-Rezepte, die jeder sofort kann. Die Fackel und das Messer gehören dazu.",
  ["Character_SharpStone", "Character_StoneHatchet", "Character_StonePickaxe", "Character_StoneShovel", "Character_Mallet",
   "Weapon_Torch", "Ash_Recipe_Knife", "Character_WoodenClub", "Character_WoodenSpear", "Equipment_BigClub"]),
 ("g02", "Erste Stationen und Lager", "Stufe 1 · Hand · von Anfang an",
  "Lagerfeuer, Werkbank, Mörser, Truhe, Bett, Tür, einfaches Schloss, Bauplan bleiben Start-Rezepte. Der Totem wird zur Flagge (schon beschlossen). "
  "Fenster braucht Bretter und wandert an die Werkbank.",
  ["Character_Campfire", "Character_Workbench", "Character_Mortar", "Character_Chest", "Workbench_Bed", "Character_Door",
   "Character_SimpleDoorLock", "Character_BuildingPlan", "Character_Totem", "Character_Window"]),
 ("g03", "Faser, Stoff, Bretter", "Stufe 1 · Hand und Werkbank · von Anfang an",
  "Grundmaterial bleibt frei. Vorschlag: ESRPG-„Cloth“ (3 Faser) und unser Leinen (4 Faser) zu einem Stoff zusammenlegen – heute gibt es zwei fast gleiche.",
  ["Workbench_Cloth", "Ash_Recipe_Linen", "Workbench_Planks"]),
 ("g04", "Holzbau", "Stufe 1 · Bauen · Beruf Holz und Bauhandwerk",
  "Alle Holz-Bauteile bleiben. Fundament, Wand, Decke, Tür- und Fensterrahmen, Zaun sind Start-Bauteile; Treppen, Schrägen und Dach kommen mit Berufsstufe 2. "
  "Entschieden 05.10.: Das Dach wird ein Strohdach (Stroh aus Faser oder Schilf statt Palmblättern). Ob sich Bauteile sperren lassen, muss ich noch prüfen.",
  ["Modular_Foundation", "Modular_Triangle_Foundation", "Modular_Ramp", "Modular_Ceiling", "Modular_Triangle_Ceiling", "Modular_Wall",
   "Modular_Doorframe", "Modular_Windowframe", "Modular_Fence", "Modular_Stairs", "Modular_Sloped_Wall_Left", "Modular_Sloped_Wall_Right",
   "Modular_Top_Triangle_Wall", "Modular_Roof", "Modular_Half_Roof"]),
 ("g05", "Palisaden und Zäune", "Stufe 1 · Werkbank · Beruf Holz und Bauhandwerk",
  "Bleiben. Einfacher Zaun von Anfang an, Palisade und Tor mit Berufsstufe 2. Das Tor mit Seesternen fällt weg.",
  ["Building_SpikedWall", "Building_SpikedWall_Fortified", "Building_SpikedWall_Gate", "Building_Farming_Fence_Large_001",
   "Building_Farming_Fence_Large_002", "Building_Farming_Fence_Large_003", "Building_Farming_Fence_Short_001",
   "Building_Farming_Fence_Short_002", "Building_Farming_Fence_Gate_001"]),
 ("g06", "Steinbau", "Stufe 2 bis 3 · Bauen · Beruf Holz und Bauhandwerk",
  "Bleibt, wird aber eine höhere Stufe: Steinbau erst mit Berufsstufe 3 oder über ein gefundenes Baubuch. Später mit Mörtel (Stufe 4 der Leiter).",
  ["Modular_Stone_*"]),
 ("g07", "Bogen, Armbrust, Munition", "Stufe 1 und 3 · Werkbank · Beruf Holz",
  "Bogen und Pfeile: Stufe 1, der Bogen als erstes Rezept zum Finden oder mit Berufsstufe 2. Armbrust und Bolzen brauchen Eisen: Stufe 3. "
  "Die Knochen-Armbrust fällt weg.",
  ["Weapon_Bow", "Ammo_Arrow", "Weapon_Crossbow", "Ammo_Bolt", "Weapon_Crossbow_002"]),
 ("g08", "Kleidung aus Faser und Leinen", "Stufe 1 · Hand und Werkbank · Beruf Leder und Schneidern",
  "Seil-Schuhe, -Handschuhe, -Hose und unser Leinen-Satz bleiben, dazu der Holzhut. Seil-Sachen von Anfang an, Leinen mit Berufsstufe 2.",
  ["Equipment_RopeShoes", "Equipment_RopeGloves", "Equipment_RopePants", "Equipment_WoodenHat", "Ash_Recipe_Linen_Body", "Ash_Recipe_Linen_Legs"]),
 ("g09", "ESRPG-Stoffkleidung", "Werkbank · Vorschlag: raus",
  "Hose, Kopf, Hände, Körper, Schuhe, Pantoffeln, blauer Hut aus ESRPG doppeln unsere Leinen-Kleidung und haben die Low-Poly-Optik. "
  "Vorschlag: aus den Listen nehmen. Falls du einzelne Teile behalten willst, schreib es dazu.",
  ["Equipment_Pants", "Equipment_Head", "Equipment_Hands", "Equipment_Body", "Equipment_Feet", "Equipment_LeatherShoes",
   "Equipment_Slippers", "Equipment_BlueHat"]),
 ("g10", "Wolle, Fell und Leder", "Stufe 2 · Werkbank und Lagerfeuer · Beruf Leder und Schneidern",
  "Unser Woll- und Leder-Satz, Gerben und die Schlafrolle bleiben und werden die zweite Stufe des Schneiderns. "
  "Voraussetzung: Wolle, Fell und Sehnen brauchen Quellen im Tal (Schafe oder Fund, Kadaver). Gerben am Lagerfeuer bekommt später ein Gerbgestell.",
  ["Ash_Recipe_Wool_Body", "Ash_Recipe_Wool_Legs", "Ash_Recipe_Leather_Body", "Ash_Recipe_Leather_Legs", "Ash_Recipe_Leather", "Ash_Recipe_Bedroll"]),
 ("g11", "ESRPG-Lederteile mit Eisen und Gold", "Werkbank · Vorschlag: raus",
  "Helle und dunkle Lederstiefel, -handschuhe, -hosen bestehen in ESRPG aus Stoff plus Eisen oder Gold. Vorschlag: raus; "
  "später als echte Lederrüstung der Stufe 2 bis 3 neu anlegen.",
  ["Equipment_LightLeatherBoots", "Equipment_DarkLeatherBoots", "Equipment_LightLeatherGloves", "Equipment_DarkLeatherGloves",
   "Equipment_LightLeatherPants", "Equipment_DarkLeatherPants"]),
 ("g12", "Taschen und Rucksack", "Stufe 1 und 3 · Beruf Leder und Schneidern",
  "Die Tasche bleibt als Stufe 1 (Berufsstufe 2). Der große Rucksack braucht Eisen: Stufe 3, als Rezept zum Finden.",
  ["Equipment_Backpack_Bag", "Equipment_Backpack_Backpack"]),
 ("g13", "Schmelzen und Metallteile", "Stufe 3 · Schmelzofen und Werkbank · Beruf Schmieden",
  "Schmelzofen, Eisenbarren, Schlüssel, Dietrich und Metallschloss werden die Grundstufe des Schmiedens. Der Ofen ist das erste Rezept, das man finden oder sich erarbeiten muss. "
  "Der Kolben (Piston) fällt weg, das Pressfass bekommt ein anderes Rezept.",
  ["Character_Furnace", "Furnace_IronIngot", "Character_Key", "Workbench_LockPick", "Workbench_MetalLock", "Workbench_Piston"]),
 ("g14", "Eisenwerkzeug", "Stufe 3 · Werkbank, später Schmiede · Beruf Schmieden",
  "Eisenbeil, Eisenhacke, Schaufel, Angel, Gießkanne bleiben: Schmieden Stufe 1 bis 2. Die beiden Reparatur-Kits: siehe eigene Gruppe.",
  ["Workbench_MetalHatchet", "Workbench_MetalPickaxe", "Workbench_Shovel", "Usable_FishingRod", "Usable_WateringCan"]),
 ("g15", "Eisenwaffen", "Stufe 3 · Werkbank, später Schmiede · Beruf Schmieden",
  "Schwert, Eisenspeer, Axt, Hammer, Stangenwaffe, grobes Eisenschwert, Wurfklinge und Falle bleiben: Schmieden Stufe 2 bis 3, die besten nur mit Bauplan. "
  "Das „elegante Entermesser“ wird umbenannt (Säbel) oder fällt weg; der goldene Degen fällt weg.",
  ["Workbench_Sword", "Workbench_MetalSpear", "Weapon_Metal_Axe", "Weapon_Metal_Hammer", "Weapon_Metal_Polearm", "Equipment_RoughIronSword",
   "Equipment_ElegantCutlass", "Equipment_Rapier", "Weapon_ThrowingBlade", "Building_Trap"]),
 ("g16", "Eisenrüstung", "Stufe 3 · Werkbank, später Schmiede · Beruf Schmieden",
  "Eisenjacke und Eisenhelm bleiben als erste Metallrüstung (Schmieden Stufe 3). Für eine ganze Rüstung fehlen Hose, Handschuhe, Stiefel – kommt in die Lückenliste.",
  ["Equipment_MetalJacket", "Equipment_MetalHat"]),
 ("g17", "Gold-Sachen und Zauberhüte", "Vorschlag: raus",
  "Goldjacke, Goldhut, seltener Hut, zwei Zauberhüte, Goldbarren aus Goldplatten: passen nicht zur Welt. Aus den Listen nehmen.",
  ["Equipment_GoldJacket", "Equipment_GoldHat", "Equipment_RareHat", "Equipment_MagicHat_1", "Equipment_MagicHat_2", "Furnace_GoldPlateIngot"]),
 ("g18", "Truhen, Türen, Schlösser aus Eisen", "Stufe 3 · Werkbank · Beruf Holz und Bauhandwerk",
  "Große Lagertruhe, verstärkte Tür, Metall-Türschloss bleiben als Stufe 3 (brauchen Eisenteile vom Schmied – gut fürs Zusammenspiel im Koop).",
  ["Workbench_StorageChest", "Workbench_Reinforced_Door", "Workbench_MetalDoorLock"]),
 ("g19", "Möbel und Einrichtung", "Stufe 1 bis 2 · Werkbank · Beruf Holz und Bauhandwerk",
  "Tische, Hocker, Regale, Wand- und Standfackel, Töpfe, Puppe und Übungspuppe bleiben. Einfache Stücke mit Berufsstufe 1 bis 2. "
  "Regal 001 braucht Glas, Übungspuppe braucht Palmblätter – Zutaten werden angepasst.",
  ["Building_Decoration_Table_*", "Building_Decoration_Stool_*", "Building_Decoration_Shelf_*", "Building_Decoration_Wall_Torch",
   "Building_Decoration_Standing_Torch", "Building_Decoration_Pot_*", "Building_Mannequin", "Workbench_Dummy"]),
 ("g20", "Teppiche und Bilder", "Werkbank · entschieden: nur als Funde",
  "7 Teppiche und 12 Bilder. Entschieden 05.10.: aus der normalen Liste nehmen und als Schmuck-Baupläne zum Finden verteilen – gibt Beute einen Reiz, ohne die Werkbank zu verstopfen. "
  "Ob die Motive der Bilder zur Welt passen, musst du dir ansehen.",
  ["Building_Decoration_Carpet_*", "Building_Decoration_Picture_*"]),
 ("g21", "Kochen am Feuer", "Stufe 1 · Lagerfeuer · von Anfang an",
  "Fleisch und die vier Fische braten bleibt frei. Verbranntes Fleisch bleibt als Strafe fürs Vergessen. Krabbenfleisch fällt weg (es gibt keine Krabben).",
  ["Campfire_CookedMeat", "Campfire_BurnedMeat", "Usable_CookedFish_*", "Campfire_CookedCrabMeat", "Campfire_BurnedCrabMeat"]),
 ("g22", "Heilung und Kräuter", "Stufe 1 · Hand und Mörser · von Anfang an",
  "Unsere Verbände und Kräutertränke bleiben Start-Rezepte. Sie werden später die Grundstufe der Heilkunde.",
  ["Ash_Recipe_Bandage", "Ash_Recipe_MossBandage", "Ash_Recipe_HerbalDrink", "Ash_Recipe_NettleDrink"]),
 ("g23", "ESRPG-Alchemie", "Mörser, Mühlstein, Kessel, Pressfass · Vorschlag: vorerst raus",
  "Rote und blaue Blumen zerreiben, rote/blaue Tränke, Essenzen, Kräuterbasis (braucht Palmblätter), Kessel, Mühlstein, Pressfass. "
  "Vorschlag: aus den Listen nehmen, bis der Beruf Alchemie gebaut wird – dann mit eigenen Zutaten neu ordnen.",
  ["Mortar_ShreddedRedFlowers", "Millstone_ShreddedRedFlowers", "Mortar_ShreddedBlueFlowers", "Millstone_ShreddedBlueFlowers",
   "AlchemicalCauldron_RedDrink", "AlchemicalCauldron_BlueDrink", "AlchemicalCauldron_HerbalDrink", "AlchemicalCauldron_FHerbalDrink",
   "AlchemicalCauldron_DistilledEssence", "PressBarrel_HerbalBase", "Workbench_AlchemicalCauldron", "Workbench_Millstone", "Workbench_PressBarrel"]),
 ("g24", "Wasserbehälter: Trinkschlauch, Tonkrug, Glas", "Stufe 1 bis 3 · entschieden: drei Behälter nacheinander",
  "Entschieden 05.10.: erst der Leder-Trinkschlauch (Stufe 1, Beruf Leder und Schneidern), dann der Tonkrug aus Lehm (gebrannt am Lagerfeuer oder Ofen), dann Glas (braucht Sand und den Schmelzofen, Stufe 3). "
  "Alle drei lassen sich am Brunnen, Wasserspeicher und am Fluss füllen. Trinkschlauch und Tonkrug sind neue Gegenstände; der heutige Glaskrug wird zur dritten Stufe. "
  "Offen: ob die Behälter verschieden viel fassen (z. B. 2, 3, 5 Schlucke). Wasserspeicher bleibt als Stufe 3.",
  ["Well_WaterJar", "WaterStorage_WaterJar", "Building_WaterStorage", "Workbench_Jar", "Furnace_Glass"]),
 ("g25", "Landwirtschaft und Tiere", "Werkbank · eigener Beruf, später",
  "Beete, Hühner- und Schweinestall, Futtertröge, Schlammpfuhl, Kompost, Dünger, Maisschrot. "
  "Vorschlag: vorerst unverändert an der Werkbank lassen und nicht sortieren; wird mit dem Beruf Landwirtschaft geordnet. Zutaten mit Palmblättern und Glas werden dann ersetzt.",
  ["Building_Farming_CropPlot_*", "Building_Farming_ChickenCoop", "Building_Farming_ChickenFeeder", "Building_Farming_PigCoop",
   "Building_Farming_PigFeeder", "Building_Farming_MudPile", "Workbench_CompostBin", "AlchemicalCauldron_Fertilizer", "Component_ShreddedCorn"]),
 ("g26", "Reparatur-Kits", "Hand und Werkbank · offen",
  "Leichtes und großes Reparatur-Kit. Da die Werkbank künftig gegen Material repariert: Vorschlag, nur das leichte Kit als Notlösung für unterwegs zu behalten (Stufe 3, Schmieden) und das große zu streichen.",
  ["RepairKit_Light", "RepairKitAdvanced"]),
 ("g27", "Knochenwaffen", "Stufe 1 · Hand · entschieden: auf unsere Knochen umstellen",
  "Knochenhammer und Knochen-Stangenwaffe brauchen heute Quest-Knochen. Entschieden 05.10.: auf unsere Knochen (liegen im Tal, hatten bisher keinen Zweck) umstellen und als Stufe-1-Waffen behalten.",
  ["Weapon_Bone_Hammer", "Weapon_Bone_Polearm"]),
 ("g28", "Passt nicht zur Welt", "Vorschlag: raus",
  "Kühlschrank, Flüssigbrennstoff (3), Aquarium, Schwefel und Pulver (4), Pökelsalz (2), Seestern-Sachen (Splitter, Axt, Zauntor, Meertrank), kaputte Schaufel, Schaufelständer. Aus den Listen nehmen.",
  ["Workbench_Fridge", "AlchemicalCauldron_Fuel_*", "Building_Decoration_Aqua_001", "Mortar_Sulfur", "Millstone_Sulfur", "Mortal_Powder",
   "Millstone_Powder", "Mortar_CanningSalt", "Millstone_CanningSalt", "Mortar_StarfishFractions", "Millstone_StarfishFractions",
   "Weapon_Starfish_Axe", "Building_Farming_Fence_Gate_002", "AlchemicalCauldron_SeaDrink", "Character_BrokenShovel", "Building_Decoration_ShovelStand"]),
 ("g29", "Schusswaffen und Sprengstoff", "schon heute in keiner Liste · bleibt draußen",
  "Pistolen, Gewehre, Granatwerfer, Munition, Bomben, Zünder, Mine. Stehen schon in keiner Liste. Vorschlag: so lassen, nie anbieten.",
  ["Ranged_*", "Ammo_Pistol", "Ammo_Blunderbuss", "Ammo_Rifle", "Ammo_AssaultRifle", "Weapon_AssaultRifle", "Weapon_GoldBlunderbuss",
   "Weapon_GrenadeLauncher", "Ammo_GrenadeLauncher", "Weapon_Bomb", "Weapon_Bomb_Contact", "Weapon_Bomb_Remote", "Tool_Detonator", "Building_Trap_Mine"]),
 ("g30", "Forschung und ESRPG-Quests", "Forschungstisch · unverändert, später",
  "Forschungstisch, Schriftrolle und Buch des Wissens (geben nur Erfahrung) und die fünf ESRPG-Quest-Rezepte. "
  "Vorschlag: Forschungstisch vorerst aus der Werkbank nehmen; er könnte später die Station werden, an der man gefundene Baupläne lernt. Quest-Rezepte bleiben unangetastet.",
  ["Workbench_ResearchTable", "ResearchTable_Scrollofknowledge", "ResearchTable_Bookofknowledge", "Quest_*"]),
]

where = collections.defaultdict(list)
for l in C:
    for h in l["Blueprints"]:
        where[h["RowName"]].append(l["Name"])


def short(n):
    for p in ("Component_", "Usable_", "Building_", "Tool_", "Weapon_", "Equipment_"):
        if n.startswith(p):
            return n[len(p):]
    return n


recipes = {}
for r in B:
    res = ", ".join((f'{x["Amount"]}x ' if x["Amount"] != 1 else "") + short(x["ItemHandle"]["RowName"]) for x in r["ResultItems"]) or "Baukosten"
    req = ", ".join(f'{x["Amount"]} {short(x["ItemHandle"]["RowName"])}' for x in r["RequiredItems"])
    recipes[r["Name"]] = {"name": r["Name"], "wo": "/".join(where.get(r["Name"], ["–"])), "ergebnis": res, "zutaten": req}

used = collections.Counter()
out = []
for gid, title, line, proposal, pats in G:
    names = []
    for p in pats:
        hit = [n for n in recipes if (n.startswith(p[:-1]) if p.endswith("*") else n == p)]
        if not hit:
            raise SystemExit(f"{gid}: kein Rezept für {p}")
        names += hit
    for n in names:
        used[n] += 1
    out.append({"id": gid, "titel": title, "zeile": line, "vorschlag": proposal, "rezepte": [recipes[n] for n in names]})
double = [n for n, c in used.items() if c > 1]
missing = [n for n in recipes if n not in used]
if double or missing:
    raise SystemExit(f"doppelt {double}\nfehlt {missing}")
path = os.path.join(ROOT, "docs/analysis/crafting-gruppen.json")
json.dump(out, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{len(out)} Gruppen, {len(recipes)} Rezepte -> {path}")
for g in out:
    print(f'  {g["id"]} {len(g["rezepte"]):3d}  {g["titel"]}')
