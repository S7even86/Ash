import unreal
sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
comp = unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C")
for path in ["/Game/Ash/Core/BP_PlayerController", "/Game/Ash/Core/BP_LobbyController"]:
    bp = unreal.load_asset(path)
    handles = sub.k2_gather_subobject_data_for_blueprint(bp)
    existing = []
    for h in handles:
        d = sub.k2_find_subobject_data_from_handle(h)
        try:
            existing.append(d.get_editor_property("object_name") if False else str(d.get_name()))
        except Exception:
            existing.append("?")
    print("PROBE", path, "handles", len(handles), "names", existing[:12])
