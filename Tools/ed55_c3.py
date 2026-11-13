# ED55 Punkt 1: BP_LobbyController - Code-Welt (Wert 3) wird wie Everyone beworben, AshVerborgen=1 und AshCode in die Sitzung. Play darf nicht laufen. Speichert NICHT.
import sys, unreal
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play laeuft")
b = unreal.load_asset("/Game/Ash/Core/BP_LobbyController")
S = unreal.find_object(None, "/Script/AdvancedSessions.SessionPropertyKeyPair")
assert S is not None, "SessionPropertyKeyPair"
PRM = [("Basis", S, "in", "ARRAY"), ("WerDarf", "int"), ("Ergebnis", S, "out", "ARRAY"), ("Anzeigen", "bool", "out")]
F = """(fn AshSitzungExtras (Basis WerDarf)
  (if (== WerDarf 3)
    (bind texte (Class|SAVOptions|GetAshTexte (Class|BPIGameInstance|BPIGameInstanceGetLocalSaveObject(Message) (Game|GetGameInstance))))
    (bind (code gef) (Utilities|Map|Find texte "coop_code"))
    (bind a1 (Online|AdvancedSessions|SessionInfo|AddOrModifyExtraSettings Basis (Utilities|Array|MakeArray (Online|AdvancedSessions|SessionInfo|Literals|MakeLiteralSessionPropertyString "AshVerborgen" "1"))))
    (bind a2 (Online|AdvancedSessions|SessionInfo|AddOrModifyExtraSettings a1 (Utilities|Array|MakeArray (Online|AdvancedSessions|SessionInfo|Literals|MakeLiteralSessionPropertyString "AshCode" code))))
    (Development|PrintString (Utilities|String|Append "[AshSitzung] Eigenschaften " (Utilities|String|ToString(Integer) (Utilities|Array|Length a2))) false)
    (return a2 (>= WerDarf 2))
    (else
      (Development|PrintString (Utilities|String|Append "[AshSitzung] Eigenschaften " (Utilities|String|ToString(Integer) (Utilities|Array|Length Basis))) false)
      (return Basis (>= WerDarf 2)))))
"""
eg0 = bt_dsl.graphs(b)["EventGraph"]
ns = BT.find_nodes(eg0, ""); infs = BT.get_node_infos(ns)
alt = [(n, i) for n, i in zip(ns, infs) if str(i.type_id).endswith("|AshSitzungExtras") and "FunctionEntry" not in n.get_name()]
assert len(alt) >= 1, len(alt)
ein, aus = {}, {}
for an, ai in alt:
    for p in ai.input_pins: ein.setdefault(str(p.name), []).extend(list(p.connected_pins))
    for p in ai.output_pins: aus.setdefault(str(p.name), []).extend(list(p.connected_pins))
print("ED55-C3 alt:", {k: len(v) for k, v in ein.items()}, {k: len(v) for k, v in aus.items()})
for an, ai in alt: BT.delete_node(an)
bt_dsl.ensure_fn(b, "AshSitzungExtras", PRM); BT.compile_blueprint(b, True)
print(bt_dsl.write_fn(b, "AshSitzungExtras", PRM, F, muss=("AshCode", "AshVerborgen", "coop_code"))[:120])
eg = bt_dsl.graphs(b)["EventGraph"]
neu = BT.get_node_infos([BT.create_node(eg, "CallFunction|AshSitzungExtras", unreal.IntPoint(0, 0))])[0]
ni = {str(p.name): p for p in neu.input_pins}; no = {str(p.name): p for p in neu.output_pins}
for k, v in ein.items():
    for c in v: BT.connect_pins(c, ni[k].pin_id)
for k, v in aus.items():
    for c in v: BT.connect_pins(no[k].pin_id, c)
ns = BT.find_nodes(eg, ""); infs = BT.get_node_infos(ns)
cn, ci = [(n, i) for n, i in zip(ns, infs) if str(i.type_id).endswith("CreateAdvancedSession")][0]
adv = {str(p.name): p for p in ci.input_pins}["bShouldAdvertise"]
for g_ in list(adv.connected_pins): BT.break_pins(g_, adv.pin_id)
BT.connect_pins(no["Anzeigen"].pin_id, adv.pin_id)
for n, i in zip(ns, infs):
    if str(i.type_id) == "Math|Integer|Equal(Integer)" and not any(list(p.connected_pins) for p in i.output_pins) and any(str(getattr(p, "value", "")) == "2" for p in i.input_pins):
        BT.delete_node(n); print("ED55-C3 alter ==2-Knoten entfernt", n.get_name())
BT.compile_blueprint(b, True)
print("ED55-C3 Fehler", bt_dsl.compile_errors(b.get_name())[0][-3:])
open("H:/ASH/Saved/qa/hm/ed55_lc_neu.txt", "w", encoding="utf-8").write(str(BT.read_graph_dsl(eg)))
print("ED55-C3 fertig, nicht gespeichert")
