# Erzeugt L_AshValley neu aus der vollständigen Quixel-Karte (Vendor/…/MedievalVillage_P_WP) per "Speichern unter".
# Hintergrund: Die Kopie vom 27.09. entstand aus einem lückenhaften Asset-Register und hatte ~900 Actors zu wenig.
# Danach Tools/setup_valley.py (GameMode-Override, PlayerStarts) ausführen.
import os
import unreal

SRC = "/Game/Vendor/MedievalGameEnvironment/Maps/MedievalVillage_P_WP"
DST = "/Game/Ash/Dev/Maps/L_AshValley_Alt"
EAL = unreal.EditorAssetLibrary
ELS = unreal.EditorLoadingAndSavingUtils
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
CONTENT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())

def count_external_actors(map_path):
    folder = os.path.join(CONTENT, "__ExternalActors__", map_path[len("/Game/"):])
    return sum(len([f for f in files if f.endswith(".uasset")]) for _, _, files in os.walk(folder))

if EAL.does_asset_exist(DST):
    raise RuntimeError(f"Ash: {DST} existiert schon – erst löschen, nicht überschreiben")
before = count_external_actors(SRC)
LES.load_level(SRC)
world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
ok = ELS.save_map(world, DST)
after = count_external_actors(DST)
print(f"ASH-RECREATE save_as ok= {ok} external actors {before} -> {after}")
LES.load_level(DST)
print("ASH-RECREATE world:", unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name())
