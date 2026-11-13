import unreal, sys, re, json
sys.path.insert(0,"G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
CFG=json.load(open("H:/ASH/Saved/qa/hm/ed42_chain.json"))
bp=unreal.load_asset(CFG["bp"]); g=bt_dsl.graphs(bp)[CFG["graph"]]
byname={k.get_name():k for k in BT.find_nodes(g,"")}
seen=set(); fr=[CFG["start"]]
for _ in range(CFG.get("depth",12)):
    nx=[]
    for nm in fr:
        if nm in seen or nm not in byname: continue
        seen.add(nm)
        i=BT.get_node_infos([byname[nm]])[0]
        pins=[]
        for p in i.output_pins:
            if p.type_id!="Exec": continue
            for c in p.connected_pins:
                m=re.search(r"(K2Node_\w+?_\d+)",str(c.node)); nn=m.group(1) if m else "?"
                pins.append((p.name,nn)); nx.append(nn)
        ins=[(p.name,p.value) for p in i.input_pins if p.type_id!="Exec" and p.value][:5]
        print("ED42",nm,str(i.type_id)[:70],ins,pins)
    fr=nx
