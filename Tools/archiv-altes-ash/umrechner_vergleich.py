"""Umrechner-Vergleich (Übergabe Chat „Animationen“ 13.10., S7even: „Ja, jetzt“): dieselben GASP-Läufe dreimal auf den MetaHuman.
V1 = RTG_AshUEFN_To_MH wie er ist, V2 = automatisch erzeugt (Auto-Ketten + Auto-FBIK + Pose angeglichen),
V3 = V1 + Epics Schritte aus RTG_MH_IKRig (Stride Warp, Speed Plant, Pole Vector) + angeglichene Retarget-Pose,
V4 = V1, aber Wurzelbewegung aus dem MetaHuman-Becken statt 1:1 aus der Quelle (MH-Beine kürzer -> sonst Fußgleiten).
Messung ohne Root Lock (Wurzel läuft mit): Standfuß-Gleiten (cm/s), Fußhub, Wurzeltempo, Beckenhöhe; Quelle als Bezug.
Aufruf (Ash offen, kein Play): ue_remote.py "G:/Game/Tools/umrechner_vergleich.py [bauen|messen|aufraeumen]" --project Ash
Ablage nur zum Vergleich: /Game/Ash/Dev/Spike/Umrechner (aufraeumen löscht sie)."""
import sys
import unreal

TAG = "ASH-RTGV"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError(f"{TAG}: Play läuft")
PART = sys.argv[1] if len(sys.argv) > 1 else "messen"
D = "/Game/Ash/Dev/Spike/Umrechner"
GV = "/Game/Vendor/GASP/Characters/UEFN_Mannequin"
ANIMS = ["M_Neutral_Walk_Loop_F", "M_Neutral_Run_Loop_F", "M_Neutral_Walk_Loop_LL"]
V1 = "/Game/Ash/Characters/Animations/GASP/RTG_AshUEFN_To_MH"
SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
eal = unreal.EditorAssetLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
uefn = unreal.load_asset(GV + "/Meshes/SKM_UEFN_Mannequin")
mh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")


def finger_regel(rc, tc):
    # MH-Mittelhand nur aus einer Mittelhand-Kette (sonst „gebrochene“ Finger, Bogen 13.10.), Root ohne Quelle
    for c in tc.get_retarget_chains():
        cn = str(c.get_editor_property("chain_name"))
        if cn == "Root" or ("Metacarpal" in cn and "Metacarpal" not in str(rc.get_source_chain(cn))):
            rc.set_source_chain("None", cn)


def wurzel_op(rc):
    i = rc.get_index_of_op_by_name("Root Motion")
    if i >= 0:
        o = rc.get_op_controller(i)
        o.set_source_root_bone("root")
        o.set_target_root_bone("root")
        o.set_target_pelvis_bone("pelvis")


def epic_ops(rc):
    # Reihenfolge wie RTG_MH_IKRig: Pelvis, FK, Stride Warp, Speed Plant, Run IK, Pole Vector, (Root Motion), Curves
    fk = rc.get_index_of_op_by_name("FK Chains")
    if fk < 0:
        fk = rc.get_index_of_op_by_name("Retarget FK Chains")
    for k, t in enumerate(("/Script/IKRig.IKRetargetStrideWarpingOp", "/Script/IKRig.IKRetargetSpeedPlantingOp")):
        rc.move_retarget_op_in_stack(rc.add_retarget_op(t), fk + 1 + k)
    ik = rc.get_index_of_op_by_name("Run IK Rig")
    rc.move_retarget_op_in_stack(rc.add_retarget_op("/Script/IKRig.IKRetargetAlignPoleVectorOp"), ik + 1)


def pose_angleichen(rc):
    rc.create_retarget_pose("AshAngeglichen", TGT)
    rc.auto_align_all_bones(TGT)


def bauen():
    mh_ik = unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/IK_MH_IKRig")
    tc = unreal.IKRigController.get_controller(mh_ik)
    out = {}
    # V2: alles automatisch (wie „Retarget Animations“ → automatisch erzeugen)
    rigs = {}
    for name, mesh in (("IK_Auto_UEFN", uefn), ("IK_Auto_MH", mh)):
        ik = unreal.load_asset(f"{D}/{name}") or at.create_asset(name, D, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
        ic = unreal.IKRigController.get_controller(ik)
        ic.set_skeletal_mesh(mesh)
        if not ic.get_retarget_chains():
            ic.apply_auto_generated_retarget_definition()
        if ic.get_num_solvers() == 0:
            ic.apply_auto_fbik()
        eal.save_loaded_asset(ik, only_if_is_dirty=False)
        rigs[name] = ik
    for vn, src_ik, tgt_ik in (("V2", rigs["IK_Auto_UEFN"], rigs["IK_Auto_MH"]), ("V3", None, None)):
        path = f"{D}/RTG_{vn}"
        if vn == "V3":
            rtg = unreal.load_asset(path) or eal.duplicate_asset(V1, path)
        else:
            rtg = unreal.load_asset(path) or at.create_asset(f"RTG_{vn}", D, unreal.IKRetargeter, unreal.IKRetargetFactory())
        rc = unreal.IKRetargeterController.get_controller(rtg)
        if vn == "V2":
            rc.set_ik_rig(SRC, src_ik)
            rc.set_ik_rig(TGT, tgt_ik)
            rc.set_preview_mesh(SRC, uefn)
            rc.set_preview_mesh(TGT, mh)
            if rc.get_num_retarget_ops() == 0:
                rc.add_default_ops()
            rc.assign_ik_rig_to_all_ops(SRC, src_ik)
            rc.assign_ik_rig_to_all_ops(TGT, tgt_ik)
            rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
            wurzel_op(rc)
            finger_regel(rc, unreal.IKRigController.get_controller(tgt_ik))
            pose_angleichen(rc)
        else:
            if any("Stride" in str(rc.get_op_name(i)) for i in range(rc.get_num_retarget_ops())):   # neu aufbauen
                rtg = None
                eal.delete_asset(path)
                rtg = eal.duplicate_asset(V1, path)
                rc = unreal.IKRetargeterController.get_controller(rtg)
            epic_ops(rc)
            rc.assign_ik_rig_to_all_ops(TGT, mh_ik)
            print(TAG, "V3 Wurzel-Op", [str(rc.get_op_name(i)) for i in range(rc.get_num_retarget_ops())])
            for i in range(rc.get_num_retarget_ops()):
                rc.run_op_initial_setup(i)
            wurzel_op(rc)   # Grundeinrichtung setzt die Wurzel-Knochen zurück (1. Lauf: Wurzeltempo 0)
            pose_angleichen(rc)
        out[vn] = [str(rc.get_op_name(i)) for i in range(rc.get_num_retarget_ops())]
        rtg.modify()
        eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    # V4: Wurzel folgt dem Ziel-Becken (GenerateFromTargetPelvis)
    v4 = unreal.load_asset(f"{D}/RTG_V4") or eal.duplicate_asset(V1, f"{D}/RTG_V4")
    c4 = unreal.IKRetargeterController.get_controller(v4)
    oc = c4.get_op_controller(c4.get_index_of_op_by_name("Root Motion"))
    st = oc.get_settings()
    st.import_text(st.export_text().replace("RootMotionSource=CopyFromSourceRoot", "RootMotionSource=GenerateFromTargetPelvis"))
    oc.set_settings(st)
    out["V4"] = oc.get_settings().export_text()[:120]
    v4.modify()
    eal.save_loaded_asset(v4, only_if_is_dirty=False)
    # alle Varianten umrechnen (V1 = vorhandener Umrechner, nur in den Vergleichsordner)
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    data = [next(a for a in reg.get_assets_by_path(GV + "/Animations", recursive=True) if str(a.asset_name) == n) for n in ANIMS]
    for vn, path in (("V1", V1), ("V2", f"{D}/RTG_V2"), ("V3", f"{D}/RTG_V3"), ("V4", f"{D}/RTG_V4")):
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, uefn, mh, unreal.load_asset(path), "", "", "", f"_{vn}", D, False, False, True)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    print(TAG, "bauen", out)


def kette(seq, bone, t):
    xf = unreal.Transform()
    for b in reversed(list(unreal.AnimationLibrary.find_bone_path_to_root(seq, bone))):
        xf = unreal.MathLibrary.compose_transforms(unreal.AnimationLibrary.get_bone_pose_for_time(seq, b, t, False), xf)
    return xf.translation


def messen_eine(seq):
    # Standfuß = Fußballen im untersten 2 cm seiner Bahn (Wurzel inklusive) -> waagerechtes Gleiten; 0 = klebt am Boden
    L = seq.get_play_length()
    n = max(int(L * 60), 8)
    r = {}
    for side in ("l", "r"):
        pts = [kette(seq, f"ball_{side}", L * i / n) for i in range(n + 1)]
        lo = min(p.z for p in pts)
        pl = [i for i in range(n) if pts[i].z < lo + 2.0 and pts[i + 1].z < lo + 2.0]
        v = [((pts[i + 1].x - pts[i].x) ** 2 + (pts[i + 1].y - pts[i].y) ** 2) ** 0.5 * n / L for i in pl]
        r[side] = (round(sum(v) / len(v)) if v else -1, round(max(p.z for p in pts) - lo, 1))
    a, b = kette(seq, "root", 0.0), kette(seq, "root", L)
    tempo = ((b.x - a.x) ** 2 + (b.y - a.y) ** 2) ** 0.5 / L
    becken = sum(kette(seq, "pelvis", L * i / 12).z for i in range(12)) / 12
    return f"Gleiten l/r {r['l'][0]}/{r['r'][0]} cm/s, Hub l/r {r['l'][1]}/{r['r'][1]} cm, Wurzel {tempo:.0f} cm/s, Becken {becken:.0f} cm"


def messen():
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    for n in ANIMS:
        src = next(a for a in reg.get_assets_by_path(GV + "/Animations", recursive=True) if str(a.asset_name) == n).get_asset()
        print(TAG, n, "Quelle (UEFN):", messen_eine(src))
        for vn in ("V1", "V2", "V3", "V4"):
            s = unreal.load_asset(f"{D}/{n}_{vn}")
            print(TAG, n, vn + ":", messen_eine(s) if s else "fehlt")


if PART == "bauen":
    bauen()
    messen()
elif PART == "messen":
    messen()
elif PART == "aufraeumen":
    print(TAG, "aufraeumen", eal.delete_directory(D))
