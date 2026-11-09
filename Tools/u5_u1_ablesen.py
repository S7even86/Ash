# U5 Aufgabe u1 (09.11.): Bestand in H:\ASH nur ablesen, nichts speichern. Ausgabe nach H:/ASH/Saved/u5_u1/.
# read_graph_dsl markiert Pakete als ungespeichert, danach Tools/discard_reads.py oder beim Beenden "Don't Save".
# Aufruf: python Tools/ue_remote.py "G:/Game/Tools/u5_u1_ablesen.py" --project Ash --timeout 900   (kein Play, Oberfläche Englisch)
import os
import unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as BT

ZIEL = "H:/ASH/Saved/u5_u1"
os.makedirs(ZIEL, exist_ok=True)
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


# 1 Blueprints als DSL-Text
BPS = [
    "/Game/Ash/Core/ThirdPersonCharacter",
    "/Game/Ash/Core/Components/BPC_PlayerComponent",
    "/Game/Ash/Core/Components/BPC_LobbyComponent",
    "/Game/Ash/Core/Components/BPC_SPFP_PlayerComponent",
    "/Game/Ash/Core/Libraries/BFL_Metahuman",
    "/Game/Ash/Core/Libraries/BFL_Ash",
    "/Game/Ash/Shared/BaseAssets/Animations/Metahuman/ABP_Retarget_Metahuman",
]
for pfad in BPS:
    bp = unreal.load_asset(pfad)
    name = pfad.rsplit("/", 1)[1]
    if not bp:
        p("u1: fehlt", pfad)
        continue
    try:
        graphen = BT.list_graphs(bp)
    except Exception as e:  # noqa: BLE001
        p("u1:", name, "keine Graphen:", e)
        continue
    with open(f"{ZIEL}/{name}__graphs.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(g.get_name() for g in graphen))
    try:
        with open(f"{ZIEL}/{name}__vars.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(str(v) for v in BT.list_variables(bp)))
    except Exception as e:  # noqa: BLE001
        p("u1:", name, "Variablen nicht lesbar:", e)
    ok = fehl = 0
    for g in graphen:
        try:
            text = str(BT.read_graph_dsl(g))
            ok += 1
        except Exception as e:  # noqa: BLE001
            text = f";; NICHT LESBAR: {e}"
            fehl += 1
        with open(f"{ZIEL}/{name}__{g.get_name()}.dsl", "w", encoding="utf-8") as f:
            f.write(text)
    p(f"u1: {name} {ok} Graphen gelesen, {fehl} nicht lesbar")

# 2 Bauteile von ThirdPersonCharacter
p("\n== Bauteile ThirdPersonCharacter ==")
sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
bp = unreal.load_asset("/Game/Ash/Core/ThirdPersonCharacter")
lib = unreal.SubobjectDataBlueprintFunctionLibrary
for h in sds.k2_gather_subobject_data_for_blueprint(bp):
    d = sds.k2_find_subobject_data_from_handle(h)
    obj = lib.get_object(d)
    vname = lib.get_variable_name(d)
    if obj is None:
        continue
    cls = obj.get_class().get_name()
    info = [f"{vname} ({cls})"]
    try:
        eltern = lib.get_object(sds.k2_find_subobject_data_from_handle(d.get_editor_property("parent_object_handle")))
        info.append(f"Eltern={eltern.get_name() if eltern else None}")
    except Exception:  # noqa: BLE001
        pass
    if isinstance(obj, unreal.SkeletalMeshComponent):
        info.append(f"Mesh={prop(obj, 'skeletal_mesh_asset')}")
        info.append(f"AnimClass={prop(obj, 'anim_class')} Modus={prop(obj, 'animation_mode')}")
        info.append(f"ForcedLOD={prop(obj, 'forced_lod_model')} TickOpt={prop(obj, 'visibility_based_anim_tick_option')}")
        info.append(f"HiddenInGame={prop(obj, 'hidden_in_game')} Visible={prop(obj, 'visible')} OwnerNoSee={prop(obj, 'owner_no_see')} HiddenShadow={prop(obj, 'cast_hidden_shadow')}")
        info.append(f"Leader={prop(obj, 'leader_pose_component')} UseBoundsLeader={prop(obj, 'use_bounds_from_leader_pose_component')}")
        info.append(f"Scale={prop(obj, 'relative_scale3d')} Loc={prop(obj, 'relative_location')}")
    elif isinstance(obj, unreal.GroomComponent):
        info.append(f"Groom={prop(obj, 'groom_asset')} Binding={prop(obj, 'binding_asset')}")
    elif isinstance(obj, unreal.SceneComponent):
        info.append(f"Loc={prop(obj, 'relative_location')}")
    p("  " + " | ".join(str(i) for i in info))

# 3 DT_ItemData: Rüstungs-Zeilen und Metahuman-Schlüssel
p("\n== DT_ItemData ArmorProperties ==")
dt = unreal.load_asset("/Game/Ash/Core/Data/Inventory/DT_ItemData")
namen = list(unreal.DataTableFunctionLibrary.get_data_table_row_names(dt))
spalte = list(unreal.DataTableFunctionLibrary.get_data_table_column_as_string(dt, "ArmorProperties"))
with open(f"{ZIEL}/DT_ItemData__ArmorProperties.txt", "w", encoding="utf-8") as f:
    for n, s in zip(namen, spalte):
        f.write(f"{n}\t{s}\n")
mit_mesh = [n for n, s in zip(namen, spalte) if "ArmorMesh=(" in s and "ArmorMesh=()" not in s]
mit_mh = [n for n, s in zip(namen, spalte) if "Metahuman" in s]
p(f"  Zeilen {len(namen)}, mit ArmorMesh {len(mit_mesh)}, mit Schlüssel Metahuman {len(mit_mh)}: {mit_mh[:20]}")
for n, s in zip(namen, spalte):
    if n in mit_mesh[:3]:
        p("  Beispiel", n, s[:600])

# 4 Umrechner RTG_UE5Manny_Metahuman
p("\n== RTG_UE5Manny_Metahuman ==")
rtg = unreal.load_asset("/Game/Ash/Shared/BaseAssets/Animations/Metahuman/RTG_UE5Manny_Metahuman")
c = unreal.IKRetargeterController.get_controller(rtg)
p("  Controller-Funktionen:", ", ".join(sorted(n for n in dir(c) if not n.startswith("_") and n not in dir(unreal.Object))))
for fn in ("get_source_ik_rig", "get_target_ik_rig"):
    try:
        p(f"  {fn}: {getattr(c, fn)()}")
    except Exception as e:  # noqa: BLE001
        p(f"  {fn}: Fehler {e}")
for sot in (unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET):
    try:
        p(f"  Vorschau {sot}: {c.get_preview_mesh(sot)}")
    except Exception as e:  # noqa: BLE001
        p(f"  Vorschau {sot}: Fehler {e}")
    try:
        posen = list(c.get_retarget_pose_names(sot))
        p(f"  Posen {sot}: {posen}, aktuell {c.get_current_retarget_pose_name(sot)}")
        for pn in posen:
            try:
                p(f"    {pn}: Wurzelversatz {c.get_root_offset_in_retarget_pose(pn, sot)}")
            except Exception as e:  # noqa: BLE001
                p(f"    {pn}: Wurzelversatz Fehler {e}")
    except Exception as e:  # noqa: BLE001
        p(f"  Posen {sot}: Fehler {e}")
try:
    n_ops = c.get_num_retarget_ops()
    p(f"  Ops: {n_ops}")
    for i in range(n_ops):
        op = c.get_retarget_op_at_index(i)
        p(f"    [{i}] {op.get_class().get_name()} aktiv={prop(op, 'enabled')}")
        try:
            p(f"        {op.get_settings()}")
        except Exception:  # noqa: BLE001
            p(f"        {prop(op, 'settings')}")
except Exception as e:  # noqa: BLE001
    p(f"  Ops: Fehler {e}")
try:
    km = c.get_chain_mapping()
    p(f"  Kettenzuordnung: {km}")
except Exception as e:  # noqa: BLE001
    p(f"  Kettenzuordnung: Fehler {e}")

# 5 IK-Rigs
for pfad in (
    "/Game/Ash/Shared/BaseAssets/Assets/Characters/Mannequins/UE5/Rigs/IK_Mannequin",
    "/Game/Ash/Shared/BaseAssets/Animations/Metahuman/IK_Metahuman",
    "/Game/MetaHumans/Common/Common/IK_metahuman",
):
    p(f"\n== {pfad.rsplit('/', 1)[1]} ==")
    rig = unreal.load_asset(pfad)
    if not rig:
        p("  fehlt")
        continue
    rc = unreal.IKRigController.get_controller(rig)
    try:
        p(f"  Mesh={rc.get_skeletal_mesh()} Wurzel={rc.get_retarget_root()}")
    except Exception as e:  # noqa: BLE001
        p(f"  Mesh/Wurzel Fehler {e}")
    try:
        for ch in rc.get_retarget_chains():
            p(f"  Kette {ch.chain_name}: {ch.start_bone} → {ch.end_bone}, Ziel {ch.ik_goal_name}")
    except Exception as e:  # noqa: BLE001
        p(f"  Ketten Fehler {e}")
    try:
        for g in rc.get_all_goals():
            p(f"  Ziel {g.goal_name} an {g.bone_name}")
    except Exception as e:  # noqa: BLE001
        p(f"  Ziele Fehler {e}")
    try:
        for i in range(rc.get_num_solvers()):
            s = rc.get_solver_at_index(i)
            p(f"  Löser [{i}] {s.get_class().get_name()} aktiv={prop(s, 'enabled')}")
    except Exception as e:  # noqa: BLE001
        p(f"  Löser Fehler {e}")

# 6 Beckenhöhen (Referenzpose)
p("\n== Referenzposen ==")
for pfad in (
    "/Game/Ash/Shared/BaseAssets/Assets/Characters/Mannequins/UE5/Meshes/SKM_Manny",
    "/Game/Ash/Shared/BaseAssets/Assets/Characters/Mannequins/UE5/Meshes/SKM_Manny_Simple",
    "/Game/MetaHumans/Oskar/Male/Tall/NormalWeight/Body/m_tal_nrw_body",
):
    mesh = unreal.load_asset(pfad)
    if not mesh:
        p("  fehlt", pfad)
        continue
    try:
        pose = unreal.AnimPose()
        unreal.AnimPoseExtensions.get_ref_pose(mesh, pose)
        werte = []
        for b in ("pelvis", "foot_l", "ball_l", "hand_l", "head"):
            try:
                t = unreal.AnimPoseExtensions.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD)
                werte.append(f"{b} z={t.translation.z:.1f}")
            except Exception as e:  # noqa: BLE001
                werte.append(f"{b} Fehler {e.__class__.__name__}")
        p(f"  {pfad.rsplit('/', 1)[1]}: Skelett={prop(mesh, 'skeleton')} | " + ", ".join(werte))
    except Exception as e:  # noqa: BLE001
        p(f"  {pfad.rsplit('/', 1)[1]}: Skelett={prop(mesh, 'skeleton')} | Pose Fehler {e}")

# 7 Skelette
p("\n== Skelette ==")
for pfad in ("/Game/MetaHumans/Common/Female/Medium/NormalWeight/Body/metahuman_base_skel",
             "/Game/Ash/Shared/BaseAssets/Assets/Characters/Mannequins/UE5/Meshes/SK_Mannequin"):
    sk = unreal.load_asset(pfad)
    if not sk:
        p("  fehlt", pfad)
        continue
    n = "?"
    for fn in ("get_bone_names", "get_num_bones"):
        try:
            r = getattr(sk, fn)()
            n = len(r) if hasattr(r, "__len__") else r
            break
        except Exception:  # noqa: BLE001
            continue
    p(f"  {pfad.rsplit('/', 1)[1]}: Knochen={n} kompatibel={prop(sk, 'compatible_skeletons')}")

with open(f"{ZIEL}/_zusammenfassung.txt", "w", encoding="utf-8") as f:
    f.write("\n".join(zeilen))
p("u1: fertig, Ausgabe in", ZIEL)
