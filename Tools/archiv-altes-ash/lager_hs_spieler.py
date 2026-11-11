"""Lager: spielbare Figuren aus Combat Master HandsomeSword V1/V2 (S7even 25.10.: „bau mir aus dem pack Sword combat … so einen spielbaren char
wie bei V3“, „wir nehmen die animationen aus dem neuen pack“). Kopien der BCD-Figur (Tools/lager_bcd_spieler.*), nur Clips aus /Game/CombatMasterAnimBundle:
eigene Steh-, Geh-, Hieb-Clips; Laufen und Sprint aus DynamicSwordAndShieldV3 (kurz Powerful Sword, S7even 25.10. zurück auf Schwert-und-Schild), Ausweichen vor/zurück
aus KatanaAnims (S7even 25.10.: „Dodge vor, Evade zurück“), links/rechts aus DynamicSwordAndShieldV3; V2 eigenes Vorwärts-Laufen. Springen/Fallen bleibt Kubold (im Paket gibt es keinen Sprung).
Dritte Figur PS (S7even 25.10.: „einen mit den Anim_PS_ … powerfulSword“): nur Powerful-Sword-Clips, Ausweichen wie oben, Karte DemoMap_PowerfulSword.
Aufruf: ue_remote.py "G:/Game/Tools/lager_hs_spieler.py <1|2|PS> <teil>" --project AshLager   (Lager-Editor offen, kein Play)
Teile in Reihenfolge: vorbereiten (Skelett, Root Lock, Bewegungsraum, Montagen) | abp | figur | dann node Tools/lager_hs_spieler.mjs <n> (Schwert an den Paket-Sockel) | karte (öffnet die Karte der Figur) | feinschliff (S7even 25.10.: „die Bewegungen verbessern“)"""
import sys
import unreal

eal = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft")
N, PART = sys.argv[1], sys.argv[2]
CM = "/Game/Vendor/CombatMasterAnimBundle/"   # 25.10.: Paket headless nach Vendor sortiert (Faust-Chat); Figuren danach mit Play prüfen
MESHES = CM + "Demo/Characters/Mannequin_UE4/Meshes/"
DSS = CM + "Animations/DynamicSwordAndShieldV3/Root/"
TAG = "PS" if N == "PS" else f"HS{N}"
ZIEL = f"/Game/BCD_Spieler/{TAG}"
KARTE = CM + ("Map/DemoMap_PowerfulSword" if N == "PS" else f"Map/Map_HS_V{N}")
GEH = 200.0
PS = CM + "Animations/PowerfulSwordAnims/RM/"
if N == "1":
    Q = CM + "Animations/HandsomeSwordCombatAnims/"
    MESH = MESHES + "SK_Mannequin_Sword_1H"
    IDLE = Q + "Locomotion/Anim_Sword_1H_Attack_Idle1"
    GEHEN = {d: Q + f"Locomotion/Anim_Sword_1H_Walk_{n}" for d, n in ((0, "Front"), (90, "Right"), (-90, "Left"), (180, "Back"))}
    LAUF_VOR = DSS + "Locomotion/Anim_DSS3_Run_F_RM"
    LEICHT = [Q + f"Attack/Anim_Sword_1H_Attack_Slash{i}" for i in range(1, 5)]
    SCHWER = [Q + f"Attack/Anim_Sword_1H_Attack_Stab{i}" for i in range(1, 4)]
elif N == "PS":
    MESH = MESHES + "SK_Mannequin_PowerfulSword"
    IDLE = PS + "Idle/Anim_PS_Idle_RM"
    GEHEN = {d: PS + f"Locomotion/Walk/Anim_PS_Hit_Walk_{n}_RM" for d, n in ((0, "F"), (45, "FR"), (-45, "FL"), (90, "R"), (-90, "L"), (135, "BR"), (-135, "BL"), (180, "B"))}
    GEH = 150.0   # PS-Gehen ~160 cm/s
    LAUF_VOR = PS + "Locomotion/Run/Anim_PS_Hit_Run_F_RM"
    LEICHT = [PS + f"Attack/ComboAttack/Anim_PS_Combo_A{i}_RM" for i in range(1, 5)]
    SCHWER = [PS + f"Attack/ComboAttack/Anim_PS_Combo_C{i}_RM" for i in range(1, 5)]
else:
    Q = CM + "Animations/HandsomeSwordAnimsV2/"
    MESH = MESHES + "SK_Mannequin_Sword_1H_V2"
    IDLE = Q + "Locomotion/Anim_SwordV2_Idle"
    GEHEN = {d: Q + f"Locomotion/Anim_SwordV2_Walk_{n}" for d, n in ((0, "Front"), (90, "Right"), (-90, "Left"), (180, "Back"))}
    LAUF_VOR = Q + "Locomotion/Anim_SwordV2_Run_Forward"
    LEICHT = [Q + f"Attack/ComboAttack/Anim_SwordV2_Combo2_{i}" for i in range(1, 4)]
    SCHWER = [Q + "Attack/ComboAttack/Anim_SwordV2_Combo1_1", Q + "Attack/ComboAttack/Anim_SwordV2_Combo1_2", Q + "Attack/NormalAttack/Anim_SwordV2_HeavyAttack"]
RUN = PS + "Locomotion/Run/Anim_PS_Hit_Run_" if N == "PS" else DSS + "Locomotion/Anim_DSS3_Run_"   # Powerful Sword nur für die PS-Figur
LAUFEN = {0: LAUF_VOR, 45: RUN + "FR_RM", -45: RUN + "FL_RM", 90: RUN + "R_RM", -90: RUN + "L_RM", 135: RUN + "BR_RM", -135: RUN + "BL_RM", 180: RUN + "B_RM"}
SPRINT = "/Game/Sword_Animations/Animations/Sequence1/04_Run/02_Run_Combat/11_Run_Fast_Combat/Run_Fast_Combat_Loop_Seq" if N == "PS" else RUN + "F_RM"   # PS: 9CG-Sprint mit Schwert (S7even 25.10.), auf der Stelle
SK_9CG = "/Game/Vendor/SwordAnimations9CG/Demo/Mannequin_UE4/Character/Mesh/UE4_Mannequin_Skeleton"
KAT = CM + "Animations/KatanaAnims/Evade/"
AUSWEICHEN = {"Vor": KAT + "Anim_Katana_Dodge", "Links": DSS + "Dodge/Anim_DSS3_Dodge_L_RM", "Rechts": DSS + "Dodge/Anim_DSS3_Dodge_R_RM", "Zurueck": KAT + "Anim_Katana_Evade"}
AUSW_NAME = lambda k: f"M_Ausweichen_{k}" + ("_Katana" if "Katana" in AUSWEICHEN[k] else "")   # neuer Name statt alte Montage löschen
LAUF, RENN = (350.0, 750.0) if N == "PS" else (400.0, 600.0)   # Rasterlinien wie GEH (50er Linien); PS-Füße laufen nur ~240–370 cm/s, DSS3 ~430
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


def fuss_tempo(seq):
    # Tempo des aufgesetzten Fußes relativ zur Wurzel (Median über beide Füße, Fuß höchstens 4 cm über seinem Tiefstpunkt). Grund: Bei den
    # Powerful-Sword-Laufclips ist der Wurzelweg zu lang (vorwärts Wurzel 352, Füße ~240 cm/s) -> Füße rutschen. Gegenprobe DSS3 Run_F: 97 %.
    import statistics
    L, n = seq.get_play_length(), 80
    dt = L / n
    werte = []
    for s in "lr":
        pts = []
        for i in range(n + 1):
            T = None
            for b in ("pelvis", f"thigh_{s}", f"calf_{s}", f"foot_{s}"):
                x = AL.get_bone_pose_for_time(seq, b, i * dt, False)
                T = x if T is None else unreal.MathLibrary.compose_transforms(x, T)
            pts.append(T.translation)
        zmin = min(q.z for q in pts)
        werte += [((pts[i + 1].x - pts[i].x) ** 2 + (pts[i + 1].y - pts[i].y) ** 2) ** .5 / dt for i in range(n) if pts[i].z < zmin + 4 and pts[i + 1].z < zmin + 4]
    return statistics.median(werte)


if PART == "vorbereiten":
    mesh = lade(MESH)
    sk = mesh.get_editor_property("skeleton")
    compat = list(sk.get_editor_property("compatible_skeletons"))
    for p in (KUBOLD_SKELETT, MESHES + "SK_Mannequin_Skeleton_DSS3", MESHES + "SK_Mannequin_Skeleton_PowerfulSword", MESHES + "SK_Mannequin_Skeleton_Katana") + ((SK_9CG,) if N == "PS" else ()):
        s = lade(p)
        if all(c.get_path_name() != s.get_path_name() for c in compat if c):
            compat.append(s)
    sk.set_editor_property("compatible_skeletons", compat)
    eal.save_loaded_asset(sk, only_if_is_dirty=False)
    print("ASH-V Skelett", sk.get_name(), [c.get_name() for c in compat if c])
    # Bewegungsraum: Clips auf der Stelle (Root Lock), Tempo je Probe = Rasterlinie / gemessenes Clip-Tempo
    proben = [(IDLE, d, 0.0) for d in (-180, -90, 0, 90, 180)] + [(p, d, GEH) for d, p in GEHEN.items()] + [(p, d, LAUF) for d, p in LAUFEN.items()]
    proben += [(GEHEN[180], -180, GEH), (LAUFEN[180], -180, LAUF), (SPRINT, 0, RENN)]
    if not eal.does_asset_exist(f"{ZIEL}/BS_{TAG}_Bewegung"):
        f = unreal.BlendSpaceFactoryNew()
        f.set_editor_property("target_skeleton", sk)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset(f"BS_{TAG}_Bewegung", ZIEL, unreal.BlendSpace, f)
    bs = lade(f"{ZIEL}/BS_{TAG}_Bewegung")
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
        r = round(v / (tempo(seq) or 780.0), 2) if v else 1.0   # 9CG-Sprint liegt auf der Stelle, gemacht für 780 cm/s (wie BCD-Figur, Tools/lager_bcd_spieler.py)
        # PS-Laufen: linker und rechter Schritt ungleich lang (fuss_tempo); Mittelweg-Raten bei 300 cm/s gefielen S7even nicht (25.10.) -> wieder eigenes Tempo 350, Wurzel-Raten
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
    pfad = f"{ZIEL}/ABP_{TAG}"
    if not eal.does_asset_exist(pfad):
        eal.duplicate_asset("/Game/Vendor/BCD_Anims/Demo/Characters/Mannequin_UE4/Meshes/ABP_BCD", pfad)
    abp = lade(pfad)
    abp.set_editor_property("target_skeleton", lade(MESH).get_editor_property("skeleton"))
    unreal.SystemLibrary.collect_garbage()
    for n in unreal.ObjectIterator(unreal.AnimGraphNode_BlendSpacePlayer):
        if n.get_outermost() != abp.get_outermost() or "TRASH" in n.get_path_name():
            continue
        k = n.get_editor_property("node")
        k.set_editor_property("blend_space", lade(f"{ZIEL}/BS_{TAG}_Bewegung"))
        n.set_editor_property("node", k)
        print("ASH-A", n.get_name(), n.get_editor_property("node").get_editor_property("blend_space").get_name())
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    print("ASH-A", abp.get_name(), abp.get_editor_property("target_skeleton").get_name(), "gespeichert", eal.save_loaded_asset(abp, only_if_is_dirty=False))

if PART == "figur":
    for alt, neu in (("/Game/ThirdPersonBP/Blueprints/BP_BCD_Player", f"{ZIEL}/BP_{TAG}_Player"), ("/Game/ThirdPersonBP/Blueprints/BP_BCD_Modus", f"{ZIEL}/BP_{TAG}_Modus")):
        if not eal.does_asset_exist(neu):
            eal.duplicate_asset(alt, neu)
    bp = lade(f"{ZIEL}/BP_{TAG}_Player")
    cdo = unreal.get_default_object(bp.generated_class())
    m = cdo.get_editor_property("mesh")
    m.set_editor_property("skeletal_mesh_asset", lade(MESH))
    m.set_editor_property("anim_class", lade(f"{ZIEL}/ABP_{TAG}").generated_class())
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(sub.k2_find_subobject_data_from_handle(h))
        if isinstance(o, unreal.StaticMeshComponent):
            o.set_editor_property("static_mesh", lade(CM + ("Weapon/Sword/SM_PowerfulSword" if N == "PS" else "Weapon/Sword/SM_CombatSword")))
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
    modus = lade(f"{ZIEL}/BP_{TAG}_Modus")
    unreal.get_default_object(modus.generated_class()).set_editor_property("default_pawn_class", bp.generated_class())
    unreal.BlueprintEditorLibrary.compile_blueprint(modus)
    print("ASH-F gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False), eal.save_loaded_asset(modus, only_if_is_dirty=False),
          m.get_editor_property("skeletal_mesh_asset").get_name(), m.get_editor_property("anim_class").get_name())

if PART == "karte":
    karte = KARTE
    if unreal.EditorLevelLibrary.get_editor_world().get_outermost().get_name() != karte:
        unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, False)
        unreal.EditorLevelLibrary.load_level(karte)
    welt = unreal.EditorLevelLibrary.get_editor_world()
    ws = welt.get_world_settings()
    ws.set_editor_property("default_game_mode", lade(f"{ZIEL}/BP_{TAG}_Modus").generated_class())
    if not [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if isinstance(a, unreal.PlayerStart)]:
        ps = unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(700, 600, 100) if N == "PS" else unreal.Vector(0, 0, 100))   # PS: bei (0, 0) steht eine Schaufigur
        ps.set_actor_label(f"PlayerStart_{TAG}")
    print("ASH-K", karte, "Startpunkte", [(a.get_actor_label(), a.get_actor_location().to_tuple()) for a in unreal.EditorLevelLibrary.get_all_level_actors() if isinstance(a, unreal.PlayerStart)],
          "gespeichert", unreal.EditorLevelLibrary.save_current_level())

if PART == "feinschliff":
    # Bildserie 25.10.: 0,1 s nach dem Loslassen stand die Figur schon (Bremsen 2048 + Bodenreibung 8×2), Richtungs- und Tempowechsel ungeglättet,
    # der Körper sprang sofort in die Kamera-Richtung. Jetzt: Anfahren ~0,3 s, Bremsen ~0,35 s, geglättete Achsen, Drehung 540°/s.
    bs = lade(f"{ZIEL}/BS_{TAG}_Bewegung")
    ps = list(bs.get_editor_property("blend_parameters"))
    ps[0].set_editor_property("wrap_input", True)   # Richtung: Glättung über ±180 hinweg (rückwärts) ohne Umweg über vorn
    bs.set_editor_property("blend_parameters", ps)
    ip = list(bs.get_editor_property("interpolation_param"))
    for i, zeit in ((0, 0.1), (1, 0.12)):   # Richtung, Tempo (Sekunden); Richtung kurz, sonst rutschen die Füße beim Drehen
        ip[i].set_editor_property("interpolation_time", zeit)
        ip[i].set_editor_property("interpolation_type", unreal.FilterInterpolationType.BSIT_AVERAGE)
    bs.set_editor_property("interpolation_param", ip)
    bs.modify()
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bs])
    print("ASH-S Bewegungsraum geglättet, gespeichert", eal.save_loaded_asset(bs, only_if_is_dirty=False))
    bp = lade(f"{ZIEL}/BP_{TAG}_Player")
    cdo = unreal.get_default_object(bp.generated_class())
    cm = cdo.get_editor_property("character_movement")
    for k, v in (("max_acceleration", 1200.0), ("braking_deceleration_walking", 1000.0), ("braking_friction_factor", 0.0),
                 ("use_controller_desired_rotation", True), ("rotation_rate", unreal.Rotator(roll=0, pitch=0, yaw=540))):
        cm.set_editor_property(k, v)
    cdo.set_editor_property("use_controller_rotation_yaw", False)   # Drehung über use_controller_desired_rotation mit 540°/s statt sofort
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print("ASH-S Figur", {k: cm.get_editor_property(k) for k in ("max_acceleration", "braking_deceleration_walking", "braking_friction_factor", "use_controller_desired_rotation")},
          "gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))
