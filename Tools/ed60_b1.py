# ED60 Punkt 32: FensterSchliessen stellt das Lager-Band nur wieder her, wenn eines existiert (FensterLager(true) statt immer false). Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
g = bt_dsl.graphs(bp)["FensterSchliessen"]
n0 = len(BT.find_nodes(g, "")); alt = str(BT.read_graph_dsl(g))
print("ED60 Knoten vorher", n0)
NEU = alt.replace("(CallFunction|FensterLager false)", '(CallFunction|FensterLager (> (Utilities|Array|Length (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Menus/WBP_AshLager.WBP_AshLager_C")) 0))')
assert NEU != alt
for k in BT.find_nodes(g, ""):
    if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name(): BT.delete_node(k)
BT.write_graph_dsl(g, NEU)
BT.compile_blueprint(bp, True)
g = bt_dsl.graphs(bp)["FensterSchliessen"]
print("ED60 Knoten nachher", len(BT.find_nodes(g, "")), "status", bp.get_editor_property("status"))
print(str(BT.read_graph_dsl(g)))

# Punkt 7: Kleidungs-Knopf wiederholt pruefen (die Teile der Vorschau-Figur tragen ihr Mesh erst nach dem ersten Aufruf)
g2 = bt_dsl.graphs(bp)["FensterAnwenden"]
m0 = len(BT.find_nodes(g2, "")); alt2 = str(BT.read_graph_dsl(g2))
print("ED60 FensterAnwenden Knoten vorher", m0)
assert alt2.rstrip().endswith("(CallFunction|HmKleidungPruefen))")
NEU2 = alt2.rstrip()[:-1] + '\n  (Utilities|Time|SetTimerbyFunctionName self "HmKleidungPruefen" 0.5 true))'
for k in BT.find_nodes(g2, ""):
    if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name(): BT.delete_node(k)
BT.write_graph_dsl(g2, NEU2)
BT.compile_blueprint(bp, True)
g2 = bt_dsl.graphs(bp)["FensterAnwenden"]
print("ED60 FensterAnwenden Knoten nachher", len(BT.find_nodes(g2, "")), "status", bp.get_editor_property("status"))
print(str(BT.read_graph_dsl(g2)))
