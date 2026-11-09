# U5 u1, Teil 4 (09.11.): Eltern und Leader-Pose der Bauteile von ThirdPersonCharacter (nur lesen).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u1_eltern.py" --project Ash --timeout 120
import unreal

sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
handles = sds.k2_gather_subobject_data_for_blueprint(bp)
for h in handles:
    d = sds.k2_find_subobject_data_from_handle(h)
    name = lib.get_variable_name(d)
    try:
        ph = lib.get_parent_handle(d)
        pd = sds.k2_find_subobject_data_from_handle(ph)
        eltern = lib.get_variable_name(pd) if pd else None
    except Exception as e:  # noqa: BLE001
        eltern = f"Fehler {e.__class__.__name__}"
    obj = lib.get_object(d)
    extra = ""
    if isinstance(obj, unreal.SkinnedMeshComponent):
        try:
            l = obj.get_editor_property("leader_pose_component")
            extra = f" Leader={l.get_name() if l else None}"
        except Exception as e:  # noqa: BLE001
            extra = f" Leader-Fehler {e.__class__.__name__}"
        try:
            ap = obj.get_editor_property("attach_parent")
            extra += f" AttachParent={ap.get_name() if ap else None}"
        except Exception as e:  # noqa: BLE001
            extra += f" AttachParent-Fehler {e.__class__.__name__}"
    print(f"u1: {name} ← {eltern}{extra}")
print("u1 Teil 4: fertig")
