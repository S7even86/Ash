import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
open(OUT,"w",encoding="utf-8").write(str(BT.get_graph_dsl_docs()))
