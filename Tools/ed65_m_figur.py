# ed65 Befund 11: Figur-Zeile im Laden-Fenster zeigt den Namen wie der Rest des Spiels (AnzeigeName: spielender Charakter), nicht den Windows-Namen.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
bp = unreal.load_asset("/Game/Ash/Core/Components/BPC_AshWeltDaten")
g = bt_dsl.graphs(bp)["FigurW"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
sn = [(k, i) for k, i in zip(alle, infos) if str(getattr(i, "type_id", "")) == "|SpielerNameW"]
assert len(sn) == 1
sk, si = sn[0]
gp = [i for k, i in zip(alle, infos) if str(getattr(i, "type_id", "")) == "Game|GetPlayerController"]
assert gp
an = BT.get_node_infos([BT.create_node(g, "Class|BFLAshMenuDaten|AnzeigeName", unreal.IntPoint(int(si.position.x) + 300, int(si.position.y)))])[0]
print([str(p.name) for p in an.input_pins], [str(p.name) for p in an.output_pins])
outs = [p for p in si.output_pins if str(p.name) not in ("then",)]
sout = outs[0]
anout = [p for p in an.output_pins if str(p.name) != "then"][0]
# Daten
for c in list(sout.connected_pins):
    BT.break_pins(sout.pin_id, c)
    BT.connect_pins(anout.pin_id, c)
std = [p for p in an.input_pins if str(p.name).lower().startswith("standard")][0]
ctl = [p for p in an.input_pins if str(p.name).lower().startswith("controller")][0]
BT.connect_pins(sout.pin_id, std.pin_id)
BT.connect_pins([p for p in gp[0].output_pins if str(p.name) == "ReturnValue"][0].pin_id, ctl.pin_id)
# Ausfuehrung
then = pin(si, "then", True)
for c in list(then.connected_pins):
    BT.break_pins(then.pin_id, c)
    BT.connect_pins(pin(an, "then", True).pin_id, c)
BT.connect_pins(then.pin_id, pin(an, "execute", False).pin_id)
BT.compile_blueprint(bp)
print(str(BT.read_graph_dsl(g))[:1400])
