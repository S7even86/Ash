import unreal
bp=unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
cdo=unreal.get_default_object(bp.generated_class())
print("ED18 AC-CDO",[str(x) for x in cdo.get_editor_property("AshFigurCode")])
tp=unreal.load_asset("/Game/Ash/Characters/Player/ThirdPersonCharacter") or unreal.load_asset("/Game/ThirdPerson/Blueprints/ThirdPersonCharacter")
print("ED18 tp",tp)
if tp:
    sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); lib=unreal.SubobjectDataBlueprintFunctionLibrary
    for h in sds.k2_gather_subobject_data_for_blueprint(tp):
        o=lib.get_object(lib.get_data(h))
        if o and "Figur" in o.get_class().get_name(): print("ED18 komp",o.get_name(),[str(x) for x in o.get_editor_property("AshFigurCode")])
