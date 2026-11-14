# ED60 Punkt 32: im Zweig "Lager-Band existiert" den Wert An=true setzen (die DSL-Literale kamen beide als false an). Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
g = bt_dsl.graphs(bp)["FensterSchliessen"]
ns = BT.find_nodes(g, ""); infs = BT.get_node_infos(ns)
byname = {n.get_name(): i for n, i in zip(ns, infs)}
ziel = None
for n, i in zip(ns, infs):
    if str(i.type_id).endswith("|FensterLager"):
        ex = [p for p in i.input_pins if str(p.name) == "execute"][0]
        quelle = [str(c) for c in ex.connected_pins]
        an = [p for p in i.input_pins if str(p.name) == "An"][0]
        print("ED60 FensterLager", n.get_name(), "von", [q[-80:] for q in quelle], "An=", getattr(an, "value", None))
        # Zweig: Quelle ist das then-Pin (index 0) der Branch-Kontrolle mit Bedingung > 0
        if any("index_id: 0" in q for q in quelle) and any("IfThenElse" in q for q in quelle):
            ziel = (n, an, i)
print("ED60 Ziel", ziel[0].get_name() if ziel else None)
BT.set_pin_value(ziel[1].pin_id, "true")
BT.compile_blueprint(bp, True)
g = bt_dsl.graphs(bp)["FensterSchliessen"]
print(str(BT.read_graph_dsl(g)))
print("ED60 status", bp.get_editor_property("status"), "Knoten", len(BT.find_nodes(g, "")))
