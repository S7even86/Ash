"""Umrechner-Probe Arme/Hände (S7even 19.10.: „viele Fehler in den Animationen, Gliedmaßen verdreht, läuft nicht rund“).
Drei Archer-Clips (Zielen-Halten, Ausweichen, Treffer) in vier Fassungen nebeneinander:
  Quelle   = Archer-Original auf dem UE4-Mannequin
  Aktuell  = unsere MH-Fassung im Spiel (RTG_Archer_To_MH + Drall-Umverteilung vom 19.10.)
  Roh      = RTG_Archer_To_MH frisch, ohne Drall-Umverteilung (trennt Umrechner von Daten-Fix)
  Auto     = Epics automatischer Weg („Retarget Animations“: Auto-Ketten + Auto-FBIK + Pose angeglichen), frisch gebaut
Messung je Clip an einer festen Stelle: Ellbogenwinkel r/l, Handlage r/l zum Becken in % der Armlänge, Unterarm-Drall r, Fußgleiten.
Bilder: vier Figuren nebeneinander in der offenen Karte (weit über dem Boden), HighResShot ins Verzeichnis Saved/UmrechnerProbe.
Aufruf (Ash offen, kein Play): ue_remote.py "G:/Game/Tools/umrechner_probe.py <bauen|messen|bilder <clip> <vorn|seite>|aufraeumen>"
Ablage nur zur Probe: /Game/Ash/Dev/Spike/UmrechnerArcher (aufraeumen löscht sie und die Figuren)."""
import math
import sys

import unreal

TAG = "ASH-PROBE"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft")
ARGS = [a for a in sys.argv[1:] if not a.endswith(".py")]
PART = ARGS[0] if ARGS else "messen"
D = "/Game/Ash/Dev/Spike/UmrechnerArcher"
ARCHER_V = "/Game/Vendor/ArcherAnimsetPro/Animations"
ARCHER_MESH = "/Game/Vendor/ArcherAnimsetPro/Meshes/UE4_Mannequin/Mesh/SK_Mannequin"
MH_MESH = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
MH_ARCHER = "/Game/Ash/Characters/Animations/Bewegung/MH/Archer"
RTG_AKT = "/Game/Ash/Characters/Animations/RTG_Archer_To_MH"
# Clip: (Quelle, Ziel-Name im Spiel, Messstelle als Anteil der Länge)
CLIPS = {
    "zielen": (f"{ARCHER_V}/InPlace/Bow_InPlace_Aim_Pull", "A_Ash_BowMove_IP_Aim_Pull", 0.98),
    "ausweichen": (f"{ARCHER_V}/RootMotion/Bow_Dodge_B_01", "A_Ash_BowMove_Dodge_B_01", 0.40),
    "treffer": (f"{ARCHER_V}/RootMotion/Bow_Hit_Reaction_B_01", "A_Ash_BowMove_Hit_Reaction_B_01", 0.30),
}
SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
AL, eal, MM = unreal.AnimationLibrary, unreal.EditorAssetLibrary, unreal.MathLibrary
at = unreal.AssetToolsHelpers.get_asset_tools()
archer = unreal.load_asset(ARCHER_MESH)
mh = unreal.load_asset(MH_MESH)
BILD_DIR = "G:/Game/Ash/Saved/UmrechnerProbe"


# ---------- bauen ----------
def finger_regel(rc, tc):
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


def auto_rig(name, mesh):
    ik = unreal.load_asset(f"{D}/{name}") or at.create_asset(name, D, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    ic = unreal.IKRigController.get_controller(ik)
    ic.set_skeletal_mesh(mesh)
    if not ic.get_retarget_chains():
        ic.apply_auto_generated_retarget_definition()
    if ic.get_num_solvers() == 0:
        ic.apply_auto_fbik()
    eal.save_loaded_asset(ik, only_if_is_dirty=False)
    return ik


def bauen():
    src_ik, tgt_ik = auto_rig("IK_Auto_Archer", archer), auto_rig("IK_Auto_MH", mh)
    rtg = unreal.load_asset(f"{D}/RTG_Auto") or at.create_asset("RTG_Auto", D, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(SRC, src_ik)
    rc.set_ik_rig(TGT, tgt_ik)
    rc.set_preview_mesh(SRC, archer)
    rc.set_preview_mesh(TGT, mh)
    if rc.get_num_retarget_ops() == 0:
        rc.add_default_ops()
    rc.assign_ik_rig_to_all_ops(SRC, src_ik)
    rc.assign_ik_rig_to_all_ops(TGT, tgt_ik)
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    wurzel_op(rc)
    finger_regel(rc, unreal.IKRigController.get_controller(tgt_ik))
    rc.create_retarget_pose("AshAngeglichen", TGT)
    rc.auto_align_all_bones(TGT)
    rtg.modify()
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    print(TAG, "Auto-Zuordnung", [f"{c.get_editor_property('chain_name')}<-{rc.get_source_chain(c.get_editor_property('chain_name'))}"
                                  for c in unreal.IKRigController.get_controller(tgt_ik).get_retarget_chains()])
    data = [eal.find_asset_data(c[0]) for c in CLIPS.values()]
    for suf, path in (("_Roh", RTG_AKT), ("_Auto", f"{D}/RTG_Auto")):
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, archer, mh, unreal.load_asset(path), "", "", "", suf, D, False, False, True)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    print(TAG, "bauen fertig:", [a.split(".")[0].split("/")[-1] for a in eal.list_assets(D, False, False)])


# ---------- messen ----------
def fassungen(clip):
    src, akt, _ = CLIPS[clip]
    n = src.split("/")[-1]
    return [("Quelle", unreal.load_asset(src)), ("Aktuell", unreal.load_asset(f"{MH_ARCHER}/{akt}")),
            ("Roh", unreal.load_asset(f"{D}/{n}_Roh")), ("Auto", unreal.load_asset(f"{D}/{n}_Auto"))]


def cs(seq, bone, t):
    xf = unreal.Transform()
    for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
        xf = MM.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
    return xf


def winkel(a, b, c):
    u, v = a - b, c - b
    return math.degrees(math.acos(max(-1.0, min(1.0, u.dot(v) / (u.length() * v.length())))))


def qm(a, b):
    return (a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
            a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2])


def drall_r(seq, mesh, t):
    # Drehung von lowerarm_r um die eigene Längsachse gegen die Ruhelage des jeweiligen Skeletts (wie bogen_drall.py)
    mod = unreal.SkeletonModifier()
    mod.set_skeletal_mesh(mesh)
    r0 = mod.get_bone_transform("lowerarm_r", False).rotation
    u = mod.get_bone_transform("hand_r", False).translation
    u = u * (1.0 / u.length())
    r = AL.get_bone_pose_for_time(seq, "lowerarm_r", t, False).rotation
    d = qm((-r0.x, -r0.y, -r0.z, r0.w), (r.x, r.y, r.z, r.w))
    w = math.degrees(2 * math.atan2(d[0] * u.x + d[1] * u.y + d[2] * u.z, d[3]))
    return (w + 180) % 360 - 180


def gleiten(seq):
    L = seq.get_play_length()
    n = max(int(L * 60), 8)
    out = []
    for side in ("l", "r"):
        pts = [cs(seq, f"ball_{side}", L * i / n).translation for i in range(n + 1)]
        lo = min(p.z for p in pts)
        pl = [i for i in range(n) if pts[i].z < lo + 2.0 and pts[i + 1].z < lo + 2.0]
        v = [((pts[i + 1].x - pts[i].x) ** 2 + (pts[i + 1].y - pts[i].y) ** 2) ** 0.5 * n / L for i in pl]
        out.append(round(sum(v) / len(v)) if v else -1)
    return out


def messen_eine(seq, mesh, anteil):
    t = seq.get_play_length() * anteil
    p = {b: cs(seq, b, t).translation for b in ("pelvis", "upperarm_r", "lowerarm_r", "hand_r", "upperarm_l", "lowerarm_l", "hand_l")}
    arm = (p["upperarm_r"] - p["lowerarm_r"]).length() + (p["lowerarm_r"] - p["hand_r"]).length()
    hand = {s: (p[f"hand_{s}"] - p["pelvis"]) * (100.0 / arm) for s in ("r", "l")}
    ell = {s: winkel(p[f"upperarm_{s}"], p[f"lowerarm_{s}"], p[f"hand_{s}"]) for s in ("r", "l")}
    return (f"Ellbogen r/l {ell['r']:.0f}/{ell['l']:.0f}°, Hand r ({hand['r'].x:.0f},{hand['r'].y:.0f},{hand['r'].z:.0f}) "
            f"l ({hand['l'].x:.0f},{hand['l'].y:.0f},{hand['l'].z:.0f}) % Arm, Drall r {drall_r(seq, mesh, t):.0f}°, "
            f"Gleiten l/r {gleiten(seq)} cm/s, Länge {seq.get_play_length():.2f} s")


def messen():
    for clip, (_, _, anteil) in CLIPS.items():
        for name, seq in fassungen(clip):
            print(TAG, clip, name + ":", messen_eine(seq, archer if name == "Quelle" else mh, anteil) if seq else "fehlt")


# ---------- bilder ----------
def welt():
    return unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()


def figuren_weg():
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    alt = [a for a in sub.get_all_level_actors() if a.get_actor_label().startswith("AshProbe_")]
    for a in alt:
        sub.destroy_actor(a)
    return len(alt)


def bilder(clip, winkel_name):
    figuren_weg()
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    _, _, anteil = CLIPS[clip]
    basis = unreal.Vector(0.0, 0.0, 30000.0)
    mitte = None
    outfit = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Clothing/MH_Ash_M_Outfits")
    figuren = []
    for i, (name, seq) in enumerate(fassungen(clip)):
        if not seq:
            continue
        ort = basis + unreal.Vector(0.0, i * 110.0, 0.0)
        # MH-Körper ist unter der Kleidung ausgeschnitten -> Kleidung (gleiches Skelett) als zweite Figur am selben Ort
        figuren.append((name, seq, ort, archer if name == "Quelle" else mh))
        if name != "Quelle":
            figuren.append((name + "_Kleidung", seq, ort, outfit))
    for name, seq, ort, mesh in figuren:
        a = sub.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(0.0, 0.0, 0.0))
        a.set_actor_label(f"AshProbe_{name}")
        c = a.get_editor_property("skeletal_mesh_component")
        c.set_skeletal_mesh_asset(mesh)
        try:
            c.set_update_animation_in_editor(True)   # sonst tickt die Animation im Editor-Fenster nicht
        except Exception as e:
            print(TAG, "Editor-Tick nicht setzbar:", e)
        c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        c.set_animation(seq)
        c.set_play_rate(0.0)
        c.set_position(seq.get_play_length() * anteil, False)
        mitte = basis + unreal.Vector(0.0, 165.0, 100.0)
    if winkel_name == "vorn":
        kam = mitte + unreal.Vector(420.0, 0.0, 20.0)
    else:
        kam = mitte + unreal.Vector(0.0, -620.0, 20.0)   # seitlich, Blick auf die rechte Körperseite der Reihe
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(kam, MM.find_look_at_rotation(kam, mitte))
    unreal.SystemLibrary.execute_console_command(welt(), f"HighResShot 2 filename={BILD_DIR}/{clip}_{winkel_name}.png")
    print(TAG, "bilder", clip, winkel_name, "->", f"{BILD_DIR}/{clip}_{winkel_name}.png (Figuren bleiben bis aufraeumen)")


def clip_bild(name, asset, mesh_pfad, anteil, ansicht):
    # ein einzelner Clip auf seinem eigenen Modell, Stelle als Anteil der Länge (0..1), Kamera seitlich (rechte Seite) oder schräg vorn
    figuren_weg()
    sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    seq, mesh = unreal.load_asset(asset), unreal.load_asset(mesh_pfad)
    ort = unreal.Vector(0.0, 0.0, 30000.0)
    a = sub.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(0.0, 0.0, 0.0))
    a.set_actor_label(f"AshProbe_{name}")
    c = a.get_editor_property("skeletal_mesh_component")
    c.set_skeletal_mesh_asset(mesh)
    c.set_update_animation_in_editor(True)
    c.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
    c.set_animation(seq)
    c.set_play_rate(0.0)
    c.set_position(seq.get_play_length() * float(anteil), False)
    if mesh_pfad == MH_MESH:   # MH-Körper ist unter der Kleidung ausgeschnitten -> Kleidung als zweite Figur
        k = sub.spawn_actor_from_class(unreal.SkeletalMeshActor, ort, unreal.Rotator(0.0, 0.0, 0.0))
        k.set_actor_label(f"AshProbe_{name}_Kleidung")
        kc = k.get_editor_property("skeletal_mesh_component")
        kc.set_skeletal_mesh_asset(unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Clothing/MH_Ash_M_Outfits"))
        kc.set_update_animation_in_editor(True)
        kc.set_animation_mode(unreal.AnimationMode.ANIMATION_SINGLE_NODE)
        kc.set_animation(seq)
        kc.set_play_rate(0.0)
        kc.set_position(seq.get_play_length() * float(anteil), False)
    brust = ort + unreal.Vector(0.0, 0.0, 130.0)
    kam = brust + {"seite": unreal.Vector(0.0, -260.0, 10.0), "links": unreal.Vector(0.0, 260.0, 10.0),
                   "vorn": unreal.Vector(260.0, 0.0, 10.0), "vornlinks": unreal.Vector(200.0, 180.0, 20.0)}.get(ansicht, unreal.Vector(200.0, -180.0, 20.0))
    unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).set_level_viewport_camera_info(kam, MM.find_look_at_rotation(kam, brust))
    unreal.SystemLibrary.execute_console_command(welt(), f"HighResShot 2 filename={BILD_DIR}/Clip_{name}_{ansicht}.png")
    print(TAG, "clip", name, ansicht, f"{seq.get_play_length():.2f} s")


if PART == "clip":
    clip_bild(ARGS[1], ARGS[2], ARGS[3], ARGS[4], ARGS[5] if len(ARGS) > 5 else "seite")
elif PART == "bauen":
    bauen()
    messen()
elif PART == "messen":
    messen()
elif PART == "bilder":
    bilder(ARGS[1], ARGS[2] if len(ARGS) > 2 else "vorn")
elif PART == "aufraeumen":
    print(TAG, "aufraeumen Figuren", figuren_weg(), "Ordner", eal.delete_directory(D))
