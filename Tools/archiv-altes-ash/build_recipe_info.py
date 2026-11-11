"""Crafting Task 2: erzeugt Tools/ash_tables/ash_recipe_info.csv – je Rezept Stufe der Leiter, Beruf, Berufsstufe,
Freischalt-Art, Berufs-Erfahrung, Qualität und Liste. Quelle: docs/analysis/crafting-gruppen.json (von S7even am 05.10.
durchgegangen) + die Regeln hier. Ändert keine Spieltabellen (das macht Tools/ash_tables/apply_recipe_info.py).
Aufruf: python Tools/build_recipe_info.py   danach: python Tools/check_recipe_info.py
Gefahrlos prüfen: python Tools/build_recipe_info.py --pruefen   schreibt nichts, zeigt die Unterschiede zur Datei (Rückgabe 1 = anders).
Nie Zeilen von Hand in ash_recipe_info.csv eintragen: der nächste Lauf streicht sie. Neue Rezepte gehören in ash_recipe_extra.csv.

Neue Rezepte (Task 10) und geänderte Listen kommen aus Tools/ash_tables/ash_recipe_extra.csv (Row,Group,List): unbekannte Rezepte
werden ihrer Gruppe angehängt und bekommen deren Regeln (GROUP/ONE), die Liste kommt aus der Extra-Datei. Der Tabellen-Export
Tools/ash_tables/frozen/*_vor_Task3.json ist der eingefrorene Stand vor Task 3 (aus Git, Commit vor 7f975f4be): Rezeptlisten
von damals – heute stehen in DT_CraftingLists nur noch Start-Rezepte. export_tables.py darf die DT_*.json frei auffrischen.

Freischalt-Arten: Start = steht in der Liste, kann jeder · Beruf = lernt man mit der Berufsstufe · Fund = nur über Bauplan ·
Raus = wird nirgends angeboten · Fest = gehört zu keiner Liste und bleibt unberührt (Baukosten Modular_*, ESRPG-Quests)."""
import csv
import difflib
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
groups = json.load(open(os.path.join(ROOT, "docs/analysis/crafting-gruppen.json"), encoding="utf-8"))
lists = {}
for l in json.load(open(os.path.join(ROOT, "Tools/ash_tables/frozen/DT_CraftingLists_vor_Task3.json"), encoding="utf-8")):
    for h in l["Blueprints"]:
        lists.setdefault(h["RowName"], []).append(l["Name"])

# Vorgabe je Gruppe: (Stufe, Beruf, Freischalt-Art, Berufsstufe)
GROUP = {
    "g01": (1, "Holz", "Start", 1), "g02": (1, "Holz", "Start", 1), "g03": (1, "", "Start", 0), "g04": (1, "Holz", "Fest", 0),
    "g05": (1, "Holz", "Start", 1), "g06": (2, "Holz", "Fest", 0), "g07": (1, "Holz", "Start", 1), "g08": (1, "Leder", "Start", 1),
    "g09": (1, "", "Raus", 0), "g10": (2, "Leder", "Beruf", 3), "g11": (3, "", "Raus", 0), "g12": (1, "Leder", "Beruf", 2),
    "g13": (3, "Schmieden", "Beruf", 2), "g14": (3, "Schmieden", "Beruf", 2), "g15": (3, "Schmieden", "Beruf", 3),
    "g16": (3, "Schmieden", "Beruf", 4), "g17": (3, "", "Raus", 0), "g18": (3, "Holz", "Beruf", 4), "g19": (1, "Holz", "Beruf", 2),
    "g20": (1, "Holz", "Fund", 1), "g21": (1, "", "Start", 0), "g22": (1, "", "Start", 0), "g23": (3, "", "Raus", 0),
    "g24": (1, "", "Start", 0), "g25": (1, "", "Start", 0), "g26": (3, "Schmieden", "Beruf", 2), "g27": (1, "Holz", "Start", 1),
    "g28": (1, "", "Raus", 0), "g29": (3, "", "Raus", 0), "g30": (1, "", "Start", 0),
}
# Ausnahmen je Rezept: Name -> (Stufe, Beruf, Freischalt-Art, Berufsstufe); None = Wert der Gruppe behalten
ONE = {
    # 28.10. (Kapitel Bauen, Aufgabe 0): Handzeilen aus Essen-Umzug (ba70ecb74) und Kleidung (d3fb60e2a) in die Quelle übernommen, Werte unverändert
    "Usable_CookedFish_3": (1, "", "Raus", 0), "Usable_CookedFish_4": (1, "", "Raus", 0), "Ash_Recipe_Linen_Feet": (1, "Leder", "Beruf", 2),
    # 28.10. Kapitel Bauen: ESRPG-Tür/-Fenster und Giebelwand/halbes Strohdach durch House-Forge-Teile ersetzt (Sperrliste)
    "Character_Door": (1, "", "Raus", 0), "Character_Window": (1, "", "Raus", 0), "Workbench_Reinforced_Door": (1, "", "Raus", 0),
    "Ash_Recipe_Build_RoofWall": (1, "", "Raus", 0), "Ash_Recipe_Build_TopRoof": (1, "", "Raus", 0),
    "Ash_Recipe_Build_Stone_RoofWall": (1, "", "Raus", 0), "Ash_Recipe_Build_Stone_TopRoof": (1, "", "Raus", 0),
    # g05 Palisaden: einfache Zäune sind Start, Palisaden Holz 2, das Tor mit Eisenteil Holz 3
    "Building_SpikedWall": (1, "Holz", "Beruf", 2), "Building_SpikedWall_Fortified": (1, "Holz", "Beruf", 2),
    "Building_SpikedWall_Gate": (1, "Holz", "Beruf", 2), "Building_Farming_Fence_Gate_001": (3, "Holz", "Beruf", 3),
    # g07 Bogen: Pfeile frei, Bogen Holz 2, Armbrust und Bolzen (Eisen) Holz 3, Knochen-Armbrust raus
    # S7even 19.10. abends: Holzbogen von Anfang an (1 Weichholz + 1 Pflanzenschnur); Hartholzbogen Stufe 2, Holz 2 (2 Hartholz + 1 Sehne)
    "Weapon_Bow": (1, "Holz", "Start", 1), "Weapon_Crossbow": (3, "Holz", "Beruf", 3), "Ammo_Bolt": (3, "Holz", "Beruf", 3),
    "Weapon_Crossbow_002": (1, "", "Raus", 0),
    # g08 Kleidung: Seil-Sachen und Holzhut frei, Leinen-Satz Leder 2
    "Ash_Recipe_Linen_Body": (1, "Leder", "Beruf", 2), "Ash_Recipe_Linen_Legs": (1, "Leder", "Beruf", 2),
    # g10: Gerben und Schlafrolle bleiben frei (ohne Leder kein Aufstieg im Beruf und kein Trinkschlauch)
    "Ash_Recipe_Leather": (2, "Leder", "Start", 1), "Ash_Recipe_Bedroll": (1, "Leder", "Start", 1),
    # g12: großer Rucksack braucht künftig dickes Leder (Korrektur S7even 05.10.) – das gibt es erst mit Stufe 2 der Leiter
    "Equipment_Backpack_Backpack": (2, "", "Raus", 0),
    # g13: den Schmelzofen baut der Bauhandwerker (Holz 2) – sonst käme niemand ans erste Eisen; Barren schmelzen ist frei
    "Character_Furnace": (3, "Holz", "Beruf", 2), "Workbench_Piston": (3, "", "Raus", 0),
    # Kupfer-Stufe 11.10. (S7even: Stein-Kupfer-Eisen-Stahl, Klumpen als Zwischenschritt, neuer Amboss): Erz -> Klumpen (Schmelzofen),
    # Klumpen -> Barren (Amboss) frei; Kupferwerkzeuge Schmieden 1; Amboss baut der Bauhandwerker (Holz 2) wie den Schmelzofen.
    # Das alte ESRPG-Rezept Erz -> Barren direkt fällt weg.
    "Furnace_IronIngot": (3, "", "Raus", 0),
    "Ash_Recipe_CopperLump": (2, "Schmieden", "Start", 1), "Ash_Recipe_IronLump": (3, "Schmieden", "Start", 1),
    "Ash_Recipe_CopperIngot": (2, "Schmieden", "Start", 1), "Ash_Recipe_IronIngot": (3, "Schmieden", "Start", 1),
    "Ash_Recipe_CopperHatchet": (2, "Schmieden", "Start", 1), "Ash_Recipe_CopperPickaxe": (2, "Schmieden", "Start", 1),
    "Ash_Recipe_CopperKnife": (2, "Schmieden", "Start", 1), "Ash_Recipe_Anvil": (2, "Holz", "Beruf", 2),
    # Kapitel 16 (29.10.): Schneiderbank baut jeder von Anfang an; die acht Kleidungsrezepte (Leder-Beruf) wandern von der Werkbank dorthin
    "Ash_Recipe_TailorBench": (1, "Holz", "Start", 1),
    # Alchemiestation (02.11., Vorschläge 5 und 6 vom 31.10.): Bau an der Werkbank ab Holz 3; die vier Rezepte frei an der Station
    "Workbench_PressBarrel": (3, "Holz", "Beruf", 3), "PressBarrel_HerbalBase": (1, "", "Start", 0),   # Pressfass 02.11. (S7even), Werte: Vorschlag 31.10.
    "Ash_Recipe_AlchemyTable": (2, "Holz", "Beruf", 3),
    "AlchemicalCauldron_DistilledEssence": (1, "", "Start", 0), "AlchemicalCauldron_HerbalDrink": (1, "", "Start", 0), "AlchemicalCauldron_FHerbalDrink": (1, "", "Start", 0),
    "Ash_Recipe_CookingPot": (2, "Schmieden", "Beruf", 2),   # S7even 02.11.: braucht Kupfer, darum hinter Schmieden 1 (Schmieden 1 kann jeder, Stufe 2 ist die erste Schwelle)
    "Building_Farming_ChickenFeeder": (3, "Schmieden", "Beruf", 2),   # S7even 02.11.: braucht Eisenschaufel, darum auf deren Stufe
    "Ash_Recipe_TanningRack": (1, "Holz", "Start", 1),   # Kapitel 16: Gerbgestell, dorthin wandert das Leder-Rezept
    "Workbench_Dummy": (1, "Holz", "Start", 1),   # Zielattrappe ab Spielstart an der Werkbank (Testmap V2, 29.10.; stand nur von Hand in der CSV)
    "Ash_Recipe_Well": (1, "Holz", "Start", 1),   # Kapitel 16: Brunnen von Anfang an (S7even 29.10.)
    "Ash_Recipe_CharcoalKiln": (1, "Holz", "Start", 1), "Ash_Recipe_Charcoal": (1, "Holz", "Start", 1),   # Kapitel 16: Köhlermeiler und Holzkohle von Anfang an (S7even 29.10.)
    "Ash_Recipe_BeeSkep": (1, "Holz", "Start", 1),   # Kapitel 16: Bienenkorb von Anfang an (S7even 29.10.)
    "Ash_Recipe_Larder": (1, "Holz", "Start", 1),   # Kapitel 16: Vorrat statt Kühlschrank, von Anfang an (S7even 29.10.)
    "Ash_Recipe_MasonBench": (2, "Holz", "Beruf", 2),   # Kapitel 16: Steinmetzbank wie der Steinbau, der dort entsteht (S7even 29.10.)
    "Ash_Recipe_ChestMedium": (2, "Holz", "Beruf", 2),   # Kapitel 16: mittlere von drei Truhen (S7even 31.10.)
    "Ash_Recipe_Stall": (1, "", "Raus", 0),   # 02.11.: der eine Stall ist der Holzstall (S7even), Scheunenstall nicht mehr an der Werkbank
    **{r: (1, "Holz", "Start", 1) for r in ("Ash_Recipe_Zaun", "Ash_Recipe_ZaunTor", "Ash_Recipe_ZaunPfosten", "Ash_Recipe_Trog", "Ash_Recipe_Stall_Holz")},   # Zucht 31.10.: stand nur von Hand in der CSV
    # 02.11. Handtest Punkt 3 (S7even: „mit lvl 1 kann man schon die weide sachen aus stein craften“): wie der übrige Steinbau Holz 2 an der Steinmetzbank
    **{r: (2, "Holz", "Beruf", 2, 10.0) for r in ("Ash_Recipe_Zaun_Stein", "Ash_Recipe_ZaunTor_Stein", "Ash_Recipe_ZaunPfosten_Stein")},
    "Ash_Recipe_HunterBow": (2, "Holz", "Beruf", 2),
    # S7even 17.10.: Bögen zusätzlich aus Pflanzenschnur statt Sehnen (Bogen-Kapitel) – gleiche Freischaltung
    "Ash_Recipe_HunterBow_Pflanzenschnur": (2, "Holz", "Beruf", 2),
    # Werkzeug-Leiter 11.10. (docs/analysis/2026-10-05-crafting-leiter.md): Stiele je Stufe, Eisen an den Amboss, Stahl, Pfeile aus Stock
    "Ash_Recipe_HandleWood": (2, "Holz", "Start", 1), "Ash_Recipe_HandleOak": (3, "Holz", "Beruf", 2), "Ash_Recipe_HandleAsh": (4, "Holz", "Beruf", 3),
    "Ash_Recipe_ArrowWood": (1, "Holz", "Start", 1),
    "Ash_Recipe_CopperHoe": (2, "Schmieden", "Start", 1), "Ash_Recipe_CopperHammer": (2, "Schmieden", "Start", 1),
    "Workbench_MetalHatchet": (3, "", "Raus", 0), "Workbench_MetalPickaxe": (3, "", "Raus", 0), "Workbench_Shovel": (3, "", "Raus", 0),
    "Ash_Recipe_IronHatchet": (3, "Schmieden", "Beruf", 2), "Ash_Recipe_IronPickaxe": (3, "Schmieden", "Beruf", 2),
    "Ash_Recipe_IronShovel": (3, "Schmieden", "Beruf", 2), "Ash_Recipe_IronKnife": (3, "Schmieden", "Beruf", 2),
    "Ash_Recipe_IronHoe": (3, "Schmieden", "Beruf", 2), "Ash_Recipe_IronHammer": (3, "Schmieden", "Beruf", 2), "Ash_Recipe_ArrowIron": (3, "Schmieden", "Beruf", 2),
    "Ash_Recipe_SteelLump": (4, "Schmieden", "Beruf", 3), "Ash_Recipe_SteelIngot": (4, "Schmieden", "Beruf", 3),
    "Ash_Recipe_SteelHatchet": (4, "Schmieden", "Beruf", 3), "Ash_Recipe_SteelPickaxe": (4, "Schmieden", "Beruf", 3),
    "Ash_Recipe_SteelShovel": (4, "Schmieden", "Beruf", 3), "Ash_Recipe_SteelKnife": (4, "Schmieden", "Beruf", 3),
    "Ash_Recipe_SteelHoe": (4, "Schmieden", "Beruf", 3), "Ash_Recipe_SteelHammer": (4, "Schmieden", "Beruf", 3), "Ash_Recipe_ArrowSteel": (4, "Schmieden", "Beruf", 3), "Ash_Recipe_Grindstone": (2, "Schmieden", "Start", 1), "Ash_Recipe_QuenchTrough": (2, "Schmieden", "Beruf", 2), "Ash_Recipe_Bellows": (3, "Schmieden", "Beruf", 3), "Ash_Recipe_Forge": (3, "", "Raus", 0),
    # Schwert-Kapitel 22.10. (Plan 2026-10-21-schwert, Aufgabe 5): Holzschwert frei an der Werkbank, Stahlschwert wie die Stahlwerkzeuge
    "Ash_Recipe_WoodSword": (1, "Holz", "Start", 1), "Ash_Recipe_SteelSword": (4, "Schmieden", "Beruf", 3),
    # g15: die schweren Waffen eine Stufe später, goldener Degen raus
    "Weapon_Metal_Axe": (3, "Schmieden", "Beruf", 4), "Weapon_Metal_Hammer": (3, "Schmieden", "Beruf", 4),
    "Weapon_Metal_Polearm": (3, "Schmieden", "Beruf", 4), "Equipment_ElegantCutlass": (3, "Schmieden", "Beruf", 4),
    "Equipment_Rapier": (3, "", "Raus", 0),
    # g19 Möbel: das Einfachste ist frei, Glas- und Eisenteile später
    "Building_Decoration_Stool_001": (1, "Holz", "Start", 1), "Building_Decoration_Table_002": (1, "Holz", "Start", 1),
    "Building_Decoration_Wall_Torch": (1, "Holz", "Start", 1), "Building_Decoration_Standing_Torch": (1, "Holz", "Start", 1),
    "Building_Decoration_Shelf_001": (3, "Holz", "Beruf", 3), "Building_Mannequin": (3, "Holz", "Beruf", 3),
    # g21: Krabbenfleisch gibt es nicht
    "Campfire_CookedCrabMeat": (1, "", "Raus", 0), "Campfire_BurnedCrabMeat": (1, "", "Raus", 0),
    # g24 Wasser: Wasserspeicher (Eisen) Holz 3, Glaskrug Schmieden 2
    "Building_WaterStorage": (3, "Holz", "Beruf", 3), "Workbench_Jar": (3, "Schmieden", "Beruf", 2), "Furnace_Glass": (3, "Schmieden", "Start", 1),
    # g26: nur das leichte Kit bleibt
    "RepairKitAdvanced": (3, "", "Raus", 0),
    # g24 (Task 10): Trinkschlauch = Beruf Leder Stufe 1 (Start, Erfahrung 5); Tonkrug formen/brennen ohne Beruf
    "Ash_Recipe_Waterskin": (1, "Leder", "Start", 1),
    # g03 (Task 10): Stoff und Leinen sind ein Material – der ESRPG-Stoff wird nicht mehr hergestellt
    "Workbench_Cloth": (1, "", "Raus", 0),
    # g30: Forschungstisch raus; Schriftrolle/Buch ebenso, Abnahme 29.10. (S7even)
    "Workbench_ResearchTable": (3, "", "Raus", 0),
    "ResearchTable_Scrollofknowledge": (1, "", "Raus", 0), "ResearchTable_Bookofknowledge": (1, "", "Raus", 0),
    # g02 (07.10.): Bauplan-Rad raus – Hausteile stellt man als Gegenstände her (Tools/gen_build_items.py)
    "Character_BuildingPlan": (1, "", "Raus", 0),
    # Farming 28.10. (Plan 2026-10-28-farming, Aufgaben 4 und 10): Gießkanne an der Werkbank aus Kupfer statt ESRPG (4 Eisen,
    # 12 Leinen, 6 Krüge); kleines Beet, Kanne, Komposter Landwirtschaft 1, mittleres Beet 2, großes Beet 3
    "Usable_WateringCan": (3, "", "Raus", 0), "Ash_Recipe_WateringCan": (2, "Landwirtschaft", "Start", 1),
    "Building_Farming_CropPlot_Small": (1, "Landwirtschaft", "Start", 1), "Workbench_CompostBin": (1, "Landwirtschaft", "Start", 1),
    "Building_Farming_CropPlot_Medium": (1, "Landwirtschaft", "Beruf", 2), "Building_Farming_CropPlot_Large": (2, "Landwirtschaft", "Beruf", 3),
    # Farming Aufgabe 11: Samen aus Früchten gewinnen (Werkbank, 1 Frucht -> 2 Samen) ab Landwirtschaft 2
    **{f"Ash_Recipe_Seeds_{s}": (1, "Landwirtschaft", "Beruf", 2, 2.0) for s in ("Beet", "Cabbage", "Pepper", "Corn", "Pumpkin")},
}
# Hausteile als Gegenstände (S7even 07.10., Tools/gen_build_items.py), Rezepte Ash_Recipe_Build_*: Holzteile frei an Figur und
# Werkbank, Steinteile Holz 2 an der Steinmetzbank (seit 29.10., vorher Werkbank); wenig Erfahrung je Teil, weil man viele baut. Fünfter Wert = Erfahrung statt der Regel.
BUILD = {"g04": (1, "Holz", "Start", 1, 2.0), "g06": (2, "Holz", "Beruf", 2, 10.0)}

# Extra-Rezepte (Task 10): neue Rezepte an ihre Gruppe hängen, Liste aus der Extra-Datei (auch für bekannte Rezepte)
known = {r["name"] for g in groups for r in g["rezepte"]}
for e in csv.DictReader(open(os.path.join(ROOT, "Tools/ash_tables/ash_recipe_extra.csv"), encoding="utf-8")):
    if e["Row"] not in known:
        next(g for g in groups if g["id"] == e["Group"])["rezepte"].append({"name": e["Row"]})
    lists[e["Row"]] = [x for x in e["List"].split("/") if x]

rows = []
for g in groups:
    for r in g["rezepte"]:
        n = r["name"]
        tier, prof, unlock, lvl, *fix_xp = ONE.get(n) or (BUILD[g["id"]] if n.startswith("Ash_Recipe_Build_") else GROUP[g["id"]])
        lst = "/".join(lists.get(n, []))
        if not lst and unlock in ("Start", "Beruf", "Fund"):
            unlock, lvl = "Fest", 0                  # steht in keiner Liste (Baukosten, Quest-Rezepte): bleibt unberührt
        if unlock in ("Raus", "Fest"):
            lvl = 0
        xp = fix_xp[0] if fix_xp else 0.0 if not prof or unlock in ("Raus", "Fest") else (5.0 if unlock == "Start" else 10.0 * tier)
        rows.append({"Row": n, "Tier": tier, "Profession": prof if unlock != "Raus" else "", "ProfessionLevel": lvl, "Unlock": unlock,
                     "ProfessionXP": xp, "Quality": "Einfach", "List": "" if unlock == "Raus" else lst, "Group": g["id"]})
# Qualität (Entscheidung 05.10.): je Rezept aus ash_quality.csv „gut“ (Beruf, eine Stufe über dem einfachen, mindestens 2,
# Erfahrung ×1,5) und „meisterhaft“ (nur über Bauplan, Erfahrung ×2). Gegenstände und Rezepte legt apply_quality.py an.
# Stationsstufen (Werkzeug-Leiter 11.10., wie Valheim): Amboss 1 allein, 2 + Löschtrog, 3 + Blasebalg. Schmelzofen ohne Stufen: die Esse ist
# gestrichen, Stahlklumpen schaltet nur der Schmiede-Beruf frei (S7even 29.10.).
# Je Stufe eine eigene Rezeptliste (Anvil, Anvil2, Anvil3), auf die AC_AshStationLevel die Station umschaltet.
# Ein Rezept steht in allen Listen ab seiner Stufe (Kupfer auch auf Stufe 3). Ohne Eintrag: Stufe 1.
# Kapitel 16 (29.10.): Lagerfeuer 1 allein, 2 + Kochtopf mit Dreibein (Topfgerichte, S7even)
STATION_LEVELS = {"Anvil": 3, "Campfire": 2}
STATION_LEVEL = {**{f"Ash_Recipe_{n}": 2 for n in ("IronIngot", "IronHatchet", "IronPickaxe", "IronShovel", "IronKnife", "IronHoe", "IronHammer", "ArrowIron")},
                 **{f"Ash_Recipe_{n}": 3 for n in ("SteelIngot", "SteelHatchet", "SteelPickaxe", "SteelShovel", "SteelKnife", "SteelHoe", "SteelHammer",
                                                   "ArrowSteel", "SteelSword")},
                 **{f"Ash_Recipe_{n}": 2 for n in ("Stew", "VegSoup", "FishSoup", "BoiledWater", "HerbalTea")}}


def level_lists(lst, level):
    out = []
    for part in lst.split("/") if lst else []:
        top = STATION_LEVELS.get(part)
        out += [part if l == 1 else f"{part}{l}" for l in range(level, top + 1)] if top else [part]
    return "/".join(out)


for r in rows:
    r["List"] = level_lists(r["List"], STATION_LEVEL.get(r["Row"], 1))
byrow = {r["Row"]: r for r in rows}
for q in csv.DictReader(open(os.path.join(ROOT, "Tools/ash_tables/ash_quality.csv"), encoding="utf-8")):
    b = byrow[q["recipe"]]
    if b["Unlock"] == "Raus":   # einfaches Rezept raus -> gut/meister auch (11.10., Eisenwerkzeuge an den Amboss)
        rows += [dict(b, Row=b["Row"] + s, Quality=q) for s, q in (("_Gut", "Gut"), ("_Meister", "Meister"))]
        continue
    xp = float(b["ProfessionXP"]) or 5.0
    rows.append(dict(b, Row=b["Row"] + "_Gut", ProfessionLevel=min(max(int(b["ProfessionLevel"]) + 1, 2), 5), Unlock="Beruf",
                     ProfessionXP=xp * 1.5, Quality="Gut"))
    rows.append(dict(b, Row=b["Row"] + "_Meister", ProfessionLevel=0, Unlock="Fund", ProfessionXP=xp * 2.0, Quality="Meister"))
path = os.path.join(ROOT, "Tools/ash_tables/ash_recipe_info.csv")
buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator="\n")
w.writeheader()
w.writerows(rows)
if "--pruefen" in sys.argv:
    old = open(path, encoding="utf-8", newline="").read()
    diff = list(difflib.unified_diff(old.splitlines(), buf.getvalue().splitlines(), "Datei", "Werkzeug", lineterm="", n=0))
    print("\n".join(diff) or f"gleich: {len(rows)} Zeilen wie {path}")
    sys.exit(1 if diff else 0)
open(path, "w", encoding="utf-8", newline="").write(buf.getvalue())
print(f"{len(rows)} Zeilen -> {path}")
