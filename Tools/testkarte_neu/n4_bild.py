# Leere Testkarte H:\ASH: Kontrollbild senkrecht von oben über die ganze Landschaft (2 km), dazu ein Schrägblick vom Start.
# Bilder landen in H:/ASH/Saved/Screenshots/WindowsEditor/ (HighResShot). Ändert nichts.
import unreal
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-NEU: Play läuft")
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
import sys
art = open("G:/Game/Tools/testkarte_neu/n4_art.txt").read().strip() if __import__("os").path.exists("G:/Game/Tools/testkarte_neu/n4_art.txt") else "oben"
if art == "oben":   # Rotator(roll, pitch, yaw); yaw −90: Bild rechts = +X (Meer), Bild unten = +Y (Fluss oben links)
    ues.set_level_viewport_camera_info(unreal.Vector(0, 0, 110000), unreal.Rotator(0, -90, -90))
    befehl = "HighResShot 2400x2400"
else:
    ues.set_level_viewport_camera_info(unreal.Vector(-6000, -4000, 2500), unreal.Rotator(0, -12, 35))
    befehl = "HighResShot 1920x1080"
unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), befehl)
print("ASH-NEU Bild angefordert", art)
