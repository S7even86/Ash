"""U4a Schritt 9: Fenster-Plätze 7–11 auf L_AshTests (H:/ASH) hinter Platz 6, gleiche Reihe, blaue Schilder (Kopie von Platz 1),
Prüfpunkte AshT_<n>_<Name>_P, Gegenstände als Welt-Gegenstände (Kisten leeren sich beim Spielstart, siehe u3_testkarte.py).
7 Inventory, 8 Crafting (Werkbank + Schneiderbank), 9 Chest (volle und leere Truhe), 10 HUD (Temperatur-Zone, Kante, Fackel),
11 Fire (Lagerfeuer, Ofen, Brennstoff, Rohfleisch). Wiederholbar (eigene Ordner AshTests/7_ … 11_ werden vorher entfernt), speichert die Karte.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u4a_testkarte.py" --timeout 300"""
import re
import unreal
TAG = "ASH-U4AKARTE"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
assert world.get_path_name().startswith("/Game/Ash/World/Maps/L_AshTests"), world.get_path_name()
alle = eas.get_all_level_actors()
schild1 = next(a for a in alle if a.get_actor_label() == "AshT_1_TimberWall_Schild")
p1 = next(a for a in alle if a.get_actor_label() == "AshT_1_TimberWall_Werkbank").get_actor_location()
for a in alle:
    f = str(a.get_folder_path())
    if f.startswith("AshTests/") and f.split("/")[1].split("_")[0] in ("7", "8", "9", "10", "11"):
        eas.destroy_actor(a)


def boden(x, y):
    ign = []
    for _ in range(8):
        hits = unreal.SystemLibrary.line_trace_multi(world, unreal.Vector(x, y, p1.z + 5000), unreal.Vector(x, y, p1.z - 8000),
                                                     unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, ign, unreal.DrawDebugTrace.NONE, True)
        if not hits:
            return p1.z
        weiter = False
        for h in hits:
            t = h.to_tuple()
            akt = t[9]
            if isinstance(akt, unreal.Actor) and "Landscape" in akt.get_class().get_name():
                return t[4].z
            if t[0] and isinstance(akt, unreal.Actor):
                ign.append(akt)
                weiter = True
        if not weiter:
            break
    return p1.z


def schild(text, x, y, ordner, label, hoehe=320, gross=True):
    s = eas.duplicate_actor(schild1)
    s.set_actor_location(unreal.Vector(x, y, boden(x, y) + hoehe), False, False)
    s.text_render.set_text(unreal.Text(text))
    if not gross:
        s.text_render.set_editor_property("world_size", s.text_render.get_editor_property("world_size") * 0.5)
    s.set_actor_label(label)
    s.set_folder_path(ordner)


def pruefpunkt(x, y, ordner, label):
    t = eas.spawn_actor_from_class(unreal.TargetPoint, unreal.Vector(x, y, boden(x, y) + 10))
    t.set_actor_label(label)
    t.set_folder_path(ordner)


vorlage = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/Components/BPC_PlayerInventoryComponent").generated_class()).get_editor_property("Starting Items")[0]


def eintrag(item, menge):
    e = vorlage.copy()
    t = re.sub(r'(ID_\d+_[0-9A-F]+=)"[^"]*"', rf'\1"{item}"', e.export_text())
    t = re.sub(r"(Amount_\d+_[0-9A-F]+=)\d+", rf"\g<1>{menge}", t)
    assert e.import_text(t)
    return e


ITEM = unreal.load_asset("/Game/Ash/Core/Others/BP_InventoryItem").generated_class()
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
ids = set(str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt))


def gegenstaende(liste, x, y, ordner, nr):
    for k, (n, m) in enumerate(liste):
        assert n in ids, f"{TAG}: {n} fehlt in DT_ItemData"
        gx, gy = x - 315 + 90 * (k % 8), y - 300 - 90 * (k // 8)
        a = eas.spawn_actor_from_class(ITEM, unreal.Vector(gx, gy, boden(gx, gy) + 15))
        a.set_editor_property("Item Data", eintrag(n, m))
        a.set_actor_label(f"AshT_{nr}_{n}")
        a.set_folder_path(ordner)


def setze(cls_path, x, y, ordner, label, yaw=180):
    cls = unreal.load_asset(cls_path).generated_class()
    a = eas.spawn_actor_from_class(cls, unreal.Vector(x, y, boden(x, y)), unreal.Rotator(roll=0, pitch=0, yaw=yaw))
    a.set_actor_label(label)
    a.set_folder_path(ordner)
    return a


PL = [
    ("7_Inventory", "7 Inventory", [("Ash_Stone", 20), ("Ash_Stick", 20), ("Ash_Fiber", 20), ("Ash_Hatchet_Stone", 1), ("Ash_Knife", 1),
                                     ("Ash_Cloth_Linen_Body", 1), ("Ash_Cloth_Linen_Legs", 1), ("Ash_Cloth_Wood_Head", 1),
                                     ("Ash_Cloth_Rope_Feet", 1), ("Ash_Cloth_Rope_Hands", 1), ("Ash_Bag_Cloth", 1), ("Ash_Apple", 5),
                                     ("Ash_Bread", 3), ("Ash_Waterskin", 1)]),
    ("8_Crafting", "8 Crafting", [("Ash_Stick", 30), ("Ash_Stone", 30), ("Ash_Fiber", 30), ("Ash_Plank", 30), ("Ash_Linen", 20),
                                   ("Ash_Handle_Wood", 10)]),
    ("9_Chest", "9 Chest", [("Ash_Stone", 20), ("Ash_Stick", 20), ("Ash_Fiber", 20), ("Ash_Plank", 10), ("Ash_Apple", 5), ("Ash_Knife", 1)]),
    ("10_HUD", "10 HUD", [("Ash_Torch", 1), ("Ash_Apple", 3), ("Ash_Waterskin", 1)]),
    ("11_Fire", "11 Fire", [("Ash_Wood", 20), ("Ash_Charcoal", 10), ("Ash_Meat_Raw", 5), ("Ash_Fish_Blue", 2)]),
]
X0, Y0, AB = 6000.0, p1.y, 900.0
for i, (ordner, titel, inhalt) in enumerate(PL):
    x = X0 + AB * i
    of = f"AshTests/{ordner}"
    nr = ordner.split("_")[0]
    schild(titel, x, Y0, of, f"AshT_{ordner}_Schild")
    pruefpunkt(x + 230, Y0 - 330, of, f"AshT_{ordner}_P")
    gegenstaende(inhalt, x, Y0, of, nr)
    if nr == "8":
        setze("/Game/Ash/Buildings/Blueprints/Final/BP_Workbench", x - 250, Y0 - 700, of, "AshT_8_Werkbank")
        setze("/Game/Ash/Buildings/CraftingStations/TailorBench/BP_AshStation_TailorBench", x + 250, Y0 - 700, of, "AshT_8_TailorBench")
        schild("Workbench", x - 250, Y0 - 700, of, "AshT_8_Werkbank_Schild", 230, False)
        schild("Tailor's Bench", x + 250, Y0 - 700, of, "AshT_8_TailorBench_Schild", 230, False)
    if nr == "9":
        setze("/Game/Ash/Buildings/Blueprints/Final/BP_BigChest", x - 200, Y0 - 700, of, "AshT_9_Truhe_Voll")
        setze("/Game/Ash/Buildings/Blueprints/Final/BP_BigChest", x + 200, Y0 - 700, of, "AshT_9_Truhe_Leer")
        schild("Fill me", x - 200, Y0 - 700, of, "AshT_9_Truhe_Voll_Schild", 200, False)
        schild("Empty", x + 200, Y0 - 700, of, "AshT_9_Truhe_Leer_Schild", 200, False)
    if nr == "10":
        z = setze("/Game/Ash/World/Actors/BP_TemperatureZone", x, Y0 - 900, of, "AshT_10_TemperaturZone", 0)
        z.set_editor_property("Temperature", -15.0)
        z.set_editor_property("In Sphere Radius", 500.0)
        for c in z.get_components_by_class(unreal.SphereComponent):
            c.set_sphere_radius(500.0)
        schild("Cold zone", x, Y0 - 900, of, "AshT_10_TemperaturZone_Schild", 230, False)
        cube = unreal.load_asset("/Engine/BasicShapes/Cube")
        for k, (dx, h) in enumerate(((350, 1.5), (450, 3.0), (550, 4.5), (650, 6.0))):   # Treppe zur Kante, 6 m hoch
            b = eas.spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(x + dx, Y0 - 500, boden(x + dx, Y0 - 500)))
            b.static_mesh_component.set_static_mesh(cube)
            b.set_actor_scale3d(unreal.Vector(1.0, 2.0, h))
            b.set_actor_label(f"AshT_10_Kante_{k}")
            b.set_folder_path(of)
        schild("Fall edge (6 m)", x + 650, Y0 - 500, of, "AshT_10_Kante_Schild", 760, False)
    if nr == "11":
        setze("/Game/Ash/Buildings/Blueprints/Final/BP_Campfire", x - 250, Y0 - 450, of, "AshT_11_Lagerfeuer")
        setze("/Game/Ash/Buildings/CraftingStations/Furnace/BP_AshStation_Furnace", x + 250, Y0 - 700, of, "AshT_11_Ofen")
        schild("Campfire", x - 250, Y0 - 450, of, "AshT_11_Lagerfeuer_Schild", 200, False)
        schild("Furnace", x + 250, Y0 - 700, of, "AshT_11_Ofen_Schild", 230, False)
les.save_current_level()
print(TAG, "FERTIG", [p[0] for p in PL])
