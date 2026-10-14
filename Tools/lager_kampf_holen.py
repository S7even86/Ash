"""Lager (14.10., Kapitel 2 unbewaffneter Kampf): Mixamo-Faustkampf-FBX von I: importieren (Interchange, Muster lager_import_ual.py).
Die anderen neuen Quellen kopiert Tools/lager_kampf_holen.sh auf Datei-Ebene (Fight Animations Pack, Hyper-Fäuste, CMU-Boxen).
Ziel /Game/Vendor/MixamoKampf: erste Datei mit Modell (legt Skelett an), danach nur Animationen auf diesem Skelett.
Aufruf: ue_remote.py G:/Game/Tools/lager_kampf_holen.py --project AshLager --timeout 600   (Lager offen, kein Play)"""
import glob
import os
import unreal

TAG = "ASH-KAMPFHOLEN"
SRC = "I:/UnrealAssets/Animations/Fighting Animations/Animations"
DST = "/Game/Vendor/MixamoKampf"
ar = unreal.AssetRegistryHelpers.get_asset_registry()


def find(cls):
    return [d for d in ar.get_assets_by_path(DST, recursive=True) if str(d.asset_class_path.asset_name) == cls]


def imp(path, skel):
    pipe = unreal.InterchangeGenericAssetsPipeline()
    common = pipe.get_editor_property("common_skeletal_meshes_and_animations_properties")
    common.set_editor_property("skeleton", skel)
    common.set_editor_property("import_only_animations", skel is not None)
    anim = pipe.get_editor_property("animation_pipeline")
    anim.set_editor_property("import_animations", True)
    pipe.get_editor_property("mesh_pipeline").set_editor_property("build_nanite", False)
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.override_pipelines = [unreal.SoftObjectPath(pipe.get_path_name())]
    ok = unreal.InterchangeManager.get_interchange_manager_scripted().import_asset(DST, unreal.InterchangeManager.create_source_data(path), params)
    unreal.EditorAssetLibrary.save_directory(DST, only_if_is_dirty=True, recursive=True)
    return bool(ok)


dateien = sorted(f for f in glob.glob(SRC + "/*.FBX") if not os.path.basename(f).lower().startswith("dying"))
# Interchange importiert im Hintergrund -> Lauf 1 legt Modell + Skelett an, Lauf 2 (nochmal starten) die übrigen Animationen
skel = next((d.get_asset() for d in ar.get_assets_by_path(DST, recursive=True) if str(d.asset_class_path.asset_name) == "Skeleton"), None)
schon = {str(d.asset_name) for d in find("AnimSequence")}
if not skel:
    imp(next(f for f in dateien if "Punching.FBX" in f), None)
    print(TAG, "Lauf 1: Modell + Skelett angestoßen – Skript nochmal starten")
else:
    for f in dateien:
        if not any(os.path.splitext(os.path.basename(f))[0].replace(" ", "_") in n for n in schon):
            imp(f, skel)
    print(TAG, "Animationen", len(find("AnimSequence")), [str(d.asset_name) for d in find("AnimSequence")])
