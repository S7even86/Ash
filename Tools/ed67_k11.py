import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
bp=unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
gs=bt_dsl.graphs(bp)
for k in ["KleidungAnlegen","Set Dynamic Material","FigurAnzeigen"]:
    o+="\n== %s\n%s\n"%(k,str(BT.read_graph_dsl(gs[k])))
cv=unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
gs2=bt_dsl.graphs(cv)
o+="CV graphs %s parent %s\n"%({k:len(str(BT.read_graph_dsl(v))) for k,v in gs2.items()}, cv.generated_class().get_name())
open(OUT,"w",encoding="utf-8").write(o)
