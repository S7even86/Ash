import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
for n in ("rename", "retarget_node_class", "add_function_graph", "get_node_type_pins", "create_node"):
    print("ED52-DOC", n, getattr(BT, n).__doc__)
