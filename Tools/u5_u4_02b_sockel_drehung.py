# U5 u4.2b (10.11. 01:25): Die Ich-Sicht blickte steil nach unten – der CameraBoom übernimmt am Sockel AshEyes die Drehung des Kopfknochens
# (MetaHuman-Knochenachsen ≠ Welt). Der Sockel bekommt die Gegendrehung zur Kopfknochen-Ruhedrehung (aus dem IK-Rig IK_Metahuman), damit seine
# Achsen in der Ruhepose wie die Komponente stehen (X vorwärts, Z oben). Ort (6,7 / 9,1 / 0 im Knochenraum) bleibt. Mehrfach ausführbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_02b_sockel_drehung.py" --project Ash --timeout 60
import unreal

TAG = "ASH-U4-02b"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
# UMPS rechnet in „Update Camera“ mit der Ausrichtung des Manny-Kopfknochens (Träger). Der Sockel AshEyes soll darum in der Ruhepose
# genau so stehen wie Mannys head-Knochen: Rsockel = Rkopf_MH⁻¹ · Rkopf_Manny (Ruheposen aus den IK-Rigs).
rc_mh = unreal.IKRigController.get_controller(unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/Metahuman/IK_Metahuman"))
rc_mn = unreal.IKRigController.get_controller(unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/UE5_Manny/IK_Mannequin")) if unreal.EditorAssetLibrary.does_asset_exist("/Game/Ash/Shared/BaseAssets/Animations/UE5_Manny/IK_Mannequin") else None
if rc_mn is None:
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    treffer = [a for a in ar.get_assets_by_class(unreal.TopLevelAssetPath("/Script/IKRig", "IKRigDefinition")) if str(a.asset_name) == "IK_Mannequin"]
    rc_mn = unreal.IKRigController.get_controller(treffer[0].get_asset())
kopf = rc_mh.get_ref_pose_transform_of_bone("head")
manny = rc_mn.get_ref_pose_transform_of_bone("head")
q_mh, q_mn = kopf.rotation, manny.rotation
inv = unreal.Quat(-q_mh.x, -q_mh.y, -q_mh.z, q_mh.w)
gegen = inv.multiply(q_mn) if hasattr(inv, "multiply") else inv * q_mn
rot = gegen.rotator()
print(f"{TAG} Ruhedrehung Kopf MH {q_mh.rotator()} | Manny {q_mn.rotator()}")
mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
s = mesh.find_socket("AshEyes")
if s is None:
    raise RuntimeError(f"{TAG}: Sockel AshEyes fehlt (u4.2 zuerst)")
vorher = s.get_editor_property("relative_rotation")
mesh.modify()
s.set_editor_property("relative_rotation", rot)
eal.save_loaded_asset(mesh, only_if_is_dirty=False)
print(f"{TAG} Kopfknochen-Ruhedrehung {kopf.rotation.rotator()} → Sockel AshEyes relative_rotation {vorher} → {s.get_editor_property('relative_rotation')}, gespeichert")
