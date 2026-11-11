# Koop-Prüfung Kisten (29.10.): Gast öffnet eine Test-Kiste mit E, schließt mit Tab, öffnet sie nochmal, nimmt alles, schaut wieder
# hinein, öffnet dann eine zweite und dritte Kiste. Zuletzt nimmt Spieler 1 ein Fach aus der zweiten Kiste, der Gast öffnet sie wieder.
# Sein Kisten-Fenster muss jedes Mal so viel zeigen, wie die Kiste auf dem Server enthält; keine geöffnete Kiste darf leer sein.
# Urteil: ASH-KISTENKOOP PASSED / FAILED (n Fehler).
# Aufruf: bash Tools/run_check_tasten.sh Tools/check_kisten_koop.py ASH-KISTENKOOP   (L_AshTests_V2 offen, kein Play)
# Python-Aufrufe von Netz-Ereignissen laufen im Editor nur am Ort (Skript-Schutz GAllowActorScriptExecutionInEditor). Darum stellt das
# Skript den Gast nur vor die Kiste und meldet „TASTE E“ / „TASTE TAB“; run_check_tasten.sh drückt die Taste im Gast-Fenster.
import json
import math
import re

import unreal

TAG = "ASH-KISTENKOOP"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
B = "/Game/EasySurvivalRPG/Blueprints/"
KISTE = unreal.load_asset(B + "InteractionObjects/Containers/Base/BP_Container_Base").generated_class()
PMC = unreal.load_asset(B + "Components/BP_PlayerManagerComponent").generated_class()
ICC = unreal.load_asset(B + "Components/BP_InteractionComponent").generated_class()
fehler = []
st = {"t": 0.0, "i": 0}


def soll(ok, text):
    print(f"{TAG} {'OK' if ok else 'FEHLER'} {text}")
    if not ok:
        fehler.append(text)


def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def kiste(w, name):
    return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w, KISTE) if a.get_name() == name)


def stueck(items):   # Stückzahl; leere Fächer (RowName leer) zählen nicht, ihre Menge steht auf 1
    n = 0
    for t_ in (it.export_text() for it in items):
        m = re.search(r"Amount_[^=]*=(\d+)", t_)
        r = re.search(r'RowName="([^"]*)"', t_)
        if m and r and r.group(1) not in ("", "None"):
            n += int(m.group(1))
    return n


def inhalt(k):
    return stueck(next(c for c in k.get_components_by_class(unreal.ActorComponent) if c.get_name() == "ContainerComponent").get_editor_property("Items"))


def gast_pc(w):   # Controller des Gasts: in der Gast-Welt der eigene, in der Server-Welt der nicht-örtliche
    return next(p for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerController) if p.is_local_controller() == (w == welten()[1]))


def fenster():   # Stückzahl im Kisten-Fenster des Gasts; None = kein Fenster offen
    hud = gast_pc(welten()[1]).get_components_by_class(PMC)[0].get_editor_property("HUD").get_editor_property("HUD")   # HUD-Actor > UI_HUD
    w = hud.get_editor_property("LootContainerWidget")
    if not (w and hud.get_editor_property("ContainerIsOpen")):
        return None
    return stueck(s.get_editor_property("ItemData") for s in w.get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots"))


def sicht_frei(w, auge, k):   # trifft der Blick vom Auge zur Kistenmitte zuerst die Kiste?
    mitte = k.get_actor_bounds(False)[0]
    hit = unreal.SystemLibrary.line_trace_single(w, auge, mitte, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
    return bool(hit) and any(isinstance(v, unreal.Actor) and v.get_name() == k.get_name() for v in hit.to_tuple())


def ziel(key):   # Gast 130 cm vor die Kiste stellen (Seite mit freier Sicht), Blick auf die Kistenmitte
    def f():
        s, g = welten()
        ks = kiste(s, st[key])
        mitte, ext = ks.get_actor_bounds(False)
        boden = mitte.z - ext.z
        for grad in range(0, 360, 45):
            r = math.radians(grad + ks.get_actor_rotation().yaw)
            ort = unreal.Vector(mitte.x + math.cos(r) * (max(ext.x, ext.y) + 130), mitte.y + math.sin(r) * (max(ext.x, ext.y) + 130), boden + 95)
            auge = ort + unreal.Vector(0, 0, 65)
            if sicht_frei(s, auge, ks):
                break
        blick = unreal.MathLibrary.find_look_at_rotation(auge, mitte)
        for w in (s, g):
            pc = gast_pc(w)
            pc.get_controlled_pawn().set_actor_location(ort, False, True)
            pc.set_control_rotation(blick)
        print(f"{TAG} Gast vor {ks.get_actor_label()} ({grad}°)")
    return f


def taste(name):
    def f():
        if name == "E":
            ic = gast_pc(welten()[1]).get_components_by_class(ICC)[0]
            ziel_ = ic.get_editor_property("TargetActor")
            print(f"{TAG} Gast zielt auf {ziel_.get_actor_label() if ziel_ else None}")
        print(f"{TAG} TASTE {name}")
    return f


def alles_nehmen():   # Knopf „Alles nehmen“ des Gasts; Engine-Timer statt call_method, damit der Server-Aufruf übers Netz geht
    unreal.SystemLibrary.set_timer(gast_pc(welten()[1]), "TakeAllFromContainer_BPI", 0.05, False)
    print(f"{TAG} Gast nimmt alles")


def auswahl():
    r = [a for a in unreal.GameplayStatics.get_all_actors_of_class(welten()[0], KISTE)
         if str(a.get_editor_property("LootHandle").row_name) != "None" and not a.get_editor_property("LootWasAdded")]
    r.sort(key=lambda a: a.get_actor_label())
    st["a"], st["b"], st["c"] = r[0].get_name(), r[1].get_name(), r[2].get_name()
    print(f"{TAG} Kisten: {r[0].get_actor_label()}, {r[1].get_actor_label()}, {r[2].get_actor_label()}")


def pruefe(key, wann):
    def f():
        s_ = inhalt(kiste(welten()[0], st[key]))
        soll(s_ > 0, f"{wann}: Kiste auf dem Server nicht leer ({s_})")
        soll(fenster() == s_, f"{wann}: Gast-Fenster zeigt {fenster()} (Server {s_})")
    return f


def wirt_nimmt():   # Spieler 1 nimmt ein Fach aus Kiste b, während der Gast sie zu hat (auf dem Server, also ohne Netz-Ereignis)
    cc = next(c for c in kiste(welten()[0], st["b"]).get_components_by_class(unreal.ActorComponent) if c.get_name() == "ContainerComponent")
    items = cc.get_editor_property("Items")
    i = next(n for n, it in enumerate(items) if stueck([it]) > 0)
    leer = next(it for k in unreal.GameplayStatics.get_all_actors_of_class(welten()[0], KISTE) if not k.get_editor_property("LootWasAdded")
                    for it in next(c for c in k.get_components_by_class(unreal.ActorComponent) if c.get_name() == "ContainerComponent").get_editor_property("Items"))   # leeres Fach einer ungeöffneten Kiste
    cc.call_method("SetItem", (i, leer))   # wie ein echtes Nehmen: Fach leeren, als geändert merken
    print(f"{TAG} Spieler 1 nimmt Fach {i} aus Kiste b: Server {inhalt(kiste(welten()[0], st['b']))}, Kopie beim Gast {inhalt(kiste(welten()[1], st['b']))}")


def e_falls_zu():   # Tastendruck verloren (Fenster nicht aufgegangen): E nochmal
    if fenster() is None:
        print(f"{TAG} TASTE E")


def alle():   # außer der leer geräumten Kiste a
    leer = [k.get_actor_label() for k in unreal.GameplayStatics.get_all_actors_of_class(welten()[0], KISTE)
            if k.get_editor_property("LootWasAdded") and inhalt(k) == 0 and k.get_name() != st["a"]]
    soll(not leer, f"keine geöffnete Kiste leer {leer}")


def leer_a():
    s_ = inhalt(kiste(welten()[0], st["a"]))
    soll(fenster() == s_, f"nach „Alles nehmen“: Gast-Fenster zeigt {fenster()} (Server {s_}; Rest bleibt, wenn das Inventar voll ist)")


# Ablauf: a öffnen, nochmal öffnen, b öffnen; dann a leer räumen („Alles nehmen“), wieder hineinschauen, c öffnen – c darf nicht leer sein
STEPS = [(12.0, auswahl), (12.2, ziel("a")), (13.0, taste("E")), (14.5, e_falls_zu), (16.0, pruefe("a", "1. Öffnen")), (16.2, taste("TAB")),
         (17.5, ziel("a")), (18.3, taste("E")), (19.8, e_falls_zu), (21.3, pruefe("a", "2. Öffnen")), (21.5, alles_nehmen), (23.5, taste("TAB")),
         (24.5, ziel("a")), (25.3, taste("E")), (26.8, e_falls_zu), (28.3, leer_a), (28.5, taste("TAB")),
         (29.8, ziel("b")), (30.6, taste("E")), (32.1, e_falls_zu), (33.6, pruefe("b", "zweite Kiste")), (33.8, taste("TAB")),
         (34.5, wirt_nimmt), (35.0, ziel("b")), (35.8, taste("E")), (37.3, e_falls_zu), (38.8, pruefe("b", "nach Spieler 1 nimmt")), (39.0, taste("TAB")),
         (40.0, ziel("c")), (40.8, taste("E")), (42.3, e_falls_zu), (43.8, pruefe("c", "dritte Kiste")), (44.0, taste("TAB")),
         (45.0, alle), (45.5, None)]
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
