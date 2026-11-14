import unreal, sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshCharacters")
g = bt_dsl.graphs(bp)["HmEchtNeu"]
o=""
for t in ARGS:
    try:
        i = BT.get_node_type_pins(g, t)
        o += t + " in: %s out: %s\n" % ([(str(p.name),str(p.type_id)) for p in i.input_pins], [(str(p.name),str(p.type_id)) for p in i.output_pins])
    except Exception as e:
        o += t+" EXC "+str(e)[:200]+"\n"
open(OUT,"w",encoding="utf-8").write(o)
