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


def anlegen(ch, zeile):
    pc = pcomp(ch)
    arm = pc.get_editor_property("Player Armor")          # Variable ist nicht von außen setzbar → über das Server-Ereignis (SetWithNotify → OnRep → ApplyArmor)
    import re
    txt = arm.export_text()                              # Feldnamen tragen einen GUID-Anhang (ChestArmor_6_…) → über den Export-Text setzen
    txt2 = re.sub(r'(ChestArmor_[0-9A-F_]+=)"[^"]*"', lambda m: f'{m.group(1)}"{zeile}"', txt)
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
    w = ws[-1] if KOOP else ws[0]          # Koop: Gast-Welt steuert, gemessen wird zusätzlich in der Wirt-Welt
    if st["t0"] is None:
        st["t0"], st["ts"] = st["t"], st["t"]
    ch = eigener(w)
    if st["phase"] == "warten" and st["t"] - st["ts"] > 1.0 and not st.get("tp"):
        ch.call_method("Set ViewMode", args=(False, True))      # UMPS startet in der Ich-Sicht → Schulter-Sicht für die Bilder
        st["tp"] = True
    elif st["phase"] == "warten" and st["t"] - st["ts"] > 3.5:
        z = zustand(ch)
        print(f"{TAG} Standard: {z}")
        schuss(w, "bruche")
        st["phase"], st["ts"] = "anlegen", st["t"]
    elif st["phase"] == "anlegen" and st["t"] - st["ts"] > 0.6:
        anlegen(ch, HEMD)
        st["phase"], st["ts"] = "hemd", st["t"]
    elif st["phase"] == "hemd" and st["t"] - st["ts"] > 4.0:
        z = zustand(ch)
        print(f"{TAG} Hemd: {z}")
        if KOOP:
            fremd = next((c for c in unreal.GameplayStatics.get_all_actors_of_class(ws[0], cls) if not c.is_locally_controlled()), None)
            zf = zustand(fremd) if fremd else None
            print(f"{TAG} Koop, Wirt sieht Gast: {zf}")
            if not zf or zf.get("torso") != "SK_AshLinen_Shirt_MH":
                st["errs"].append(f"Wirt sieht am Gast Torso {zf.get('torso') if zf else None}")
            if zf and zf.get("AshMask_Body") != "T_AshClothMask_LinenShirt":
                st["errs"].append(f"Wirt sieht am Gast AshMask_Body {zf.get('AshMask_Body')}")
        if z.get("torso") != "SK_AshLinen_Shirt_MH":
            st["errs"].append(f"Torso {z.get('torso')} statt SK_AshLinen_Shirt_MH")
        if z.get("AshMask_Body") != "T_AshClothMask_LinenShirt":
            st["errs"].append(f"AshMask_Body {z.get('AshMask_Body')} statt T_AshClothMask_LinenShirt")
        if z.get("AshMask_Legs") != "T_AshClothMask_Knee":
            st["errs"].append(f"AshMask_Legs {z.get('AshMask_Legs')} statt T_AshClothMask_Knee (Bruche)")
        schuss(w, "hemd")
        st["phase"], st["ts"] = "ablegen", st["t"]
    elif st["phase"] == "ablegen" and st["t"] - st["ts"] > 0.6:
        anlegen(ch, "None")
        st["phase"], st["ts"] = "ohne", st["t"]
    elif st["phase"] == "ohne" and st["t"] - st["ts"] > 2.5:
        z = zustand(ch)
        print(f"{TAG} ohne: {z}")
        if z.get("torso") == "SK_AshLinen_Shirt_MH":
            st["errs"].append("Torso nach dem Ablegen noch das Hemd")
        if z.get("AshMask_Body") != "T_AshClothMask_White":
            st["errs"].append(f"AshMask_Body nach dem Ablegen {z.get('AshMask_Body')} statt White")
        schuss(w, "ohne")
        st["phase"], st["ts"] = "schluss", st["t"]
    elif st["phase"] == "schluss" and st["t"] - st["ts"] > 1.5:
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
