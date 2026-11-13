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
bt_dsl.ensure_fn(b, "AshSitzungExtras", PRM); BT.compile_blueprint(b, True)
print(bt_dsl.write_fn(b, "AshSitzungExtras", PRM, F, muss=("AshCode", "AshVerborgen", "coop_code"))[:300])
eg = bt_dsl.graphs(b)["EventGraph"]
ns = BT.find_nodes(eg, ""); infs = BT.get_node_infos(ns); byname = {n.get_name(): (n, i) for n, i in zip(ns, infs)}
if any("AshSitzungExtras" in str(i.type_id) and "FunctionEntry" not in n.get_name() for n, i in zip(ns, infs) if "AddEvent" not in str(i.type_id) and not str(i.type_id).startswith("|")) and False:
    pass
cas = [(n, i) for n, i in zip(ns, infs) if str(i.type_id).endswith("CreateAdvancedSession")]
assert len(cas) == 1, len(cas)
cn, ci = cas[0]; cin = {str(p.name): p for p in ci.input_pins}
print("ED55-C1 Pins", [str(p.name) for p in ci.input_pins])
eg = bt_dsl.graphs(b)["EventGraph"]
ns = BT.find_nodes(eg, ""); infs = BT.get_node_infos(ns); byname = {n.get_name(): (n, i) for n, i in zip(ns, infs)}
cn, ci = [(n, i) for n, i in zip(ns, infs) if str(i.type_id).endswith("CreateAdvancedSession")][0]
cin = {str(p.name): p for p in ci.input_pins}
call = [(n, i) for n, i in zip(ns, infs) if str(i.type_id) == "CallFunction|AshSitzungExtras"]
assert len(call) == 1, len(call)
callo = {str(p.name): p for p in call[0][1].output_pins}; print("ED55-C1 Aufruf-Ausgaenge", list(callo))
adv = cin["bShouldAdvertise"]; gleich = list(adv.connected_pins)
for g_ in gleich: BT.break_pins(g_, adv.pin_id)
BT.connect_pins(callo["Anzeigen"].pin_id, adv.pin_id)
for g_ in gleich:
    nm = __import__("re").findall(r"K2Node_[A-Za-z]+_\d+", str(g_))[-1]
    if nm in byname and "Equal" in str(byname[nm][1].type_id) and byname[nm][1].input_pins and not any(list(p.connected_pins) for p in byname[nm][1].output_pins if str(p.name) != ""): pass
BT.compile_blueprint(b, True)
ns = BT.find_nodes(eg, ""); infs = BT.get_node_infos(ns)
for n, i in zip(ns, infs):                      # alter ==2-Knoten ohne Verbraucher entfernen
    if str(i.type_id) == "Math|Integer|Equal(Integer)" and not any(list(p.connected_pins) for p in i.output_pins) and any(str(getattr(p, "value", "")) == "2" for p in i.input_pins):
        BT.delete_node(n); print("ED55-C1 alter ==2-Knoten entfernt", n.get_name())
BT.compile_blueprint(b, True)
print("ED55-C1 Fehler", bt_dsl.compile_errors(b.get_name())[0][-3:])
open("H:/ASH/Saved/qa/hm/ed55_lc_neu.txt", "w", encoding="utf-8").write(str(BT.read_graph_dsl(eg)))
print("ED55-C1 fertig, nicht gespeichert")
