# Editor-Ansicht (ohne Play): Bild aus einer Kameralage; ändert die Karte nicht.
# Aufruf: hm_ue.sh "G:/Game/Tools/hm_ansicht.py <name> <x> <y> <z> <pitch> <yaw>"
#         hm_ue.sh "G:/Game/Tools/hm_ansicht.py <name> pilot:<Label>"   durch die Kamera eines Akteurs (Sichtfeld inklusive), danach
#         hm_ue.sh "G:/Game/Tools/hm_ansicht.py x eject"                 Pilotenansicht beenden (Bild braucht einen Rahmen, also getrennt)
# Bild: H:/ASH/Saved/qa/hm/<name>.png
import sys
import unreal

if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("Play läuft")
name, modus = sys.argv[1], sys.argv[2]
welt = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def bild():
    unreal.SystemLibrary.execute_console_command(welt, f"HighResShot 1920x1080 filename=H:/ASH/Saved/qa/hm/{name}.png")


if modus == "bild":
    bild()
elif modus == "eject":
    unreal.EditorLevelLibrary.eject_pilot_level_actor()
elif modus.startswith("pilot:"):
    a = [x for x in unreal.EditorLevelLibrary.get_all_level_actors() if x.get_actor_label() == modus[6:]][0]
    unreal.EditorLevelLibrary.pilot_level_actor(a)
    print("pilot an, Bild mit Modus bild")
else:
    unreal.EditorLevelLibrary.set_level_viewport_camera_info(
        unreal.Vector(float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])),
        unreal.Rotator(roll=0, pitch=float(sys.argv[5]), yaw=float(sys.argv[6])))
    bild()
print("HM-ANSICHT", name, modus)
