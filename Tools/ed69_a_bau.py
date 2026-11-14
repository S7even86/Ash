# ed69: Zeile "UI scale" (Display > Interface), BPC UiGroesseE (Set UserInterfaceSettings ApplicationScale), Aufruf in AnwendenE/WackelnE.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
P_SET = "/Game/Ash/UI/Menus/WBP_AshSettings"; P_B = "/Game/Ash/Core/Components/BPC_AshEinstellungen"
# 1) Zeile in die CDO-Arrays (hinter "Show frame rate", falls noch nicht da)
bs = unreal.load_asset(P_SET); cdo = unreal.get_default_object(bs.generated_class())
feld = ("DTab", "DKey", "DLabel", "DWerte", "DStd", "DText")
d = {n: list(cdo.get_editor_property(n)) for n in feld}
if "ui:groesse" not in d["DKey"]:
    i = d["DKey"].index("u:NewEnumerator9") + 1
    neu = {"DTab": 1, "DKey": "ui:groesse", "DLabel": "UI scale", "DWerte": "|".join("%d %%" % p for p in range(75, 111, 5)), "DStd": 5,
           "DText": "Size of menus, HUD and text. Takes effect after Apply."}
    for n in feld:
        d[n].insert(i, neu[n]); cdo.set_editor_property(n, d[n])
    print("Zeile eingefuegt bei", i)
BT.compile_blueprint(bs)
# 2) BPC
bc = unreal.load_asset(P_B)
bt_dsl.ensure_vars(bc, [("UiLetzte", "float")])
ASHW = "(Class|SAVOptions|GetAshWerte (|BPI_GameInstance_GetLocalSaveObject (Game|GetGameInstance)))"
CODE = f'''(fn UiGroesseE ()
  (bind (v f) (Utilities|Map|Find {ASHW} "ui:groesse"))
  (bind nutzer (* (+ 15 (select f v 5)) 0.05))
  (bind (vx vy) (Math|Vector2D|BreakVector2D (Viewport|GetViewportSize)))
  (bind s (Math|Float|Min(Float) (/ vx 1920.0) (/ vy 1080.0)))
  (bind basis (select (> s 1.0) (/ (+ 1.0 (* 0.3 (- s 1.0))) s) 1.0))
  (bind ziel (* nutzer basis))
  (bind dd (- ziel (Variables|Default|GetUiLetzte)))
  (if (or (> dd 0.001) (< dd -0.001))
    (Variables|Default|SetUiLetzte ziel)
    (Development|ExecuteConsoleCommand (Utilities|String|Append "Set UserInterfaceSettings ApplicationScale " (Utilities|String|ToString(Float) ziel)) (Game|GetPlayerController 0))))'''
schreibe(bc, "UiGroesseE", CODE, params=(), muss=("UserInterfaceSettings", "GetViewportSize"))
# 3) Aufrufe vorne in AnwendenE und WackelnE (nur wenn noch nicht da)
for fn_ in ("AnwendenE", "WackelnE"):
    g = bt_dsl.graphs(bc)[fn_]
    dsl = str(BT.read_graph_dsl(g))
    if "UiGroesseE" in dsl:
        continue
    kopf = "(fn %s ()\n" % fn_
    assert dsl.startswith(kopf), dsl[:60]
    neu = kopf + "  (CallFunction|UiGroesseE)\n" + dsl[len(kopf):]
    n0 = len(BT.find_nodes(g, ""))
    schreibe(bc, fn_, neu, params=(), muss=("UiGroesseE",))
    print(fn_, "Knoten", n0, "->", len(BT.find_nodes(bt_dsl.graphs(bc)[fn_], "")))
BT.compile_blueprint(bc)
print(str(BT.read_graph_dsl(bt_dsl.graphs(bc)["UiGroesseE"])))
print(str(BT.read_graph_dsl(bt_dsl.graphs(bc)["AnwendenE"])))
