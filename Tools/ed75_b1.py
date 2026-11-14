import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshNewWorld")
o=" | ".join(g.get_name() for g in BT.list_graphs(bp))+"\n"
for g in BT.list_graphs(bp):
    d=BT.read_graph_dsl(g)
    if ARGS and g.get_name() in ARGS or (not ARGS and ("oppelt" in d or "dup" in d.lower() or "HmStdName" in d)):
        o+="== %s\n%s\n"%(g.get_name(),d[:5000])
open(OUT,"w",encoding="utf-8").write(o)
