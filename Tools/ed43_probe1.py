import unreal
sds=unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); lib=unreal.SubobjectDataBlueprintFunctionLibrary
for p in ["/Game/Ash/Core/BP_LobbyPod","/Game/Ash/Characters/Player/Figur/BP_AshEditorFigur"]:
    bp=unreal.load_asset(p)
    print("ED43",p[-16:],[lib.get_object(lib.get_data(h)).get_name()+":"+lib.get_object(lib.get_data(h)).get_class().get_name() for h in sds.k2_gather_subobject_data_for_blueprint(bp) if lib.get_object(lib.get_data(h))])
