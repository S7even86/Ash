# Testkarte V2 (S7even 02.11.: „in Häusern und Stall sehr dunkel“; check_innenlicht.py maß mit Lumen 6–10 von 255, draußen 112): warme Punktlichter ohne Schatten in Häusern, Schmiede und Stall, Muster laternen.py.
# Eigener Ordner V2/Neu/Innenlicht, ersetzt beim erneuten Lauf nur diesen. Stärke oben als Stellschraube. Aufruf im Editor: Tools/ue_remote.py G:/Game/Tools/testkarte_v2/innenlicht.py   → Log ASH-INNENLICHT
import unreal

TAG = "ASH-INNENLICHT"
STAERKE, REICHWEITE = 12, 1000
# Name, Mitte x, y (cm), Abstand der zwei Lichter längs der langen Seite (cm), ob ein Obergeschoss mitleuchten soll; Maße aus V2/Haeuser gemessen
ORTE = [("Waffenkammer", -3889, -4061, 700, True), ("Werkstatt", 1655, -3987, 600, True), ("Schneiderhaus", -2800, 4091, 500, True), ("Bauernhaus", 4000, 4069, 500, False),
        ("Huette", -8000, 4290, 300, False), ("Schmiede", 4400, -3000, 300, False), ("Stall", 13068, -102, 100, False)]
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
w = ues.get_editor_world()


def licht(x, y, z, label):
    a = eas.spawn_actor_from_class(unreal.PointLight, unreal.Vector(x, y, z))
    a.set_actor_label(label)
    a.set_folder_path("V2/Neu/Innenlicht")
    c = a.point_light_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_editor_property("intensity_units", unreal.LightUnits.CANDELAS)
    c.set_intensity(STAERKE); c.set_attenuation_radius(REICHWEITE); c.set_cast_shadows(False)
    c.set_light_color(unreal.LinearColor(1.0, 0.62, 0.32, 1.0)); c.set_editor_property("source_radius", 12)


if ues.get_game_world() or not w or w.get_name() != "L_AshTests_V2":
    unreal.log(f"{TAG} FAILED Play läuft oder falsche Karte")
else:
    for a in eas.get_all_level_actors():
        if str(a.get_folder_path()) == "V2/Neu/Innenlicht":
            eas.destroy_actor(a)
    n = 0
    for name, x, y, d, oben in ORTE:
        for i, s in enumerate((-1, 1)):
            licht(x, y + s * d / 2, 280, f"V2_Innen_{name}_{i}"); n += 1
        if oben:
            licht(x, y, 600, f"V2_Innen_{name}_oben"); n += 1
    print(TAG, n, "Lichter, gespeichert", les.save_current_level())
