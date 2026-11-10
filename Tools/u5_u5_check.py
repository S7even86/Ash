# U5 u5 Prüfung (10.11. nachts, Mechanik Bruche + Leinenhemd): Play auf der offenen Karte, Welt 0 (Host). Nach 3 s Schulter-Bild
#   u5_bruche.png (Standard: Bruche sichtbar, Körper mit Knie-Maske). Dann Player Armor der Spieler-Komponente: Chest = Ash_Cloth_Linen_Body,
#   Ereignis „ApplyArmor“ direkt (läuft wie nach OnRep) → 2,5 s später: Torso-Modell = SK_AshLinen_Shirt_MH, Körper-Instanz AshMask_Body =
#   T_AshClothMask_LinenShirt, AshMask_Legs = T_AshClothMask_Knee (Bruche), Bild u5_hemd.png. Dann Chest leer → AshMask_Body = White, Torso
#   Standard (Bild u5_ohne.png). Log: ASH-U5-CHECK PASSED | FAILED: …
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u5_check.py" --project Ash --timeout 240
import glob
import os
import shutil
import sys
import time
import unreal

TAG = "ASH-U5-CHECK"
KOOP = "koop" in sys.argv   # u5.11: Gast legt an (Welt 1, Server-RPC), der Wirt (Welt 0) muss das Hemd an der Gast-Figur sehen (PlayNumberOfClients=2)
QA = "H:/ASH/Saved/qa/u5"
SHOTS = "H:/ASH/Saved/Screenshots/WindowsEditor"
HEMD = "Ash_Cloth_Linen_Body"
os.makedirs(QA, exist_ok=True)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft schon")
welt_jetzt = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name()
if not welt_jetzt.startswith("/Game/Ash/World/Maps/L_AshTests"):          # nach der Lobby-Prüfung ist L_AshLobby offen – dort gibt es keine Spielfigur
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        raise RuntimeError(f"{TAG}: offene Kartenänderungen in {welt_jetzt} – nicht gewechselt")
    unreal.EditorLoadingAndSavingUtils.load_map("/Game/Ash/World/Maps/L_AshTests")
cls = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter").generated_class()
st = {"t": 0.0, "phase": "warten", "errs": [], "shots": [], "t0": None, "ts": 0.0}
START = time.time()


def komp(ch, name):
    return next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_name() == name), None)


def eigener(w):
    return next((ch for ch in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if ch.is_locally_controlled()), None)


def pcomp(ch):
    return next((c for c in ch.get_components_by_class(unreal.ActorComponent) if c.get_class().get_name().startswith("BPC_PlayerComponent")), None)


def zustand(ch):
    body = komp(ch, "BodyMesh")
    torso = komp(ch, "Torso")
    mid = body.get_material(0) if body else None
    masken = {}
    if isinstance(mid, unreal.MaterialInstanceDynamic):
        for n in ("AshMask_Body", "AshMask_Legs"):
            t = mid.get_texture_parameter_value(n)
            masken[n] = t.get_name() if t else None
    else:
        masken["mid"] = mid.get_name() if mid else None
    tm = torso.get_skeletal_mesh_asset() if torso else None
    return {"torso": tm.get_name() if tm else None, **masken}


HOSE = "Ash_Cloth_Linen_Legs"


def anlegen(ch, zeile, legs=None):
    pc = pcomp(ch)
    arm = pc.get_editor_property("Player Armor")          # Variable ist nicht von außen setzbar → über das Server-Ereignis (SetWithNotify → OnRep → ApplyArmor)
    import re
    txt = arm.export_text()                              # Feldnamen tragen einen GUID-Anhang (ChestArmor_6_…) → über den Export-Text setzen
    txt2 = re.sub(r'(ChestArmor_[0-9A-F_]+=)"[^"]*"', lambda m: f'{m.group(1)}"{zeile}"', txt)
    if legs is not None:
        txt2 = re.sub(r'(LegsArmor_[0-9A-F_]+=)"[^"]*"', lambda m: f'{m.group(1)}"{legs}"', txt2)
    if txt2 == txt:
        raise RuntimeError(f"ChestArmor im Export nicht gefunden: {txt[:150]}")
    arm.import_text(txt2)
    wie = []
    for name in ("SERVER Apply Armor",):
        try:
            pc.call_method(name, args=(arm,))
            wie.append(name)
        except Exception as e:  # noqa: BLE001
            wie.append(f"{name}: {str(e)[:50]}")
    print(f"{TAG} anlegen {zeile}: {wie} | Player Armor jetzt: {pc.get_editor_property('Player Armor').export_text()[:200]}")


def schuss(w, name):
    unreal.SystemLibrary.execute_console_command(w, "HighResShot 1920x1080")
    st["shots"].append(name)


def kamera_vorn(w, ch, an):
    # Nahbild von vorn (Pflicht fuer Kleidung, Mangel q): Figur auf den Spiegel-Punkt AshT_14_Figur_P (Blick -y) und Sicht auf die feste Kamera
    # AshT_14_Kamera_vorn (Hof 14, Schritt 8); Python kann im Play keine Kamera spawnen. FOV der Kopie auf 40, damit der Rumpf ins Bild passt.
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    if not an:
        pc.set_view_target_with_blend(ch, 0.0)
        return
    punkt = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.TargetPoint) if "AshT_14_Figur_P" in a.get_actor_label()), None)
    kam = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if "AshT_14_Kamera_vorn" in a.get_actor_label()), None)
    if not punkt or not kam:
        st["errs"].append(f"Spiegel-Ecke fehlt (Punkt {bool(punkt)}, Kamera {bool(kam)})")
        return
    ch.set_actor_location_and_rotation(punkt.get_actor_location() + unreal.Vector(0, 0, 90), unreal.Rotator(0.0, 0.0, -90.0), False, True)
    if not KOOP:
        pc.set_control_rotation(unreal.Rotator(0.0, 0.0, -90.0))   # UMPS dreht die Figur nach der Steuer-Rotation; sonst Profil (Bild 03:49)
    kam.camera_component.set_editor_property("field_of_view", 55.0)   # Rumpf und Hose im Bild
    pc.set_view_target_with_blend(kam, 0.0)


def grooms(ch):
    out = []
    for g in ch.get_components_by_class(unreal.GroomComponent):
        ga = g.get_editor_property("groom_asset")
        out.append((ga.get_name() if ga else None, g.is_visible(), g.get_editor_property("owner_no_see")))
    return out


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
    ws = unreal.EditorLevelLibrary.get_pie_worlds(False)
    if not ws or not all(eigener(x) for x in ws) or (KOOP and len(ws) < 2):
        if st["t"] > 90:
            raise RuntimeError("Welt/Spieler nach 90 s nicht bereit")
        return
    w = ws[0]                               # immer Wirt-Welt (Server); Koop: angelegt wird an der Figur des Gastes (Server-Ereignis laeuft dort wirklich auf dem Server)
    if st["t0"] is None:
        st["t0"], st["ts"] = st["t"], st["t"]
    ch = eigener(w)
    if KOOP:                                # Zielfigur = der Gast aus Sicht des Wirts (nicht lokal gesteuert)
        ch = next((c for c in unreal.GameplayStatics.get_all_actors_of_class(w, cls) if not c.is_locally_controlled()), None)
        if ch is None:
            if st["t"] > 90:
                raise RuntimeError("Gast-Figur in der Wirt-Welt nach 90 s nicht da")
            return
    if st["phase"] == "warten" and st["t"] - st["ts"] > 1.0 and not st.get("tp"):
        eigener(w).call_method("Set ViewMode", args=(False, True))      # UMPS startet in der Ich-Sicht -> Schulter-Sicht fuer die Bilder
        st["tp"] = True
    elif st["phase"] == "warten" and st["t"] - st["ts"] > 3.5:
        z = zustand(ch)
        print(f"{TAG} Standard: {z} | Grooms: {grooms(ch)}")
        if not any(v for _, v, _ in grooms(ch)):
            st["errs"].append("Spielfigur ohne sichtbares Haar (Mangel s)")
        schuss(w, "bruche")
        kamera_vorn(w, ch, True)
        st["phase"], st["ts"] = "bruche_vorn", st["t"]
    elif st["phase"] == "bruche_vorn" and st["t"] - st["ts"] > 1.0:
        schuss(w, "bruche_vorn")
        st["ganz"] = ("bruche_ganz", "anlegen")                      # Mangel av: dazu ein Ganzkörperbild (Blickfeld 80) je Stück
        st["phase"], st["ts"] = "ganz_fov", st["t"]
    elif st["phase"] == "anlegen" and st["t"] - st["ts"] > 0.6:
        anlegen(ch, HEMD)
        st["phase"], st["ts"] = "hemd", st["t"]
    elif st["phase"] == "hemd" and st["t"] - st["ts"] > 4.0:
        z = zustand(ch)
        print(f"{TAG} Hemd: {z}")
        if KOOP:
            gast = eigener(ws[-1]) if len(ws) > 1 else None
            zg = zustand(gast) if gast else None
            print(f"{TAG} Koop: Wirt sieht am Gast {z} | Gast sieht an sich {zg}")
            if not zg or zg.get("torso") != "SK_AshLinen_Shirt_MH":
                st["errs"].append(f"Gast sieht an sich Torso {zg.get('torso') if zg else None}")
            if zg and zg.get("AshMask_Body") != "T_AshClothMask_LinenShirt":
                st["errs"].append(f"Gast sieht an sich AshMask_Body {zg.get('AshMask_Body')}")
            schuss(ws[-1], "gast_eigen")        # Bild aus dem Gast-Fenster (zweiter Spieler)
        if z.get("torso") != "SK_AshLinen_Shirt_MH":
            st["errs"].append(f"Torso {z.get('torso')} statt SK_AshLinen_Shirt_MH")
        if z.get("AshMask_Body") != "T_AshClothMask_LinenShirt":
            st["errs"].append(f"AshMask_Body {z.get('AshMask_Body')} statt T_AshClothMask_LinenShirt")
        if z.get("AshMask_Legs") != "T_AshClothMask_Knee":
            st["errs"].append(f"AshMask_Legs {z.get('AshMask_Legs')} statt T_AshClothMask_Knee (Bruche)")
        schuss(w, "hemd_vorn")
        st["ganz"] = ("hemd_ganz", "hose")                      # Mangel av: dazu ein Ganzkörperbild (Blickfeld 80) je Stück
        st["phase"], st["ts"] = "ganz_fov", st["t"]
    elif st["phase"] == "hose" and st["t"] - st["ts"] > 1.0:
        anlegen(ch, HEMD, legs=HOSE)
        st["phase"], st["ts"] = "hose_bild", st["t"]
    elif st["phase"] == "hose_bild" and st["t"] - st["ts"] > 4.0:
        z = zustand(ch)
        bottom = komp(ch, "Bottom")
        bm = bottom.get_skeletal_mesh_asset().get_name() if bottom and bottom.get_skeletal_mesh_asset() else None
        print(f"{TAG} Hose: {z} | Bottom {bm}")
        if bm != "SK_AshLinen_Pants_MH":
            st["errs"].append(f"Bottom {bm} statt SK_AshLinen_Pants_MH (Bruche-Wechsel)")
        if z.get("AshMask_Legs") != "T_AshClothMask_LinenPants":
            st["errs"].append(f"AshMask_Legs {z.get('AshMask_Legs')} statt T_AshClothMask_LinenPants")
        schuss(w, "hose_vorn")
        st["ganz"] = ("hose_ganz", "ablegen")                      # Mangel av: dazu ein Ganzkörperbild (Blickfeld 80) je Stück
        st["phase"], st["ts"] = "ganz_fov", st["t"]
    elif st["phase"] == "ablegen" and st["t"] - st["ts"] > 1.0:
        anlegen(ch, "None", legs="None")
        st["phase"], st["ts"] = "ohne", st["t"]
    elif st["phase"] == "ohne" and st["t"] - st["ts"] > 4.0:
        z = zustand(ch)
        bottom = komp(ch, "Bottom")
        bm = bottom.get_skeletal_mesh_asset().get_name() if bottom and bottom.get_skeletal_mesh_asset() else None
        print(f"{TAG} ohne: {z} | Bottom {bm}")
        if z.get("torso") == "SK_AshLinen_Shirt_MH":
            st["errs"].append("Torso nach dem Ablegen noch das Hemd")
        if z.get("AshMask_Body") != "T_AshClothMask_White":
            st["errs"].append(f"AshMask_Body nach dem Ablegen {z.get('AshMask_Body')} statt White")
        if z.get("AshMask_Legs") != "T_AshClothMask_Knee":
            st["errs"].append(f"AshMask_Legs nach dem Ablegen {z.get('AshMask_Legs')} statt Knee")
        schuss(w, "ohne_vorn")
        st["ganz"] = ("ohne_ganz", "schluss")                      # Mangel av: dazu ein Ganzkörperbild (Blickfeld 80) je Stück
        st["phase"], st["ts"] = "ganz_fov", st["t"]
    elif st["phase"] == "ganz_fov" and st["t"] - st["ts"] > 0.4:
        kam = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if "AshT_14_Kamera_vorn" in a.get_actor_label()), None)
        if kam:
            st["kam_rot"] = kam.get_actor_rotation()
            huefte = ch.get_actor_location()                                   # Blick auf die Hüfte, Blickfeld 85: Kopf bis Füße (Bild 06:07 endete am Oberschenkel)
            kam.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(kam.get_actor_location(), huefte), False)
            kam.camera_component.set_editor_property("field_of_view", 85.0)
        st["phase"], st["ts"] = "ganz_bild", st["t"]
    elif st["phase"] == "ganz_bild" and st["t"] - st["ts"] > 0.8:
        name, nxt = st["ganz"]
        kam = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if "AshT_14_Kamera_vorn" in a.get_actor_label()), None)
        pcm = unreal.GameplayStatics.get_player_controller(w, 0).player_camera_manager
        print(f"{TAG} ganz {name}: Sicht-FOV {round(pcm.get_fov_angle(), 1)}, Neigung {round(pcm.get_camera_rotation().pitch, 1)}, Kamera {bool(kam)}")
        schuss(w, name)
        kam = next((a for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.CameraActor) if "AshT_14_Kamera_vorn" in a.get_actor_label()), None)
        if kam:
            kam.camera_component.set_editor_property("field_of_view", 55.0)
            if st.get("kam_rot"):
                kam.set_actor_rotation(st["kam_rot"], False)
        st["phase"], st["ts"] = nxt, st["t"]
    elif st["phase"] == "schluss" and st["t"] - st["ts"] > 1.5:
        kamera_vorn(w, ch, False)
        dateien = sorted((f for f in glob.glob(f"{SHOTS}/HighresScreenshot*.png") if os.path.getmtime(f) > START), key=os.path.getmtime)[-len(st["shots"]):]
        for f, n in zip(dateien, st["shots"]):
            shutil.copy2(f, f"{QA}/u5_{'koop_' if KOOP else ''}{n}.png")
            print(f"{TAG} Bild {QA}/u5_{'koop_' if KOOP else ''}{n}.png")
        print(f"{TAG} " + ("PASSED" if not st["errs"] else "FAILED: " + " | ".join(st["errs"])))
        st["phase"] = "ende"
        les.editor_request_end_play()


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
