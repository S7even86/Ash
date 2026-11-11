# Prüfung Mörser-Stößel (Kapitel 16, 31.10.) im Koop: Bauteil AC_AshRuehren des Mörsers auf dem Server anschalten (das macht sonst AC_AshCraftLook beim Herstellen);
# die Achse AshDrehpunkt muss sich beim Wirt und beim Gast drehen, nach dem Ausschalten überall stehen.
# Urteil: ASH-STOESSEL PASSED / FAILED (n Fehler). Aufruf: bash Tools/run_check.sh Tools/check_stoessel.py ASH-STOESSEL   (L_AshTests_V2 offen, kein Play)
import json

import unreal

TAG = "ASH-STOESSEL"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
MOERSER = unreal.load_asset("/Game/Ash/Items/BP_AshMortar").generated_class()
fehler = []
st = {"t": 0.0, "i": 0, "yaw": {}}


def soll(ok, text):
    print(f"{TAG} {'OK' if ok else 'FEHLER'} {text}")
    if not ok:
        fehler.append(text)


def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def achse(w):
    return next(c for c in unreal.GameplayStatics.get_all_actors_of_class(w, MOERSER)[0].get_components_by_class(unreal.SceneComponent) if c.get_name() == "AshDrehpunkt")


def ruehren():
    return next(c for c in unreal.GameplayStatics.get_all_actors_of_class(welten()[0], MOERSER)[0].get_components_by_class(unreal.ActorComponent) if c.get_name().startswith("AC_AshRuehren"))


def craftlook_aus():   # AC_AshCraftLook schaltet das Rühren sonst alle 0,5 s aus, weil nichts hergestellt wird
    k = next(c for c in unreal.GameplayStatics.get_all_actors_of_class(welten()[0], MOERSER)[0].get_components_by_class(unreal.ActorComponent) if c.get_name().startswith("AC_AshCraftLook"))
    unreal.SystemLibrary.clear_timer(k, "Pruefen")


def schalten(an):
    def f():
        r = ruehren()
        r.set_active(an, False)
        print(f"{TAG} Rühren an={an}: aktiv {r.is_active()}, Achsen mit Tag {[c.get_name() for c in r.get_owner().get_components_by_tag(unreal.SceneComponent, 'AshDreh')]}")
    return f


def merken():
    for n, w in enumerate(welten()):
        st["yaw"][n] = achse(w).get_editor_property("relative_rotation").yaw


def dreht(erwartet):
    def f():
        for n, w in enumerate(welten()):
            d = abs(achse(w).get_editor_property("relative_rotation").yaw - st["yaw"][n])
            soll((d > 1) == erwartet, f"{'Wirt' if n == 0 else 'Gast'}: Achse um {d:.1f}° gedreht, soll {'drehen' if erwartet else 'stehen'}")
    return f


STEPS = [(11.9, craftlook_aus), (12.0, merken), (12.5, dreht(False)), (12.6, schalten(True)), (13.5, merken), (14.5, dreht(True)), (14.6, schalten(False)), (15.5, merken), (16.5, dreht(False)), (17.0, None)]
VORHER = cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"]))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"})))


def takt(dt):
    try:
        st["t"] += dt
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
        fehler.append(f"Ausnahme: {e}")
        print(f"{TAG} FEHLER Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(f"{TAG} gestartet")
