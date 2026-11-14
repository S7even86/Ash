import unreal
bp=unreal.load_asset(ARGS[0]); c=unreal.get_default_object(bp.generated_class())
o=""
for n in ARGS[1:]:
    try: o+="%s = %s\n"%(n, c.get_editor_property(n))
    except Exception as e: o+="%s ERR %s\n"%(n,e)
open(OUT,"w",encoding="utf-8").write(o)
