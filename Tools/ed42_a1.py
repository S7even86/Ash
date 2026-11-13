import unreal, sys
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp=unreal.load_asset("/Game/Ash/Core/BP_PlayerController")
g=bt_dsl.graphs(bp)["Input Graph"]
ev=BT.find_nodes(g,"ChangeView")[0]
byname={k.get_name():k for k in BT.find_nodes(g,"")}
seen=set(); fr=[ev.get_name()]
for _ in range(8):
    nx=[]
    for nm in fr:
        if nm in seen or nm not in byname: continue
        seen.add(nm)
        i=BT.get_node_infos([byname[nm]])[0]
        pins=[]
        for p in i.output_pins:
            if p.type_id!="Exec": continue
            for c in p.connected_pins:
                n=str(c.node) if hasattr(c,'node') else str(c.pin_id.node)
                import re as _r; nn=_r.search(r'(K2Node_\w+?_\d+)',n).group(1) if _r.search(r'(K2Node_\w+?_\d+)',n) else n[-40:]
                pins.append((p.name,nn)); nx.append(nn)
        print("ED42",nm,pins)
    fr=nx
for nm in sorted(seen):
    if nm!=ev.get_name():
        print("ED42 txt",nm,[ (p.name,p.value) for p in BT.get_node_infos([byname[nm]])[0].input_pins if p.type_id!='Exec'][:6], str(BT.get_node_infos([byname[nm]])[0].type_id)[:100])
