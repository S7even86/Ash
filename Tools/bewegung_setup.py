"""Eigene Bewegung (Plan docs/superpowers/plans/2026-10-12-eigene-bewegung-survival-pack.md), Python-Schritte im Ash-Editor.
Aufruf: ue_remote.py "G:/Game/Tools/bewegung_setup.py <teil>" --project Ash   (kein Play)"""
import re
import sys
import unreal

# Namensordnung 20.10. (Tools/anim_ordnung.py): alte Clip-Namen -> neue (A_Ash_…); Skripte bauen Namen noch aus den Quellnamen, darum nachschlagen
import json as _json
_NAMEN = _json.load(open("G:/Game/Tools/anim_namen.json", encoding="utf-8"))
def neu(name):
    return _NAMEN.get(name, name)
sys.stdout.reconfigure(encoding="utf-8")
TAG = "ASH-BEW"
PART = sys.argv[1] if len(sys.argv) > 1 else ""
V = "/Game/Vendor/SimpleSurvivalAnimationPack"
B = "/Game/Ash/Characters/Animations/Bewegung"
MH = B + "/MH"
eal = unreal.EditorAssetLibrary
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError(f"{TAG}: Play läuft")


def fail(t):
    raise RuntimeError(f"{TAG} FEHLER {t}")


if PART == "vendor_pruefen":
    # 839 Dateien + Demo-Karte; Skelett am neuen Ort, ohne Lager-Verknüpfung
    n = len(eal.list_assets(V, recursive=True, include_folder=False))
    a = unreal.load_asset(V + "/Animation/Sequence/BH/Walk/AS_BH_Walk_F_Seq")
    sk = a.get_editor_property("skeleton") if a else None
    comp = list(sk.get_editor_property("compatible_skeletons")) if sk else None
    print(TAG, "Dateien", n, "Skelett", sk.get_path_name() if sk else None, "kompatibel", comp)
    if n < 839 or not sk or not sk.get_path_name().startswith(V + "/Demo/Characters/Mannequins/Meshes/SK_Mannequin") or comp:
        fail("Paket unvollständig, Skelett falsch oder noch mit dem Lager verknüpft")
    print(TAG, "vendor_pruefen OK")


def component_z(seq, bone, t):
    # Höhe im Komponenten-Raum: lokale Posen von root bis zum Knochen aufmultiplizieren
    xf = unreal.Transform()
    for n in reversed(list(unreal.AnimationLibrary.find_bone_path_to_root(seq, bone))):
        xf = unreal.MathLibrary.compose_transforms(unreal.AnimationLibrary.get_bone_pose_for_time(seq, n, t, False), xf)
    return xf.translation.z


def measure(seq):
    # mittlere Beckenhöhe und tiefster Fußballen über 9 Zeitpunkte
    L = seq.get_play_length()
    ts = [L * i / 8.0 for i in range(9)]
    pel = sum(component_z(seq, "pelvis", t) for t in ts) / len(ts)
    ball = min(min(component_z(seq, "ball_l", t), component_z(seq, "ball_r", t)) for t in ts)
    return pel, ball


if PART == "probe":
    jess = unreal.load_asset("/Game/Ash/Characters/Animations/Retargeted/A_Jess_Idle_MH")
    neu = unreal.load_asset(MH + "/AS_BH_Idle_Seq_MH")
    if not neu:
        fail("AS_BH_Idle_Seq_MH fehlt (erst umrechner + probe_umrechnen)")
    (pj, bj), (pn, bn) = measure(jess), measure(neu)
    print(TAG, f"Becken Jess {pj:.1f} / neu {pn:.1f} cm, tiefster Fußballen Jess {bj:.1f} / neu {bn:.1f} cm")
    if abs(pn - pj) > 6.0 or bn < -2.0 or bn > 6.0:
        fail("Umrechnung: Becken oder Fuß falsch (Gewand/Zehenspitzen-Fehler wie 29.09.)")
    print(TAG, "probe OK")


if PART == "umrechner":
    # Muster create_retarget.py; Quelle = Kopie des Paket-IK-Rigs (UE5-Mannequin), Ziel = Epics IK_MH_IKRig
    at = unreal.AssetToolsHelpers.get_asset_tools()
    SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
    manny = unreal.load_asset(V + "/Demo/Characters/Mannequins/Meshes/SKM_Manny_Simple")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    ik_mh = unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/IK_MH_IKRig")
    if not eal.does_asset_exist(B + "/IK_AshManny"):
        eal.duplicate_asset(V + "/Demo/Characters/Mannequins/Rigs/IK_Mannequin", B + "/IK_AshManny")
    ik = unreal.load_asset(B + "/IK_AshManny")
    rtg = unreal.load_asset(B + "/RTG_AshManny_To_MH") or at.create_asset("RTG_AshManny_To_MH", B, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(SRC, ik)
    rc.set_ik_rig(TGT, ik_mh)
    rc.set_preview_mesh(SRC, manny)
    rc.set_preview_mesh(TGT, mh_mesh)
    if rc.get_num_retarget_ops() == 0:
        rc.add_default_ops()
    rc.assign_ik_rig_to_all_ops(SRC, ik)
    rc.assign_ik_rig_to_all_ops(TGT, ik_mh)
    # Root Motion: Ziel-Wurzel root, sonst Becken auf Bodenhöhe (Gewand-Fehler 29.09.)
    root_op = rc.get_op_controller(rc.get_index_of_op_by_name("Root Motion"))
    root_op.set_source_root_bone("root")
    root_op.set_target_root_bone("root")
    root_op.set_target_pelvis_bone("pelvis")
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    tc = unreal.IKRigController.get_controller(ik_mh)
    for c in tc.get_retarget_chains():
        if str(c.get_editor_property("chain_name")) == "Root":
            rc.set_source_chain("None", "Root")
    print(TAG, "Zuordnung", [f"{c.get_editor_property('chain_name')}<-{rc.get_source_chain(c.get_editor_property('chain_name'))}" for c in tc.get_retarget_chains()])
    ik.modify()
    rtg.modify()
    eal.save_loaded_asset(ik, only_if_is_dirty=False)
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    print(TAG, "umrechner OK")


def retarget(paths, refs):
    manny = unreal.load_asset(V + "/Demo/Characters/Mannequins/Meshes/SKM_Manny_Simple")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    rtg = unreal.load_asset(B + "/RTG_AshManny_To_MH")
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    data = [reg.get_assets_by_package_name(p)[0] for p in paths]
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, manny, mh_mesh, rtg, "", "", "", "_MH", MH, False, refs, False)   # target_path, use_source_path, include_referenced, overwrite
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    return res


if PART == "probe_umrechnen":
    r = retarget([V + "/Animation/Sequence/BH/Idle/AS_BH_Idle_Seq"], False)
    print(TAG, "probe_umrechnen", [str(x.package_name) for x in r])


ANIM = ("AnimSequence", "BlendSpace", "BlendSpace1D")
if PART == "alles_pruefen":
    reg = unreal.AssetRegistryHelpers.get_asset_registry()

    def cls_count(path):
        c = {}
        for a in reg.get_assets_by_path(path, recursive=True):
            k = str(a.asset_class_path.asset_name)
            c[k] = c.get(k, 0) + 1
        return c
    src, dst = cls_count(V + "/Animation"), cls_count(MH)
    print(TAG, "Original", src, "umgerechnet", dst)
    if any(str(a.asset_name).endswith("_MH1") for a in reg.get_assets_by_path(MH, recursive=True)):
        fail("_MH1-Kopien (Überschreib-Fehler 29.09.)")
    if any(dst.get(k, 0) < src.get(k, 0) for k in ANIM) or not eal.does_asset_exist(MH + "/ABP_SimpleSurvivalAnim_MH"):
        fail("nicht alles umgerechnet")
    bad = set()
    for a in reg.get_assets_by_path(MH, recursive=True):
        if str(a.asset_class_path.asset_name) in ("BlendSpace", "BlendSpace1D"):
            for s in a.get_asset().get_editor_property("sample_data"):
                if not s.get_editor_property("animation").get_path_name().startswith(MH):
                    bad.add(str(a.asset_name))
    if bad:
        fail(f"Blend Spaces zeigen auf Originale: {sorted(bad)}")
    for n in ["AS_BH_Jog_F_Seq_MH", "AS_1H_Walk_F_Seq_MH", "AS_2H_Run_F_Seq_MH", "AS_BH_Crouch_F_Seq_MH", "AS_BH_Wood-Chopping_Loop_Seq_MH"]:
        pel, ball = measure(unreal.load_asset(MH + "/" + n))
        print(TAG, f"{n}: Becken {pel:.1f}, Fußballen min {ball:.1f}")
        if ball < -3.0:
            fail(f"{n}: Fuß im Boden")
    print(TAG, "alles_pruefen OK")

if PART == "alles":
    if eal.does_asset_exist(MH + "/ABP_SimpleSurvivalAnim_MH"):
        fail("schon umgerechnet – Behälter nie erneut umrechnen (nur Sequenzen, include_referenced=False)")
    eal.delete_asset(MH + "/AS_BH_Idle_Seq_MH")   # Probe aus Task 2, entsteht im Stapel neu (vermeidet _MH1)
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    paths = [str(a.package_name) for a in reg.get_assets_by_path(V + "/Animation", recursive=True) if str(a.asset_class_path.asset_name) in ANIM]
    paths.append(V + "/Blueprints/ABP_SimpleSurvivalAnim")
    res = retarget(paths, True)
    print(TAG, "alles umgerechnet", len(res))

if PART == "einsammeln":
    # 12.10.: erster Lauf hatte use_source_path=True -> _MH-Kopien neben den Originalen in Vendor; in einem Aufruf nach MH
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    found = sorted({x.split(".")[0] for x in eal.list_assets(V, recursive=True, include_folder=False) if x.split(".")[0].endswith("_MH")})
    data = [unreal.AssetRenameData(eal.load_asset(p), MH, p.rsplit("/", 1)[1]) for p in found]
    print(TAG, "einsammeln", len(data), unreal.AssetToolsHelpers.get_asset_tools().rename_assets(data))
    eal.save_directory(MH, only_if_is_dirty=False, recursive=True)
    reds = [a.get_asset() for a in reg.get_assets_by_path(V, recursive=True) if str(a.asset_class_path.asset_name) == "ObjectRedirector"]
    if reds:
        unreal.AssetToolsHelpers.get_asset_tools().fixup_referencers(reds)
    print(TAG, "in Vendor übrig", len([x for x in eal.list_assets(V, recursive=True, include_folder=False) if x.split(".")[0].endswith("_MH")]), "in MH", len(eal.list_assets(MH, recursive=False, include_folder=False)))

if PART == "abp_pruefen":
    abp = unreal.load_asset(B + "/ABP_AshBewegung")
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    deps = [str(d) for d in unreal.AssetRegistryHelpers.get_asset_registry().get_dependencies(B + "/ABP_AshBewegung",
            unreal.AssetRegistryDependencyOptions(include_soft_package_references=True, include_hard_package_references=True)) or []]
    demo = [d for d in deps if "/Blueprints/BP_ThirdPersonCharacter" in d or (d.startswith(V) and "/Animation/" in d)]
    print(TAG, "Abhängigkeiten Demo/Original", demo)
    if demo:
        fail("ABP_AshBewegung hängt noch an der Demo-Figur oder an Original-Animationen")
    for n in ("BS_Ash_Base_Crouch_BH", "BS_Ash_Base_Crouch_1H", "BS_Ash_Base_Crouch_2H"):
        if not eal.does_asset_exist(B + "/" + n):
            fail(f"{n} fehlt")
    print(TAG, "abp_pruefen OK")

if PART == "aufraeumen":
    # Demo-Variablen ohne Verwendung (u. a. BP Third Person Character) entfernen -> keine Abhängigkeit zur Demo-Figur
    abp = unreal.load_asset(B + "/ABP_AshBewegung")
    print(TAG, "entfernt", unreal.BlueprintEditorLibrary.remove_unused_variables(abp))
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)

if PART == "ducken":
    # Achsen wie die Paket-Blend-Spaces (Grad -180..180, Tempo 0..800); Crouch bei Ash-Ducktempo, Crouch_Slow bei einem Drittel
    cdo = unreal.get_default_object(unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class())
    cs = cdo.get_editor_property("character_movement").get_editor_property("max_walk_speed_crouched")
    DIRS = [("F", 0), ("B", 180), ("B", -180), ("L", -90), ("R", 90), ("BL", -135), ("BR", 135)]
    for h in ("BH", "1H", "2H"):
        dst = f"{B}/BS_AshDucken_{h}"
        # an Ort und Stelle ändern: Löschen würde die Ducken-Spieler in ABP_AshBewegung leeren (Review 12.10.)
        bs = unreal.load_asset(dst) or eal.duplicate_asset(f"{MH}/BS_{h}_Jog_Forward_MH", dst)
        # Tempo-Raster in 50er-Schritten (Kopie hatte 100er -> 50/150 rutschten auf 0/100/200, Handtest 12.10.)
        params = bs.get_editor_property("blend_parameters")
        sp = params[1]
        sp.set_editor_property("grid_num", 16)
        params[1] = sp
        bs.set_editor_property("blend_parameters", params)
        samples = []

        def add(name, deg, spd):
            s = unreal.BlendSample()
            s.set_editor_property("animation", unreal.load_asset(f"{MH}/{name}"))
            s.set_editor_property("sample_value", unreal.Vector(deg, spd, 0.0))
            s.set_editor_property("rate_scale", 1.0)
            samples.append(s)
        for deg in (-180, -90, 0, 90, 180):
            add(f"AS_{h}_Crouch_Idle_Seq_MH", deg, 0)
        for d, deg in DIRS:
            add(f"AS_{h}_Crouch_Slow_{d}_Seq_MH", deg, cs / 3.0)
            add(f"AS_{h}_Crouch_{d}_Seq_MH", deg, cs)
        if any(s.get_editor_property("animation") is None for s in samples):
            fail(f"{h}: Ducken-Animation fehlt")
        bs.set_editor_property("sample_data", samples)
        bs.modify()
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
        print(TAG, dst, len(samples), "Proben, Ducken-Tempo", cs)
    # leere Ducken-Spieler (nach altem Lösch-Lauf) wieder füllen; ducken_weiche legt sie in der Reihenfolge 2H, 1H, BH an
    # (Knoten _0/_1/_2, Höhe 300/500/700 – geprüft mit bewegung_abp.mjs positionen)
    abp = unreal.load_asset(B + "/ABP_AshBewegung")
    fixed = []
    for n in unreal.ObjectIterator(unreal.AnimGraphNode_BlendSpacePlayer):
        if n.get_outermost() != abp.get_outermost() or "TRASH" in n.get_path_name() or n.get_outer().get_name() != "AnimGraph":
            continue
        node = n.get_editor_property("node")
        if node.get_editor_property("blend_space") is None:
            h = {"AnimGraphNode_BlendSpacePlayer_0": "2H", "AnimGraphNode_BlendSpacePlayer_1": "1H", "AnimGraphNode_BlendSpacePlayer_2": "BH"}.get(n.get_name())
            if h:
                node.set_editor_property("blend_space", unreal.load_asset(f"{B}/BS_AshDucken_{h}"))
                n.set_editor_property("node", node)
                fixed.append((n.get_name(), h))
    if fixed:
        unreal.BlueprintEditorLibrary.compile_blueprint(abp)
        eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "Ducken-Spieler neu gefüllt", fixed)

if PART == "tag":
    # Tag am Linked-Anim-Graph-Knoten im Körper-ABP -> GetLinkedAnimGraphInstanceByTag("AshBewegung") in den Prüfungen
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH")
    ns = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_LinkedAnimGraph)
          if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name() and n.get_outer().get_name() == "AnimGraph"]
    if len(ns) != 1:
        fail(f"Linked Anim Graph nicht eindeutig: {[n.get_name() for n in ns]}")
    ns[0].set_editor_property("tag", "AshBewegung")
    print(TAG, ns[0].get_name(), "Tag", ns[0].get_editor_property("tag"), "Klasse", ns[0].get_editor_property("node").export_text()[:200])
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)

if PART == "puppe_raus":
    bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    handles = sub.k2_gather_subobject_data_for_blueprint(bp)
    for h in handles:
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
        if o and o.get_name().startswith("GASPPuppet"):
            n = sub.delete_subobject(handles[0], h, bp)
            print(TAG, "GASPPuppet entfernt", n)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    left = [unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h)) for h in sub.k2_gather_subobject_data_for_blueprint(bp)]
    print(TAG, "Bauteile", [o.get_name() for o in left if o])

if PART == "messen":
    for n in sys.argv[2:]:
        pel, ball = measure(unreal.load_asset(MH + "/" + n))
        print(TAG, f"{n}: Becken {pel:.1f}, Fußballen min {ball:.1f}")

if PART == "koerperhoehe":
    # Stellknopf Fußhöhe: Körper-Mesh relativ zur Kapsel (ESRPG -97). Paket-Füße sanken mit -97 ~2,5 cm ein (12.10.).
    bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    cdo = unreal.get_default_object(bp.generated_class())
    m = cdo.get_editor_property("mesh")
    loc = m.get_editor_property("relative_location")
    if len(sys.argv) > 2:
        loc.z = float(sys.argv[2])
        m.set_editor_property("relative_location", loc)
        bp.modify()
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "Körper-Mesh z", unreal.get_default_object(bp.generated_class()).get_editor_property("mesh").get_editor_property("relative_location").z)

if PART == "fusshub":
    for n in sys.argv[2:]:
        seq = unreal.load_asset(MH + "/" + n)
        L = seq.get_play_length()
        zs = [component_z(seq, "foot_l", L * i / 20.0) for i in range(21)]
        print(TAG, f"{n}: Fuß l {min(zs):.1f}..{max(zs):.1f} cm, Länge {L:.2f} s")

if PART == "schritte":
    # ESRPG-Fußschritt-Marke an jeden Bodenkontakt (lokaler Tiefpunkt der Fußhöhe, höchstens 3 cm über dem tiefsten Punkt)
    # eigene Marken-Spur 'AshSchritte' -> wiederholbar (Spur wird vorher geleert). Werte wie Jess (foot_l/foot_r, Typ nach Gangart).
    AL = unreal.AnimationLibrary
    NOTE = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/AnimNotifyes/BP_Notify_Footstep").generated_class()
    ref = unreal.load_asset("/Game/Ash/Characters/Animations/Retargeted/A_Jess_Jog_F_MH")
    FT = type(AL.get_animation_notify_events(ref)[0].get_editor_property("notify").get_editor_property("FootstepType"))
    KINDS = [("_Sprint_", 3), ("_Run_", 3), ("_Jog_", 2), ("_Walk_", 1), ("_Crouch_", 1)]
    SKIP = ("Roll", "Dodge", "Attack", "Jump", "Idle", "To-", "_To_", "Hurt", "Stun", "Die")
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    total, files = {}, 0
    for a in reg.get_assets_by_path(sys.argv[2] if len(sys.argv) > 2 else MH, recursive=False):   # Ordner optional (GASP_MH)
        name = str(a.asset_name)
        if str(a.asset_class_path.asset_name) != "AnimSequence" or any(k in name for k in SKIP):
            continue
        kind = next((v for k, v in KINDS if k in name), None)
        if kind is None:
            continue
        seq = a.get_asset()
        if "AshSchritte" in [str(t) for t in AL.get_animation_notify_track_names(seq)]:
            AL.remove_animation_notify_events_by_track(seq, "AshSchritte")
        else:
            AL.add_animation_notify_track(seq, "AshSchritte")
        L = seq.get_play_length()
        n = max(int(L * 30), 2)
        ts = [L * i / n for i in range(n)]
        hits = 0
        for side in ("l", "r"):
            z = [component_z(seq, f"foot_{side}", t) for t in ts]
            lo = min(z)
            for i in range(n):
                if z[i] <= z[i - 1] and z[i] < z[(i + 1) % n] and z[i] < lo + 3.0:   # Schleife: Nachbarn zyklisch
                    ev = AL.add_animation_notify_event(seq, "AshSchritte", ts[i], NOTE)
                    ev.set_editor_property("FootSocket", f"foot_{side}")
                    ev.set_editor_property("FootstepType", next(m for m in FT if m.value == kind))
                    hits += 1
        total[kind] = total.get(kind, 0) + hits
        files += 1
        eal.save_loaded_asset(seq, only_if_is_dirty=False)
        if hits < 1:
            print(TAG, "keine Schritte gefunden:", name)
    print(TAG, "schritte", files, "Animationen, Marken je Typ (1 Gehen, 2 Joggen, 3 Rennen)", total)

def boom_template(bp):
    # Kamera-Arm (geerbtes Bauteil aus ESRPG) als Vorlage dieser Figur
    sub = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    for h in sub.k2_gather_subobject_data_for_blueprint(bp):
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_object(unreal.SubobjectDataBlueprintFunctionLibrary.get_data(h))
        if isinstance(o, unreal.SpringArmComponent):
            return o
    fail("Kamera-Arm nicht gefunden")


if PART == "tempo":
    # Demo-Karte des Pakets (gelesen 12.10.): Joggen 500, Rennen 800, Beschleunigung 1500, Bremsen 2000, Reibung 8, Sprung 700,
    # Luftsteuerung 0,35, Schwerkraft 1,75. Kamera bleibt ESRPG (Handtest 12.10.: vorher besser, Fadenkreuz) -> Teil kamera_alt.
    # Aufruf: tempo pruefen | tempo setzen
    bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    # 14.10. Grundbewegung GASP (Plan 2026-10-13-grundbewegung-gasp Task 3): Tempo = Wurzeltempo der GASP-Läufe (Gehen 206, Rennen 515,
    # Sprinten 721); Beschleunigung/Bremsen/Sprung bleiben wie Demo-Karte
    WANT_V = {"WalkSpeed": 206.0, "RunSpeed": 515.0, "SprintSpeed": 721.0}
    WANT_C = {"max_acceleration": 1500.0, "braking_deceleration_walking": 2000.0,   # = GSTOPP_BREMS (Bremsweg Rennen ~66 cm)
              "braking_friction_factor": 1.0, "use_separate_braking_friction": True, "braking_friction": 0.0, "ground_friction": 8.0, "jump_z_velocity": 700.0,
              "air_control": 0.35, "gravity_scale": 1.75,
              # S7even 15.10. „Auftrieb sehr stark“ – Auftrieb = auch Schwimmhöhe (eingetaucht = 1/Auftrieb): 1,1 Kopf dauerhaft unter
              # Wasser, 1,25 Kopf wippt unter die Oberfläche -> bleibt 1,5 (ESRPG), Steigen muss anders gebremst werden
              "buoyancy": 1.5,
              # Bremsen ohne Eingabe 700 (Test 15.10.): ruhiger, aber Figur bleibt 35 cm unter der Oberfläche hängen (Steigkraft < Bremsen) -> 0
              "braking_deceleration_swimming": 0.0}
    if len(sys.argv) > 2 and sys.argv[2] == "setzen":
        cdo = unreal.get_default_object(bp.generated_class())
        for k, v in WANT_V.items():
            cdo.set_editor_property(k, v)
        cmc = cdo.get_editor_property("character_movement")
        for k, v in WANT_C.items():
            cmc.set_editor_property(k, v)
        bp.modify()
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
    cdo = unreal.get_default_object(bp.generated_class())
    cmc = cdo.get_editor_property("character_movement")
    ist = {k: cdo.get_editor_property(k) for k in ("WalkSpeed", *WANT_V)}
    ist.update({k: round(cmc.get_editor_property(k), 2) for k in WANT_C})
    print(TAG, "Ist", ist)
    bad = [k for k, v in {**WANT_V, **WANT_C}.items() if abs(float(ist[k]) - float(v)) > 0.01]
    if bad:
        fail(f"Tempo noch nicht wie Demo: {bad}")
    print(TAG, "tempo OK")

if PART == "kamera_alt":
    # Kamera wie vor dem Umbau (Commit edcee26): DT_StanceCameraSettings aus der alten CSV, Kamera-Arm Z 60
    src = sys.argv[2]
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StanceCameraSettings")
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, open(src, encoding="utf-8").read())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    open("G:/Game/Tools/ash_tables/DT_StanceCameraSettings.csv", "w", encoding="utf-8", newline="").write(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))
    bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    arm = boom_template(bp)
    loc = arm.get_editor_property("relative_location")
    arm.set_editor_property("relative_location", unreal.Vector(loc.x, loc.y, 60.0))
    unreal.get_default_object(bp.generated_class()).set_editor_property("DefaultCameraBoomOffset", unreal.Vector(0, 0, 60.0))
    bp.modify()
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "kamera_alt: Arm", boom_template(bp).get_editor_property("relative_location").z)

if PART == "review_pruefen":
    # Abschluss-Review 12.10.: (1) Ducken-Spieler im ABP zeigen auf gültige Blend Spaces, (6) alle eigenen Blend Spaces lösen
    # Marken nur von der stärksten Animation aus (sonst doppelte Schritte in Mischungen)
    abp = unreal.load_asset(B + "/ABP_AshBewegung")
    players = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_BlendSpacePlayer)
               if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name() and n.get_outer().get_name() == "AnimGraph"]
    bad = [n.get_name() for n in players if "BS_AshDucken" in n.get_editor_property("node").export_text() and n.get_editor_property("node").get_editor_property("blend_space") is None]
    nulls = [n.get_name() for n in players if n.get_editor_property("node").get_editor_property("blend_space") is None]
    print(TAG, "Ducken-Spieler", len(players), "ohne Blend Space", nulls)
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    modes = {}
    for path in (MH, B):
        for a in reg.get_assets_by_path(path, recursive=False):
            if str(a.asset_class_path.asset_name) in ("BlendSpace", "BlendSpace1D"):
                modes[str(a.asset_name)] = str(a.get_asset().get_editor_property("notify_trigger_mode"))
    wrong = sorted(k for k, v in modes.items() if "HIGHEST_WEIGHTED" not in v.upper())
    print(TAG, "Blend Spaces", len(modes), "ohne 'stärkste Animation'", wrong[:6], len(wrong))
    # Handtest 12.10.: Raster schob Schleich-Proben auf Tempo 0 -> im Stand nur die Ruhe-Animation
    bad_bs = []
    for h in ("BH", "1H", "2H"):
        for x in unreal.load_asset(f"{B}/BS_AshDucken_{h}").get_editor_property("sample_data"):
            if x.get_editor_property("sample_value").y < 1.0 and "Idle" not in x.get_editor_property("animation").get_name():
                bad_bs.append(f"{h}:{x.get_editor_property('animation').get_name()}")
    print(TAG, "Ducken: Bewegungs-Animationen im Stand", bad_bs)
    if nulls or wrong or len(players) < 3 or bad_bs:
        fail("Review-Punkte offen")
    print(TAG, "review_pruefen OK")

KOPF_FEHLER = []
if PART == "kopf":
    # Kopf-Wackeln: Gier des Kopfes gegenüber spine_05 (Komponenten-Raum) über eine Schleife, Original gegen Umrechnung
    APE = unreal.AnimPoseExtensions
    W = unreal.AnimPoseSpaces.WORLD
    for n in sys.argv[2:]:
        out = []
        gasp = n.startswith("M_Neutral_")   # GASP-Grundbewegung (13.10.)
        quelle = "/Game/Vendor/GASP/Characters/UEFN_Mannequin/Animations" if gasp else V + "/Animation"
        for path in (f"{B + '/GASP_MH' if gasp else MH}/{n}_MH", next(str(a.package_name) for a in unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_path(quelle, recursive=True) if str(a.asset_name) == n)):
            seq = unreal.load_asset(path)
            L = seq.get_play_length()
            rel = []
            for i in range(24):
                pz = APE.get_anim_pose_at_time(seq, L * i / 24.0, unreal.AnimPoseEvaluationOptions())
                rel.append(unreal.MathLibrary.make_relative_transform(APE.get_bone_pose(pz, "head", W), APE.get_bone_pose(pz, "spine_05", W)))   # Kopf relativ zur Brust
            ang = [unreal.MathLibrary.radians_to_degrees(2.0 * unreal.MathLibrary.acos(min(1.0, abs(unreal.MathLibrary.make_relative_transform(t, rel[0]).rotation.w)))) for t in rel]
            out.append(max(ang))
        print(TAG, n, f"Kopf schwenkt gegenüber der Brust: umgerechnet {out[0]:.1f}°, Original {out[1]:.1f}°")
        if out[0] > 1.25 * out[1] + 1.0:
            KOPF_FEHLER.append(n)
    if KOPF_FEHLER:
        fail(f"Kopf dreht in der Umrechnung zu weit (Nacken-Zuordnung): {KOPF_FEHLER}")
    print(TAG, "kopf OK")

if PART == "sprung":
    # Handtest 12.10.: ESRPGs Jump_Server spielt je Haltung eine Ganzkörper-Sprunganimation (StateSlot) über den Paket-Sprung.
    # An der Ash-Figur leeren: JumpAnims (Haltung -> Tabellenzeile) und DefaultJumpAnim ohne Zeile -> FindInteractionPlayData findet nichts
    bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    cdo = unreal.get_default_object(bp.generated_class())
    print(TAG, "vorher", len(cdo.get_editor_property("JumpAnims")), cdo.get_editor_property("DefaultJumpAnim"))
    cdo.set_editor_property("JumpAnims", {})
    h = cdo.get_editor_property("DefaultJumpAnim")
    h.set_editor_property("row_name", "None")
    cdo.set_editor_property("DefaultJumpAnim", h)
    bp.modify()
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    cdo = unreal.get_default_object(bp.generated_class())
    print(TAG, "nachher", len(cdo.get_editor_property("JumpAnims")), cdo.get_editor_property("DefaultJumpAnim"))

if PART == "nacken":
    # Handtest 12.10.: Kopf schwenkte doppelt (Mannequin-Kette Head = neck_01..head trieb beim MetaHuman Neck UND Head).
    # Paket-IK-Rig-Kopie: Kette Head nur noch 'head', neue Kette Neck = neck_01; Zuordnung Neck<-Neck, Head<-Head.
    ik = unreal.load_asset(B + "/IK_AshManny")
    ikc = unreal.IKRigController.get_controller(ik)
    names = [str(c.get_editor_property("chain_name")) for c in ikc.get_retarget_chains()]
    ikc.set_retarget_chain_start_bone("Head", "head")
    if "Neck" not in names:
        ikc.add_retarget_chain("Neck", "neck_01", "neck_01", "")
    ik.modify()
    eal.save_loaded_asset(ik, only_if_is_dirty=False)
    rtg = unreal.load_asset(B + "/RTG_AshManny_To_MH")
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_source_chain("Neck", "Neck")
    rc.set_source_chain("Head", "Head")
    rtg.modify()
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    print(TAG, "Ketten", [(str(c.get_editor_property("chain_name")), str(c.get_editor_property("start_bone").get_editor_property("bone_name")), str(c.get_editor_property("end_bone").get_editor_property("bone_name"))) for c in ikc.get_retarget_chains() if str(c.get_editor_property("chain_name")) in ("Neck", "Head")],
          "Zuordnung Neck<-", rc.get_source_chain("Neck"), "Head<-", rc.get_source_chain("Head"))

if PART == "neu_umrechnen":
    # nur Sequenzen neu (Behälter zeigen per Pfad auf <Name>_MH; Lehre 29.09.: Behälter nie mit Überschreiben umrechnen).
    # DANACH: Editor OHNE Speichern neu starten (Überschreiben leert die Verweise geladener Behälter nur im Speicher), dann schritte.
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    seqs = [a for a in reg.get_assets_by_path(V + "/Animation", recursive=True) if str(a.asset_class_path.asset_name) == "AnimSequence"]
    manny = unreal.load_asset(V + "/Demo/Characters/Mannequins/Meshes/SKM_Manny_Simple")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    rtg = unreal.load_asset(B + "/RTG_AshManny_To_MH")
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(seqs, manny, mh_mesh, rtg, "", "", "", "_MH", MH, False, False, True)
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    stray = [str(r.asset_name) for r in res if not str(r.asset_name).endswith("_MH")]
    print(TAG, "neu umgerechnet", len(res), "von", len(seqs), "unerwartete Namen", stray[:5])

if PART == "ausruesten":
    # Handtest 12.10. (Fackel): Haltungswechsel im Laufen spielte die Paket-Ausrüsten-Animation (ganzer Körper, keine Beine) -> Gleiten.
    # Die Zustände BH-To-1H usw. laufen jetzt sofort durch (Abspielrate 50); ESRPG zeigt das Hantieren selbst. ausruesten [rate]
    rate = float(sys.argv[2]) if len(sys.argv) > 2 else 50.0
    abp = unreal.load_asset(B + "/ABP_AshBewegung")
    done = []
    for n in unreal.ObjectIterator(unreal.AnimGraphNode_SequencePlayer):
        if n.get_outermost() != abp.get_outermost() or "TRASH" in n.get_path_name():
            continue
        node = n.get_editor_property("node")
        seq = node.get_editor_property("sequence")
        if seq and "quip_" in seq.get_name():   # Equip_ und Unequip_
            node.set_editor_property("play_rate", rate)
            n.set_editor_property("node", node)
            done.append((n.get_outer().get_name(), seq.get_name(), n.get_editor_property("node").get_editor_property("play_rate")))
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "ausruesten", len(done), done)

# ---- Teilprojekt A (Plan docs/superpowers/plans/2026-10-12-ash-figur-animation.md)
SCHICHT = B + "/ABP_AshJessSchicht"
FIGUR = B + "/ABP_AshFigur"


def anim_nodes(abp, cls, graph="AnimGraph"):
    unreal.SystemLibrary.collect_garbage()   # gelöschte Knoten bleiben sonst bis zur Bereinigung als Objekte im Graphen
    return [n for n in unreal.ObjectIterator(cls) if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name()
            and (graph is None or n.get_outer().get_name() == graph)]


if PART == "schicht_kopie":
    if not eal.does_asset_exist(SCHICHT):
        eal.duplicate_asset("/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH", SCHICHT)
        eal.save_asset(SCHICHT, only_if_is_dirty=False)
    print(TAG, "schicht_kopie", eal.does_asset_exist(SCHICHT))

if PART == "schicht_pruefen":
    abp = unreal.load_asset(SCHICHT)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    # gelöschte Knoten bleiben als Objekte im Speicher (Rückgängig-Puffer) -> Verknüpfung über die gespeicherten Abhängigkeiten prüfen
    deps = [str(d) for d in unreal.AssetRegistryHelpers.get_asset_registry().get_dependencies(SCHICHT, unreal.AssetRegistryDependencyOptions(include_hard_package_references=True)) or []]
    lag = [d for d in deps if d.endswith("/ABP_AshBewegung")]
    inp = anim_nodes(abp, unreal.AnimGraphNode_LinkedInputPose)
    print(TAG, "Jess-Schicht: verlinkt ABP_AshBewegung", bool(lag), "Eingänge", len(inp), "Status", abp.get_editor_property("status"))
    alt = [d for d in deps if d.endswith("/ABP_AshPlayer_MH")]
    print(TAG, "Jess-Schicht hängt am alten Körper", bool(alt))
    if lag or alt or len(inp) != 1 or "UP_TO_DATE" not in str(abp.get_editor_property("status")):
        fail("Jess-Schicht noch nicht umgebaut")
    print(TAG, "schicht_pruefen OK")

if PART == "figur_kopie":
    if not eal.does_asset_exist(FIGUR):
        eal.duplicate_asset(B + "/ABP_AshBewegung", FIGUR)
        eal.save_asset(FIGUR, only_if_is_dirty=False)
    print(TAG, "figur_kopie", eal.does_asset_exist(FIGUR))

if PART == "figur_pruefen":
    abp = unreal.load_asset(FIGUR)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    deps = [str(d) for d in unreal.AssetRegistryHelpers.get_asset_registry().get_dependencies(FIGUR, unreal.AssetRegistryDependencyOptions(include_hard_package_references=True)) or []]
    lags = [n for n in anim_nodes(abp, unreal.AnimGraphNode_LinkedAnimGraph) if "ABP_AshJessSchicht" in n.get_editor_property("node").export_text()]
    slots = [n.get_editor_property("node").get_editor_property("slot_name") for n in anim_nodes(abp, unreal.AnimGraphNode_Slot)]
    tag = str(lags[0].get_editor_property("tag")) if lags else None
    print(TAG, "Figur: Jess-Schicht", any(d.endswith("/ABP_AshJessSchicht") for d in deps), "alter Körper/Bewegung", [d for d in deps if d.endswith(("/ABP_AshPlayer_MH", "/ABP_AshBewegung"))],
          "Tag", tag, "Kanäle", [str(x) for x in slots], "Status", abp.get_editor_property("status"))
    if not any(d.endswith("/ABP_AshJessSchicht") for d in deps) or any(d.endswith(("/ABP_AshPlayer_MH", "/ABP_AshBewegung")) for d in deps) or tag != "AshJessSchicht" \
            or "UpperBody" not in [str(x) for x in slots] or "UP_TO_DATE" not in str(abp.get_editor_property("status")):
        fail("ABP_AshFigur noch nicht fertig")
    print(TAG, "figur_pruefen OK")

if PART == "tag_setzen":
    # tag_setzen <ABP-Pfad> <Klassen-Teil> <Tag>: Tag am Linked-Anim-Graph-Knoten, dessen Klasse den Teil enthält
    abp = unreal.load_asset(sys.argv[2])
    ns = [n for n in anim_nodes(abp, unreal.AnimGraphNode_LinkedAnimGraph) if sys.argv[3] in n.get_editor_property("node").export_text()]
    for n in ns:
        n.set_editor_property("tag", sys.argv[4])
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "tag_setzen", [n.get_name() for n in ns], sys.argv[4])

if PART == "figur_namen":
    # nach bewegung_abp.mjs figur1: Zwischenspeicher-Name, Kanal UpperBody, Oberkörper-Filter ab spine_01 (Drehung im Modell-Raum)
    import re as _re
    abp = unreal.load_asset(FIGUR)
    for n in anim_nodes(abp, unreal.AnimGraphNode_SaveCachedPose):
        if n.get_editor_property("cache_name") in ("", "None") or str(n.get_editor_property("cache_name")).startswith("SavedPose"):
            n.set_editor_property("cache_name", "AshVorOberkoerper")
    for n in anim_nodes(abp, unreal.AnimGraphNode_Slot):
        node = n.get_editor_property("node")
        if str(node.get_editor_property("slot_name")) == "DefaultSlot" and "Slot_0" not in n.get_name():
            node.set_editor_property("slot_name", "UpperBody")
            n.set_editor_property("node", node)
    for n in anim_nodes(abp, unreal.AnimGraphNode_LayeredBoneBlend):
        node = n.get_editor_property("node")
        txt = _re.sub(r"LayerSetup=\(.*?\)(?=,BlendWeights)", 'LayerSetup=((BranchFilters=((BoneName="spine_01",BlendDepth=0))))', node.export_text()).replace("bMeshSpaceRotationBlend=False", "bMeshSpaceRotationBlend=True")
        node.import_text(txt)
        n.set_editor_property("node", node)
    for n in anim_nodes(abp, unreal.AnimGraphNode_LinkedAnimGraph):
        n.set_editor_property("tag", "AshJessSchicht")
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "figur_namen", [str(n.get_editor_property("cache_name")) for n in anim_nodes(abp, unreal.AnimGraphNode_SaveCachedPose)],
          [str(n.get_editor_property("node").get_editor_property("slot_name")) for n in anim_nodes(abp, unreal.AnimGraphNode_Slot)])

if PART == "umschalten":
    # umschalten [figur|alt]: Animations-Klasse des Körpers der Spielfigur (Rückweg: alt = ABP_AshPlayer_MH)
    ziel = FIGUR if (len(sys.argv) < 3 or sys.argv[2] == "figur") else "/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH"
    bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    m = unreal.get_default_object(bp.generated_class()).get_editor_property("mesh")
    m.set_editor_property("anim_class", unreal.load_asset(ziel).generated_class())
    bp.modify()
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "umschalten", unreal.get_default_object(bp.generated_class()).get_editor_property("mesh").get_editor_property("anim_class").get_name())

if PART == "wurzel":
    # ESRPG erwartet Wurzelbewegung nur aus Montagen (wie ABP_AshPlayer_MH); das Paket-ABP steht auf 'aus allem'
    abp = unreal.load_asset(FIGUR)
    cdo = unreal.get_default_object(abp.generated_class())
    cdo.set_editor_property("root_motion_mode", unreal.RootMotionMode.ROOT_MOTION_FROM_MONTAGES_ONLY)
    abp.modify()
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "wurzel", unreal.get_default_object(abp.generated_class()).get_editor_property("root_motion_mode"))

# ---- Teilprojekt A Task 4: Aktionen auf Paket-Animationen (Zeile -> Animation in MH, Kanal)
AKTIONEN = {}
for i in (1, 2, 3):
    AKTIONEN[f"Attack_Common_A{i}"] = (f"AS_BH_Attack_0{i}_Seq_MH", "StateSlot")
    AKTIONEN[f"Attack_Sword_A{i}"] = (f"AS_1H_Attack_0{i}_Seq_MH", "StateSlot")
    AKTIONEN[f"Attack_Spear_A{i}"] = (f"AS_2H_Attack_0{i}_Seq_MH", "StateSlot")
    for w in ("TwoHanded", "Polearm"):   # eigene Kopie je Waffe: sonst führte die Kombo in die Speer-Zeilen (Review 12.10.)
        AKTIONEN[f"Attack_{w}_A{i}"] = (f"AS_2H_Attack_0{i}_Seq_{w}_MH", "StateSlot")
AKTIONEN["Attack_Torch_A1"] = ("AS_1H_Attack_01_Seq_Torch_MH", "StateSlot")   # eigene Kopie: Fackel bleibt bei einem Schlag
for row, h in (("HitReaction_Default", "BH"), ("HitReaction_Torch", "1H"), ("HitReaction_Spear", "2H"), ("HitReaction_TwoHanded", "2H"), ("HitReaction_Polearm", "2H")):
    AKTIONEN[row] = (f"AS_{h}_Hurt_Light_F_Seq_MH", "UpperBody")
for d in "FBLR":
    AKTIONEN[f"Ash_HitReact_{d}"] = (f"AS_BH_Hurt_Light_{d}_Seq_MH", "UpperBody")
# Sprint-Angriff (Handtest 12.10.): neue Zeilen Attack_<Waffe>_Run (Vorlage = erste Angriffs-Zeile, Marken wie Angriff 1 -> Kombo geht
# mit Angriff 2 weiter); umgestellt im Sprint von BP_AshPlayerCharacter AshLaufAngriff
LAUF_VORLAGE = {}
for w, h, a in (("Common", "BH", "_01"), ("Sword", "1H", "_01"), ("Torch", "1H", "_01"), ("Spear", "2H", ""), ("TwoHanded", "2H", ""), ("Polearm", "2H", "")):
    AKTIONEN[f"Attack_{w}_Run"] = (f"AS_{h}_Run-To-Attack{a}_Seq_{w}_MH", "StateSlot")
    LAUF_VORLAGE[f"Attack_{w}_Run"] = f"Attack_{w}_A1"
# Hinrichtungen und Schleichangriff (Handtest 2 Task 9, S7even 12.10.): Zeilen Attack_<Waffe>_ExecVorn/_ExecHinten/_Schleich, gewählt von
# BP_AshPlayerCharacter AshLaufAngriff (Ziel davor: wehrlos -> vorn, geduckt hinter Ahnungslosem -> hinten, geduckt + ahnungslos -> Schleich).
# Paare laut Paket-Demo: hinten = Execution_01, vorn = 1H Execution_02 bzw. BH/2H Execution_01 (zweihändig ohne eigene Gegner-Animation)
HINRICHTUNG = set()
for w, h in (("Common", "BH"), ("Sword", "1H"), ("Torch", "1H"), ("Spear", "2H"), ("TwoHanded", "2H"), ("Polearm", "2H")):
    vorn = f"AS_1H_Execution_02_Seq_{w}_MH" if h == "1H" else f"AS_{h}_Execution_01_Seq_{w}Vorn_MH"
    hinten = f"AS_1H_Execution_01_Seq_{w}_MH" if h == "1H" else f"AS_{h}_Execution_01_Seq_{w}Hinten_MH"
    schleich = f"AS_2H_Crouch_Attack_Seq_{w}_MH" if h == "2H" else f"AS_{h}_Crouch_Attack_01_Seq_{w}_MH"
    for suf, anim in (("ExecVorn", vorn), ("ExecHinten", hinten), ("Schleich", schleich)):
        AKTIONEN[f"Attack_{w}_{suf}"] = (anim, "StateSlot")
        LAUF_VORLAGE[f"Attack_{w}_{suf}"] = f"Attack_{w}_A1"
        if suf != "Schleich":
            HINRICHTUNG.add(f"Attack_{w}_{suf}")
AKTIONEN["Ash_Dodge_Roll"] = ("AS_BH_Roll_F_Seq_Ash_MH", "DefaultSlot")   # eigene Kopie, Wurzelweg ×ROLLE_WEITE (Handtest 12.10.)
ROLLE_WEITE, ROLLE_RATE = 1.5, 1.05
ANGRIFF_AUSBLENDEN = 0.5   # S7even 12.10.: nach dem Schwert-Angriff zu schnell/ruckartig in den Stand (0,25 s)
ROLLE_AUSBLENDEN = 0.5   # Handtest 3 Punkt 6: Rolle so viele s vor ihrem Ende ausblenden (Wurzelweg endet ~0,85 s, danach stand sie fest)   # Stellknöpfe: Wurzelweg der Rollen-Kopie ×1,25 (≈3,75 m), Rate 1,05 (≈1,22 s); nach Änderung Editor neu starten (komprimierte Daten)
DT_PLAYER = "/Game/Ash/Characters/Animations/DT_AshAnimations_Player"


def dt_rows():
    import csv, io
    dt = unreal.load_asset(DT_PLAYER)
    return dt, list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))


def row_anim(cell):
    m = re.search(r"Anim=\"/Script/Engine\.AnimSequence'([^'.]+)\.", cell)
    return m.group(1) if m else None


def peak_hand_time(seq):
    # Zeitpunkt der schnellsten rechten Hand (Komponenten-Raum) = Schwung-Moment
    L = seq.get_play_length()
    n = max(int(L * 60), 4)
    pos = []
    # ohne Wurzelknochen: bei Lauf-Angriffen (Wurzelbewegung) gewann sonst der Lauf, nicht der Schlag (2H-Treffer bei 0,18 statt 0,38 s)
    path = [b for b in reversed(list(unreal.AnimationLibrary.find_bone_path_to_root(seq, "hand_r"))) if str(b) != "root"]
    for i in range(n + 1):
        xf = unreal.Transform()
        for b in path:
            xf = unreal.MathLibrary.compose_transforms(unreal.AnimationLibrary.get_bone_pose_for_time(seq, b, L * i / n, False), xf)
        pos.append(xf.translation)
    speeds = [(pos[i + 1] - pos[i]).length() for i in range(n)]
    i = max(range(n), key=lambda k: speeds[k])
    return L * (i + 0.5) / n


if PART == "marken":
    # ESRPG-Marken der bisherigen Jess-Animation jeder Zeile anteilig auf die Paket-Animation (Spur AshKampf, wiederholbar);
    # TraceDamage auf den Schwung-Moment (schnellste Hand), ContinueAttack beginnt dort, wo es bei Jess relativ zum Treffer begann
    AL = unreal.AnimationLibrary
    import csv as _csv
    backup = {}
    try:
        backup = {r[0]: r for r in _csv.reader(open("G:/Game/Tools/ash_tables/backup/DT_AshAnimations_Player_vor_paket.csv", encoding="utf-8"))}
    except Exception:
        pass
    _, rows = dt_rows()
    src_of = {r[0]: row_anim(r[2]) for r in rows}
    src_of.update({k: row_anim(v[2]) for k, v in backup.items() if row_anim(v[2]) and "/Retargeted/" in row_anim(v[2])})
    src_of.update({row: src_of.get(tpl) for row, tpl in LAUF_VORLAGE.items()})   # Sprint-Angriff: Marken wie Angriff 1
    done = {}
    for row, (new, _slot) in AKTIONEN.items():
        old_path = src_of.get(row)
        if not old_path or "/Retargeted/" not in old_path or new in done:
            continue
        o, n = unreal.load_asset(old_path), unreal.load_asset(f"{MH}/{new}")
        if not o or not n:
            fail(f"{row}: Animation fehlt ({old_path} / {new})")
        # Python kommt nicht an die Einstellungen der ESRPG-Marken -> Unreal kopiert sie (echte Objekte in der Ziel-Animation),
        # danach werden die Kopien entfernt und dieselben Objekte zeitlich angepasst in die Spur AshKampf gesetzt (wiederholbar)
        def ev_obj(e):
            return e.get_editor_property("notify") or e.get_editor_property("notify_state_class")
        if "AshKampf" in [str(t) for t in AL.get_animation_notify_track_names(n)]:
            AL.remove_animation_notify_events_by_track(n, "AshKampf")
        else:
            AL.add_animation_notify_track(n, "AshKampf")
        before = {ev_obj(e).get_path_name() for e in AL.get_animation_notify_events(n) if ev_obj(e)}
        AL.copy_anim_notifies_from_sequence(o, n, False)
        fresh = [e for e in AL.get_animation_notify_events(n) if ev_obj(e) and ev_obj(e).get_path_name() not in before]
        Lo, Ln = o.get_play_length(), n.get_play_length()
        k = Ln / Lo
        items = [(ev_obj(e), AL.get_anim_notify_event_trigger_time(e), AL.get_anim_notify_event_duration(e), str(e.get_editor_property("notify_name")),
                  e.get_editor_property("notify_state_class") is not None) for e in fresh]
        for name in {it[3] for it in items}:
            AL.remove_animation_notify_events_by_name(n, name)
        hit_old = next((t for obj, t, d, nm, st_ in items if "TraceDamage" in obj.get_class().get_name()), None)
        hit_new = peak_hand_time(n) if hit_old is not None else None
        copied = []
        for obj, t, d, nm, is_state in items:
            if "Footstep" in obj.get_class().get_name():
                continue
            # Hinrichtung: kein Treffer (die Gegner-Treffer-Reaktion bräche dessen Hinrichtungs-Animation ab) und keine Kombo danach
            if row in HINRICHTUNG and any(k in obj.get_class().get_name() for k in ("TraceDamage", "ContinueAttack")):
                continue
            if hit_old is not None and t >= hit_old - 1e-3 and d < Lo - 1e-3:
                t2 = hit_new + (t - hit_old) * k   # Treffer und alles danach am Schwung-Moment ausrichten
            else:
                t2 = t * k
            t2 = max(0.0, min(t2, Ln - 0.01))
            if is_state:
                AL.add_animation_notify_state_event_object(n, t2, min(max(d * k, 0.01), Ln - t2), obj, "AshKampf")
            else:
                AL.add_animation_notify_event_object(n, t2, obj, "AshKampf")
            copied.append((obj.get_class().get_name().replace("BP_Notify", "").replace("_C", ""), round(t2, 2)))
        n.modify()
        eal.save_loaded_asset(n, only_if_is_dirty=False)
        done[new] = (row, round(Lo, 2), round(Ln, 2), round(hit_old, 2) if hit_old is not None else None, round(hit_new, 2) if hit_new else None, copied)
    for new, v in done.items():
        print(TAG, "marken", new, v)

def base_anim(new):
    # Kopie-Name -> Paket-Animation: AS_2H_Attack_01_Seq_TwoHanded_MH -> AS_2H_Attack_01_Seq_MH
    return re.sub(r"_Seq_[A-Za-z]+_MH$", "_Seq_MH", new)


if PART == "aktionen":
    # Zeilen auf Paket-Animationen umschreiben (Sicherung der alten Tabelle einmalig), Tod als eigene Montage ohne Ausblenden
    import csv as _csv, io as _io, os as _os
    dt, rows = dt_rows()
    bk = "G:/Game/Tools/ash_tables/backup/DT_AshAnimations_Player_vor_paket.csv"
    if not _os.path.exists(bk):
        _os.makedirs(_os.path.dirname(bk), exist_ok=True)
        open(bk, "w", encoding="utf-8", newline="").write(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))
    changed = []
    for new, slot in AKTIONEN.values():
        if not eal.does_asset_exist(f"{MH}/{new}"):
            eal.duplicate_asset(f"{MH}/{base_anim(new)}", f"{MH}/{new}")
        if "Execution" in new or "Crouch_Attack" in new:   # Hinrichtung/Schleichangriff: Figur steht fest (Wurzelbewegung der Montage)
            seq = unreal.load_asset(f"{MH}/{new}")
            if not seq.get_editor_property("enable_root_motion"):
                seq.set_editor_property("enable_root_motion", True)
                eal.save_loaded_asset(seq, only_if_is_dirty=False)
        if slot == "UpperBody":   # Oberkörper-Reaktion ohne Wurzelbewegung, sonst rutschen die Füße (Review 12.10.)
            seq = unreal.load_asset(f"{MH}/{new}")
            if seq.get_editor_property("enable_root_motion"):
                seq.set_editor_property("enable_root_motion", False)
                eal.save_loaded_asset(seq, only_if_is_dirty=False)
    # Rolle: Wurzelweg der eigenen Kopie = Original × ROLLE_WEITE (aus dem Original gerechnet -> wiederholbar)
    rb, rn = unreal.load_asset(f"{MH}/AS_BH_Roll_F_Seq_MH"), unreal.load_asset(f"{MH}/{neu(AKTIONEN['Ash_Dodge_Roll'][0])}")
    nf = unreal.AnimationLibrary.get_num_frames(rb)
    keys = [unreal.AnimationLibrary.get_bone_pose_for_frame(rb, "root", f, False) for f in range(nf + 1)]
    rn.get_editor_property("controller").set_bone_track_keys("root", [k.translation * ROLLE_WEITE for k in keys], [k.rotation for k in keys], [k.scale3d for k in keys], True)
    # neu komprimieren lassen (sonst spielt das Spiel die alten Daten): Kompressions-Einstellung neu setzen
    unreal.AnimationLibrary.set_bone_compression_settings(rn, unreal.AnimationLibrary.get_bone_compression_settings(rn))
    rn.modify()
    eal.save_loaded_asset(rn, only_if_is_dirty=False)
    print(TAG, "Rolle: Wurzelweg", round((keys[-1].translation - keys[0].translation).length()), "->",
          round((unreal.AnimationLibrary.get_bone_pose_for_frame(rn, "root", nf, False).translation - unreal.AnimationLibrary.get_bone_pose_for_frame(rn, "root", 0, False).translation).length()), "cm")
    names = [r[0] for r in rows]
    for row, tpl in LAUF_VORLAGE.items():
        if row not in names:
            rows.append([row] + list(next(r for r in rows if r[0] == tpl)[1:]))
    for r in rows[1:]:
        if r[0] in AKTIONEN:
            new, slot = AKTIONEN[r[0]]
            ref = f"/Script/Engine.AnimSequence'{MH}/{new}.{new}'"
            r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f'Anim="{ref}"', r[2])
            r[2] = re.sub(r"SlotName=\"[^\"]*\"", f'SlotName="{slot}"', r[2])
            r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
            if r[0].startswith("Attack_") and r[0] not in HINRICHTUNG:
                r[2] = re.sub(r"BlendOutTime=[\d.]+", f"BlendOutTime={ANGRIFF_AUSBLENDEN:.6f}", r[2])
            if r[0] == "Ash_Dodge_Roll":   # Handtest 12.10.: langsamer und weiter als die erste Fassung (Rate 1,25)
                r[2] = re.sub(r"InPlayRate=[\d.]+", f"InPlayRate={ROLLE_RATE:.6f}", r[2])
                r[2] = re.sub(r"BlendOutTriggerTime=-?[\d.]+", f"BlendOutTriggerTime={ROLLE_AUSBLENDEN:.6f}", r[2])
            changed.append(r[0])
    # Tod: Montage aus der Paket-Animation, bleibt am Ende stehen
    tod = B + "/AM_Ash_Death"
    if not eal.does_asset_exist(tod):
        f = unreal.AnimMontageFactory()
        f.set_editor_property("source_animation", unreal.load_asset(f"{MH}/AS_BH_Die_01_Seq_MH"))
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("AM_Ash_Death", B, unreal.AnimMontage, f)
    m = unreal.load_asset(tod)
    m.set_editor_property("enable_auto_blend_out", False)
    eal.save_loaded_asset(m, only_if_is_dirty=False)
    for r in rows[1:]:
        if r[0] == "Death_Default":
            r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", f"Montage=\"/Script/Engine.AnimMontage'{tod}.AM_Ash_Death'\"", r[1])
            changed.append(r[0])
    out = _io.StringIO()
    _csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "aktionen", len(changed), changed)

if PART == "aktionen_pruefen":
    _, rows = dt_rows()
    bad = []
    for r in rows[1:]:
        if r[0] in AKTIONEN and (B + "/MH/") not in r[2]:
            bad.append(r[0])
        if r[0] == "Death_Default" and "AM_Ash_Death" not in r[1]:
            bad.append(r[0])
    for i in (1, 2, 3):
        for h in ("BH", "1H", "2H"):
            seq = unreal.load_asset(f"{MH}/AS_{h}_Attack_0{i}_Seq_MH")
            kinds = [((e.get_editor_property("notify") or e.get_editor_property("notify_state_class")).get_class().get_name()) for e in unreal.AnimationLibrary.get_animation_notify_events(seq)
                     if (e.get_editor_property("notify") or e.get_editor_property("notify_state_class"))]
            if not any("TraceDamage" in k for k in kinds) or (i < 3 and not any("ContinueAttack" in k for k in kinds)):
                bad.append(f"AS_{h}_Attack_0{i}: Marken {len(kinds)}")
    # Review 12.10.: jede Angriffs-Zeile eigene Animation (Kombo-Ziel NextAnim steckt in der Animation); Oberkörper-Reaktionen ohne Wurzelbewegung
    used = {}
    for r in rows[1:]:
        if r[0] in AKTIONEN and r[0].startswith("Attack_"):
            a = row_anim(r[2])
            if a in used:
                bad.append(f"{r[0]} teilt Animation mit {used[a]}")
            used[a] = r[0]
        if r[0] in AKTIONEN and AKTIONEN[r[0]][1] == "UpperBody":
            seq = unreal.load_asset(row_anim(r[2]))
            if seq and seq.get_editor_property("enable_root_motion"):
                bad.append(f"{r[0]}: Wurzelbewegung an (Füße rutschen)")
    have = {r[0] for r in rows}
    bad += [f"{k}: Zeile fehlt" for k in LAUF_VORLAGE if k not in have]
    for k in [x for x in LAUF_VORLAGE if x not in HINRICHTUNG]:   # Sprint-/Schleichangriff braucht Treffer-Marke (Hinrichtung bewusst ohne)
        seq = unreal.load_asset(f"{MH}/{neu(AKTIONEN[k][0])}")
        kinds = [((e.get_editor_property("notify") or e.get_editor_property("notify_state_class")).get_class().get_name()) for e in unreal.AnimationLibrary.get_animation_notify_events(seq)
                 if (e.get_editor_property("notify") or e.get_editor_property("notify_state_class"))] if seq else []
        if not any("TraceDamage" in x for x in kinds):
            bad.append(f"{k}: keine Treffer-Marke")
    print(TAG, "aktionen_pruefen: nicht umgestellt", bad)
    if bad:
        fail("Aktionen noch nicht auf Paket-Animationen")
    print(TAG, "aktionen_pruefen OK")

if PART == "montagen_teilen":
    # Montagen laufen im Haupt-ABP (ABP_AshFigur); die Kanäle StateSlot/Shooting/... liegen in der verlinkten Jess-Schicht.
    # Schalter: die Jess-Schicht nutzt die Montage-Daten des Haupt-ABP (sonst keine Pose und keine Marken aus Montagen)
    for path, props in ((SCHICHT, {"use_main_instance_montage_evaluation_data": True}),
                        (FIGUR, {"propagate_notifies_to_linked_instances": True, "receive_notifies_from_linked_instances": True})):
        abp = unreal.load_asset(path)
        cdo = unreal.get_default_object(abp.generated_class())
        for k, v in props.items():
            try:
                cdo.set_editor_property(k, v)
                print(TAG, path.rsplit("/", 1)[1], k, cdo.get_editor_property(k))
            except Exception as e:
                print(TAG, path.rsplit("/", 1)[1], k, "?", str(e)[:120])
        abp.modify()
        unreal.BlueprintEditorLibrary.compile_blueprint(abp)
        eal.save_loaded_asset(abp, only_if_is_dirty=False)

def foot_speed(seq):
    # natürliches Tempo einer In-Place-Schleife: wie schnell der aufgesetzte Fuß nach hinten wandert (cm/s), + Fußhub
    L = seq.get_play_length()
    n = max(int(L * 60), 8)
    out = {}
    for side in ("l", "r"):
        pts = []
        for i in range(n + 1):
            xf = unreal.Transform()
            for b in reversed(list(unreal.AnimationLibrary.find_bone_path_to_root(seq, f"foot_{side}"))):
                xf = unreal.MathLibrary.compose_transforms(unreal.AnimationLibrary.get_bone_pose_for_time(seq, b, L * i / n, False), xf)
            pts.append(xf.translation)
        lo = min(p.z for p in pts)
        planted = [i for i in range(n) if pts[i].z < lo + 2.0 and pts[i + 1].z < lo + 2.0]
        v = [((pts[i + 1] - pts[i]) * (n / L)) for i in planted]
        sp = sum((x.x ** 2 + x.y ** 2) ** 0.5 for x in v) / len(v) if v else 0.0
        out[side] = (round(sp), round(max(p.z for p in pts) - lo, 1))
    return out


if PART == "tempo_messen":
    for n in sys.argv[2:]:
        seq = unreal.load_asset(f"{MH}/{n}")
        print(TAG, n, "Länge", round(seq.get_play_length(), 2), "Fuß (Tempo cm/s, Hub cm)", foot_speed(seq))


if PART == "fackel_arm":
    # Fackel vor sich halten (Handtest 12.10.), Stellknopf: fackel_arm [Oberarm-Gier] [Unterarm-Gier] (Grad, Knochenraum, additiv)
    # Werte aus der Pose gerechnet: 40/60 -> Hand ~21 cm vor, ~31 cm über dem Becken (vorher -10/-3)
    ua, la = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (40.0, 60.0)
    abp = unreal.load_asset(FIGUR)
    mods = [n for n in anim_nodes(abp, unreal.AnimGraphNode_ModifyBone)]
    mods.sort(key=lambda n: n.get_name())
    if len(mods) != 2:
        fail(f"Fackel-Arm: {len(mods)} Transform-Knoten statt 2 (erst bewegung_abp.mjs fackel_kette)")
    for n, bone, yaw in ((mods[0], "upperarm_r", ua), (mods[1], "lowerarm_r", la)):
        node = n.get_editor_property("node")
        bref = node.get_editor_property("bone_to_modify")
        bref.set_editor_property("bone_name", bone)
        node.set_editor_property("bone_to_modify", bref)
        node.set_editor_property("rotation_mode", unreal.BoneModificationMode.BMM_ADDITIVE)
        node.set_editor_property("rotation_space", unreal.BoneControlSpace.BCS_BONE_SPACE)
        node.set_editor_property("translation_mode", unreal.BoneModificationMode.BMM_IGNORE)
        node.set_editor_property("scale_mode", unreal.BoneModificationMode.BMM_IGNORE)
        node.set_editor_property("rotation", unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        n.set_editor_property("node", node)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "fackel_arm", [(n.get_name(), str(n.get_editor_property("node").get_editor_property("bone_to_modify").get_editor_property("bone_name")),
                               n.get_editor_property("node").get_editor_property("rotation").yaw) for n in mods])

if PART == "lenken":
    # Kombo lenkbar (Handtest 12.10.): Drehen während Montagen mit Wurzelbewegung erlauben (Standard aus); Drehrate setzt AshKomboLenken
    bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    cmc = unreal.get_default_object(bp.generated_class()).get_editor_property("character_movement")
    cmc.set_editor_property("allow_physics_rotation_during_anim_root_motion", True)
    bp.modify()
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "lenken", unreal.get_default_object(bp.generated_class()).get_editor_property("character_movement").get_editor_property("allow_physics_rotation_during_anim_root_motion"))


ZIEH_ANIMS = [f"AS_{a}_Seq_MH" for a in ("Equip_BH-To-1H", "Equip_BH-To-2H", "Equip_Crouch_BH-To-1H", "Equip_Crouch_BH-To-2H",
                                        "Unequip_1H-To-BH", "Unequip_2H-To-BH", "Unequip_Crouch_1H-To-BH", "Unequip_Crouch_2H-To-BH")]
# Bogen-Plan Task 7 (13.10.): Bögen (Art 4 in der Halterung) ziehen vom Rücken über die Schulter: TakeUp/HideUp (Hand hoch zum Rücken;
# TakeDown/HideDown greifen unten an die Hüfte). Index 8 St ziehen, 9 St wegstecken, 10 Cr ziehen, 11 Cr wegstecken
# Archer 18.10. (Plan 2026-10-18-bogen-archer-bewegung Aufgabe 5e): Archer Equip_Quick/Unequip_Quick (1,58/1,32 s, linke Hand greift über die
# Schulter wie TakeUp/HideUp); geduckt dieselben – die Montage bewegt nur den Oberkörper (Kanal UpperBody)
ZIEH_ANIMS += ["Archer/A_Ash_BowMove_IP_Equip_Quick", "Archer/A_Ash_BowMove_IP_Unequip_Quick"] * 2
# Schwert Teil 2 (23.10.): Hüft-Waffen (Art 1 = Schwerter) ziehen im Stand quer von der linken Hüfte – Index 12 ziehen, 13 wegstecken
# (ESS SSH_Sword_Unsheathe/Sheathe_Hip, umgerechnet von Tools/schwert_kampf.py ziehen; Auswahl in Tools/add_holster.mjs Start). Volle Pfade.
ZIEH_ANIMS += ["/Game/Ash/Characters/Animations/Kampf/Schwert/A_Ash_Sword_Hip_Draw", "/Game/Ash/Characters/Animations/Kampf/Schwert/A_Ash_Sword_Hip_Sheathe"]


def zieh_pfad(a):
    return a if a.startswith("/Game/") else f"{MH}/{a}"
if PART == "zieh_marken":
    # Prüf-Marke (Handtest 2 Punkt 11): Zeit-Partikel-Marke ohne Effekt (wirkungslos; AnimNotifyState selbst ist abstrakt) über die ganze Zieh-/Wegsteck-Animation (Spur AshZiehen, wiederholbar);
    # check_gasp_bewegung.py ziehen_bew fragt sie mit was_anim_notify_state_active_in_any_state ab (Python sieht keine ABP-Zustände)
    AL = unreal.AnimationLibrary
    for a in ZIEH_ANIMS:
        seq = unreal.load_asset(zieh_pfad(a))
        if "AshZiehen" in [str(t) for t in AL.get_animation_notify_track_names(seq)]:
            AL.remove_animation_notify_events_by_track(seq, "AshZiehen")
        else:
            AL.add_animation_notify_track(seq, "AshZiehen")
        AL.add_animation_notify_state_event(seq, "AshZiehen", 0.0, seq.get_play_length(), unreal.AnimNotifyState_TimedParticleEffect)
        eal.save_loaded_asset(seq, only_if_is_dirty=False)
    print(TAG, "zieh_marken", len(ZIEH_ANIMS))


ZIEH_RATE = 1.2   # Stellknopf: Abspielrate der Zieh-/Wegsteck-Animation (1,0 = Paket) – seit 13.10. als Montage der Halterung (AC_AshHolster.ZiehRate)
ZUSTAND_RATE = 50.0   # Halterungen 13.10.: die Zieh-Zustände der Zustandsmaschine laufen fast sofort durch; sichtbar ist die Montage im Kanal UpperBody
if PART == "ziehen_oben":
    # nach bewegung_abp.mjs ziehen_oben: Oberkörper-Filter ab spine_01 (Modell-Raum-Drehung) in den Zieh-Zuständen, Abspielrate normal
    # (ersetzt die Rate 50 aus "ausruesten", die das Ziehen übersprang, weil es den ganzen Körper spielte)
    import re as _re
    abp = unreal.load_asset(FIGUR)
    unreal.SystemLibrary.collect_garbage()
    done = []
    for n in anim_nodes(abp, unreal.AnimGraphNode_SaveCachedPose):
        if str(n.get_editor_property("cache_name")).startswith("SavedPose"):
            n.set_editor_property("cache_name", "AshHauptZustand")
            done.append(("Zwischenspeicher", "AshHauptZustand"))
    for cls in (unreal.AnimGraphNode_LayeredBoneBlend, unreal.AnimGraphNode_SequencePlayer):
        for n in unreal.ObjectIterator(cls):
            if n.get_outermost() != abp.get_outermost() or "TRASH" in n.get_path_name() or not ("-To-" in n.get_outer().get_name() or (
                    cls is unreal.AnimGraphNode_LayeredBoneBlend and n.get_outer().get_name() == "AnimGraph")):
                continue
            node = n.get_editor_property("node")
            if cls is unreal.AnimGraphNode_LayeredBoneBlend:
                txt = _re.sub(r"LayerSetup=\(.*?\)(?=,BlendWeights)", 'LayerSetup=((BranchFilters=((BoneName="spine_01",BlendDepth=0))))', node.export_text()).replace("bMeshSpaceRotationBlend=False", "bMeshSpaceRotationBlend=True")
                node.import_text(txt)
            else:
                node.set_editor_property("play_rate", ZUSTAND_RATE)
            n.set_editor_property("node", node)
            done.append((n.get_outer().get_name(), cls.__name__[13:]))
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "ziehen_oben", len(done), sorted(done))


if PART == "kampf_arme":
    # Faust-Block (Handtest 14.10., Variante B): nach bewegung_abp.mjs kampf_arme a -> „name“ (Zwischenspeicher AshVorArme), nach b ->
    # „filter“ (Slot KampfArme, Filter Schlüsselbeine + Hals, Modell-Raum-Drehung wie die UpperBody-Schicht, Speichern)
    import re as _re
    abp = unreal.load_asset(FIGUR)
    unreal.SystemLibrary.collect_garbage()
    modus = sys.argv[2] if len(sys.argv) > 2 else "name"
    done = []
    if modus == "name":
        for n in anim_nodes(abp, unreal.AnimGraphNode_SaveCachedPose):
            if str(n.get_editor_property("cache_name")).startswith("SavedPose"):
                n.set_editor_property("cache_name", "AshVorArme")
                done.append("AshVorArme")
    else:
        import json
        z = json.load(open("G:/Game/Ash/Saved/kampf_arme.json"))   # Namen der in Schritt b angelegten Knoten
        for cls in (unreal.AnimGraphNode_Slot, unreal.AnimGraphNode_LayeredBoneBlend):
            for n in unreal.ObjectIterator(cls):
                if n.get_outermost() != abp.get_outermost() or "TRASH" in n.get_path_name() or n.get_name() not in (z["slot"], z["lbb"]):
                    continue
                node = n.get_editor_property("node")
                if cls is unreal.AnimGraphNode_Slot:
                    node.set_editor_property("slot_name", "KampfArme")
                else:
                    txt = _re.sub(r"LayerSetup=\(.*?\)(?=,BlendWeights)",
                                  'LayerSetup=((BranchFilters=((BoneName="clavicle_l",BlendDepth=0),(BoneName="clavicle_r",BlendDepth=0),(BoneName="neck_01",BlendDepth=0))))',
                                  node.export_text()).replace("bMeshSpaceRotationBlend=False", "bMeshSpaceRotationBlend=True")
                    node.import_text(txt)
                n.set_editor_property("node", node)
                done.append((cls.__name__[13:], n.get_name()))
        unreal.BlueprintEditorLibrary.compile_blueprint(abp)
        eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "kampf_arme", modus, done)


SITZ_ANIMS = ["AS_BH_Sit_Start_Seq_MH", "AS_BH_Crouch_Sit_Start_Seq_MH", "AS_BH_Sit_Loop_Seq_MH", "AS_BH_Sit_End_Seq_MH"]   # Phase 1–4
if PART == "sitzen_abp":
    # nach bewegung_abp.mjs sitzen + sitzen_abp: Animationen der 4 Abspieler (nach Höhe im Graphen = Phase 1–4)
    abp = unreal.load_asset(FIGUR)
    # nach Höhe im Graphen = Phase 1–4; gelöschte Knoten sieht Python noch (Rückgängig-Speicher) – sie liegen auf denselben Höhen und
    # bekommen dieselbe Animation (wirkungslos)
    evs = anim_nodes(abp, unreal.AnimGraphNode_SequenceEvaluator)
    # 15.10.: zwei Ketten (alter Kanal x=-700, GASP-Kanal x=-2400, bewegung_abp.mjs sitzen_gasp) – je Spalte 4 Höhen
    for x in (-700, -2400):   # andere Abspieler im Graphen (GASP) liegen woanders und bleiben unberührt
        spalte = [n for n in evs if n.get_node_pos().x == x]
        ys = sorted({n.get_node_pos().y for n in spalte})
        if len(ys) != 4:
            fail(f"Sitzen: Spalte x={x}: {len(ys)} Abspieler-Höhen statt 4")
        for n in spalte:
            node = n.get_editor_property("node")
            node.set_editor_property("sequence", unreal.load_asset(f"{MH}/{SITZ_ANIMS[ys.index(n.get_node_pos().y)]}"))
            n.set_editor_property("node", node)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "sitzen_abp", sorted({(n.get_node_pos().y, n.get_editor_property("node").get_editor_property("sequence").get_name()) for n in evs}))


JESS = B + "/Jess"   # Gegner-Kopien (Banditen laufen auf dem ESRPG-Skelett; Ablage S7even 12.10.)
GEGNER_ANIMS = ["AS_1H_Enemy_Execution_01_Seq", "AS_1H_Enemy_Execution_02_Seq", "AS_BH_Enemy_Execution_01_Seq", "AS_BH_Enemy_Execution_02_Seq",
                "AS_BH_Stun_Start_01_Seq", "AS_BH_Stun_Loop_01_Seq", "AS_BH_Stun_End_01_Seq",
                "AS_2H_Enemy_01_Seq", "AS_2H_Enemy_02_Seq"]   # 2H-Gegner heißen im Paket ohne „Execution“ (S7even 12.10.: „die 2 Hand nicht vergessen“)
def jess_umrechnen(namen):
    # Survival-Pack-Animationen (Manny) -> Jess-Skelett der Banditen (Bewegung/Jess, Endung _Jess) über RTG_AshManny_To_Jess
    at = unreal.AssetToolsHelpers.get_asset_tools()
    SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
    manny = unreal.load_asset(V + "/Demo/Characters/Mannequins/Meshes/SKM_Manny_Simple")
    ik, ik_j = unreal.load_asset(B + "/IK_AshManny"), unreal.load_asset("/Game/Ash/Characters/Animations/IK_Jess")
    jess_mesh = unreal.IKRetargeterController.get_controller(unreal.load_asset("/Game/Ash/Characters/Animations/RTG_Jess_To_MH")).get_preview_mesh(SRC)
    rtg = unreal.load_asset(B + "/RTG_AshManny_To_Jess") or at.create_asset("RTG_AshManny_To_Jess", B, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(SRC, ik)
    rc.set_ik_rig(TGT, ik_j)
    rc.set_preview_mesh(SRC, manny)
    rc.set_preview_mesh(TGT, jess_mesh)
    if rc.get_num_retarget_ops() == 0:
        rc.add_default_ops()
    rc.assign_ik_rig_to_all_ops(SRC, ik)
    rc.assign_ik_rig_to_all_ops(TGT, ik_j)
    root_op = rc.get_op_controller(rc.get_index_of_op_by_name("Root Motion"))
    root_op.set_source_root_bone("root")
    root_op.set_target_root_bone("root")
    root_op.set_target_pelvis_bone("pelvis")
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    tc = unreal.IKRigController.get_controller(ik_j)
    print(TAG, "Jess-Zuordnung", [f"{c.get_editor_property('chain_name')}<-{rc.get_source_chain(c.get_editor_property('chain_name'))}" for c in tc.get_retarget_chains()])
    rtg.modify()
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    data = []
    for n in namen:
        hit = [a for a in reg.get_assets_by_path(V + "/Animation", True) if str(a.asset_name) == n]
        if not hit:
            fail(f"Paket-Animation {n} fehlt")
        data.append(hit[0])
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, manny, jess_mesh, rtg, "", "", "", "_Jess", JESS, False, False, True)
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    out = []
    for n in namen:
        s = unreal.load_asset(f"{JESS}/{n}_Jess")
        o = [a for a in data if str(a.asset_name) == n][0].get_asset()
        out.append((n, s.get_editor_property("skeleton").get_name() if s else None, round(s.get_play_length(), 2) if s else None, round(o.get_play_length(), 2)))
    print(TAG, "umrechner_jess", out)
    if any(o[1] is None or "Jess" not in o[1] or abs(o[2] - o[3]) > 0.02 for o in out):
        fail("Jess-Kopien fehlen oder falsch")


if PART == "umrechner_jess":   # Handtest 2 Task 9a: Gegner-Animationen (Hinrichtung, Betäubung)
    jess_umrechnen(GEGNER_ANIMS)

# Liste A3 (S7even 15.10.): Treffer-Reaktion je Richtung bei Banditen – Survival-Pack „Hurt Light“ vorn/hinten/links/rechts
GEGNER_TREFFER = ["AS_BH_Hurt_Light_F_Seq", "AS_BH_Hurt_Light_B_Seq", "AS_BH_Hurt_Light_L_Seq", "AS_BH_Hurt_Light_R_Seq"]
if PART == "treffer_jess":
    jess_umrechnen(GEGNER_TREFFER)

# S7even Handtest 15.10. (t1 „Stolpern um die Hälfte reduzieren“): Wurzelweg der Jess-Treffer auf TREFFER_WEG cm (waagrecht)
# skalieren – gemessen am End-Bild, darum wiederholbar. Nach jedem treffer_jess erneut laufen lassen.
TREFFER_WEG = 10.5   # S7even Handtest 15.10.: 42 -> 21 -> nochmal halbiert
if PART == "treffer_weg":
    AL = unreal.AnimationLibrary
    out = []
    for n_ in GEGNER_TREFFER:
        a = unreal.load_asset(f"{JESS}/{n_}_Jess")
        frames = AL.get_num_frames(a)
        posen = [AL.get_bone_pose_for_frame(a, "root", i, False) for i in range(frames + 1)]
        ende = posen[-1].translation - posen[0].translation
        weit = (ende.x ** 2 + ende.y ** 2) ** 0.5
        k = TREFFER_WEG / weit if weit > 1.0 else 1.0
        p0 = posen[0].translation
        pos = [unreal.Vector(p0.x + (x.translation.x - p0.x) * k, p0.y + (x.translation.y - p0.y) * k, x.translation.z) for x in posen]
        rot = [x.rotation for x in posen]
        skal = [x.scale3d for x in posen]
        a.get_editor_property("controller").set_bone_track_keys("root", pos, rot, skal, True)
        eal.save_loaded_asset(a, only_if_is_dirty=False)
        neu = AL.get_bone_pose_for_frame(a, "root", frames, False).translation - AL.get_bone_pose_for_frame(a, "root", 0, False).translation
        out.append((n_, round(weit, 1), round((neu.x ** 2 + neu.y ** 2) ** 0.5, 1)))
    print(TAG, "treffer_weg (Name, vorher cm, nachher cm)", out)


# Gegner-Seite der Hinrichtungen/Betäubung (Task 9b): Zeile -> (Jess-Kopie, Wiederholungen); Kanal DefaultSlot, Wurzelbewegung an
# (Betäubung: steht fest; Hinrichtung: fällt mit der Animation)
GEGNER_ZEILEN = {"Ash_Betaeubt_Start": ("A_Ash_Enemy_Stun_Start", 1), "Ash_Betaeubt_Schleife": ("A_Ash_Enemy_Stun_Loop", 100),
                 "Ash_Betaeubt_Ende": ("A_Ash_Enemy_Stun_End", 1),
                 "Ash_Hinrichtung_Vorn_1H": ("A_Ash_Enemy_Execution_1H_2", 1), "Ash_Hinrichtung_Hinten_1H": ("A_Ash_Enemy_Execution_1H_1", 1),
                 "Ash_Hinrichtung_Vorn_BH": ("A_Ash_Enemy_Execution_BH_2", 1), "Ash_Hinrichtung_Hinten_BH": ("A_Ash_Enemy_Execution_BH_1", 1),
                 "Ash_Hinrichtung_Vorn_2H": ("A_Ash_Enemy_Attack_2H_1", 1), "Ash_Hinrichtung_Hinten_2H": ("A_Ash_Enemy_Attack_2H_2", 1)}
# Paket-Demo-Paare 2H: vorn Enemy_01 (180 cm, schaut sie an), hinten Enemy_02 (140 cm, gleiche Richtung)
if PART == "bandit_zeilen":
    import csv as _csv, io as _io
    dt = unreal.load_asset("/Game/Ash/Characters/Enemies/DT_AshAnimations_Bandit")
    rows = list(_csv.reader(_io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    tpl = next(r for r in rows[1:] if "Anim=" in r[2])
    names = [r[0] for r in rows]
    for row, (anim, loops) in GEGNER_ZEILEN.items():
        seq = unreal.load_asset(f"{JESS}/{anim}")
        if not seq.get_editor_property("enable_root_motion"):
            seq.set_editor_property("enable_root_motion", True)
            eal.save_loaded_asset(seq, only_if_is_dirty=False)
        r = next((x for x in rows if x[0] == row), None)
        if r is None:
            r = [row] + list(tpl[1:])
            rows.append(r)
        ref = f"/Script/Engine.AnimSequence'{JESS}/{anim}.{anim}'"
        mont = "None"
        if row.startswith("Ash_Hinrichtung_"):   # Halte-Montage: am Ende kein Ausblenden -> bleibt liegen (sonst stand er auf und die Ragdoll warf ihn nochmal)
            am = ("AM_" + anim.replace("_Seq_Jess", "_Jess")) if anim.endswith("_Jess") else neu(anim).replace("A_Ash_", "AM_Ash_", 1)   # Namensordnung 20.10.
            if not eal.does_asset_exist(f"{JESS}/{am}"):
                fac = unreal.AnimMontageFactory()
                fac.set_editor_property("source_animation", seq)
                unreal.AssetToolsHelpers.get_asset_tools().create_asset(am, JESS, unreal.AnimMontage, fac)
            mo = unreal.load_asset(f"{JESS}/{am}")
            mo.set_editor_property("enable_auto_blend_out", False)
            eal.save_loaded_asset(mo, only_if_is_dirty=False)
            mont = f"\"/Script/Engine.AnimMontage'{JESS}/{am}.{am}'\""
        r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", f"Montage={mont}", r[1])
        r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f'Anim="{ref}"', r[2])
        r[2] = re.sub(r"SlotName=\"[^\"]*\"", 'SlotName="DefaultSlot"', r[2])
        r[2] = re.sub(r"LoopCount=\d+", f"LoopCount={loops}", r[2])
        r[2] = re.sub(r"InPlayRate=[\d.]+", "InPlayRate=1.000000", r[2])
    out = _io.StringIO()
    _csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    got = [str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt)]
    print(TAG, "bandit_zeilen", [r for r in GEGNER_ZEILEN if r in got], "Vorlage", tpl[0])
    if any(r not in got for r in GEGNER_ZEILEN):
        fail("Banditen-Zeilen fehlen")


if PART == "handtest3":
    # Handtest 3 (12.10. abends): Haupt-Zustandsmaschine des Paket-ABP nicht neu starten, wenn sie wieder gebraucht wird (während Montagen
    # wird der Paket-Teil nicht ausgewertet; danach startete sie in „bloße Hand“ und zog die Waffe neu = „Wegsteck-Animation nach dem Schlag“);
    # Laufsperre der Rolle 0,75 s (Wert-Quelle Tools/setup_combat.py)
    abp = unreal.load_asset(FIGUR)
    sms = [n for n in anim_nodes(abp, unreal.AnimGraphNode_StateMachine)]
    done = []
    for n in sms:
        node = n.get_editor_property("node")
        node.set_editor_property("reinitialize_on_becoming_relevant", False)
        n.set_editor_property("node", node)
        done.append(n.get_name())
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    dg = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshDodge")
    cdo = unreal.get_default_object(dg.generated_class())
    cdo.set_editor_property("DodgeRollSeconds", 0.7)
    unreal.BlueprintEditorLibrary.compile_blueprint(dg)
    eal.save_loaded_asset(dg, only_if_is_dirty=False)
    print(TAG, "handtest3: Zustandsmaschinen ohne Neustart", done, "| Rolle", unreal.get_default_object(dg.generated_class()).get_editor_property("DodgeRollSeconds"))


if PART == "ducken_raster":
    # Handtest 3 Punkt 1: BS_Ash_Base_Crouch_1H/_2H hatten „Am Raster einrasten“ an (BH aus); im Stand geduckt spielte mit Waffe das langsame
    # Rückwärts-Schleichen (Fußtakt = AS_*_Crouch_Slow_B). Einrasten aus, Achsen neu setzen -> Blend-Space rechnet seine Proben-Lage neu
    out = []
    for n in ("BS_Ash_Base_Crouch_BH", "BS_Ash_Base_Crouch_1H", "BS_Ash_Base_Crouch_2H"):
        bs = unreal.load_asset(f"{B}/{n}")
        ps = list(bs.get_editor_property("blend_parameters"))
        for p in ps:
            p.set_editor_property("snap_to_grid", False)
        bs.modify()
        bs.set_editor_property("blend_parameters", ps)
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
        out.append((n, [p.get_editor_property("snap_to_grid") for p in list(unreal.load_asset(f"{B}/{n}").get_editor_property("blend_parameters"))[:2]]))
    print(TAG, "ducken_raster", out)


if PART == "ducken_neu":
    # Handtest 3 Punkt 1: BS_Ash_Base_Crouch_1H/_2H gaben im Stand das Rückwärts-Schleichen aus (alte, eingerastete Raster-Tabelle aus der Zeit vor der
    # 50er-Korrektur; sichtbare Werte gleich, Neuberechnung per Python wirkt nicht). Neu aufbauen als Kopie des funktionierenden BS_Ash_Base_Crouch_BH
    # mit den Waffen-Animationen (Proben-Lage gleich -> Raster passt), dann die alte Datei damit ersetzen (Verweise wandern mit, Name bleibt)
    out = []
    for w in ("1H", "2H"):
        alt, neu = f"{B}/BS_AshDucken_{w}", f"{B}/BS_AshDucken_{w}_Neu"
        if eal.does_asset_exist(neu):
            eal.delete_asset(neu)
        eal.duplicate_asset(f"{B}/BS_Ash_Base_Crouch_BH", neu)
        bs = unreal.load_asset(neu)
        smp = list(bs.get_editor_property("sample_data"))
        for s_ in smp:
            a = s_.get_editor_property("animation")
            na = unreal.load_asset(f"{MH}/{a.get_name().replace('AS_BH_', f'AS_{w}_')}")
            if not na:
                fail(f"{w}: Animation fehlt für {a.get_name()}")
            s_.set_editor_property("animation", na)
        bs.modify()
        bs.set_editor_property("sample_data", smp)
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
        eal.consolidate_assets(bs, [unreal.load_asset(alt)])   # Verweise (ABP) auf die neue; alte wird Weiterleitung
        eal.delete_asset(alt)                                   # Weiterleitung ohne Verweise weg, dann Name zurück
        eal.rename_asset(neu, alt)
        b2 = unreal.load_asset(alt)
        eal.save_loaded_asset(b2, only_if_is_dirty=False)
        out.append((w, sorted({s_.get_editor_property("animation").get_name()[:18] for s_ in b2.get_editor_property("sample_data")})[:3]))
    for x in (unreal.load_asset(B + "/ABP_AshBewegung"), unreal.load_asset(FIGUR)):   # Verweise auf den alten Namen speichern
        unreal.BlueprintEditorLibrary.compile_blueprint(x)
        eal.save_loaded_asset(x, only_if_is_dirty=False)
    for w in ("1H", "2H"):   # übrig gebliebene _Neu-Weiterleitungen
        if eal.does_asset_exist(f"{B}/BS_AshDucken_{w}_Neu"):
            eal.delete_asset(f"{B}/BS_AshDucken_{w}_Neu")
    abp = unreal.load_asset(FIGUR)
    used = sorted({n.get_editor_property("node").get_editor_property("blend_space").get_path_name() for n in anim_nodes(abp, unreal.AnimGraphNode_BlendSpacePlayer)
                   if n.get_editor_property("node").get_editor_property("blend_space")})
    print(TAG, "ducken_neu", out, "ABP nutzt", used)


DUCKEN_TEMPO = {50: 142.0, 150: 326.0}   # Proben-Tempo der Animation (langsam 142; normal 326 war falsch gemessen, seit 13.10. 190 über ducken_schnell); vorher 50/150 -> zu große Schritte
if PART == "ducken_tempo":
    # S7even 12.10. abends: Schleichen „zu große Schritte“ – bei 150 cm/s lag die schnelle Ducken-Animation (326 cm/s) voll an
    out = []
    for n in ("BS_Ash_Base_Crouch_BH", "BS_Ash_Base_Crouch_1H", "BS_Ash_Base_Crouch_2H"):
        bs = unreal.load_asset(f"{B}/{n}")
        smp = list(bs.get_editor_property("sample_data"))
        for s_ in smp:
            v = s_.get_editor_property("sample_value")
            y = round(v.y)
            if y in DUCKEN_TEMPO:
                s_.set_editor_property("sample_value", unreal.Vector(v.x, DUCKEN_TEMPO[y], v.z))
        bs.modify()
        bs.set_editor_property("sample_data", smp)
        # Lehre 12.10.: per Python geänderte Proben wirken im Spiel erst, wenn der Blend-Space-Editor einmal offen war (rechnet die Tabelle neu)
        aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
        aes.open_editor_for_assets([bs])
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
        aes.close_all_editors_for_asset(bs)
        out.append((n, sorted({round(s_.get_editor_property("sample_value").y) for s_ in unreal.load_asset(f"{B}/{n}").get_editor_property("sample_data")})))
    print(TAG, "ducken_tempo", out)


# Geduckt sprinten (S7even 13.10.: „schneller + Schritte schneller“). Versuch 13.10.: Probe auf 190 + Kopien bei 300 mit Rate 1,58 –
# das Rutschen wurde schlimmer (82 %); gemessen bleibt das Standfuß-Rutschen der normalen Ducken-Animation bis 326 cm/s fast gleich
# (190: 133, 326: 130 cm/s) -> „echtes Tempo 190“ war ein Messfehler. Stand: normale Probe 326, keine schnellen Kopien (DUCK_SCHNELL ==
# DUCK_NATUR). Schnelle Kopien nur, wenn DUCK_SCHNELL > DUCK_NATUR. Tempo der Figur: BP_AshPlayerCharacter.AshDuckSprintTempo = DUCK_SCHNELL
KOPF_OBEN = False   # Stellknopf: True = Werkzeuge mit dem Kopf oben in der Gürtelschlaufe
DUCK_NATUR, DUCK_SCHNELL = 326.0, 326.0   # Stellknöpfe
if PART == "ducken_schnell":
    out = []
    for n in ("BS_Ash_Base_Crouch_BH", "BS_Ash_Base_Crouch_1H", "BS_Ash_Base_Crouch_2H"):
        bs = unreal.load_asset(f"{B}/{n}")
        smp = [s_ for s_ in bs.get_editor_property("sample_data") if abs(s_.get_editor_property("rate_scale") - 1.0) < 0.01]   # alte schnelle Kopien weg
        neu = []
        for s_ in smp:
            v = s_.get_editor_property("sample_value")
            if v.y > 150.0:   # normale Ducken-Probe (190/326)
                s_.set_editor_property("sample_value", unreal.Vector(v.x, DUCK_NATUR, v.z))
                if DUCK_SCHNELL <= DUCK_NATUR + 1.0:
                    continue
                k = unreal.BlendSample()
                k.set_editor_property("animation", s_.get_editor_property("animation"))
                k.set_editor_property("sample_value", unreal.Vector(v.x, DUCK_SCHNELL, v.z))
                k.set_editor_property("rate_scale", DUCK_SCHNELL / DUCK_NATUR)
                neu.append(k)
        smp += neu
        bs.modify()
        bs.set_editor_property("sample_data", smp)
        aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)   # Blend-Space-Python-Falle: Editor einmal öffnen
        aes.open_editor_for_assets([bs])
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
        aes.close_all_editors_for_asset(bs)
        chk = unreal.load_asset(f"{B}/{n}").get_editor_property("sample_data")
        out.append((n, sorted({(round(s_.get_editor_property("sample_value").y), round(s_.get_editor_property("rate_scale"), 2)) for s_ in chk})))
    bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    unreal.get_default_object(bp.generated_class()).set_editor_property("AshDuckSprintTempo", DUCK_SCHNELL)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "ducken_schnell", out, eal.save_loaded_asset(bp, only_if_is_dirty=False))


# ---------- Waffen-Halterungen (Plan docs/superpowers/plans/2026-10-13-halterungen.md) ----------
HOLSTER = "/Game/Ash/Systems/Combat/AC_AshHolster"
# Stellknopf: Art je Hand-Gegenstand (Klasse) – 1 Hüfte, 2 Rücken, 3 Fackel (Hüft-Bewegung, nie am Körper); fehlt = 0 (keine Bewegung)
ART = {}
exec(open("G:/Game/Tools/item_bps_plan.py", encoding="utf-8").read().split("exec(open(")[0])   # liefert HAND (ohne Bau-Plan)
for _n, _h in HAND.items():
    _k = _h["bp"].split("/")[-1] + "_C"
    if _h["rows"][0][len("Ash_U_"):].startswith(("Tool_", "Ash_Knife")):
        # Werkzeuge nie an der Halterung, nur Waffen (S7even 15.10., Plan 2026-10-15-werkzeuge Task 1). Beil/Spitzhacke greifen aber zur
        # Hüfte wie die Fackel (Art 3 = Bewegung, nie am Körper; Task 6, B8); Messer erscheint ohne Bewegung (M6), übrige Werkzeuge: eigene Runden
        if any(w in _n for w in ("Hatchet", "Pickaxe")):
            ART[_k] = 3
        continue
    ART[_k] = 3 if _n == "Torch" else 2 if any(w in _n.lower() for w in ("bow", "spear", "shovel", "hoe", "battleaxe")) else 1   # klein: „Longbow“; Kampfaxt ~1,5 m -> Rücken
# Stellknopf: Lage der Hüft-Halterungen (gedachte rechte Hand) im Komponenten-Raum relativ zum Becken, cm; +X = links, +Y = vorn
HUEFTE_L, HUEFTE_R = unreal.Vector(17.0, -2.0, -4.0), unreal.Vector(-17.0, -2.0, -4.0)


def cs_xf(seq, bone, t):
    # Komponenten-Raum ohne Wurzelknochen (wie peak_hand_time)
    xf = unreal.Transform()
    for b in [b for b in reversed(list(unreal.AnimationLibrary.find_bone_path_to_root(seq, bone))) if str(b) != "root"]:
        xf = unreal.MathLibrary.compose_transforms(unreal.AnimationLibrary.get_bone_pose_for_time(seq, b, t, False), xf)
    return xf


def griff_zeit(seq):
    # Griff-/Ablege-Moment = langsamste rechte Hand zwischen 15 % und 85 %, nahe am Rücken (≤ 42 cm von spine_05; sie hält an der
    # Halterung kurz an – Zweihand-Ziehen hält vorn ein zweites Mal an, 55 cm vom Rücken)
    L = seq.get_play_length()
    n = max(int(L * 60), 8)
    pos = [cs_xf(seq, "hand_r", L * i / n).translation for i in range(n + 1)]
    cand = [i for i in range(n) if 0.15 <= (i + 0.5) / n <= 0.85 and (pos[i] - cs_xf(seq, "spine_05", L * i / n).translation).length() <= 42]
    i = min(cand, key=lambda k: (pos[k + 1] - pos[k]).length())
    return L * (i + 0.5) / n


def griff_huefte(seq):
    # Schwert Teil 2: Griff-/Ablege-Moment an der linken Hüfte = rechte Hand am nächsten am linken Oberschenkel (15–85 %)
    L = seq.get_play_length()
    n = max(int(L * 30), 8)
    ts = [L * i / n for i in range(n + 1) if 0.15 <= i / n <= 0.85]
    return min(ts, key=lambda t: (cs_xf(seq, "hand_r", t).translation - cs_xf(seq, "thigh_l", t).translation).length())


def bogen_griff(seq):
    # Bogen: Griff-/Ablege-Moment = linke Hand am höchsten über dem Becken zwischen 15 % und 85 % (greift über die Schulter zum Rücken)
    L = seq.get_play_length()
    n = max(int(L * 30), 8)
    ts = [L * i / n for i in range(n + 1) if 0.15 <= i / n <= 0.85]
    return max(ts, key=lambda t: cs_xf(seq, "hand_l", t).translation.z - cs_xf(seq, "pelvis", t).translation.z)


if PART == "halterung_daten":
    MM = unreal.MathLibrary
    seqs = [unreal.load_asset(zieh_pfad(a)) for a in ZIEH_ANIMS]
    for s in seqs:   # als Montage abgespielt: keine Wurzelbewegung, Wurzel fest (sonst schöbe die Montage die Figur)
        s.set_editor_property("enable_root_motion", False)
        s.set_editor_property("force_root_lock", True)
        eal.save_loaded_asset(s, only_if_is_dirty=False)
    griff = [bogen_griff(s) if s.get_name().startswith(("Bow_", "A_Ash_Bow")) else griff_huefte(s) if "Sword_Hip" in s.get_name() else griff_zeit(s) for s in seqs]
    e1, e2 = seqs[0], seqs[1]
    hand1 = cs_xf(e1, "hand_r", griff[0])
    pel0 = cs_xf(e1, "pelvis", 0.0)
    pose = []
    for off in (HUEFTE_L, HUEFTE_R):
        want = unreal.Transform(pel0.translation + off, hand1.rotation.rotator(), unreal.Vector(1, 1, 1))
        pose.append(MM.make_relative_transform(want, pel0))
    pose.append(MM.make_relative_transform(cs_xf(e2, "hand_r", griff[1]), cs_xf(e2, "pelvis", griff[1])))   # Rücken = Hand im Zweihand-Griff
    # Bögen hängen an hand_l: eigene Rücken-Pose aus der linken Hand im selben Moment (sonst gespiegelt/verdreht)
    pose.append(MM.make_relative_transform(cs_xf(e2, "hand_l", griff[1]), cs_xf(e2, "pelvis", griff[1])))
    bp = unreal.load_asset(HOLSTER)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("ZiehAnims", seqs)
    cdo.set_editor_property("ZiehGriff", griff)
    cdo.set_editor_property("ZiehLaenge", [s.get_play_length() for s in seqs])
    cdo.set_editor_property("SlotPose", pose)
    cdo.set_editor_property("ArtNamen", list(ART))
    cdo.set_editor_property("ArtWerte", [4 if "bow" in k.lower() else v for k, v in ART.items()])
    for k, v in (("ZiehRate", ZIEH_RATE), ("WechselDauer", 1.2), ("HueftIK", 1.0)):
        cdo.set_editor_property(k, v)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "halterung_daten gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False), [round(g, 2) for g in griff],
          [(round(p.translation.x), round(p.translation.y), round(p.translation.z)) for p in pose], len(ART))

if PART == "halterung_pruefen":
    if not eal.does_asset_exist(HOLSTER):
        fail("Komponente fehlt (AC_AshHolster)")
    cdo = unreal.get_default_object(unreal.load_asset(HOLSTER).generated_class())
    seqs, griff, laenge = list(cdo.get_editor_property("ZiehAnims")), list(cdo.get_editor_property("ZiehGriff")), list(cdo.get_editor_property("ZiehLaenge"))
    if [s.get_name() if s else None for s in seqs] != [a.split("/")[-1] for a in ZIEH_ANIMS]:
        fail(f"ZiehAnims falsch: {[s.get_name() if s else None for s in seqs]}")
    for s, g, L in zip(seqs, griff, laenge):
        if s.get_editor_property("enable_root_motion") or not s.get_editor_property("force_root_lock"):
            fail(f"{s.get_name()}: Wurzelbewegung noch an")
        if not 0.15 * L <= g <= 0.85 * L or abs(L - s.get_play_length()) > 0.01:
            fail(f"{s.get_name()}: Griff {g:.2f} s / Länge {L:.2f} unplausibel")
        huefte = "Sword_Hip" in s.get_name()   # Schwert Teil 2: Hüft-Griff am linken Oberschenkel statt am oberen Rücken
        d = (cs_xf(s, "hand_l" if s.get_name().startswith(("Bow_", "A_Ash_Bow")) else "hand_r", g).translation - cs_xf(s, "thigh_l" if huefte else "spine_05", g).translation).length()
        if d > (60 if s.get_name().startswith(("Bow_", "A_Ash_Bow")) else 35 if huefte else 45):   # A_Ash_Bow: Namensordnung 20.10.   # Bogen: Hand über der Schulter, Bogenmitte hängt tiefer
            fail(f"{s.get_name()}: Hand im Griff-Moment {d:.0f} cm vom oberen Rücken (Halterung nicht erreicht)")
    art = dict(zip(cdo.get_editor_property("ArtNamen"), cdo.get_editor_property("ArtWerte")))
    # Werkzeuge (Plan 2026-10-15-werkzeuge, S7even 15.10.): nie an der Halterung -> keine Art (None)
    for k, v in (("BP_AshSword_C", 1), ("BP_AshWoodenSpear_C", 2), ("BP_AshTorch_C", 3), ("BP_AshBow_C", 4), ("BP_AshStoneHatchet_C", 3),
                 ("BP_AshHunterBow_C", 4), ("BP_AshSteelHoe_C", None), ("BP_AshIronKnife_C", None),
                 ("BP_AshSharpStone_C", None), ("BP_AshSteelPickaxe_C", 3), ("BP_AshCopperHatchet_C", 3), ("BP_AshMallet_C", None), ("BP_AshBattleAxe_C", 2)):
        if art.get(k) != v:
            fail(f"Art {k} = {art.get(k)} statt {v}")
    if len(cdo.get_editor_property("SlotPose")) != 4:
        fail("SlotPose braucht 4 Posen (Hüfte L, Hüfte R, Rücken rechte Hand, Rücken linke Hand für Bögen)")
    if not unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/BP_AshSettingsSave").generated_class()).get_editor_property("AshShowHolster"):
        fail("Einstellung Waffen am Körper zeigen steht im Standard auf aus")
    print(TAG, "halterung_pruefen OK", [round(g, 2) for g in griff])

if PART == "halter_ik":
    # nach bewegung_abp.mjs halter_ik: Two Bone IK auf hand_r, Ziel in Weltkoordinaten (AshIKZiel), Ellbogen-Richtung aus der Animation
    # (Gelenk-Ziel = lowerarm_r selbst); ohne Strecken
    abp = unreal.load_asset(FIGUR)
    done = []
    for n in anim_nodes(abp, unreal.AnimGraphNode_TwoBoneIK):
        node = n.get_editor_property("node")
        txt = node.export_text()
        if 'IKBone=(BoneName="hand_l")' in txt:
            continue   # linke Hand am Stiel (links_ik) nicht anfassen
        if n.get_name() == "AnimGraphNode_TwoBoneIK_2":
            continue   # Sehnen-Griff (add_bogen.mjs sehne_hand) stellt bogen_setup.py sehne_ik_knoten ein (mit Strecken)
        txt = re.sub(r"IKBone=\(BoneName=\"[^\"]*\"\)", 'IKBone=(BoneName="hand_r")', txt)
        txt = re.sub(r"EffectorLocationSpace=\w+", "EffectorLocationSpace=BCS_WorldSpace", txt)
        txt = re.sub(r"JointTargetLocationSpace=\w+", "JointTargetLocationSpace=BCS_BoneSpace", txt)
        txt = re.sub(r"JointTarget=\(bUseSocket=False,BoneReference=\(BoneName=\"[^\"]*\"\)", 'JointTarget=(bUseSocket=False,BoneReference=(BoneName="lowerarm_r")', txt)
        txt = txt.replace("bAllowStretching=True", "bAllowStretching=False")
        node.import_text(txt)
        n.set_editor_property("node", node)
        done.append(re.findall(r"IKBone=\([^)]*\)|EffectorLocationSpace=\w+|JointTargetLocationSpace=\w+|JointTarget=\(BoneReference=\([^)]*\)", n.get_editor_property("node").export_text()))
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "halter_ik", done)

if PART == "links_ik":
    # nach bewegung_abp.mjs links_ik: der Two-Bone-IK-Knoten, der nicht hand_r führt -> hand_l; Ziel im Raum von hand_r (AshLinksZiel,
    # aktuelles Bild), Ellbogen-Richtung aus der Animation (Gelenk-Ziel lowerarm_l), ohne Strecken, Drehung der Hand bleibt aus der Animation
    abp = unreal.load_asset(FIGUR)
    done = []
    for n in anim_nodes(abp, unreal.AnimGraphNode_TwoBoneIK):
        node = n.get_editor_property("node")
        txt = node.export_text()
        if 'IKBone=(BoneName="hand_r")' in txt:
            continue
        txt = re.sub(r"IKBone=\(BoneName=\"[^\"]*\"\)", 'IKBone=(BoneName="hand_l")', txt)
        txt = re.sub(r"EffectorLocationSpace=\w+", "EffectorLocationSpace=BCS_BoneSpace", txt)
        txt = re.sub(r"EffectorTarget=\(bUseSocket=False,BoneReference=\(BoneName=\"[^\"]*\"\)", 'EffectorTarget=(bUseSocket=False,BoneReference=(BoneName="hand_r")', txt)
        txt = re.sub(r"JointTargetLocationSpace=\w+", "JointTargetLocationSpace=BCS_BoneSpace", txt)
        txt = re.sub(r"JointTarget=\(bUseSocket=False,BoneReference=\(BoneName=\"[^\"]*\"\)", 'JointTarget=(bUseSocket=False,BoneReference=(BoneName="lowerarm_l")', txt)
        txt = txt.replace("bAllowStretching=True", "bAllowStretching=False")
        node.import_text(txt)
        n.set_editor_property("node", node)
        done.append(re.findall(r"IKBone=\([^)]*\)|EffectorLocationSpace=\w+|EffectorTarget=\(bUseSocket=\w+,BoneReference=\([^)]*\)|JointTarget=\(bUseSocket=\w+,BoneReference=\([^)]*\)", n.get_editor_property("node").export_text()))
    if len(done) != 1:
        raise RuntimeError(f"{TAG} links_ik: {len(done)} Knoten statt 1 – erst bewegung_abp.mjs links_ik")
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "links_ik", done)

# ---------- Halterungen neu (13.10. mittags, S7even: „Position passt nicht, Bogen hinterlässt nur Pfeil“) ----------
# Statt berechneter Hand-Posen: 3 Sockel am MetaHuman-Körper (zum Selbst-Verschieben im Skelett-Editor, Reiter Skeleton, Mesh-Sockel)
# und je Waffe eine Lage, die den Griff (Hand-Sockel-Punkt) an den Sockel und die lange Seite der Waffe entlang dessen roten Pfeil (X) legt.
BODY = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
# Stellknöpfe Start-Lage (Komponenten-Raum der Figur, cm; +X links, +Y vorn, +Z hoch; Richtung = wohin die Waffe vom Griff aus zeigt)
SOCKEL = {
    # 13.10. Nahaufnahmen: Schwert hing vor dem Oberschenkel, Hand ging durch die Parierstange -> seitlich etwas hinter die Hüfte, steiler nach hinten
    "AshHalter_HuefteL": ("pelvis", unreal.Vector(21.0, -6.0, 4.0), unreal.Vector(0.2, -0.65, -1.0)),
    "AshHalter_HuefteR": ("pelvis", unreal.Vector(-21.0, -6.0, 4.0), unreal.Vector(-0.2, -0.65, -1.0)),
    "AshHalter_Ruecken": ("spine_03", unreal.Vector(10.0, -18.0, -12.0), unreal.Vector(-0.55, -0.1, 1.0)),
}
if PART == "halter_sockel":
    # nur anlegen, wenn sie fehlen (danach gehören die Sockel S7even: Lage im Editor einstellen; --neu setzt sie zurück)
    MM = unreal.MathLibrary
    skm = unreal.load_asset(BODY)
    ref = unreal.load_asset(f"{MH}/AS_Equip_BH-To-1H_Seq_MH")   # Bild 0 = Stand mit bloßen Händen
    neu = "--neu" in sys.argv
    out = []
    for name, (bone, off, d) in SOCKEL.items():
        if skm.find_socket(name) and not neu:
            out.append((name, "schon da"))
            continue
        if skm.find_socket(name):
            skm.remove_socket(name)
        bcs = cs_xf(ref, bone, 0.0)
        pel = cs_xf(ref, "pelvis", 0.0)
        want = unreal.Transform(pel.translation + off, MM.make_rot_from_x(d.normal()), unreal.Vector(1, 1, 1))
        rel = MM.make_relative_transform(want, bcs)
        # Name/Knochen sind in Python schreibgeschützt -> Knochen über set_socket_parent, Lage über set_socket_local_transform,
        # Name nach dem Anhängen über rename_socket
        s = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
        s.set_socket_parent(skm, bone)
        s.set_socket_local_transform(rel)
        skm.add_socket(s, False)
        skm.rename_socket(s.get_editor_property("socket_name"), name)
        out.append((name, bone, [round(v) for v in (rel.translation.x, rel.translation.y, rel.translation.z)]))
    skm.modify()
    print(TAG, "halter_sockel", out, eal.save_loaded_asset(skm, only_if_is_dirty=False))

if PART == "halter_lage":
    # je Gegenstand mit Art 1/2: Modell aus dem Bauteil AshMesh, Lage = AshMesh-Lage (zum Hand-Sockel) gedreht, bis die lange Seite
    # (vom Griff zur Modell-Mitte) auf +X zeigt -> AC_AshHolster LageMesh/LageXF (S7even kann einzelne Einträge dort nachstellen)
    MM = unreal.MathLibrary
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    # vorhandene Einträge bleiben (S7evens Feinjustierung), nur neue Modelle werden berechnet; --neu rechnet alle neu
    cdo0 = unreal.get_default_object(unreal.load_asset(HOLSTER).generated_class())
    alt = {} if "--neu" in sys.argv else dict(zip(list(cdo0.get_editor_property("LageMesh")), list(cdo0.get_editor_property("LageXF"))))
    altr = {} if "--neu" in sys.argv else dict(zip(list(cdo0.get_editor_property("LageMesh")), list(cdo0.get_editor_property("LageXFR"))))
    xfr = []
    meshes, xfs, out = [], [], []
    for n, h in HAND.items():
        k = h["bp"].split("/")[-1] + "_C"
        if ART.get(k) not in (1, 2):
            continue
        bp = unreal.load_asset(h["bp"])
        comp = None
        for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
            d_ = sds.k2_find_subobject_data_from_handle(hd)
            o = sdl.get_associated_object(d_)
            if o and o.get_name().replace("_GEN_VARIABLE", "") == "AshMesh":
                comp = sdl.get_object_for_blueprint(d_, bp)
        sm = comp.get_editor_property("static_mesh") if comp else None
        if not sm:
            out.append((n, "kein AshMesh"))
            continue
        t = comp.get_relative_transform()
        box = sm.get_bounding_box()
        ext = box.max - box.min
        ax = max(range(3), key=lambda i: [ext.x, ext.y, ext.z][i])
        e = [unreal.Vector(1, 0, 0), unreal.Vector(0, 1, 0), unreal.Vector(0, 0, 1)][ax]
        mitte = MM.transform_location(t, (box.min + box.max) * 0.5)
        achse = MM.transform_direction(t, e).normal()
        if mitte.dot(achse) < 0:
            achse = achse * -1.0
        lage = MM.compose_transforms(t, MM.invert_transform(unreal.Transform(unreal.Vector(0, 0, 0), MM.make_rot_from_x(achse), unreal.Vector(1, 1, 1))))
        # S7even 13.10.: Werkzeuge mit dem Stiel nach oben (Griff an der Hüfte, Kopf unten) -> Kopf-oben-Regel aus
        if KOPF_OBEN and any(w in n for w in ("Hatchet", "Pickaxe", "Hammer", "Mallet")) and ART.get(k) == 1:
            # Werkzeug in der Gürtelschlaufe (13.10.): Kopf oben am Sockel, Stiel hängt nach unten -> lange Seite gegen den Pfeil (−X),
            # dann um die Länge Griff→Kopf entlang +X schieben, damit der Kopf am Sockel sitzt
            ecken = [MM.transform_location(t, unreal.Vector(x, y, z)) for x in (box.min.x, box.max.x) for y in (box.min.y, box.max.y) for z in (box.min.z, box.max.z)]
            laenge = max(e_.dot(achse) for e_ in ecken)
            dreh = MM.invert_transform(unreal.Transform(unreal.Vector(0, 0, 0), MM.make_rot_from_x(achse * -1.0), unreal.Vector(1, 1, 1)))
            lage = MM.compose_transforms(MM.compose_transforms(t, dreh), unreal.Transform(unreal.Vector(laenge * 0.85, 0, 0), unreal.Rotator(), unreal.Vector(1, 1, 1)))
        if sm in meshes:
            continue
        meshes.append(sm)
        xfs.append(alt.get(sm, lage))
        xfr.append(altr.get(sm, alt.get(sm, lage)))
        out.append((n, sm.get_name(), round(ext.x), round(ext.y), round(ext.z)))
    bp = unreal.load_asset(HOLSTER)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("LageMesh", meshes)
    cdo.set_editor_property("LageXF", xfs)
    cdo.set_editor_property("LageXFR", xfr)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "halter_lage", len(meshes), eal.save_loaded_asset(bp, only_if_is_dirty=False), out)

# Vorschau zum Einstellen (S7even 13.10.: „ich sehe nicht, wie es mit dem Gegenstand aussieht“): echte Waffen-Modelle als Bauteile
# „Vorschau_<Name>“ im BP_AshPlayerCharacter (Viewport), Lage = LageXF; S7even setzt im Details-Feld „Parent Socket“ den Sockel und
# schiebt sie zurecht; halter_vorschau_holen schreibt ihre Lage zurück nach LageXF und löscht die Bauteile wieder.
VORSCHAU = {"Sword_L": "AshHalter_HuefteL", "Sword_R": "AshHalter_HuefteR", "StoneHatchet_L": "AshHalter_HuefteL", "StoneHatchet_R": "AshHalter_HuefteR",
            "WoodenSpear_Ruecken": "AshHalter_Ruecken", "Bow_Ruecken": "AshHalter_Ruecken"}   # Endung = Platz (_R -> LageXFR)
PLAYER = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"


def bp_comps(bp):
    sds_ = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    out = {}
    for hd in sds_.k2_gather_subobject_data_for_blueprint(bp):
        d_ = sds_.k2_find_subobject_data_from_handle(hd)
        o = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(d_)
        if o is not None:
            out.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), (hd, d_))
    return out


def ash_mesh(name):
    bp = unreal.load_asset(HAND[name]["bp"])
    c = bp_comps(bp).get("AshMesh")
    return unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(c[1], bp).get_editor_property("static_mesh") if c else None


if PART == "halter_vorschau":
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    bp = unreal.load_asset(PLAYER)
    cdo = unreal.get_default_object(unreal.load_asset(HOLSTER).generated_class())
    lage = dict(zip(list(cdo.get_editor_property("LageMesh")), list(cdo.get_editor_property("LageXF"))))
    lager = dict(zip(list(cdo.get_editor_property("LageMesh")), list(cdo.get_editor_property("LageXFR"))))
    # alte Vorschau ohne Seiten-Endung (13.10. vormittags) behalten: umbenennen auf die Seite, an der S7even sie zuletzt eingestellt hat
    umbenannt = []
    for alt_n, neu_n in (("Vorschau_Sword", "Vorschau_Sword_R"), ("Vorschau_StoneHatchet", "Vorschau_StoneHatchet_R"),
                         ("Vorschau_WoodenSpear", "Vorschau_WoodenSpear_Ruecken"), ("Vorschau_Bow", "Vorschau_Bow_Ruecken")):
        c0 = bp_comps(bp)
        if alt_n in c0 and neu_n not in c0:
            sds.rename_subobject(c0[alt_n][0], unreal.Text(neu_n))
            umbenannt.append(neu_n)
    out = []
    for name, sock in VORSCHAU.items():
        comps = bp_comps(bp)
        cn = f"Vorschau_{name}"
        if cn in comps:
            out.append((cn, "schon da"))
            continue
        sm = ash_mesh(name.rsplit("_", 1)[0])
        params = unreal.AddNewSubobjectParams(parent_handle=comps["CharacterMesh0"][0], new_class=unreal.StaticMeshComponent, blueprint_context=bp)
        h, fail = sds.add_new_subobject(params)
        sds.rename_subobject(h, unreal.Text(cn))
        t = sdl.get_object_for_blueprint(sds.k2_find_subobject_data_from_handle(h), bp)
        t.set_editor_property("static_mesh", sm)
        xf = (lager if name.endswith("_R") else lage).get(sm, unreal.Transform())
        t.set_editor_property("relative_location", xf.translation)
        t.set_editor_property("relative_rotation", xf.rotation.rotator())
        t.set_editor_property("relative_scale3d", xf.scale3d)
        t.set_editor_property("hidden_in_game", True)   # nur im Editor-Viewport sichtbar
        t.set_collision_profile_name("NoCollision")
        out.append((cn, sm.get_name() if sm else None, sock))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "halter_vorschau", "umbenannt", umbenannt, out, eal.save_loaded_asset(bp, only_if_is_dirty=False))

if PART == "halter_vorschau_holen":
    # Lage der Vorschau-Bauteile (relativ zu ihrem Sockel) -> LageXF des Modells; danach Bauteile löschen (--behalten: stehen lassen)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    bp = unreal.load_asset(PLAYER)
    hb = unreal.load_asset(HOLSTER)
    cdo = unreal.get_default_object(hb.generated_class())
    meshes, xfs, xfr = list(cdo.get_editor_property("LageMesh")), list(cdo.get_editor_property("LageXF")), list(cdo.get_editor_property("LageXFR"))
    xfr += xfs[len(xfr):]
    out, weg = [], []
    for cn, (h, d_) in bp_comps(bp).items():
        if not cn.startswith("Vorschau_"):
            continue
        t = sdl.get_object_for_blueprint(d_, bp)
        sm = t.get_editor_property("static_mesh")
        sock = "rechts" if cn.endswith("_R") else ("Rücken" if cn.endswith("_Ruecken") else "links")
        xf = t.get_relative_transform()
        ziel = xfr if cn.endswith("_R") else xfs
        if sm not in meshes:
            meshes.append(sm)
            xfs.append(xf)
            xfr.append(xf)
        ziel[meshes.index(sm)] = xf
        out.append((cn, sm.get_name() if sm else None, sock, [round(v, 1) for v in (xf.translation.x, xf.translation.y, xf.translation.z)]))
        weg.append(h)
    cdo.set_editor_property("LageMesh", meshes)
    cdo.set_editor_property("LageXF", xfs)
    cdo.set_editor_property("LageXFR", xfr)
    unreal.BlueprintEditorLibrary.compile_blueprint(hb)
    hb.modify()
    saved = eal.save_loaded_asset(hb, only_if_is_dirty=False)
    if "--behalten" not in sys.argv:
        for h in weg:
            sds.delete_subobject(bp_comps(bp)["CharacterMesh0"][0], h, bp)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        bp.modify()
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "halter_vorschau_holen", saved, out)

# Ein Sockel je Waffe und Platz (S7even 13.10.: „pro Gegenstand einen Sockel – fürs einzelne Anpassen besser“):
# AshHalter_L_<Name> / AshHalter_R_<Name> (pelvis) bzw. AshHalter_Ruecken_<Name> (spine_03); das Modell hängt OHNE Versatz daran ->
# im Skelett-Editor zeigt „Add Preview Asset“ genau die Lage im Spiel. Start-Lage = Platz-Sockel × bisherige Lage (bzw. die im
# Vorschau-Bauteil eingestellte). Vorhandene Sockel bleiben (S7evens Einstellung); --neu setzt sie zurück. Danach Vorschau-Bauteile weg.
if PART == "halter_item_sockel":
    MM = unreal.MathLibrary
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    skm = unreal.load_asset(BODY)
    hb = unreal.load_asset(HOLSTER)
    cdo = unreal.get_default_object(hb.generated_class())
    meshes, xfs, xfr = list(cdo.get_editor_property("LageMesh")), list(cdo.get_editor_property("LageXF")), list(cdo.get_editor_property("LageXFR"))
    xfr += xfs[len(xfr):]
    player = unreal.load_asset(PLAYER)
    vors = {}
    for cn, (h, d_) in bp_comps(player).items():
        if cn.startswith("Vorschau_"):
            vors[cn[len("Vorschau_"):]] = (h, sdl.get_object_for_blueprint(d_, player).get_relative_transform())
    neu = "--neu" in sys.argv
    # 18.10.: vorhandene Namen behalten – Bögen (Art 4) laufen hier nicht durch und hängen an AshHalter_Ruecken_Bow_<Hunter|Wood|Long|Legend> (bogen_griff.py je_bogen)
    namen = (list(cdo.get_editor_property("LageName")) + [""] * len(meshes))[:len(meshes)]
    out = []
    for n, h in HAND.items():
        art = ART.get(h["bp"].split("/")[-1] + "_C")
        if art not in (1, 2):
            continue
        sm = ash_mesh(n)
        if sm not in meshes:
            continue
        i = meshes.index(sm)
        namen[i] = n
        for seite, platz, basis in ((("L", "HuefteL", xfs[i]), ("R", "HuefteR", xfr[i])) if art == 1 else (("Ruecken", "Ruecken", xfs[i]),)):
            sn = f"AshHalter_{seite}_{n}"
            if skm.find_socket(sn):
                if not neu:
                    continue
                skm.remove_socket(sn)
            slot = skm.find_socket(f"AshHalter_{platz}")
            v = vors.get(f"{n}_{seite}") or (vors.get(n) if seite in ("R", "Ruecken") else None)
            rel = v[1] if v else basis
            local = MM.compose_transforms(rel, slot.get_socket_local_transform())
            s = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
            s.set_socket_parent(skm, str(slot.get_editor_property("bone_name")))
            s.set_socket_local_transform(local)
            skm.add_socket(s, False)
            skm.rename_socket(s.get_editor_property("socket_name"), sn)
            out.append(sn + (" (Vorschau)" if v else ""))
    skm.modify()
    ok_mesh = eal.save_loaded_asset(skm, only_if_is_dirty=False)
    cdo.set_editor_property("LageName", namen)
    unreal.BlueprintEditorLibrary.compile_blueprint(hb)
    hb.modify()
    ok_h = eal.save_loaded_asset(hb, only_if_is_dirty=False)
    if "--vorschau_behalten" not in sys.argv:
        for k, (h, _x) in vors.items():
            sds.delete_subobject(bp_comps(player)["CharacterMesh0"][0], h, player)
        unreal.BlueprintEditorLibrary.compile_blueprint(player)
        player.modify()
        eal.save_loaded_asset(player, only_if_is_dirty=False)
    print(TAG, "halter_item_sockel", len(out), ok_mesh, ok_h, "Vorschau weg" if vors else "", out[:60])

if PART == "halter_kamera_setzen":
    # Szenen-Kamera für Nahaufnahmen der Halterungen (check_gasp_bewegung.py halter_nah_bew) in die geladene Karte stellen – NICHT speichern
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    have = [a for a in eas.get_all_level_actors() if a.get_actor_label() == "_Halter_Kamera"]
    if not have:
        cap = eas.spawn_actor_from_class(unreal.SceneCapture2D, unreal.Vector(0, 0, 200), unreal.Rotator())
        cap.set_actor_label("_Halter_Kamera")
        cc = cap.capture_component2d
        cc.set_editor_property("capture_every_frame", False)
        cc.set_editor_property("capture_on_movement", False)
        cc.set_editor_property("capture_source", unreal.SceneCaptureSource.SCS_FINAL_COLOR_LDR)
    # feste Belichtung (die Szenen-Kamera hat keine Augen-Anpassung -> Bilder waren schwarz); Stellknopf ASH_HALTER_BELICHTUNG
    import os
    for cap in [a for a in eas.get_all_level_actors() if a.get_actor_label() == "_Halter_Kamera"]:
        cc = cap.capture_component2d
        pp = cc.get_editor_property("post_process_settings")
        pp.set_editor_property("override_auto_exposure_method", True)
        pp.set_editor_property("auto_exposure_method", unreal.AutoExposureMethod.AEM_MANUAL)
        pp.set_editor_property("override_auto_exposure_bias", True)
        pp.set_editor_property("auto_exposure_bias", float(os.environ.get("ASH_HALTER_BELICHTUNG", "11.0")))
        cc.set_editor_property("post_process_settings", pp)
    if not [a for a in eas.get_all_level_actors() if a.get_actor_label() == "_Halter_Cam"]:
        c2 = eas.spawn_actor_from_class(unreal.CameraActor, unreal.Vector(0, 0, 200), unreal.Rotator())
        c2.set_actor_label("_Halter_Cam")
        c2.camera_component.set_editor_property("field_of_view", 60.0)
    print(TAG, "halter_kamera_setzen", "schon da" if have else "neu")


# ---------- Bogen (Plan docs/superpowers/plans/2026-10-13-bogen-animationen.md) ----------
BOW = "/Game/Vendor/Bow_MocapAnimPack"
BOGEN = MH + "/Bogen"
_R8 = ("F", "B", "45L", "45R", "90L", "90R", "135L", "135R")
_AIM = ("CC", "45U", "90U", "45D", "90D", "45L", "90L", "45R", "90R", "90L45U", "90L90U", "90L45D", "90L90D", "90R45U", "90R90U", "90R45D", "90R90D")
BOGEN_ANIMS = []
for _h in ("St", "Cr"):
    _s = f"Animations/Bow_{_h}/Bow_{_h}_"
    BOGEN_ANIMS += [f"{_s}IdleSet/Bow_{_h}_Idle01"] + [f"{_s}LocomotionSet/Bow_{_h}_{g}_{r}" for g in ("Walk", "Run") for r in _R8]
    BOGEN_ANIMS += [f"Animations/Bow_AimOffsets/{_h}/Bow_{_h}_Aim_{a}" for a in _AIM]
    BOGEN_ANIMS += [f"Animations/Bow_Shooting/Bow_{_h}_Shoot_{k}" for k in ("Light", "Hard")]
    BOGEN_ANIMS += [f"Animations/Bow_TakeHide/Bow_{_h}_{k}" for k in ("TakeUp", "TakeDown", "HideUp", "HideDown")]
BOGEN_ANIMS += ["Animations/Bow_Patrol/Act/Bow_Patrol_Act_Idle01", "Animations/Bow_St/Bow_Sprint"]
if PART == "bogen_umrechner":
    # IK-Rig des Bogen-Skeletts automatisch (UE4-Knotennamen), Ziel Epics IK_MH_IKRig, Wurzel-Regel wie "umrechner"
    at = unreal.AssetToolsHelpers.get_asset_tools()
    SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
    bmesh = unreal.load_asset(BOW + "/Demo/Model/Mesh/Bow_Mannequin_A")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    ik_mh = unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/IK_MH_IKRig")
    ik = unreal.load_asset(B + "/IK_AshBogen") or at.create_asset("IK_AshBogen", B, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    ic = unreal.IKRigController.get_controller(ik)
    ic.set_skeletal_mesh(bmesh)
    if not ic.get_retarget_chains():
        ic.apply_auto_generated_retarget_definition()
    ic.set_retarget_root("pelvis")
    rtg = unreal.load_asset(B + "/RTG_AshBogen_To_MH") or at.create_asset("RTG_AshBogen_To_MH", B, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(SRC, ik)
    rc.set_ik_rig(TGT, ik_mh)
    rc.set_preview_mesh(SRC, bmesh)
    rc.set_preview_mesh(TGT, mh_mesh)
    if rc.get_num_retarget_ops() == 0:
        rc.add_default_ops()
    rc.assign_ik_rig_to_all_ops(SRC, ik)
    rc.assign_ik_rig_to_all_ops(TGT, ik_mh)
    root_op = rc.get_op_controller(rc.get_index_of_op_by_name("Root Motion"))
    root_op.set_source_root_bone("root")
    root_op.set_target_root_bone("root")
    root_op.set_target_pelvis_bone("pelvis")
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    tc = unreal.IKRigController.get_controller(ik_mh)
    for c in tc.get_retarget_chains():
        cn = str(c.get_editor_property("chain_name"))
        # Bogen-Skelett (UE4) hat keine Mittelhand-Ketten: die Fuzzy-Zuordnung legte die Finger-Kette zusätzlich auf die MetaHuman-
        # Mittelhand -> Finger doppelt gekrümmt („gebrochen“, S7even 13.10.). Mittelhand bleibt in der Grundhaltung.
        if cn == "Root" or "Metacarpal" in cn:
            rc.set_source_chain("None", cn)
    print(TAG, "Bogen-Ketten", [str(c.get_editor_property("chain_name")) for c in ic.get_retarget_chains()])
    print(TAG, "Bogen-Zuordnung", [f"{c.get_editor_property('chain_name')}<-{rc.get_source_chain(c.get_editor_property('chain_name'))}" for c in tc.get_retarget_chains()])
    ik.modify()
    rtg.modify()
    eal.save_loaded_asset(ik, only_if_is_dirty=False)
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    print(TAG, "bogen_umrechner OK")
if PART == "bogen_umrechnen":
    bmesh = unreal.load_asset(BOW + "/Demo/Model/Mesh/Bow_Mannequin_A")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    data = []
    for p in BOGEN_ANIMS:
        hit = reg.get_assets_by_package_name(f"{BOW}/{p}")
        if not hit:
            fail(f"Paket-Animation {p} fehlt")
        data.append(hit[0])
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, bmesh, mh_mesh, unreal.load_asset(B + "/RTG_AshBogen_To_MH"), "", "", "", "_MH", BOGEN, False, False, True)
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    print(TAG, "bogen_umrechnen", len(res), "von", len(BOGEN_ANIMS))
def wurzel_weg(seq):
    # Weg des Wurzelknochens über die ganze Animation (cm); Bogen-Lauf-Animationen sind nicht in place
    AL = unreal.AnimationLibrary
    a = AL.get_bone_pose_for_time(seq, "root", 0.0, False).translation
    b = AL.get_bone_pose_for_time(seq, "root", seq.get_play_length(), False).translation
    return (b - a).length()


if PART == "bogen_pruefen":
    fehlt = [p.split("/")[-1] for p in BOGEN_ANIMS if not eal.does_asset_exist(f"{BOGEN}/{p.split('/')[-1]}_MH")]
    if fehlt:
        fail(f"FEHLT {len(fehlt)}: {fehlt[:6]}")
    # S7even 13.10. (Video): Lauf-Animationen des Pakets wandern mit dem Wurzelknochen (nicht in place) -> ohne Root Lock lief das Modell
    # aus der Kapsel und sprang zurück. Alle Animationen mit Wurzelweg brauchen force_root_lock.
    los = [p.split("/")[-1] for p in BOGEN_ANIMS if not unreal.load_asset(f"{BOGEN}/{p.split('/')[-1]}_MH").get_editor_property("force_root_lock")
           and wurzel_weg(unreal.load_asset(f"{BOGEN}/{p.split('/')[-1]}_MH")) > 5.0]
    if los:
        fail(f"Wurzel wandert ohne Root Lock: {len(los)} {los[:5]}")
    jess = unreal.load_asset("/Game/Ash/Characters/Animations/Retargeted/A_Jess_Idle_MH")
    (pj, _bj), (pn, bn) = measure(jess), measure(unreal.load_asset(f"{BOGEN}/A_Ash_BowMocap_Idle"))
    print(TAG, f"Bogen-Stand: Becken Jess {pj:.1f} / Bogen {pn:.1f} cm, Fußballen {bn:.1f} cm")
    if abs(pn - pj) > 12.0 or bn < -2.0 or bn > 6.0:   # Bogen-Stand ist leicht gebeugt -> 12 cm Spiel
        fail("Umrechnung: Becken oder Fuß falsch")
    print(TAG, "bogen_pruefen OK", len(BOGEN_ANIMS))
_RICHTUNG = {"F": 0.0, "45R": 45.0, "90R": 90.0, "135R": 135.0, "B": 180.0, "45L": -45.0, "90L": -90.0, "135L": -135.0}
_AIMPOS = {"CC": (0, 0), "45U": (0, 45), "90U": (0, 90), "45D": (0, -45), "90D": (0, -90), "45L": (-45, 0), "90L": (-90, 0), "45R": (45, 0), "90R": (90, 0),
           "90L45U": (-90, 45), "90L90U": (-90, 90), "90L45D": (-90, -45), "90L90D": (-90, -90),
           "90R45U": (90, 45), "90R90U": (90, 90), "90R45D": (90, -45), "90R90D": (90, -90)}


def fuss_tempo(seq):
    # Bodentempo einer Animation ohne Wurzelbewegung: Standfuß (tieferer Fußballen) gleitet im Komponenten-Raum rückwärts -> Median seiner
    # waagerechten Geschwindigkeit (cm/s)
    L, n = seq.get_play_length(), 60
    v = []
    for i in range(n):
        t0, t1 = L * i / n, L * (i + 1) / n
        f = min(("ball_l", "ball_r"), key=lambda b: component_z(seq, b, t0))
        a, b = cs_xf(seq, f, t0).translation, cs_xf(seq, f, t1).translation
        v.append(((b.x - a.x) ** 2 + (b.y - a.y) ** 2) ** 0.5 / (t1 - t0))
    v.sort()
    return v[len(v) // 2]


if PART == "bogen_misch":
    # BS_Ash_BowMocap_Stand/Cr: Kopie von BS_Ash_Base_Crouch_BH (Achsen Richtung/Tempo, Raster), Proben neu: Stehen bei -180/-90/0/90/180, Gehen/Laufen je
    # 8 Richtungen (B auch bei -180). AO_Ash_BowMocap_Stand/Cr: Aim Offset (Gier/Neigung ±90) aus den 17 Ziel-Posen, additiv (Mesh Space) zu Aim_CC.
    # Danach jeden Mischraum einmal im Editor öffnen und speichern (Blend-Space-Python-Falle).
    at = unreal.AssetToolsHelpers.get_asset_tools()
    out = []
    for h in ("St", "Cr"):
        a = lambda n: unreal.load_asset(f"{BOGEN}/Bow_{h}_{n}_MH")
        tempo = {g: round(sum(fuss_tempo(a(f"{g}_{r}")) for r in ("F", "B", "90L", "90R")) / 4.0) for g in ("Walk", "Run")}
        ziel = f"{B}/BS_AshBogen_{h}"
        if eal.does_asset_exist(ziel):
            eal.delete_asset(ziel)
        eal.duplicate_asset(f"{B}/BS_Ash_Base_Crouch_BH", ziel)
        bs = unreal.load_asset(ziel)
        smp = []
        def probe(anim, x, y):
            s_ = unreal.BlendSample()
            s_.set_editor_property("animation", anim)
            s_.set_editor_property("sample_value", unreal.Vector(x, y, 0))
            s_.set_editor_property("rate_scale", 1.0)
            smp.append(s_)
        for x in (-180.0, -90.0, 0.0, 90.0, 180.0):
            probe(a("Idle01"), x, 0.0)
        for g in ("Walk", "Run"):
            for r, x in _RICHTUNG.items():
                probe(a(f"{g}_{r}"), x, tempo[g])
            probe(a(f"{g}_B"), -180.0, tempo[g])
        bs.modify()
        bs.set_editor_property("sample_data", smp)
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
        # Aim Offset
        cc = a("Aim_CC")
        for k in _AIMPOS:
            s = a(f"Aim_{k}")
            s.set_editor_property("additive_anim_type", unreal.AdditiveAnimationType.AAT_ROTATION_OFFSET_MESH_SPACE)
            s.set_editor_property("ref_pose_type", unreal.AdditiveBasePoseType.ABPT_ANIM_FRAME)
            s.set_editor_property("ref_pose_seq", cc)
            s.set_editor_property("ref_frame_index", 0)
            eal.save_loaded_asset(s, only_if_is_dirty=False)
        ao_p = f"{B}/AO_AshBogen_{h}"
        if eal.does_asset_exist(ao_p):
            eal.delete_asset(ao_p)
        fac = unreal.AimOffsetBlendSpaceFactoryNew()
        fac.set_editor_property("target_skeleton", cc.get_editor_property("skeleton"))
        ao = at.create_asset(f"AO_AshBogen_{h}", B, unreal.AimOffsetBlendSpace, fac)
        par = list(ao.get_editor_property("blend_parameters"))
        for i, nm in ((0, "Yaw"), (1, "Pitch")):
            par[i].set_editor_property("display_name", nm)
            par[i].set_editor_property("min", -90.0)
            par[i].set_editor_property("max", 90.0)
            par[i].set_editor_property("grid_num", 4)
        ao.set_editor_property("blend_parameters", par)
        smp = []
        for k, (x, y) in _AIMPOS.items():
            probe(a(f"Aim_{k}"), float(x), float(y))
        ao.modify()
        ao.set_editor_property("sample_data", smp)
        eal.save_loaded_asset(ao, only_if_is_dirty=False)
        out.append((h, tempo, len(bs.get_editor_property("sample_data")), len(ao.get_editor_property("sample_data"))))
    print(TAG, "bogen_misch", out)
if PART == "bogen_misch_pruefen":
    for h in ("St", "Cr"):
        for n, want in ((f"BS_AshBogen_{h}", 23), (f"AO_AshBogen_{h}", 17)):
            x = unreal.load_asset(f"{B}/{n}")
            if not x or len(x.get_editor_property("sample_data")) != want:
                fail(f"FEHLT/falsch {n}: {len(x.get_editor_property('sample_data')) if x else 'fehlt'} statt {want} Proben")
    print(TAG, "bogen_misch_pruefen OK")
if PART == "bogen_tempo_probe":   # Gegenprobe der Fuß-Messung an einer Animation mit bekanntem Tempo (Paket-Ducken vorwärts, Probe 326)
    print(TAG, "Gegenprobe Crouch_F", round(fuss_tempo(unreal.load_asset(f"{MH}/AS_BH_Crouch_F_Seq_MH"))), "Jog_F",
          round(fuss_tempo(unreal.load_asset(f"{MH}/AS_BH_Jog_F_Seq_MH"))) if eal.does_asset_exist(f"{MH}/AS_BH_Jog_F_Seq_MH") else "-")
    for h in ("St", "Cr"):   # oberhalb der Lauf-Probe schneller abspielen statt rutschen
        bs = unreal.load_asset(f"{B}/BS_AshBogen_{h}")
        bs.set_editor_property("axis_to_scale_animation", unreal.BlendSpaceAxis.BSA_Y)
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
if PART == "bogen_abp_namen":   # nach bewegung_abp.mjs bogen_abp + bogen_knoten: Oberkörper-Filter + Überblendzeit 0,2 s der Bogen-Knoten (Namen als Argumente)
    import re as _re
    abp = unreal.load_asset(FIGUR)
    n_lbb, n_bool = 0, 0
    for n in anim_nodes(abp, unreal.AnimGraphNode_LayeredBoneBlend):
        if n.get_name() not in sys.argv[2:]:
            continue
        node = n.get_editor_property("node")
        txt = _re.sub(r"LayerSetup=\(.*?\)(?=,BlendWeights)", 'LayerSetup=((BranchFilters=((BoneName="spine_01",BlendDepth=0))))', node.export_text()).replace("bMeshSpaceRotationBlend=False", "bMeshSpaceRotationBlend=True")
        node.import_text(txt)
        n.set_editor_property("node", node)
        n_lbb += 1
    for n in anim_nodes(abp, unreal.AnimGraphNode_BlendListByBool):
        if n.get_name() not in sys.argv[2:]:
            continue
        node = n.get_editor_property("node")
        node.set_editor_property("blend_time", [0.2, 0.2])
        n.set_editor_property("node", node)
        n_bool += 1
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "bogen_abp_namen", n_lbb, "Schicht-Filter,", n_bool, "Weichen 0,2 s")


def oeffnen_zeit(seq):
    # Loslass-Moment im Schuss: Abstand der Hände wächst am schnellsten (Sehne schnellt vor, die Zughand geht nach hinten)
    L = seq.get_play_length()
    n = max(int(L * 60), 8)
    d = [(cs_xf(seq, "hand_r", L * i / n).translation - cs_xf(seq, "hand_l", L * i / n).translation).length() for i in range(n + 1)]
    i = max(range(n // 4), key=lambda k: d[k + 1] - d[k])   # nur erstes Viertel: danach spannt die Figur neu (Hände gehen wieder auseinander)
    return L * (i + 0.5) / n


if PART == "bogen_schuss":
    # Task 6: Charge_Start_Bow -> A_Ash_BowMocap_Draw_ESRPG (Kopie von A_Ash_BowMocap_Idle: gespannt halten, Marken absolut wie Jess, Lade-Prüfung bis
    # zum Ende), Charge_Release_Bow -> A_Ash_BowMocap_Shoot_ESRPG (Schuss + SetChargedState am Loslass-Moment, Rest anteilig), Kanal UpperBody.
    # ponytail: nur der leichte Schuss und nur stehend; stark (Hard) und geduckt (Cr) brauchen eine ESRPG-Zeilenwahl nach Ladezeit
    AL = unreal.AnimationLibrary
    import csv as _csv, io as _io
    spann = f"{BOGEN}/A_Ash_BowMocap_Draw_ESRPG"
    if "--neu" in sys.argv:   # nach neuem Umrechnen: Spann-Kopie an Ort und Stelle aus der Paket-Idle01 neu umrechnen (Löschen hängte den Editor 13.10.)
        src = unreal.AssetRegistryHelpers.get_asset_registry().get_assets_by_package_name(f"{BOW}/Animations/Bow_St/Bow_St_IdleSet/Bow_St_Idle01")
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(src, unreal.load_asset(BOW + "/Demo/Model/Mesh/Bow_Mannequin_A"),
            unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"), unreal.load_asset(B + "/RTG_AshBogen_To_MH"), "Idle01", "Spannen", "", "_MH", BOGEN, False, False, True)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
        print(TAG, "Spann-Kopie neu umgerechnet", [str(r.package_name) for r in res])
    if not eal.does_asset_exist(spann):
        eal.duplicate_asset(f"{BOGEN}/A_Ash_BowMocap_Idle", spann)
    schuss = f"{BOGEN}/A_Ash_BowMocap_Shoot_ESRPG"
    R = "/Game/Ash/Characters/Animations/Retargeted/"
    out = []
    for quelle, ziel, art in ((R + "A_Jess_Combat_Bow_Shoot_Start_MH", spann, "start"), (R + "A_Jess_Combat_Bow_Shoot_MH", schuss, "schuss")):
        o, n = unreal.load_asset(quelle), unreal.load_asset(ziel)
        def ev_obj(e):
            return e.get_editor_property("notify") or e.get_editor_property("notify_state_class")
        if "AshBogen" in [str(t) for t in AL.get_animation_notify_track_names(n)]:
            AL.remove_animation_notify_events_by_track(n, "AshBogen")
        else:
            AL.add_animation_notify_track(n, "AshBogen")
        before = {ev_obj(e).get_path_name() for e in AL.get_animation_notify_events(n) if ev_obj(e)}
        AL.copy_anim_notifies_from_sequence(o, n, False)
        fresh = [e for e in AL.get_animation_notify_events(n) if ev_obj(e) and ev_obj(e).get_path_name() not in before]
        items = [(ev_obj(e), AL.get_anim_notify_event_trigger_time(e), AL.get_anim_notify_event_duration(e), str(e.get_editor_property("notify_name")),
                  e.get_editor_property("notify_state_class") is not None) for e in fresh]
        for name in {it[3] for it in items}:
            AL.remove_animation_notify_events_by_name(n, name)
        Lo, Ln = o.get_play_length(), n.get_play_length()
        los_alt = next((t for obj, t, d, nm, s_ in items if "Shoot" in obj.get_class().get_name()), 0.1)
        los_neu = oeffnen_zeit(n) if art == "schuss" else None
        kopiert = []
        for obj, t, d, nm, is_state in items:
            cname = obj.get_class().get_name()
            if art == "start":   # gespannt halten: Zeiten absolut, Lade-Prüfung und Zustände bis zum Ende der langen Halte-Animation
                t2 = t
                d2 = (Ln - t2) if ("CheckChargeReleasing" in cname or "InteractionState" in cname) else d
            else:                # Schuss: Loslassen auf den gemessenen Moment, der Rest anteilig
                t2 = los_neu + (t - los_alt) if t >= los_alt - 1e-3 else t * (los_neu / max(los_alt, 1e-3))
                d2 = d * (Ln / Lo)
            t2 = max(0.0, min(t2, Ln - 0.01))
            if is_state:
                AL.add_animation_notify_state_event_object(n, t2, min(max(d2, 0.01), Ln - t2), obj, "AshBogen")
            else:
                AL.add_animation_notify_event_object(n, t2, obj, "AshBogen")
            kopiert.append((cname.replace("BP_Notify", "").replace("_C", ""), round(t2, 2)))
        n.modify()
        eal.save_loaded_asset(n, only_if_is_dirty=False)
        out.append((n.get_name(), round(Ln, 2), round(los_neu, 2) if los_neu else None, kopiert))
    dt, rows = dt_rows()
    neu = {"Charge_Start_Bow": (spann, 0.25), "Charge_Release_Bow": (schuss, 0.05)}
    for r in rows[1:]:
        if r[0] in neu:
            pfad, bin_ = neu[r[0]]
            nm = pfad.split("/")[-1]
            r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{pfad}.{nm}'\"", r[2])
            r[2] = re.sub(r"SlotName=\"[^\"]*\"", 'SlotName="UpperBody"', r[2])
            r[2] = re.sub(r"BlendInTime=[\d.]+", f"BlendInTime={bin_:.6f}", r[2])
    buf = _io.StringIO()
    _csv.writer(buf, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, buf.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    for x in out:
        print(TAG, "bogen_schuss", x)
    print(TAG, "bogen_schuss Zeilen", [r[0] + ":" + (row_anim(r[2]) or "").split("/")[-1] for r in rows[1:] if r[0] in neu])
if PART == "bogen_additiv":   # nach neuem Umrechnen: Ziel-Posen wieder additiv (Mesh Space) zu Aim_CC, ohne die Mischräume neu anzulegen
    n = 0
    for h in ("St", "Cr"):
        cc = unreal.load_asset(f"{BOGEN}/Bow_{h}_Aim_CC_MH")
        for k in _AIMPOS:
            s = unreal.load_asset(f"{BOGEN}/Bow_{h}_Aim_{k}_MH")
            s.set_editor_property("additive_anim_type", unreal.AdditiveAnimationType.AAT_ROTATION_OFFSET_MESH_SPACE)
            s.set_editor_property("ref_pose_type", unreal.AdditiveBasePoseType.ABPT_ANIM_FRAME)
            s.set_editor_property("ref_pose_seq", cc)
            s.set_editor_property("ref_frame_index", 0)
            eal.save_loaded_asset(s, only_if_is_dirty=False)
            n += 1
    print(TAG, "bogen_additiv", n)


if PART == "bogen_wurzel":
    # Root Lock für alle Bogen-Animationen mit Wurzelweg; Mischraum-Proben auf das echte Tempo (Wurzelweg / Länge, Mittel aus F/B/90L/90R)
    n = 0
    for p in BOGEN_ANIMS:
        s = unreal.load_asset(f"{BOGEN}/{p.split('/')[-1]}_MH")
        if wurzel_weg(s) > 5.0 and not s.get_editor_property("force_root_lock"):
            s.set_editor_property("force_root_lock", True)
            eal.save_loaded_asset(s, only_if_is_dirty=False)
            n += 1
    out = []
    for h in ("St", "Cr"):
        tempo = {g: round(sum(wurzel_weg(unreal.load_asset(f"{BOGEN}/Bow_{h}_{g}_{r}_MH")) / unreal.load_asset(f"{BOGEN}/Bow_{h}_{g}_{r}_MH").get_play_length()
                              for r in ("F", "B", "90L", "90R")) / 4.0) for g in ("Walk", "Run")}
        bs = unreal.load_asset(f"{B}/BS_AshBogen_{h}")
        smp = list(bs.get_editor_property("sample_data"))
        for s_ in smp:
            nm = s_.get_editor_property("animation").get_name()
            v = s_.get_editor_property("sample_value")
            g = "Walk" if "_Walk_" in nm else "Run" if "_Run_" in nm else None
            if g:
                s_.set_editor_property("sample_value", unreal.Vector(v.x, float(tempo[g]), 0.0))
        bs.modify()
        bs.set_editor_property("sample_data", smp)
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
        out.append((h, tempo))
    print(TAG, "bogen_wurzel Root Lock gesetzt", n, "Tempo", out)


BOEGEN = ("Bow", "HunterBow", "LegendBow")
if PART == "bogen_ruecken":
    # „greift falsch“ (S7even 13.10.): Bogen-Rücken-Sockel so legen, dass der Bogen am Rücken genau dort hängt, wo er im Griff-Moment
    # der Ziehanimation (Bow_St_TakeUp, Griff = ZiehGriff[8]) in der linken Hand ist -> Hand greift ihn, kein Sprung beim Wechsel.
    # Ohne --setzen nur messen. Bogen in der Hand = AshMesh-Lage im Gegenstands-BP relativ zum Hand-Sockel hand_l.
    MM = unreal.MathLibrary
    skm = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    cdo = unreal.get_default_object(unreal.load_asset(HOLSTER).generated_class())
    seq = unreal.load_asset(f"{BOGEN}/A_Ash_BowMocap_Equip")
    tg = list(cdo.get_editor_property("ZiehGriff"))[8]
    hs = skm.find_socket("hand_l")
    hand_cs = cs_xf(seq, "hand_l", tg)
    if hs:   # Sockel hand_l mit eigener Lage am Knochen
        hand_cs = MM.compose_transforms(hs.get_socket_local_transform(), hand_cs)
    out = []
    for n in BOEGEN:
        bp = unreal.load_asset(HAND[n]["bp"])
        c = bp_comps(bp).get("AshMesh")
        rel = unreal.SubobjectDataBlueprintFunctionLibrary.get_object_for_blueprint(c[1], bp).get_relative_transform()
        mesh_cs = MM.compose_transforms(rel, hand_cs)
        sn = f"AshHalter_Ruecken_{n}"
        s = skm.find_socket(sn)
        if not s:
            out.append(f"{n}: Sockel fehlt")
            continue
        bone = str(s.get_editor_property("bone_name"))
        bone_cs = cs_xf(seq, bone, tg)
        jetzt = MM.compose_transforms(s.get_socket_local_transform(), bone_cs)
        d = (jetzt.translation - mesh_cs.translation).length()
        w = unreal.MathLibrary.normalized_delta_rotator(jetzt.rotation.rotator(), mesh_cs.rotation.rotator())
        out.append(f"{n}: Sockel {bone} {d:.0f} cm / {abs(w.roll):.0f},{abs(w.pitch):.0f},{abs(w.yaw):.0f}° neben der Griff-Lage (Griff {tg:.2f} s)")
        if "--setzen" in sys.argv:
            s.set_socket_local_transform(MM.make_relative_transform(mesh_cs, bone_cs))
    if "--setzen" in sys.argv:
        skm.modify()
        out.append(f"gespeichert {eal.save_loaded_asset(skm, only_if_is_dirty=False)}")
    print(TAG, "bogen_ruecken", " | ".join(out))


# ---- Grundbewegung GASP (Plan docs/superpowers/plans/2026-10-13-grundbewegung-gasp.md)
GV = "/Game/Vendor/GASP/Characters/UEFN_Mannequin"
GA = GV + "/Animations"
GMH = B + "/GASP_MH"
GRTG = "/Game/Ash/Characters/Animations/GASP/RTG_AshAuto_UEFN_To_MH"   # Standard seit 14.10. (Umrechner-Vergleich); alt: RTG_AshUEFN_To_MH
D8 = {"F": 0, "FL": -45, "FR": 45, "LL": -90, "RR": 90, "BL": -135, "BR": 135, "B": 180}
GASP_SET = {
    "Idle": ["M_Neutral_Stand_Idle_Loop"] + [f"M_Neutral_Stand_Idle_Break_v0{i}" for i in range(1, 7)],
    "Walk": [f"M_Neutral_Walk_Loop_{d}" for d in D8], "Run": [f"M_Neutral_Run_Loop_{d}" for d in D8],
    "Sprint": ["M_Neutral_Sprint_Loop_F", "M_Neutral_Sprint_Loop_FL", "M_Neutral_Sprint_Loop_FR"],
    "Crouch": ["M_Neutral_Crouch_Idle_Loop"] + [f"M_Neutral_Crouch_Loop_{d}" for d in D8],
}
GTEMPO = {"Walk": 206, "Run": 515, "Sprint": 721, "Crouch": 232}
GSCHNELL = (325, 1.4)   # schnelles Schleichen: Crouch-Schleifen bei 325 mit Rate 1,4


def gasp_neck_head(rc, tc):
    return {n: str(rc.get_source_chain(n)) for n in ("Neck", "Head")} if any(str(c.get_editor_property("chain_name")) == "Neck" for c in tc.get_retarget_chains()) else {}


if PART == "gasp_pruefen":
    bad = []
    for k, names in GASP_SET.items():
        for n in names:
            s = unreal.load_asset(f"{GMH}/{n}_MH")
            if not s:
                bad.append(f"fehlt {n}_MH")
                continue
            if "Idle" not in n and not s.get_editor_property("force_root_lock"):
                bad.append(f"kein Root Lock {n}")
    for bsn, want in (("BS_Ash_Base_Move", 26), ("BS_Ash_Base_Sneak", 23)):
        a = unreal.load_asset(f"{B}/{bsn}")
        smp = list(a.get_editor_property("sample_data")) if a else []
        if len(smp) != want or any(not x.get_editor_property("animation") for x in smp):
            bad.append(f"{bsn}: {len(smp)} Proben")
    rc = unreal.IKRetargeterController.get_controller(unreal.load_asset(GRTG))
    tc = unreal.IKRigController.get_controller(rc.get_ik_rig(unreal.RetargetSourceOrTarget.TARGET))
    for c in tc.get_retarget_chains():
        n = str(c.get_editor_property("chain_name"))
        src = str(rc.get_source_chain(n))
        # Finger-Kette doppelt auf der MH-Mittelhand = „gebrochene“ Finger (Bogen 13.10.)
        if "Metacarpal" in n and src != "None" and "Metacarpal" not in src:
            bad.append(f"Kette {n}<-{src}")
    nh = gasp_neck_head(rc, tc)
    if nh and (nh["Neck"] == nh["Head"] or nh["Head"] == "None"):
        bad.append(f"Nacken/Kopf nicht getrennt {nh}")
    if bad:
        fail("; ".join(bad))
    print(TAG, "gasp_pruefen OK")
if PART == "gasp_umrechner":
    # Standard seit Umrechner-Vergleich 14.10. (docs/reference/umrechner-vergleich.md, S7even): automatisch erzeugte IK-Rigs für Quelle und
    # MetaHuman (Auto-Ketten + Auto-Ganzkörper-IK), Ketten Fuzzy, Retarget-Pose des Ziels angeglichen; dazu unsere Regeln:
    # Wurzelbewegung root->root (Becken pelvis), Root ohne Quelle, MH-Mittelhand nur aus Mittelhand-Ketten („gebrochene“ Finger, Bogen 13.10.)
    at = unreal.AssetToolsHelpers.get_asset_tools()
    SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
    G_DIR = GRTG.rsplit("/", 1)[0]
    uefn = unreal.load_asset(GV + "/Meshes/SKM_UEFN_Mannequin")
    mh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    rigs = []
    for name, mesh in (("IK_AshAuto_UEFN", uefn), ("IK_AshAuto_MH", mh)):
        ik = unreal.load_asset(f"{G_DIR}/{name}") or at.create_asset(name, G_DIR, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
        ic = unreal.IKRigController.get_controller(ik)
        ic.set_skeletal_mesh(mesh)
        if not ic.get_retarget_chains():
            ic.apply_auto_generated_retarget_definition()
        if ic.get_num_solvers() == 0:
            ic.apply_auto_fbik()
        eal.save_loaded_asset(ik, only_if_is_dirty=False)
        rigs.append(ik)
    rtg = unreal.load_asset(GRTG) or at.create_asset(GRTG.rsplit("/", 1)[1], G_DIR, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(SRC, rigs[0])
    rc.set_ik_rig(TGT, rigs[1])
    rc.set_preview_mesh(SRC, uefn)
    rc.set_preview_mesh(TGT, mh)
    if rc.get_num_retarget_ops() == 0:
        rc.add_default_ops()
    rc.assign_ik_rig_to_all_ops(SRC, rigs[0])
    rc.assign_ik_rig_to_all_ops(TGT, rigs[1])
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    root_op = rc.get_op_controller(rc.get_index_of_op_by_name("Root Motion"))
    root_op.set_source_root_bone("root")
    root_op.set_target_root_bone("root")
    root_op.set_target_pelvis_bone("pelvis")
    tc = unreal.IKRigController.get_controller(rigs[1])
    for c in tc.get_retarget_chains():
        cn = str(c.get_editor_property("chain_name"))
        if cn == "Root" or ("Metacarpal" in cn and "Metacarpal" not in str(rc.get_source_chain(cn))):
            rc.set_source_chain("None", cn)
    if "AshAngeglichen" not in [str(x) for x in rc.get_retarget_poses(TGT)]:
        rc.create_retarget_pose("AshAngeglichen", TGT)
        rc.auto_align_all_bones(TGT)
    print(TAG, "Zuordnung", [f"{c.get_editor_property('chain_name')}<-{rc.get_source_chain(c.get_editor_property('chain_name'))}" for c in tc.get_retarget_chains()])
    rtg.modify()
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    print(TAG, "gasp_umrechner OK")
if PART == "gasp_umrechnen":
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    names = [n for v in GASP_SET.values() for n in v]
    data = []
    for n in names:
        hit = [a for a in reg.get_assets_by_path(GA, recursive=True) if str(a.asset_name) == n]
        if not hit:
            fail(f"GASP-Animation {n} fehlt")
        data.append(hit[0])
    # overwrite statt löschen (delete_asset auf referenzierte Assets hängte Ash, 13.10.)
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, unreal.load_asset(GV + "/Meshes/SKM_UEFN_Mannequin"),
        unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"), unreal.load_asset(GRTG), "", "", "", "_MH", GMH, False, False, True)
    for n in names:
        s = unreal.load_asset(f"{GMH}/{n}_MH")
        if s and "Idle" not in n:
            s.set_editor_property("force_root_lock", True)   # GASP ist nicht an Ort und Stelle
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    print(TAG, "gasp_umrechnen", len(res), "von", len(names))
if PART == "gasp_bs":
    at = unreal.AssetToolsHelpers.get_asset_tools()
    aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
    sk = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh").get_editor_property("skeleton")

    def probe(n, x, y, rate=1.0):
        s = unreal.BlendSample()
        s.set_editor_property("animation", unreal.load_asset(f"{GMH}/{n}_MH"))
        s.set_editor_property("sample_value", unreal.Vector(x, y, 0.0))
        s.set_editor_property("rate_scale", rate)
        return s

    def ring(gang, y, rate=1.0, nur=None):
        out = []
        for d, x in D8.items():
            if nur and d not in nur:
                continue
            n = f"M_Neutral_{gang}_Loop_{d}"
            out.append(probe(n, x, y, rate))
            if d == "B":
                out.append(probe(n, -180, y, rate))
        return out

    BAU = {
        "BS_Ash_Base_Move": (800.0, "M_Neutral_Stand_Idle_Loop",
                                ring("Walk", GTEMPO["Walk"]) + ring("Run", GTEMPO["Run"]) + ring("Sprint", GTEMPO["Sprint"], nur=("F", "FL", "FR"))),
        "BS_Ash_Base_Sneak": (400.0, "M_Neutral_Crouch_Idle_Loop",
                                  ring("Crouch", GTEMPO["Crouch"]) + ring("Crouch", GSCHNELL[0], GSCHNELL[1])),
    }
    for name, (hoch, idle, smp) in BAU.items():
        bs = unreal.load_asset(f"{B}/{name}")
        if not bs:
            f = unreal.BlendSpaceFactoryNew()
            f.set_editor_property("target_skeleton", sk)
            bs = at.create_asset(name, B, unreal.BlendSpace, f)
        ps = list(bs.get_editor_property("blend_parameters"))
        for i, (dn, lo, hi, g) in enumerate((("Direction", -180.0, 180.0, 8), ("Speed", 0.0, hoch, int(hoch // 50)))):
            ps[i].set_editor_property("display_name", dn)
            ps[i].set_editor_property("min", lo)
            ps[i].set_editor_property("max", hi)
            ps[i].set_editor_property("grid_num", g)
        bs.set_editor_property("blend_parameters", ps)
        bs.set_editor_property("sample_data", [probe(idle, x, 0.0) for x in (-180, -90, 0, 90, 180)] + smp)
        bs.modify()
        aes.open_editor_for_assets([bs])   # Raster-Tabelle rechnet nur der Blend-Space-Editor (Falle 12.10.)
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
        aes.close_all_editors_for_asset(bs)
        print(TAG, name, len(bs.get_editor_property("sample_data")), "Proben")
if PART == "gasp_uebergang":
    # Vorarbeit Task 7/8: Drehen auf der Stelle (stehend/geduckt), Anlaufen/Abbremsen je Richtung und Fuß, Reface-Starts -> GASP_MH.
    # Kein Root Lock: ob Montage mit Wurzelbewegung oder Zustand, entscheidet Task 7/8.
    rx = re.compile(sys.argv[2] if len(sys.argv) > 2 else r"^M_Neutral_(Stand_Turn|Crouch_Idle_Turn|Walk_Start|Walk_Stop|Run_Start|Run_Stop|Walk_Reface|Run_Reface)")   # 2. Argument = eigenes Muster
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    data = [a for a in reg.get_assets_by_path(GA, recursive=True) if rx.match(str(a.asset_name)) and str(a.asset_class_path.asset_name) == "AnimSequence"]
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, unreal.load_asset(GV + "/Meshes/SKM_UEFN_Mannequin"),
        unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"), unreal.load_asset(GRTG), "", "", "", "_MH", GMH, False, False, True)
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    print(TAG, "gasp_uebergang", len(res), "von", len(data))

if PART == "gasp_beine":
    # nach bewegung_abp.mjs gasp_beine a: Zwischenspeicher-Name AshGASPAlt, Oberkörper-Filter ab spine_01 (Modell-Raum-Drehung, wie ziehen_oben)
    import json
    import re as _re
    k = json.load(open(unreal.Paths.project_saved_dir() + "gasp_beine.json"))
    abp = unreal.load_asset(FIGUR)
    done = []
    for n in anim_nodes(abp, unreal.AnimGraphNode_SaveCachedPose):
        if n.get_name() == k["save"]:
            n.set_editor_property("cache_name", "AshGASPAlt")
            done.append("AshGASPAlt")
    for n in anim_nodes(abp, unreal.AnimGraphNode_LayeredBoneBlend):
        if n.get_name() == k["lbb"]:
            node = n.get_editor_property("node")
            txt = _re.sub(r"LayerSetup=\(.*?\)(?=,BlendWeights)", 'LayerSetup=((BranchFilters=((BoneName="spine_01",BlendDepth=0))))', node.export_text()).replace("bMeshSpaceRotationBlend=False", "bMeshSpaceRotationBlend=True")
            node.import_text(txt)
            n.set_editor_property("node", node)
            done.append("Filter spine_01")
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "gasp_beine", done)

if PART == "gasp_ducktempo":
    # Task 5: Schleichen 232 (GASP-Crouch), geduckt + Sprint 325 (dieselben Schleifen mit Rate 1,4; AshDuckSprint im Figur-BP)
    bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    cdo = unreal.get_default_object(bp.generated_class())
    for k, v in (("CrouchSpeed", float(GTEMPO["Crouch"])), ("AshDuckTempo", 0.0), ("AshDuckSprintTempo", float(GSCHNELL[0]))):
        cdo.set_editor_property(k, v)   # AshDuckTempo 0 = beim ersten Lauf aus CrouchSpeed übernehmen
    cdo.get_editor_property("character_movement").set_editor_property("max_walk_speed_crouched", float(GTEMPO["Crouch"]))
    bp.modify()
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "gasp_ducktempo", {k: cdo.get_editor_property(k) for k in ("CrouchSpeed", "AshDuckTempo", "AshDuckSprintTempo")})
if PART == "kamera_variante":
    # Task 6 (S7even 14.10.: Varianten nacheinander per Play testen statt Tasten): ESRPG DefaultCameraSettings am Figur-BP umstellen.
    # Varianten: original | a (Nachziehen: Lag 5) | b (weiter + Schulter: Länge 380, Versatz Y 50, Z 55) | c (a + b); 3. Argument = Versatz Y (cm)
    # Original (Länge 300, Versatz 0/0/45, Lag 10) wird beim ersten Lauf in Saved/kamera_original.txt gesichert.
    import os
    import re as _re
    bp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    cdo = unreal.get_default_object(bp.generated_class())
    cs = cdo.get_editor_property("DefaultCameraSettings")
    sic = unreal.Paths.project_saved_dir() + "kamera_original.txt"
    if not os.path.exists(sic):
        open(sic, "w", encoding="utf-8").write(cs.export_text())
    txt = open(sic, encoding="utf-8").read()
    v = sys.argv[2] if len(sys.argv) > 2 else "original"
    if v in ("a", "c"):
        txt = _re.sub(r"(CameraLag_[0-9A-F_]+=)[0-9.]+", r"\g<1>5.000000", txt, count=1)   # nur normale Kamera (2. Satz = Zielen)
    if v in ("b", "c"):
        txt = _re.sub(r"(CameraLength_[0-9A-F_]+=)[0-9.]+", r"\g<1>380.000000", txt, count=1)   # nur normale Kamera (2. Satz = Zielen)
        txt = _re.sub(r"(CameraOffset_[0-9A-F_]+=)\(X=[-0-9.]+,Y=[-0-9.]+,Z=[-0-9.]+\)", r"\g<1>(X=0.000000,Y=%s.000000,Z=55.000000)" % (sys.argv[3] if len(sys.argv) > 3 else "50"), txt, count=1)   # nur normale Kamera (2. Satz = Zielen)
    cs.import_text(txt)
    cdo.set_editor_property("DefaultCameraSettings", cs)
    bp.modify()
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    neu = cdo.get_editor_property("DefaultCameraSettings").export_text()
    print(TAG, "kamera_variante", v, _re.findall(r"Camera(?:Offset|Length|Lag)_[0-9A-F_]+=(\([^)]*\)|[0-9.]+)", neu))
if PART == "kamera_haltungen":
    # Wirkt im Spiel (ESRPG liest beim Start die Zeilen der Tabelle, Player_Default überschreibt DefaultCameraSettings am BP –
    # kamera_variante am BP allein war unsichtbar, S7even 14.10.). Aufruf: kamera_haltungen [Y Länge Lag Z] (Standard = abgenommen 14.10.: 30 330 8 55)
    # Task 6 Nachtrag (S7even 14.10. „ja“): Variante C auch für alle Haltungs-Zeilen in ESRPGs DT_StanceCameraSettings (Bogen, Werkzeug,
    # Fackel …); je Zeile nur die normale Kamera (1. Struktur), Ziel-Kamera bleibt. Sicherung: Tools/ash_tables/backup/DT_StanceCameraSettings_vor_kamera_c.csv
    import os
    import re as _re
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StanceCameraSettings")
    csv = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
    bak = "G:/Game/Tools/ash_tables/backup/DT_StanceCameraSettings_vor_kamera_c.csv"
    if not os.path.exists(bak):
        open(bak, "w", encoding="utf-8").write(csv)
    zeilen = open(bak, encoding="utf-8").read().split("\n")   # immer von der Sicherung (Original) aus
    yy, ll, lg, zz = (sys.argv[2:6] + ["30", "330", "8", "55"][len(sys.argv[2:6]):])
    for i in range(1, len(zeilen)):
        z = zeilen[i]
        if z.startswith("Player_FirstPerson"):   # S7even 15.10. „Ich-Sicht geht nicht mehr“: Ich-Sicht-Zeile (Länge 0 an den Augen) nie anfassen
            continue
        z = _re.sub(r"(CameraOffset(?:_[0-9A-F_]+)?=)\([^)]*\)", r"\g<1>(X=0.000000,Y=%s.000000,Z=%s.000000)" % (yy, zz), z, count=1)
        z = _re.sub(r"(CameraLength(?:_[0-9A-F_]+)?=)[0-9.]+", r"\g<1>%s.000000" % ll, z, count=1)
        z = _re.sub(r"(CameraLag(?:_[0-9A-F_]+)?=)[0-9.]+", r"\g<1>%s.000000" % lg, z, count=1)
        zeilen[i] = z
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, "\n".join(zeilen))
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    neu = unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt)
    print(TAG, "kamera_haltungen", len(zeilen) - 1, "Zeilen; Y/Länge/Lag/Z", yy, ll, lg, zz, "Ziel-Längen:",
          sorted(set(_re.findall(r"CameraLength(?:_[0-9A-F_]+)?=([0-9.]+)", neu))))
GSTOPP_BREMS = 2000.0   # Bremsverzögerung (cm/s²): Rennen 515 -> ~66 cm (14.10. erst 1326/~1 m – S7even: „beim Joggen etwas übertrieben“)
if PART == "gasp_stopp_werte":
    # Task 8a: Ab welcher Zeit spielt die Stopp-Animation (dort ist noch genau der Bremsweg der Figur übrig) und wann steht sie.
    # Ergebnis = Konstanten für bewegung_abp.mjs gasp_stopp (GSTOPP). Stopp-Animationen bekommen Root Lock (Weg kommt von der Kapsel).
    AL = unreal.AnimationLibrary
    out = {}
    for name, v in (("M_Neutral_Run_Stop_F_Lfoot_MH", GTEMPO["Run"]), ("M_Neutral_Walk_Stop_F_Lfoot_MH", GTEMPO["Walk"]),
                    ("M_Neutral_Sprint_Stop_F_Lfoot_MH", GTEMPO["Sprint"])):
        s = unreal.load_asset(f"{GMH}/{name}")
        L, n = s.get_play_length(), 120
        p = [AL.get_bone_pose_for_time(s, "root", L * i / n, False).translation for i in range(n + 1)]
        d = [0.0]
        for a, b in zip(p, p[1:]):
            d.append(d[-1] + ((b.x - a.x) ** 2 + (b.y - a.y) ** 2) ** 0.5)
        brems = v * v / (2 * GSTOPP_BREMS)
        start = next(L * i / n for i in range(n + 1) if d[-1] - d[i] <= brems)
        steht = next(L * i / n for i in range(n + 1) if d[-1] - d[i] <= 1.0)
        out[name] = (round(start, 2), round(steht + 0.3, 2), round(brems))
        if not s.get_editor_property("force_root_lock"):
            s.set_editor_property("force_root_lock", True)
            eal.save_loaded_asset(s, only_if_is_dirty=False)
    print(TAG, "gasp_stopp_werte (Start, Ende, Bremsweg cm)", out)
GSTART = ["Run_Start_F_Lfoot", "Run_Reface_Start_F_L_090", "Run_Reface_Start_F_R_090", "Run_Reface_Start_F_L_180", "Run_Reface_Start_F_R_180",
          "Walk_Start_F_Lfoot", "Walk_Reface_Start_F_L_090", "Walk_Reface_Start_F_R_090", "Walk_Reface_Start_F_L_180", "Walk_Reface_Start_F_R_180"]
if PART == "gasp_start_werte":
    # Task 8b: Ende je Start-Animation = Drehung zu 90 % geschafft (Reface) bzw. Wurzeltempo 90 % des Schleifen-Tempos (gerade);
    # Root Lock (Weg/Drehung macht die Kapsel). Ergebnis = GSTART_ENDE in bewegung_abp.mjs (Reihenfolge wie GSTART, Index 1..10)
    AL = unreal.AnimationLibrary
    ende = []
    for n in GSTART:
        s = unreal.load_asset(f"{GMH}/M_Neutral_{n}_MH")
        L, k = s.get_play_length(), 120
        rp = [AL.get_bone_pose_for_time(s, "root", L * i / k, False) for i in range(k + 1)]
        if "Reface" in n:
            ziel = 90.0 if "090" in n else 180.0
            yaw = [abs(unreal.MathLibrary.normalize_axis(r.rotation.rotator().yaw - rp[0].rotation.rotator().yaw)) for r in rp]
            yaw = [180.0 if ziel == 180.0 and y > 175 else y for y in yaw]
            t = next(L * i / k for i in range(k + 1) if yaw[i] >= 0.9 * ziel)
        else:
            v = GTEMPO["Run" if n.startswith("Run") else "Walk"]
            sp = [((b.translation - a.translation) * unreal.Vector(1, 1, 0)).length() * k / L for a, b in zip(rp, rp[1:])]
            t = next(L * i / k for i in range(k) if sp[i] >= 0.9 * v)
        ende.append(round(t, 2))
        if not s.get_editor_property("force_root_lock"):
            s.set_editor_property("force_root_lock", True)
            eal.save_loaded_asset(s, only_if_is_dirty=False)
    print(TAG, "gasp_start_werte", dict(zip(GSTART, ende)))
if PART == "gasp_neigung":
    # Stufe 3: Neigung in Kurven. GASP-Neige-Posen (vorher: gasp_uebergang "^M_Neutral_Run_Lean_Pose_(Base|Left|Right)$") additiv
    # (lokal) zur Base-Pose, 1D-Mischer BS1D_Ash_Base_Lean (-1 links, 0 gerade, +1 rechts) – ABP legt ihn über das Laufen.
    base = unreal.load_asset(f"{GMH}/M_Neutral_Run_Lean_Pose_Base_MH")
    smp = []
    for name, x in (("Left", -1.0), ("Base", 0.0), ("Right", 1.0)):
        s = unreal.load_asset(f"{GMH}/M_Neutral_Run_Lean_Pose_{name}_MH")
        s.set_editor_property("additive_anim_type", unreal.AdditiveAnimationType.AAT_LOCAL_SPACE_BASE)
        s.set_editor_property("ref_pose_type", unreal.AdditiveBasePoseType.ABPT_ANIM_FRAME)
        s.set_editor_property("ref_pose_seq", base)
        s.set_editor_property("ref_frame_index", 0)
        eal.save_loaded_asset(s, only_if_is_dirty=False)
        b = unreal.BlendSample()
        b.set_editor_property("animation", s)
        b.set_editor_property("sample_value", unreal.Vector(x, 0.0, 0.0))
        smp.append(b)
    pfad = f"{B}/BS1D_Ash_Base_Lean"
    bs = unreal.load_asset(pfad)
    if not bs:
        f = unreal.BlendSpaceFactory1D()
        f.set_editor_property("target_skeleton", base.get_editor_property("skeleton"))
        bs = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BS1D_Ash_Base_Lean", B, unreal.BlendSpace1D, f)
    ps = list(bs.get_editor_property("blend_parameters"))
    ps[0].set_editor_property("display_name", "Neigung")
    ps[0].set_editor_property("min", -1.0)
    ps[0].set_editor_property("max", 1.0)
    ps[0].set_editor_property("grid_num", 4)
    bs.set_editor_property("blend_parameters", ps)
    bs.set_editor_property("sample_data", smp)
    bs.modify()
    aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
    aes.open_editor_for_assets([bs])   # Raster-Tabelle (Falle 12.10.)
    eal.save_loaded_asset(bs, only_if_is_dirty=False)
    aes.close_all_editors_for_asset(bs)
    print(TAG, "gasp_neigung", len(bs.get_editor_property("sample_data")), "Proben, additiv:", bs.get_editor_property("sample_data")[0].get_editor_property("animation").get_editor_property("additive_anim_type"))
GPIVOT = ["F_B", "B_F", "LL_RL", "RR_LR", "FL_BR", "FR_BL", "BL_FR", "BR_FL"]   # Wahl 1..8 Rennen, 9..16 Gehen (Bewegungsrichtung vor der Umkehr)
if PART == "gasp_pivot_werte":
    # Stufe 3 Pivots (Anvisieren/Blocken = Seitwärts-Laufen): Umkehrpunkt (Wurzeltempo längs der Anfangsrichtung kreuzt 0), Einsatz =
    # Umkehr minus Bremszeit der Figur (Tempo / 1500), Ende = Umkehr plus Beschleunigungszeit + 0,15 s (90 %-Tempo erreichen die GASP-Pivots oft nicht). Root Lock. Ergebnis -> GPIVOT_ZEIT in bewegung_abp.mjs
    AL = unreal.AnimationLibrary
    out = []
    for gang, v in (("Run", GTEMPO["Run"]), ("Walk", GTEMPO["Walk"])):
        for d in GPIVOT:
            s = unreal.load_asset(f"{GMH}/M_Neutral_{gang}_Pivot_{d}_Lfoot_MH")
            L, k = s.get_play_length(), 120
            p = [AL.get_bone_pose_for_time(s, "root", L * i / k, False).translation for i in range(k + 1)]
            vel = [((b - a) * (k / L)) for a, b in zip(p, p[1:])]
            d0 = vel[2] * unreal.Vector(1, 1, 0)
            d0 = d0 * (1.0 / max(d0.length(), 1e-3))
            along = [x.x * d0.x + x.y * d0.y for x in vel]
            um = next((i for i in range(3, k) if along[i] <= 0), k // 2)
            ein = max(0.0, L * um / k - v / 1500.0)
            ende = min(L, L * um / k + v / 1500.0 + 0.15)   # symmetrisch: Bremszeit vor, Beschleunigungszeit (+0,15) nach der Umkehr
            out.append([round(ein, 2), round(ende, 2)])
            if not s.get_editor_property("force_root_lock"):
                s.set_editor_property("force_root_lock", True)
                eal.save_loaded_asset(s, only_if_is_dirty=False)
    print(TAG, "gasp_pivot_werte", out)


# ---- Bewegungs-Runde B, Punkt 8 (S7even 15.10.): Handlungen aus Free100Animations (Smartphone Poly, UE5-Mannequin) -> MetaHuman.
# Gleiches Skelett wie das Fight Animations Pack -> Umrechner RTG_AshAuto_Fight_To_MH (kampf_setup.py umrechner). Ausgabe Bewegung/MH,
# Endung _MH. Erste Runde: Essen, Trinken (Flasche), Ufer (Füllen/Trinken), Aufheben; dazu die Zustände für Punkt 6 (müde, kalt).
F100 = "/Game/Vendor/Free100Animations/ThirdPerson/Anims/100"
F100_ANIMS = ["SurvivalAnims/AS_Eat", "SurvivalAnims/AS_Drink", "SurvivalAnims/AS_FillContainer", "SurvivalAnims/AS_HarvestGroundItem",
              "WorldInteractionAnims/AS_PickUpGroundObject", "SurvivalAnims/AS_ExhaustedRest", "SurvivalAnims/AS_WarmHands"]
if PART == "free100":
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    reg.scan_paths_synchronous([F100], True)
    data = []
    for a in F100_ANIMS:
        hit = reg.get_assets_by_package_name(f"{F100}/{a}")
        if not hit:
            fail(f"{a} fehlt in Ash (Lager -> robocopy nach Ash/Content/Vendor/Free100Animations)")
        data.append(hit[0])
    res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data,
        unreal.load_asset("/Game/Vendor/Free100Animations/Characters/Mannequins/Meshes/SKM_Manny_Simple"),
        unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"),
        unreal.load_asset("/Game/Ash/Characters/Animations/Kampf/RTG_AshAuto_Fight_To_MH"), "", "", "", "_MH", MH, False, False, True)
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    AL = unreal.AnimationLibrary
    out = []
    for a in F100_ANIMS:
        n = a.split("/")[-1] + "_MH"
        seq = unreal.load_asset(f"{MH}/{n}")
        if not seq:
            out.append((n, "FEHLT"))
            continue
        f = AL.get_num_frames(seq)
        d = AL.get_bone_pose_for_frame(seq, "root", f, False).translation - AL.get_bone_pose_for_frame(seq, "root", 0, False).translation
        out.append((n, round(seq.get_play_length(), 2), "Wurzelweg", round(d.length(), 1), str(seq.get_editor_property("skeleton").get_name())))
    print(TAG, "free100", out)

# ---- Bewegungs-Runde B, Punkt 7 (S7even 15.10.): Schwimmen NUR aus Easy Swim (gekauft, Alid0n; „keine aus anderen“). Lager
# /Game/Vendor/EasySwim -> robocopy Animations + ExampleContent/Mannequin (ohne Rigs/Poses) nach Ash/Content/Vendor/EasySwim.
# Skelett SK_SwimMannequin = UE5-Manny -> Umrechner RTG_AshAuto_Fight_To_MH (wie free100). Alle Sequenzen + die 3 Blend Spaces, Ausgabe MH, _MH.
ES = "/Game/Vendor/EasySwim/Animations"
if PART == "easyswim":
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    reg.scan_paths_synchronous([ES, "/Game/Vendor/EasySwim/ExampleContent"], True)
    data = [a for a in reg.get_assets_by_path(ES, True) if str(a.asset_class_path.asset_name) in ("AnimSequence", "BlendSpace", "BlendSpace1D")]
    if len(data) < 28:
        fail(f"nur {len(data)} Easy-Swim-Animationen in Ash (Lager -> robocopy nach Ash/Content/Vendor/EasySwim)")
    alle = data
    data = [a for a in data if not eal.does_asset_exist(f"{MH}/{a.asset_name}_MH")]   # erneuter Lauf: nur Fehlendes (sonst _MH1-Doppel)
    res = [] if not data else unreal.IKRetargetBatchOperation.duplicate_and_retarget(data,
        unreal.load_asset("/Game/Vendor/EasySwim/ExampleContent/Mannequin/Characters/Mannequins/Meshes/SKM_Manny_Simple"),
        unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"),
        unreal.load_asset("/Game/Ash/Characters/Animations/Kampf/RTG_AshAuto_Fight_To_MH"), "", "", "", "_MH", MH, False, False, True)
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    # Blend Spaces, die ohne ihre Animationen umgerechnet wurden (BS_VerticalSwim im 2. Lauf), zeigen noch auf Manny -> auf _MH umhängen;
    # Raster-Tabelle rechnet nur der Blend-Space-Editor neu (blendspace-python-falle): öffnen, speichern, schließen
    aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
    for d in alle:
        bs = unreal.load_asset(f"{MH}/{d.asset_name}_MH")
        if not isinstance(bs, unreal.BlendSpace):
            continue
        smp = list(bs.get_editor_property("sample_data"))
        alt = [x for x in smp if not x.get_editor_property("animation").get_name().endswith("_MH")]
        for x in alt:
            x.set_editor_property("animation", unreal.load_asset(f"{MH}/{x.get_editor_property('animation').get_name()}_MH"))
        if alt:
            bs.set_editor_property("sample_data", smp)
            aes.open_editor_for_assets([bs])
            eal.save_loaded_asset(bs, only_if_is_dirty=False)
            aes.close_all_editors_for_asset(bs)
            print(TAG, "easyswim umgehängt", bs.get_name(), len(alt))
    AL = unreal.AnimationLibrary
    out = []
    for d in alle:
        n = str(d.asset_name) + "_MH"
        a = unreal.load_asset(f"{MH}/{n}")
        if not a:
            out.append((n, "FEHLT"))
        elif isinstance(a, unreal.AnimSequence):
            f = AL.get_num_frames(a)
            w = AL.get_bone_pose_for_frame(a, "root", f, False).translation - AL.get_bone_pose_for_frame(a, "root", 0, False).translation
            out.append((n, round(a.get_play_length(), 2), "Wurzel", [round(w.x), round(w.y), round(w.z)], a.get_editor_property("enable_root_motion")))
        else:
            ps = a.get_editor_property("blend_parameters")
            out.append((n, [(str(p.get_editor_property("display_name")), p.get_editor_property("min"), p.get_editor_property("max")) for p in ps][:2],
                        [(str(sm.get_editor_property("animation").get_name()) if sm.get_editor_property("animation") else None,
                          [round(sm.get_editor_property("sample_value").x), round(sm.get_editor_property("sample_value").y)])
                         for sm in a.get_editor_property("sample_data")]))
    for o_ in out:
        print(TAG, "easyswim", o_)

# ---- S7even 15.10. „Auftrieb sehr stark“ -> Wasser-Reibung (Antwort: Wasser-Reibung). Auftrieb 1,5 bleibt (= Schwimmhöhe); die Reibung
# der Schwimm-Volumen (Kennzeichen AshWater) bremst das Aufsteigen proportional (kein Festhängen wie beim Bremsen 700). Steigtempo tief
# unten ~ 860 / (0,5 · Reibung) cm/s. Aufruf: wasser_reibung [Wert] – offene Karte; speichert sie nur, wenn sie vorher sauber war.
# Gleicher Wert in build_water_volumes.py / setup_water_test.py (FLUID_FRICTION).
WASSER_REIBUNG = 12.0   # mit Beschleunigung 800 im Wasser bremste 12 das Abtauchen aus; seit AshGASPMove im Wasser 1600 (15.10.) taucht es (1,4 m/s), Aufsteigen 1,3 statt 2,9 m/s
if PART == "wasser_reibung":
    wert = float(sys.argv[2]) if len(sys.argv) > 2 else WASSER_REIBUNG
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    welt = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
    schmutzig = [x.get_name() for x in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    pvs = [a for a in unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
           if isinstance(a, unreal.PhysicsVolume) and "AshWater" in [str(t) for t in a.tags]]
    for pv in pvs:
        pv.set_editor_property("fluid_friction", wert)
    print(TAG, "wasser_reibung", welt.get_name(), len(pvs), "Volumen ->", wert, "vorher ungespeichert:", schmutzig)
    if schmutzig:
        print(TAG, "wasser_reibung: Karte NICHT gespeichert (hatte schon ungespeicherte Änderungen)")
    elif pvs:
        les.save_current_level()
        print(TAG, "wasser_reibung: Karte gespeichert")

# Zeilen der ersten Runde (S7even 15.10.: Essen, Trinken, Ufer, Aufheben – Aufheben = HarvestGroundItem): Name -> (Animation, Kanal, Tempo,
# Wirk-Marke ja/nein). Oberkörper = man läuft weiter; DefaultSlot = ganzer Körper, kurz stehen. Abspielen: BFL_AshWorld.AshHandlung
# (add_handlungen.mjs); Essen/Trinken laufen über ESRPGs Gegenstands-Nutzung (Use_Food/Use_Drink, Wirkung an BP_Notify_ItemUsed).
HANDLUNGEN = {
    "Use_Food": ("AS_Eat_MH", "UpperBody", 1.15, True),
    "Use_Drink": ("AS_Drink_MH", "UpperBody", 1.15, True),
    "Ash_Ufer_Trinken": ("AS_FillContainer_MH", "DefaultSlot", 1.3, False),
    "Ash_Ufer_Fuellen": ("AS_FillContainer_MH", "DefaultSlot", 1.3, False),
    # S7even 15.10.: Aufheben = Simple Survival Pack, stehend und geduckt, je nach Höhe (BFL_AshWorld.AshAufheben wählt)
    "Ash_Aufheben_Boden": ("AS_BH_PickUp_01_Seq_MH", "DefaultSlot", 1.0, False),         # Hand bis 8 cm
    "Ash_Aufheben_Hoch": ("AS_BH_PickUp_02_Seq_MH", "DefaultSlot", 1.0, False),          # Hand ~82 cm (Tisch)
    "Ash_Aufheben_Duck_Boden": ("AS_BH_Crouch_PickUp_02_Seq_MH", "DefaultSlot", 1.0, False),  # geduckt, Hand bis 3 cm
    "Ash_Aufheben_Duck_Hoch": ("AS_BH_Crouch_PickUp_01_Seq_MH", "DefaultSlot", 1.0, False),   # geduckt, Hand ~33 cm
}
HANDLUNGEN_WEG = ["Ash_Aufheben"]   # erste Fassung (HarvestGroundItem), ersetzt
# S7even 15.10.: beim Füllen und Trinken am Ufer keine Bewegung -> Wurzelbewegung an (Weg 0): die Montage führt, WASD wirkt nicht
HANDLUNGEN_STILL = {"AS_FillContainer_MH"}
if PART == "handlungen":
    import csv as _csv, io as _io, os as _os, re as _re
    AL = unreal.AnimationLibrary
    dt, rows = dt_rows()
    bk = "G:/Game/Tools/ash_tables/backup/DT_AshAnimations_Player_vor_handlungen.csv"
    if not _os.path.exists(bk):
        open(bk, "w", encoding="utf-8", newline="").write(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))
    namen = [r[0] for r in rows]
    vorlage = next(r for r in rows if r[0] == "Use_Drink")
    alt_marke = unreal.load_asset("/Game/Ash/Characters/Animations/Retargeted/A_Jess_Drink_MH")   # trägt ESRPGs BP_Notify_ItemUsed
    out = []
    for zeile, (anim, kanal, tempo, marke) in HANDLUNGEN.items():
        seq = unreal.load_asset(f"{MH}/{anim}")
        if seq.get_editor_property("enable_root_motion") and kanal == "UpperBody":
            seq.set_editor_property("enable_root_motion", False)
        if anim in HANDLUNGEN_STILL and not seq.get_editor_property("enable_root_motion"):
            seq.set_editor_property("enable_root_motion", True)
        if marke:
            # Wirk-Moment = Hand am nächsten am Kopf (Bissen/Schluck); ESRPG-Marke aus der alten Jess-Animation kopieren und dorthin legen
            L = seq.get_play_length()
            def nah(t):
                def pos(b):
                    x = unreal.Transform()
                    for bb in reversed(list(AL.find_bone_path_to_root(seq, b))):
                        x = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, bb, t, False), x)
                    return x.translation
                k = pos("head")
                return min((pos("hand_r") - k).length(), (pos("hand_l") - k).length())
            t_mund = min((L * i / 60 for i in range(61)), key=nah)
            if "AshWirkung" in [str(t) for t in AL.get_animation_notify_track_names(seq)]:
                AL.remove_animation_notify_events_by_track(seq, "AshWirkung")
            else:
                AL.add_animation_notify_track(seq, "AshWirkung")
            vorher = {(e.get_editor_property("notify") or e.get_editor_property("notify_state_class")).get_path_name()
                      for e in AL.get_animation_notify_events(seq) if (e.get_editor_property("notify") or e.get_editor_property("notify_state_class"))}
            AL.copy_anim_notifies_from_sequence(alt_marke, seq, False)
            for e in AL.get_animation_notify_events(seq):
                o = e.get_editor_property("notify") or e.get_editor_property("notify_state_class")
                if o and o.get_path_name() not in vorher:
                    nm = str(e.get_editor_property("notify_name"))
                    AL.remove_animation_notify_events_by_name(seq, nm)
                    if "ItemUsed" in o.get_class().get_name():
                        AL.add_animation_notify_event_object(seq, t_mund, o, "AshWirkung")
            out.append((zeile, "Mund bei", round(t_mund, 2), "s"))
        seq.modify()
        eal.save_loaded_asset(seq, only_if_is_dirty=False)
        r = [zeile] + list(vorlage[1:])
        r[2] = _re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{MH}/{anim}.{anim}'\"", r[2])
        r[2] = _re.sub(r'SlotName="[^"]*"', f'SlotName="{kanal}"', r[2])
        r[2] = _re.sub(r"InPlayRate=[0-9.]+", f"InPlayRate={tempo:.6f}", r[2])
        if zeile in namen:
            rows[namen.index(zeile)] = r
        else:
            rows.append(r)
            namen.append(zeile)
    rows = [r for r in rows if r[0] not in HANDLUNGEN_WEG]
    o = _io.StringIO()
    _csv.writer(o, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, o.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "handlungen", out, [z for z in HANDLUNGEN])

# ---- Bewegungs-Runde B Punkt 5 (S7even 15.10.): Kopf schaut hin – Einstellungen des Look-At-Knotens in ABP_AshFigur (Schritt
# bewegung_abp.mjs kopf_blick baut ihn): Knochen head, Blick-Achse +Y (gemessen: kopf_achse_bew), Grenze KOPF_GRENZE°, Nachziehen;
# Ziel-Pin LookAtLocation freischalten (Welt-Ort AshBlickZiel). Danach kopf_blick nochmal laufen lassen (verbindet den Pin).
KOPF_GRENZE = 40.0   # S7even 15.10.: 60° „viel zu übertrieben“
if PART == "kopf_blick":
    abp = unreal.load_asset(FIGUR)
    knoten = anim_nodes(abp, unreal.AnimGraphNode_LookAt)
    if not knoten:
        fail("kein Look-At-Knoten (erst bewegung_abp.mjs kopf_blick)")
    for k in knoten:
        n = k.get_editor_property("node")
        br = n.get_editor_property("bone_to_modify")
        br.set_editor_property("bone_name", "head")
        n.set_editor_property("bone_to_modify", br)
        ax = n.get_editor_property("look_at_axis")
        ax.set_editor_property("axis", unreal.Vector(0.0, 1.0, 0.0))
        n.set_editor_property("look_at_axis", ax)
        n.set_editor_property("look_at_clamp", KOPF_GRENZE)
        n.set_editor_property("interpolation_time", 0.2)
        k.set_editor_property("node", n)
        pins = k.get_editor_property("show_pin_for_properties")
        for pp in pins:
            if str(pp.get_editor_property("property_name")) == "LookAtLocation":
                pp.set_editor_property("show_pin", True)
        k.set_editor_property("show_pin_for_properties", pins)
    try:
        unreal.BlueprintEditorLibrary.reconstruct_all_nodes(abp)
    except Exception as e:
        print(TAG, "reconstruct_all_nodes fehlt:", e)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    eal.save_loaded_asset(abp, only_if_is_dirty=False)
    print(TAG, "kopf_blick", len(knoten), "Knoten,", [(str(p.get_editor_property("property_name")), p.get_editor_property("show_pin"))
                                              for p in knoten[0].get_editor_property("show_pin_for_properties") if "LookAt" in str(p.get_editor_property("property_name"))])

