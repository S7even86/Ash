exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshSettings"
w_(P, "KnopfZurueckInhalt").slot.set_editor_property("padding", unreal.Margin(11, 7, 11, 7))
w_(P, "KnopfUebernehmenInhalt").slot.set_editor_property("padding", unreal.Margin(11, 6, 11, 7))
bp = unreal.load_asset(P); BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
# HUD: Aufgabenblock tiefer (Aufgabenzeile lag unter den Werten von Hunger/Durst)
Q = "/Game/Ash/UI/Mission/W_InGameQuestPanel"
sb = w_(Q, "SizeBox_0")
pad = sb.slot.get_editor_property("padding"); print("vorher", pad)
sb.slot.set_editor_property("padding", unreal.Margin(pad.left, 190.0, pad.right, pad.bottom))
bq = unreal.load_asset(Q); BT.compile_blueprint(bq)
print("nachher", sb.slot.get_editor_property("padding"))
