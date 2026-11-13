# ED50: Knoten der Custom-Events OnHosted (W_LobbyMenu) und HostGame (BPC_LobbyComponent) mit Pin-Verbindungen (nur lesen)
import unreal, sys
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
def dump(p, ev):
    bp = unreal.load_asset(p); g = bt_dsl.graphs(bp)["EventGraph"]
    alle = BT.find_nodes(g, ""); inf = BT.get_node_infos(alle)
    idx = {}
    for k, i in zip(alle, inf):
        for pin in list(i.input_pins) + list(i.output_pins):
            idx[pin.pin_id.export_text()] = k.get_name()
    start = [k for k, i in zip(alle, inf) if ev in str(i.type_id)][0]
    byname = {k.get_name(): i for k, i in zip(alle, inf)}
    names, todo = set(), [start.get_name()]
    while todo:
        n = todo.pop()
        if n in names: continue
        names.add(n)
        for pin in byname[n].output_pins:
            if True:
                for c in pin.connected_pins:
                    t = idx.get(c.export_text())
                    if t and t != n: todo.append(t)
    for k, i in zip(alle, inf):
        if k.get_name() in names:
            print("ED50 ", k.get_name(), str(i.type_id))
            for pin in i.output_pins:
                for c in pin.connected_pins:
                    print("ED50      out", pin.name, "->", idx.get(str(c), "?"))
dump("/Game/Ash/UI/Lobby/W_LobbyMenu", "OnHosted")
dump("/Game/Ash/Core/Components/BPC_LobbyComponent", "HostGame")
