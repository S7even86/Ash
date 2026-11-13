import unreal
for p in ("/Game/Ash/Core/GM_Lobby", "/Game/Ash/Core/SurvivalGamemode"):
    try:
        c = unreal.load_asset(p).generated_class()
        print("ED40P", p, "seamless", unreal.get_default_object(c).get_editor_property("use_seamless_travel"))
    except Exception as e:
        print("ED40P", p, "Fehler", str(e)[:100])
ls = unreal.get_default_object(unreal.ULSLoadingScreenSettings)
print("ED40P ULS enabled", ls.get_editor_property("enabled"), "minTime", ls.get_editor_property("minimum_display_time"), "fadeIn", ls.get_editor_property("fade_in_duration"))
