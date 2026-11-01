# Tier-Kapitel 1.11. (Platz 12): misst im Play, ob Tiere ohne Treffer einen Lebensbalken zeigen und ob ein neu gesetzter Trog Inhalt hat. Urteil ASH-TIERBALKEN PASSED / FAILED.
# Aufruf: Tools/run_check.sh Tools/check_tier_balken.py ASH-TIERBALKEN   (L_AshTests_V2 offen, kein Play)
import json

import unreal

TAG = "ASH-TIERBALKEN"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
GS = unreal.GameplayStatics
O = "/Game/Ash/Systems/Farming/"
BASE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Base").generated_class()
LO = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshLockOn").generated_class()
CC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_ContainerComponent").generated_class()
fehler, st = [], {"t": 0.0, "i": 0, "bilder": {}, "leben": {}}


def soll(ok, text):
    print(f"{TAG} {'OK' if ok else 'FEHLER'} {text}")
    if not ok:
        fehler.append(text)


def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: GS.get_game_mode(w) is None)


def welt():
    return welten()[0]


def jedes_bild(dt):
    # Balken ohne Treffer, auch kurzes Aufblitzen: jedes Bild in beiden Welten
    for n, w in zip(("Server", "Gast"), welten()):
        for c in GS.get_all_actors_of_class(w, BASE):
            k = c.get_class().get_name()
            if c.is_player_controlled() or "Player" in k:
                continue
            if c.get_editor_property("StateWidget").is_visible():
                st["bilder"][(n, c.get_name())] = st["bilder"].get((n, c.get_name()), 0) + dt
            leben = st["leben"].setdefault((n, c.get_name()), c.get_editor_property("Health"))
            if c.get_editor_property("Health") != leben:
                print(f"{TAG} {n} {k} Leben {leben} -> {c.get_editor_property('Health')} bei t={st['t']:.1f}")
                st["leben"][(n, c.get_name())] = c.get_editor_property("Health")


def tiere():
    return [c for c in GS.get_all_actors_of_class(welt(), BASE) if not c.is_player_controlled()]


def hin():
    w = welt()
    z = next(a for a in GS.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == "V2_Zucht_Ziege")
    GS.get_player_pawn(w, 0).set_actor_location(z.get_actor_location() + unreal.Vector(-1500, 0, 300), False, False)


def trog():
    w = welt()
    DTB = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_BuildingObjects")
    BC = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/Components/BP_BuildingComponent").generated_class()
    pc = GS.get_player_controller(w, 0)
    b = pc.get_components_by_class(BC)[0]
    pl = GS.get_player_pawn(w, 0)
    p0 = pl.get_actor_location() + unreal.Vector(600, 0, 0)
    h = unreal.SystemLibrary.line_trace_single(w, p0 + unreal.Vector(0, 0, 3000), p0 - unreal.Vector(0, 0, 3000), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [pl], unreal.DrawDebugTrace.NONE, True)
    p0.z = h.to_tuple()[4].z
    k = unreal.load_asset(O + "BP_AshTrog").generated_class()
    tf = unreal.Transform(p0, unreal.Rotator(0, 0, 0), unreal.Vector(1, 1, 1))
    print(f"{TAG} FinishBuild", b.call_method("FinishBuild", (k, unreal.DataTableRowHandle(data_table=DTB, row_name="Ash_Trog"), tf, None)))
    st["trog"] = [t for t in GS.get_all_actors_of_class(w, k) if (t.get_actor_location() - p0).length() < 5]


def trog_lesen():
    soll(bool(st["trog"]), "Trog steht")
    for t in st["trog"]:
        c = t.get_components_by_class(CC)[0]
        voll = c.call_method("GetValidItems") if st["trog"] else None
        print(f"{TAG} Trog-Inhalt {str(voll)[:500]}")
        soll(not voll or not voll[0], "Neu gesetzter Trog ist leer")


def ende():
    lang = {k: round(v, 2) for k, v in st["bilder"].items() if v > 0.4}
    print(f"{TAG} Figuren mit kurzem Balken beim Erscheinen: {len(st['bilder'])}, längster {max(st['bilder'].values(), default=0):.2f} s")
    soll(not lang, f"Keine Figur zeigt ohne Treffer länger als 0,4 s einen Balken: {lang}")
    s = next(c for c in GS.get_all_actors_of_class(welt(), BASE) if "Ziege" in c.get_class().get_name())
    k = s.get_editor_property("StateWidget").get_editor_property("widget_class").get_name()
    soll(k == "WBP_AshWorldCharacterState_C", f"Tier nutzt die kleine Ash-Leiste: {k}")
    les.editor_request_end_play()


STEPS = [(4, hin), (15, trog), (17, trog_lesen), (18, ende)]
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
                print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({len(fehler)} Fehler)")
            return
        if les.is_in_play_in_editor() and st["t"] > 1 and len(welten()) == 2:
            jedes_bild(dt)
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
