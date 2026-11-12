import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b=unreal.load_asset("/Game/Ash/Core/Others/BP_CharacterView")
if b is None:
    print("ED18 kein BP"); 
else:
    gs=bt_dsl.graphs(b)
    print("ED18 graphs",list(gs.keys()))
    for n,g in gs.items():
        t=BT.read_graph_dsl(g)
        print("ED18 ==",n,len(t)); print(t[2400:] if n=="Load Customization" else "")
