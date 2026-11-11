# Prüft das Fab-Paket Dynamic Volumetric Sky nach dem Umzug nach /Game/Vendor/DynamicVolumetricSky (30.09.2026):
# 122 Assets am neuen Ort, nichts am alten, die Wetter-Bausteine laden, und kein Asset verweist noch auf den alten Pfad.
# Bekannt: BP_DVSMovieRenderQueue (Film-Aufnahme) braucht das Plugin Movie Render Queue, das Ash nicht lädt → ungenutzt.
import unreal

NEW, OLD = "/Game/Vendor/DynamicVolumetricSky", "/Game/DynamicVolumetricSky"
KEY = ["Blueprints/BP_DynamicVolumetricSky", "Blueprints/BP_DVSOcclusionComponent", "Particles/RainNiagaraSystem",
       "Particles/SnowNiagaraSystem", "Materials/PP/MI_RainEffect"]
ar = unreal.AssetRegistryHelpers.get_asset_registry()
errs = []
assets = ar.get_assets_by_path(NEW, recursive=True)
if len(assets) != 122:
    errs.append(f"{len(assets)} Assets statt 122")
if ar.get_assets_by_path(OLD, recursive=True):
    errs.append("am alten Ort liegt noch etwas")
for k in KEY:
    if not unreal.EditorAssetLibrary.does_asset_exist(f"{NEW}/{k}") or unreal.load_asset(f"{NEW}/{k}") is None:
        errs.append(f"{k} lädt nicht")
opts = unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True)
for a in assets:
    for d in ar.get_dependencies(a.package_name, opts) or []:
        if str(d).startswith(OLD + "/"):
            errs.append(f"{a.package_name} verweist auf {d}")
print("DVS CHECK " + ("PASSED" if not errs else "FAILED: " + " | ".join(errs[:15])))
