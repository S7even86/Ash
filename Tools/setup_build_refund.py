# Zerstören gibt Rohstoffe zurück: Standardwerte der Listen AshRefundRows/AshRefundRecipes in BP_BuildingComponent aus
# Tools/ash_tables/build_refund.json (Tools/gen_build_items.py), kompilieren, speichern. Nach Tools/add_build_refund.mjs.
# Aufruf im laufenden Editor (kein Play): ue_remote.py "G:/Game/Tools/setup_build_refund.py"
import json
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-REFUND: Play läuft")
m = json.load(open("G:/Game/Tools/ash_tables/build_refund.json", encoding="utf-8"))
bp = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent")
cdo = unreal.get_default_object(bp.generated_class())
cdo.set_editor_property("AshRefundRows", [unreal.Name(k) for k in m])
cdo.set_editor_property("AshRefundRecipes", [unreal.Name(v) for v in m.values()])
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
cdo = unreal.get_default_object(bp.generated_class())
print("ASH-REFUND Listen", len(cdo.get_editor_property("AshRefundRows")), len(cdo.get_editor_property("AshRefundRecipes")), "gespeichert")
