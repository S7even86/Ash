# Verschiebt Ash/Maps nach Ash/World/Maps und die 13 Quixel-Ordner (Medieval Game Environment)
# nach Vendor/MedievalGameEnvironment (Spec v2 §3.1). Läuft im Editor über Tools/ue_remote.py.
# Vorher: keine der betroffenen Karten geöffnet (z. B. Demo_Blank laden), keine ungespeicherten ESRPG-Änderungen.
# Mehrfach ausführbar: bereits verschobene Ordner werden übersprungen.
import time
import unreal

EAL = unreal.EditorAssetLibrary
ELS = unreal.EditorLoadingAndSavingUtils
MOVES = [("/Game/Ash/Maps", "/Game/Ash/World/Maps")]
MGE = ["Audio", "Blueprints", "Cinematics", "Effects", "Environment", "Maps", "Materials",
       "Megascans", "Meshes", "MSPresets", "PhysMat", "Textures", "ThirdParty"]
MOVES += [(f"/Game/{d}", f"/Game/Vendor/MedievalGameEnvironment/{d}") for d in MGE]
SAVE_ROOTS = ("/Game/Ash/", "/Game/Vendor/", "/Game/__ExternalActors__/", "/Game/__ExternalObjects__/")

world = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
print("ASH-MOVE world:", world.get_path_name())
for src, _ in MOVES:
    if world.get_path_name().startswith(src + "/"):
        raise RuntimeError(f"Ash: offene Karte liegt in {src}, erst eine andere Karte laden")

start = time.time()
for src, dst in MOVES:
    if not EAL.does_directory_exist(src):
        print("ASH-MOVE skip (missing):", src)
        continue
    t = time.time()
    ok = EAL.rename_directory(src, dst)  # lädt die Assets, benennt um, passt Verweise an
    print(f"ASH-MOVE {src} -> {dst} ok= {ok} ({time.time() - t:.0f} s)")
    unreal.SystemLibrary.collect_garbage()

dirty = [p for p in list(ELS.get_dirty_content_packages()) + list(ELS.get_dirty_map_packages())
         if p.get_name().startswith(SAVE_ROOTS)]
print("ASH-MOVE saving", len(dirty), "packages")
if dirty:
    ELS.save_packages(dirty, True)
other = [p.get_name() for p in list(ELS.get_dirty_content_packages()) + list(ELS.get_dirty_map_packages())]
print("ASH-MOVE still dirty (not saved):", len(other), other[:20])

ar = unreal.AssetRegistryHelpers.get_asset_registry()
redirectors = [str(a.package_name) for a in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/CoreUObject", "ObjectRedirector"))]
print("ASH-MOVE redirectors:", len(redirectors), redirectors[:10])
print("ASH-MOVE old dirs left:", [s for s, _ in MOVES if EAL.does_directory_exist(s)])
print(f"ASH-MOVE done ({time.time() - start:.0f} s)")
