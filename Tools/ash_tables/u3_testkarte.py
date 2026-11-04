"""U3a Aufgabe a6: Plätze 2–6 auf L_AshTests neben Platz 1 (Timber Wall): je Platz blaues Schild (Kopie des Schilds von Platz 1),
Prüfpunkt und Kisten (BP_BigChest, Inhalt aus H:/ASH/Saved/u3/testkarte.json); Platz 6 alle Ash-Stationen mit Namensschild.
Wiederholbar: eigene Actors (Ordner AshTests/2_… bis 6_…) werden vorher entfernt. Speichert die Karte.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_testkarte.py" --timeout 300"""
import json, unreal
TAG = "ASH-U3KARTE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshTests"), world.get_path_name()
d = json.load(open("H:/ASH/Saved/u3/testkarte.json", encoding="utf-8"))
alle = eas.get_all_level_actors()
schild1 = next(a for a in alle if a.get_actor_label() == "AshT_1_TimberWall_Schild")
p1 = next(a for a in alle if a.get_actor_label() == "AshT_1_TimberWall_Werkbank").get_actor_location()
for a in alle:   # alte Läufe dieses Skripts
    f = str(a.get_folder_path())
    if f.startswith("AshTests/") and f.split("/")[1][:2] in ("2_", "3_", "4_", "5_", "6_"):
        eas.destroy_actor(a)

def boden(x, y):
    # nur die Landschaft zählt (sonst landen Teile in Baumkronen oder auf Felsen)
    # ein Treffer auf etwas anderem (Fels, Baum) wird ignoriert und neu gemessen, höchstens 8-mal
    ignorieren = []
    for _ in range(8):
        hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, p1.z + 5000), unreal.Vector(x, y, p1.z - 8000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ignorieren, unreal.DrawDebugTrace.NONE, True)
        if not hits: return p1.z
        weiter = False
        for h in hits:
            t = h.to_tuple()   # (blocking, overlap, time, distance, location, impact, normal, impact_normal, physmat, actor, ...)
            akt = t[9]
            if isinstance(akt, unreal.Actor) and "Landscape" in akt.get_class().get_name(): return t[4].z
            if t[0] and isinstance(akt, unreal.Actor): ignorieren.append(akt); weiter = True
        if not weiter: break
    return p1.z

def schild(text, x, y, ordner, label, hoehe=320, gross=True):
    s = eas.duplicate_actor(schild1)
    s.set_actor_location(unreal.Vector(x, y, boden(x, y) + hoehe), False, False)
    s.text_render.set_text(unreal.Text(text))
    if not gross: s.text_render.set_editor_property("world_size", s.text_render.get_editor_property("world_size") * 0.5)
    s.set_actor_label(label); s.set_folder_path(ordner)
    return s

def pruefpunkt(x, y, ordner, label):
    t = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x, y, boden(x, y) + 10))
    t.set_actor_label(label); t.set_folder_path(ordner)

vorlage = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerInventoryComponent").generated_class()).get_editor_property("Starting Items")[0]
import re
def eintrag(item, menge):
    e = vorlage.copy()
    t = re.sub(r'(ID_\d+_[0-9A-F]+=)"[^"]*"', rf'\1"{item}"', e.export_text())
    t = re.sub(r"(Amount_\d+_[0-9A-F]+=)\d+", rf"\g<1>{menge}", t)
    assert e.import_text(t); return e

KISTE = unreal.load_asset("/Game/Ash/Buildings/Blueprints/Final/BP_BigChest").generated_class()
KOMP = unreal.load_asset("/Game/Ash/Core/Components/BPC_ChestInventoryComponent").generated_class()
ABSTAND = 900.0
ITEM = unreal.load_asset("/Game/Ash/Core/Others/BP_InventoryItem").generated_class()
x0, y0 = p1.x, p1.y
bericht = []
for i, (ordner, titel) in enumerate(d["plaetze"]):
    x = x0 + ABSTAND * (i + 1)
    of = f"AshTests/{ordner}"
    schild(titel, x, y0, of, f"AshT_{ordner}_Schild")
    pruefpunkt(x + 230, y0 - 330, of, f"AshT_{ordner}_P")
    inhalt = d["inhalt"][ordner]
    # Kisten leeren sich beim Spielstart (UMPS legt das Inventar neu an) -> Welt-Gegenstände in Reihen zu 8, je 90 cm
    for k, (n, m) in enumerate(inhalt):
        gx, gy = x - 315 + 90 * (k % 8), y0 - 300 - 90 * (k // 8)
        a = eas.spawn_actor_from_class(ITEM, unreal.Vector(gx, gy, boden(gx, gy) + 15))
        a.set_editor_property("Item Data", eintrag(n, m))
        a.set_actor_label(f"AshT_{ordner}_{n}"); a.set_folder_path(of)
    bericht.append((ordner, len(inhalt)))
# Platz 6 Stationen
STAT = [("AlchemyTable", "Alchemy Station"), ("Anvil", "Anvil"), ("BeeSkep", "Bee Skep"), ("CharcoalKiln", "Charcoal Kiln"),
        ("CookingPot", "Cooking Pot"), ("Furnace", "Furnace"), ("MasonBench", "Mason's Bench"), ("Mortar", "Mortar"),
        ("PressBarrel", "Press Barrel"), ("TailorBench", "Tailor's Bench"), ("TanningRack", "Tanning Rack"),
        ("WaterStorage", "Water Storage"), ("Well", "Well")]
x6, of6 = x0 + ABSTAND * (len(d["plaetze"]) + 1), "AshTests/6_Stationen"
schild("6 Crafting Stations", x6, y0, of6, "AshT_6_Stationen_Schild")
pruefpunkt(x6 + 230, y0 - 330, of6, "AshT_6_Stationen_P")
for j, (st, name) in enumerate(STAT):
    sx, sy = x6 - 1200 + 400 * (j % 7), y0 - 700 - 500 * (j // 7)
    cls = unreal.load_asset(f"/Game/Ash/Buildings/CraftingStations/{st}/BP_AshStation_{st}").generated_class()
    a = eas.spawn_actor_from_class(cls, unreal.Vector(sx, sy, boden(sx, sy)), unreal.Rotator(0, 0, 180))
    a.set_actor_label(f"AshT_6_{st}"); a.set_folder_path(of6)
    schild(name, sx, sy, of6, f"AshT_6_{st}_Schild", hoehe=230, gross=False)
les.save_current_level()
print(TAG, "Kisten:", bericht)
print(TAG, "FERTIG", len(d["plaetze"]), "Plätze mit Kisten, 13 Stationen")
