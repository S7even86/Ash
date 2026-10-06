"""Importiert Quaternius Universal Animation Library 1+2 (Standard, CC0) ins Lager nach /Game/Vendor/QuaterniusUAL/.
Einstellungen nach Quaternius' Unreal_Setup.png: Skelett None (beim ersten Import), Animationen an, 30 Hz backen, auf
ganze Frames einrasten. Weitere Dateien nutzen das Skelett des ersten Imports (gleiches Universal-Rig).
Aufruf: ue_remote.py "G:/Game/Tools/lager_import_ual.py <Schlüssel|alle>" --project AshLager"""
import sys
import unreal

TAG = "ASH-UAL"
DST = "/Game/Vendor/QuaterniusUAL"
U1 = "G:/UnrealAssets/Universal Animation Library[Standard]/Universal Animation Library[Standard]/Unreal-Godot/"
U2 = "G:/UnrealAssets/Universal Animation Library 2[Standard]/Universal Animation Library 2[Standard]/"
FILES = {  # Schlüssel: (Datei, Zielordner, nur Animationen)
    "ual1_rm": (U1 + "UAL1_Standard_RM.glb", "UAL1_RM", False),
    "ual1": (U1 + "UAL1_Standard.glb", "UAL1", True),
    "ual2_rm": (U2 + "Unreal-Godot/UAL2_Standard_RM.glb", "UAL2_RM", True),
    "ual2": (U2 + "Unreal-Godot/UAL2_Standard.glb", "UAL2", True),
    "mannequin_f": (U2 + "Female Mannequin/Unreal-Godot/Mannequin_F.glb", "Mannequin_F", False),
}

if not unreal.Paths.get_project_file_path().endswith("AshLager.uproject"):
    raise RuntimeError(f"{TAG}: läuft nicht im Lager")

reg = unreal.AssetRegistryHelpers.get_asset_registry()


def find(folder, cls):
    flt = unreal.ARFilter(package_paths=[folder], recursive_paths=True,
                          class_paths=[unreal.TopLevelAssetPath("/Script/Engine", cls)])
    return reg.get_assets(flt)


def base_skeleton():
    sk = find(DST + "/UAL1_RM", "Skeleton")
    return sk[0].get_asset() if sk else None


def run(key):
    path, sub, only_anims = FILES[key]
    folder = f"{DST}/{sub}"
    if find(folder, "AnimSequence") or find(folder, "SkeletalMesh"):
        print(f"{TAG} {key}: schon importiert ({folder}), übersprungen")
        return
    pipe = unreal.InterchangeGenericAssetsPipeline()
    common = pipe.get_editor_property("common_skeletal_meshes_and_animations_properties")
    skel = None if key == "ual1_rm" else base_skeleton()
    if key != "ual1_rm" and skel is None:
        raise RuntimeError(f"{TAG}: erst ual1_rm importieren (Basis-Skelett fehlt)")
    common.set_editor_property("skeleton", skel)
    common.set_editor_property("import_only_animations", only_anims)
    anim = pipe.get_editor_property("animation_pipeline")
    anim.set_editor_property("import_animations", True)
    anim.set_editor_property("use30_hz_to_bake_bone_animation", True)
    snap = [m for m in dir(unreal.InterchangeFrameAlignment) if "CLOSEST" in m.upper()]
    if snap:
        anim.set_editor_property("frame_alignment", getattr(unreal.InterchangeFrameAlignment, snap[0]))
    mesh = pipe.get_editor_property("mesh_pipeline")
    mesh.set_editor_property("build_nanite", False)
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.override_pipelines = [unreal.SoftObjectPath(pipe.get_path_name())]
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    src = unreal.InterchangeManager.create_source_data(path)
    ok = mgr.import_asset(folder, src, params)
    unreal.EditorAssetLibrary.save_directory(folder, only_if_is_dirty=True, recursive=True)
    n_anim = len(find(folder, "AnimSequence"))
    n_mesh = len(find(folder, "SkeletalMesh"))
    print(f"{TAG} {key}: import={bool(ok)} snap={snap[:1]} Animationen={n_anim} SkeletalMeshes={n_mesh} Ordner={folder}")


keys = list(FILES) if (len(sys.argv) < 2 or sys.argv[1] == "alle") else [sys.argv[1]]
for k in keys:
    run(k)
print(f"{TAG} fertig: {keys}")
