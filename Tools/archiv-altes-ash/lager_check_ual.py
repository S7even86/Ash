"""Prüft den UAL-Import im Lager: Anzahl, Skelett, Bildrate, Root Motion, Namen. Nur lesend.
Aufruf: ue_remote.py "G:/Game/Tools/lager_check_ual.py" --project AshLager"""
import unreal

TAG = "ASH-UALCHECK"
DST = "/Game/Vendor/QuaterniusUAL"
reg = unreal.AssetRegistryHelpers.get_asset_registry()
ok = True
for sub in ["UAL1_RM", "UAL1", "UAL2_RM", "UAL2", "Mannequin_F"]:
    folder = f"{DST}/{sub}"
    anims = reg.get_assets(unreal.ARFilter(package_paths=[folder], recursive_paths=True,
                                           class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "AnimSequence")]))
    meshes = reg.get_assets(unreal.ARFilter(package_paths=[folder], recursive_paths=True,
                                            class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")]))
    skels, rates, rm = set(), set(), 0
    names = []
    for a in anims:
        seq = a.get_asset()
        skels.add(seq.get_editor_property("skeleton").get_path_name())
        ln = unreal.AnimationLibrary.get_sequence_length(seq)
        rates.add(round(unreal.AnimationLibrary.get_num_frames(seq) / ln) if ln > 0 else 0)
        rm += 1 if seq.get_editor_property("enable_root_motion") else 0
        names.append(str(a.asset_name).replace("UAL1_Standard_RM", "").replace("UAL2_Standard_RM", "")
                     .replace("UAL1_Standard", "").replace("UAL2_Standard", ""))
    for m in meshes:
        skels.add(m.get_asset().get_editor_property("skeleton").get_path_name())
    print(f"{TAG} {sub}: Animationen={len(anims)} Meshes={len(meshes)} Bildrate={sorted(rates)} RootMotionAn={rm} Skelette={sorted(skels)}")
    if sub in ("UAL2_RM",):
        print(f"{TAG} {sub} Namen: {', '.join(sorted(names))}")
    if len(skels) != 1:
        ok = False
print(f"{TAG} {'PASSED' if ok else 'FAILED'}")
