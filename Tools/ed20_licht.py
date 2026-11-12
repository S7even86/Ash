# ed20 (12.11.): BP_CharacterView - Vorschau-Licht neutraler (Farbe 255/245/230) und Helligkeit 3000 (vorher warm 255/205/124, 6000). Aufruf: hm_ue.sh "G:/Game/Tools/ed20_licht.py" | speichern
import sys, unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ED20: Play laeuft")
P = "/Game/Ash/Core/Others/BP_CharacterView"
bp = unreal.load_asset(P)
if len(sys.argv) > 1 and sys.argv[1] == "speichern":
    print("ED20-LICHT gespeichert", unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
    raise SystemExit
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
lt = next(o for o in (lib.get_object(lib.get_data(h)) for h in sds.k2_gather_subobject_data_for_blueprint(bp)) if isinstance(o, unreal.PointLightComponent))
lt.set_editor_property("light_color", unreal.Color(b=230, g=245, r=255, a=255))
lt.set_editor_property("intensity", 3000.0)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print("ED20-LICHT", lt.get_editor_property("light_color"), lt.get_editor_property("intensity"))
