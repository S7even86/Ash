# ed63 Punkt 5: vor LoadGameFromSlot prueft DoesSaveGameExist; fehlt die Datei, geht es auf den bisherigen Fehlerweg (kein Lesefehler im Log, gleiches Ergebnis).
# ARGS = (Asset, Graph, Eingangsknoten, Quelle Slot (Knoten, Pin), erster Lade-Knoten, Ziel bei fehlender Datei)
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import ed29_lib as L
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
asset, graph, ent_n, (src_n, src_p), first_n, fail_n = ARGS
bp, g, by = L.load(asset, graph)
ent, src, first, fail = by[ent_n][0], by[src_n][0], by[first_n][0], by[fail_n][0]
x, y = by[first_n][1].position.x, by[first_n][1].position.y
ex = L.neu(g, "SaveGame|DoesSaveGameExist", x - 560, y - 300)
br = L.neu(g, "Utilities|FlowControl|Branch", x - 280, y - 300)
try:
    BT.break_pins(L.pin(ent,"then",True), L.pin(first,"execute"))
    BT.connect_pins(L.pin(ent,"then",True), L.pin(ex,"execute"))
    BT.connect_pins(L.pin(src,src_p,True), L.pin(ex,"SlotName"))
    BT.connect_pins(L.pin(ex,"then",True), L.pin(br,"execute"))
    BT.connect_pins(L.pin(ex,"ReturnValue",True), L.pin(br,"Condition"))
    BT.connect_pins(L.pin(br,"then",True), L.pin(first,"execute"))
    BT.connect_pins(L.pin(br,"else",True), L.pin(fail,"execute"))
except Exception:
    print("FEHLER Knoten", ex.get_name(), br.get_name()); raise
_, n0 = L.bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
f,_ = L.bt_dsl.compile_errors(bp.get_name(), n0)
print(graph, "KOMPILIERFEHLER", f)
