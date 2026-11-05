"""Koop über Steam mit AdvancedSessions + AdvancedSteamSessions (S7even 05.11.: „erst mit AdvancedSteamSessions und AdvancedSessions testen“).
Im Editor H:/ASH, kein Play. Jeder Teil prüft vorher, ob er schon gebaut ist (Wiederholung schadet nicht).
1) BP_AshGameInstance erbt von AdvancedFriendsGameInstance. Ereignis OnSessionInviteAccepted (Einladung im Steam-Overlay
   angenommen): eigene Sitzung beenden (DestroySession, beide Ausgänge weiter) -> JoinSession der Einladung (reist dann selbst).
2) BP_LobbyController: neues Ereignis AshSteamSitzung, aufgerufen in BeginPlay nach dem Delay hinter IsLocalController.
   Nur mit Autorität (Wirt der eigenen Lobby): DestroySession -> CreateAdvancedSession (4 Plätze, Präsenz, Lobbys, Einladungen).
3) W_InvitePlusButton: Klick auf das Plus öffnet die Steam-Einladung (ShowInviteUI) statt AddFriendsMenu.
Aufruf: <Engine-Python> Tools/ue_remote.py "G:/Game/Tools/ash_tables/m0_steam_koop.py [--probe]" --timeout 300"""
import sys, unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT
TAG = "ASH-STEAM"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor(): raise RuntimeError("Play läuft")
PROBE = "--probe" in sys.argv

def eg(bp): return next(g for g in BT.list_graphs(bp) if g.get_name() == "EventGraph")
def info(n): return BT.get_node_infos([n])[0]
def pin(i, name, aus=False):
    ps = i.output_pins if aus else i.input_pins
    t = [p for p in ps if str(p.name) == name]
    assert t, f"Pin {name} fehlt, da: {[str(p.name) for p in ps]}"
    return t[0]
def neu(g, typ, x, y): return BT.create_node(g, typ, unreal.IntPoint(x, y))
def verbinde(a, an, b, bn): BT.connect_pins(pin(info(a), an, aus=True).pin_id, pin(info(b), bn).pin_id)
def speichern(bp):
    BT.compile_blueprint(bp)
    print(TAG, bp.get_name(), "gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(bp, only_if_is_dirty=False))

if PROBE:
    g = eg(unreal.load_asset("/Game/Ash/Core/BP_LobbyController"))
    for t in ("Online|AdvancedSessions|CreateAdvancedSession", "Online|Session|DestroySession", "Online|Session|JoinSession",
              "Online|AdvancedExternalUI|ShowInviteUI", "Networking|HasAuthority", "Game|GetPlayerController"):
        i = BT.get_node_type_pins(g, t)
        print(TAG, "PINS", t, [str(p.name) for p in i.input_pins], "->", [str(p.name) for p in i.output_pins])
    raise RuntimeError("nur Probe")

# 1) Spielinstanz
gi = unreal.load_asset("/Game/Ash/Core/BP_AshGameInstance")
afgi = unreal.load_class(None, "/Script/AdvancedSessions.AdvancedFriendsGameInstance")
if BT.get_parent(gi) != afgi:
    BT.set_parent(gi, afgi); BT.compile_blueprint(gi)
    print(TAG, "Spielinstanz erbt jetzt von", BT.get_parent(gi).get_name())
g = eg(gi)
ev = BT.add_event(gi, "OnSessionInviteAccepted")
ei = info(ev)
if not pin(ei, "then", aus=True).connected_pins:
    x, y = ei.position.x, ei.position.y
    pc = neu(g, "Game|GetPlayerController", x + 50, y + 250)
    ds = neu(g, "Online|Session|DestroySession", x + 350, y)
    js = neu(g, "Online|Session|JoinSession", x + 750, y)
    verbinde(ev, "then", ds, "execute")
    verbinde(pc, "ReturnValue", ds, "PlayerController")
    verbinde(pc, "ReturnValue", js, "PlayerController")
    verbinde(ds, "OnSuccess", js, "execute")
    verbinde(ds, "OnFailure", js, "execute")
    verbinde(ev, "SessionToJoin", js, "SearchResult")
    print(TAG, "Einladung annehmen gebaut")
speichern(gi)

# 2) Lobby-Controller: Sitzung anlegen
lc = unreal.load_asset("/Game/Ash/Core/BP_LobbyController")
g = eg(lc)
ev = BT.add_event(lc, "AshSteamSitzung")
ei = info(ev)
if not pin(ei, "then", aus=True).connected_pins:
    x, y = ei.position.x, ei.position.y
    ha = neu(g, "Networking|HasAuthority", x + 50, y + 200)
    br = neu(g, "Utilities|FlowControl|Branch", x + 300, y)
    ds = neu(g, "Online|Session|DestroySession", x + 550, y)
    cs = neu(g, "Online|AdvancedSessions|CreateAdvancedSession", x + 950, y)
    verbinde(ev, "then", br, "execute")
    verbinde(ha, "ReturnValue", br, "Condition")
    verbinde(br, "then", ds, "execute")
    verbinde(ds, "OnSuccess", cs, "execute")
    verbinde(ds, "OnFailure", cs, "execute")
    pc = neu(g, "Game|GetPlayerController", x + 300, y + 300)  # Index 0 = eigener Controller des Wirts (Zweig läuft nur lokal)
    verbinde(pc, "ReturnValue", ds, "PlayerController")
    verbinde(pc, "ReturnValue", cs, "PlayerController")
    werte = {"PublicConnections": "4", "bUseLAN": "false", "bAllowInvites": "true", "bIsDedicatedServer": "false",
             "bUseLobbiesIfAvailable": "true", "bAllowJoinViaPresence": "true",
             "bAllowJoinViaPresenceFriendsOnly": "false", "bShouldAdvertise": "true", "bStartAfterCreate": "true"}
    ci = info(cs)
    for k, v in werte.items():
        t = [p for p in ci.input_pins if str(p.name) == k]
        if t: BT.set_pin_value(t[0].pin_id, v)
        else: print(TAG, "Pin fehlt", k)
    for n, ausg in ((cs, "OnSuccess"), (cs, "OnFailure")):
        pr = neu(g, "Development|PrintString", x + 1400, y + (0 if ausg == "OnSuccess" else 200))
        verbinde(n, ausg, pr, "execute")
        BT.set_pin_value(pin(info(pr), "InString").pin_id, f"Ash Steam-Sitzung {'angelegt' if ausg == 'OnSuccess' else 'FEHLER'}")
        BT.set_pin_value(pin(info(pr), "bPrintToScreen").pin_id, "false")
    # Aufruf in BeginPlay: hinter dem Delay, der auf IsLocalController folgt
    alle = BT.find_nodes(g); infos = BT.get_node_infos(alle)
    dl = [(n, i) for n, i in zip(alle, infos) if "FlowControl|Delay" in str(i.type_id)]
    assert len(dl) == 1, len(dl)
    dn, di = dl[0]
    weiter = list(pin(di, "then", aus=True).connected_pins)
    assert len(weiter) == 1, len(weiter)
    ruf = neu(g, "CallFunction|AshSteamSitzung", di.position.x + 150, di.position.y + 150)
    BT.break_pins(pin(di, "then", aus=True).pin_id, weiter[0])
    verbinde(dn, "then", ruf, "execute")
    BT.connect_pins(pin(info(ruf), "then", aus=True).pin_id, weiter[0])
    print(TAG, "Sitzung anlegen gebaut")
speichern(lc)

# 3) Plus-Knopf in der Lobby
ib = unreal.load_asset("/Game/Ash/UI/Lobby/W_InvitePlusButton")
g = eg(ib)
alle = BT.find_nodes(g); infos = BT.get_node_infos(alle)
if not any("ShowInviteUI" in str(i.type_id) for i in infos):
    alt = [(n, i) for n, i in zip(alle, infos) if "AddFriendsMenu" in str(i.type_id)]
    assert len(alt) == 1, [str(i.type_id) for i in infos]
    an, ai = alt[0]
    vor = list(pin(ai, "execute").connected_pins)
    assert len(vor) == 1 and not pin(ai, "then", aus=True).connected_pins
    x, y = ai.position.x, ai.position.y
    BT.delete_node(an)
    # reine Helfer des alten Aufrufs (GetHUD, GetLobbyComponent, GetPlayerController) bleiben lose liegen -> aufräumen
    for n, i in zip(alle, infos):
        if any(k in str(i.type_id) for k in ("GetHUD", "GetLobbyComponent")): BT.delete_node(n)
    pc = neu(g, "Game|GetPlayerController", x, y + 200)
    sh = neu(g, "Online|AdvancedExternalUI|ShowInviteUI", x + 250, y)
    BT.connect_pins(vor[0], pin(info(sh), "execute").pin_id)
    verbinde(pc, "ReturnValue", sh, "PlayerController")
    print(TAG, "Plus-Knopf öffnet Steam-Einladung")
speichern(ib)
print(TAG, "FERTIG")
