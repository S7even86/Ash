import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
bp=unreal.load_object(None,"/Game/Ash/Core/Components/BPC_PlayerComponent.BPC_PlayerComponent")
for v in BT.list_variables(bp): o+=" V %s\n"%str(v)[:120]
for g in BT.list_graphs(bp):
    s=str(g); o+=" G %s\n"%s[s.find(':')-0:][:90] if False else " G %s\n"%g.get_name()
open(OUT,"w",encoding="utf-8").write(o)
