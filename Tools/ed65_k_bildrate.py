# ed65 Befund 20: Bildrate-Grenze wirkte nicht (t.MaxFPS blieb 120, GameUserSettings FrameRateLimit 60 wurde beim Start nie angewendet,
# und Apply im Editor-Binary wird als "lower priority" verworfen). Fix: Start (BPC_AshEinstellungen.BildrateE) und Apply (Row.BildrateJetzt) setzen t.MaxFPS ausdruecklich.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
# 1) Start
B = "/Game/Ash/Core/Components/BPC_AshEinstellungen"
bp = unreal.load_asset(B)
BT.compile_blueprint(bp)
CODE = '''(fn BildrateE ()
  (bind _gus (Settings|GetGameUserSettings))
  (bind _fl (Settings|GetFrameRateLimit _gus))
  (if (> _fl 0.0)
    (Development|ExecuteConsoleCommand (Utilities|String|Append "t.MaxFPS " (Utilities|String|ToString(Float) _fl)) (Game|GetPlayerController 0))))'''
schreibe(bp, "BildrateE", CODE, muss=("t.MaxFPS", "GetFrameRateLimit"))
BT.compile_blueprint(bp)
g = bt_dsl.graphs(bp)["AnwendenE"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
ton = [(k, i) for k, i in zip(alle, infos) if str(getattr(i, "type_id", "")) == "|TonAlleE"]
assert len(ton) == 1, len(ton)
ti = ton[0][1]
then = pin(ti, "then", True)
assert not list(then.connected_pins)
call = BT.get_node_infos([BT.create_node(g, "CallFunction|BildrateE", unreal.IntPoint(int(ti.position.x) + 300, int(ti.position.y)))])[0]
BT.connect_pins(then.pin_id, pin(call, "execute", False).pin_id)
BT.compile_blueprint(bp)
print(str(BT.read_graph_dsl(g)))
# 2) Apply (Zeile)
S = "/Game/Ash/UI/Menus/WBP_AshSettingRow"
bp2 = unreal.load_asset(S)
BT.compile_blueprint(bp2)
CODE2 = '''(fn BildrateJetzt (Key I Wert)
  (if (Utilities|String|EqualExactly(String) Key "bildrate")
    (Development|ExecuteConsoleCommand (Utilities|String|Append "t.MaxFPS " (select (== I 4) "0" Wert)) (Game|GetPlayerController 0))))'''
schreibe(bp2, "BildrateJetzt", CODE2, params=(("Key", "string", "in"), ("I", "int", "in"), ("Wert", "string", "in")), muss=("t.MaxFPS",))
BT.compile_blueprint(bp2)
g2 = bt_dsl.graphs(bp2)["SonderSchreiben"]
alle = BT.find_nodes(g2, ""); infos = BT.get_node_infos(alle)
entry = next(i for k, i in zip(alle, infos) if "FunctionEntry" in k.get_name())
then = pin(entry, "then", True); ziele = list(then.connected_pins); assert len(ziele) == 1
call = BT.get_node_infos([BT.create_node(g2, "CallFunction|BildrateJetzt", unreal.IntPoint(int(entry.position.x) + 250, int(entry.position.y)))])[0]
BT.break_pins(then.pin_id, ziele[0])
BT.connect_pins(then.pin_id, pin(call, "execute", False).pin_id)
BT.connect_pins(pin(call, "then", True).pin_id, ziele[0])
for n in ("Key", "I", "Wert"):
    BT.connect_pins(pin(entry, n, True).pin_id, pin(call, n, False).pin_id)
BT.compile_blueprint(bp2)
print(str(BT.read_graph_dsl(g2))[:400])
