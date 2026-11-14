# ed65 Befund 14: Continue in eine Welt mit Zugang != "Nobody" geht ueber das Lager (WBP_AshCoop.HmSitzungStart), wie Enter aus Worlds.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
S = "/Game/Ash/UI/Menus/WBP_AshMainMenu"
bp = unreal.load_asset(S)
BT.compile_blueprint(bp)
CODE = '''(fn LagerOeffnen ()
  (bind _name (Variables|Default|GetStandName))
  (bind _stand (Class|BFLAshSicher|KopfStand self _name))
  (bind _daten (Variables|Default|GetStandDaten))
  (bind (_sn _lp _ct _lv) (Utilities|Struct|BreakSSaveSelectorData _daten))
  (bind _sd (Utilities|Casting|CastToSAV_ServerData _stand)
    (:then
      (bind _wd (Class|SAVServerData|GetAshWerDarf _sd))
      (bind _rs (Class|SAVServerData|GetAshReiseStufe _sd))
      (if (> _wd 0)
        (bind _coop (UserInterface|CreateWidget "/Game/Ash/UI/Menus/WBP_AshCoop.WBP_AshCoop_C" (Widget|GetOwningPlayer)))
        (Class|WBPAshCoop|HmSitzungStart _coop (Utilities|String|ToString(Name) _sn) _rs _wd)
        (return true)
        (else
          (return false))))
    (:CastFailed
      (return false))))'''
schreibe(bp, "LagerOeffnen", CODE, params=(("Geoeffnet", "bool", "out"),), muss=("HmSitzungStart", "GetAshWerDarf", "KopfStand"))
BT.compile_blueprint(bp)
g = bt_dsl.graphs(bp)["Weiterspielen"]
alle = BT.find_nodes(g, "")
inf = {k.get_name(): (k, i) for k, i in zip(alle, BT.get_node_infos(alle))}
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
m1 = inf["K2Node_Message_1"][1]; vs = inf["K2Node_VariableSet_0"][1]
assert "SetServerSaveName" in str(m1.type_id) and "SetHostCountdownTime" in str(vs.type_id)
then = pin(m1, "then", True); ziele = list(then.connected_pins); assert len(ziele) == 1
pos = m1.position
call = BT.get_node_infos([BT.create_node(g, "CallFunction|LagerOeffnen", unreal.IntPoint(int(pos.x) + 300, int(pos.y) + 200))])[0]
br = BT.get_node_infos([BT.create_node(g, "Utilities|FlowControl|Branch", unreal.IntPoint(int(pos.x) + 600, int(pos.y) + 200))])[0]
BT.break_pins(then.pin_id, ziele[0])
BT.connect_pins(then.pin_id, pin(call, "execute", False).pin_id)
BT.connect_pins(pin(call, "then", True).pin_id, pin(br, "execute", False).pin_id)
BT.connect_pins(pin(br, "else", True).pin_id, ziele[0])
BT.connect_pins(pin(call, "Geoeffnet", True).pin_id, pin(br, "Condition", False).pin_id)
BT.compile_blueprint(bp)
print(str(BT.read_graph_dsl(g)))
