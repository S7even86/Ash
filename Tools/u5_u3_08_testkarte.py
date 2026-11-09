# U5 u3 Schritt 8 (trocken vorbereitet 09.11.): Testkarte L_AshTests_V2 – Platz „Figur“ an der vorhandenen Spiegel-Ecke des Schneiderhofs
# (Kameras vorn/seitlich/hinten und Licht gibt es dort seit Kapitel 16, Tools/testkarte_v2/neues.py spiegel_ecke): blaues Schild „Figur“
# und Prüfpunkt AshT_Figur_P. Kein eigener Hof (Vorschlag, Plan sagt „neben Platz 1“; Entscheidung Überwacher).
# Ersetzt nur eigene Teile (Ordner V2/Neu/Figur). Speichert die Karte nur, wenn vorher keine fremden ungespeicherten Änderungen offen waren.
# Aufruf im Editor (V2 offen, kein Play): python Tools/ue_remote.py "G:/Game/Tools/u5_u3_08_testkarte.py" --project Ash   → Log ASH-U3-08
import unreal

src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])   # welt, setzen, schild, vorn, R, eas, les, ues
TAG, ORDNER = "ASH-U3-08", "Figur"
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
    spiegel = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "V2_Kleidung_Spiegel"]
    if not spiegel:
        unreal.log(f"{TAG} FAILED Spiegel-Ecke (V2_Kleidung_Spiegel) fehlt – erst neues.py spiegel_ecke")
    else:
        schild("kleidung", 13, 6 + 2.0 * vorn("kleidung"), 230, "Figur", "V2_Schild_Figur", ORDNER, 45)
        p = welt("kleidung", 13, 6 - 3.5 * vorn("kleidung")); p.z = 60
        setzen(eas.spawn_actor_from_class(unreal.TargetPoint, p, unreal.Rotator(0, 0, 0)), "AshT_Figur_P", ORDNER)
        ok = False if schon_offen else les.save_current_level()
        unreal.log(f"{TAG} PASSED Schild und Prüfpunkt an der Spiegel-Ecke; {len(alt)} alte Teile ersetzt; gespeichert={ok}; fremde Änderungen vorher offen={schon_offen}")
