import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED35-FIX3"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b = unreal.load_asset("/Game/Ash/Characters/Player/Figur/AC_AshFigur")
P = lambda i, n: next(p for p in list(i.input_pins) + list(i.output_pins) if str(p.name) == n)
g = BT.get_graph(b, "OnRep_AshFigurCode")
alle = BT.find_nodes(g, "")
inf = list(zip(alle, BT.get_node_infos(alle)))
call = [i for k, i in inf if "FigurAnwenden" in str(i.type_id)][0]
neu = None
for t in ("Variables|Ash|Figur|GetAshFigurCode", "Variables|Default|GetAshFigurCode", "Variables|GetAshFigurCode", "GetAshFigurCode"):
    try:
        n = BT.create_node(g, t, unreal.IntPoint(1200, 900))
        neu = BT.get_node_infos([n])[0]
        print(TAG, "Typ ok", t, [str(p.name) for p in list(neu.input_pins) + list(neu.output_pins)])
        break
    except Exception as e:  # noqa: BLE001
        print(TAG, "Typ nein", t, str(e)[:120])
out = [p for p in neu.output_pins if "AshFigurCode" in str(p.name) or str(p.name) == "AshFigurCode"] or list(neu.output_pins)
BT.connect_pins(out[0].pin_id, P(call, "Code").pin_id)
_, n0 = bt_dsl.compile_errors(b.get_name())
BT.compile_blueprint(b)
print(TAG, "Kompilierfehler neu", bt_dsl.compile_errors(b.get_name(), n0)[0])
print(TAG, str(BT.read_graph_dsl(g)).replace(chr(10), " | "))
for gn in ("FigurLaden", "FigurHaarLod"):
    open(f"H:/ASH/Saved/qa/hm/ed35_{gn}.txt", "w", encoding="utf-8").write(str(BT.read_graph_dsl(BT.get_graph(b, gn))))
print(TAG, str(BT.read_graph_dsl(BT.get_graph(b, "FigurLaden"))))
print(TAG, "status", b.get_editor_property("status"))
