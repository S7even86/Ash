# Paket 7b Task 3 (Plan docs/superpowers/plans/2026-10-03-paket7b-banditen.md): Aussehen der Banditen.
# Die Banditen sind ESRPG-Menschen (Jess-Skelett, ABP_Jess, alle Angriffe/Notifies). Darüber sitzt ein Modell aus dem
# Fantasy Characters Pack (UE4-Mannequin-Skelett), das die Pose zur Laufzeit übernimmt: ABP_AshBandit_Retarget mit dem
# Knoten RetargetPoseFromMesh (Quelle = Eltern-Mesh, Retargeter RTG_Jess_To_FP). Das Jess-Modell blendet AC_AshBandit
# beim Spielstart aus (Pose wird weiter berechnet).
# Schritt 1 (dieses Skript): IK-Rig für das Fantasy-Skelett (Ketten wie IK_UE4Mannequin_CCA), Retargeter Jess -> Fantasy
#   (Einstellungen wie RTG_Jess_To_MH), leerer Animations-Blueprint auf dem Fantasy-Skelett. Den Knoten im AnimGraph legt
#   Tools/add_bandit.mjs an; dessen Einstellungen setzt Schritt 2 (dieses Skript, zweiter Lauf, sobald der Knoten da ist).
# Mehrfach ausführbar. Aufruf: Tools/ue_remote.py G:/Game/Tools/setup_bandit_visuals.py --timeout 300   (kein Play)
import unreal

TAG = "ASH-BANDITVIS"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
AN = "/Game/Ash/Characters/Animations"
EN = "/Game/Ash/Characters/Enemies"
FP = "/Game/Vendor/Fantasy_Pack/Characters"
FULL = {"Warrior": f"{FP}/Warrior/Mesh/SK_Warrior", "Knight": f"{FP}/RPG_Knight/Mesh/SK_Knight_Full",
        "Ulf": f"{FP}/Viking_Ulf/Mesh/SK_Ulf_Full", "Barbarian": f"{FP}/Barbarian/Mesh/SK_Barbarian_Full",
        "FantasyBarbarian": f"{FP}/Fantasy_Barbarian/Mesh/SK_Fantasy_Barbarian_Full"}
at = unreal.AssetToolsHelpers.get_asset_tools()
eal = unreal.EditorAssetLibrary
SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET

skels = {}
for k, p in FULL.items():
    m = unreal.load_asset(p)
    s = m.get_editor_property("skeleton")
    skels.setdefault(s.get_path_name(), []).append(k)
    print(f"{TAG} {k}: {m.get_name()} Skelett {s.get_name()} Höhe {round(m.get_bounds().box_extent.z * 2)} cm")
if len(skels) != 1:
    print(f"{TAG} ACHTUNG: mehrere Skelette {skels} – Rig/ABP gelten nur für das erste")
warrior = unreal.load_asset(FULL["Warrior"])
fp_skel = warrior.get_editor_property("skeleton")


def get_or_create(path, name, cls, factory):
    return unreal.load_asset(f"{path}/{name}") or at.create_asset(name, path, cls, factory)


ik = get_or_create(AN, "IK_UE4Mannequin_FP", unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
ikc = unreal.IKRigController.get_controller(ik)
ikc.set_skeletal_mesh(warrior)
ikc.apply_auto_generated_retarget_definition()
while ikc.get_num_solvers():
    ikc.remove_solver(0)
ikc.apply_auto_fbik()
for side in ("Left", "Right"):
    s = side[0].lower()
    ikc.set_retarget_chain_end_bone(f"{side}Leg", f"ball_{s}")
    ikc.remove_retarget_chain(f"{side}Foot")
ik.modify()
eal.save_loaded_asset(ik, only_if_is_dirty=False)

ik_jess = unreal.load_asset(f"{AN}/IK_Jess")
jess_rtg = unreal.load_asset(f"{AN}/RTG_Jess_To_MH")
jess_mesh = unreal.IKRetargeterController.get_controller(jess_rtg).get_preview_mesh(SRC)
rtg = get_or_create(AN, "RTG_Jess_To_FP", unreal.IKRetargeter, unreal.IKRetargetFactory())
rc = unreal.IKRetargeterController.get_controller(rtg)
rc.set_ik_rig(SRC, ik_jess)
rc.set_ik_rig(TGT, ik)
rc.set_preview_mesh(SRC, jess_mesh)
rc.set_preview_mesh(TGT, warrior)
if rc.get_num_retarget_ops() == 0:
    rc.add_default_ops()
rc.assign_ik_rig_to_all_ops(SRC, ik_jess)
rc.assign_ik_rig_to_all_ops(TGT, ik)
rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
try:
    rc.auto_align_all_bones(TGT)
except Exception as e:
    print(f"{TAG} Ausrichtung übersprungen: {e}")
# Handtest 04.10. („stehen etwas im Boden“, „Schritte passen nicht zum Tempo“), gemessen mit check_bandits.py fuesse/masse:
#  - die automatische Ganzkörper-IK des Fantasy-Rigs (Baustein „Run IK Rig“) zog das Becken 20 cm herunter (Figur in der
#    Hocke, Knöchel 6 cm unter dem Boden) und überschrieb jede Becken-Einstellung -> aus; Beine laufen per FK wie bei Jess
#    (Fußtempo weicht danach 22 statt 50 cm/s ab, Hände weiter 8–11 cm an den Jess-Händen)
#  - auto_align_all_bones kippt die Fantasy-Füße fast senkrecht nach unten (Ballen 19 cm unter dem Knöchel, Jess 5 cm) ->
#    Fuß-Versatz in der Grundpose: Spitze 12° angehoben (0°: im Stand gleich hoch wie Jess, aber der 20 cm lange Fantasy-Fuß
#    taucht beim Abdrücken bis 13 cm ein; 12°: höchstens 5,6 cm, im Stand 1,4 cm über Jess)
for b in ("foot_l", "foot_r"):
    rc.set_rotation_offset_for_retarget_pose_bone(b, unreal.Rotator(roll=0.0, pitch=12.0, yaw=0.0).quaternion(), TGT)
for i in range(rc.get_num_retarget_ops()):
    if str(rc.get_op_name(i)) == "Run IK Rig":
        rc.set_retarget_op_enabled(i, False)
print(f"{TAG} Füße +12°, Run IK Rig aus: {[(str(rc.get_op_name(i)), rc.get_retarget_op_enabled(i)) for i in range(rc.get_num_retarget_ops())]}")
rtg.modify()
eal.save_loaded_asset(rtg, only_if_is_dirty=False)
print(f"{TAG} Rig + Retargeter: Quelle {jess_mesh.get_name() if jess_mesh else None} -> {warrior.get_name()}")

abp = unreal.load_asset(f"{EN}/ABP_AshBandit_Retarget")
if not abp:
    f = unreal.AnimBlueprintFactory()
    f.set_editor_property("target_skeleton", fp_skel)
    f.set_editor_property("parent_class", unreal.AnimInstance)
    abp = at.create_asset("ABP_AshBandit_Retarget", EN, unreal.AnimBlueprint, f)
    print(f"{TAG} ABP angelegt")

# Schritt 2: Einstellungen des Knotens RetargetPoseFromMesh (falls Tools/add_bandit.mjs ihn schon angelegt hat)
nodes = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_RetargetPoseFromMesh) if n.get_path_name().startswith(f"{EN}/ABP_AshBandit_Retarget")]
for n in nodes:
    node = n.get_editor_property("node")
    node.set_editor_property("ik_retargeter_asset", rtg)
    node.set_editor_property("retarget_from", unreal.RetargetSourceMode.PARENT_SKELETAL_MESH_COMPONENT)
    n.set_editor_property("node", node)
    print(f"{TAG} Knoten eingestellt: {n.get_name()} Retargeter {node.get_editor_property('ik_retargeter_asset').get_name()}, Quelle {node.get_editor_property('retarget_from')}")
if nodes:
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
abp.modify()
print(f"{TAG} ABP gespeichert {eal.save_loaded_asset(abp, only_if_is_dirty=False)}, Knoten {len(nodes)}")
