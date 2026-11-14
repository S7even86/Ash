# ED60 Punkt 32: FensterSchliessen neu schreiben (FensterLager mit Wahrheitswert "Lager-Band existiert" statt immer false). Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/UI/Lobby/WBP_AshCharacterPick")
g = bt_dsl.graphs(bp)["FensterSchliessen"]
alt = open("G:/Game/Tools/_fs_alt.txt", encoding="utf-8").read()
ZEILEN = [
    '(if (> (Utilities|Array|Length (Widget|GetAllWidgetsOfClass "/Game/Ash/UI/Menus/WBP_AshLager.WBP_AshLager_C")) 0)',
    '  (CallFunction|FensterLager true)',
    '  (else',
    '    (CallFunction|FensterLager false)))',
]
NEU = alt.replace("(CallFunction|FensterLager false)", "\n      ".join(ZEILEN))
assert NEU != alt
for k in BT.find_nodes(g, ""):
    if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name():
        BT.delete_node(k)
BT.write_graph_dsl(g, NEU)
BT.compile_blueprint(bp, True)
g = bt_dsl.graphs(bp)["FensterSchliessen"]
print("ED60 Knoten", len(BT.find_nodes(g, "")), "status", bp.get_editor_property("status"))
print(str(BT.read_graph_dsl(g)))
