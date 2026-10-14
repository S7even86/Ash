"""Kamera-Stoß beim eigenen Treffer (Wumms-Plan docs/superpowers/plans/2026-10-13-kampf-wumms.md Task 2, S7even 14.10.).

Legt /Game/Ash/Systems/Camera/BP_AshTrefferStoss an (Kopie von ESRPG BP_HitCameraShake, Legacy-Shake) und stellt ihn auf einen
kurzen Schub nach vorn: halbe Sinuswelle, Spitze nach STOSS_DAUER/2, danach zurück; dazu leichtes Nicken nach unten.
Abgespielt wird er von BP_AshPlayerCharacter.AshSchadenMal (Tools/add_kampf.mjs schaden) per ClientStartCameraShake mit
Stärke = AshSchadenFaktor (leicht 1,0, Lauf 1,3, Tritte 1,8, Konter 2,0) – nur beim Angreifer (Client-RPC an seinen Controller).
Aufruf: ue_remote.py "G:/Game/Tools/kamera_stoss.py" --project Ash   (kein Play). Wiederholbar.
"""
import math
import unreal

ZIEL = "/Game/Ash/Systems/Camera/BP_AshTrefferStoss"
STOSS_CM = 10.0       # Schub nach vorn bei Stärke 1 (Plan: CamPushDistance 10)
STOSS_DAUER = 0.28    # hin und zurück (Plan: 0,08 rein + 0,2 raus)
NICKEN_GRAD = 0.6     # Blick kurz nach unten

eal = unreal.EditorAssetLibrary
if not eal.does_asset_exist(ZIEL):
    eal.duplicate_asset("/Game/EasySurvivalRPG/Blueprints/Misc/CameraShakes/BP_HitCameraShake", ZIEL)
bp = unreal.load_asset(ZIEL)
cdo = unreal.get_default_object(bp.generated_class())


def welle(amp):
    o = unreal.FOscillator()
    o.set_editor_property("amplitude", amp)
    # Legacy-Shake: Frequenz in Bogenmaß/s (Phase += dt * Frequenz) -> halbe Welle in STOSS_DAUER = pi / Dauer
    o.set_editor_property("frequency", math.pi / STOSS_DAUER if amp else 0.0)
    o.set_editor_property("initial_offset", unreal.InitialOscillatorOffset.EOO_OFFSET_ZERO)
    o.set_editor_property("waveform", unreal.OscillatorWaveform.SINE_WAVE)
    return o


ort = unreal.VOscillator()
ort.set_editor_property("x", welle(STOSS_CM))
ort.set_editor_property("y", welle(0.0))
ort.set_editor_property("z", welle(0.0))
dreh = unreal.ROscillator()
dreh.set_editor_property("pitch", welle(-NICKEN_GRAD))
dreh.set_editor_property("yaw", welle(0.0))
dreh.set_editor_property("roll", welle(0.0))
for k, v in [("oscillation_duration", STOSS_DAUER), ("oscillation_blend_in_time", 0.0), ("oscillation_blend_out_time", 0.05),
             ("loc_oscillation", ort), ("rot_oscillation", dreh), ("fov_oscillation", welle(0.0)), ("single_instance", True)]:
    cdo.set_editor_property(k, v)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
bp.modify()
eal.save_loaded_asset(bp, only_if_is_dirty=False)
c = unreal.get_default_object(bp.generated_class())
print("ASH-STOSS", ZIEL, "Dauer", c.get_editor_property("oscillation_duration"),
      "vor", c.get_editor_property("loc_oscillation").get_editor_property("x").get_editor_property("amplitude"),
      "rad/s", round(c.get_editor_property("loc_oscillation").get_editor_property("x").get_editor_property("frequency"), 2))
