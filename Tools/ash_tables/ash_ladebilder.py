"""Ash-Ladebilder und Menü-Siegel statt UMPS-Bildern (Schrittliste docs/superpowers/plans/2026-11-05-ash-ladebilder-funk.md, Teil A).
Aufruf: <Engine-Python> Tools/ue_remote.py G:/Game/Tools/ash_tables/ash_ladebilder.py --timeout 120"""
import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise SystemExit("Play läuft")
assert unreal.Paths.get_project_file_path().endswith("ASH/Ash.uproject")
SRC = "C:/Users/s7eve/AppData/Local/Claude-Data/claude_pzs8sxrjxfjjc/side-session-notes/local_3a099ebe-8561-4e0e-bffe-68a786f27288/ladebilder/"
ART = "/Game/Ash/Shared/BaseAssets/Assets/Art/UI"
JOBS = [("T_AshLoad_Wald", "/Game/Ash/UI/Menus"), ("T_AshLoad_Archiv", "/Game/Ash/UI/Menus"), ("T_AshLoad_Gebirge", "/Game/Ash/UI/Menus"),
        ("T_UMSELogo", ART), ("T_ConcreteUI", ART), ("T_ScreenshotTemplate_02", ART)]
if unreal.EditorAssetLibrary.does_asset_exist("/Game/Ash/UI/Menus/T_AshMenuLogo"):
    JOBS = [j for j in JOBS if j[0] != "T_UMSELogo"]   # schon umbenannt
tasks = []
for name, path in JOBS:
    t = unreal.AssetImportTask(); t.filename = SRC + name + ".png"; t.destination_path = path; t.destination_name = name
    t.replace_existing = True; t.automated = True; t.save = False; tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)
for name, path in JOBS:
    tex = unreal.load_asset(f"{path}/{name}")
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    tex.set_editor_property("srgb", True)
    print("ASH-LB", "OK" if unreal.EditorAssetLibrary.save_asset(f"{path}/{name}", only_if_is_dirty=False) else "FEHLER", name,
          tex.blueprint_get_size_x(), tex.blueprint_get_size_y())
if unreal.EditorAssetLibrary.does_asset_exist(ART + "/T_UMSELogo"):
    print("ASH-LB Umbenannt:", unreal.EditorAssetLibrary.rename_asset(ART + "/T_UMSELogo", "/Game/Ash/UI/Menus/T_AshMenuLogo"))
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
print("ASH-LB UNGESPEICHERT", len(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()))
