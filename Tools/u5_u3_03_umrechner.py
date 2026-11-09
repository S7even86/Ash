# U5 u3 Schritt 3 (trocken vorbereitet 09.11.): Umrechner-Kette auf den Ash-Körper umstellen (Entscheidung 09.11.: Laufzeit-Umrechnung bleibt).
#   IK_Metahuman: Skelett-Mesh → SKM_MH_Ash_M_BodyMesh (Proportionen für Pelvis Motion; Wurzel pelvis und 4 Ziele bleiben).
#   RTG_UE5Manny_Metahuman: Ziel-Vorschau Ash-Körper; neue Ziel-Retarget-Pose „Ash“ aus der Vorgabe, Arme per Auto-Align
#   (ChainToChain) an Manny, Beine zurückgesetzt (Lehre 29.09.: sonst Zehenspitzen), Wurzelversatz 0.
# Nichts an den Ops (Schritt 4). Werte vorher/nachher im Log, modify() vor dem Speichern (Lehre 29.09.: Controller markieren nicht).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_03_umrechner.py" --project Ash --timeout 120
import unreal

TAG = "ASH-U3-03"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
eal = unreal.EditorAssetLibrary
koerper = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
ik = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/Metahuman/IK_Metahuman")
rtg = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/Metahuman/RTG_UE5Manny_Metahuman")
for n, o in (("Ash-Körper", koerper), ("IK_Metahuman", ik), ("RTG_UE5Manny_Metahuman", rtg)):
    if not o:
        raise RuntimeError(f"{TAG}: {n} fehlt")

# IK-Rig
ikc = unreal.IKRigController.get_controller(ik)
print(f"{TAG} IK_Metahuman Mesh: {ikc.get_skeletal_mesh().get_name()} → {koerper.get_name()}")
if not ikc.is_skeletal_mesh_compatible(koerper):
    raise RuntimeError(f"{TAG}: Ash-Körper nicht mit IK_Metahuman kompatibel (Skelett prüfen: Umleitung auf Common greift?)")
ikc.set_skeletal_mesh(koerper)
ketten = [str(c.get_editor_property("chain_name")) for c in ikc.get_retarget_chains()]
ziele = [str(g.get_editor_property("goal_name")) for g in ikc.get_all_goals()]
print(f"{TAG} IK_Metahuman: Wurzel {ikc.get_retarget_root()}, {len(ketten)} Ketten, Ziele {ziele}, Löser {ikc.get_num_solvers()}")
if ikc.get_retarget_root() != "pelvis" or len(ziele) != 4:
    raise RuntimeError(f"{TAG}: IK-Rig nach Mesh-Wechsel unerwartet")
ik.modify()
eal.save_loaded_asset(ik, only_if_is_dirty=False)

# Umrechner
rc = unreal.IKRetargeterController.get_controller(rtg)
print(f"{TAG} Vorschau Ziel: {rc.get_preview_mesh(TGT).get_name()} → {koerper.get_name()}; Quelle bleibt {rc.get_preview_mesh(SRC).get_name()}")
rc.set_preview_mesh(TGT, koerper)
posen = list(rc.get_retarget_poses(TGT).keys())
if "Ash" not in [str(p) for p in posen]:
    rc.create_retarget_pose("Ash", TGT)
rc.set_current_retarget_pose("Ash", TGT)
rc.auto_align_all_bones(TGT)
LEGS = [f"{b}_{s}" for s in ("l", "r") for b in ("thigh", "calf", "foot", "ball")]
rc.reset_retarget_pose("Ash", LEGS, TGT)
rc.set_root_offset_in_retarget_pose(unreal.Vector(0, 0, 0), TGT)
arme = {b: round(rc.get_rotation_offset_for_retarget_pose_bone(b, TGT).rotator().yaw, 1) for b in ("clavicle_l", "upperarm_l", "lowerarm_l", "hand_l")}
print(f"{TAG} Pose „Ash“ (Ziel): Arm-Versatz Gier {arme}, Beine zurückgesetzt, Wurzelversatz {rc.get_root_offset_in_retarget_pose(TGT)}")
print(f"{TAG} Posen Ziel: {[str(p) for p in rc.get_retarget_poses(TGT).keys()]}, aktuell {rc.get_current_retarget_pose_name(TGT)}")
rtg.modify()
eal.save_loaded_asset(rtg, only_if_is_dirty=False)
print(f"{TAG} gespeichert – im Play messen: Tools/u5_u3_check_figur.py (Schritt 03: Becken 84–88, Ballen ≤ 9), Bild u3_03_becken_seite.png")
