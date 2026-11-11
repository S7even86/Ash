"""ESRPG-Kartenkamera billiger (05.10. nachts, Aufgabe 5 Bildrate): BP_MapRenderActor.MapSceneCapture rendert JEDES Bild
(folgt dem Spieler) 1024x1024 – obwohl sie nur das flache Kartenbild unter dem Gelände zeigt, lief das ganze Bildverfahren
(Lumen, Schatten, Spiegelungen, AO, Nachbearbeitung) mit. Gemessen: ohne die Kamera 52 -> 61 fps.
Setzt an der Komponente zusätzlich zu Fog/VolumetricFog/Atmosphere (fix_map_capture_fog.py) diese Anzeige-Schalter aus:
OFF unten. Belichtung/Tonemapper bleiben (sonst ändert sich die Helligkeit des Kartenbilds). Sicherung wie fix_map_capture_fog
(Ash/Saved/VendorBackup/2026-10-05/, Stand vor allen Änderungen). Prüfung: check_valley_minimap.py, check_capture_cost.py.
Eintrag in docs/esrpg-changes.md.
Aufruf: ue_remote.py "G:/Game/Tools/fix_map_capture_cost.py" --project Ash   (kein Play)"""
import os
import shutil
import unreal

TAG = "ASH-MAPCOST"
OFF = ("Fog", "VolumetricFog", "Atmosphere", "DynamicShadows", "GlobalIllumination", "LumenGlobalIllumination", "LumenReflections",
       "ReflectionEnvironment", "ScreenSpaceReflections", "AmbientOcclusion", "DistanceFieldAO", "ContactShadows", "MotionBlur",
       "Bloom", "LensFlares", "Particles", "Translucency", "SkyLighting", "VolumetricLightmap", "Decals", "Cloud")
PATH = "/Game/EasySurvivalRPG/Blueprints/Misc/MapRenderSystem/BP_MapRenderActor"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
src = "G:/Game/Ash/Content/EasySurvivalRPG/Blueprints/Misc/MapRenderSystem/BP_MapRenderActor.uasset"
bak = "G:/Game/Ash/Saved/VendorBackup/2026-10-05/BP_MapRenderActor.uasset"
os.makedirs(os.path.dirname(bak), exist_ok=True)
if not os.path.exists(bak):
    shutil.copy2(src, bak)
bp = unreal.load_asset(PATH)
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
cap = None
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
    if isinstance(o, unreal.SceneCaptureComponent2D):
        cap = o
if cap is None:
    raise RuntimeError(f"{TAG}: MapSceneCapture nicht gefunden")
flags = [f for f in cap.get_editor_property("show_flag_settings") if str(f.get_editor_property("show_flag_name")) not in OFF]
for name in OFF:
    f = unreal.EngineShowFlagsSetting()
    f.set_editor_property("show_flag_name", name)
    f.set_editor_property("enabled", False)
    flags.append(f)
cap.modify()
cap.set_editor_property("show_flag_settings", flags)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
unreal.EditorAssetLibrary.save_loaded_asset(bp, False)
now = [(str(f.get_editor_property("show_flag_name")), f.get_editor_property("enabled")) for f in cap.get_editor_property("show_flag_settings")]
print(f"{TAG} {cap.get_name()}: Anzeige-Schalter {now}, gespeichert")
