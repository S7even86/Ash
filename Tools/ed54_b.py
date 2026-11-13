# ED54 Punkt 1b: WBP_AshCoop - Sitzungs-Eigenschaft AshVerborgen bei Wer==3 (LagerAuf) und Filter in Suchen. Play darf nicht laufen.
import sys
import unreal
sys.argv = [sys.argv[0], "-"]
exec(open("G:/Game/Tools/hm_menue.py", encoding="utf-8").read())
exec(open("G:/Game/Tools/ed52_lib.py", encoding="utf-8").read())
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
TAG = "ED54-B"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
P_COOPW = "/Game/Ash/UI/Menus/WBP_AshCoop"
b = unreal.load_asset(P_COOPW)
sess = unreal.find_object(None, "/Script/OnlineSubsystemUtils.BlueprintSessionResult")
assert sess is not None
F_VERB = """(fn HmVerborgen (Sitzung)
  ; Sitzung mit AshVerborgen = "1" (Sichtbarkeit Code) taucht in der Suche nicht auf, nur ueber den Code
  (bind (es) (Online|AdvancedSessions|SessionInfo|GetExtraSettings Sitzung))
  (Online|AdvancedSessions|SessionInfo|GetSessionPropertyString es "AshVerborgen"
    (:Found
      (return (Utilities|String|EqualExactly(String) _settingvalue "1")))
    (:NotFound
      (return false))
    (:WrongType
      (return false))))"""
F_SET = """(fn HmVerborgenSetzen ()
  ; Wer darf beitreten = Code (Wert 3): Sitzung als verborgen markieren (AshCode bleibt)
  (if (== (Variables|Default|GetHmWer) 3)
    (Utilities|Array|Add (Variables|Default|GetExtra) (Online|AdvancedSessions|SessionInfo|Literals|MakeLiteralSessionPropertyString "AshVerborgen" "1"))))"""
bt_dsl.ensure_fn(b, "HmVerborgen", [("Sitzung", sess), ("Verborgen", "bool", "out")])
bt_dsl.ensure_fn(b, "HmVerborgenSetzen", [])
BT.compile_blueprint(b, True)
bt_dsl.write_fn(b, "HmVerborgen", [("Sitzung", sess), ("Verborgen", "bool", "out")], F_VERB, muss=("AshVerborgen", "EqualExactly"))
bt_dsl.write_fn(b, "HmVerborgenSetzen", [], F_SET, muss=("AshVerborgen", "GetHmWer"))
print(TAG, "Funktionen", kompilieren(P_COOPW))
gs = bt_dsl.graphs(b)

# 1) LagerAuf: Aufruf direkt vor SitzungAendern
la = gs["LagerAuf"]
if e52_knoten(la, "|HmVerborgenSetzen"):
    print(TAG, "LagerAuf schon")
else:
    sa = [x for x in e52_knoten(la, "|SitzungAendern") if "AddEvent" not in str(x[1].type_id)]
    assert len(sa) == 1, sa
    n, i = sa[0]
    ein = next(p for p in i.input_pins if str(p.name) == "execute")
    quellen = list(ein.connected_pins)
    nk = BT.get_node_infos([BT.create_node(la, "CallFunction|HmVerborgenSetzen", unreal.IntPoint(0, 5000))])[0]
    for q in quellen:
        BT.break_pins(ein.pin_id, q)
        BT.connect_pins(q, next(p for p in nk.input_pins if str(p.name) == "execute").pin_id)
    BT.connect_pins(next(p for p in nk.output_pins if str(p.name) == "then").pin_id, ein.pin_id)
    print(TAG, "LagerAuf: Aufruf eingehaengt, Quellen", len(quellen))

# 2) Suchen (EventGraph): Branch am Anfang des Schleifenkoerpers der ersten Schleife (offene Welten)
eg = gs["EventGraph"]
ev = [x for x in e52_knoten(eg, "AddEvent|Custom|Suchen")]
cw = [(n, i) for n, i in e52_knoten(eg, "UserInterface|CreateWidget") if n.get_name() == "K2Node_CreateWidget_5"]
assert len(cw) == 1
if [x for x in e52_knoten(eg, "|HmVerborgen")]:
    print(TAG, "Suchen schon")
else:
    cn, ci = cw[0]
    cex = next(p for p in ci.input_pins if str(p.name) == "execute")
    quellen = list(cex.connected_pins)
    assert len(quellen) == 1, quellen
    loop = [x for x in e52_knoten(eg, "Utilities|Array|ForEachLoop") if x[0].get_name() == "K2Node_MacroInstance_11"][0]
    lbody = next(p for p in loop[1].output_pins if str(p.name) == "LoopBody")
    elem = next(p for p in loop[1].output_pins if str(p.name) == "Array Element")
    assert [str(c).split("(0x")[0] for c in lbody.connected_pins] == [str(cex.pin_id).split("(0x")[0]] or len(lbody.connected_pins) == 1
    br = BT.get_node_infos([BT.create_node(eg, "Utilities|FlowControl|Branch", unreal.IntPoint(2300, 400))])[0]
    hv = BT.get_node_infos([BT.create_node(eg, "CallFunction|HmVerborgen", unreal.IntPoint(2100, 560))])[0]
    BT.break_pins(lbody.pin_id, quellen[0])
    BT.connect_pins(lbody.pin_id, next(p for p in br.input_pins if str(p.name) == "execute").pin_id)
    BT.connect_pins(next(p for p in br.output_pins if str(p.name) == "else").pin_id, cex.pin_id)
    BT.connect_pins(elem.pin_id, next(p for p in hv.input_pins if str(p.name) == "Sitzung").pin_id)
    BT.connect_pins(next(p for p in hv.output_pins if str(p.name) == "Verborgen").pin_id, next(p for p in br.input_pins if str(p.name) == "Condition").pin_id)
    print(TAG, "Suchen: Branch + HmVerborgen im Schleifenkoerper")
BT.compile_blueprint(b, True)
meine.append(P_COOPW)
print(TAG, kompilieren(P_COOPW))
print(TAG, "Fehler im Log:", bt_dsl.compile_errors("WBP_AshCoop")[0][-5:])
