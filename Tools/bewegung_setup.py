"""Eigene Bewegung (Plan docs/superpowers/plans/2026-10-12-eigene-bewegung-survival-pack.md), Python-Schritte im Ash-Editor.
Aufruf: ue_remote.py "G:/Game/Tools/bewegung_setup.py <teil>" --project Ash   (kein Play)"""
import sys
import unreal
sys.stdout.reconfigure(encoding="utf-8")
TAG = "ASH-BEW"
PART = sys.argv[1] if len(sys.argv) > 1 else ""
V = "/Game/Vendor/SimpleSurvivalAnimationPack"
B = "/Game/Ash/Characters/Animations/Bewegung"
MH = B + "/MH"
eal = unreal.EditorAssetLibrary
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError(f"{TAG}: Play läuft")


def fail(t):
    raise RuntimeError(f"{TAG} FEHLER {t}")


if PART == "vendor_pruefen":
    # 839 Dateien + Demo-Karte; Skelett am neuen Ort, ohne Lager-Verknüpfung
    n = len(eal.list_assets(V, recursive=True, include_folder=False))
    a = unreal.load_asset(V + "/Animation/Sequence/BH/Walk/AS_BH_Walk_F_Seq")
    sk = a.get_editor_property("skeleton") if a else None
    comp = list(sk.get_editor_property("compatible_skeletons")) if sk else None
    print(TAG, "Dateien", n, "Skelett", sk.get_path_name() if sk else None, "kompatibel", comp)
    if n < 839 or not sk or not sk.get_path_name().startswith(V + "/Demo/Characters/Mannequins/Meshes/SK_Mannequin") or comp:
        fail("Paket unvollständig, Skelett falsch oder noch mit dem Lager verknüpft")
    print(TAG, "vendor_pruefen OK")


def component_z(seq, bone, t):
    # Höhe im Komponenten-Raum: lokale Posen von root bis zum Knochen aufmultiplizieren
    xf = unreal.Transform()
    for n in reversed(list(unreal.AnimationLibrary.find_bone_path_to_root(seq, bone))):
        xf = unreal.MathLibrary.compose_transforms(unreal.AnimationLibrary.get_bone_pose_for_time(seq, n, t, False), xf)
    return xf.translation.z


def measure(seq):
    # mittlere Beckenhöhe und tiefster Fußballen über 9 Zeitpunkte
    L = seq.get_play_length()
    ts = [L * i / 8.0 for i in range(9)]
    pel = sum(component_z(seq, "pelvis", t) for t in ts) / len(ts)
    ball = min(min(component_z(seq, "ball_l", t), component_z(seq, "ball_r", t)) for t in ts)
    return pel, ball


if PART == "probe":
    jess = unreal.load_asset("/Game/Ash/Characters/Animations/Retargeted/A_Jess_Idle_MH")
    neu = unreal.load_asset(MH + "/AS_BH_Idle_Seq_MH")
    if not neu:
        fail("AS_BH_Idle_Seq_MH fehlt (erst umrechner + probe_umrechnen)")
    (pj, bj), (pn, bn) = measure(jess), measure(neu)
    print(TAG, f"Becken Jess {pj:.1f} / neu {pn:.1f} cm, tiefster Fußballen Jess {bj:.1f} / neu {bn:.1f} cm")
    if abs(pn - pj) > 6.0 or bn < -2.0 or bn > 6.0:
        fail("Umrechnung: Becken oder Fuß falsch (Gewand/Zehenspitzen-Fehler wie 29.09.)")
    print(TAG, "probe OK")


if PART == "umrechner":
    # Muster create_retarget.py; Quelle = Kopie des Paket-IK-Rigs (UE5-Mannequin), Ziel = Epics IK_MH_IKRig
    at = unreal.AssetToolsHelpers.get_asset_tools()
    SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
    manny = unreal.load_asset(V + "/Demo/Characters/Mannequins/Meshes/SKM_Manny_Simple")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    ik_mh = unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/IK_MH_IKRig")
    if not eal.does_asset_exist(B + "/IK_AshManny"):
        eal.duplicate_asset(V + "/Demo/Characters/Mannequins/Rigs/IK_Mannequin", B + "/IK_AshManny")
    ik = unreal.load_asset(B + "/IK_AshManny")
    rtg = unreal.load_asset(B + "/RTG_AshManny_To_MH") or at.create_asset("RTG_AshManny_To_MH", B, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(SRC, ik)
    rc.set_ik_rig(TGT, ik_mh)
    rc.set_preview_mesh(SRC, manny)
    rc.set_preview_mesh(TGT, mh_mesh)
    if rc.get_num_retarget_ops() == 0:
        rc.add_default_ops()
    rc.assign_ik_rig_to_all_ops(SRC, ik)
    rc.assign_ik_rig_to_all_ops(TGT, ik_mh)
    # Root Motion: Ziel-Wurzel root, sonst Becken auf Bodenhöhe (Gewand-Fehler 29.09.)
    root_op = rc.get_op_controller(rc.get_index_of_op_by_name("Root Motion"))
    root_op.set_source_root_bone("root")
    root_op.set_target_root_bone("root")
    root_op.set_target_pelvis_bone("pelvis")
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    tc = unreal.IKRigController.get_controller(ik_mh)
    for c in tc.get_retarget_chains():
        if str(c.get_editor_property("chain_name")) == "Root":
            rc.set_source_chain("None", "Root")
    print(TAG, "Zuordnung", [f"{c.get_editor_property('chain_name')}<-{rc.get_source_chain(c.get_editor_property('chain_name'))}" for c in tc.get_retarget_chains()])
    ik.modify()
    rtg.modify()
    eal.save_loaded_asset(ik, only_if_is_dirty=False)
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    print(TAG, "umrechner OK")


def retarget(paths, refs):
    manny = unreal.load_asset(V + "/Demo/Characters/Mannequins/Meshes/SKM_Manny_Simple")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    rtg = unreal.load_asset(B + "/RTG_AshManny_To_MH")
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    data = [reg.get_assets_by_package_name(p)[0] for p in paths]
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, manny, mh_mesh, rtg, "", "", "", "_MH", MH, refs, False, True)
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    return res


if PART == "probe_umrechnen":
    r = retarget([V + "/Animation/Sequence/BH/Idle/AS_BH_Idle_Seq"], False)
    print(TAG, "probe_umrechnen", [str(x.package_name) for x in r])
