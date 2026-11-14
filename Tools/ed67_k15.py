import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
cv=unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
gs=bt_dsl.graphs(cv)
o=""
for k in ["Load Materials","Create Render Target","EventGraph","Add Dynamic Component"]:
    o+="\n== %s\n%s\n"%(k,str(BT.read_graph_dsl(gs[k])))
open(OUT,"w",encoding="utf-8").write(o)
