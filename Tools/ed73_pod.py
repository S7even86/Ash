import unreal
o = ""
w = unreal.EditorLevelLibrary.get_editor_world() if hasattr(unreal.EditorLevelLibrary, "get_editor_world") else None
o += "world %s\n" % (w.get_path_name() if w else None)
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
cdo = unreal.get_default_object(bp.generated_class())
for c in cdo.get_components_by_class(unreal.SceneComponent):
    try:
        o += "%s %s loc=%s rot=%s\n" % (c.get_name(), c.get_class().get_name(), c.get_editor_property("relative_location"), c.get_editor_property("relative_rotation"))
    except Exception as e: o += "%s ERR %s\n" % (c.get_name(), str(e)[:60])
open(OUT, "w", encoding="utf-8").write(o)
