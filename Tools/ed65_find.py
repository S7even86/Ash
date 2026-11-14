import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/BFL_AshMenuDaten")
g = bt_dsl.graphs(bp)["NameVonId"]
o=""
for k in BT.find_nodes(g,""):
    i = BT.get_node_infos([k])[0]
    o += "%s | %s\n" % (k.get_name(), str(getattr(i,"type_id",""))[:200])
open(OUT,"w",encoding="utf-8").write(o)
