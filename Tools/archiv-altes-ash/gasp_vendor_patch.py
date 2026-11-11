"""Wiederholbare Anpassungen an Vendor/GASP (git-ignoriert, Plan 2026-10-11-gasp-bewegung-mischform Task 1).
ESRPG und GASP haben beide ein Enum E_Stance -> DSL-Kennung mehrdeutig (Probe 11.10.). Hier wird GASPs Enum zu E_GASPStance;
rename_asset schreibt alle Verweise um, danach werden die Weiterleitungen im Ordner aufgelöst.
Aufruf: ue_remote.py "G:/Game/Tools/gasp_vendor_patch.py" --project Ash   (Editor offen, kein Play)"""
import unreal

TAG = "ASH-GASPPATCH"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("PIE läuft")
ar = unreal.AssetRegistryHelpers.get_asset_registry()
flt = unreal.ARFilter(package_paths=["/Game/Vendor/GASP"], recursive_paths=True,
                      class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "UserDefinedEnum")])
hits = [a for a in ar.get_assets(flt) if str(a.asset_name) in ("E_Stance", "E_GASPStance")]
if not hits:
    raise RuntimeError(f"{TAG}: GASP-Enum E_Stance nicht gefunden")
a = hits[0]
if str(a.asset_name) == "E_Stance":
    old = str(a.package_name)
    new = old.rsplit("/", 1)[0] + "/E_GASPStance"
    if not unreal.EditorAssetLibrary.rename_asset(old, new):
        raise RuntimeError(f"{TAG}: Umbenennen fehlgeschlagen")
    print(f"{TAG} {old} -> {new}")
else:
    print(f"{TAG} schon umbenannt: {a.package_name}")
redirs = [r for r in ar.get_assets(unreal.ARFilter(package_paths=["/Game/Vendor/GASP"], recursive_paths=True,
                                                    class_paths=[unreal.TopLevelAssetPath("/Script/CoreUObject", "ObjectRedirector")]))]
if redirs:
    unreal.AssetToolsHelpers.get_asset_tools().fixup_referencers([unreal.load_asset(str(r.package_name)) for r in redirs])
print(f"{TAG} Weiterleitungen aufgelöst: {len(redirs)}")
