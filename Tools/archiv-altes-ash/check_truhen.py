# Prüfung der drei Truhen (Kapitel 16, 31.10.) im Koop: Gast geht auf der Testkarte V2 vor jede Truhe, öffnet sie mit E und schließt sie mit Tab.
# Das Kisten-Fenster muss aufgehen und so viele Fächer zeigen, wie die Truhe haben soll (klein 10, mittel 20, groß 40); das Standmodell ist sichtbar.
# Urteil: ASH-TRUHENCHECK PASSED / FAILED (n Fehler). Aufruf: bash Tools/run_check_tasten.sh Tools/check_truhen.py ASH-TRUHENCHECK   (L_AshTests_V2 offen, kein Play)
# Hilfen und Ablauf wie Tools/check_kisten_koop.py: Python-Netz-Ereignisse laufen im Editor nur am Ort, darum echte Tasten über „TASTE E“.
import json
import math

import unreal

TAG = "ASH-TRUHENCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
B = "/Game/EasySurvivalRPG/Blueprints/"
PMC = unreal.load_asset(B + "Components/BP_PlayerManagerComponent").generated_class()
ICC = unreal.load_asset(B + "Components/BP_InteractionComponent").generated_class()
SOLL = {"V2_Truhe_Gross": 40, "V2_Truhe_Mittel": 20, "V2_Truhe_Klein": 10}
fehler = []
st = {"t": 0.0, "i": 0}


def soll(ok, text):
    print(f"{TAG} {'OK' if ok else 'FEHLER'} {text}")
    if not ok:
        fehler.append(text)


def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def truhe(w, label):
    return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == label)


def gast_pc(w):
    return next(p for p in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.PlayerController) if p.is_local_controller() == (w == welten()[1]))


def faecher():   # Fächer im Kisten-Fenster des Gasts; None = kein Fenster offen
    hud = gast_pc(welten()[1]).get_components_by_class(PMC)[0].get_editor_property("HUD").get_editor_property("HUD")
    w = hud.get_editor_property("LootContainerWidget")
    if not (w and hud.get_editor_property("ContainerIsOpen")):
        return None
    return len(w.get_editor_property("ItemSlotsBox").get_editor_property("ItemSlots"))


def ziel(label):   # Gast vor die Vorderseite (+y) stellen, Blick auf die Truhenmitte
    def f():
        s, g = welten()
        t = truhe(s, label)
        sm = t.get_component_by_class(unreal.StaticMeshComponent)
        b = sm.static_mesh.get_bounding_box()      # Hülle des Modells; die des Akteurs enthält das Editor-Symbol
        boden = t.get_actor_location()
        mitte, ext = unreal.Vector(boden.x, boden.y, boden.z + (b.max.z - b.min.z) / 2), unreal.Vector((b.max.x - b.min.x) / 2, (b.max.y - b.min.y) / 2, (b.max.z - b.min.z) / 2)
        st["mitte"] = mitte
        ort = unreal.Vector(mitte.x, mitte.y + ext.y + 130, mitte.z - ext.z + 95)
        blick = unreal.MathLibrary.find_look_at_rotation(ort + unreal.Vector(0, 0, 65), mitte)
        for w in (s, g):
            pc = gast_pc(w)
            pc.get_controlled_pawn().set_actor_location(ort, False, True)
            pc.set_control_rotation(blick)
        soll(sm.static_mesh is not None and sm.is_visible(), f"{label}: Standmodell sichtbar ({sm.static_mesh.get_name() if sm.static_mesh else None})")
    return f


def taste(name):
    def f():
        ic = gast_pc(welten()[1]).get_components_by_class(ICC)[0]
        z = ic.get_editor_property("TargetActor")
        print(f"{TAG} Gast zielt auf {z.get_actor_label() if z else None}")
        print(f"{TAG} TASTE {name}")
    return f


def nachzielen():   # die Zielsuche schießt von der Kamera, und die sitzt hinter und über der Figur
    for w in welten():
        pc = gast_pc(w)
        if pc.is_local_controller():
            pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(pc.player_camera_manager.get_camera_location(), st["mitte"]))


def e_falls_zu():
    if faecher() is None:
        print(f"{TAG} TASTE E")


def tab_falls_offen():   # Tab ohne offenes Fenster würde das Inventar öffnen und das nächste E schlucken
    if faecher() is not None:
        print(f"{TAG} TASTE TAB")


def pruefe(label):
    return lambda: soll(faecher() == SOLL[label], f"{label}: Fenster zeigt {faecher()} Fächer, soll {SOLL[label]}")


erste = next(iter(SOLL))   # der erste Tastendruck nach dem Start kommt im Gast-Fenster nicht an: einmal ohne Urteil vorweg
STEPS = [(16.0, ziel(erste)), (16.4, nachzielen), (17.0, taste("E")), (19.0, tab_falls_offen)]
t0 = 20.5
for label in SOLL:
    STEPS += [(t0, ziel(label)), (t0 + 0.4, nachzielen), (t0 + 0.8, nachzielen), (t0 + 1.0, taste("E")), (t0 + 2.3, e_falls_zu), (t0 + 3.8, pruefe(label)), (t0 + 4.0, tab_falls_offen)]
    t0 += 5.5
STEPS.append((t0, None))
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
