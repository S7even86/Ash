# U5 u1, Teil 2 (09.11.): Umrechner RTG_UE5Manny_Metahuman, IK-Rigs und Beckenhöhen genau ablesen. Nichts speichern.
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u1_umrechner.py" --project Ash --timeout 600
import unreal

zeilen = []


def p(*a):
    s = " ".join(str(x) for x in a)
    zeilen.append(s)
    print(s)


def prop(obj, name):
    try:
        return obj.get_editor_property(name)
    except Exception as e:  # noqa: BLE001
        return f"<{e.__class__.__name__}>"


def neu(obj, basis=unreal.Object):
    return ", ".join(sorted(n for n in dir(obj) if not n.startswith("_") and n not in dir(basis)))


SOT = unreal.RetargetSourceOrTarget

# 1 Umrechner
for rpfad in ("/Game/Ash/Shared/BaseAssets/Animations/Metahuman/RTG_UE5Manny_Metahuman",
              "/Game/MetaHumans/Common/Common/RTG_metahuman"):
    p(f"\n== {rpfad.rsplit('/', 1)[1]} ==")
    rtg = unreal.load_asset(rpfad)
    c = unreal.IKRetargeterController.get_controller(rtg)
    for sot in (SOT.SOURCE, SOT.TARGET):
        try:
            p(f"  IK-Rig {sot.name}: {c.get_ik_rig(sot)}")
        except Exception as e:  # noqa: BLE001
            p(f"  IK-Rig {sot.name}: Fehler {e}")
        try:
            posen = c.get_retarget_poses(sot)
            aktuell = c.get_current_retarget_pose_name(sot)
            p(f"  Posen {sot.name}: {list(posen.keys()) if hasattr(posen, 'keys') else posen}, aktuell {aktuell}")
            for pn in (list(posen.keys()) if hasattr(posen, "keys") else []):
                pose = posen[pn]
                offs = prop(pose, "bone_rotation_offsets")
                n = len(offs) if hasattr(offs, "__len__") else offs
                p(f"    {pn}: Wurzelversatz {c.get_root_offset_in_retarget_pose(pn, sot)}, Knochen mit Drehversatz {n}")
                if hasattr(offs, "keys"):
                    for b in list(offs.keys())[:40]:
                        q = offs[b]
                        try:
                            r = q.rotator()
                            p(f"      {b}: {r.roll:.1f} {r.pitch:.1f} {r.yaw:.1f}")
                        except Exception:  # noqa: BLE001
                            p(f"      {b}: {q}")
        except Exception as e:  # noqa: BLE001
            p(f"  Posen {sot.name}: Fehler {e}")
    try:
        p(f"  Global: {c.get_global_settings()}")
    except Exception as e:  # noqa: BLE001
        p(f"  Global: Fehler {e}")
    try:
        p(f"  Root: {c.get_root_settings()}")
    except Exception as e:  # noqa: BLE001
        p(f"  Root: Fehler {e}")
    try:
        n_ops = c.get_num_retarget_ops()
        p(f"  Ops: {n_ops}")
        klassen = set()
        for i in range(n_ops):
            name = c.get_op_name(i)
            ctl = c.get_op_controller(i)
            cls = ctl.get_class().get_name() if ctl else None
            p(f"    [{i}] {name} ({cls}) aktiv={c.get_retarget_op_enabled(i)}")
            if ctl and cls not in klassen:
                klassen.add(cls)
                p(f"        Funktionen: {neu(ctl)}")
            if ctl:
                for fn in ("get_settings", "get_chain_settings", "get_all_chain_settings", "get_chain_map", "get_chain_mapping", "get_target_ik_rig"):
                    if hasattr(ctl, fn):
                        try:
                            r = getattr(ctl, fn)()
                            txt = str(r)
                            p(f"        {fn}: {txt[:1500]}")
                        except Exception as e:  # noqa: BLE001
                            p(f"        {fn}: Fehler {e}")
    except Exception as e:  # noqa: BLE001
        p(f"  Ops: Fehler {e}")
    try:
        p(f"  get_all_chain_settings: {str(c.get_all_chain_settings())[:1500]}")
    except Exception as e:  # noqa: BLE001
        p(f"  get_all_chain_settings: Fehler {e}")

# 2 IK-Rigs: Ketten und Löser
for pfad in (
    "/Game/Ash/Shared/BaseAssets/Assets/Characters/Mannequins/UE5/Rigs/IK_Mannequin",
    "/Game/Ash/Shared/BaseAssets/Animations/Metahuman/IK_Metahuman",
):
    p(f"\n== {pfad.rsplit('/', 1)[1]} ==")
    rc = unreal.IKRigController.get_controller(unreal.load_asset(pfad))
    p("  Funktionen:", neu(rc))
    ketten = rc.get_retarget_chains()
    if len(ketten):
        p("  Ketten-Felder:", neu(ketten[0], unreal.StructBase))
    for ch in ketten:
        p(f"  Kette {prop(ch, 'chain_name')}: {prop(ch, 'start_bone')} → {prop(ch, 'end_bone')}, Ziel {prop(ch, 'ik_goal_name')}")
    for fn in ("get_num_solvers", "get_solver_at_index", "get_solver", "get_solvers"):
        if hasattr(rc, fn):
            try:
                r = getattr(rc, fn)() if fn != "get_solver_at_index" and fn != "get_solver" else getattr(rc, fn)(0)
                p(f"  {fn}: {r}")
            except Exception as e:  # noqa: BLE001
                p(f"  {fn}: Fehler {e}")

# 3 Beckenhöhen aus Animationen (Referenzpose nicht direkt lesbar)
p("\n== Knochenhöhen (Bild 0) ==")
for apfad, knochen in (
    ("/Game/Ash/Shared/BaseAssets/Animations/UE5_Manny/A_Neutral_Stand_Idle_Loop", ("pelvis", "foot_l", "ball_l", "hand_l", "head")),
    ("/Game/MetaHumans/Common/Male/Tall/NormalWeight/Poses/m_tal_nrw_retarget_anim", ("pelvis", "foot_l", "ball_l", "hand_l", "head")),
):
    anim = unreal.load_asset(apfad)
    if not anim:
        # Namen können abweichen, nach Idle suchen
        p("  fehlt", apfad)
        continue
    werte = []
    for b in knochen:
        try:
            t = unreal.AnimationLibrary.get_bone_pose_for_time(anim, b, 0.0, False)
            werte.append(f"{b} z={t.translation.z:.1f}")
        except Exception as e:  # noqa: BLE001
            werte.append(f"{b} Fehler {e.__class__.__name__}")
    p(f"  {apfad.rsplit('/', 1)[1]} ({prop(anim, 'skeleton')}): " + ", ".join(werte))

# 4 Skelette: Knochenzahl
p("\n== Skelette ==")
for pfad in ("/Game/MetaHumans/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel",
             "/Game/Ash/Shared/BaseAssets/Assets/Characters/Mannequins/UE5/Meshes/SK_Mannequin"):
    sk = unreal.load_asset(pfad)
    p(f"  {pfad.rsplit('/', 1)[1]} Funktionen mit bone/ref: {[n for n in dir(sk) if 'bone' in n.lower() or 'ref' in n.lower()]}")
    try:
        p(f"    Knochen: {len(unreal.AnimPoseExtensions.get_bone_names(unreal.AnimPose()))}")
    except Exception as e:  # noqa: BLE001
        p(f"    AnimPose: {e.__class__.__name__}")
p("  AnimPoseExtensions:", [n for n in dir(unreal.AnimPoseExtensions) if not n.startswith("_")][:40])

with open("H:/ASH/Saved/u5_u1/_umrechner.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(zeilen))
p("u1 Teil 2: fertig")
