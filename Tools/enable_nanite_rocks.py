"""Nanite für Brushify-Klippen und große Felsen (04.10.: bis 650.000 Punkte ohne Nanite – hunderte davon im Tal wären zu teuer).
Zurück: dieselben Modelle mit enabled=False. Aufruf: ue_remote.py "G:/Game/Tools/enable_nanite_rocks.py" --project Ash --timeout 900"""
import unreal
B = "/Game/Vendor/Brushify/Meshes/"
MESHES = [B + "Cliffs/Fantasy/FantasyCliff_01/S_FantasyCliff_01", B + "Cliffs/Fantasy/FantasyCliff_02/S_FantasyCliff_02",
          B + "Cliffs/Fantasy/FantasyCliff_03/S_FantasyCliff_03", B + "Ground/Fantasy/Rocks/FantasyRock_01/S_FantasyRock_01",
          B + "Ground/Fantasy/Rocks/FantasyRock_01/S_FantasyRock_01_Var02", B + "Ground/Fantasy/Rocks/FantasyRock_02/S_FantasyRock_02_Cluster",
          B + "Ground/Fantasy/Rocks/FantasyRock_02/S_FantasyRock_02"]
sms = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
for p in MESHES:
    m = unreal.load_asset(p)
    ns = m.get_editor_property("nanite_settings")
    if not ns.enabled:
        ns.enabled = True
        sms.set_nanite_settings(m, ns, apply_changes=True)
        unreal.EditorAssetLibrary.save_loaded_asset(m, False)
    print("ASH-NANITE", m.get_name(), m.get_editor_property("nanite_settings").enabled)
