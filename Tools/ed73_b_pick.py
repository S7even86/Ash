# ed73 Befund 22/27/32 (WBP_AshCharacterPick): Verwerfen-Frage in Goldrahmen (WBP_AshWindowFrame), Titel "Neuer Charakter" im Modus 1, Fertig ganz rechts.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"; ST = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"
bp = unreal.load_asset(P)
WT = lambda n: f"{bpp(P)}:WidgetTree.{n}"
if w_(P, "FrageRahmen"):
    raise RuntimeError("schon umgebaut")
frage = w_(P, "Frage"); inhalt = w_(P, "FrageInhalt")
# 1) SizeBox um FrageInhalt, dann FrageInhalt vorlaeufig zur Wurzel, Rahmen in die SizeBox
r = reg("WrapWidgets", widgetBlueprint=ref(bpp(P)), widgets=[ref(WT("FrageInhalt"))], wrapperClass=ref("/Script/UMG.SizeBox"))
print("wrap", str(r)[:300])
