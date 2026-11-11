# WEGWERF-PROBE Bogen-Kapitel (Plan docs/superpowers/plans/2026-10-17-bogen-kapitel.md Task 1), Teil ohne Play: Wurzelweg der
# Runde-2-Originale aus Vendor/Bow_MocapAnimPack, Kopf-Knochen (CriticalBoneNames) von Bandit/Wolf, vorhandene Status-Effekte.
# Ändert und speichert nichts. Aufruf (Ash offen, kein Play): ue_remote.py G:/Game/Tools/bogen_vorab.py --timeout 300
import unreal

TAG = "ASH-BOGENVORAB"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
AL = unreal.AnimationLibrary
V = "/Game/Vendor/Bow_MocapAnimPack/Animations/"
NAMEN = (["Bow_Melee01"] + [f"Bow_Melee0{i}_Light" for i in range(2, 6)]
         + [f"Bow_{s}_Dodge_{d}" for s in ("St", "Cr") for d in "BLR"]
         + [f"Bow_St_Hit_{h}_{d}" for h in ("Ligjt", "Hard") for d in "FBLR"] + [f"Bow_Cr_Hit_{d}" for d in "FBLR"]
         + [f"Bow_{s}_Death_{d}" for s in ("St", "Cr") for d in "FBLR"]
         + [f"Bow_{s}_Stun_{p}" for s in ("St", "Cr") for p in ("Start", "Loop", "End")]
         + [f"Bow_{s}_Idle_Turn{t}" for s in ("St", "Cr") for t in ("90L", "90R", "180")])
reg = unreal.AssetRegistryHelpers.get_asset_registry()
pfade = {str(a.asset_name): str(a.package_name) for a in reg.get_assets_by_path(V, recursive=True)
         if str(a.asset_class_path.asset_name) == "AnimSequence"}


def cs(seq, bone, t):
    xf = unreal.Transform()
    for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
        xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
    return xf


for n in NAMEN:
    if n not in pfade:
        print(f"{TAG} FEHLT {n}")
        continue
    seq = unreal.load_asset(pfade[n])
    L = seq.get_play_length()
    r0, r1 = cs(seq, "root", 0.0), cs(seq, "root", L)
    p0, p1 = cs(seq, "pelvis", 0.0), cs(seq, "pelvis", L)
    wurzel = (r1.translation - r0.translation)
    becken = (p1.translation - p0.translation)
    gier = r1.rotation.rotator().yaw - r0.rotation.rotator().yaw
    beckengier = p1.rotation.rotator().yaw - p0.rotation.rotator().yaw
    print(f"{TAG} WURZEL {n} L={L:.2f} wurzel=({wurzel.x:.0f},{wurzel.y:.0f}) {wurzel.length():.0f}cm gier={gier:.0f} "
          f"becken=({becken.x:.0f},{becken.y:.0f}) {unreal.Vector(becken.x, becken.y, 0).length():.0f}cm beckengier={beckengier:.0f}")

for bp in ("Bandit_Melee", "Bandit_Archer", "Bandit_Leader", "Bandit_Training", "Wolf"):
    cls = unreal.load_class(None, f"/Game/Ash/Characters/Enemies/BP_AshEnemy_{bp}.BP_AshEnemy_{bp}_C")
    cdo = unreal.get_default_object(cls)
    try:
        kn = [str(k) for k in cdo.get_editor_property("CriticalBoneNames")]
    except Exception as e:
        kn = f"? {e}"
    print(f"{TAG} KOPF {bp} {kn}")

for se in ("TickDamage", "OverrideSpeed", "ChangeState"):
    p = f"/Game/EasySurvivalRPG/Blueprints/Abilities/StatusEffects/BP_StatusEffect_{se}"
    hits = [str(a.package_name) for a in reg.get_assets_by_package_name(p)] if hasattr(reg, "get_assets_by_package_name") else []
    alle = [str(a.package_name) for a in reg.get_assets_by_class(unreal.TopLevelAssetPath("/Script/Engine", "Blueprint"))
            if str(a.asset_name) == f"BP_StatusEffect_{se}"]
    print(f"{TAG} STATUS {se} {alle}")
print(f"{TAG} fertig")
