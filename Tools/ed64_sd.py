import unreal
o = ""
cdo = unreal.load_object(None, "/Game/Ash/Core/Save/BFL_AshSicher.Default__BFL_AshSicher_C")
for s in ARGS:
    try: o += "%s SlotDa=%s\n" % (s, cdo.call_method("SlotDa", args=(s, unreal.find_object(None, "/Engine/Transient"))))
    except Exception as e: o += "ERR %s\n" % str(e)[:200]
    o += "exist main=%s neu=%s\n" % (unreal.GameplayStatics.does_save_game_exist(s, 0), unreal.GameplayStatics.does_save_game_exist(s + "_neu", 0))
open(OUT, "w", encoding="utf-8").write(o); print(o)
