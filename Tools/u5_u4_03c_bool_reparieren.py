# U5 u4.3c (10.11. 01:15): Nach dem Aufräumen fehlt am AshHeadForOwner-Aufruf in Update Customization der Bool-Eingang (der gute Getter wurde
# mitgelöscht, weil die Knotennamen in connected_pins einen Adress-Anhang tragen). Hier: Getter „Get First Person View“ neu, self vom vorhandenen
# GetBP_PlayerComponent-Getter, Ausgang an FirstPerson; dann kompilieren (0 Fehler) und speichern.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_03c_bool_reparieren.py" --project Ash --timeout 120
import re
import sys
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)

TAG = "ASH-U4-03c"
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
uc = bt_dsl.graphs(bp)["Update Customization"]
alle = BT.find_nodes(uc, "")
infos = BT.get_node_infos(alle)
name_von = lambda c: (re.search(r"(K2Node_\w+?_\d+)", str(c.node)) or [None, None])[1]
rufe = [(k, i) for k, i in zip(alle, infos) if "AshHeadForOwner" in str(getattr(i, "type_id", ""))]
if len(rufe) != 1:
    raise RuntimeError(f"{TAG}: {len(rufe)} AshHeadForOwner-Aufrufe in Update Customization")
k, info = rufe[0]
bool_pin = next(p for p in info.input_pins if str(p.name) == "FirstPerson")
# UMPS-eigener Getter (self ← VariableGet_48 GetBP_PlayerComponent, Ausgang → NOT-Knoten CF_13.A) wurde beim Aufräumen fälschlich gelöscht →
# einen Getter neu anlegen, der UMPS (NOT A) und unseren Aufruf (FirstPerson) speist
knoten = {kk.get_name(): (kk, i) for kk, i in zip(alle, infos)}
nicht = next((i for kk, i in zip(alle, infos) if str(getattr(i, "type_id", "")) == "Math|Boolean|NOTBoolean" and not list(next(p for p in i.input_pins if str(p.name) == "A").connected_pins)), None)
komp = knoten.get("K2Node_VariableGet_48", (None, None))[1] or next((i for kk, i in zip(alle, infos) if str(getattr(i, "type_id", "")).endswith("GetBP_PlayerComponent")), None)
if komp is None:
    raise RuntimeError(f"{TAG}: kein GetBP_PlayerComponent-Getter im Graphen")
getter = BT.get_node_infos([BT.create_node(uc, "Class|BPCPlayerComponent|GetFirstPersonView", unreal.IntPoint(1900, 1100))])[0]
BT.connect_pins(next(p for p in komp.output_pins if str(p.name) != "self").pin_id, next(p for p in getter.input_pins if str(p.name) in ("self", "Target")).pin_id)
aus = next(p for p in getter.output_pins if str(p.name) != "self")
if nicht is not None:
    BT.connect_pins(aus.pin_id, next(p for p in nicht.input_pins if str(p.name) == "A").pin_id)
    print(f"{TAG} UMPS-Getter wiederhergestellt: Get First Person View → NOT (A)")
else:
    print(f"{TAG} Hinweis: kein NOT-Knoten mit freiem A gefunden (UMPS-Getter noch vorhanden?)")
if not list(bool_pin.connected_pins):
    BT.connect_pins(aus.pin_id, bool_pin.pin_id)
    print(f"{TAG} Bool am AshHeadForOwner-Aufruf verbunden")
# Sauberkeit: alle GetFirstPersonView-Getter im Graphen mit Ziel
alle = BT.find_nodes(uc, "")
for kk, i in zip(alle, BT.get_node_infos(alle)):
    if "GetFirstPersonView" in str(getattr(i, "type_id", "")):
        aus = next(p for p in i.output_pins if str(p.name) != "self")
        print(f"{TAG} Getter {kk.get_name()} → {[name_von(c) for c in aus.connected_pins]} | self ← {[name_von(c) for c in next(p for p in i.input_pins if str(p.name) == 'self').connected_pins]}")
_, n0 = bt_dsl.compile_errors(bp.get_name())
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), n0)
if fehler:
    raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} – NICHT gespeichert")
unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False)
print(f"{TAG} gespeichert; schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
