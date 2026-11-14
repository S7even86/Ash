import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_object(None,"/Game/Ash/Core/ThirdPersonCharacter.ThirdPersonCharacter")
o=""
names=[g.get_name() for g in BT.list_graphs(bp)]
o+=" | ".join(names)+"\n"
for g in BT.list_graphs(bp):
    if g.get_name() in ARGS:
        o+="== %s\n%s\n"%(g.get_name(),BT.read_graph_dsl(g)[:6000])
open(OUT,"w",encoding="utf-8").write(o)
