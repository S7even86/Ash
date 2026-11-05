# Leere Testkarte H:\ASH: setzt BP_MapData (Mini- und Großkarte, ohne ihn meldet W_Minimap „No Map Data Actor Found in Level“)
# und ein NavMeshBoundsVolume über die ganze Insel (ohne NavMesh laufen Tiere und Gegner nicht, Log „Unable to find RecastNavMesh“).
# Wiederholbar (ersetzt die eigenen Actors). Speichert nicht. Aufruf: ue_remote.py G:/Game/Tools/testkarte_neu/n7_kartendaten_navmesh.py
import unreal, sys
sys.path.insert(0, "G:/Game/Tools/testkarte_neu")
import importlib, plan; importlib.reload(plan)
KARTE = "/Game/Ash/World/Maps/L_AshTests"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if les.is_in_play_in_editor() or not w.get_path_name().startswith(KARTE + "."):
    raise RuntimeError(f"ASH-NEU: Play läuft oder falsche Karte ({w.get_path_name()})")
for a in eas.get_all_level_actors():
    if a.get_actor_label() in ("Ash_Kartendaten", "Ash_NavMesh"):
        eas.destroy_actor(a)
bild = unreal.load_asset("/Game/Ash/World/Maps/T_AshTests_Minimap")
if not bild: raise RuntimeError("ASH-NEU: T_AshTests_Minimap fehlt, erst n6")
md = eas.spawn_actor_from_class(unreal.load_class(None, "/Game/Ash/World/Actors/BP_MapData.BP_MapData_C"), unreal.Vector(0, 0, 0), unreal.Rotator())
md.set_actor_label("Ash_Kartendaten"); md.set_folder_path("Ash")
for k, v in (("BigMap Texture", bild), ("Minimap Texture", bild),
             ("Minimap Mask Texture", unreal.load_asset("/Game/Ash/Shared/BaseAssets/Assets/Art/UI/T_MinimapMask_UI")),
             ("World Size", 2 * plan.LAND * 100), ("World Middle Coordinations", unreal.Vector2D(0, 0)), ("Vision Radius", 2000.0)):
    md.set_editor_property(k, v)
nav = eas.spawn_actor_from_class(unreal.NavMeshBoundsVolume, unreal.Vector(0, 0, 500), unreal.Rotator())
nav.set_actor_label("Ash_NavMesh"); nav.set_folder_path("Ash")
b = nav.get_actor_bounds(False)[1]                       # Standard-Pinsel; auf ganze Insel und −10 bis +20 m Höhe ziehen
nav.set_actor_scale3d(unreal.Vector(plan.LAND * 100 / b.x, plan.LAND * 100 / b.y, 1500 / b.z))
unreal.SystemLibrary.execute_console_command(w, "RebuildNavigation")
print("ASH-NEU Kartendaten", md.get_editor_property("World Size"), "NavMesh-Volumen", nav.get_actor_bounds(False)[1], "NICHT gespeichert")
