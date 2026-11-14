import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for n in sorted(dir(BT)):
    if n.startswith("_"): continue
    f=getattr(BT,n)
    o+="%s: %s\n"%(n,(f.__doc__ or "").strip().split("\n")[0][:160])
open(OUT,"w",encoding="utf-8").write(o)
