# Zweiter Durchgang nach Tools/move_content.py (Spec v2 §3.1):
# 1. Assets, die beim Umzug am alten Ort liegen blieben, obwohl die Kopie unter Vendor/ schon existiert,
#    werden per Consolidate in die Vendor-Kopie zusammengeführt (Verweise umbiegen, altes Asset wird Redirector).
# 2. Ordner, die noch fehlen (z. B. Audio nach Aktivierung von AudioModulation/Soundscape), werden verschoben.
# Karten (/Game/Maps, /Game/Ash/Maps) verschiebt S7even im Content Browser (Bestätigungsdialog).
import time
import unreal

EAL = unreal.EditorAssetLibrary
ELS = unreal.EditorLoadingAndSavingUtils
AR = unreal.AssetRegistryHelpers.get_asset_registry()
VENDOR = "/Game/Vendor/MedievalGameEnvironment"
MGE = ["Audio", "Blueprints", "Cinematics", "Effects", "Environment", "Materials",
       "Megascans", "Meshes", "MSPresets", "PhysMat", "Textures", "ThirdParty"]  # ohne Maps
SAVE_ROOTS = ("/Game/Ash/", "/Game/Vendor/", "/Game/__ExternalActors__/", "/Game/__ExternalObjects__/")
REDIRECTOR = "ObjectRedirector"

def real_assets(path):
    return [a for a in AR.get_assets_by_path(path, recursive=True)
            if str(a.asset_class_path.asset_name) != REDIRECTOR]

start = time.time()
# 1. Liegengebliebene Assets zusammenführen
for d in MGE:
    src = f"/Game/{d}"
    if not EAL.does_directory_exist(src):
        continue
    left = real_assets(src)
    moved_counterparts = [a for a in left if EAL.does_asset_exist(f"{VENDOR}{str(a.package_name)[len('/Game'):]}")]
    if not moved_counterparts:
        continue
    print(f"ASH-FINISH {src}: {len(moved_counterparts)} Reste mit Vendor-Kopie")
    for a in moved_counterparts:
        old_pkg = str(a.package_name)
        refs = AR.get_referencers(old_pkg, unreal.AssetRegistryDependencyOptions())
        new_path = f"{VENDOR}{old_pkg[len('/Game'):]}"
        old = EAL.load_asset(old_pkg)
        new = EAL.load_asset(new_path)
        ok = EAL.consolidate_assets(new, [old]) if old and new else False
        print(f"ASH-FINISH consolidate {old_pkg} -> {new_path} ok= {ok} referencers= {[str(r) for r in refs][:5]}")

# 2. Fehlende Ordner verschieben
for d in MGE:
    src, dst = f"/Game/{d}", f"{VENDOR}/{d}"
    if EAL.does_directory_exist(src) and real_assets(src):
        t = time.time()
        ok = EAL.rename_directory(src, dst)
        print(f"ASH-FINISH {src} -> {dst} ok= {ok} ({time.time() - t:.0f} s)")
        unreal.SystemLibrary.collect_garbage()

dirty = [p for p in list(ELS.get_dirty_content_packages()) + list(ELS.get_dirty_map_packages())
         if p.get_name().startswith(SAVE_ROOTS)]
print("ASH-FINISH saving", len(dirty), "packages")
if dirty:
    ELS.save_packages(dirty, True)
other = [p.get_name() for p in list(ELS.get_dirty_content_packages()) + list(ELS.get_dirty_map_packages())]
print("ASH-FINISH still dirty (not saved):", len(other), other[:20])
for d in MGE:
    left = real_assets(f"/Game/{d}")
    if left:
        print(f"ASH-FINISH left in /Game/{d}: {len(left)}", [str(a.package_name) for a in left][:10])
print(f"ASH-FINISH done ({time.time() - start:.0f} s)")
