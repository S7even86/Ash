"""Kontrollbilder der Wasser-Plugins auf L_AshTests_V2 (Editor-Kamera + HighResShot, kein Play, speichert nichts).
Bilder: Ash/Saved/Screenshots/WindowsEditor/Wasser_<Name>.png. Aufruf: ue_remote.py G:/Game/Tools/wasser_plugins_bilder.py [Name …]
Log ASH-WASSERBILD (fertig mit „ENDE“)."""
import builtins
import sys
import unreal

TAG = "ASH-WASSERBILD"
# Name: (Ort in m, Blick: Nicken, Gieren)
ORTE = {
    "Fluss_oben": ((-40, 110, 25), (-35, 20)),
    "Fluss_Ufer": ((10, 152, 2.2), (-8, -100)),
    "Muendung": ((120, 160, 12), (-20, -20)),
    "Strand": ((150, 40, 2.0), (-3, 5)),
    "Meer_weit": ((140, -60, 30), (-15, 30)),
    "Badeteich": ((-28, 52, 4), (-15, 90)),
    "Fluss_nah": ((105, 152, 5), (-30, -60)),
    "Fluss_unter": ((0, 138.5, -1.8), (0, 0)),
    "Meer_unter": ((190, 0, -3.0), (0, 0)),
    "See_unter": ((-28, 82, -2.5), (0, 0)),
}
wahl = [a for a in sys.argv[1:] if a in ORTE] or list(ORTE)
ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
# Editor-Kamera + HighResShot im Takt wie sichtung_dorf_bilder.py (29.10.: Kamera-Actor und Szenen-Kamera lieferten veraltete,
# vertauschte Bilder)
alt = getattr(builtins, "_ash_wasser_bilder", None)
if alt:
    unreal.unregister_slate_post_tick_callback(alt)
st = {"t": 0.0, "i": -1, "phase": "naechster"}


def takt(dt):
    st["t"] += dt
    if st["phase"] == "naechster":
        st["i"] += 1
        if st["i"] >= len(wahl):
            unreal.unregister_slate_post_tick_callback(builtins._ash_wasser_bilder)
            builtins._ash_wasser_bilder = None
            unreal.log(f"{TAG} ENDE {len(wahl)} Bilder")
            return
        (x, y, z), (pitch, yaw) = ORTE[wahl[st["i"]]]
        ues.set_level_viewport_camera_info(unreal.Vector(x * 100, y * 100, z * 100), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw))
        st["phase"], st["t"] = "bild", 0.0
    elif st["phase"] == "bild" and st["t"] > 1.5:              # Belichtung und Wasser-Gitter einschwingen lassen
        unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, f"Wasser_{wahl[st['i']]}.png")
        st["phase"], st["t"] = "pause", 0.0
    elif st["phase"] == "pause" and st["t"] > 1.0:
        unreal.log(f"{TAG} Bild {wahl[st['i']]}")
        st["phase"] = "naechster"


builtins._ash_wasser_bilder = unreal.register_slate_post_tick_callback(takt)
