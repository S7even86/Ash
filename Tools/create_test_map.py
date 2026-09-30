# Testkarte /Game/Ash/Dev/Maps/L_AshTests (Entwicklerinhalt, nicht im fertigen Spiel).
# Flacher Gitterboden aus der Engine-Vorlage, zwei Startpunkte, alle Test-Objekte in Reihen mit Schildern:
#   Kisten → Stationen → Kadaver → Bäume/Kupfer → Kräuter/Beeren (Blick der Spieler in +X).
# Mehrfach ausführbar: legt die Karte nur beim ersten Mal an und ersetzt danach alle "Ash_Test_*"-Actors.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests"
TEMPLATE = "/Engine/Maps/Templates/Template_Default"
GAMEMODE = "/Game/Ash/Core/BP_AshGameMode.BP_AshGameMode_C"  # Kind von ESRPG BP_GameMode_Game mit BP_AshGameState (Paket 6)
ESRPG = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/"
RES = "/Game/Ash/Items/Resources/"
LOOT = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists")
FLOOR_MIN, FLOOR_MAX = unreal.Vector(-600.0, -1600.0, 0.0), unreal.Vector(3600.0, 1600.0, 0.0)  # cm

# (Label, Blueprint, x, y, Maßstab, Beute-Zeile für Kisten/Kadaver, Schild, Schildhöhe)
LAYOUT = [
    ("Kiste_Material", ESRPG + "Containers/Presets/BP_Container_Crate1", 600, -450, 1.0, "Debug_CraftingLoot", "Kiste: Material", 180),
    ("Kiste_Werkzeug", ESRPG + "Containers/Presets/BP_Container_Crate1", 600, 0, 1.0, "Debug_CommonItems", "Kiste: Werkzeug", 180),
    ("Kiste_Paket5", ESRPG + "Containers/Presets/BP_Container_Crate1", 600, 450, 1.0, "Ash_Debug_Paket5", "Kiste: Paket 5", 180),
    ("Werkbank", ESRPG + "BuildingObjects/Placeable/BP_Building_Workbench", 1150, -600, 1.0, None, "Werkbank", 260),
    ("Lagerfeuer", ESRPG + "BuildingObjects/Placeable/BP_Building_Campfire", 1150, 0, 1.0, None, "Lagerfeuer", 220),
    ("Moerser", ESRPG + "BuildingObjects/Placeable/BP_Building_Mortar", 1150, 600, 1.0, None, "Mörser", 220),
    ("Brunnen", ESRPG + "Containers/Base/BP_Well", 1150, 1250, 1.0, None, "Brunnen (Wasser)", 380),
    ("Kadaver", "/Game/Ash/Items/BP_AshCarcass", 1650, 0, 1.0, "Ash_Carcass_Test", "Kadaver (Messer in die Hand)", 180),
    ("Fichte", RES + "BP_AshTree_Spruce", 2350, -900, 1.0, None, "Fichte: Holz", 250),
    ("Eiche", RES + "BP_AshTree_Oak", 2350, 0, 1.0, None, "Eiche: Eichenholz", 250),
    ("Kupfer", RES + "BP_AshMine_Copper", 2350, 900, 1.0, None, "Kupfer (Spitzhacke)", 350),
    ("Schafgarbe", RES + "BP_AshCollectable_Herb_Yarrow", 3050, -900, 3.0, None, "Schafgarbe", 150),
    ("Brennnessel", RES + "BP_AshCollectable_Herb_Nettle", 3050, -300, 3.0, None, "Brennnessel", 150),
    ("Moos", RES + "BP_AshCollectable_Herb_Moss", 3050, 300, 5.0, None, "Moos", 150),
    ("Beeren", RES + "BP_AshCollectable_Berry", 3050, 900, 1.0, None, "Beeren", 220),
]
STARTS = [(0.0, -250.0), (0.0, 250.0)]
BUILD = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
BUILDING_ROWS = {"Werkbank": "Building_Workbench", "Lagerfeuer": "Building_Campfire", "Moerser": "Building_Mortar"}

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if ues.get_game_world():
    raise RuntimeError("ASH-TEST: Spiel (PIE) läuft – erst beenden")
if not unreal.EditorAssetLibrary.does_asset_exist(MAP):
    if not les.new_level_from_template(MAP, TEMPLATE):
        raise RuntimeError("ASH-TEST: Karte konnte nicht angelegt werden")
else:
    les.load_level(MAP)  # immer frisch von der Platte (ungespeicherte Reste verwerfen)
world = ues.get_editor_world()
world.get_world_settings().set_editor_property("default_game_mode", unreal.load_class(None, GAMEMODE))

for a in eas.get_all_level_actors():
    if (a.get_actor_label().startswith("Ash_Test_") and a.get_actor_label() != "Ash_Test_Boden") or isinstance(a, unreal.PlayerStart):
        eas.destroy_actor(a)

# Boden der Vorlage auf die Testfläche vergrößern; ESRPG baut nur auf "Landschaft" (Klasse Landscape oder Tag IsLandscape)
floor = next((a for a in eas.get_all_level_actors() if isinstance(a, unreal.StaticMeshActor)
              and ("floor" in a.get_actor_label().lower() or a.get_actor_label() == "Ash_Test_Boden")), None)
if not floor:
    raise RuntimeError("ASH-TEST: Boden der Vorlage nicht gefunden")
comp = floor.static_mesh_component
floor.set_actor_scale3d(unreal.Vector(1, 1, 1))
origin, extent = floor.get_actor_bounds(False)
size = FLOOR_MAX - FLOOR_MIN
floor.set_actor_scale3d(unreal.Vector(size.x / (extent.x * 2), size.y / (extent.y * 2), 1.0))
origin, extent = floor.get_actor_bounds(False)
center = (FLOOR_MIN + FLOOR_MAX) * 0.5
floor.set_actor_location(unreal.Vector(center.x, center.y, floor.get_actor_location().z - (origin.z + extent.z)), False, False)
floor.set_editor_property("tags", [unreal.Name("IsLandscape")])
comp.set_editor_property("generate_overlap_events", True)
floor.set_actor_label("Ash_Test_Boden")


def spawn(cls, x, y, z=0.0, yaw=0.0):
    return eas.spawn_actor_from_class(cls, unreal.Vector(x, y, z), unreal.Rotator(0.0, 0.0, yaw))


def sign(text, x, y, z):
    t = spawn(unreal.TextRenderActor, x, y, z, 180.0)  # Schrift zeigt zu den Startpunkten (−X)
    r = t.text_render
    r.set_text(unreal.Text(text))
    r.set_editor_property("world_size", 42.0)
    r.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
    r.set_editor_property("text_render_color", unreal.Color(255, 230, 150, 255))
    return t


for i, (x, y) in enumerate(STARTS, 1):
    p = spawn(unreal.PlayerStart, x, y, 100.0)
    p.set_actor_label(f"Ash_Test_Start_{i}")

for label, bp, x, y, scale, loot, text, sign_z in LAYOUT:
    a = spawn(unreal.EditorAssetLibrary.load_blueprint_class(bp), x, y, 0.0, 180.0 if "Kiste" in label or label == "Kadaver" else 0.0)
    a.set_actor_label(f"Ash_Test_{label}")
    a.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    if loot:
        a.set_editor_property("InitialLootHandle" if label == "Kadaver" else "LootHandle",
                              unreal.DataTableRowHandle(data_table=LOOT, row_name=loot))
    if label in BUILDING_ROWS:  # ESRPG-Bauteile holen Modell/Werte aus DT_BuildingObjects (sonst z. B. Lagerfeuer unsichtbar)
        a.set_editor_property("BuildingObjectHandle", unreal.DataTableRowHandle(data_table=BUILD, row_name=BUILDING_ROWS[label]))
    s = sign(text, x - {"Fichte": 450.0, "Eiche": 350.0, "Kupfer": 220.0}.get(label, 120.0), y, sign_z)  # vor Baumkronen/Fels
    s.set_actor_label(f"Ash_Test_Schild_{label}")
    s.set_folder_path("Ash/Test/Schilder")
    a.set_folder_path("Ash/Test")

print("ASH-TEST Actors:", len([a for a in eas.get_all_level_actors() if a.get_actor_label().startswith("Ash_Test_")]),
      "Boden:", floor.get_actor_bounds(False)[1], "gespeichert:", les.save_current_level())
