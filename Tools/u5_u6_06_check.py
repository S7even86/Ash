# U5 u6.3/u6.4 Prüfung (10.11. nachts): Spielstand-Weg des Aussehen-Codes. Lauf 1 (L_AshTests): Code B an der eigenen Spielfigur anwenden und
# FigurSpeichern. Lauf 2: neues Play, FigurLaden muss (über Update Customization) Code B wiederherstellen – Gesicht K2, Haar Layered; Nahbild
# von vorn an der Spiegel-Ecke (u6_06_geladen.png). Danach Code A (Vorgabe, alles 0) zurückschreiben, damit der Spielstand sauber bleibt.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u6_06_check.py" --project Ash --timeout 60   (Ergebnis im Log: ASH-U6-06-CHECK PASSED|FAILED)
import glob
import os
import shutil
import time
import unreal

TAG = "ASH-U6-06-CHECK"
QA = "H:/ASH/Saved/qa/u5"
SHOTS = "H:/ASH/Saved/Screenshots/WindowsEditor"
import sys
K3 = "k3" in sys.argv                                                  # Aufruf "… u5_u6_06_check.py k3": Kopf 3 mit Haar und Material (Frage 11a Beleg)
CODE_B = ([2] if K3 else [1]) + [3, 5, 4, 3, 1, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]      # wie u5_u6_05c_check: K2 (oder K3), Haut 4, Haar Layered, Bart Full, Brauen Dense
KOPF = "K3" if K3 else "K2"
CODE_A = [0] * 18
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
welt_jetzt = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
if not welt_jetzt.startswith("/Game/Ash/World/Maps/L_AshTests"):
    print(f"{TAG} lade L_AshTests (offen war {welt_jetzt})")
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshTests")
cls = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()
st = {"t": 0.0, "ts": 0.0, "phase": "warten1", "errs": [], "shots": [], "lauf": 1}
START = time.time()


def eigener(w):
    return next((ch for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if ch.is_locally_controlled()), None)


def komp(ch, name):
    return next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def zustand(ch):
    ac = komp(ch, "AshFigur")
    face = next((c for c in ch.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_skeletal_mesh_asset() and "FaceMesh" in c.get_skeletal_mesh_asset().get_name()), None)
    grooms = [g.get_editor_property("groom_asset").get_name() for g in ch.get_components_by_class(unreal.GroomComponent) if g.get_editor_property("groom_asset")]
    return {"code": list(ac.get_editor_property("AshFigurCode")) if ac else None,
            "face": face.get_skeletal_mesh_asset().get_name() if face else None, "grooms": grooms}


def kamera_vorn(w, ch):
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    punkt = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.TargetPoint) if "AshT_14_Figur_P" in a.get_actor_label()), None)
    kam = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if "AshT_14_Kamera_vorn" in a.get_actor_label()), None)
    if not punkt or not kam:
        st["errs"].append("Spiegel-Ecke fehlt")
        return
    ch.set_actor_location_and_rotation(punkt.get_actor_location() + unreal.Vector(0, 0, 90), unreal.Rotator(0.0, 0.0, -90.0), False, True)
    pc.set_control_rotation(unreal.Rotator(0.0, 0.0, -90.0))
    kam.camera_component.set_editor_property("field_of_view", 30.0)
    pc.set_view_target_with_blend(kam, 0.0)


def tick(dt):
    try:
        innen(dt)
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: Fehler im Prüf-Tick: {e.__class__.__name__}: {e}")
        st["phase"] = "ende"
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


def innen(dt):
    st["t"] += dt
    if st["phase"] == "ende":
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    if st["phase"] == "zwischen":                                   # Lauf 1 beendet → Lauf 2 starten
        if not les.is_in_play_in_editor() and st["t"] - st["ts"] > 3.0:
            st["lauf"] = 2
            st["phase"], st["ts"], st["t"] = "warten1", 0.0, 0.0
            les.editor_request_begin_play()
        return
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
    if not ws or not eigener(ws[0]):
        if st["t"] > 90:
            raise RuntimeError("Welt/Spieler nach 90 s nicht bereit")
        return
    w = ws[0]
    ch = eigener(w)
    ac = komp(ch, "AshFigur")
    if st["phase"] == "warten1" and st["t"] > 6.0:
        if st["lauf"] == 1:
            if not ac:
                raise RuntimeError("Bauteil AshFigur fehlt an der Spielfigur")
            try:
                bfl = next(a for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "Blueprint"), True) if str(a.asset_name) == "BFL_SavingSystem")
                slot = unreal.get_default_object(unreal.load_asset(str(bfl.package_name)).generated_class()).call_method("GetCustomizationSaveSlotName")
            except Exception as e:  # noqa: BLE001
                slot = f"? ({e.__class__.__name__})"
            print(f"{TAG} Lauf 1 vorher: {zustand(ch)} | Slot {slot}")
            ac.call_method("FigurAnwenden", args=(CODE_B,))
            ac.call_method("FigurSpeichern")
            st["phase"], st["ts"] = "gespeichert", st["t"]
        else:
            z = zustand(ch)
            print(f"{TAG} Lauf 2 nach dem Laden: {z}")
            if z["code"] != CODE_B:
                ac.call_method("FigurLaden")                                   # Unterscheidung: Ladeweg kaputt oder nur der Einhängepunkt zu früh (vor dem Besitz)?
                st["phase"], st["ts"] = "hand", st["t"]
                return
            st["phase"], st["ts"] = "bild_vor", st["t"]
    elif st["phase"] == "hand" and st["t"] - st["ts"] > 1.5:
        z = zustand(ch)
        print(f"{TAG} Lauf 2 nach Handaufruf FigurLaden: {z}")
        if z["code"] == CODE_B:
            st["errs"].append("Lauf 2: FigurLaden läuft nicht von selbst (Einhängepunkt in Update Customization zu früh, Handaufruf lädt richtig)")
        else:
            st["errs"].append(f"Lauf 2: Code {z['code']} statt {CODE_B} auch nach Handaufruf (Ladeweg/Spielstand)")
        st["phase"], st["ts"] = "bild_vor", st["t"]
    elif st["phase"] == "bild_vor":
        z = zustand(ch)
        if not z["face"] or KOPF not in z["face"]:
            st["errs"].append(f"Lauf 2: Gesicht {z['face']} statt {KOPF}")
        if K3 and not any("_K3" in g for g in z["grooms"]):
            st["errs"].append(f"Lauf 2: keine K3-Grooms an der Figur: {z['grooms']}")
        ch.call_method("Set ViewMode", args=(False, True))
        kamera_vorn(w, ch)
        st["phase"], st["ts"] = "bild", st["t"]
    elif st["phase"] == "gespeichert" and st["t"] - st["ts"] > 1.5:
        print(f"{TAG} Lauf 1 gespeichert: {zustand(ch)}")
        st["phase"], st["ts"] = "zwischen", st["t"]
        les.editor_request_end_play()
    elif st["phase"] == "bild" and st["t"] - st["ts"] > 2.5:
        unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080")
        st["shots"].append("geladen")
        st["phase"], st["ts"] = "zuruecksetzen", st["t"]
    elif st["phase"] == "zuruecksetzen" and st["t"] - st["ts"] > 2.0:
        ac.call_method("FigurAnwenden", args=(CODE_A,))
        ac.call_method("FigurSpeichern")
        st["phase"], st["ts"] = "schluss", st["t"]
    elif st["phase"] == "schluss" and st["t"] - st["ts"] > 1.5:
        print(f"{TAG} zurückgesetzt: {zustand(ch)}")
        dateien = sorted((f for f in glob.glob(f"{SHOTS}/HighresScreenshot*.png") if os.path.getmtime(f) > START), key=os.path.getmtime)[-len(st["shots"]):]
        for f, n in zip(dateien, st["shots"]):
            shutil.copy2(f, f"{QA}/u6_06_{n}{'_k3' if K3 else ''}.png")
            print(f"{TAG} Bild {QA}/u6_06_{n}{'_k3' if K3 else ''}.png")
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))
        st["phase"] = "ende"
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
