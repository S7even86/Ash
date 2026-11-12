# ed29 (12.11.): Vorher/Nachher-Beleg. Modus "alt": baut im Speicher den alten Zustand nach (CLIENTFigurCode mit Delay 1.5 vor dem Anwenden, RemovePod ohne FigurStandard),
# Modus "neu": stellt den Fix wieder her. Nichts wird gespeichert. Aufruf: Tools/hm_ue.sh "G:/Game/Tools/ed29_alt_neu.py alt|neu" 120 3
import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib; importlib.reload(ed29_lib)
from ed29_lib import *
TAG = "ED29"
MODUS = sys.argv[1]
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
b, eg, by = load(LC, "EventGraph")
ev = ereignis(by, "CLIENTFigurCode")
anw = [n for n, (k, i) in by.items() if str(i.type_id).endswith("FigurPodAnwenden")]
assert len(anw) == 1, anw
anw = by[anw[0]][0]
delays = [n for n, (k, i) in by.items() if "FlowControl|Delay" in str(i.type_id) and float(str([p.value for p in i.input_pins if str(p.name) == "Duration"][0] or 0) or 0) == 1.5]
pb, peg, pby = load(POD, "EventGraph")
std = [n for n, (k, i) in pby.items() if str(i.type_id).endswith("FigurStandard")]
assert len(std) == 1, std
std = pby[std[0]][0]
vor = [nm(c) for p in pby[std.get_name()][1].input_pins if str(p.name) == "execute" for c in p.connected_pins]
if MODUS == "alt":
    assert not delays, delays
    d = neu(eg, "Utilities|FlowControl|Delay", 3800, 7360)
    BT.set_pin_value(pin(d, "Duration"), "1.5")
    trenne_alle(ev, "then", True)
    BT.connect_pins(pin(ev, "then", True), pin(d, "execute"))
    BT.connect_pins(pin(d, "then", True), pin(anw, "execute"))
    # RemovePod: FigurStandard abklemmen
    assert len(vor) == 1, vor
    st_ = pby[vor[0]][0]
    BT.break_pins(pin(st_, "then", True), pin(std, "execute"))
    print(TAG, "alt: Delay 1.5 vor FigurPodAnwenden, FigurStandard aus RemovePod abgeklemmt (", vor[0], ")")
else:
    assert len(delays) == 1, delays
    trenne_alle(by[delays[0]][0], "then", True); trenne_alle(ev, "then", True)
    BT.connect_pins(pin(ev, "then", True), pin(anw, "execute"))
    BT.delete_node(by[delays[0]][0])
    # RemovePod: Kette bis SetPlayerName_7 -> FigurStandard
    ev2 = ereignis(pby, "RemovePod")
    cur = None; nxt = ziel(ev2)
    while nxt:
        cur = nxt[0]; nxt = ziel(pby[cur][0])
    assert "SetPlayerName" in str(pby[cur][1].type_id), cur
    BT.connect_pins(pin(pby[cur][0], "then", True), pin(std, "execute"))
    print(TAG, "neu: Delay entfernt, FigurStandard wieder in RemovePod (nach", cur, ")")
for bp in (b, pb):
    _, n0 = bt_dsl.compile_errors(bp.get_name())
    BT.compile_blueprint(bp, True)
    print(TAG, bp.get_name(), "Fehler:", bt_dsl.compile_errors(bp.get_name(), n0)[0], bp.get_editor_property("status"))
d1 = str(BT.read_graph_dsl(eg)); i = d1.index("(event Custom|CLIENTFigurCode"); print(TAG, d1[i:d1.find("\n(event", i + 5)].replace(chr(10), " | "))
d2 = str(BT.read_graph_dsl(peg)); i = d2.index("(event Custom|RemovePod"); print(TAG, d2[i:d2.find("\n(event", i + 5)].replace(chr(10), " | "))
