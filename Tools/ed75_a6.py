import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o=""
for n in ["/Game/Ash/Core/BP_PlayerController","/Game/Ash/Core/Components/BPC_SharedActions"]:
    bp=unreal.load_object(None,n+"."+n.split("/")[-1])
    o+="#### "+n+"\n"
    for g in BT.list_graphs(bp):
        try: d=BT.read_graph_dsl(g)
        except Exception as e: d=""
        hit=[l for l in d.split("\n") if "irst" in l]
        if hit:
            o+="== %s\n"%g.get_name()
            for l in hit: o+="   "+l.strip()[:240]+"\n"
open(OUT,"w",encoding="utf-8").write(o)
