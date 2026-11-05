# Leere Testkarte H:\ASH (05.11.): prüft, ob Python in 5.8 eine Landschaft selbst anlegen kann. Liest nur, ändert nichts.
# Aufruf: ue_remote.py G:/Game/Tools/testkarte_neu/n0_probe.py
import unreal
print("PLAY", unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor())
print("KLASSEN", [n for n in dir(unreal) if "andscape" in n])
for n in ("LandscapeEditorSubsystem", "LandscapeSubsystem", "LandscapeBlueprintLibrary", "LandscapeEditorLibrary"):
    c = getattr(unreal, n, None)
    if c: print(n, [m for m in dir(c) if not m.startswith("_")])
print("PROXY", [m for m in dir(unreal.LandscapeProxy) if "import" in m or "create" in m or "landscape_" in m])
print("NEW_LEVEL", unreal.LevelEditorSubsystem.new_level.__doc__)
for p in ("/Riverology_Plugin/Advanced/Blueprints/BP_Riverology", "/Oceanology_Plugin/Blueprints/BP_OceanologyInfiniteOcean",
          "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Sky", "/Game/UltraDynamicSky/Blueprints/Ultra_Dynamic_Weather",
          "/Game/Ash/Shared/BaseAssets/Assets/Material/M_Landscape", "/Game/Dreamrise_UMSE/Levels/ShaderAssets/Grass_LayerInfo"):
    print("ASSET", p, unreal.EditorAssetLibrary.does_asset_exist(p))
