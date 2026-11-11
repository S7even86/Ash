import unreal
cls = unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C")
unreal.get_default_object(cls).set_editor_property("replicates", True)
ac = unreal.load_asset("/Game/Ash/Core/Components/AC_AshCharakterClient")
unreal.BlueprintEditorLibrary.compile_blueprint(ac)
print("PROBE ac", unreal.get_default_object(cls).get_editor_property("replicates"), unreal.EditorAssetLibrary.save_loaded_asset(ac, only_if_is_dirty=False))
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
for p in ("/Game/Ash/Core/BP_PlayerController", "/Game/Ash/Core/BP_LobbyController"):
    bp = unreal.load_asset(p)
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
        if o and "CharakterClient" in o.get_class().get_name():
            o.set_editor_property("replicates", True)
            print("PROBE", p, o.get_editor_property("replicates"))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print("PROBE saved", p, unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))
