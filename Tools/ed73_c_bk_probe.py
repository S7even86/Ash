exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshBackups"
bp = unreal.load_asset(P)
t = open("H:/ASH/Saved/qa/ui73/bk_hmdetail.txt", encoding="utf-8").read().replace("fn HmDetail ()", "fn HmDetailNeu ()")
d = schreibe(bp, "HmDetailNeu", t, params=(), muss=("MakeSlateColor", "hm.b.lost_after", "GetKnopfRestoreText"))
print(len(d.split("\n")))
print(d[:600])
