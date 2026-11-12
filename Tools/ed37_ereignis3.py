import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
for e in BT.list_events(b): print("ED37-E ev", str(e)[:600])
g = BT.get_graph(b, "EventGraph")
alle = BT.find_nodes(g, "")
for k, i in zip(alle, BT.get_node_infos(alle)):
    if k.get_class().get_name() != "K2Node_CustomEvent": continue
    print("ED37-E info", str(i.export_text())[:1500])
    for p in i.output_pins: print("ED37-E pin", p.name, p.type_id, str(p.export_text())[:500])
print("ED37-E repl", BT.get_variable_replication(b, "AshFigurCode"))
