# Leere Testkarte H:\ASH: verschiebt das kopierte Brushify-Automaterial (159 Dateien aus dem Mega Pack 5.0) von /Game/Brushify
# nach /Game/Ash/World/Landscape (kein Paketname im Pfad). Danach im Content Browser „Update Redirector References“ (Python 5.8 hat kein Fixup).
import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-NEU: Play läuft")
eal = unreal.EditorAssetLibrary
print("ASH-NEU Oceanology-Meer da", eal.does_asset_exist("/Oceanology_Plugin/Design/Ocean/Blueprints/Ocean/BP_OceanologyInfiniteOcean"))
vorher = eal.list_assets("/Game/Brushify", recursive=True, include_folder=False)
print("ASH-NEU Brushify-Assets", len(vorher))
if eal.does_directory_exist("/Game/Ash/World/Landscape") and eal.list_assets("/Game/Ash/World/Landscape", recursive=True):
    raise RuntimeError("ASH-NEU: Ziel /Game/Ash/World/Landscape ist nicht leer, nichts verschoben")
ok = eal.rename_directory("/Game/Brushify", "/Game/Ash/World/Landscape")
nachher = eal.list_assets("/Game/Ash/World/Landscape", recursive=True, include_folder=False)
print("ASH-NEU verschoben", ok, "Ziel", len(nachher), "Rest unter /Game/Brushify", len(eal.list_assets("/Game/Brushify", recursive=True, include_folder=False)))
print("ASH-NEU INHALT_UNGESPEICHERT", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
