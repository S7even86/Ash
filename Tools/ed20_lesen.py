# ed20: BP_CharacterView lesen (Komponenten, Grooms, Lichter, Materialien). Nur Lesen.
import unreal
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
lib = unreal.SubobjectDataBlueprintFunctionLibrary
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o = lib.get_object(lib.get_data(h))
    print("ED20 komp", o.get_name(), o.get_class().get_name())
    if isinstance(o, unreal.SceneCaptureComponent2D):
        print("ED20  cap", o.get_editor_property("capture_source"), o.get_editor_property("fov_angle"), o.get_editor_property("texture_target"), o.get_editor_property("post_process_blend_weight"))
        for k in ("auto_exposure_method","auto_exposure_bias"): pass
    if isinstance(o, unreal.LightComponent):
        print("ED20  licht", o.get_editor_property("intensity"), o.get_editor_property("light_color"))
    if isinstance(o, unreal.MeshComponent):
        print("ED20  mats", [m.get_name() if m else None for m in o.get_materials()])
try:
    rt = unreal.load_asset("/Game/Ash/Core/Others/RT_CharacterView")
    print("ED20 rt", rt.get_name(), rt.get_editor_property("size_x"), rt.get_editor_property("size_y"))
except Exception as e: print("ED20 rt?", e)
