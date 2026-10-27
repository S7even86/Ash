# Himmel und Licht von Ultra Dynamic Sky auf der Probekarte (Kapitel 12 Aufgabe 2, 27.10.2026). Editor offen, kein Play,
# L_AshTests_UDS offen. Speichert nur diese Karte. Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_uds_sky.py --timeout 60
# Werte sind ein erster Vorschlag – Wahl nach Bildern (Tools/shots_uds.py), S7even entscheidet.
import unreal

MAP = "/Game/Ash/Dev/Maps/L_AshTests_UDS"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-UDSSKY: Play läuft – erst beenden")
w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
if not w.get_path_name().startswith(MAP):
    raise RuntimeError(f"ASH-UDSSKY: erst {MAP} öffnen")
SKY = {
    "Replicate Time of Day to Clients": False,  # unser Wettermanager repliziert die Zeit, UDS soll nicht zweimal setzen
    "Night Brightness": 0.6,                    # Nacht dunkel (H2), Mondlicht bleibt; 0,4 war fast schwarz (Bilder 27.10.)
    "Night Sky Glow": 0.3,                      # weniger blaues Leuchten am Nachthimmel
    "Simulate Real Sun": True,                  # Sonnenbahn nach Datum und Breite (H6)
    "Simulate Real Moon": True,                 # Mond mit Phase nach Datum (H3)
    "Simulate Real Stars": True,                # echte Sternkarte mit Milchstraße (H4)
    "Latitude": 51.0,                           # Mitteldeutschland
    "Longitude": 10.0,
    "Time Zone": 1.0,                           # MEZ, Sommerzeit bleibt an (Standard) – passend zu SeasonSunrise/-Sunset
    "Use Auroras": True,                        # Polarlicht an; ob es zu sehen ist, stellt der Treiber je Nacht (Aurora Intensity)
    # Morgennebel als Nebelbank am Boden (S7even 27.10.: „dichter, eher eine Nebelbank am Boden“): eigener Bodennebel von UDS
    # (liegt über den Distanzfeldern in Senken) an, und der Höhennebel bleibt bei Nebel flach statt hoch zu reichen
    "Render Ground Fog (Fog Above Distance Fields)": True,
    "Ground Fog Extinction (Foggy)": 3.5,
    "Ground Fog Extinction (Manual)": 0.0,
    "Foggy Height Fog Falloff": 0.03,
    "Month": 10,                                # Slice spielt im Herbst
    "Day": 15,
}
for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors():
    if a.get_class().get_name() == "Ultra_Dynamic_Sky_C":
        for k, v in SKY.items():
            a.set_editor_property(k, v)
        print("ASH-UDSSKY gesetzt:", ", ".join(f"{k}={a.get_editor_property(k)}" for k in SKY))
print("ASH-UDSSKY Karte gespeichert:", unreal.EditorLoadingAndSavingUtils.save_map(w, MAP))
