# AshLager: FBX-Animationen aus G:/AshLager/Import/<Datum>/Animations/<Ordner> nach /Game/Vendor/Animations/<Ordner>.
# Die erste Datei legt das Skelett an (/Game/Vendor/Animations/<Ordner>), alle weiteren nutzen es (wie lager_import_ual.py).
# Aufruf (Lager geschlossen): UnrealEditor-Cmd.exe G:/AshLager/AshLager/AshLager.uproject -run=pythonscript
#   -script="G:/Game/Tools/lager_import_anims.py 2026-10-10 Poses,Idle" -unattended -nullrhi   (Ordner optional)
import os
import sys
import unreal

ARGS = [a for a in sys.argv[1:] if not a.endswith(".py")]
DATE = ARGS[0]
ONLY = ARGS[1].split(",") if len(ARGS) > 1 else None
SRC = f"G:/AshLager/Import/{DATE}/Animations"
DEST = os.environ.get("ASH_DEST", "/Game/Vendor/Animations")
reg = unreal.AssetRegistryHelpers.get_asset_registry()
mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
SKEL = unreal.load_asset(os.environ["ASH_SKEL"]).get_editor_property("skeleton") if os.environ.get("ASH_SKEL") else None


def skeletons():
    flt = unreal.ARFilter(package_paths=[DEST], recursive_paths=True,
                          class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "Skeleton")])
    return reg.get_assets(flt)


def import_one(f, folder):
    pipe = unreal.InterchangeGenericAssetsPipeline()
    common = pipe.get_editor_property("common_skeletal_meshes_and_animations_properties")
    common.set_editor_property("skeleton", SKEL)
    common.set_editor_property("import_only_animations", SKEL is not None)
    anim = pipe.get_editor_property("animation_pipeline")
    anim.set_editor_property("import_animations", True)
    pipe.get_editor_property("mesh_pipeline").set_editor_property("build_nanite", False)
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.override_pipelines = [unreal.SoftObjectPath(pipe.get_path_name())]
    return mgr.import_asset(folder, unreal.InterchangeManager.create_source_data(f), params)


for name in sorted(os.listdir(SRC)):
    folder = os.path.join(SRC, name)
    if not os.path.isdir(folder) or (ONLY and name not in ONLY):
        continue
    dest = f"{DEST}/{name}"
    walk = sorted(os.path.join(r, x) for r, _, fs in os.walk(folder) for x in fs if x.lower().endswith(".fbx"))
    for i, f in enumerate(walk):
        sub = os.path.relpath(os.path.dirname(f), folder).replace(os.sep, "/")
        import_one(f, dest if sub == "." else f"{dest}/{sub}")
        if SKEL is None:
            sk = skeletons()
            SKEL = sk[0].get_asset() if sk else None
            unreal.log_warning(f"ASHANIM skeleton={SKEL.get_path_name() if SKEL else None}")
        if i % 40 == 39:
            unreal.EditorAssetLibrary.save_directory(dest, only_if_is_dirty=True, recursive=True)
            unreal.SystemLibrary.collect_garbage()
    unreal.EditorAssetLibrary.save_directory(dest, only_if_is_dirty=True, recursive=True)
    unreal.log_warning(f"ASHANIM {name}: {len(unreal.EditorAssetLibrary.list_assets(dest, True, False))} assets")
