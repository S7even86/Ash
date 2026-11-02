# Prüfung Test-Kisten mit einem Spieler (02.11.): vor dem Öffnen sind die Kisten leer (ESRPG füllt erst beim ersten Öffnen). Der Spieler stellt
# sich vor drei Kisten und öffnet sie mit der echten Taste E; Kiste und Fenster müssen denselben Inhalt zeigen, und nicht null.
# Urteil: ASH-KISTENEINZELN PASSED / FAILED (n Fehler).
# Aufruf: bash Tools/run_check_tasten.sh Tools/check_kisten_einzeln.py ASH-KISTENEINZELN "*Unreal Editor*"   (L_AshTests_V2 offen, kein Play)
import json
import math
import re

import unreal

TAG = "ASH-KISTENEINZELN"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
B = "/Game/EasySurvivalRPG/Blueprints/"
KISTE = unreal.load_asset(B + "InteractionObjects/Containers/Base/BP_Container_Base").generated_class()
PMC = unreal.load_asset(B + "Components/BP_PlayerManagerComponent").generated_class()
ICC = unreal.load_asset(B + "Components/BP_InteractionComponent").generated_class()
NAMEN = ["Ash_Test_Kiste_Kleidung", "Ash_Test_Kiste_Bau_Stationen", "Ash_Test_Essen_Kiste"]
fehler = []
st = {"t": 0.0, "i": 0}


def soll(ok, text):
    print(f"{TAG} {'OK' if ok else 'FEHLER'} {text}")
    if not ok:
        fehler.append(text)


def welt():
    return unreal.EditorLevelLibrary.get_pie_worlds(False)[0]


def pc():
    return unreal.GameplayStatics.get_player_controller(welt(), 0)


def stueck(items):   # leere Fächer (RowName leer) zählen nicht, ihre Menge steht auf 1
    n = 0
    for t_ in (it.export_text() for it in items):
        m = re.search(r"Amount_[^=]*=(\d+)", t_)
        r = re.search(r'RowName="([^"]*)"', t_)
        if m and r and r.group(1) not in ("", "None"):
            n += int(m.group(1))
    return n


def kiste(name):
    return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(welt(), KISTE) if a.get_actor_label() == name)


def inhalt(k):
    return stueck(next(c for c in k.get_components_by_class(unreal.ActorComponent) if c.get_name() == "ContainerComponent").get_editor_property("Items"))


def hud():
    return pc().get_components_by_class(PMC)[0].get_editor_property("HUD").get_editor_property("HUD")


def vorher():
    al = unreal.GameplayStatics.get_all_actors_of_class(welt(), KISTE)
    print(f"{TAG} vor dem Öffnen: {len(al)} Kisten, davon gefüllt {sum(1 for a in al if a.get_editor_property('LootWasAdded'))}, mit Inhalt {sum(1 for a in al if inhalt(a))}")


def ziel(name):   # 130 cm vor die Kiste (Seite mit freier Sicht), Blick auf die Kistenmitte
    def f():
        k = kiste(name)
        mitte, ext = k.get_actor_bounds(False)
        boden = mitte.z - ext.z
        for grad in range(0, 360, 45):
            r = math.radians(grad + k.get_actor_rotation().yaw)
            ort = unreal.Vector(mitte.x + math.cos(r) * (max(ext.x, ext.y) + 130), mitte.y + math.sin(r) * (max(ext.x, ext.y) + 130), boden + 95)
            auge = ort + unreal.Vector(0, 0, 65)
            hit = unreal.SystemLibrary.line_trace_single(welt(), auge, mitte, unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, False, [], unreal.DrawDebugTrace.NONE, True)
            if hit and any(isinstance(v, unreal.Actor) and v.get_name() == k.get_name() for v in hit.to_tuple()):
                break
        pc().get_controlled_pawn().set_actor_location(ort, False, True)
        pc().set_control_rotation(unreal.MathLibrary.find_look_at_rotation(auge, mitte))
    return f


def taste(name):
    def f():
        print(f"{TAG} TASTE {name}")
    return f


def e_falls_zu():   # Tastendruck verloren (Fenster nicht aufgegangen): E nochmal
    if not hud().get_editor_property("ContainerIsOpen"):
        print(f"{TAG} TASTE E")


def pruefe(name):
    def f():
        k, h = kiste(name), hud()
        w = h.get_editor_property("LootContainerWidget")
        offen = h.get_editor_property("ContainerIsOpen")
        cc = w.get_editor_property("ContainerComponent") if w else None
        wer = cc.get_owner().get_actor_label() if cc else None
        anzeige = stueck(s.get_editor_property("ItemData") for s in w.get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots")) if w else None
        soll(offen and wer == name, f"{name}: Fenster offen {offen}, zeigt Kiste {wer}")
        soll(inhalt(k) > 0, f"{name}: Kiste enthält {inhalt(k)} Stück")
        soll(anzeige == inhalt(k), f"{name}: Fenster zeigt {anzeige} Stück")
    return f


STEPS = [(7.0, vorher)]
t = 8.0
for n in NAMEN:
    STEPS += [(t, ziel(n)), (t + 0.8, taste("E")), (t + 2.3, e_falls_zu), (t + 3.8, pruefe(n)), (t + 4.0, taste("TAB"))]
    t += 5.5
STEPS.append((t, None))
VORHER = cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients"]))
cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 1})))


def takt(dt):
    if les.is_in_play_in_editor():
        st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            cfg.call_method("SetSectionProperties", (*SEC, VORHER))
            print(f"{TAG} {'PASSED' if not fehler else 'FAILED'} ({len(fehler)} Fehler)")
        return
    when, fn = STEPS[st["i"]]
    if st["t"] < when:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        soll(False, f"Ausnahme: {e}")
        st["i"] = len(STEPS)
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(takt)
print(f"{TAG} gestartet")
