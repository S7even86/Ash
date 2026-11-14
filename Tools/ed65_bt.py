from editor_toolset.toolsets.blueprint import BlueprintTools as BT
o = str(BT.get_graph_dsl_docs())
open(OUT,"w",encoding="utf-8").write(o)
