# Schrift über dem Stall im Koop: Der Gast sieht denselben Text wie der Server, auch nach einer Änderung.
# Aufruf: Tools/run_check.sh Tools/check_stall_schrift.py ASH-STALLSCHRIFT   (Editor offen, kein Play, Karte L_AshTests_V2)
import json
import unreal

TAG = "ASH-STALLSCHRIFT"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
GS = unreal.GameplayStatics
KL = unreal.load_asset("/Game/Ash/Systems/Farming/BP_AshStall_Holz").generated_class()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
fehler, st = [], {"t": 0.0, "i": 0}


def soll(ok, text):
    print(TAG, "ok" if ok else "FEHLER", text)
    if not ok:
        fehler.append(text)


def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: GS.get_game_mode(w) is None)


def schrift(w):
    a = GS.get_all_actors_of_class(w, KL)
    return str(a[0].get_components_by_class(unreal.TextRenderComponent)[0].get_editor_property("text")) if a else None


def hin():   # die Zucht rechnet nur mit einem Spieler in der Nähe
    w = welten()[0]
    GS.get_player_pawn(w, 0).set_actor_location(next(x for x in GS.get_all_actors_of_class(w, unreal.TargetPoint) if x.get_actor_label() == "V2_zucht_P").get_actor_location(), False, False)


def vergleich():
    s, g = (schrift(w) for w in welten())
    print(TAG, "Server", s, "Gast", g)
    soll(bool(s), f"Server zeigt Schrift: {s}")
    soll(s == g, f"Gast zeigt dasselbe: {g}")
    st["alt"] = s


def aendern():
    for x in GS.get_all_actors_of_class(welten()[0], unreal.load_asset("/Game/Ash/Systems/Farming/BP_AshZaun").generated_class()):   # nur in dieser Play-Sitzung: Zaun weg, Gehege offen
        x.destroy_actor()


def danach():
    s, g = (schrift(w) for w in welten())
    print(TAG, "nach Änderung: Server", s, "Gast", g)
    soll(s != st["alt"], f"Server-Text hat sich geändert: {s}")
    soll(s == g, f"Gast folgt der Änderung: {g}")
    les.editor_request_end_play()


STEPS = [(4, hin), (14, vergleich), (15, aendern), (32, danach)]
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
VORHER = cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"]))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))


def takt(dt):
    try:
        st["t"] += dt
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                cfg.call_method("SetSectionProperties", (*SEC, VORHER))
                print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({len(fehler)} Fehler) {fehler}")
            return
        t_, fn = STEPS[st["i"]]
        if st["t"] >= t_:
            st["i"] += 1
            fn()
    except Exception as e:
        soll(False, f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(f"{TAG} gestartet")
