import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = bt_dsl.ensure_fn(bp, "KleidungVorschau", [])
o=""
for code in CODES:
    for k in BT.find_nodes(g, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name(): BT.delete_node(k)
    try:
        r = BT.write_graph_dsl(g, code)
    except Exception as e: r = "EXC "+str(e)[:600]
    o += "---\n"+code+"\n=> "+str(r)[:800]+"\n"+str(BT.read_graph_dsl(g))+"\n"
open(OUT,"w",encoding="utf-8").write(o)
