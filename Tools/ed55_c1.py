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
PRM = [("Basis", S, "in", "ARRAY"), ("WerDarf", "int"), ("Ergebnis", S, "out", "ARRAY")]
F = """(fn AshSitzungExtras (Basis WerDarf)
  (if (== WerDarf 3)
    (bind texte (Class|SAVOptions|GetAshTexte (Class|BPIGameInstance|BPIGameInstanceGetLocalSaveObject(Message) (Game|GetGameInstance))))
    (bind (code gef) (Utilities|Map|Find texte "coop_code"))
    (bind a1 (Online|AdvancedSessions|SessionInfo|AddOrModifyExtraSettings Basis (Utilities|Array|MakeArray (Online|AdvancedSessions|SessionInfo|Literals|MakeLiteralSessionPropertyString "AshVerborgen" "1"))))
    (bind a2 (Online|AdvancedSessions|SessionInfo|AddOrModifyExtraSettings a1 (Utilities|Array|MakeArray (Online|AdvancedSessions|SessionInfo|Literals|MakeLiteralSessionPropertyString "AshCode" code))))
    (Development|PrintString (Utilities|String|Append "[AshSitzung] Eigenschaften " (Utilities|String|ToString(Integer) (Utilities|Array|Length a2))) false)
    (return a2)
    (else
      (Development|PrintString (Utilities|String|Append "[AshSitzung] Eigenschaften " (Utilities|String|ToString(Integer) (Utilities|Array|Length Basis))) false)
      (return Basis))))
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
alt = [(n, i) for n, i in zip(ns, infs) if str(i.type_id) == "CallFunction|AshSitzungExtras"]
if any(len(list(p.connected_pins)) for n, i in alt for p in i.input_pins):
    print("ED55-C1 schon verdrahtet"); raise SystemExit
for n, i in alt: BT.delete_node(n)
extra = cin["ExtraSettings"]; quellen = list(extra.connected_pins); assert len(quellen) == 1, quellen
adv = cin["bShouldAdvertise"]; gleich = list(adv.connected_pins); assert len(gleich) == 1, gleich
nm = [k for k in __import__("re").findall(r"K2Node_[A-Za-z]+_\d+", str(gleich[0]))][-1]
eqn, eqi = byname[nm]; print("ED55-C1 Advertise-Knoten", nm, eqi.type_id)
eqin = {str(p.name): p for p in eqi.input_pins}
print("ED55-C1 eq pins", [(str(p.name), str(getattr(p, 'value', ''))) for p in eqi.input_pins])
srcA = list(eqin["A"].connected_pins) if "A" in eqin else []
assert len(srcA) == 1, "werdarf-Quelle"
# 1) Aufruf in die Exec-Kette vor CreateAdvancedSession
call = BT.get_node_infos([BT.create_node(eg, "CallFunction|AshSitzungExtras", unreal.IntPoint(0, 0))])[0]
cp = {str(p.name): p for p in call.input_pins}; co = {str(p.name): p for p in call.output_pins}
exe = cin["execute"]; vor = list(exe.connected_pins); assert len(vor) >= 1, vor
for v_ in vor:
    BT.break_pins(v_, exe.pin_id)
    BT.connect_pins(v_, cp["execute"].pin_id)
BT.connect_pins(co["then"].pin_id, exe.pin_id)
BT.break_pins(quellen[0], extra.pin_id)
BT.connect_pins(quellen[0], cp["Basis"].pin_id)
BT.connect_pins(srcA[0], cp["WerDarf"].pin_id)
BT.connect_pins(co["Ergebnis"].pin_id, extra.pin_id)
# 2) bShouldAdvertise = WerDarf >= 2 (Everyone und Code)
ge = BT.get_node_infos([BT.create_node(eg, "Math|Integer|integer>=integer", unreal.IntPoint(0, 200))])[0]
gp = {str(p.name): p for p in ge.input_pins}; print("ED55-C1 ge pins", list(gp))
a_name, b_name = [k for k in gp][:2]
BT.connect_pins(srcA[0], gp[a_name].pin_id); BT.set_pin_value(gp[b_name].pin_id, "2")
BT.break_pins(gleich[0], adv.pin_id)
BT.connect_pins(next(iter(ge.output_pins)).pin_id, adv.pin_id)
if not any(list(p.connected_pins) for p in eqi.output_pins):
    BT.delete_node(eqn); print("ED55-C1 alter ==2-Knoten entfernt")
BT.compile_blueprint(b, True)
print("ED55-C1 Fehler", bt_dsl.compile_errors(b.get_name())[0][-3:])
open("H:/ASH/Saved/qa/hm/ed55_lc_neu.txt", "w", encoding="utf-8").write(str(BT.read_graph_dsl(eg)))
print("ED55-C1 fertig, nicht gespeichert")
