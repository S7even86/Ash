import glob, os, sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED37-F2"
bt_dsl.LOG = max(glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=os.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
_, n0 = bt_dsl.compile_errors(b.get_name())


def info(k):
    return BT.get_node_infos([k])[0]


def pin(k, name, richtung):
    i = info(k)
    return next(p for p in (i.input_pins if richtung == "in" else i.output_pins) if str(p.name) == name)


import re


def knoten_name(pin_id):
    return re.search(r"FigurLaden\.(K2Node_\w+)'", str(pin_id)).group(1)


# 2) FigurLaden: FigurAnServer nur an den Enden des lokalen Zweigs
g = BT.get_graph(b, "FigurLaden")
an = [k for k in BT.find_nodes(g, "") if "FigurAnServer" in str(info(k).type_id)]
assert len(an) == 1
exa = pin(an[0], "execute", "in")
for src in list(exa.connected_pins):
    nm = knoten_name(src)
    if nm in ("K2Node_DynamicCast_1", "K2Node_DynamicCast_2", "K2Node_DynamicCast_3", "K2Node_DynamicCast_4", "K2Node_DynamicCast_5", "K2Node_DynamicCast_6", "K2Node_CallFunction_55", "K2Node_CallFunction_25"):
        BT.break_pins(src, exa.pin_id)
        print(TAG, "gelöst", nm)
print(TAG, "FigurLaden Reste", sorted(knoten_name(s) for s in pin(an[0], "execute", "in").connected_pins))
BT.compile_blueprint(b)
fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
print(TAG, "Kompilierfehler", fehler, b.get_editor_property("status"))
for gn in ("FigurAnServer", "FigurLaden"):
    print(TAG, "DSL", gn, str(BT.read_graph_dsl(BT.get_graph(b, gn))).replace("\n", " | ")[-1700:])
