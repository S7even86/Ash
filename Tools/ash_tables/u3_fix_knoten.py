"""U3a-Fix (Handtest p3/p5): alte UMPS-Rohstoff-IDs in Knoten-Werten und Variablen-Standardwerten der Blueprints auf Ash-IDs.
u3_bp_ids.py hat nur acht Variablen im Klassen-Standardwert umgestellt. Hier: alle Eingänge aller Knoten und alle Variablen
(auch geerbte) der Blueprints, in denen die Byte-Suche noch alte IDs findet. Ersetzt nur genaue Werte aus MAP.
--trocken: nur auflisten, nichts setzen, nichts speichern (Lesen markiert Blueprints trotzdem als geändert: beim Beenden „Don't Save“).
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_fix_knoten.py [--trocken]" --timeout 300"""
import re, sys, unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ASH-U3FIX"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject")
TROCKEN = "--trocken" in sys.argv
# wie u3_bp_ids.py; Nails/MetalScrap fehlen absichtlich (fallen mit dem UMPS-Bau weg, Löschfrage an S7even)
MAP = {"Wood": "Ash_Wood", "WoodenStick": "Ash_Stick", "WoodenPlank": "Ash_Plank", "Stone": "Ash_Stone", "Cloth": "Ash_Fiber",
       "Leather": "Ash_Leather", "PurpleBerries": "Ash_Berries", "BrownMushroom": "Ash_Mushroom_Porcini", "RedMushroom": "Ash_Mushroom_FlyAgaric",
       "WaterBottle": "Ash_GlassBottle", "Fish": "Ash_Fish_Blue", "RawPork": "Ash_Meat_Raw", "RawChickenMeat": "Ash_Meat_Raw",
       "CookedPork": "Ash_Meat_Cooked", "CookedChickenMeat": "Ash_Meat_Cooked", "BurntPork": "Ash_Meat_Burned", "BurntChickenMeat": "Ash_Meat_Burned",
       "CookedFish": "Ash_Fish_Blue_Cooked", "Arrow": "Ash_Arrow_Wood", "Bandage": "Ash_Bandage", "Potion": "Ash_HerbalPotion_1",
       "Carrot": "Ash_Carrot", "CarrotSeeds": "Ash_Seeds_Carrot", "Wheat": "Ash_Wheat", "WheatSeeds": "Ash_Seeds_Wheat", "HerbSeeds": "Ash_Seeds_Herb",
       "Apple": "Ash_Apple", "Bread": "Ash_Bread", "BuildingPlan": "Ash_BuildingPlan",
       "BlueFish": "Ash_Fish_Blue", "CookedBlueFish": "Ash_Fish_Blue_Cooked"}   # Veredeln nennt den Fisch so (in UMPS ein toter Name)
A = "/Game/Ash/"
BPS = [A + "Core/Others/BP_Holster_ArrowQuiver", A + "Core/Others/BP_Projectile_Arrow",          # p5 Bogen zuerst
       A + "Buildings/Blueprints/Final/BP_Campfire", A + "Buildings/Blueprints/Final/BP_Furnace",
       A + "Buildings/Blueprints/Final/BP_Rafinery_Campfire", A + "Buildings/Blueprints/Final/BP_Rafinery_Furnace",
       A + "Core/Components/BPC_ItemRefinery",
       A + "Characters/Enemies/AI/Characters/Animals/BP_Animal_Boar", A + "Characters/Enemies/AI/Characters/Animals/BP_Animal_Chicken",
       A + "Characters/Enemies/AI/Characters/Zombie/BP_Enemy_Zombie", A + "Characters/Enemies/AI/Characters/Human/BP_AI_HumanRanged",
       A + "Buildings/Blueprints/Harvestable/BP_Harvestable_Wheat", A + "Buildings/Blueprints/Harvestable/BP_Harvestable_Carrot"]
if "--nur-bogen" in sys.argv: BPS = BPS[:2]
QUOTED = re.compile(r'([=(,]\s*)"(%s)"' % "|".join(sorted(MAP, key=len, reverse=True)))
text_neu = lambda t: QUOTED.sub(lambda m: f'{m[1]}"{MAP[m[2]]}"', t)

def neu(v, setzen):
    """(neuer Wert, geändert?) – bei setzen=False wird nichts verändert, auch nicht per import_text"""
    if isinstance(v, unreal.Name): return (unreal.Name(MAP[str(v)]), True) if str(v) in MAP else (v, False)
    if isinstance(v, str): return (MAP[v], True) if v in MAP else (v, False)
    if isinstance(v, unreal.Array):
        out, ch = [], False
        for e in v: e2, c = neu(e, setzen); out.append(e2); ch |= c
        return out, ch
    if isinstance(v, unreal.Map):
        out, ch = {}, False
        for k in v.keys():
            k2, c1 = neu(k, setzen); v2, c2 = neu(v[k], setzen); ch |= c1 or c2
            if k2 in out: print(TAG, "    doppelt nach Umstellen:", k, "->", k2, "(erster Eintrag bleibt)"); continue
            out[k2] = v2
        return out, ch
    if hasattr(v, "export_text"):
        t = v.export_text(); t2 = text_neu(t)
        if t2 != t:
            if setzen:
                v = v.copy(); assert v.import_text(t2)
            return v, True
    return v, False

def variablen(bp):
    """eigene und geerbte Blueprint-Variablen"""
    namen = []
    while bp:
        namen += BT.list_variables(bp)
        eltern = BT.get_parent(bp).get_path_name()          # /Game/…/BP_X.BP_X_C oder /Script/…
        bp = unreal.load_asset(eltern.rsplit(".", 1)[0]) if eltern.startswith("/Game/") else None
    return namen

import struct
def alte_ids_auf_platte(p):
    b = open("H:/ASH/Content" + p[len("/Game"):] + ".uasset", "rb").read()
    return [k for k in MAP if k != "Arrow" and struct.pack("<i", len(k) + 1) + k.encode() + b"\0" in b] or (["Arrow"] if "Arrow" in p else [])
gesamt = 0
for p in BPS:
    # Absturz 05.11. 13:03: Bauteil-Vorlagen eines frisch kompilierten Blueprints lesen -> Zugriffsfehler. Nur anfassen, was die Datei verlangt.
    if not alte_ids_auf_platte(p): print(TAG, p.split("/")[-1], "übersprungen (Datei ohne alte IDs)"); continue
    bp = unreal.load_asset(p)
    if not bp: print(TAG, "fehlt", p); continue
    funde = []
    for g in BT.list_graphs(bp):                              # 1) Knoten-Werte
        ns = BT.find_nodes(g)
        if not ns: continue
        for node, info in zip(ns, BT.get_node_infos(ns)):
            for pin in info.input_pins:
                w = str(getattr(pin, "value", "") or "")
                w2 = MAP.get(w) or text_neu(w)                   # genauer Wert oder Struktur-Text (ID="X")
                if w2 != w:
                    funde.append(f"Knoten {g.get_name()}/{info.type_id}/{getattr(pin, 'name', '?')}: {w[:80]}")
                    if not TROCKEN: BT.set_pin_value(pin.pin_id, w2)
    # 2) Variablen-Standardwerte: Klasse und Bauteil-Vorlagen (z. B. BPC_ItemRefinery im Lagerfeuer)
    ziele = [(unreal.get_default_object(bp.generated_class()), bp)]
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); SL = unreal.SubobjectDataBlueprintFunctionLibrary
    for h in sds.k2_gather_subobject_data_for_blueprint(bp):
        o = SL.get_object_for_blueprint(SL.get_data(h), bp)
        kp = o.get_class().get_path_name() if o else ""
        if kp.startswith("/Game/") and o != ziele[0][0]: ziele.append((o, unreal.load_asset(kp.rsplit(".", 1)[0])))
    for obj, quelle in ziele:
        for var in variablen(quelle):
            try: v = obj.get_editor_property(var)
            except Exception: continue
            v2, ch = neu(v, not TROCKEN)
            if ch:
                funde.append(f"Variable {obj.get_name()}.{var}")
                if not TROCKEN: obj.modify(); obj.set_editor_property(var, v2)
    if funde and not TROCKEN:
        BT.compile_blueprint(bp); unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
    gesamt += len(funde)
    print(TAG, p.split("/")[-1], len(funde), "Funde" + ("" if funde else " (Rest der Byte-Suche liegt woanders: Bauteil-Vorlage oder Name)"))
    for f in funde: print(TAG, "   ", f)
print(TAG, "FERTIG", gesamt, "Stellen", "(trocken, nichts gespeichert)" if TROCKEN else "gesetzt und gespeichert")
