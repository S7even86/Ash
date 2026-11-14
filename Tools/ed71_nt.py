import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
g = bt_dsl.graphs(bp)["KleidungVorschau"]
o=""
for f in ARGS:
    try:
        r=BT.find_node_types(g,f,[])
        o+="== %s\n%s\n"%(f,"\n".join(str(x)[:160] for x in list(r)[:25]))
    except Exception as e: o+="ERR %s %s\n"%(f,str(e)[:200])
open(OUT,"w",encoding="utf-8").write(o)
