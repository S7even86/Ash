"""Kopiert die Quixel-Dorfkarte als eigene World-Partition-Karte /Game/Ash/Maps/L_AshValley ("Save As", übernimmt externe Actors)."""
import unreal
SRC = "/Game/Maps/MedievalVillage_P_WP"
DST = "/Game/Ash/Maps/L_AshValley"
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
world = ues.get_editor_world()
if world.get_name() != "MedievalVillage_P_WP":
    print("ASH-VALLEY load:", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).load_level(SRC))
    world = ues.get_editor_world()
print("ASH-VALLEY world:", world.get_name())
saved = unreal.EditorLoadingAndSavingUtils.save_map(world, DST)
print("ASH-VALLEY save_as:", saved)
print("ASH-VALLEY exists:", unreal.EditorAssetLibrary.does_asset_exist(DST))
print("ASH-VALLEY now editing:", ues.get_editor_world().get_name())
