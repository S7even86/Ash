# U5 u4.2b (10.11. 01:25): Die Ich-Sicht blickte steil nach unten – der CameraBoom übernimmt am Sockel AshEyes die Drehung des Kopfknochens
# (MetaHuman-Knochenachsen ≠ Welt). Der Sockel bekommt die Gegendrehung zur Kopfknochen-Ruhedrehung (aus dem IK-Rig IK_Metahuman), damit seine
# Achsen in der Ruhepose wie die Komponente stehen (X vorwärts, Z oben). Ort (6,7 / 9,1 / 0 im Knochenraum) bleibt. Mehrfach ausführbar.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u4_02b_sockel_drehung.py" --project Ash --timeout 60
import unreal

TAG = "ASH-U4-02b"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
eal = unreal.EditorAssetLibrary
rig = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/Metahuman/IK_Metahuman")
rc = unreal.IKRigController.get_controller(rig)
kopf = rc.get_ref_pose_transform_of_bone("head")                 # Komponentenraum (Ruhepose)
gegen = kopf.rotation.inverse() if hasattr(kopf.rotation, "inverse") else unreal.Quat(-kopf.rotation.x, -kopf.rotation.y, -kopf.rotation.z, kopf.rotation.w)
rot = gegen.rotator()
mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
s = mesh.find_socket("AshEyes")
if s is None:
    raise RuntimeError(f"{TAG}: Sockel AshEyes fehlt (u4.2 zuerst)")
vorher = s.get_editor_property("relative_rotation")
mesh.modify()
s.set_editor_property("relative_rotation", rot)
eal.save_loaded_asset(mesh, only_if_is_dirty=False)
print(f"{TAG} Kopfknochen-Ruhedrehung {kopf.rotation.rotator()} → Sockel AshEyes relative_rotation {vorher} → {s.get_editor_property('relative_rotation')}, gespeichert")
