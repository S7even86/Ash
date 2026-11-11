import unreal
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
comp = unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C")
for path in ["/Game/Ash/Core/BP_PlayerController", "/Game/Ash/Core/BP_LobbyController"]:
    bp = unreal.load_asset(path)
    handles = sub.k2_gather_subobject_data_for_blueprint(bp)
    before = len(handles)
    params = unreal.AddNewSubobjectParams(parent_handle=handles[0], new_class=comp, blueprint_context=bp)
    new_handle, fail = sub.add_new_subobject(params)
    print("PROBE added", path, "before", before, "fail", fail)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print("PROBE saved", path, unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False), "after", len(sub.k2_gather_subobject_data_for_blueprint(bp)))
