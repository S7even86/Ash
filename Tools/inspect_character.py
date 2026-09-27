"""Nur lesend: Aufbau des ESRPG-Spielercharakters (Komponenten, Mesh, Skelett, AnimBP)."""
import unreal
BP = "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player"
bp = unreal.load_asset(BP)
gen = bp.generated_class()
cdo = unreal.get_default_object(gen)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
print("ASH-CHAR parent:", unreal.BlueprintEditorLibrary.get_parent_class(bp).get_name() if hasattr(unreal.BlueprintEditorLibrary, "get_parent_class") else "?")
for h in handles:
    data = unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h)
    obj = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(data)
    if obj is None:
        continue
    name = unreal.SubobjectDataBlueprintFunctionLibrary.get_variable_name(data)
    extra = ""
    if isinstance(obj, unreal.SkeletalMeshComponent):
        sm = obj.get_editor_property("skeletal_mesh_asset") if hasattr(obj, "get_skeletal_mesh_asset") or True else None
        try:
            sm = obj.get_skeletal_mesh_asset()
        except Exception:
            pass
        extra = f" mesh={sm.get_path_name() if sm else None} skeleton={(sm.skeleton.get_path_name() if sm else None)} anim={obj.get_editor_property('anim_class')}"
    if isinstance(obj, unreal.SpringArmComponent):
        extra = f" arm={obj.get_editor_property('target_arm_length')} socketoffset={obj.get_editor_property('socket_offset')} pawnctrl={obj.get_editor_property('use_pawn_control_rotation')}"
    if isinstance(obj, unreal.CameraComponent):
        extra = f" fov={obj.get_editor_property('field_of_view')} pawnctrl={obj.get_editor_property('use_pawn_control_rotation')}"
    print("ASH-CHAR comp:", name, "|", obj.get_class().get_name(), extra)
mesh = cdo.get_editor_property("mesh")
if mesh:
    sm = mesh.get_skeletal_mesh_asset()
    print("ASH-CHAR CDO mesh:", sm.get_path_name() if sm else None, "| skeleton:", sm.skeleton.get_path_name() if sm else None, "| anim:", mesh.get_editor_property("anim_class"))
for sub in ["BP_Character_Player_Survivor", "BP_Character_Player_Captain"]:
    b = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Characters/Players/" + sub)
    c = unreal.get_default_object(b.generated_class())
    m = c.get_editor_property("mesh")
    sm = m.get_skeletal_mesh_asset() if m else None
    print("ASH-CHAR", sub, "mesh:", sm.get_path_name() if sm else None, "anim:", m.get_editor_property("anim_class") if m else None)

