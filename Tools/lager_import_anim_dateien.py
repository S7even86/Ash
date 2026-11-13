"""Anims-Lager: FBX/GLB-Animationspakete (ohne .uasset) per Interchange importieren.

Quellen sind vorher nach J:/Lager/_entpack_anims/<Paket>/ entpackt. Je Auftrag: Zielordner, Dateien,
Skelett (None = erste Datei legt es an; "Ordner" = Skelett aus anderem Auftrag; "/Game/…" = vorhandenes),
nur_anims (False = auch Mesh). Unterordner der Quelle bleiben erhalten. Bereits befüllte Ziele werden übersprungen.
Aufruf: UnrealEditor-Cmd.exe J:/Lager/AshLager_Anims/AshLager_Anims.uproject -run=pythonscript
        -script="G:/Game/Tools/lager_import_anim_dateien.py [Auftrag,…]" -unattended -nullrhi
Herkunft: Tools/archiv-altes-ash/lager_import_ual.py + lager_import_anims.py (altes Lager G:/AshLager).
"""
import os
import sys
import unreal

TAG = "ASHANIM"
S = "J:/Lager/_entpack_anims"
U1 = f"{S}/UAL1/Universal Animation Library[Standard]/Unreal-Godot"
U2 = f"{S}/UAL2/Universal Animation Library 2[Standard]"


def fbx(ordner):
    return sorted(os.path.join(r, f).replace("\\", "/") for r, _, fs in os.walk(ordner) for f in fs
                  if f.lower().endswith(".fbx"))


AUFTRAEGE = {  # Name: (Zielordner, Dateien-Basis, Dateien, Skelett, nur_anims)
    "ual1_rm": ("QuaterniusUAL/UAL1_RM", U1, [f"{U1}/UAL1_Standard_RM.glb"], None, False),
    "ual1": ("QuaterniusUAL/UAL1", U1, [f"{U1}/UAL1_Standard.glb"], "QuaterniusUAL/UAL1_RM", True),
    "ual2_rm": ("QuaterniusUAL/UAL2_RM", U2, [f"{U2}/Unreal-Godot/UAL2_Standard_RM.glb"], "QuaterniusUAL/UAL1_RM", True),
    "ual2": ("QuaterniusUAL/UAL2", U2, [f"{U2}/Unreal-Godot/UAL2_Standard.glb"], "QuaterniusUAL/UAL1_RM", True),
    "mannequin_f": ("QuaterniusUAL/Mannequin_F", U2, [f"{U2}/Female Mannequin/Unreal-Godot/Mannequin_F.glb"],
                    "QuaterniusUAL/UAL1_RM", False),
    "motifect_loco": ("Motifect_Locomotion", f"{S}/MotifectLoco/Animations", fbx(f"{S}/MotifectLoco/Animations"), None, False),
    "motifect_magic": ("Motifect_Magic", f"{S}/MotifectMagic/Animations", fbx(f"{S}/MotifectMagic/Animations"), None, False),
    "gasp": ("GASP_Animations", f"{S}/GASP/Animations", fbx(f"{S}/GASP/Animations"),
             "/Game/Characters/Mannequins/Meshes/SK_Mannequin", True),
}
reg = unreal.AssetRegistryHelpers.get_asset_registry()
mgr = unreal.InterchangeManager.get_interchange_manager_scripted()


def finde(ordner, cls):
    flt = unreal.ARFilter(package_paths=[ordner], recursive_paths=True,
                          class_paths=[unreal.TopLevelAssetPath("/Script/Engine", cls)])
    return reg.get_assets(flt)


def skelett(angabe):
    if angabe is None:
        return None
    if angabe.startswith("/Game/"):
        a = unreal.load_asset(angabe)
        return a if isinstance(a, unreal.Skeleton) else a.get_editor_property("skeleton")
    sk = finde(f"/Game/{angabe}", "Skeleton")
    if not sk:
        raise RuntimeError(f"{TAG}: Skelett in /Game/{angabe} fehlt, Auftrag davor zuerst")
    return sk[0].get_asset()


def importiere(datei, ziel, skel, nur_anims):
    pipe = unreal.InterchangeGenericAssetsPipeline()
    common = pipe.get_editor_property("common_skeletal_meshes_and_animations_properties")
    common.set_editor_property("skeleton", skel)
    common.set_editor_property("import_only_animations", nur_anims)
    anim = pipe.get_editor_property("animation_pipeline")
    anim.set_editor_property("import_animations", True)
    pipe.get_editor_property("mesh_pipeline").set_editor_property("build_nanite", False)
    params = unreal.ImportAssetParameters()
    params.is_automated = True
    params.override_pipelines = [unreal.SoftObjectPath(pipe.get_path_name())]
    return mgr.import_asset(ziel, unreal.InterchangeManager.create_source_data(datei), params)


def lauf(name):
    ordner, basis, dateien, skel_angabe, nur_anims = AUFTRAEGE[name]
    ziel = f"/Game/{ordner}"
    if finde(ziel, "AnimSequence"):
        unreal.log_warning(f"{TAG} {name}: schon importiert, übersprungen")
        return
    if not dateien or not all(os.path.isfile(d) for d in dateien):
        unreal.log_warning(f"{TAG} {name}: Quelle fehlt ({len(dateien)} Dateien)")
        return
    skel = skelett(skel_angabe)
    for i, d in enumerate(dateien):
        sub = os.path.relpath(os.path.dirname(d), basis).replace("\\", "/")
        importiere(d, ziel if sub == "." else f"{ziel}/{sub}", skel, nur_anims if skel else False)
        if skel is None:  # erste Datei hat Skelett + Mesh angelegt, Rest nur Animationen
            sk = finde(ziel, "Skeleton")
            skel = sk[0].get_asset() if sk else None
            nur_anims = True
        if i % 40 == 39:
            unreal.EditorAssetLibrary.save_directory(ziel, only_if_is_dirty=True, recursive=True)
            unreal.SystemLibrary.collect_garbage()
    unreal.EditorAssetLibrary.save_directory(ziel, only_if_is_dirty=True, recursive=True)
    unreal.log_warning(f"{TAG} {name}: {len(dateien)} Dateien, {len(finde(ziel, 'AnimSequence'))} Animationen, "
                       f"Skelett {skel.get_path_name() if skel else None}")


args = [a for a in sys.argv[1:] if not a.endswith(".py")]
for n in (args[0].split(",") if args else list(AUFTRAEGE)):
    lauf(n)
unreal.log_warning(f"{TAG} fertig")
