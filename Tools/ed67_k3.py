import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/BP_LobbyPod")
g = bt_dsl.graphs(bp)["UnterhoseSichern"]
o = str(BT.read_graph_dsl(g))+"\n"
K="/Game/Ash/Characters/Player/Kleidung/"
for n in ["MI_AshBruche_Leinen","MI_AshUnderwear_Short","MI_AshBruche","MI_AshBruche_Cultist","MI_AshUnderwear_Shirt"]:
    m=unreal.load_asset(K+n)
    o+="\n%s parent=%s\n"%(n, m.get_editor_property("parent").get_path_name() if m.get_editor_property("parent") else None)
    for t in m.get_editor_property("texture_parameter_values"):
        o+="  tex %s = %s\n"%(t.parameter_info.name, t.parameter_value.get_path_name() if t.parameter_value else None)
    for v in m.get_editor_property("vector_parameter_values"):
        o+="  vec %s = %s\n"%(v.parameter_info.name, v.parameter_value)
open(OUT,"w",encoding="utf-8").write(o)
