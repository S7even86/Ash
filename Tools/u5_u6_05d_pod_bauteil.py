# U5 u6.5d (10.11. nachts): AC_AshFigur fest als Bauteil „AshFigur“ an BP_LobbyPod (Entwurf §3 Anbindung; der Laufzeit-Weg AddComponentByClass
# aus dem Fenster lieferte kein Bauteil). Muster u5_u6_03_anwenden.py (SubobjectDataSubsystem). Wiederholbar, speichert nur BP_LobbyPod.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_05d_pod_bauteil.py" --project Ash --timeout 120
import unreal

TAG = "ASH-U6-05d"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
ac = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
namen = [str(lib.get_variable_name(sds.k2_find_subobject_data_from_handle(h))) for h in handles]
print(f"{TAG} Bauteile vorher: {namen}")
if "AshFigur" not in namen:
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=ac.generated_class(), blueprint_context=bp)
    neu, grund = sds.add_new_subobject(params)
    sds.rename_subobject(neu, "AshFigur")
    print(f"{TAG} Bauteil AshFigur angehängt ({grund})")
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
namen = [str(lib.get_variable_name(sds.k2_find_subobject_data_from_handle(h))) for h in handles]
if "AshFigur" not in namen:
    raise RuntimeError(f"{TAG}: AshFigur fehlt nach dem Anhängen: {namen}")
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} PASSED BP_LobbyPod mit AshFigur gespeichert; Bauteile: {namen}")
