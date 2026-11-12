import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
g = bt_dsl.graphs(b)["FigurAnwenden"]
alle = BT.find_nodes(g, "")
infos = BT.get_node_infos(alle)
pin2 = {}
for k, i in zip(alle, infos):
    for p in list(i.input_pins) + list(i.output_pins):
        pin2[str(p.pin_id)] = (k.get_name(), str(i.type_id), str(p.name))
def show(name):
    for k, i in zip(alle, infos):
        if k.get_name() == name:
            print("ED28 ==", name, str(i.type_id))
            for p in i.input_pins:
                print("ED28   in", str(p.name), [pin2.get(str(c)) for c in p.connected_pins], getattr(p, "default_value", None))
            for p in i.output_pins:
                print("ED28   out", str(p.name), [pin2.get(str(c)) for c in p.connected_pins])
for n in ("K2Node_CallFunction_44", "K2Node_CallFunction_50", "K2Node_CallFunction_134", "K2Node_CallFunction_139"):
    show(n)
# Konsumenten der FindeBindungIndex-Ergebnisse
for k, i in zip(alle, infos):
    if str(i.type_id).endswith("FindeBindungIndex"):
        for p in i.output_pins:
            if str(p.name) == "ReturnValue":
                print("ED28 FBI", k.get_name(), [pin2.get(str(c)) for c in p.connected_pins])
print("ED28 dirty", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
