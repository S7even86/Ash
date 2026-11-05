"""Vergleichsseite UMPS gegen Ash: UMPS-Symbole (ItemIcons) als PNG nach H:/ASH/Saved/u3/umps_icons exportieren. Nur lesen, nichts speichern.
Dazu (Schalter --neu-speichern) Lagerfeuer und Ofen einmal neu speichern, ohne Bauteil-Vorlagen zu lesen (alte Namen aus der Namensliste).
Danach ohne Editor: python Tools/ash_tables/vergleich_umps_ash.py
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/u3_symbole_export.py [--neu-speichern]" --timeout 300"""
import os, sys, unreal
TAG = "ASH-U3SYM"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError(f"{TAG}: Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject")
if "--neu-speichern" in sys.argv:
    for p in ["/Game/Ash/Buildings/Blueprints/Final/BP_Campfire", "/Game/Ash/Buildings/Blueprints/Final/BP_Furnace"]:
        print(TAG, "gespeichert", p.split("/")[-1], unreal.EditorAssetLibrary.save_loaded_asset(unreal.load_asset(p), only_if_is_dirty=False))
ZIEL = "H:/ASH/Saved/u3/umps_icons"; os.makedirs(ZIEL, exist_ok=True)
n = 0
for a in unreal.EditorAssetLibrary.list_assets("/Game/Ash/Shared/BaseAssets/Assets/Art/ItemIcons", recursive=True, include_folder=False):
    t = unreal.load_asset(a)
    if not isinstance(t, unreal.Texture2D): continue
    task = unreal.AssetExportTask()
    task.object, task.filename, task.automated, task.prompt, task.replace_identical = t, f"{ZIEL}/{t.get_name()}.png", True, False, True
    task.exporter = unreal.TextureExporterPNG()
    n += unreal.Exporter.run_asset_export_task(task)
print(TAG, "FERTIG", n, "Symbole nach", ZIEL)
