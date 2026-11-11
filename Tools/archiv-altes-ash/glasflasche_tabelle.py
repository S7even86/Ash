# Glasflasche (02.11.): „bauen“ importiert beide Symbole und stellt in DT_Items nur die Zeile Usable_WaterJar auf SM_AshWaterJar_002 um (nicht apply_meshes.py: das fasste auch 13 später geänderte Werkzeug-Zeilen an).
# „speichern“ speichert nach der DSL (Tools/add_flaschen_symbol.mjs) BFL_AshUI, UI_ItemSlot und UI_ItemToolTip, sonst nichts.
# Aufruf: ue_remote.py "G:/Game/Tools/glasflasche_tabelle.py bauen|speichern" --project Ash   (kein Play)
import os
import sys
import unreal

TAG = "ASH-FLASCHE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
if sys.argv[1] == "speichern":
    for pfad in ("/Game/Ash/Core/BFL_AshUI", "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_ItemSlot", "/Game/EasySurvivalRPG/Blueprints/UserInterface/Elements/UI_ItemToolTip"):
        print(TAG, pfad.split("/")[-1], "gespeichert", unreal.EditorAssetLibrary.save_asset(pfad, only_if_is_dirty=False))
    print(TAG, "bleibt ungespeichert", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()][:20])
else:
    HERE = "G:/Game/Tools/ash_tables"
    src = open(HERE + "/apply_slice.py", encoding="utf-8").read()
    exec(src.split("items_src = read_source")[0].replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"))
    t = unreal.AssetImportTask()
    for name in ("T_AshIcon_Usable_WaterJar", "T_AshIcon_Usable_WaterJar_Voll"):
        t = unreal.AssetImportTask()
        t.set_editor_property("filename", f"G:/Game/Tools/blender/out/flaschen_symbole/{name}.png")
        t.set_editor_property("destination_path", "/Game/Ash/UI/Icons")
        t.set_editor_property("destination_name", name)
        t.set_editor_property("automated", True)
        t.set_editor_property("replace_existing", True)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        tex = unreal.load_asset(f"/Game/Ash/UI/Icons/{name}")
        tex.set_editor_property("lod_group", unreal.TextureGroup.TEXTUREGROUP_UI)
        tex.set_editor_property("compression_settings", unreal.TextureCompressionSettings.TC_EDITOR_ICON)
        tex.set_editor_property("srgb", True)
        print(TAG, name, tex.blueprint_get_size_x(), "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(tex, only_if_is_dirty=False))
    items = Table("DT_Items")
    zeile = dict(items.rows["Usable_WaterJar"])
    alt = zeile["StaticMeshes"]
    neu = alt.replace("SM_AshWaterJar_001", "SM_AshWaterJar_002")
    print(TAG, "StaticMeshes", alt, "->", neu)
    if alt != neu:
        items.upsert("Usable_WaterJar", {"StaticMeshes": neu})
        items.commit()
