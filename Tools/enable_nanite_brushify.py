"""Nanite für die Brushify-Bäume und -Felsen der Fantasy-Karte (05.10., Brushify-Tal: 15.000 Fichten/Kiefern mit 90-109k Dreiecken
ohne Nanite -> Bildrate am Start 16 fps mit DVS-Schatten). Gleiche Art wie Tools/enable_nanite_rocks.py.
Zurück: dieselben Modelle mit "aus" als Argument.
Aufruf: ue_remote.py "G:/Game/Tools/enable_nanite_brushify.py [aus]" --project Ash --timeout 1800   (kein Play)"""
import sys
import unreal

ON = not (len(sys.argv) > 1 and sys.argv[1] == "aus")
B = "/Game/Vendor/Brushify/"
T = B + "Meshes/Foliage/Trees/"
R = B + "Materials/Landscape/ProceduralMeshes/Rocks/"
F = B + "DesignPacks/Fantasy/Buildings/Geometry/Fort/Rubble/"
MESHES = [T + "Spruce/S_Spruce_01", T + "Spruce/S_Spruce_02", T + "Spruce/S_Spruce_03",
          T + "Pine/S_Pine_01", T + "Pine/S_Pine_02", T + "Pine/S_Pine_03",
          R + "Rock_01/S_Rock_01", R + "Rock_02/S_Rock_02", R + "Rock_03/S_Rock_03", R + "Rock_04/S_Rock_04",
          R + "Rock_05/S_Rock_05", R + "Rock_06/S_Rock_06", R + "Scree_01/S_Scree_01", R + "Scree_02/s_Scree_02",
          F + "S_Rubble_03", F + "S_Rubble_04", F + "S_Rubble_05"]
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError("ASH-NANITE: Play läuft")
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for p in MESHES:
    m = unreal.load_asset(p)
    if not m:
        print("ASH-NANITE fehlt", p)
        continue
    ns = m.get_editor_property("nanite_settings")
    if ns.enabled != ON:
        ns.enabled = ON
        sms.set_nanite_settings(m, ns, apply_changes=True)
        unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    print("ASH-NANITE", m.get_name(), m.get_editor_property("nanite_settings").enabled)
