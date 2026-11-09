# U5 u3 Schritt 2 (trocken vorbereitet 09.11.): Manny-Träger `Mesh` in ThirdPersonCharacter so einstellen, dass er auch unsichtbar
# weiter posiert und auf voller Stufe bleibt (Epic-Forum 5.8 „Hakenhände“: versteckter Träger auf niedriger LOD ohne Fingerknochen).
#   Visibility Based Anim Tick Option = Always Tick Pose and Refresh Bones, Forced LOD Model = 1 (= LOD0).
# Kein Play. Danach kompilieren und speichern. Abbruch, wenn Play läuft oder das Bauteil fehlt.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_02_traeger.py" --project Ash
import unreal

TAG = "ASH-U3-02"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
mesh = None
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    if str(lib.get_variable_name(d)) == "Mesh":
        mesh = lib.get_object(d)
if mesh is None:
    raise RuntimeError(f"{TAG}: Bauteil Mesh nicht gefunden")
vorher = (mesh.get_editor_property("visibility_based_anim_tick_option"), mesh.get_editor_property("forced_lod_model"))
mesh.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
mesh.set_editor_property("forced_lod_model", 1)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
nachher = (mesh.get_editor_property("visibility_based_anim_tick_option"), mesh.get_editor_property("forced_lod_model"))
print(f"{TAG} vorher {vorher} → nachher {nachher}")
print(f"{TAG} " + ("PASSED" if nachher[1] == 1 and "ALWAYS_TICK_POSE_AND_REFRESH" in str(nachher[0]) else "FAILED"))
