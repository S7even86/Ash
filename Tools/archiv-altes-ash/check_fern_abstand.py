# Wilde Tiere fern aller Spieler weg, nahe wieder da, zahme im Stall unverändert; im Koop zählt der nächste Spieler.
# Aufruf: Tools/run_check.sh Tools/check_fern_abstand.py ASH-FERN   (Editor offen, kein Play, Karte L_AshTests_V2)
import json
import unreal

TAG = "ASH-FERN"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
GS = unreal.GameplayStatics
HERD = unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshAnimalHerd").generated_class()
ZU = unreal.load_asset("/Game/Ash/Systems/Farming/AC_AshZucht").generated_class()
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
fehler, st = [], {"t": 0.0, "i": 0, "typen": set()}


def soll(ok, text):
    print(TAG, "ok" if ok else "FEHLER", text)
    if not ok:
        fehler.append(text)


def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: GS.get_game_mode(w) is None)


def punkt(n):
    return next(a for a in GS.get_all_actors_of_class(welten()[0], unreal.TargetPoint) if a.get_actor_label() == n).get_actor_location()


def stellen(ort_server, ort_gast):
    s, g = welten()
    pcs = GS.get_all_actors_of_class(s, unreal.PlayerController)
    for p in pcs:
        p.get_controlled_pawn().set_actor_location(ort_server if p.is_local_controller() else ort_gast, False, False)
    next(p for p in GS.get_all_actors_of_class(g, unreal.PlayerController) if p.is_local_controller()).get_controlled_pawn().set_actor_location(ort_gast, False, False)


def tiere(h):
    return [a for a in h.get_editor_property("Spawned") if a]


def zahm():
    s = next(a for a in GS.get_all_actors_of_class(welten()[0], unreal.Actor) if a.get_actor_label() == "V2_Zucht")
    return sorted((str(z.get_editor_property("Art")), z.get_editor_property("Females"), z.get_editor_property("Males"), z.get_editor_property("Young")) for z in s.get_components_by_class(ZU))


def urteil(name, muss_wach=()):
    w = welten()[0]
    orte = [p.get_controlled_pawn().get_actor_location() for p in GS.get_all_actors_of_class(w, unreal.PlayerController)]
    wach, schlaf, falsch = [], [], []
    for h in GS.get_all_actors_of_class(w, HERD):
        d = min((h.get_actor_location() - o).length() for o in orte)
        n, a = h.get_actor_label().replace("V2_Herde_", ""), h.get_editor_property("Active")
        if d > 10200 and (a or tiere(h)):
            falsch.append(f"{n} {d / 100:.0f} m noch wach")
        elif d < 7800 and not (a and tiere(h)):
            falsch.append(f"{n} {d / 100:.0f} m schläft")
        (wach if a else schlaf).append(n)
        if a:
            st["typen"].add(n)
    print(TAG, name, "wach", len(wach), sorted(wach)[:14], "schlafend", len(schlaf))
    soll(not falsch, f"{name}: {falsch or 'alle Herden nach dem nächsten Spieler'}")
    for n in muss_wach:
        soll(n in wach, f"{name}: {n} wach")


def s0():
    h = GS.get_all_actors_of_class(welten()[0], HERD)[0]
    soll((h.get_editor_property("ActivateRadius"), h.get_editor_property("DeactivateRadius")) == (8000.0, 10000.0), "Herden übernehmen den einen Wert")
    for r in GS.get_all_actors_of_class(welten()[0], unreal.load_asset("/Game/Ash/Systems/Combat/BP_AshWolfDen").generated_class()):
        print(TAG, r.get_actor_label(), r.get_editor_property("ActivateRadius"), r.get_editor_property("DeactivateRadius"))
        soll(r.get_editor_property("DeactivateRadius") in (2500.0, 10000.0), f"Revier {r.get_actor_label()} hat den einen Wert oder den Prüfraum-Wert")
    st["zahm"] = zahm()
    print(TAG, "zahm", st["zahm"])
    st["A"], st["B"] = punkt("V2_tier_Schaf_P"), punkt("V2_tier_WolfEinzel_P")
    print(TAG, "Abstand der Prüfpunkte", round((st["A"] - st["B"]).length() / 100), "m")
    stellen(st["A"], st["A"])


def s1():
    urteil("beide am Schaf", ["Schaf"])
    w = welten()[0]
    schafe = tiere(next(h for h in GS.get_all_actors_of_class(w, HERD) if h.get_actor_label() == "V2_Herde_Schaf"))
    soll(all(unreal.NavigationSystemV1.get_random_reachable_point_in_radius(w, x.get_actor_location(), 300.0) is not None for x in schafe), f"neue Wiese hat Netz: {len(schafe)} Schafe")
    z = [x.get_actor_location().z for x in schafe]
    print(TAG, "Schafe Höhe", [round(c) for c in z])
    stellen(st["B"], st["A"])   # Server weg, Gast bleibt: die Herde am Gast bleibt


def s2():
    urteil("Koop: Server am Wolf, Gast am Schaf", ["Schaf", "WolfEinzel"])
    stellen(st["B"], st["B"])


def s3():
    urteil("beide am Wolf", ["WolfEinzel"])
    soll("Schaf" not in [h.get_actor_label().replace("V2_Herde_", "") for h in GS.get_all_actors_of_class(welten()[0], HERD) if h.get_editor_property("Active")], "Schafe sind weg")
    stellen(st["A"], st["A"])


def s4():
    urteil("zurück am Schaf", ["Schaf"])
    stellen(punkt("V2_tier_Adler_P"), punkt("V2_tier_Barsch_P"))


def s5():
    urteil("Adler und Fische", ["Adler", "Barsch"])
    soll(zahm() == st["zahm"], f"zahme Tiere unverändert: {zahm()}")
    les.editor_request_end_play()


STEPS = [(8, s0), (13, s1), (18, s2), (23, s3), (28, s4), (33, s5)]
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
