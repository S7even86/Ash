import unreal
cdo = unreal.load_object(None, "/Game/Ash/UI/Menus/BFL_AshMenuDaten.Default__BFL_AshMenuDaten_C")
wc = unreal.find_object(None, "/Engine/Transient")
o=""
for s,m in ARGS:
    try: o += "%r %d -> %r\n" % (s, m, cdo.call_method("Zusammen", args=(wc, s, m)))
    except Exception as e: o += "ERR %s\n" % str(e)[:300]
open(OUT,"w",encoding="utf-8").write(o); print(o)
