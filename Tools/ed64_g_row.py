# ed64 Befund 18: lange Weltnamen in der Liste mit "…" kuerzen (Anzeige, Daten bleiben).
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bp = unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshSaveRow")
BT.compile_blueprint(bp)
print("VOR", zaehle(bp)["SetzenRec"])
code = open("G:/Game/Tools/ed64_g_row_code.txt", encoding="utf-8").read()
schreibe(bp, "SetzenRec", code, muss=("hm.w.line2", "hm.mark.code", "…"))
BT.compile_blueprint(bp)
