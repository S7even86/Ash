"""Lager: spielbare Figuren aus Combat Master HandsomeSword V1/V2 (S7even 25.10.: „bau mir aus dem pack Sword combat … so einen spielbaren char
wie bei V3“, „wir nehmen die animationen aus dem neuen pack“). Kopien der BCD-Figur (Tools/lager_bcd_spieler.*), nur Clips aus /Game/CombatMasterAnimBundle:
eigene Steh-, Geh-, Hieb-Clips; Laufen und Sprint aus PowerfulSwordAnims (S7even 25.10.: „nimm die von powerful sword“), Ausweichen vor/zurück
aus KatanaAnims (S7even 25.10.: „Dodge vor, Evade zurück“), links/rechts aus DynamicSwordAndShieldV3; V2 eigenes Vorwärts-Laufen. Springen/Fallen bleibt Kubold (im Paket gibt es keinen Sprung).
Aufruf: ue_remote.py "G:/Game/Tools/lager_hs_spieler.py <1|2> <teil>" --project AshLager   (Lager-Editor offen, kein Play)
Teile in Reihenfolge: vorbereiten (Skelett, Root Lock, Bewegungsraum, Montagen) | abp | figur | dann node Tools/lager_hs_spieler.mjs <n> (Schwert an den Paket-Sockel) | karte (öffnet Map_HS_V<n>)"""
import sys
import unreal

eal = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft")
N, PART = sys.argv[1], sys.argv[2]
CM = "/Game/CombatMasterAnimBundle/"
MESHES = CM + "Demo/Characters/Mannequin_UE4/Meshes/"
DSS = CM + "Animations/DynamicSwordAndShieldV3/Root/"
ZIEL = f"/Game/BCD_Spieler/HS{N}"
if N == "1":
    Q = CM + "Animations/HandsomeSwordCombatAnims/"
    MESH = MESHES + "SK_Mannequin_Sword_1H"
    IDLE = Q + "Locomotion/Anim_Sword_1H_Attack_Idle1"
    GEHEN = {d: Q + f"Locomotion/Anim_Sword_1H_Walk_{n}" for d, n in ((0, "Front"), (90, "Right"), (-90, "Left"), (180, "Back"))}
    LAUF_VOR = CM + "Animations/PowerfulSwordAnims/RM/Locomotion/Run/Anim_PS_Hit_Run_F_RM"
    LEICHT = [Q + f"Attack/Anim_Sword_1H_Attack_Slash{i}" for i in range(1, 5)]
    SCHWER = [Q + f"Attack/Anim_Sword_1H_Attack_Stab{i}" for i in range(1, 4)]
else:
    Q = CM + "Animations/HandsomeSwordAnimsV2/"
    MESH = MESHES + "SK_Mannequin_Sword_1H_V2"
    IDLE = Q + "Locomotion/Anim_SwordV2_Idle"
    GEHEN = {d: Q + f"Locomotion/Anim_SwordV2_Walk_{n}" for d, n in ((0, "Front"), (90, "Right"), (-90, "Left"), (180, "Back"))}
    LAUF_VOR = Q + "Locomotion/Anim_SwordV2_Run_Forward"
    LEICHT = [Q + f"Attack/ComboAttack/Anim_SwordV2_Combo2_{i}" for i in range(1, 4)]
    SCHWER = [Q + "Attack/ComboAttack/Anim_SwordV2_Combo1_1", Q + "Attack/ComboAttack/Anim_SwordV2_Combo1_2", Q + "Attack/NormalAttack/Anim_SwordV2_HeavyAttack"]
PS = CM + "Animations/PowerfulSwordAnims/RM/Locomotion/Run/Anim_PS_Hit_Run_"
LAUFEN = {0: LAUF_VOR, 45: PS + "FR_RM", -45: PS + "FL_RM", 90: PS + "R_RM", -90: PS + "L_RM", 135: PS + "BR_RM", -135: PS + "BL_RM", 180: PS + "B_RM"}
SPRINT = PS + "F_RM"
KAT = CM + "Animations/KatanaAnims/Evade/"
AUSWEICHEN = {"Vor": KAT + "Anim_Katana_Dodge", "Links": DSS + "Dodge/Anim_DSS3_Dodge_L_RM", "Rechts": DSS + "Dodge/Anim_DSS3_Dodge_R_RM", "Zurueck": KAT + "Anim_Katana_Evade"}
AUSW_NAME = lambda k: f"M_Ausweichen_{k}" + ("_Katana" if "Katana" in AUSWEICHEN[k] else "")   # neuer Name statt alte Montage löschen
GEH, LAUF, RENN = 200.0, 350.0, 500.0   # Rasterlinien (Achse 0–500, 10 Teilungen = 50er Linien); Powerful-Sword-Laufen ~350 cm/s
KUBOLD_SKELETT = "/Game/Vendor/SwordAnimsetPro/UE4_Mannequin/Mesh/UE4_Mannequin_Skeleton"


def lade(p):
    a = unreal.load_asset(p)
    if not a:
        raise RuntimeError(f"fehlt {p}")
    return a


def tempo(seq):
    L = seq.get_play_length()
    d = AL.get_bone_pose_for_time(seq, "root", L, False).translation - AL.get_bone_pose_for_time(seq, "root", 0.0, False).translation
    return d.length() / L


if PART == "vorbereiten":
    mesh = lade(MESH)
    sk = mesh.get_editor_property("skeleton")
    compat = list(sk.get_editor_property("compatible_skeletons"))
    for p in (KUBOLD_SKELETT, MESHES + "SK_Mannequin_Skeleton_DSS3", MESHES + "SK_Mannequin_Skeleton_PowerfulSword", MESHES + "SK_Mannequin_Skeleton_Katana"):
        s = lade(p)
        if all(c.get_path_name() != s.get_path_name() for c in compat if c):
            compat.append(s)
    sk.set_editor_property("compatible_skeletons", compat)
    eal.save_loaded_asset(sk, only_if_is_dirty=False)
    print("ASH-V Skelett", sk.get_name(), [c.get_name() for c in compat if c])
    # Bewegungsraum: Clips auf der Stelle (Root Lock), Tempo je Probe = Rasterlinie / gemessenes Clip-Tempo
    proben = [(IDLE, d, 0.0) for d in (-180, -90, 0, 90, 180)] + [(p, d, GEH) for d, p in GEHEN.items()] + [(p, d, LAUF) for d, p in LAUFEN.items()]
    proben += [(GEHEN[180], -180, GEH), (LAUFEN[180], -180, LAUF), (SPRINT, 0, RENN)]
    if not eal.does_asset_exist(f"{ZIEL}/BS_HS{N}_Bewegung"):
        f = unreal.BlendSpaceFactoryNew()
        f.set_editor_property("target_skeleton", sk)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(f"BS_HS{N}_Bewegung", ZIEL, unreal.BlendSpace, f)
    bs = lade(f"{ZIEL}/BS_HS{N}_Bewegung")
    ps = list(lade("/Game/Vendor/BCD_Anims/Animations/CoolSwordV3Anims/InPlace/BS_BCD_Bewegung").get_editor_property("blend_parameters"))
    ps[1].set_editor_property("max", RENN)
    ps[1].set_editor_property("grid_num", int(RENN / 50))
    bs.set_editor_property("blend_parameters", ps)
    smp, raten = [], []
    for p, d, v in proben:
        seq = lade(p)
        seq.set_editor_property("enable_root_motion", False)
        seq.set_editor_property("force_root_lock", True)
        eal.save_loaded_asset(seq, only_if_is_dirty=False)
        s = unreal.BlendSample()
        s.set_editor_property("animation", seq)
        s.set_editor_property("sample_value", unreal.Vector(float(d), v, 0.0))
        r = round(v / tempo(seq), 2) if v else 1.0
        s.set_editor_property("rate_scale", r)
        smp.append(s)
        raten.append((seq.get_name()[5:], d, int(v), r))
    bs.set_editor_property("sample_data", smp)
    bs.modify()
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bs])   # Proben wirken erst nach Öffnen (Blend-Space-Falle)
    print("ASH-V Bewegungsraum", len(smp), "gespeichert", eal.save_loaded_asset(bs, only_if_is_dirty=False), raten)
    # Montagen mit Wurzelweg (echte Schritte)
    fertig = []
    for name, quelle in [(f"M_Leicht{i+1}", q) for i, q in enumerate(LEICHT)] + [(f"M_Schwer{i+1}", q) for i, q in enumerate(SCHWER)] + [(AUSW_NAME(k), q) for k, q in AUSWEICHEN.items()]:
        seq = lade(quelle)
        seq.set_editor_property("enable_root_motion", True)
        seq.set_editor_property("force_root_lock", False)
        eal.save_loaded_asset(seq, only_if_is_dirty=False)
        if not eal.does_asset_exist(f"{ZIEL}/{name}"):
            f = unreal.AnimMontageFactory()
            f.set_editor_property("source_animation", seq)
            f.set_editor_property("target_skeleton", seq.get_editor_property("skeleton"))
            eal.save_loaded_asset(unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ZIEL, unreal.AnimMontage, f), only_if_is_dirty=False)
        fertig.append((name, seq.get_name()[5:], round(lade(f"{ZIEL}/{name}").get_play_length(), 2)))
    print("ASH-V Montagen", fertig)

if PART == "abp":
    pfad = f"{ZIEL}/ABP_HS{N}"
    if not eal.does_asset_exist(pfad):
        eal.duplicate_asset("/Game/Vendor/BCD_Anims/Demo/Characters/Mannequin_UE4/Meshes/ABP_BCD", pfad)
    abp = lade(pfad)
    abp.set_editor_property("target_skeleton", lade(MESH).get_editor_property("skeleton"))
    unreal.SystemLibrary.collect_garbage()
    for n in unreal.ObjectIterator(unreal.AnimGraphNode_BlendSpacePlayer):
        if n.get_outermost() != abp.get_outermost() or "TRASH" in n.get_path_name():
            continue
        k = n.get_editor_property("node")
        k.set_editor_property("blend_space", lade(f"{ZIEL}/BS_HS{N}_Bewegung"))
        n.set_editor_property("node", k)
        print("ASH-A", n.get_name(), n.get_editor_property("node").get_editor_property("blend_space").get_name())
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    print("ASH-A", abp.get_name(), abp.get_editor_property("target_skeleton").get_name(), "gespeichert", eal.save_loaded_asset(abp, only_if_is_dirty=False))

if PART == "figur":
    for alt, neu in (("/Game/ThirdPersonBP/Blueprints/BP_BCD_Player", f"{ZIEL}/BP_HS{N}_Player"), ("/Game/ThirdPersonBP/Blueprints/BP_BCD_Modus", f"{ZIEL}/BP_HS{N}_Modus")):
        if not eal.does_asset_exist(neu):
            eal.duplicate_asset(alt, neu)
    bp = lade(f"{ZIEL}/BP_HS{N}_Player")
    cdo = unreal.get_default_object(bp.generated_class())
    m = cdo.get_editor_property("mesh")
    m.set_editor_property("skeletal_mesh_asset", lade(MESH))
    m.set_editor_property("anim_class", lade(f"{ZIEL}/ABP_HS{N}").generated_class())
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(sub.k2_find_subobject_data_from_handle(h))
        if isinstance(o, unreal.StaticMeshComponent):
            o.set_editor_property("static_mesh", lade(CM + "Weapon/Sword/SM_CombatSword"))
            print("ASH-F Schwert", o.get_name(), o.get_editor_property("attach_socket_name") if hasattr(o, "attach_socket_name") else "")
    M = lambda n: lade(f"{ZIEL}/{n}")
    cdo.set_editor_property("LeichtMontagen", [M(f"M_Leicht{i+1}") for i in range(len(LEICHT))])
    cdo.set_editor_property("SchwerMontagen", [M(f"M_Schwer{i+1}") for i in range(len(SCHWER))])
    for k in AUSWEICHEN:
        cdo.set_editor_property(f"Ausweichen{k}", M(AUSW_NAME(k)))
    cdo.set_editor_property("LaufTempo", LAUF)
    cdo.set_editor_property("SprintTempo", RENN)
    cdo.get_editor_property("character_movement").set_editor_property("max_walk_speed", LAUF)   # Grundtempo; LaufTempo setzt Sprint erst beim Loslassen
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    modus = lade(f"{ZIEL}/BP_HS{N}_Modus")
    unreal.get_default_object(modus.generated_class()).set_editor_property("default_pawn_class", bp.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(modus)
    print("ASH-F gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False), eal.save_loaded_asset(modus, only_if_is_dirty=False),
          m.get_editor_property("skeletal_mesh_asset").get_name(), m.get_editor_property("anim_class").get_name())

if PART == "karte":
    karte = CM + f"Map/Map_HS_V{N}"
    if unreal.EditorLevelLibrary.get_editor_world().get_outermost().get_name() != karte:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
        unreal.EditorLevelLibrary.load_level(karte)
    welt = unreal.EditorLevelLibrary.get_editor_world()
    ws = welt.get_world_settings()
    ws.set_editor_property("default_game_mode", lade(f"{ZIEL}/BP_HS{N}_Modus").generated_class())
    if not [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if isinstance(a, unreal.PlayerStart)]:
        ps = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(0, 0, 100))
        ps.set_actor_label(f"PlayerStart_HS{N}")
    print("ASH-K", karte, "Startpunkte", [(a.get_actor_label(), a.get_actor_location().to_tuple()) for a in unreal.EditorLevelLibrary.get_all_level_actors() if isinstance(a, unreal.PlayerStart)],
          "gespeichert", unreal.EditorLevelLibrary.save_current_level())
