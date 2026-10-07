"""Paket 13 Bilder (S7even 07.10., Startzeichen 23:50): importiert das Siegel-Medaillon T_AshUI_Medallion (aus dem Konzept-
Siegel A; vorher: python Tools/render_ui_brushes.py --siegel), den Hauptmenue-Hintergrund T_AshMenu_Siegel und die drei
Ladebilder T_AshLoad_Wald/Archiv/Gebirge nach /Game/Ash/UI/Menus (UI-Gruppe, sRGB, keine Mipmaps, UserInterface2D).
Speichert nur diese fuenf Texturen; waehrend Play tut es nichts (Ausgabe ASH-BILDER WARTET, Aufrufer wiederholt).
Aufruf: python Tools/ue_remote.py G:/Game/Tools/setup_siegel_bilder.py --project Ash --timeout 120"""
import unreal

TAG = "ASH-BILDER"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
ART = "G:/Game/docs/concept-art"
QUELLEN = [("G:/AshLager/UI/brushes/T_AshUI_Medallion.png", "/Game/Ash/UI/Style/Brushes", "T_AshUI_Medallion"),
           (f"{ART}/ash-startmenue-siegel-A-v1.png", "/Game/Ash/UI/Menus", "T_AshMenu_Siegel"),
           (f"{ART}/ash-ladebild-wald-v1.png", "/Game/Ash/UI/Menus", "T_AshLoad_Wald"),
           (f"{ART}/ash-ladebild-archiv-v1.png", "/Game/Ash/UI/Menus", "T_AshLoad_Archiv"),
           (f"{ART}/ash-ladebild-gebirge-v1.png", "/Game/Ash/UI/Menus", "T_AshLoad_Gebirge")]


def in_pie():
    try:
        return unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor()
    except Exception:
        return False


def import_tex(src, folder, name):
    task = unreal.AssetImportTask()
    for k, v in (("filename", src), ("destination_path", folder), ("destination_name", name),
                 ("automated", True), ("replace_existing", True), ("save", False)):
        task.set_editor_property(k, v)
    tools.import_asset_tasks([task])
    tex = unreal.load_asset(f"{folder}/{name}")
    assert tex, f"{name} nicht importiert"
    tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
    tex.set_editor_property("srgb", True)
    tex.set_editor_property("mip_gen_settings", unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS)
    tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
    ok = eal.save_loaded_asset(tex, only_if_is_dirty=False)
    print(f"{TAG} {folder}/{name} {tex.blueprint_get_size_x()}x{tex.blueprint_get_size_y()} gespeichert={ok}")
    return ok


if in_pie():
    print(f"{TAG} WARTET: Play laeuft")
else:
    alle = all([import_tex(*q) for q in QUELLEN])
    print(f"{TAG} {'PASSED' if alle else 'FAILED'}: {len(QUELLEN)} Texturen")
