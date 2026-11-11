# Stall-Fenster (S7even 1.11.): eigenes Fach WBP_AshStallContainer als Kind von UI_Container_Fringe, so bleibt die Einpassung im HUD gültig.
# Der Text kommt als replizierte Variable AC_AshZucht.InfoText vom Server (Logik: Tools/add_stall_info.mjs). Speichert nur die Stall-Bauteile.
# Aufruf: ue_remote.py "G:/Game/Tools/add_stall_info.py" --project Ash --timeout 120   (kein Play), danach add_stall_info.mjs, danach dieses Skript noch einmal zum Speichern
import unreal

TAG = "ASH-STALLINFO"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
BEL = unreal.BlueprintEditorLibrary
FENSTER = "/Game/Ash/UI/WBP_AshStallContainer"
F = "/Game/Ash/Systems/Farming/"
if not eal.does_asset_exist(FENSTER):
    fac = unreal.WidgetBlueprintFactory()
    fac.set_editor_property("parent_class", unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/UserInterface/HUD/UI_Container_Fringe").generated_class())
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("WBP_AshStallContainer", "/Game/Ash/UI", None, fac)
INFO = "/Game/Ash/UI/WBP_AshStallInfo"
if not eal.does_asset_exist(INFO):
    fac = unreal.WidgetBlueprintFactory()
    fac.set_editor_property("parent_class", unreal.UserWidget)
    unreal.AssetToolsHelpers.get_asset_tools().create_asset("WBP_AshStallInfo", "/Game/Ash/UI", None, fac)
fenster = unreal.load_asset(FENSTER)
BEL.compile_blueprint(fenster)
base = unreal.load_asset(F + "BP_AshZuchtBase")
for h in sds.k2_gather_subobject_data_for_blueprint(base):
    o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), base)
    if o and o.get_name().startswith("AshZucht"):
        o.set_editor_property("replicates", True)
stall = unreal.load_asset(F + "BP_AshStall")
for h in sds.k2_gather_subobject_data_for_blueprint(stall):
    o = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), stall)
    if o and o.get_name().startswith("ContainerComponent"):
        o.set_editor_property("ContainerWidgetClass", fenster.generated_class())
for bp in (unreal.load_asset(INFO), fenster, unreal.load_asset(F + "AC_AshZucht"), base, stall, unreal.load_asset(F + "BP_AshStall_Holz")):
    BEL.compile_blueprint(bp)
    print(TAG, bp.get_name(), "gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))
print(TAG, "offen", [p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
