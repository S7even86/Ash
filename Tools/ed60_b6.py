# ED60: Timer-Versuch in FensterAnwenden zurueck (erzeugte Fehler nach dem Schliessen). Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
g = bt_dsl.graphs(bp)["FensterAnwenden"]
alt = str(BT.read_graph_dsl(g))
zeile = '\n  (Utilities|Time|SetTimerbyFunctionName self "HmKleidungPruefen" 0.5 true))'
assert alt.rstrip().endswith(zeile.strip())
neu = alt.rstrip()[:-len(zeile)] + ")"
for k in BT.find_nodes(g, ""):
    if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name():
        BT.delete_node(k)
BT.write_graph_dsl(g, neu)
BT.compile_blueprint(bp, True)
g = bt_dsl.graphs(bp)["FensterAnwenden"]
print("ED60 Knoten", len(BT.find_nodes(g, "")), "status", bp.get_editor_property("status"))
print(str(BT.read_graph_dsl(g)))
