import unreal
bp=unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); lib=unreal.SubobjectDataBlueprintFunctionLibrary
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o=lib.get_object(lib.get_data(h))
    if o is None: continue
    z=f"ED18 {o.get_name()} [{o.get_class().get_name()}]"
    if isinstance(o,unreal.SceneComponent):
        t=o.relative_transform if hasattr(o,"relative_transform") else None
        z+=f" loc={o.get_editor_property('relative_location')} rot={o.get_editor_property('relative_rotation')}"
    if isinstance(o,unreal.SceneCaptureComponent2D):
        z+=f" fov={o.get_editor_property('fov_angle')} proj={o.get_editor_property('projection_type')} ortho={o.get_editor_property('ortho_width')}"
    print(z)
