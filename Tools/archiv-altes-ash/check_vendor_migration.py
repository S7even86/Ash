"""Prüft ein migriertes Pack in Ash (Spec AshLager §6). Aufruf: ue_remote.py "check_vendor_migration.py <Pack>" --project Ash
Letzte Zeile: ASH-MIGCHECK PASSED ... oder ASH-MIGCHECK FAILED ..."""
import os
import sys
import unreal

TAG = "ASH-MIGCHECK"
KNOWN_TOP = {"Ash", "Collections", "Developers", "EasySurvivalRPG", "Localization", "FreeAnimsMixPack", "MetaHumans", "Splash", "Vendor",
             "UltraDynamicSky", "__ExternalActors__", "__ExternalObjects__"}


def fail(msg):
    print(f"{TAG} FAILED {msg}")
    raise RuntimeError(msg)


if len(sys.argv) < 2:
    fail("Parameter <Pack> fehlt")
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    fail("PIE läuft – erst beenden")

pack = sys.argv[1]
SUB = sys.argv[2] if len(sys.argv) > 2 else ""   # Kapitel Bauen 28.10.: nur /Game/Vendor/<Pack>/<SUB> laden (Speicher, 131 Nanite-Modelle)
root = f"/Game/Vendor/{pack}" + (f"/{SUB}" if SUB else "")
eal = unreal.EditorAssetLibrary
ar = unreal.AssetRegistryHelpers.get_asset_registry()
ar.scan_paths_synchronous([root], True)
hard = unreal.AssetRegistryDependencyOptions(
    include_soft_package_references=False, include_hard_package_references=True,
    include_searchable_names=False, include_soft_management_references=False,
    include_hard_management_references=False)

problems = []
assets = ar.get_assets_by_path(root, recursive=True)
if not assets:
    problems.append(f"keine Assets unter {root}")
content_dir = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
extra = sorted(set(os.listdir(content_dir)) - KNOWN_TOP)
if extra:
    problems.append(f"unbekannte Einträge oben in Content: {extra}")

counts = {}
for a in assets:
    pkg = str(a.package_name)
    cls = str(a.asset_class_path.asset_name)
    counts[cls] = counts.get(cls, 0) + 1
    obj = eal.load_asset(f"{pkg}.{a.asset_name}")
    if obj is None:
        problems.append(f"lädt nicht: {pkg}")
        continue
    for dep in ar.get_dependencies(a.package_name, hard) or []:
        dep = str(dep)
        if not dep.startswith("/Script/") and not ar.get_assets_by_package_name(dep):
            problems.append(f"{pkg} -> fehlt {dep}")
    if cls == "SkeletalMesh":
        if obj.get_editor_property("skeleton") is None:
            problems.append(f"{pkg}: kein Skelett")
        if obj.get_editor_property("physics_asset") is None:
            problems.append(f"{pkg}: kein Physics Asset")
        for i, slot in enumerate(obj.get_editor_property("materials")):
            if slot.get_editor_property("material_interface") is None:
                problems.append(f"{pkg}: Material-Slot {i} leer")
    elif cls == "AnimSequence":
        sk = obj.get_editor_property("skeleton")
        if sk is None or not sk.get_path_name().startswith(root + "/"):
            problems.append(f"{pkg}: Skelett {sk.get_path_name() if sk else None}")
    elif cls == "StaticMesh":
        for i, slot in enumerate(obj.get_editor_property("static_materials")):
            if slot.get_editor_property("material_interface") is None:
                problems.append(f"{pkg}: Material-Slot {i} leer")

for p in problems[:40]:
    print(f"{TAG} PROBLEM {p}")
summary = " ".join(f"{k}={v}" for k, v in sorted(counts.items()))
if problems:
    fail(f"{len(problems)} Probleme, {len(assets)} Assets ({summary})")
print(f"{TAG} PASSED {len(assets)} Assets ({summary})")
