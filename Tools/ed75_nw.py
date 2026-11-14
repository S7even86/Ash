# ed75 2: Vorschlagsname im Neue-Welt-Fenster = kleinste freie Zahl. Schleife 1..98: Text "Neue Welt i" setzen, HmPruefen (Spielstaende + Welten-Liste), bei Fehler "D" (doppelt) weiter, sonst Abbruch.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshNewWorld"
bp = unreal.load_asset(P)
print("vorher dirty:", P in [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])
if "HmStdNameN" in bt_dsl.graphs(bp):
    BT.remove_function_graph(bp, "HmStdNameN")
CODE = '''(fn HmStdName ()
  (for _i (range 1 99)
    (bind _e (Class|BFLAshMenuDaten|Fmt "hm.nw.default" (Utilities|String|ToString(Integer) _i)))
    (Widget|SetText(TextBox) (Variables|WBP_AshNewWorld|GetEingabe) _e)
    (CallFunction|HmPruefen)
    (if (not (Utilities|String|EqualExactly(String) (Variables|Default|GetFehler) "D"))
      (break))))'''
print(schreibe(bp, "HmStdName", CODE, muss=("hm.nw.default", "HmPruefen", "ForLoopwithBreak")))
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
print(list(bt_dsl.graphs(bp).keys())[-4:])
print(unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
