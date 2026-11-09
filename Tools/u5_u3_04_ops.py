# U5 u3 Schritt 4 (trocken vorbereitet 09.11.): RTG_UE5Manny_Metahuman um die drei Ops ergänzen, die Epic 5.8 (RTG_UEFN_to_Metahuman_nrw)
# und AAMS haben und UMPS nicht: Curve Remap (alle Kurven durchreichen), Blend to Source (Hände folgen der Quelle, Pelvis-Versatz mit),
# Offset Goals (Vorgaben, für spätere Griff-Korrekturen). Pelvis Motion, FK Chains, Speed Planting, Run IK Rig, Pole Vector bleiben;
# Stride Warp bleibt aus. Werte wie Epic RTG_metahuman (H:/ASH/Saved/u5_u1/_umrechner.txt): LeftArm/RightArm BlendToSource 1,0 +
# ApplyPelvisOffset 1,0; LeftLeg/RightLeg ApplyPelvisOffset 1,0. In 5.8 sind Blend to Source und Offset Goals Kinder von „Run IK Rig“
# (IKRetargeterController.h: AddRetargetOp(Typ, ElternOp), SetParentOpByName). Mehrfach ausführbar (vorhandene Ops bleiben).
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u3_04_ops.py" --project Ash --timeout 120
import unreal

TAG = "ASH-U3-04"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
rtg = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/Metahuman/RTG_UE5Manny_Metahuman")
rc = unreal.IKRetargeterController.get_controller(rtg)
ELTERN = "Run IK Rig"


def stack():
    return [(i, str(rc.get_op_name(i)), rc.get_op_controller(i).get_class().get_name() if rc.get_op_controller(i) else None) for i in range(rc.get_num_retarget_ops())]


def finde(klassenteil):
    for i, name, cls in stack():
        if cls and klassenteil in cls:
            return i
    return -1


def op_anlegen(typ, klassenteil, eltern=None):
    """typ = Struct-Name ohne F (z. B. IKRetargetBlendToSourceOp). Gibt den Index zurück."""
    i = finde(klassenteil)
    if i >= 0:
        print(f"{TAG} {typ} schon vorhanden (Index {i})")
        return i
    i = -1
    try:
        i = rc.add_retarget_op(typ)                              # Fassung mit Typ-Namen (FString)
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} add_retarget_op('{typ}') nicht möglich ({e.__class__.__name__}), versuche Struct-Fassung")
    if i < 0:
        struct = getattr(unreal, typ).static_struct()
        i = rc.add_retarget_op(struct, unreal.Name(eltern) if eltern else unreal.Name())
    if i < 0:
        raise RuntimeError(f"{TAG}: {typ} konnte nicht angelegt werden")
    name = str(rc.get_op_name(i))
    if eltern:
        try:
            ok = rc.set_parent_op_by_name(name, eltern)
            print(f"{TAG} {name} unter {eltern} eingeordnet: {ok}")
        except Exception as e:  # noqa: BLE001
            print(f"{TAG} set_parent_op_by_name nicht möglich: {e}")
    rc.run_op_initial_setup(i)
    print(f"{TAG} {typ} angelegt als „{name}“ (Index {i})")
    return finde(klassenteil)


print(f"{TAG} vorher: {stack()}")
if finde("RunIKRig") < 0:
    raise RuntimeError(f"{TAG}: Run-IK-Rig-Op fehlt, Stapel unerwartet")

# 1 Curve Remap (eigenständig, alle Quellkurven kopieren)
i = op_anlegen("IKRetargetCurveRemapOp", "CurveRemap")
ctl = rc.get_op_controller(i)
s = ctl.get_settings()
s.set_editor_property("copy_all_source_curves", True)
s.set_editor_property("remap_curves", True)
ctl.set_settings(s)

# 2 Blend to Source (Kind von Run IK Rig): Hände zur Quelle, Pelvis-Versatz an Armen und Beinen
i = op_anlegen("IKRetargetBlendToSourceOp", "BlendToSource", ELTERN)
ctl = rc.get_op_controller(i)
s = ctl.get_settings()
ketten = unreal.Array(unreal.IKRetargetBlendToSourceChainSettings)
for kette, blend in (("LeftArm", 1.0), ("RightArm", 1.0), ("LeftLeg", 0.0), ("RightLeg", 0.0)):
    e = unreal.IKRetargetBlendToSourceChainSettings()
    e.set_editor_property("target_chain_name", unreal.Name(kette))
    e.set_editor_property("blend_to_source", blend)
    e.set_editor_property("translation_alpha", 1.0)
    e.set_editor_property("rotation_alpha", 0.0)
    e.set_editor_property("apply_pelvis_offset", 1.0)
    ketten.append(e)
s.set_editor_property("chains", ketten)
s.set_editor_property("alpha", 1.0)
ctl.set_settings(s)

# 3 Offset Goals (Kind von Run IK Rig): Vorgaben, Ketten Arme/Beine ohne Versatz
i = op_anlegen("IKRetargetOffsetGoalsOp", "OffsetGoals", ELTERN)
ctl = rc.get_op_controller(i)
s = ctl.get_settings()
ketten = unreal.Array(unreal.IKRetargetOffsetGoalsChainSettings)
for kette in ("LeftArm", "RightArm", "LeftLeg", "RightLeg"):
    e = unreal.IKRetargetOffsetGoalsChainSettings()
    e.set_editor_property("target_chain_name", unreal.Name(kette))
    e.set_editor_property("alpha", 1.0)
    ketten.append(e)
s.set_editor_property("chains", ketten)
ctl.set_settings(s)

# Stride Warp bleibt aus (wie UMPS), Rest unverändert
for i, name, cls in stack():
    if cls and "StrideWarping" in cls and rc.get_retarget_op_enabled(i):
        rc.set_retarget_op_enabled(i, False)
        print(f"{TAG} Stride Warp ausgeschaltet")
print(f"{TAG} nachher: {stack()}")
for i, name, cls in stack():
    if cls and ("BlendToSource" in cls or "OffsetGoals" in cls or "CurveRemap" in cls):
        print(f"{TAG} {name}: {rc.get_op_controller(i).get_settings()}")
rtg.modify()
unreal.EditorAssetLibrary.save_loaded_asset(rtg, only_if_is_dirty=False)
print(f"{TAG} gespeichert – im Play: Griff an Axt und Schwert prüfen (Tools/u5_u3_check_figur.py Schritt 04, Bilder u3_04_griff_*.png)")
