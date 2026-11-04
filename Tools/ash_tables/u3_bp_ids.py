"""U3a Aufgabe a1 (Blueprints): fest eingetragene UMPS-Rohstoff-IDs in Blueprint-Standardwerten auf Ash-Namen umstellen.
Nur Klassen-Standardwerte (CDO), keine Knoten im Graphen. Ersetzt nur genaue IDs aus ZUSAMMEN/UMPS_BLEIBT (u3_umrechnen.py).
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_bp_ids.py [--trocken]" --timeout 120"""
import re, sys, unreal
TAG = "ASH-U3BP"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject")
TROCKEN = "--trocken" in sys.argv
MAP = {"Wood": "Ash_Wood", "WoodenStick": "Ash_Stick", "WoodenPlank": "Ash_Plank", "Stone": "Ash_Stone", "Cloth": "Ash_Fiber",
       "Leather": "Ash_Leather", "PurpleBerries": "Ash_Berries", "BrownMushroom": "Ash_Mushroom_Porcini", "RedMushroom": "Ash_Mushroom_FlyAgaric",
       "WaterBottle": "Ash_GlassBottle", "Fish": "Ash_Fish_Blue", "RawPork": "Ash_Meat_Raw", "RawChickenMeat": "Ash_Meat_Raw",
       "CookedPork": "Ash_Meat_Cooked", "CookedChickenMeat": "Ash_Meat_Cooked", "BurntPork": "Ash_Meat_Burned", "BurntChickenMeat": "Ash_Meat_Burned",
       "CookedFish": "Ash_Fish_Blue_Cooked", "Arrow": "Ash_Arrow_Wood", "Bandage": "Ash_Bandage", "Potion": "Ash_HerbalPotion_1",
       "Carrot": "Ash_Carrot", "CarrotSeeds": "Ash_Seeds_Carrot", "Wheat": "Ash_Wheat", "WheatSeeds": "Ash_Seeds_Wheat", "HerbSeeds": "Ash_Seeds_Herb",
       "Apple": "Ash_Apple", "Bread": "Ash_Bread", "BuildingPlan": "Ash_BuildingPlan"}
VARS = ["Harvestable Data", "Mined Item ID", "Fuel Types", "Final Resource Types", "Final Refined Items", "Items to Drop", "Catch Items", "Ammo Item ID"]
A = "/Game/Ash/"
BPS = [A + "Buildings/Blueprints/Harvestable/" + n for n in (
    "BP_Harvestable_Carrot", "BP_Harvestable_Herb", "BP_Harvestable_Wheat", "BP_Harvestable_Environment_Bark", "BP_Harvestable_Environment_BarkSnow",
    "BP_Harvestable_Environment_BrownMushroom", "BP_Harvestable_Environment_Herb", "BP_Harvestable_Environment_Log",
    "BP_Harvestable_Environment_PurpleBerryBush", "BP_Harvestable_Environment_RedMushroom", "BP_Harvestable_Environment_SnowStones",
    "BP_Harvestable_Environment_Sticks", "BP_Harvestable_Environment_SticksSnow", "BP_Harvestable_Environment_SticksSnow_01",
    "BP_Harvestable_Environment_SticksSnow_02", "BP_Harvestable_Environment_Stones")]
BPS += [A + "World/Environment/" + n for n in (
    "BP_Environmental_Cactus_01", "BP_Environmental_Cactus_02", "BP_Environmental_Cactus_03", "BP_Environmental_Cactus_04", "BP_Environmental_Rock",
    "BP_Environmental_SnowRock", "BP_Environmental_TreeShort_Golden_03", "BP_Environmental_TreeShort_Green_03", "BP_Environmental_TreeShort_Snow_03",
    "BP_Environmental_Tree_Brown_01", "BP_Environmental_Tree_Brown_03", "BP_Environmental_Tree_Desert_01", "BP_Environmental_Tree_Golden_01",
    "BP_Environmental_Tree_Golden_02", "BP_Environmental_Tree_Green_01", "BP_Environmental_Tree_Green_02", "BP_Environmental_Tree_Green_03",
    "BP_Environmental_Tree_Snow_01", "BP_Environmental_Tree_Snow_02", "BP_Environmental_Tree_Snow_03", "BP_Environmental_WoodenBarricade",
    "BP_Environmental_WoodenDoors")]
BPS += [A + "Buildings/Blueprints/Final/" + n for n in ("BP_Rafinery_Campfire", "BP_Rafinery_Furnace", "BP_Campfire", "BP_Furnace")]
BPS += [A + "Characters/Enemies/AI/Characters/Animals/BP_Animal_Boar", A + "Characters/Enemies/AI/Characters/Animals/BP_Animal_Chicken",
        A + "Items/Holdable/Melee/FishingRod/BP_Holdable_FishingRod", A + "Items/Holdable/Range/Bow/BP_Holdable_RangeWeapon_Bow"]

# ItemID="X" in Strukturen und ("X", 1) in Map-Einträgen (Veredeln: Items=(("CookedFish", 1)))
QUOTED = re.compile(r'([=(])"(%s)"' % "|".join(sorted(MAP, key=len, reverse=True)))
def text_neu(t):
    return QUOTED.sub(lambda m: f'{m[1]}"{MAP[m[2]]}"', t)

def neu(v):
    """gibt (neuer Wert, geändert?) zurück"""
    if isinstance(v, unreal.Name):
        return (unreal.Name(MAP[str(v)]), True) if str(v) in MAP else (v, False)
    if isinstance(v, str):
        return (MAP[v], True) if v in MAP else (v, False)
    if isinstance(v, unreal.Array):
        out, ch = [], False
        for e in v:
            e2, c = neu(e); out.append(e2); ch |= c
        return (out, ch)
    if isinstance(v, unreal.Map):
        out, ch = {}, False
        for k in v.keys():
            k2, c1 = neu(k); v2, c2 = neu(v[k]); out[k2] = v2; ch |= c1 or c2
        return (out, ch)
    if hasattr(v, "export_text"):
        t = v.export_text(); t2 = text_neu(t)
        if t2 != t:
            v.import_text(t2); return (v, True)
    return (v, False)

geaendert = 0
for p in BPS:
    bp = unreal.load_asset(p)
    if not bp: print(TAG, "fehlt", p); continue
    cdo = unreal.get_default_object(bp.generated_class())
    hier = []
    for var in VARS:
        try: v = cdo.get_editor_property(var)
        except Exception: continue
        v2, ch = neu(v)
        if ch:
            hier.append(var)
            if not TROCKEN: cdo.set_editor_property(var, v2)
    if hier:
        geaendert += 1
        if not TROCKEN:
            unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
        nach = []
        for var in hier:
            v = cdo.get_editor_property(var)
            nach.append(v.export_text() if hasattr(v, "export_text") else str(v))
        print(TAG, p.split("/")[-1], hier, " | ".join(x[:160] for x in nach))
    else:
        print(TAG, p.split("/")[-1], "nichts gefunden")
print(TAG, "FERTIG", geaendert, "Blueprints", "(trocken)" if TROCKEN else "gespeichert")
