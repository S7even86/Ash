# ed29 (12.11.): A4 (BP_LobbyPod.RemovePod setzt FigurStandard) und A15 (WBP_AshCharacterPick.FensterSchliessen ruft BPC_LobbyComponent.FigurAktualisieren).
# Nur im Speicher, nicht speichern. Aufruf: Tools/hm_ue.sh "G:/Game/Tools/ed29_bau_pod_fenster.py" 300 3
import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib; importlib.reload(ed29_lib)
from ed29_lib import *
TAG = "ED29"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")

# ---- A4: RemovePod
pb = unreal.load_asset(POD)
eg = bt_dsl.graphs(pb)["EventGraph"]
by = refresh(eg)
_, n0 = bt_dsl.compile_errors(pb.get_name())
ev = ereignis(by, "RemovePod")
cur = None; nxt = ziel(ev)
while nxt:
    assert len(nxt) == 1, nxt
    cur = nxt[0]; nxt = ziel(by[cur][0])
assert "SetPlayerName" in str(by[cur][1].type_id), by[cur][1].type_id
std = neu(eg, "Class|ACAshFigur|FigurStandard", 1300, 1024)
get = neu(eg, "Variables|Default|GetAshFigur", 1100, 1100)
gi = BT.get_node_infos([get])[0]
BT.connect_pins(pin(by[cur][0], "then", True), pin(std, "execute"))
BT.connect_pins(gi.output_pins[0].pin_id, pin(std, "self"))
BT.compile_blueprint(pb, True)
fehler, _ = bt_dsl.compile_errors(pb.get_name(), n0)
d = str(BT.read_graph_dsl(eg))
i = d.index("(event Custom|RemovePod"); j = d.find("\n(event", i + 5)
print(TAG, "A4 RemovePod:", d[i:j].replace(chr(10), " | "), "Fehler", fehler, pb.get_editor_property("status"))
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler Pod – NICHT speichern")

# ---- A15: FensterSchliessen
wb, g, by = load(WIN, "FensterSchliessen")
_, n0 = bt_dsl.compile_errors(wb.get_name())
entry = [n for n, (k, i) in by.items() if "FunctionEntry" in n][0]
first = ziel(by[entry][0])
assert len(first) == 1
gp = neu(g, "Game|GetPlayerController", -400, 300)
BT.set_pin_value(pin(gp, "PlayerIndex"), "0")
glc = neu(g, "Class|BFLLobby|GetLobbyComponent", -150, 300)
iv = neu(g, "Utilities|IsValid", 100, 150)
akt = neu(g, "Class|BPCLobbyComponent|FigurAktualisieren", 400, 150)
ii = BT.get_node_infos([glc])[0]
print(TAG, "GetLobbyComponent Pins in", [str(p.name) for p in ii.input_pins], "out", [str(p.name) for p in ii.output_pins])
ivi = BT.get_node_infos([iv])[0]
print(TAG, "IsValid Pins in", [str(p.name) for p in ivi.input_pins], "out", [str(p.name) for p in ivi.output_pins])
BT.connect_pins(pin(gp, "ReturnValue", True), ii.input_pins[0].pin_id)
BT.connect_pins(ii.output_pins[0].pin_id, ivi.input_pins[1].pin_id if str(ivi.input_pins[0].type_id) == "Exec" else ivi.input_pins[0].pin_id)
BT.connect_pins(ii.output_pins[0].pin_id, pin(akt, "self"))
trenne_alle(by[entry][0], "then", True)
BT.connect_pins(pin(by[entry][0], "then", True), pin(iv, "Exec") if pins_of(iv, "Exec") else pin(iv, "execute"))
BT.connect_pins(pin(iv, "Is Valid", True), pin(akt, "execute"))
BT.connect_pins(pin(iv, "Is Valid", True) if False else pin(akt, "then", True), pin(by[first[0]][0], "execute"))
BT.connect_pins(pin(iv, "Is Not Valid", True), pin(by[first[0]][0], "execute"))
BT.compile_blueprint(wb, True)
fehler, _ = bt_dsl.compile_errors(wb.get_name(), n0)
d = str(BT.read_graph_dsl(g))
print(TAG, "A15 FensterSchliessen:", d.replace(chr(10), " | ")[:2500], "Fehler", fehler, wb.get_editor_property("status"))
dump(refresh(g), f"{QA}/ed29_n_WIN_FensterSchliessen_neu.txt")
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler Fenster – NICHT speichern")
