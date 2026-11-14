# ed74 2: Neue-Welt-Fenster (WBP_AshNewWorld) schlaegt einen Namen vor, der der Sprache folgt (hm.nw.default: "New World {0}" / "Neue Welt {0}").
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P = "/Game/Ash/UI/Menus/WBP_AshNewWorld"
bp = unreal.load_asset(P)
CODE = '''(fn HmStdName ()
  (bind _saves (|BPI_GameInstance_GetSaves (Game|GetGameInstance)))
  (bind _e (Class|BFLAshMenuDaten|Fmt "hm.nw.default" (Utilities|String|ToString(Integer) (+ (Utilities|Map|Length _saves) 1))))
  (Widget|SetText(TextBox) (Variables|WBP_AshNewWorld|GetEingabe) _e))'''
print(schreibe(bp, "HmStdName", CODE, muss=("hm.nw.default",)))
g = bt_dsl.graphs(bp)["EventGraph"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
if any("HmStdName" in str(i.type_id) for i in infos): raise RuntimeError("schon eingehaengt")
d, dsl = bt_dsl.hook_after(g, "SetAuswahl", "CallFunction|HmStdName", pos=(1400, 400))
BT.compile_blueprint(bp)
fehler, _ = bt_dsl.compile_errors(bp.get_name(), 0); print("Fehler", fehler[-3:])
print(dsl[dsl.find("EventConstruct"):][:1200])
print(unreal.EditorAssetLibrary.save_asset(P, only_if_is_dirty=False))
