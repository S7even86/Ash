# Gegenstands-BPs (Spec docs/superpowers/specs/2026-10-08-eigene-gegenstands-bps-design.md). Liste der Gegenstände mit eigenem BP.
# Startwerte (Modell, Griff, Versatz) kommen nur beim ANLEGEN aus ash_meshes.csv / building_meshes_plan.py – danach ist der BP
# die Quelle (Modell, Griff, Flamme, Licht im BP ändern, nicht hier).
import csv
_U = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/UsableItems"
_csv = {r["row"]: r for r in csv.DictReader(open("G:/Game/Tools/ash_tables/ash_meshes.csv", encoding="utf-8")) if r.get("row")}
NEUTRAL_UT = "(Rotation=(X=0.000000,Y=-0.000000,Z=0.000000,W=1.000000),Translation=(X=0.000000,Y=0.000000,Z=0.000000),Scale3D=(X=1.000000,Y=1.000000,Z=1.000000))"


def _hand(name, row, parent=f"{_U}/Base/BP_UsableItem_Base", quality=True):
    # parent = ESRPG-Klasse, von der der BP erbt – fest, nicht aus der Tabelle (die Vorlagezeilen zeigen inzwischen selbst auf Ash-BPs)
    r = _csv[row]
    rows = [f"Ash_U_{row}"] + ([f"Ash_U_{row}_Gut", f"Ash_U_{row}_Meister"] if quality else [])
    s = float(r["scale"] or 1)
    return dict(bp=f"/Game/Ash/Items/{name}/BP_Ash{name}", parent=parent, src=f"Ash_U_{r['src_usable']}", rows=rows, mesh=r["usable"],
                loc=[float(v) for v in (r["offset"] or "0 0 0").split()],
                rot=[float(v) for v in (r["rot"] or "0 0 0").split()], scale=[s, s, s])


HAND = {
    "Torch": _hand("Torch", "Weapon_Torch", f"{_U}/Presets/Torch/BP_UsableItem_Torch", quality=False),
    "Knife": _hand("Knife", "Ash_Knife"),
    "SharpStone": _hand("SharpStone", "Tool_SharpStone", quality=False),
    "StoneHatchet": _hand("StoneHatchet", "Tool_StoneHatchet"),
    "StonePickaxe": _hand("StonePickaxe", "Tool_StonePickaxe"),
    "StoneShovel": _hand("StoneShovel", "Tool_StoneShovel"),
    "Mallet": _hand("Mallet", "Tool_Mallet"),
    "MetalHatchet": _hand("MetalHatchet", "Tool_MetalHatchet"),
    "MetalPickaxe": _hand("MetalPickaxe", "Tool_MetalPickaxe"),
    "Shovel": _hand("Shovel", "Tool_Shovel"),
    # Bogen: BP_AshBow gibt es seit 07.10.; Skelett bleibt aktiv, wird nur nicht gezeichnet – der Pfeil startet an dessen Socket
    # (10.10.: „hidden in game“ ließ den Pfeil neben den Schützen fallen)
    "Bow": dict(_hand("Bow", "Weapon_Bow", f"{_U}/Presets/Bow/BP_UsableItem_Bow"), bp="/Game/Ash/Items/BP_AshBow", keep_skeleton=True),
    # Bogen-Notizen S7even 11.10.: Jagd- und legendärer Bogen (Langbogen 19.10. gelöscht) (Modelle aus Tools/make_bows.py), gleiches Muster wie BP_AshBow
    "HunterBow": dict(_hand("HunterBow", "Ash_Bow_Hunter", f"{_U}/Presets/Bow/BP_UsableItem_Bow"), keep_skeleton=True),
    "LegendBow": dict(_hand("LegendBow", "Ash_Bow_Legend", f"{_U}/Presets/Bow/BP_UsableItem_Bow", quality=False), keep_skeleton=True),
    "WoodenSpear": dict(_hand("WoodenSpear", "Weapon_WoodenSpear"), bp="/Game/Ash/Items/Spear/BP_AshWoodenSpear"),   # Ordner Spear gibt es schon (Modell)
    # Paket 7c: Schwert und Kampfaxt (ESRPG-Zeile Weapon_Metal_Axe umgewidmet: Rezept, Qualitätsstufen und Bauplan gibt es schon;
    # das Eisenbeil Tool_MetalHatchet bleibt Werkzeug). Startwerte aus ash_meshes.csv (Griff aus dem Vorab-Test 7c).
    "Sword": _hand("Sword", "Weapon_Sword"),
    "BattleAxe": _hand("BattleAxe", "Weapon_Metal_Axe"),
    # Schwert-Kapitel 21.10. (Plan docs/superpowers/plans/2026-10-21-schwert.md): Holzschwert ohne Güten, Stahlschwert mit (Aufgabe 5)
    "WoodSword": _hand("WoodSword", "Weapon_Sword_Wood", quality=False),
    "SteelSword": _hand("SteelSword", "Weapon_Sword_Steel"),
    "LegendSword": _hand("LegendSword", "Weapon_Sword_Legend", quality=False),   # Endstufe ohne Güten und Rezept (erster Boss)
    # Kupfer-Stufe 11.10. (Plan docs/superpowers/plans/2026-10-11-kupfer-stufe.md): Startwerte aus ash_meshes.csv
    "CopperHatchet": _hand("CopperHatchet", "Tool_CopperHatchet"),
    "CopperPickaxe": _hand("CopperPickaxe", "Tool_CopperPickaxe"),
    "CopperKnife": _hand("CopperKnife", "Ash_Knife_Copper"),
    # Werkzeug-Leiter 11.10. (Plan docs/superpowers/plans/2026-10-11-werkzeug-leiter.md)
    "CopperHoe": _hand("CopperHoe", "Tool_CopperHoe"),
    "CopperHammer": _hand("CopperHammer", "Tool_CopperHammer"),
    "IronKnife": _hand("IronKnife", "Ash_Knife_Iron"),
    "IronHoe": _hand("IronHoe", "Tool_IronHoe"),
    "IronHammer": _hand("IronHammer", "Tool_IronHammer"),
    "SteelHatchet": _hand("SteelHatchet", "Tool_SteelHatchet"),
    "SteelPickaxe": _hand("SteelPickaxe", "Tool_SteelPickaxe"),
    "SteelKnife": _hand("SteelKnife", "Ash_Knife_Steel"),
    "SteelShovel": _hand("SteelShovel", "Tool_SteelShovel"),
    "SteelHoe": _hand("SteelHoe", "Tool_SteelHoe"),
    "SteelHammer": _hand("SteelHammer", "Tool_SteelHammer"),
}
exec(open("G:/Game/Tools/building_meshes_plan.py", encoding="utf-8").read())   # liefert PLAN (Startwerte Block B)


def _station(row, bp):
    # PLAN-Schlüssel: mesh, offset, rot (Roll Pitch Yaw), scale (3 Werte) = bisheriger CorrectMeshTransform der Tabelle
    # (10.10. mit DT_BuildingObjects verglichen: alle 7 Zeilen gleich)
    p = PLAN[row]
    return dict(bp=f"/Game/Ash/Items/{bp}", mesh=p["mesh"], loc=list(p["offset"]), rot=list(p["rot"]), scale=list(p["scale"]))


STATIONS = {
    "Building_Workbench": _station("Building_Workbench", "BP_AshWorkbench"),
    "Building_Chest": _station("Building_Chest", "BP_AshChest"),
    "Building_Totem": _station("Building_Totem", "BP_AshFlag"),
    "Building_Decoration_Wall_Torch": _station("Building_Decoration_Wall_Torch", "BP_AshWallTorch"),
    "Building_Bed": _station("Building_Bed", "BP_AshBed"),
    "Building_Campfire": _station("Building_Campfire", "BP_AshCampfire"),
    "Ash_Bedroll": _station("Ash_Bedroll", "BP_AshBedroll"),
}
PREVIEW_FROM_TABLE = False   # Vorab-Test (Task 1): Aufstell-Vorschau spawnt die Klasse, Modell-Spalte bleibt leer
