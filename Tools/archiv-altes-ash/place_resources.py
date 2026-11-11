# Plan v2, Task 1 Schritt 8: setzt ESRPG-Ressourcen und Stationen in L_AshValley rund um den Dorfbrunnen.
# Sucht freie Bodenstellen (Linetrace nach unten + Kugel-Überlappung) in Ringen um den Brunnen, setzt die Actors
# auf den Boden, Label "Ash_Res_*", Outliner-Ordner "Ash/Resources", und schaltet räumliches Laden ab (DEC1:
# Actors mit Speicher-Interface werden nicht räumlich geladen). Mehrfach ausführbar: vorhandene Ash_Res_* werden ersetzt.
import math
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
WELL = unreal.Vector(460.0, 2850.0, 0.0)       # SM_MainWell_0
ESRPG = "/Game/EasySurvivalRPG/Blueprints/InteractionObjects"
# (Label, Klasse, Ring min/max in cm, Freiraum-Radius in cm)
PLAN = [
    ("Workbench", f"{ESRPG}/BuildingObjects/Placeable/BP_Building_Workbench", 400, 900, 120),
    ("Campfire", f"{ESRPG}/BuildingObjects/Placeable/BP_Building_Campfire", 400, 900, 100),
    ("Flower_Blue", f"{ESRPG}/Collectable/BP_Collectable_BlueFlower", 1200, 2000, 60),
    ("Flower_Red", f"{ESRPG}/Collectable/BP_Collectable_RedFlowers", 1200, 2000, 60),
    ("Clay", f"{ESRPG}/Collectable/BP_Collectable_Clay", 1200, 3000, 60),
] + [(f"Tree_{i}", f"{ESRPG}/Trees/BP_Tree_Palm{i}", 2000, 3500, 250) for i in range(1, 6)] \
  + [(f"Iron_{i}", f"{ESRPG}/Mine/BP_Mine_Iron", 2000, 3500, 200) for i in range(1, 4)]

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# Archiv-Tal (05.10.): Weltname ist L_AshValley_Alt, nicht L_AshValley; nie selbst laden (load_level verwirft
# ungespeicherte Änderungen der offenen Karte ohne Nachfrage)
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt."):
    raise RuntimeError(f"falsche Karte offen: {ues.get_editor_world().get_path_name()} – erst /Game/Ash/Dev/Maps/L_AshValley_Alt öffnen")
world = ues.get_editor_world()

for a in eas.get_all_level_actors():
    if a.get_actor_label().startswith("Ash_Res_"):
        eas.destroy_actor(a)

def ground(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 5000.0), unreal.Vector(x, y, -5000.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                 unreal.DrawDebugTrace.NONE, True)
    if not hit:
        return None
    parts = hit.to_tuple()  # [4] = Location; die getroffene Komponente steckt als PrimitiveComponent im Tupel
    comp = next((p for p in parts if isinstance(p, unreal.PrimitiveComponent)), None)
    actor = comp.get_owner() if comp else None
    loc = parts[4]
    name = actor.get_class().get_name() if actor else ""
    return loc, name

def free(loc, radius):
    res = unreal.SystemLibrary.sphere_overlap_actors(
        world, unreal.Vector(loc.x, loc.y, loc.z + radius + 30.0), radius,
        [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, [])
    actors = [] if res is None else (res[1] if isinstance(res, tuple) else list(res))  # None = keine Überlappung
    # Unsichtbare Auslöser/Volumen des Quixel-Dorfs (Musik, Sound, Soundscape, Nachbearbeitung) und Bodenbewuchs sind keine Hindernisse
    ignore = ("Landscape", "Foliage", "Trigger", "Sound", "Audio", "PostProcess", "NavMesh", "Commentary", "Decal", "Fog")
    blockers = [a for a in actors if not any(k in a.get_class().get_name() for k in ignore)
                and not ("Volume" in a.get_class().get_name() and a.get_class().get_name() != "BlockingVolume")]
    return not blockers

used = []
for label, cls_path, rmin, rmax, radius in PLAN:
    cls = unreal.EditorAssetLibrary.load_blueprint_class(cls_path)
    placed = None
    for ring in range(rmin, rmax + 1, 150):
        for step in range(24):
            ang = math.radians(step * 15 + ring % 40)
            x, y = WELL.x + ring * math.cos(ang), WELL.y + ring * math.sin(ang)
            g = ground(x, y)
            if not g or not any(k in g[1] for k in ("Landscape", "StaticMesh", "InstancedFoliage")):
                continue
            loc = g[0]
            if abs(loc.z - 70.0) > 400.0 or any(math.dist((loc.x, loc.y), u) < radius + 200 for u in used):
                continue
            if not free(loc, radius):
                continue
            placed = loc
            break
        if placed:
            break
    if not placed:
        print("ASH-RES keine freie Stelle für", label)
        continue
    used.append((placed.x, placed.y))
    a = eas.spawn_actor_from_class(cls, placed)
    a.set_actor_label(f"Ash_Res_{label}")
    a.set_folder_path("Ash/Resources")
    a.set_editor_property("is_spatially_loaded", False)
    print(f"ASH-RES {label:12s} at ({placed.x:7.0f},{placed.y:7.0f},{placed.z:5.0f}) dist {math.dist((placed.x, placed.y), (WELL.x, WELL.y)) / 100:4.1f} m")

print("ASH-RES saved:", les.save_current_level())
