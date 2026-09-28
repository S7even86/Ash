# Lädt und speichert normale Assets, die noch auf Projekt-Redirectors (/Game/…) zeigen, damit sie die neuen Pfade
# schreiben. Ausgenommen: alte Karten und deren externe Actors (werden gelöscht, nicht repariert).
import unreal

EAL = unreal.EditorAssetLibrary
AR = unreal.AssetRegistryHelpers.get_asset_registry()
SKIP = ("/Game/__ExternalActors__/", "/Game/__ExternalObjects__/", "/Game/Maps/", "/Game/Ash/Maps/")
REDIRECTOR = unreal.TopLevelAssetPath("/Script/CoreUObject", "ObjectRedirector")
redirectors = {str(a.package_name) for a in AR.get_assets_by_class(REDIRECTOR) if str(a.package_name).startswith("/Game/")}
todo = set()
for pkg in redirectors:
    for ref in AR.get_referencers(pkg, unreal.AssetRegistryDependencyOptions()):
        ref = str(ref)
        if ref not in redirectors and not ref.startswith(SKIP):
            todo.add(ref)
for ref in sorted(todo):
    asset = EAL.load_asset(ref)
    ok = EAL.save_loaded_asset(asset, False) if asset else False
    print("ASH-RESAVE", ref, "ok=", ok)
print("ASH-RESAVE done", len(todo))
