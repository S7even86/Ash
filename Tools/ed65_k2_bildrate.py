# ed65 Befund 20: Bildrate-Grenze wirkte nicht (t.MaxFPS blieb 120, GameUserSettings FrameRateLimit 60 wurde beim Start nie angewendet,
# und Apply im Editor-Binary wird als "lower priority" verworfen). Fix: Start (BPC_AshEinstellungen.BildrateE) und Apply (Row.BildrateJetzt) setzen t.MaxFPS ausdruecklich.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
def pin(i, name, out):
    return next(p for p in (i.output_pins if out else i.input_pins) if str(p.name) == name)
# 2) Apply (Zeile)
S = "/Game/Ash/UI/Menus/WBP_AshSettingRow"
bp2 = unreal.load_asset(S)
BT.compile_blueprint(bp2)
CODE2 = '''(fn BildrateJetzt (Key I Wert)
  (if (Utilities|String|EqualExactly(String) Key "bildrate")
    (Development|ExecuteConsoleCommand (Utilities|String|Append "t.MaxFPS " (select (== I 4) "0" Wert)) (Game|GetPlayerController 0))))'''
pass  # Funktion steht schon
g2 = bt_dsl.graphs(bp2)["SonderSchreiben"]
alle = BT.find_nodes(g2, ""); infos = BT.get_node_infos(alle)
entry = next(i for k, i in zip(alle, infos) if "FunctionEntry" in k.get_name())
then = pin(entry, "then", True); ziele = list(then.connected_pins); assert len(ziele) == 1
call = BT.get_node_infos([BT.create_node(g2, "CallFunction|BildrateJetzt", unreal.IntPoint(int(entry.position.x) + 250, int(entry.position.y)))])[0]
BT.break_pins(then.pin_id, ziele[0])
BT.connect_pins(then.pin_id, pin(call, "execute", False).pin_id)
BT.connect_pins(pin(call, "then", True).pin_id, ziele[0])
for en, cn in (("Key", "Key"), ("i", "I"), ("Wert", "Wert")):
    BT.connect_pins(pin(entry, en, True).pin_id, pin(call, cn, False).pin_id)
BT.compile_blueprint(bp2)
print(str(BT.read_graph_dsl(g2))[:400])
