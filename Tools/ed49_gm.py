import unreal
for p in ["/Game/Ash/Core/GM_Lobby", "/Game/Ash/Core/SurvivalGamemode"]:
    c = unreal.load_class(None, p + "." + p.rsplit("/", 1)[1] + "_C")
    d = unreal.get_default_object(c)
    print("ED49-GM", p, "seamless=", d.get_editor_property("use_seamless_travel"))
ps = unreal.load_object(None, "/Script/EngineSettings.Default__GameMapsSettings")
print("ED49-GM TransitionMap", ps.get_editor_property("transition_map"), "Default", ps.get_editor_property("game_default_map"))
