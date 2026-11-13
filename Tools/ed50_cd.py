import unreal
bp = unreal.load_asset("/Game/Ash/UI/Lobby/W_LobbyMenu")
w = unreal.find_object(None, "/Game/Ash/UI/Lobby/W_LobbyMenu.W_LobbyMenu:WidgetTree.txtCountdown")
print("ED50", w.get_class().get_name(), "vis", w.get_visibility(), "op", w.get_editor_property("render_opacity"))
print("ED50 font", w.get_editor_property("font").export_text()[:500])
print("ED50 color", w.get_editor_property("color_and_opacity").export_text()[:200], "shadow", w.get_editor_property("shadow_color_and_opacity").export_text()[:100])
for a in bp.get_editor_property("animations"):
    print("ED50 anim", a.get_name())
    ms = a.get_editor_property("movie_scene")
    for b in ms.get_possessables():
        print("ED50   bind", b.get_name())
    for t in ms.get_tracks() if hasattr(ms, "get_tracks") else []:
        print("ED50   track", t.get_name())
    for b in ms.get_bindings() if hasattr(ms, "get_bindings") else []:
        for t in b.get_tracks():
            print("ED50   ", b.get_name(), "->", t.get_name(), t.get_class().get_name())
