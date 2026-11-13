# ED54 Punkt 2: Wartezeit nach GO! auf 0: Delay am HostGame-Aufruf (CountdownHost und EventGraph) von 1,0 auf -1,0, damit HostGame.Delay+1 = 0.
# BPC_LobbyComponent darf laut S7even (13.11.) gezielt geaendert und gespeichert werden. Play darf nicht laufen.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ED54-C"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
P = "/Game/Ash/Core/Components/BPC_LobbyComponent"
bp = unreal.load_asset(P); gs = bt_dsl.graphs(bp)
ZIELE = (("CountdownHost", "K2Node_CallFunction_1"), ("EventGraph", "K2Node_CallFunction_36"))
for gn, nn in ZIELE:
    g = gs[gn]
    for k in BT.find_nodes(g, ""):
        if k.get_name() == nn:
            i = BT.get_node_infos([k])[0]
            assert "|HostGame" in str(i.type_id), i.type_id
            p = next(p for p in i.input_pins if str(p.name) == "Delay")
            print(TAG, gn, nn, "Delay vorher", BT.get_pin_value(p.pin_id))
            BT.set_pin_value(p.pin_id, "-1.0")
            i2 = BT.get_node_infos([k])[0]
            print(TAG, gn, nn, "Delay nachher", BT.get_pin_value(next(p for p in i2.input_pins if str(p.name) == "Delay").pin_id))
BT.compile_blueprint(bp, True)
print(TAG, "Status", str(bp.get_editor_property("status")))
print(TAG, "Fehler/Warnungen im Log:", bt_dsl.compile_errors("BPC_LobbyComponent")[0][-3:])
