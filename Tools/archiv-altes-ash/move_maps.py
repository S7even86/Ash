# Dritter Umzugs-Schritt (Spec v2 §3.1): Karten.
# - Normale MGE-Karten und Karten-Hilfsassets (HLOD-Layer, Data-Layer, BuiltData) werden umbenannt.
# - World-Partition-Karten (MedievalVillage_P_WP, L_AshValley) werden per "Speichern unter" an den neuen Ort
#   geschrieben: das lädt alle ausgelagerten Actors und speichert sie mit den neuen Pfaden. Ein Umbenennen im
#   Content Browser nähme ungeladene Actors nicht mit (UE 5.8 hat dafür keine Sonderbehandlung).
# Die alten WP-Karten löscht erst Tools/delete_old_maps (nach Prüfung der Actor-Zahlen).
import os
import time
import unreal

EAL = unreal.EditorAssetLibrary
ELS = unreal.EditorLoadingAndSavingUtils
LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
AR = unreal.AssetRegistryHelpers.get_asset_registry()
AT = unreal.AssetToolsHelpers.get_asset_tools()
CONTENT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
VENDOR_MAPS = "/Game/Vendor/MedievalGameEnvironment/Maps"
WP_MAPS = [("/Game/Maps/MedievalVillage_P_WP", f"{VENDOR_MAPS}/MedievalVillage_P_WP"),
           ("/Game/Ash/Maps/L_AshValley", "/Game/Ash/World/Maps/L_AshValley")]

def count_external_actors(map_path):
    folder = os.path.join(CONTENT, "__ExternalActors__", map_path[len("/Game/"):])
    return sum(len([f for f in files if f.endswith(".uasset")]) for _, _, files in os.walk(folder))

start = time.time()
LES.load_level("/Game/EasySurvivalRPG/Maps/Demo_Blank")

# 1. Alles in /Game/Maps außer der WP-Hauptkarte umbenennen (in einem Aufruf, damit BuiltData mit der Karte wandert)
renames = []
for a in AR.get_assets_by_path("/Game/Maps", recursive=True):
    pkg = str(a.package_name)
    if pkg == "/Game/Maps/MedievalVillage_P_WP" or str(a.asset_class_path.asset_name) == "ObjectRedirector":
        continue
    new_path = VENDOR_MAPS + pkg[len("/Game/Maps"):].rsplit("/", 1)[0]
    renames.append(unreal.AssetRenameData(asset=EAL.load_asset(pkg), new_package_path=new_path, new_name=str(a.asset_name)))
print("ASH-MAPS renaming", len(renames), "assets")
if renames:
    print("ASH-MAPS rename ok=", AT.rename_assets(renames))
ELS.save_packages([p for p in ELS.get_dirty_content_packages() if p.get_name().startswith("/Game/Vendor/")], True)

# 2. WP-Karten per Speichern unter
for src, dst in WP_MAPS:
    if EAL.does_asset_exist(dst):
        print("ASH-MAPS skip (exists):", dst)
        continue
    t = time.time()
    before = count_external_actors(src)
    LES.load_level(src)
    world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    ok = ELS.save_map(world, dst)
    after = count_external_actors(dst)
    print(f"ASH-MAPS save_as {src} -> {dst} ok= {ok} external actors {before} -> {after} ({time.time() - t:.0f} s)")
    LES.load_level("/Game/EasySurvivalRPG/Maps/Demo_Blank")
    unreal.SystemLibrary.collect_garbage()

print(f"ASH-MAPS done ({time.time() - start:.0f} s)")
