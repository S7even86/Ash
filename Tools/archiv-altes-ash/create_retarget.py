# Paket 2 Schritte 3–4: IK-Rig für ESRPG-Jess und Retargeter Jess → MetaHuman.
#   /Game/Ash/Characters/Animations/IK_Jess          (Vorschau SK_Jess, automatisch erkannte Ketten + Full-Body-IK)
#   /Game/Ash/Characters/Animations/RTG_Jess_To_MH   (Quelle IK_Jess, Ziel Epics IK_MH_IKRig, Vorschau MetaHuman-Körper)
# Mehrfach ausführbar: vorhandene Assets werden neu eingerichtet.
import unreal

AN = "/Game/Ash/Characters/Animations"
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET

jess_mesh = unreal.load_asset("/Game/EasySurvivalRPG/Characters/Jess/Meshes/SK_Jess")
mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
ik_mh = unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/IK_MH_IKRig")
for name, obj in [("SK_Jess", jess_mesh), ("MetaHuman-Körper", mh_mesh), ("IK_MH_IKRig", ik_mh)]:
    if not obj:
        raise RuntimeError(f"ASH-RTG: {name} fehlt")


def get_or_create(name, cls, factory):
    asset = unreal.load_asset(f"{AN}/{name}")
    return asset or at.create_asset(name, AN, cls, factory)


# IK-Rig Jess
ik = get_or_create("IK_Jess", unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
ikc = unreal.IKRigController.get_controller(ik)
ikc.set_skeletal_mesh(jess_mesh)
ikc.apply_auto_generated_retarget_definition()
while ikc.get_num_solvers():  # apply_auto_fbik hängt bei jedem Lauf einen weiteren Löser an
    ikc.remove_solver(0)
ikc.apply_auto_fbik()
# Beine wie beim MetaHuman-Rig bis zum Ballen führen (MH: thigh→ball, 4 Knochen). Automatisch endet Jess' Kette am
# Fuß (3 Knochen) plus eigene Ballen-Kette – das verteilt die Knöchel-Drehung falsch, der MetaHuman stand auf den Zehen.
for side in ("Left", "Right"):
    s = side[0].lower()
    ikc.set_retarget_chain_end_bone(f"{side}Leg", f"ball_{s}")
    ikc.remove_retarget_chain(f"{side}Foot")
chains = [str(c.get_editor_property("chain_name")) if hasattr(c, "get_editor_property") else str(c) for c in ikc.get_retarget_chains()]
print("ASH-RTG IK_Jess Ketten:", len(chains), chains)
print("ASH-RTG IK_Jess Wurzel:", ikc.get_retarget_root(), "| Löser:", ikc.get_num_solvers())
# Die Controller markieren das Paket nicht als geändert; ohne modify() übersprang das Speichern still (29.09.)
ik.modify()
eal.save_loaded_asset(ik, only_if_is_dirty=False)

# Retargeter Jess → MetaHuman
rtg = get_or_create("RTG_Jess_To_MH", unreal.IKRetargeter, unreal.IKRetargetFactory())
rc = unreal.IKRetargeterController.get_controller(rtg)
rc.set_ik_rig(SRC, ik)
rc.set_ik_rig(TGT, ik_mh)
rc.set_preview_mesh(SRC, jess_mesh)
rc.set_preview_mesh(TGT, mh_mesh)
if rc.get_num_retarget_ops() == 0:
    rc.add_default_ops()
rc.assign_ik_rig_to_all_ops(SRC, ik)
rc.assign_ik_rig_to_all_ops(TGT, ik_mh)
# Root Motion: die automatische Einrichtung trägt als Ziel-Wurzel das Becken ein. Dann setzt der Schritt das Becken
# auf die Höhe von Jess' Wurzel (Boden) – Hemd/Hose hingen wie ein Gewand bis zum Boden (Test Woche 3, 29.09.).
root_op = rc.get_op_controller(rc.get_index_of_op_by_name("Root Motion"))
root_op.set_source_root_bone("root")
root_op.set_target_root_bone("root")
root_op.set_target_pelvis_bone("pelvis")
rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
# Korrekturen der automatischen Zuordnung: MetaHuman-Root folgt keiner Jess-Kette (die unscharfe Suche nahm RightFoot),
# und Jess (UE4-Skelett) hat keine Mittelhandknochen – sonst drehen sich die Metacarpals wie die Finger.
tc = unreal.IKRigController.get_controller(ik_mh)
for c in tc.get_retarget_chains():
    t = str(c.get_editor_property("chain_name"))
    if t == "Root" or t.endswith("Metacarpal"):
        rc.set_source_chain("None", t)
print("ASH-RTG Zuordnung:", [f"{c.get_editor_property('chain_name')}<-{rc.get_source_chain(c.get_editor_property('chain_name'))}"
                             for c in tc.get_retarget_chains()])
try:
    rc.auto_align_all_bones(TGT)
    print("ASH-RTG Ausrichtung: auto_align_all_bones(Ziel) ausgeführt")
except Exception as e:  # Signatur je nach Version
    print("ASH-RTG Ausrichtung übersprungen:", e)
# Beine nicht an Jess angleichen: die Ausrichtung übernahm Jess' stilisierte Fußhaltung (Unterschenkel+Fuß ~19°),
# der MetaHuman stand dadurch auf den Zehenspitzen (Test Woche 3). Beide stehen mit geraden Beinen, nur die Arme
# (T-Pose → A-Pose) brauchen den Abgleich.
LEGS = [f"{b}_{s}" for s in ("l", "r") for b in ("thigh", "calf", "foot", "ball")]
rc.reset_retarget_pose(rc.get_current_retarget_pose_name(TGT), LEGS, TGT)
print("ASH-RTG Beine zurückgesetzt:", {b: round(rc.get_rotation_offset_for_retarget_pose_bone(b, TGT).rotator().yaw, 1) for b in LEGS[:4]})
ops = [rc.get_op_name(i) for i in range(rc.get_num_retarget_ops())]
print("ASH-RTG Operationen:", ops)
rs = root_op.get_settings()
print("ASH-RTG Root Motion: Quelle", rs.get_editor_property("source_root").get_editor_property("bone_name"),
      "| Ziel", rs.get_editor_property("target_root").get_editor_property("bone_name"),
      "| Becken", rs.get_editor_property("target_pelvis").get_editor_property("bone_name"))
mapping = []
for c in ikc.get_retarget_chains():
    name = c.get_editor_property("chain_name") if hasattr(c, "get_editor_property") else c
    mapping.append(f"{name}")
print("ASH-RTG Ziel-Rig:", rc.get_ik_rig(TGT).get_name(), "| Quelle:", rc.get_ik_rig(SRC).get_name())
rtg.modify()
eal.save_loaded_asset(rtg, only_if_is_dirty=False)
print("ASH-RTG gespeichert")
