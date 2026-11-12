# ed29 (12.11.): A15 Fortsetzung (siehe ed29_bau_pod_fenster.py): Pins der angelegten Knoten in WBP_AshCharacterPick.FensterSchliessen verbinden.
import sys, importlib
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib; importlib.reload(ed29_lib)
from ed29_lib import *
TAG = "ED29"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")

# ---- A15: FensterSchliessen (Fortsetzung nach Abbruch: die vier Knoten existieren, Pins verbinden)
wb, g, by = load(WIN, "FensterSchliessen")
_, n0 = bt_dsl.compile_errors(wb.get_name())
entry = [n for n, (k, i) in by.items() if "FunctionEntry" in n][0]
at = lambda typ, x: [n for n, (k, i) in by.items() if str(i.type_id) == typ and int(i.position.x) == x]
iv = at("Utilities|IsValid", 100)
akt = [n for n, (k, i) in by.items() if str(i.type_id).endswith("FigurAktualisieren") and int(i.position.x) == 400]
assert len(iv) == 1 and len(akt) == 1, (iv, akt)
iv, akt = by[iv[0]][0], by[akt[0]][0]
first = "K2Node_IfThenElse_3"
assert not ziel(by[entry][0]), ziel(by[entry][0])
BT.connect_pins(pin(by[entry][0], "then", True), pin(iv, "exec"))
BT.connect_pins(pin(iv, "Is Valid", True), pin(akt, "execute"))
BT.connect_pins(pin(akt, "then", True), pin(by[first][0], "execute"))
BT.connect_pins(pin(iv, "Is Not Valid", True), pin(by[first][0], "execute"))
BT.compile_blueprint(wb, True)
fehler, _ = bt_dsl.compile_errors(wb.get_name(), n0)
d = str(BT.read_graph_dsl(g))
print(TAG, "A15 FensterSchliessen:", d.replace(chr(10), " | ")[:2500], "Fehler", fehler, wb.get_editor_property("status"))
dump(refresh(g), f"{QA}/ed29_n_WIN_FensterSchliessen_neu.txt")
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler Fenster – NICHT speichern")
