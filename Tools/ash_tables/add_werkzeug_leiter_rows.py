# Werkzeug-Leiter Task 2 (Plan docs/superpowers/plans/2026-10-11-werkzeug-leiter.md): neue Zeilen in die CSV-Quellen schreiben.
# Hängt nur fehlende Zeilen an (wiederholbar); stellt die Kupfer-Rezepte von Holz auf Holzstiel um.
# Aufruf: python Tools/ash_tables/add_werkzeug_leiter_rows.py   danach die apply-Skripte (Plan Task 2)
import csv
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def append(name, rows):
    f = os.path.join(HERE, name)
    have = {r[0] for r in csv.reader(open(f, encoding="utf-8")) if r}
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    new = [r for r in rows if r[0] not in have]
    w.writerows(new)
    s = open(f, encoding="utf-8", newline="").read()
    open(f, "w", encoding="utf-8", newline="").write(s + ("" if s.endswith("\n") else "\n") + buf.getvalue())
    print(f"{name}: +{len(new)}")


A = "EasyRPG.Attributes.Base."
att = lambda d, w, m: f"{A}Damage:{d};{A}WoodcuttingDamage:{w};{A}MiningDamage:{m}"
S, H, ART = "/Game/Ash/Items/Steel/SM_AshSteel", "/Game/Ash/Items/Handles/SM_AshHandle_", "/Game/Vendor/ArtisanToolsPack/Meshes/"


def item(row, tpl, name, desc, icon, stack, weight, dur="", attrs="", mesh=""):
    # row,template,name_de,desc_de,icon,max_stack,weight,max_durability,can_decay,decay_time,decay_item,extra_tags,equip_attrs,building,max_charges,drop_mesh
    return [row, tpl, name, desc, icon, stack, weight, dur, "", "", "", "", attrs, "", "", mesh]


append("ash_items_slice.csv", [
    item("Ash_Wood_Ash", "Ash_Wood_Oak", "Eschenholz", "Zähes helles Holz der Esche. Splittert nicht und eignet sich für Werkzeugstiele.", "T_Icon_Planks", 100, 0.7),
    item("Ash_Handle_Wood", "Ash_Stick", "Holzstiel", "Geschnitzter Stiel für Werkzeuge der Kupfer-Stufe.", "T_Icon_Wood", 20, 0.3, mesh=H + "Wood"),
    item("Ash_Handle_Oak", "Ash_Stick", "Eichenstiel", "Harter Stiel aus Eichenholz für Werkzeuge der Eisen-Stufe.", "T_Icon_Wood", 20, 0.4, mesh=H + "Oak"),
    item("Ash_Handle_Ash", "Ash_Stick", "Eschenstiel", "Zäher Stiel aus Eschenholz für Werkzeuge der Stahl-Stufe.", "T_Icon_Wood", 20, 0.35, mesh=H + "Ash"),
    item("Ash_Steel_Lump", "Component_IronIngot", "Stahlklumpen", "Eisen mit Kohle geschmolzen. Am Amboss wird daraus ein Barren.", "T_Icon_Ore", 100, 1.0, mesh=S + "Lump"),
    item("Ash_Steel_Ingot", "Component_IronIngot", "Stahlbarren", "Harter Stahl für die besten Werkzeuge.", "T_Icon_Ore", 100, 1.0, mesh=S + "Ingot"),
    item("Tool_CopperHoe", "Tool_StoneShovel", "Kupferhacke", "Hacke mit Kupferblatt. Lockert den Boden.", "T_Icon_Ore", 1, 1.25, 75, mesh=ART + "CopperHoe_Mesh"),
    item("Tool_CopperHammer", "Tool_Mallet", "Kupferhammer", "Hammer mit Kupferkopf zum Bauen und Ausbessern.", "T_Icon_Ore", 1, 1.25, 100, att(6, 3, 3), ART + "CopperRoundedMallet_Mesh"),
    item("Ash_Knife_Iron", "Ash_Knife", "Eisenmesser", "Messer mit Eisenklinge.", "T_Icon_Throwing_Blade", 1, 0.6, 450, f"{A}Damage:9", ART + "IronCarvingKnife_Mesh"),
    item("Tool_IronHoe", "Tool_StoneShovel", "Eisenhacke", "Hacke mit Eisenblatt. Lockert den Boden.", "T_Icon_Ore", 1, 1.5, 100, mesh=ART + "IronHoe_Mesh"),
    item("Tool_IronHammer", "Tool_Mallet", "Eisenhammer", "Schwerer Hammer mit Eisenkopf zum Bauen und Ausbessern.", "T_Icon_Ore", 1, 1.5, 130, att(7, 3, 3), ART + "IronHammer_Mesh"),
    item("Tool_SteelHatchet", "Tool_MetalHatchet", "Stahlbeil", "Beil mit Stahlklinge. Fällt Bäume am schnellsten.", "T_Icon_Ore", 1, 1.5, 150, att(18, 32, 12), S + "Axe"),
    item("Tool_SteelPickaxe", "Tool_MetalPickaxe", "Stahlspitzhacke", "Spitzhacke mit Stahlkopf. Bricht Stein und Erz am schnellsten.", "T_Icon_Ore", 1, 1.5, 150, att(18, 12, 32), S + "PickAxe"),
    item("Ash_Knife_Steel", "Ash_Knife", "Stahlmesser", "Messer mit Stahlklinge. Scharf und kaum zu stumpfen.", "T_Icon_Throwing_Blade", 1, 0.6, 600, f"{A}Damage:11", S + "Knife"),
    item("Tool_SteelShovel", "Tool_Shovel", "Stahlschaufel", "Schaufel mit Stahlblatt.", "T_Icon_Ore", 1, 2.0, 180, mesh=S + "Shovel"),
    item("Tool_SteelHoe", "Tool_StoneShovel", "Stahlhacke", "Hacke mit Stahlblatt. Lockert den Boden.", "T_Icon_Ore", 1, 1.5, 150, mesh=S + "Hoe"),
    item("Tool_SteelHammer", "Tool_Mallet", "Stahlhammer", "Hammer mit Stahlkopf zum Bauen und Ausbessern.", "T_Icon_Ore", 1, 1.5, 180, att(8, 3, 3), S + "Hammer"),
    item("Ammo_Arrow_Wood", "Ammo_Arrow", "Holzpfeil", "Angespitzter Stock. Billig und schwach.", "T_Icon_Ore", 25, 0.012, mesh="/Game/Ash/Items/Arrow/SM_AshArrow_Wood"),
    item("Ammo_Arrow_Iron", "Ammo_Arrow", "Eisenpfeil", "Pfeil mit geschmiedeter Eisenspitze.", "T_Icon_Ore", 25, 0.02, mesh="/Game/Ash/Items/Arrow/SM_AshArrow_Iron"),
    item("Ammo_Arrow_Steel", "Ammo_Arrow", "Stahlpfeil", "Pfeil mit gehärteter Stahlspitze. Durchschlägt fast alles.", "T_Icon_Ore", 25, 0.02, mesh="/Game/Ash/Items/Arrow/SM_AshArrow_Steel"),
])

R = [  # row,station,result,amount,required,time,xp
    ("Ash_Recipe_HandleWood", "Workbench", "Ash_Handle_Wood", 1, "Component_Wood:2", 8, 3),
    ("Ash_Recipe_HandleOak", "Workbench", "Ash_Handle_Oak", 1, "Ash_Wood_Oak:2", 10, 4),
    ("Ash_Recipe_HandleAsh", "Workbench", "Ash_Handle_Ash", 1, "Ash_Wood_Ash:2", 12, 5),
    ("Ash_Recipe_ArrowWood", "Workbench", "Ammo_Arrow_Wood", 5, "Ash_Stick:1", 5, 2),
    ("Ammo_Arrow", "Workbench", "Ammo_Arrow", 5, "Ash_Stick:1;Component_Flint:1", 10, 3),
    ("Ash_Recipe_SteelLump", "Furnace", "Ash_Steel_Lump", 1, "Ash_Iron_Lump:2;Component_Coal:2", 8, 8),
    ("Ash_Recipe_SteelIngot", "Anvil", "Ash_Steel_Ingot", 1, "Ash_Steel_Lump:2", 8, 8),
    ("Ash_Recipe_CopperHoe", "Anvil", "Tool_CopperHoe", 1, "Ash_Handle_Wood:1;Ash_Copper_Ingot:2", 6, 15),
    ("Ash_Recipe_CopperHammer", "Anvil", "Tool_CopperHammer", 1, "Ash_Handle_Wood:1;Ash_Copper_Ingot:2", 6, 15),
    ("Ash_Recipe_IronHatchet", "Anvil", "Tool_MetalHatchet", 1, "Ash_Handle_Oak:1;Component_IronIngot:3", 8, 25),
    ("Ash_Recipe_IronPickaxe", "Anvil", "Tool_MetalPickaxe", 1, "Ash_Handle_Oak:1;Component_IronIngot:3", 8, 25),
    ("Ash_Recipe_IronShovel", "Anvil", "Tool_Shovel", 1, "Ash_Handle_Oak:1;Component_IronIngot:3", 8, 25),
    ("Ash_Recipe_IronKnife", "Anvil", "Ash_Knife_Iron", 1, "Ash_Handle_Oak:1;Component_IronIngot:2", 7, 20),
    ("Ash_Recipe_IronHoe", "Anvil", "Tool_IronHoe", 1, "Ash_Handle_Oak:1;Component_IronIngot:2", 7, 20),
    ("Ash_Recipe_IronHammer", "Anvil", "Tool_IronHammer", 1, "Ash_Handle_Oak:1;Component_IronIngot:2", 7, 20),
    ("Ash_Recipe_ArrowIron", "Anvil", "Ammo_Arrow_Iron", 5, "Ash_Stick:1;Component_IronIngot:1", 8, 6),
    ("Ash_Recipe_SteelHatchet", "Anvil", "Tool_SteelHatchet", 1, "Ash_Handle_Ash:1;Ash_Steel_Ingot:3", 10, 35),
    ("Ash_Recipe_SteelPickaxe", "Anvil", "Tool_SteelPickaxe", 1, "Ash_Handle_Ash:1;Ash_Steel_Ingot:3", 10, 35),
    ("Ash_Recipe_SteelShovel", "Anvil", "Tool_SteelShovel", 1, "Ash_Handle_Ash:1;Ash_Steel_Ingot:3", 10, 35),
    ("Ash_Recipe_SteelKnife", "Anvil", "Ash_Knife_Steel", 1, "Ash_Handle_Ash:1;Ash_Steel_Ingot:2", 9, 30),
    ("Ash_Recipe_SteelHoe", "Anvil", "Tool_SteelHoe", 1, "Ash_Handle_Ash:1;Ash_Steel_Ingot:2", 9, 30),
    ("Ash_Recipe_SteelHammer", "Anvil", "Tool_SteelHammer", 1, "Ash_Handle_Ash:1;Ash_Steel_Ingot:2", 9, 30),
    ("Ash_Recipe_ArrowSteel", "Anvil", "Ammo_Arrow_Steel", 5, "Ash_Stick:1;Ash_Steel_Ingot:1", 10, 8),
]
append("ash_recipes_slice.csv", [list(r) + [""] for r in R])

p = os.path.join(HERE, "ash_recipes_slice.csv")
s = open(p, encoding="utf-8", newline="").read()
for old, new in (("Tool_CopperHatchet,1,Component_Wood:5;", "Tool_CopperHatchet,1,Ash_Handle_Wood:1;"),
                 ("Tool_CopperPickaxe,1,Component_Wood:5;", "Tool_CopperPickaxe,1,Ash_Handle_Wood:1;"),
                 ("Ash_Knife_Copper,1,Component_Wood:2;", "Ash_Knife_Copper,1,Ash_Handle_Wood:1;")):
    s = s.replace(old, new)
open(p, "w", encoding="utf-8", newline="").write(s)

NAMES = {"CopperHoe": "Kupferhacke", "CopperHammer": "Kupferhammer", "IronHatchet": "Eisenbeil", "IronPickaxe": "Eisenspitzhacke",
         "IronShovel": "Eisenschaufel", "IronKnife": "Eisenmesser", "IronHoe": "Eisenhacke", "IronHammer": "Eisenhammer",
         "SteelHatchet": "Stahlbeil", "SteelPickaxe": "Stahlspitzhacke", "SteelShovel": "Stahlschaufel", "SteelKnife": "Stahlmesser",
         "SteelHoe": "Stahlhacke", "SteelHammer": "Stahlhammer"}
append("ash_quality.csv", [[f"Ash_Recipe_{k}", v] for k, v in NAMES.items()])


def group(row):
    if row in ("Ash_Recipe_SteelLump", "Ash_Recipe_SteelIngot"):
        return "g13"
    return "g07" if "Arrow" in row else ("g19" if "Handle" in row else "g14")


append("ash_recipe_extra.csv", [[r[0], group(r[0]), "Character/Workbench" if r[1] == "Workbench" else r[1]] for r in R if r[0] != "Ammo_Arrow"])

# ash_meshes.csv: row,drop,usable,src_usable,rot,offset,scale,stance,note,cls
HAND = [  # Zeile, Modell, Vorlage in der Hand, Drehung, Versatz, Haltung
    ("Tool_CopperHoe", ART + "CopperHoe_Mesh", "Tool_StoneShovel", "0 0 0", "0 0 0", ""),
    ("Tool_CopperHammer", ART + "CopperRoundedMallet_Mesh", "Tool_Mallet", "0 0 0", "0 0 0", ""),
    ("Ash_Knife_Iron", ART + "IronCarvingKnife_Mesh", "Tool_SharpStone", "0 0 90", "0 0 13", "Tool"),
    ("Tool_IronHoe", ART + "IronHoe_Mesh", "Tool_StoneShovel", "0 0 0", "0 0 0", ""),
    ("Tool_IronHammer", ART + "IronHammer_Mesh", "Tool_Mallet", "0 0 0", "0 0 0", ""),
    ("Tool_SteelHatchet", S + "Axe", "Tool_MetalHatchet", "0 0 90", "0 0 0", ""),
    ("Tool_SteelPickaxe", S + "PickAxe", "Tool_MetalPickaxe", "0 0 90", "0 0 0", ""),
    ("Ash_Knife_Steel", S + "Knife", "Tool_SharpStone", "0 0 90", "0 0 13", "Tool"),
    ("Tool_SteelShovel", S + "Shovel", "Tool_Shovel", "0 0 0", "0 0 0", ""),
    ("Tool_SteelHoe", S + "Hoe", "Tool_StoneShovel", "0 0 0", "0 0 0", ""),
    ("Tool_SteelHammer", S + "Hammer", "Tool_Mallet", "0 0 0", "0 0 0", ""),
]
rows = []
for r, m, src, rot, off, st in HAND:
    for q in ("", "_Gut", "_Meister"):
        rows.append([r + q, m, m, src, rot, off, 1, st, "Werkzeug-Leiter 11.10. – Drehung wie das Gegenstück, Handtest", ""])
for r, m in (("Ash_Handle_Wood", H + "Wood"), ("Ash_Handle_Oak", H + "Oak"), ("Ash_Handle_Ash", H + "Ash"), ("Ash_Steel_Lump", S + "Lump"),
             ("Ash_Steel_Ingot", S + "Ingot"), ("Ammo_Arrow_Wood", "/Game/Ash/Items/Arrow/SM_AshArrow_Wood"),
             ("Ammo_Arrow_Iron", "/Game/Ash/Items/Arrow/SM_AshArrow_Iron"), ("Ammo_Arrow_Steel", "/Game/Ash/Items/Arrow/SM_AshArrow_Steel")):
    rows.append([r, m, "", "", "", "", "", "", "nur am Boden", ""])
append("ash_meshes.csv", rows)

# ---- Task 4: Erweiterungen + Schleifstein (Bauzeile, Bau-Gegenstand, Werkbank-Rezept)
PARTS = [  # Teil, Name, Beschreibung, Modell (Objekt-Pfad), Kosten, Haltbarkeit
    ("QuenchTrough", "Löschtrog", "Zuber mit Wasser zum Abschrecken. Neben dem Amboss: Eisen-Stufe.",
     "/Game/Vendor/FantasyBundle/Meshes/SM_Washtub.SM_Washtub", "Component_Wood:10;Component_Plank:2;Ash_Copper_Ingot:2", 400),
    ("Bellows", "Blasebalg", "Facht das Feuer an. Neben dem Amboss: Stahl-Stufe.",
     "/Game/Vendor/MedievalGameEnvironment/Megascans/3D_Assets/OldBellows/SM_OldBellows.SM_OldBellows", "Component_Wood:10;Ash_Leather:4;Component_IronIngot:2", 400),
    ("Forge", "Esse", "Heiße Glut für Stahl. Neben dem Schmelzofen: Stahlklumpen.",
     "/Game/Vendor/MedievalGameEnvironment/Meshes/Furnace/SM_Furnace_Low.SM_Furnace_Low", "Component_Stone:25;Component_IronIngot:4;Component_Coal:10", 900),
    ("Grindstone", "Schleifstein", "Schärft Klingen: +10 % Schaden für die nächsten 50 Treffer.",
     "/Game/Vendor/Brushify/DesignPacks/Fantasy/Props/GrindWheel/S_GrindWheel.S_GrindWheel", "Component_Stone:10;Component_Wood:5;Ash_Copper_Ingot:2", 600),
]
append("ash_building_slice.csv", [[f"Ash_{p}", "Building_Decoration_Pot_002", n, f"/Game/Ash/Items/{p}/BP_Ash{p}.BP_Ash{p}_C", m,
                                   f"/Game/Ash/UI/Icons/T_AshIcon_Ash_Build_{p}", dur, f"Ash_Build_{p}", 0, "1;1;1", "True"] for p, n, d, m, c, dur in PARTS])
append("ash_items_slice.csv", [[f"Ash_Build_{p}", "Building_Campfire", n, d, "T_Icon_Ore", 1, 8, "", "", "", "", "", "", f"Ash_{p}", "",
                                "/Game/EasySurvivalRPG/Meshes/Props/Items/SM_Drop_BP_001"] for p, n, d, m, c, dur in PARTS])
append("ash_recipes_slice.csv", [[f"Ash_Recipe_{p}", "Workbench", f"Ash_Build_{p}", 1, c, 20, 15, ""] for p, n, d, m, c, dur in PARTS])
append("ash_recipe_extra.csv", [[f"Ash_Recipe_{p}", "g13", "Character/Workbench"] for p, n, d, m, c, dur in PARTS])
