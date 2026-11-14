import unreal
o = ""
cdo = unreal.load_object(None, "/Game/Ash/Core/Save/BFL_AshSicher.Default__BFL_AshSicher_C")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
slot = ARGS[0]
for erw in ("SAV_ServerData", "SAV_"):
    try:
        r = cdo.call_method("SicherLaden", args=(w, slot, erw, w))
        o += "Erwartet %s -> %s\n" % (erw, r)
    except Exception as e:
        o += "ERR %s %s\n" % (erw, str(e)[:300])
gs = unreal.GameplayStatics.load_game_from_slot(slot + "_neu", 0)
o += "direkt _neu: %s | %s\n" % (gs, gs.get_class().get_name() if gs else "")
o += "DisplayName: %s\n" % (unreal.SystemLibrary.get_class_display_name(gs.get_class()) if gs else "")
open(OUT, "w", encoding="utf-8").write(o); print(o)
