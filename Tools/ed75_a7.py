import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
bp=unreal.load_object(None,"/Game/Ash/Core/Components/BPC_SharedActions.BPC_SharedActions")
for g in BT.list_graphs(bp):
    d=BT.read_graph_dsl(g)
    i=d.find("(event Custom|SetViewmode")
    if i>=0: o+="== SA %s\n%s\n"%(g.get_name(),d[i:i+2500])
open(OUT,"w",encoding="utf-8").write(o)
