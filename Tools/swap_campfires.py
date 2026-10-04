# Gesetzte Lagerfeuer gegen BP_AshCampfire (mit Feuerschaden) tauschen (03.10.2026, Tools/setup_ash_campfire.py).
# Je Karte (Testkarte, Tal): jedes Actor der genauen Klasse BP_Building_Campfire wird an gleicher Stelle durch
# BP_AshCampfire ersetzt; übernommen werden Name, Ordner, Tags, BuildingObjectHandle, Built, TurnedOn und die
# Brennstoff-Takte am FuelGeneratorComponent (Dauerfeuer im Banditenlager). Die Schadenszone des Banditenlagers
# (BP_AshFireDamageZone, Lager_Feuer_Schaden) ist dann doppelt und wird entfernt.
# Mehrfach ausführbar. Aufruf: Tools/ue_remote.py G:/Game/Tools/swap_campfires.py --timeout 600 (Editor offen, kein Play)
import unreal

les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-SWAPFIRE: Play läuft – erst beenden")
OLD = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/InteractionObjects/BuildingObjects/Placeable/BP_Building_Campfire").generated_class()
NEW = unreal.load_asset("/Game/Ash/Items/BP_AshCampfire").generated_class()
ZONE = "/Game/Ash/Systems/Survival/BP_AshFireDamageZone"


def fuel(a):
    return next((c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_name() == "FuelGeneratorComponent"), None)


for MAP in ("/Game/Ash/Dev/Maps/L_AshTests", "/Game/Ash/Dev/Maps/L_AshValley_Alt"):
    if not ues.get_editor_world().get_path_name().startswith(MAP):
        d = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
        if d:
            raise RuntimeError(f"ASH-SWAPFIRE: ungespeicherte Karten-Änderungen {d}")
        les.load_level(MAP)
    swapped = []
    for old in [a for a in eas.get_all_level_actors() if a.get_class() == OLD]:
        new = eas.spawn_actor_from_class(NEW, old.get_actor_location(), old.get_actor_rotation())
        new.set_actor_scale3d(old.get_actor_scale3d())
        for p in ("BuildingObjectHandle", "Built", "TurnedOn", "tags"):
            new.set_editor_property(p, old.get_editor_property(p))
        fo, fn = fuel(old), fuel(new)
        if fo and fn:
            for p in ("WoodCycleTime", "WasteGenerationTime"):
                fn.set_editor_property(p, fo.get_editor_property(p))
        label, folder = old.get_actor_label(), old.get_folder_path()
        eas.destroy_actor(old)
        new.set_actor_label(label)
        new.set_folder_path(folder)
        swapped.append(label)
    zones = [a for a in eas.get_all_level_actors() if unreal.EditorAssetLibrary.does_asset_exist(ZONE)
             and a.get_class() == unreal.load_asset(ZONE).generated_class()]
    for z in zones:
        eas.destroy_actor(z)
    print(f"ASH-SWAPFIRE {MAP.split('/')[-1]}: getauscht {swapped}, Schadenszonen entfernt {len(zones)}")
    dirty = [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    print(f"ASH-SWAPFIRE gespeichert ({len(dirty)} Pakete):", unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False))
