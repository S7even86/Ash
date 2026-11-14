# ed72 Auftrag 1 (Ursache): Pausenmenue haelt das Spiel an -> EventTick von BPC_AshEinstellungen laeuft nicht -> UiGroesseE (ueber WackelnE, 1x/s) kommt erst nach "Weiter".
# Behebung: Komponenten-Tick auch bei Pause + UiGroesseE direkt im Tick (kein Warten auf die Sekunde). UiGroesseE selbst zurueck auf Stand ed69.
exec(open("G:/Game/Tools/ed64_lib.py", encoding="utf-8").read())
kein_play()
bc = unreal.load_asset("/Game/Ash/Core/Components/BPC_AshEinstellungen")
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
# Tick auch bei Pause
cdo = unreal.get_default_object(bc.generated_class())
pt = cdo.get_editor_property("primary_component_tick")
print("tick_even_when_paused vorher", pt.get_editor_property("tick_even_when_paused"))
pt.set_editor_property("tick_even_when_paused", True)
cdo.set_editor_property("primary_component_tick", pt)
# UiGroesseE direkt hinter dem ersten SetAkku (der vom Tick-Ereignis) in die Kette
g = bt_dsl.graphs(bc)["EventGraph"]
alle = BT.find_nodes(g, ""); infos = BT.get_node_infos(alle)
kand = []
for k, i in zip(alle, infos):
    if "SetAkku" in str(getattr(i, "type_id", "")):
        ex = next(p for p in i.input_pins if str(p.name) in ("execute", "exec"))
        von = [str(c) for c in ex.connected_pins]
        kand.append((k, i, von))
print([(k.get_name(), v) for k, i, v in kand])
k0, i0, _ = next(x for x in kand if any("Event" in v for v in x[2]))
then = next(p for p in i0.output_pins if str(p.name) == "then")
ziel = list(then.connected_pins); assert len(ziel) == 1
neu = BT.get_node_infos([BT.create_node(g, "CallFunction|UiGroesseE", unreal.IntPoint(1200, 300))])[0]
exe = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec")); nthen = next(p for p in neu.output_pins if str(p.name) == "then")
BT.break_pins(then.pin_id, ziel[0]); BT.connect_pins(then.pin_id, exe.pin_id); BT.connect_pins(nthen.pin_id, ziel[0])
BT.compile_blueprint(bc)
print(str(BT.read_graph_dsl(g)))
