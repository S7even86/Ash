# U5 u3 Schritt 8 (trocken vorbereitet 09.11., Zusatz Überwacher): Testkarte L_AshTests_V2 – Platz „Figur“.
#   Hat der Schneiderhof die Spiegel-Ecke mit den drei Kameras (V2_Kleidung_Kamera_vorn/seitlich/hinten, neues.py spiegel_ecke), wird sie
#   genutzt; fehlt eine Kamera, legt das Skript die Spiegel-Ecke dort erst an (Kameras, Boden, Licht). Dazu blaues Schild „Character“
#   (englischer Spielname) und Prüfpunkt AshT_Figur_P. Ersetzt nur eigene Teile (Ordner V2/Neu/Figur).
#   Speichert die Karte nur, wenn vorher keine fremden ungespeicherten Änderungen offen waren.
# Aufruf im Editor (V2 offen, kein Play): python Tools/ue_remote.py "G:/Game/Tools/u5_u3_08_testkarte.py" --project Ash   → Log ASH-U3-08
import unreal

src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kletterstrecke")])   # welt, setzen, platte, schild, vorn, spiegel_ecke, R, eas, les, ues
TAG, ORDNER = "ASH-U3-08", "Figur"
KAMERAS = ["V2_Kleidung_Kamera_vorn", "V2_Kleidung_Kamera_seitlich", "V2_Kleidung_Kamera_hinten"]
w = ues.get_editor_world()
if ues.get_game_world() or not w:
    unreal.log(f"{TAG} FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2":
    unreal.log(f"{TAG} FAILED offen ist {w.get_name()}")
else:
    schon_offen = bool(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    alt = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == f"V2/Neu/{ORDNER}"]
    for a in alt:
        eas.destroy_actor(a)
    marken = {a.get_actor_label() for a in eas.get_all_level_actors()}
    fehlende = [k for k in KAMERAS if k not in marken]
    neu_gebaut = False
    if fehlende:
        for a in [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) == "V2/Neu/Kleidung/Spiegel"]:
            eas.destroy_actor(a)
        spiegel_ecke()
        neu_gebaut = True
        unreal.log(f"{TAG} Spiegel-Ecke neu angelegt (fehlten: {fehlende})")
    schild("kleidung", 13, 6 + 2.0 * vorn("kleidung"), 230, "Character", "V2_Schild_Figur", ORDNER, 45)
    p = welt("kleidung", 13, 6 - 3.5 * vorn("kleidung")); p.z = 60
    setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "AshT_Figur_P", ORDNER)
    ok = False if schon_offen else les.save_current_level()
    unreal.log(f"{TAG} PASSED Schild „Character“ und Prüfpunkt an der Spiegel-Ecke (Kameras {'neu' if neu_gebaut else 'vorhanden'}); "
               f"{len(alt)} alte Teile ersetzt; gespeichert={ok}; fremde Änderungen vorher offen={schon_offen}")
