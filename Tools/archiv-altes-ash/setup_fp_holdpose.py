# Paket 7 vorbereitet (01.10.2026): Einstellungen der Halte-Pose (nach Tools/add_fp_holdpose.mjs).
#   ABP_Jess_MH: TwoBoneIK = hand_r, Ziel und Ellbogen in Weltkoordinaten, kein Strecken; ModifyBone = hand_r, Drehung
#     additiv im Knochenraum. NUR Knoten im obersten AnimGraph (die Rücken-Knoten im Zustand ProceduralOffsets bleiben).
#   AC_AshCameraMode: Standardwerte der Halte-Pose (Bilder-Spike: Haltung 3 „Mitte, nach vorn gekippt“, Blickfeld 100 –
#     S7even wählt auf der Seite „Ash Ich-Sicht Auswahl“, dann hier ändern und erneut ausführen).
# Speichert ABP_Jess_MH und AC_AshCameraMode.
# Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_fp_holdpose.py --timeout 60   (Editor offen, kein Play)
import unreal

ABP = "/Game/Ash/Characters/Animations/Retargeted/ABP_Jess_MH"
AC = "/Game/Ash/Systems/Camera/AC_AshCameraMode"
CHAR = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
HOLD = {
    "bHoldPose": False,                                    # 02.10.: aus – S7even will True First Person ohne harte Hand-IK
    "HoldHandOffset": unreal.Vector(45.0, 20.0, -14.0),    # Hand: vor, rechts, hoch (cm) relativ zur Kamera
    "HoldElbowOffset": unreal.Vector(-15.0, 25.0, -35.0),  # Ellbogen-Richtung relativ zur Hand
    "HoldHandRot": unreal.Rotator(roll=0.0, pitch=35.0, yaw=0.0),  # Handgelenk: Werkzeug nach vorn kippen
    "FirstPersonFOV": 90.0,                                # 02.10.: ruhiges Blickfeld, per Konsole ke * AshSetFOV <Wert>
    "EyeMaxForward": 30.0,                                 # Kamera höchstens 30 cm vor dem Federarm: beim Blick nach unten Füße und Hand im Bild; 22 war zu weit hinten (Blick ins Hemd ab −70°, S7even 02.10., Bogen Ash_Vergleich/fp_lookdown_forward.jpg)
    "HoldBlendSpeed": 12.0,                                # Ein-/Ausblenden der Pose (z. B. beim Schlag)
    "CombatHoldSeconds": 2.0,                              # Handtest 04.10. (i1): so lange nach dem Kampf bleibt die automatische Schulter-Sicht
}
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError("ASH-HOLD: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary

bp = unreal.load_asset(ABP)


def top(n):
    return n.get_outermost() == bp.get_outermost() and n.get_outer().get_name() == "AnimGraph"


def bone(name):
    b = unreal.BoneReference()
    b.import_text(f'(BoneName="{name}")')
    return b


iks = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_TwoBoneIK) if top(n)]
mbs = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_ModifyBone) if top(n)]
if len(iks) != 1 or len(mbs) != 1:
    raise RuntimeError(f"ASH-HOLD: erwartet je 1 Knoten im AnimGraph, gefunden IK {len(iks)}, ModifyBone {len(mbs)}")
s = iks[0].get_editor_property("node")
s.set_editor_property("ik_bone", bone("hand_r"))
s.set_editor_property("effector_location_space", unreal.BoneControlSpace.BCS_WORLD_SPACE)
s.set_editor_property("joint_target_location_space", unreal.BoneControlSpace.BCS_WORLD_SPACE)
s.set_editor_property("allow_stretching", False)
iks[0].set_editor_property("node", s)
s = mbs[0].get_editor_property("node")
s.set_editor_property("bone_to_modify", bone("hand_r"))
s.set_editor_property("rotation_mode", unreal.BoneModificationMode.BMM_ADDITIVE)
s.set_editor_property("rotation_space", unreal.BoneControlSpace.BCS_BONE_SPACE)
s.set_editor_property("translation_mode", unreal.BoneModificationMode.BMM_IGNORE)
s.set_editor_property("scale_mode", unreal.BoneModificationMode.BMM_IGNORE)
mbs[0].set_editor_property("node", s)
unreal.BlueprintEditorLibrary.compile_blueprint(bp)
print("ASH-HOLD ABP_Jess_MH: IK + Handgelenk eingestellt, gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))

# Blickfeld der Schulter-Sicht = bisheriges Blickfeld der Spielfigur-Kamera
cam_fov = 90.0
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
sdl = unreal.SubobjectDataBlueprintFunctionLibrary
for h in sds.k2_gather_subobject_data_for_blueprint(unreal.load_asset(CHAR)):
    o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
    if isinstance(o, unreal.CameraComponent):
        cam_fov = o.get_editor_property("field_of_view")
values = dict(HOLD, ThirdPersonFOV=cam_fov)
ac = unreal.load_asset(AC)
cdo = unreal.get_default_object(ac.generated_class())
for k, v in values.items():
    cdo.set_editor_property(k, v)
unreal.BlueprintEditorLibrary.compile_blueprint(ac)
cdo = unreal.get_default_object(ac.generated_class())
print("ASH-HOLD AC_AshCameraMode:", {k: cdo.get_editor_property(k) for k in values})
ac.modify()
print("ASH-HOLD gespeichert", eal.save_loaded_asset(ac, only_if_is_dirty=False))
