# Verschiebt das Fab-Paket Dynamic Volumetric Sky (30.09.2026) im laufenden Editor von /Game/DynamicVolumetricSky
# nach /Game/Vendor/DynamicVolumetricSky (Editor-Umbenennung: interne Verweise werden mitgezogen), speichert,
# räumt Weiterleitungen am alten Ort weg. Quelle der Dateien: G:\AshLager\AshLager\Content\DynamicVolumetricSky.
import unreal

OLD, NEW = "/Game/DynamicVolumetricSky", "/Game/Vendor/DynamicVolumetricSky"
eal = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.scan_paths_synchronous([OLD], True)
before = ar.get_assets_by_path(OLD, recursive=True)
print("DVS-MOVE vorher", len(before), "Assets unter", OLD)
if eal.does_directory_exist(NEW) and ar.get_assets_by_path(NEW, recursive=True):
    raise RuntimeError("DVS-MOVE: Ziel existiert schon")
ok = eal.rename_directory(OLD, NEW)
print("DVS-MOVE rename_directory", ok)
saved = eal.save_directory(NEW, only_if_is_dirty=False, recursive=True)
print("DVS-MOVE gespeichert", saved)
left = ar.get_assets_by_path(OLD, recursive=True)
redirs = [a for a in left if str(a.asset_class_path.asset_name) == "ObjectRedirector"]
print("DVS-MOVE am alten Ort übrig", len(left), "davon Weiterleitungen", len(redirs))
if redirs:
    objs = [unreal.load_asset(str(a.package_name)) for a in redirs]
    unreal.AssetToolsHelpers.get_asset_tools().fixup_referencers(objs)
left = ar.get_assets_by_path(OLD, recursive=True)
if not left:
    eal.delete_directory(OLD)
after = ar.get_assets_by_path(NEW, recursive=True)
print("DVS-MOVE nachher", len(after), "Assets unter", NEW, "| alter Ordner übrig:", len(left))
