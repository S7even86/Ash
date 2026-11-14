from editor_toolset.toolsets.blueprint import BlueprintTools as BT
d=str(BT.get_graph_dsl_docs())
open("H:/ASH/Saved/qa/ui75/dsl_doc.txt","w",encoding="utf-8").write(d)
