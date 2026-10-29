# Testkarte V2 (29.10.): Übungsplatz aus dem Kampf-Hof in den freien Hof „Tod und Grab“. Im Kampf-Hof standen die Übungspuppen
# (Menschen = Feinde der Banditen) nur 20 m entfernt, der Übungs-Angreifer griff den Spieler nicht an (check_uebungsplatz rot,
# auf der alten Karte grün: dort 60 m Abstand). Verschiebt alle Teile im Ordner …/Uebungsplatz gemeinsam, Mitte des Bodens auf ZIEL.
# Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/uebungsplatz_umzug.py   → Log ASH-NEU
import unreal
src = open("G:/Game/Tools/testkarte_v2/neues.py", encoding="utf-8").read()
exec(src[:src.index("def kleiderstaender")])
ZIEL = (-90.0, -82.0)    # m, Ostteil von frei_tod, etwa 58 m von den Kampf-Puppen
ORDNER_ALT, ORDNER_NEU = "V2/Umzug/03_Kampf/Uebungsplatz", "V2/Umzug/12_Tod_und_Grab/Uebungsplatz"
w = ues.get_editor_world()
if ues.get_game_world() or not w: log("FAILED Play läuft")
elif w.get_name() != "L_AshTests_V2": log(f"FAILED offen ist {w.get_name()}")
else:
    teile = [a for a in eas.get_all_level_actors() if str(a.get_folder_path()) in (ORDNER_ALT, ORDNER_NEU)]
    boden = next(a for a in teile if a.get_actor_label() == "Uebungsplatz_Boden")
    p = boden.get_actor_location(); d = unreal.Vector(ZIEL[0] * 100 - p.x, ZIEL[1] * 100 - p.y, 0)
    for a in teile:
        a.set_actor_location(a.get_actor_location() + d, False, False); a.set_folder_path(ORDNER_NEU)
    ok = les.save_current_level()
    log(f"{'PASSED' if ok else 'FAILED'} Übungsplatz: {len(teile)} Teile um {d.x/100:.1f}/{d.y/100:.1f} m verschoben {[a.get_actor_label() for a in teile]}; gespeichert={ok}")
