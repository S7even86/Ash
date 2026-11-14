import unreal
cdo = unreal.load_object(None, "/Game/Ash/UI/Menus/BFL_AshMenuDaten.Default__BFL_AshMenuDaten_C")
o=""
for s in ARGS:
    try: o += "%s -> %r\n" % (s, cdo.call_method("NameVonId", args=(s, unreal.find_object(None, "/Engine/Transient"))))
    except Exception as e: o += "ERR %s\n" % str(e)[:200]
open(OUT,"w",encoding="utf-8").write(o); print(o)
