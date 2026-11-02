# Stall-Fenster im Koop: Der Gast öffnet den Holzstall mit E. Das Fenster hat die Plätze, Tierbestand und Weidefläche stehen in einem Feld mittig darüber, der Text kommt übers Netz.
# Urteil: ASH-STALLINFO PASSED / FAILED (n Fehler). Aufruf: bash Tools/run_check_tasten.sh Tools/check_stall_info.py ASH-STALLINFO   (L_AshTests_V2 offen, kein Play)
import json

import unreal

TAG = "ASH-STALLINFO"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
GS = unreal.GameplayStatics
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
ICC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_InteractionComponent").generated_class()
PMC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_PlayerManagerComponent").generated_class()
ZU = unreal.load_asset("/Game/Ash/Systems/Farming/AC_AshZucht").generated_class()
fehler, st = [], {"t": 0.0, "i": 0}


def soll(ok, text):
    print(f"{TAG} {'OK' if ok else 'FEHLER'} {text}")
    if not ok:
        fehler.append(text)


def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: GS.get_game_mode(w) is None)


def stall(w):
    return next(a for a in GS.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == "V2_Zucht")


def pc(w):
    return next(p for p in GS.get_all_actors_of_class(w, unreal.PlayerController) if p.is_local_controller() == (w == welten()[1]))


def info(w):
    return next(z.get_editor_property("InfoText") for z in stall(w).get_components_by_class(ZU) if str(z.get_editor_property("Art")) == "Huhn")


def weide(w):
    return next(z.get_editor_property("InfoWeide") for z in stall(w).get_components_by_class(ZU) if str(z.get_editor_property("Art")) == "Huhn")


def zucht_server():
    return next(z for z in stall(welten()[0]).get_components_by_class(ZU) if str(z.get_editor_property("Art")) == "Huhn")


def hud():
    return pc(welten()[1]).get_components_by_class(PMC)[0].get_editor_property("HUD").get_editor_property("HUD")


def ziel():
    s, g = welten()
    p = stall(s).get_actor_location()
    mitte = p + unreal.Vector(0, -300, 200)
    h_ = unreal.SystemLibrary.line_trace_single(s, p + unreal.Vector(-1500, -300, 200), mitte, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True).to_tuple()
    ort = h_[4] + unreal.Vector(-130, 0, -100)   # E reicht vom Trefferpunkt bis zur Figur nur UsableRange weit
    for w in (s, g):
        q = pc(w)
        q.get_controlled_pawn().set_actor_location(ort, False, True)
        q.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(ort + unreal.Vector(0, 0, 65), mitte))
    st["mitte"] = mitte


def nachzielen():
    for w in welten():
        q = pc(w)
        if q.is_local_controller():
            q.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(q.player_camera_manager.get_camera_location(), st["mitte"]))


def zielt():
    ic = pc(welten()[1]).get_components_by_class(ICC)[0]
    z = ic.get_editor_property("TargetActor")
    q = pc(welten()[1])
    t = unreal.SystemLibrary.line_trace_single(welten()[1], q.player_camera_manager.get_camera_location(), st["mitte"], unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [q.get_controlled_pawn()], unreal.DrawDebugTrace.NONE, True)
    t = t.to_tuple() if t else None
    print(f"{TAG} Gast zielt auf {z.get_actor_label() if z else None}, Strahl {t[9].get_actor_label() if t and t[9] else None}/{t[10].get_name() if t and t[10] else None}, Abstand {t[2] if t else None}")


def e_falls_zu():
    zielt()
    if not hud().get_editor_property("ContainerIsOpen"):
        print(f"{TAG} TASTE E")


def pruefen():
    s, g = welten()
    print(f"{TAG} Server: {info(s)!r}")
    print(f"{TAG} Gast: {info(g)!r}")
    soll("Weidefläche" in weide(g) and weide(g) == weide(s) and info(g) == info(s), "Text kommt beim Gast an und gleicht dem Server")
    soll("Schafe" in info(g), "Bestand nennt die Schafe")
    w = hud().get_editor_property("LootContainerWidget")
    offen = hud().get_editor_property("ContainerIsOpen")
    soll(offen and w and w.get_class().get_name() == "WBP_AshStallContainer_C", f"Stall-Fenster offen: {w.get_class().get_name() if w else None}")
    if offen and w:
        zeile = w.get_editor_property("InfoZeile")
        soll(str(zeile.get_text()) == info(g), f"Fenster zeigt: {zeile.get_text()!r}")
        soll(str(w.get_editor_property("InfoWeide").get_text()) == weide(g), "Fenster zeigt die Weidefläche")
        st["fenster"] = w
        soll(abs(w.get_editor_property("InfoBalken").get_editor_property("percent") - zucht_server().get_editor_property("InfoAnteil")) < 0.001 and zucht_server().get_editor_property("InfoAnteil") > 0, "Balken zeigt den Anteil der belegten Weide")
        st["warnung_soll"] = zucht_server().get_editor_property("InfoWarnung")
        soll(w.get_editor_property("InfoWarnung").is_visible() == bool(st["warnung_soll"]), f"Warnzeile passt zum Zustand: {st['warnung_soll']!r}")
        st["feld"] = w.get_editor_property("InfoFenster")
        soll(st["feld"].is_visible(), "Feld steht im Bild")
        soll(len(w.get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots")) == 8, "Fenster hat 8 Plätze")
    st["zeigen"] = "fenster" in st   # nur in dieser Prüfung: rote Zeile kurz stehen lassen, gegen den Zeitgeber des Fensters


def warnung():
    wz = st["fenster"].get_editor_property("InfoWarnung")
    soll(wz.is_visible() and str(wz.get_text()) == "Kein Trog im Gehege", "Warnzeile erscheint beim Gast")
    print(f"{TAG} FOTO")


def weiter():
    st["zeigen"] = False


def zu():
    print(f"{TAG} TASTE TAB")


def zu_pruefen():
    soll(not st["feld"].is_visible(), "Feld verschwindet mit dem Fenster")


STEPS = [(16, ziel), (16.4, nachzielen), (17, lambda: print(f"{TAG} TASTE E")), (19, e_falls_zu), (20.4, ziel), (20.8, nachzielen), (21.2, e_falls_zu), (24, pruefen), (26, warnung), (29.5, weiter), (30, zu), (32, zu_pruefen), (33, None)]
VORHER = cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode", "ClientWindowWidth", "ClientWindowHeight"]))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer", "ClientWindowWidth": 1920, "ClientWindowHeight": 1080})))


def takt(dt):
    try:
        st["t"] += dt
        if st.get("zeigen"):
            st["fenster"].call_method("WarnungZeigen", ("Kein Trog im Gehege",))
        if st["i"] >= len(STEPS):
            if not les.is_in_play_in_editor():
                unreal.unregister_slate_post_tick_callback(h)
                cfg.call_method("SetSectionProperties", (*SEC, VORHER))
                print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({len(fehler)} Fehler)")
            return
        t_, fn = STEPS[st["i"]]
        if st["t"] < t_:
            return
        st["i"] += 1
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        soll(False, f"Ausnahme: {e}")
        st["zeigen"] = False   # sonst wirft der Takt jedes Bild neu und die Prüfung kommt nie zum Urteil
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(f"{TAG} gestartet")
