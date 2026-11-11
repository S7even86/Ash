# Prüfung Kleiderpuppe (Kapitel 16, 31.10.) im Koop: Die Puppe V2_Puppe_Wolle trägt ihr Woll-Set beim Wirt und beim Gast (Kleidungsteile haben ein Modell), die leere trägt nichts.
# Dazu ein Nahbild von vorn. Urteil: ASH-PUPPENCHECK PASSED / FAILED (n Fehler). Aufruf: bash Tools/run_check.sh Tools/check_puppe.py ASH-PUPPENCHECK   (L_AshTests_V2 offen, kein Play)
import json

import unreal

TAG = "ASH-PUPPENCHECK"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
SEC = ("Editor", "LevelEditor", "PlayIn")
fehler = []
st = {"t": 0.0, "i": 0}


def soll(ok, text):
    print(f"{TAG} {'OK' if ok else 'FEHLER'} {text}")
    if not ok:
        fehler.append(text)


def welten():   # [Server, Gast]
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)


def puppe(w, label):
    return next(a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Actor) if a.get_actor_label() == label)


def teile(a):
    return {c.get_name(): (c.get_editor_property("skeletal_mesh_asset").get_name() if c.get_editor_property("skeletal_mesh_asset") else None)
            for c in a.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name().startswith("AshCloth_")}


def pruefen():
    for n, w in enumerate(welten()):
        wer = "Wirt" if n == 0 else "Gast"
        a = puppe(w, "V2_Puppe_Wolle")
        t = teile(a)
        ac = next(c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_name().startswith("AC_AshPuppe"))
        print(f"{TAG} {wer}: Zeilen {len(ac.get_editor_property('Zeilen'))}, Modelle {len(ac.get_editor_property('Modelle'))}, IdBody {ac.get_editor_property('IdBody')}, Aktor repliziert {a.get_editor_property('replicates')}")
        eq = next(c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_name() == "EquipmentComponent")
        print(f"{TAG} {wer}: Built {a.get_editor_property(chr(66) + 'uilt')}, Vorgabe {a.get_editor_property('EquipmentPresetHandle').row_name}, Bereit {ac.get_editor_property('Bereit')}, RepIdBody {ac.get_editor_property('RepIdBody')}, Fächer {len(eq.get_editor_property('Items'))}, Inhalt {[str(i.export_text())[:90] for i in eq.get_editor_property('Items')][:3]}")
        soll(sum(1 for v in t.values() if v) >= 3, f"{wer}: Wollpuppe trägt {t}")
        l = teile(puppe(w, "V2_Puppe_Leer"))
        soll(not any(l.values()), f"{wer}: leere Puppe trägt {[v for v in l.values() if v]}")


def hinstellen():   # Wirt vor die Wollpuppe, Kamera schaut auf die Brust
    s = welten()[0]
    a = puppe(s, "V2_Puppe_Wolle")
    pc = next(p for p in unreal.GameplayStatics.get_all_actors_of_class(s, unreal.PlayerController) if p.is_local_controller())
    ort = a.get_actor_location() + a.get_actor_right_vector() * 45 + unreal.Vector(0, 0, 95)   # Vorderseite: lokal +y
    pc.get_controlled_pawn().set_actor_location(ort, False, True)
    pc.get_controlled_pawn().set_actor_hidden_in_game(True)
    pc.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(ort + unreal.Vector(0, 0, 50), a.get_actor_location() + unreal.Vector(0, 0, 110)))
    st["pc"] = pc
    g = next(p for p in unreal.GameplayStatics.get_all_actors_of_class(s, unreal.PlayerController) if not p.is_local_controller())
    print(f"{TAG} Abstand Gast zur Puppe {(g.get_controlled_pawn().get_actor_location() - a.get_actor_location()).length():.0f} cm")
    g.get_controlled_pawn().set_actor_location(ort + a.get_actor_forward_vector() * 600, False, True)   # Gast steht auch dort
    print(f"{TAG} Bauteil repliziert beim Wirt {next(c for c in a.get_components_by_class(unreal.ActorComponent) if c.get_name().startswith('AC_AshPuppe')).get_editor_property('replicates')}")
    st["ziel"] = a.get_actor_location() + unreal.Vector(0, 0, 110)


def nachzielen():
    st["pc"].set_control_rotation(unreal.MathLibrary.find_look_at_rotation(st["pc"].player_camera_manager.get_camera_location(), st["ziel"]))


def bild():
    unreal.AutomationLibrary.take_high_res_screenshot(1200, 900, "puppe_wolle.png")


STEPS = [(14.5, hinstellen), (15.0, nachzielen), (15.5, nachzielen), (17.0, bild), (22.0, pruefen), (23.0, None)]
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
