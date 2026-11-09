# U5 u3 Schritt 4b (Überwacher 09.11.): Nach den Ops liegen die Fußballen mit −1,3/−1,4 cm im Boden (Ziel 0 bis +2 cm). Statt das Soll zu
# ändern: Wurzel-Versatz der Ziel-Pose „Ash“ um +1,5 cm (Schritt 3 hatte ihn auf 0 gesetzt). Der Versatz hebt die ganze Ruhepose des Ziels,
# damit auch die Fuß-Ziele des IK-Rigs; Becken 91,3 → ≈ 92,8 bleibt im Soll 88–95. Vorher: Ruhepose-Höhen Ash gegen Manny zur Begründung.
# Mehrfach ausführbar (setzt den Versatz absolut). Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_04b_versatz.py" --project Ash --timeout 60
import unreal

TAG = "ASH-U3-04b"
VERSATZ = 1.5
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
rtg = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/Metahuman/RTG_UE5Manny_Metahuman")
rc = unreal.IKRetargeterController.get_controller(rtg)
T, S = unreal.RetargetSourceOrTarget.TARGET, unreal.RetargetSourceOrTarget.SOURCE
for sot, name in ((T, "Ziel Ash"), (S, "Quelle Manny")):
    rcx = unreal.IKRigController.get_controller(rc.get_ik_rig(sot))
    z = {b: round(rcx.get_ref_pose_transform_of_bone(b).translation.z, 1) for b in ("pelvis", "foot_l", "ball_l", "foot_r", "ball_r")}
    print(f"{TAG} Ruhepose {name} ({rc.get_preview_mesh(sot).get_name()}): {z}")
if str(rc.get_current_retarget_pose_name(T)) != "Ash":
    raise RuntimeError(f"{TAG}: Ziel-Pose ist {rc.get_current_retarget_pose_name(T)}, erwartet „Ash“")
vorher = rc.get_root_offset_in_retarget_pose(T)
rc.set_root_offset_in_retarget_pose(unreal.Vector(0.0, 0.0, VERSATZ), T)
rtg.modify()
unreal.EditorAssetLibrary.save_loaded_asset(rtg, only_if_is_dirty=False)
print(f"{TAG} Wurzel-Versatz Pose „Ash“: z {vorher.z:.1f} → {rc.get_root_offset_in_retarget_pose(T).z:.1f} cm, gespeichert – Prüfung Schritt 04 wiederholen (Ballen-Ziel 0 bis +2)")
print(f"{TAG} schmutzig: {[p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]}")
