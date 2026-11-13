# ED54 Punkt 3: Meldung bei falscher Spielversion. BP_AshGameInstance: Variable AshVersionFehler, Funktion HmVersionFehler (Merker setzen),
# HmVersionMeldung (Meldung zeigen, Merker loeschen), Ereignis HandleNetworkError (Schalter OutdatedClient/OutdatedServer -> HmVersionFehler).
# Die Engine bringt den Gast danach selbst zurueck auf die Standardkarte (UEngine::HandleNetworkFailure -> CallHandleDisconnectForFailure), die Meldung
# kommt beim Aufbau von W_LobbyMenu (HmVersionMeldung). Play darf nicht laufen. Aufruf: ed54_d.py <teil>   teil = gi | event | lobby
import sys
import unreal
TEIL = sys.argv[1] if len(sys.argv) > 1 else "gi"
sys.argv = [sys.argv[0], "-"]
exec(open("G:/Game/Tools/hm_menue.py", encoding="utf-8").read())
exec(open("G:/Game/Tools/ed52_lib.py", encoding="utf-8").read())
exec(open("G:/Game/Tools/hm_bausteine.py", encoding="utf-8").read()) if "FMT" not in globals() else None
import glob as _g, os as _o
bt_dsl.LOG = max(_g.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_o.path.getmtime)
TAG = "ED54-D"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft")
P_GI = "/Game/Ash/Core/BP_AshGameInstance"
b = unreal.load_asset(P_GI)
print(TAG, "ungespeichert vorher:", [str(x.get_name()) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()])

F_FEHLER = """(fn HmVersionFehler ()
  ; Engine meldet OutdatedClient/OutdatedServer: Merker setzen, die Meldung kommt im Hauptmenue (HmVersionMeldung)
  (Variables|Default|SetAshVersionFehler true)
  (Development|PrintString "[AshNet] Game version mismatch, returning to the main menu" false true))"""
F_MELDUNG = f"""(fn HmVersionMeldung ()
  ; Hauptmenue baut sich auf: war eine falsche Spielversion der Grund, kurze Meldung (W_Notification wie HmKeinChar), Merker loeschen
  (if (Variables|Default|GetAshVersionFehler)
    (Variables|Default|SetAshVersionFehler false)
    (bind w (UserInterface|CreateWidget "/Game/Ash/UI/W_Notification.W_Notification_C" (Game|GetPlayerController 0)))
    (Widget|SetText(Text) (Class|WNotification|GetNotificationName :self w) {FMT("hm.version.title")})
    (Widget|SetText(Text) (Class|WNotification|GetNotification :self w) {FMT("hm.version.mismatch")})
    (UserInterface|Viewport|AddToViewport w 60)
    (UserInterface|Viewport|SetAnchorsInViewport w (Utilities|Struct|MakeAnchors (Math|Vector2D|MakeVector2D 0.45 0.07) (Math|Vector2D|MakeVector2D 0.45 0.07)))))"""

if TEIL == "gi":
    bt_dsl.ensure_vars(b, [("AshVersionFehler", "bool", {})])
    bt_dsl.ensure_fn(b, "HmVersionFehler", [])
    bt_dsl.ensure_fn(b, "HmVersionMeldung", [])
    BT.compile_blueprint(b, True)
    bt_dsl.write_fn(b, "HmVersionFehler", [], F_FEHLER, muss=("SetAshVersionFehler", "PrintString"))
    bt_dsl.write_fn(b, "HmVersionMeldung", [], F_MELDUNG, muss=("GetNotificationName", "AddToViewport", "SetAshVersionFehler"))
    print(TAG, "GI", kompilieren(P_GI))

if TEIL == "event":
    eg = BT.get_graph(b, "EventGraph")
    vorhanden = [x for x in e52_knoten(eg, "") if "HandleNetworkError" in str(x[1].type_id)]
    print(TAG, "Ereignis schon da:", len(vorhanden))
    if not vorhanden:
        ev = BT.add_event(b, "HandleNetworkError", unreal.IntPoint(0, 1400))
        evi = BT.get_node_infos([ev])[0]
        print(TAG, "Ereignis", evi.type_id, [(str(p.name)) for p in list(evi.input_pins) + list(evi.output_pins)])
        sw = BT.get_node_infos([BT.create_node(eg, "Utilities|FlowControl|Switch|SwitchonENetworkFailure", unreal.IntPoint(400, 1400))])[0]
        print(TAG, "Schalter", [(str(p.name)) for p in list(sw.input_pins) + list(sw.output_pins)])
        ca = BT.get_node_infos([BT.create_node(eg, "CallFunction|HmVersionFehler", unreal.IntPoint(900, 1400))])[0]
        P = lambda i, n, o=False: next(p for p in (i.output_pins if o else i.input_pins) if str(p.name) == n)
        BT.connect_pins(P(evi, "then", True).pin_id, P(sw, "execute").pin_id)
        BT.connect_pins(P(evi, "FailureType", True).pin_id, P(sw, "Selection").pin_id)
        BT.connect_pins(P(sw, "OutdatedClient", True).pin_id, P(ca, "execute").pin_id)
        BT.connect_pins(P(sw, "OutdatedServer", True).pin_id, P(ca, "execute").pin_id)
        print(TAG, "Ereignis verdrahtet")
    BT.compile_blueprint(b, True)
    print(TAG, "GI", kompilieren(P_GI), bt_dsl.compile_errors("BP_AshGameInstance")[0][-3:])

if TEIL == "lobby":
    lb = unreal.load_asset(LOBBY)
    LM = """(fn HmVersionMeldung ()
  (Utilities|Casting|CastToBP_AshGameInstance :Object (Game|GetGameInstance)
    (:then
      (Class|BPAshGameInstance|HmVersionMeldung :self _asbp_ash_game_instance))
    (:CastFailed)))"""
    bt_dsl.write_fn(lb, "HmVersionMeldung", [], LM, muss=("HmVersionMeldung", "BP_AshGameInstance"))
    BT.compile_blueprint(lb, True)
    leg = BT.get_graph(lb, "EventGraph")
    print(TAG, "Aufruf", e52_hinter(leg, "|EventConstruct", "HmVersionMeldung", (0, 3300)))
    BT.compile_blueprint(lb, True)
    print(TAG, "Lobby", kompilieren(LOBBY), bt_dsl.compile_errors("W_LobbyMenu")[0][-3:])
