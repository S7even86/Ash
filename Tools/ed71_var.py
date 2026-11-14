import unreal
bp=unreal.load_asset(ARGS[0]); c=unreal.get_default_object(bp.generated_class())
o=""
for n in ARGS[1:]:
    try: o+="%s = %s\n"%(n, c.get_editor_property(n))
    except Exception as e: o+="%s ERR %s\n"%(n,str(e)[:100])
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
try:
    for v in BT.list_variables(bp):
        s=str(v)
        if "rmor" in s: o+=s[:300]+"\n"
except Exception as e: o+="LV ERR %s\n"%e
open(OUT,"w").write(o)
