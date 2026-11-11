# Paket 5 Schritt 2: Ash-Ernte-Objekte in L_AshValley.
# 1) Tauscht die Platzhalter aus Paket 1 an ihrer jetzigen Stelle (S7even hat sie teils verschoben):
#    Palmen Tree_1..3 → Fichte, Tree_4..5 → Eiche, Eisenader Iron_2..3 → Kupfer, Blumen → Schafgarbe/Brennnessel.
# 2) Setzt weitere Kräuter/Beeren auf freie Bodenstellen rund um den Brunnen (gleiches Verfahren wie place_resources.py),
#    zusammen 20 Kräuter/Beeren. 3) Test-Kiste "Paket 5" (Ash_Debug_Paket5) neben den Test-Kisten aus Paket 1.
# Mehrfach ausführbar: bereits vorhandene Ash_Res_*/Ash_Dev_*-Labels werden übersprungen. Nicht räumlich geladen (DEC1).
import math
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
WELL = unreal.Vector(460.0, 2850.0, 0.0)
R = "/Game/Ash/Items/Resources/"
SWAPS = [("Tree_1", "Spruce_1", "BP_AshTree_Spruce"), ("Tree_2", "Spruce_2", "BP_AshTree_Spruce"),
         ("Tree_3", "Spruce_3", "BP_AshTree_Spruce"), ("Tree_4", "Oak_1", "BP_AshTree_Oak"),
         ("Tree_5", "Oak_2", "BP_AshTree_Oak"), ("Iron_2", "Copper_1", "BP_AshMine_Copper"),
         ("Iron_3", "Copper_2", "BP_AshMine_Copper"), ("Flower_Blue", "Herb_Yarrow_1", "BP_AshCollectable_Herb_Yarrow"),
         ("Flower_Red", "Herb_Nettle_1", "BP_AshCollectable_Herb_Nettle")]
# (Label, Blueprint, Anzahl, Start-Nummer, Maßstab, Freiraum-Radius)
NEW = [("Herb_Yarrow", "BP_AshCollectable_Herb_Yarrow", 4, 2, 1.5, 60), ("Herb_Nettle", "BP_AshCollectable_Herb_Nettle", 4, 2, 1.5, 60),
       ("Herb_Moss", "BP_AshCollectable_Herb_Moss", 4, 1, 3.0, 60), ("Berry", "BP_AshCollectable_Berry", 6, 1, 1.0, 100)]
CHEST = ("Ash_Dev_TestKiste_Paket5", "/Game/EasySurvivalRPG/Blueprints/InteractionObjects/Containers/Presets/BP_Container_Crate1",
         "Ash_Debug_Paket5", unreal.Vector(1100.0, 1950.0, 0.0))

ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
# Archiv-Tal (05.10.): Weltname ist L_AshValley_Alt, nicht L_AshValley; nie selbst laden (load_level verwirft
# ungespeicherte Änderungen der offenen Karte ohne Nachfrage)
if not ues.get_editor_world().get_path_name().startswith("/Game/Ash/Dev/Maps/L_AshValley_Alt."):
    raise RuntimeError(f"falsche Karte offen: {ues.get_editor_world().get_path_name()} – erst /Game/Ash/Dev/Maps/L_AshValley_Alt öffnen")
world = ues.get_editor_world()
actors = {a.get_actor_label(): a for a in eas.get_all_level_actors()}


def spawn(bp_path, loc, rot, label, folder, scale=None):
    a = eas.spawn_actor_from_class(unreal.EditorAssetLibrary.load_blueprint_class(bp_path), loc, rot)
    a.set_actor_label(label)
    a.set_folder_path(folder)
    a.set_editor_property("is_spatially_loaded", False)
    if scale:
        a.set_actor_scale3d(scale)
    actors[label] = a
    return a


def ground(x, y):
    hit = unreal.SystemLibrary.line_trace_single(world, unreal.Vector(x, y, 5000.0), unreal.Vector(x, y, -5000.0),
                                                 unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [],
                                                 unreal.DrawDebugTrace.NONE, True)
    if not hit:
        return None
    parts = hit.to_tuple()
    comp = next((p for p in parts if isinstance(p, unreal.PrimitiveComponent)), None)
    return parts[4], (comp.get_owner().get_class().get_name() if comp and comp.get_owner() else "")


def free(loc, radius):
    res = unreal.SystemLibrary.sphere_overlap_actors(
        world, unreal.Vector(loc.x, loc.y, loc.z + radius + 30.0), radius,
        [unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY1, unreal.ObjectTypeQuery.OBJECT_TYPE_QUERY2], None, [])
    found = [] if res is None else (res[1] if isinstance(res, tuple) else list(res))
    ignore = ("Landscape", "Foliage", "Trigger", "Sound", "Audio", "PostProcess", "NavMesh", "Commentary", "Decal", "Fog")
    return not [a for a in found if not any(k in a.get_class().get_name() for k in ignore)
                and not ("Volume" in a.get_class().get_name() and a.get_class().get_name() != "BlockingVolume")]


# 1) Tausch an Ort und Stelle
swapped = 0
for old, new, bp in SWAPS:
    label = f"Ash_Res_{new}"
    if label in actors:
        continue
    src = actors.get(f"Ash_Res_{old}")
    if not src:
        print(f"ASH-P5 {old}: nicht gefunden, übersprungen")
        continue
    spawn(R + bp, src.get_actor_location(), src.get_actor_rotation(), label, "Ash/Resources", src.get_actor_scale3d())
    eas.destroy_actor(actors.pop(f"Ash_Res_{old}"))
    swapped += 1

# 2) Neue Kräuter/Beeren auf freien Stellen
used = [(a.get_actor_location().x, a.get_actor_location().y) for l, a in actors.items() if l.startswith("Ash_Res_")]
placed = 0
for name, bp, count, first, scale, radius in NEW:
    for n in range(first, first + count):
        label = f"Ash_Res_{name}_{n}"
        if label in actors:
            continue
        spot = None
        for ring in range(1000, 3001, 125):
            for step in range(24):
                ang = math.radians(step * 15 + (ring + n * 7) % 40)
                g = ground(WELL.x + ring * math.cos(ang), WELL.y + ring * math.sin(ang))
                if not g or not any(k in g[1] for k in ("Landscape", "StaticMesh", "InstancedFoliage")):
                    continue
                loc = g[0]
                if abs(loc.z - 70.0) > 400.0 or any(math.dist((loc.x, loc.y), u) < radius + 150 for u in used):
                    continue
                if free(loc, radius):
                    spot = loc
                    break
            if spot:
                break
        if not spot:
            print(f"ASH-P5 keine freie Stelle für {label}")
            continue
        used.append((spot.x, spot.y))
        spawn(R + bp, spot, unreal.Rotator(0.0, 0.0, (n * 53) % 360), label, "Ash/Resources", unreal.Vector(scale, scale, scale))
        placed += 1

# 3) Test-Kiste Paket 5
label, crate, row, pos = CHEST
if label not in actors:
    g = ground(pos.x, pos.y)
    chest = spawn(crate, unreal.Vector(pos.x, pos.y, g[0].z if g else 100.0), unreal.Rotator(0, 0, 0), label, "Ash/Dev")
    chest.set_editor_property("LootHandle", unreal.DataTableRowHandle(
        data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists"), row_name=row))

# 4) Test-Kadaver (Schritt 3): zeigt Zerlegen mit/ohne Messer; Tiere spawnen ihn ab Paket 7 selbst
if "Ash_Dev_Kadaver_Test" not in actors:
    g = ground(1500.0, 1950.0)
    carcass = spawn("/Game/Ash/Items/BP_AshCarcass", unreal.Vector(1500.0, 1950.0, g[0].z if g else 100.0),
                    unreal.Rotator(0, 0, 0), "Ash_Dev_Kadaver_Test", "Ash/Dev")
    carcass.set_editor_property("InitialLootHandle", unreal.DataTableRowHandle(
        data_table=unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_LootLists"), row_name="Ash_Carcass_Test"))

herbs = [l for l in actors if l.startswith(("Ash_Res_Herb_", "Ash_Res_Berry_"))]
trees = [l for l in actors if l.startswith(("Ash_Res_Spruce_", "Ash_Res_Oak_"))]
print(f"ASH-P5 getauscht {swapped}, neu {placed}; Kräuter/Beeren {len(herbs)}, Bäume {len(trees)}, "
      f"Kupfer {len([l for l in actors if l.startswith('Ash_Res_Copper_')])}, Palmen übrig {len([l for l in actors if l.startswith('Ash_Res_Tree_')])}")
print("ASH-P5 gespeichert:", les.save_current_level())
