"""Megascans Aquatic im Lager einsortieren (04.10.): /Game/MS_Aquatic -> /Game/Vendor/MS_Aquatic und die drei mitgelieferten
alten Megascans-Vorlagen (/Game/MSPresets/Foliage_Material, Decal_MasterMaterial, MSTextures) -> /Game/Vendor/MSPresets/...
Headless bei geschlossenem Lager (der offene Lager-Editor reagierte im Hintergrund nicht auf Fernsteuerung). Danach Redirectors auflösen, alles speichern
und prüfen, dass kein Material des Pakets mehr auf /Game/MSPresets oder /Game/MS_Aquatic verweist.
Aufruf: MSYS_NO_PATHCONV=1 UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript -script="G:/Game/Tools/lager_move_aquatic.py" -unattended -nosplash -nullrhi"""
import unreal

TAG = "ASH-AQUATIC"
eal = unreal.EditorAssetLibrary
tools = unreal.AssetToolsHelpers.get_asset_tools()
ar = unreal.AssetRegistryHelpers.get_asset_registry()
if not unreal.Paths.get_project_file_path().endswith("AshLager.uproject"):
    raise RuntimeError(f"{TAG}: läuft nicht im Lager")
ar.search_all_assets(True)       # headless: Registry erst vollständig einlesen (04.10. Lehre: sonst gehen Verweise verloren)
ar.wait_for_completion()
for sub in ("Foliage_Material", "Decal_MasterMaterial", "MSTextures"):
    src, dst = f"/Game/MSPresets/{sub}", f"/Game/Vendor/MSPresets/{sub}"
    if eal.does_directory_exist(src) and not eal.does_directory_exist(dst):
        ok = eal.rename_directory(src, dst)
        unreal.log_warning(f"{TAG} {src} -> {dst}: {ok}")
if eal.does_directory_exist("/Game/MS_Aquatic") and not eal.does_directory_exist("/Game/Vendor/MS_Aquatic"):
    unreal.log_warning(f"{TAG} MS_Aquatic -> Vendor: {eal.rename_directory('/Game/MS_Aquatic', '/Game/Vendor/MS_Aquatic')}")
# Redirectors am alten Ort auflösen
redirs = [a for d in ("/Game/MSPresets", "/Game/MS_Aquatic") if eal.does_directory_exist(d)
          for a in [eal.find_asset_data(p) for p in eal.list_assets(d, True, False)] if str(a.asset_class_path.asset_name) == "ObjectRedirector"]
unreal.log_warning(f"{TAG} Redirectors am alten Ort: {[str(r.package_name) for r in redirs][:10]}")
unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True)
# Prüfung: Verweise der Paket-Materialien
bad = []
n = 0
for p in eal.list_assets("/Game/Vendor/MS_Aquatic", True, False):
    pkg = p.split(".")[0]
    for dep in ar.get_dependencies(pkg, unreal.AssetRegistryDependencyOptions()) or []:
        n += 1
        s = str(dep)
        if s.startswith("/Game/MSPresets") or s.startswith("/Game/MS_Aquatic"):
            bad.append((pkg, s))
meshes = [p for p in eal.list_assets("/Game/Vendor/MS_Aquatic", True, False) if str(eal.find_asset_data(p).asset_class_path.asset_name) == "StaticMesh"]
unreal.log_warning(f"{TAG} {'PASSED' if not bad else 'FAILED'}: {len(meshes)} Meshes, {n} Verweise geprüft, falsche {bad[:5]}")
# Materialinstanzen: Elternmaterial vorhanden und keine leeren Textur-Parameter
mis = [p for p in eal.list_assets("/Game/Vendor/MS_Aquatic", True, False) if str(eal.find_asset_data(p).asset_class_path.asset_name) == "MaterialInstanceConstant"]
broken = []
for p in mis:
    mi = unreal.load_asset(p)
    if mi.get_editor_property("parent") is None or any(t.parameter_value is None for t in mi.texture_parameter_values):
        broken.append(p.rsplit("/", 1)[-1])
parents = sorted({unreal.load_asset(p).get_editor_property("parent").get_path_name().split(".")[0] for p in mis if p.rsplit("/", 1)[-1] not in broken})
unreal.log_warning(f"{TAG} Materialinstanzen {len(mis)}, kaputt {broken[:8]}, Eltern {parents}")
