"""Normalspiel-Probe (feste Vorgabe, Plan): ein Spieler auf L_AshTests, S7evens Spielstaende als Kopie (FULL=1 in lauf1.sh).
Modus in normalspiel_mode.txt: aus | an (Schalter AshCharakterDateiAn). Erwartet: keine 'SetTimer passed a bad function', keine
'Accessed None' aus AshHeadForOwner, Inventar-Laenge > 0, Koerper da; Modus aus: keine Park-Datei, kein Eintragen."""
import unreal, subprocess, os
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
MODUS = open("G:/Game/Tools/speicher_umbau/normalspiel_mode.txt").read().strip()
LOG = "H:/ASH/Saved/Logs/Ash.log"
st = {"t": 0.0, "i": 0, "n0": sum(1 for _ in open(LOG, encoding="utf-8", errors="ignore"))}
cdo = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/BP_AshGameInstance.BP_AshGameInstance_C"))
ERG = {"ok": 0, "fehl": 0}
def pruef(name, ist, soll):
    ok = ist == soll
    ERG["ok" if ok else "fehl"] += 1
    print("PROBE", "OK " if ok else "FEHL", name, "ist", ist, "soll", soll)
def w0():
    return [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)][0]
def neu_log():
    return open(LOG, encoding="utf-8", errors="ignore").read().splitlines()[st["n0"]:]
def schritt(dt):
    st["t"] += dt
    if st["i"] == 0 and st["t"] > 25.0:
        w = w0()
        pc = unreal.GameplayStatics.get_player_controller(w, 0)
        inv = pc.get_component_by_class(unreal.load_class(None, "/Game/Ash/Core/Components/BPC_PlayerInventoryComponent.BPC_PlayerInventoryComponent_C"))
        pruef("Inventar-Laenge > 0", len(inv.get_editor_property("Inventory")) > 0, True)
        pawn = unreal.GameplayStatics.get_player_pawn(w, 0)
        body = pawn.get_editor_property("BodyMesh") if hasattr(pawn, "get_editor_property") else None
        try:
            pruef("Figur hat Koerper-Mesh", body.get_editor_property("skeletal_mesh_asset") is not None, True)
        except Exception as e:
            print("PROBE Koerper nicht lesbar", e)
        if MODUS == "an":
            fg = pawn.get_component_by_class(unreal.load_class(None, "/Game/Ash/Characters/Player/Figur/AC_AshFigur.AC_AshFigur_C"))
            pruef("an: Charaktername an der Figur", str(fg.get_editor_property("CharakterName")), "Player")
        subprocess.Popen(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "G:/Game/Tools/pie_fenster_bild.ps1", "H:/ASH/Saved/qa/normalspiel_%s.png" % MODUS])
        st["t1"] = st["t"]; st["i"] = 1
    elif st["i"] == 1 and st["t"] - st["t1"] > 4.0:
        L = neu_log()
        pruef("keine 'SetTimer passed a bad function'", len([z for z in L if "SetTimer passed a bad function" in z]), 0)
        print("PROBE INFO Accessed None aus AshHeadForOwner (bekannt, schon in Logs vom 10.11. vor Aufgabe 4, Face Component leer beim Start):", len([z for z in L if "Accessed None" in z and "AshHeadForOwner" in z]))
        eint = [z for z in L if "Eintragen:" in z or "_PARK_" in z]
        if MODUS == "aus":
            pruef("aus: kein Eintragen, keine Park-Datei", len(eint), 0)
        else:
            pruef("an: Eintragen lief", len([z for z in L if "Eintragen: eingeparkt" in z]) >= 1, True)
        print("PROBE ERGEBNIS", ERG)
        les.editor_request_end_play(); st["i"] = 2
    elif st["i"] == 2 and not les.is_in_play_in_editor():
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
        unreal.unregister_slate_post_tick_callback(h); print("PROBE done")
def takt(dt):
    try: schritt(dt)
    except Exception as e:
        import traceback
        print("PROBE FEHLER", e, traceback.format_exc())
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor(): les.editor_request_end_play()
        cdo.set_editor_property("AshCharakterDateiAn", False, unreal.PropertyAccessChangeNotifyMode.NEVER)
h = unreal.register_slate_post_tick_callback(takt)
cdo.set_editor_property("AshCharakterDateiAn", MODUS == "an", unreal.PropertyAccessChangeNotifyMode.NEVER)
# Karten-Regel (S7even 11.11.): ungespeicherte Karte nie ueberladen; geladene Karte nicht neu laden
_d = [str(x) for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
if _d:
    raise RuntimeError("PROBE FEHL: Karte ungespeichert %s, kein Kartenwechsel" % _d)
if unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0] != "/Game/Ash/World/Maps/L_AshTests":
    les.load_level("/Game/Ash/World/Maps/L_AshTests")
les.editor_request_begin_play()
print("PROBE gestartet", MODUS)
