# ed72 Auftrag 3: WBP_AshNewWorld: Klick auf den gesperrten Anlegen-Knopf nimmt dem Namensfeld den Tastaturfokus; der Tick gibt ihn nur an das Fenster zurueck.
# Behebung: neue Funktion HmFeldFokus (Fokus aufs Feld, solange die Zeile Weltname gewaehlt ist) hinter dem Fokus-Setzen im Tick.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshNewWorld")
CODE = '''(fn HmFeldFokus ()
  (if (and (== (Variables|Default|GetAuswahl) 0) (== (Variables|Default|GetModus) 0))
    (Widget|SetKeyboardFocus (Variables|WBP_AshNewWorld|GetEingabe))))'''
schreibe(bp, "HmFeldFokus", CODE, params=(), muss=("GetEingabe",))
g = bt_dsl.graphs(bp)["EventGraph"]
k = next(x for x in BT.find_nodes(g, "") if x.get_name() == "K2Node_CallFunction_51")
i = BT.get_node_infos([k])[0]
then = next(p for p in i.output_pins if str(p.name) == "then")
ziele = list(then.connected_pins); assert len(ziele) == 1
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|HmFeldFokus", unreal.IntPoint(3000, 1200))])[0]
exe = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec")); nthen = next(p for p in neu.output_pins if str(p.name) == "then")
BT.break_pins(then.pin_id, ziele[0]); BT.connect_pins(then.pin_id, exe.pin_id); BT.connect_pins(nthen.pin_id, ziele[0])
BT.compile_blueprint(bp)
d = str(BT.read_graph_dsl(g)); i0 = d.find("EventTick"); print(d[i0:i0 + 900])
