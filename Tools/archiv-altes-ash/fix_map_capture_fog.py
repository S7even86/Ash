"""ESRPG-Kartenkamera ohne Nebel (05.10., Brushify-Tal: Minikarte weiß).
BP_MapRenderActor fotografiert nur das Kartenbild (PaperSpriteActor unter dem Gelände). Unser Bodennebel (folgt der Kamera,
dichter nach unten) deckte das Bild 60 m unter dem Gelände komplett zu -> weiß. Getestet 05.10.: ohne Fog/VolumetricFog/
Atmosphere zeigt dieselbe Kamera das Kartenbild. Setzt an der Komponente MapSceneCapture (Vorlage im Blueprint) die
Anzeige-Schalter Fog, VolumetricFog, Atmosphere = aus; kompiliert und speichert. Sicherung vorher nach
Ash/Saved/VendorBackup/2026-10-05/. Eintrag in docs/esrpg-changes.md.
Aufruf: ue_remote.py "G:/Game/Tools/fix_map_capture_fog.py" --project Ash   (kein Play)"""
import os
import shutil
import unreal

TAG = "ASH-MAPFOG"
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
flags = [f for f in cap.get_editor_property("show_flag_settings") if str(f.get_editor_property("show_flag_name")) not in ("Fog", "VolumetricFog", "Atmosphere")]
for name in ("Fog", "VolumetricFog", "Atmosphere"):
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
