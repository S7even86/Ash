"""Lager: spielbare BCD-Figur (S7even 24./25.10., Anleitung §52) – Python-Teile; die Tasten-Logik baut Tools/lager_bcd_spieler.mjs.
Aufruf: ue_remote.py "G:/Game/Tools/lager_bcd_spieler.py <teil>" --project AshLager   (Lager-Editor offen, kein Play)
Teile: montagen (Hieb- und Ausweich-Montagen in /Game/BCD_Spieler, Sprint im Bewegungsraum BS_BCD_Bewegung) | werte (Montagen und Tempi an
BP_BCD_Player; nach lager_bcd_spieler.mjs figur) | inplace (Sprung-Knoten in ABP_BCD auf die Kubold-Fassung ohne Wurzelweg; nach .mjs abp)
Voraussetzung: am BCD-Skelett SK_Mannequin_Skeleton_CS3 stehen Kubold- und 9CG-UE4-Skelett unter Compatible Skeletons (24.10. gesetzt)."""
import sys
import unreal

eal = unreal.EditorAssetLibrary
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError("Play läuft")
PART = sys.argv[1] if len(sys.argv) > 1 else ""

if PART == "montagen":
    ZIEL = "/Game/BCD_Spieler"
    BCD = "/Game/Vendor/BCD_Anims/Animations/CoolSwordV3Anims/RootMotion/Attack/ComboAttack/"
    KUB = "/Game/Vendor/SwordAnimsetPro/Animations/"
    MONTAGEN = {   # Name -> Quelle (Root-Motion-Fassungen: die Figur macht echte Schritte)
        "M_Leicht1": BCD + "ComboA/Anim_CS3_Combo_A01_RM", "M_Leicht2": BCD + "ComboA/Anim_CS3_Combo_A02_RM",
        "M_Leicht3": BCD + "ComboE/Anim_CS3_Combo_E02_RM", "M_Leicht4": BCD + "ComboE/Anim_CS3_Combo_E03_RM",
        "M_Schwer1": BCD + "ComboB/Anim_CS3_Combo_B01_RM", "M_Schwer2": BCD + "ComboB/Anim_CS3_Combo_B02_RM", "M_Schwer3": BCD + "ComboB/Anim_CS3_Combo_B03_RM",
        "M_Ausweichen_Zurueck": KUB + "RootMotion/Sword1h_Dodge", "M_Ausweichen_Vor": KUB + "RootMotion/Sword1h_Dodge_Fwd",
        "M_Ausweichen_Links": KUB + "RootMotion/Sword1h_Dodge_Left", "M_Ausweichen_Rechts": KUB + "RootMotion/Sword1h_Dodgle_Right"}   # Landen weggelassen: Kubold-Landung 1,5 s, zu lang
    fertig = []
    for name, quelle in MONTAGEN.items():
        seq = unreal.load_asset(quelle)
        if not seq:
            raise RuntimeError(f"fehlt {quelle}")
        if "RootMotion" in quelle:
            seq.set_editor_property("enable_root_motion", True)
            seq.set_editor_property("force_root_lock", False)
            eal.save_loaded_asset(seq, only_if_is_dirty=False)
        pfad = f"{ZIEL}/{name}"
        if not eal.does_asset_exist(pfad):
            f = unreal.AnimMontageFactory()
            f.set_editor_property("source_animation", seq)
            f.set_editor_property("target_skeleton", seq.get_editor_property("skeleton"))
            m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, ZIEL, unreal.AnimMontage, f)
            eal.save_loaded_asset(m, only_if_is_dirty=False)
        fertig.append((name, round(unreal.load_asset(pfad).get_play_length(), 2)))
    print("ASH-M Montagen", fertig)
    # Sprint im Bewegungsraum: 9CG schnelles Kampf-Laufen (UE4-Fassung, auf der Stelle) bei 800, Achse bis 800
    Q = "/Game/Vendor/BCD_Anims/Animations/CoolSwordV3Anims/InPlace/"
    bs = unreal.load_asset(Q + "BS_BCD_Bewegung")
    sprint = unreal.load_asset("/Game/Sword_Animations/Animations/Sequence1/04_Run/02_Run_Combat/11_Run_Fast_Combat/Run_Fast_Combat_Loop_Seq")
    ps = list(bs.get_editor_property("blend_parameters"))
    ps[1].set_editor_property("max", 800.0)
    ps[1].set_editor_property("grid_num", 16)
    bs.set_editor_property("blend_parameters", ps)
    smp = [s for s in bs.get_editor_property("sample_data") if s.get_editor_property("animation") and "Run_Fast" not in s.get_editor_property("animation").get_name()]
    s = unreal.BlendSample()
    s.set_editor_property("animation", sprint)
    s.set_editor_property("sample_value", unreal.Vector(0.0, 800.0, 0.0))
    s.set_editor_property("rate_scale", 1.03)   # 9CG-Sprint ist für 780 cm/s gemacht
    smp.append(s)
    bs.set_editor_property("sample_data", smp)
    bs.modify()
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bs])
    print("ASH-M Bewegungsraum", len(smp), "Proben, Sprint", sprint.get_name(), "gespeichert", eal.save_loaded_asset(bs, only_if_is_dirty=False))

if PART == "werte":
    bp = unreal.load_asset("/Game/ThirdPersonBP/Blueprints/BP_BCD_Player")
    cdo = unreal.get_default_object(bp.generated_class())
    M = lambda n: unreal.load_asset("/Game/BCD_Spieler/" + n)
    cdo.set_editor_property("LeichtMontagen", [M(f"M_Leicht{i}") for i in range(1, 5)])
    cdo.set_editor_property("SchwerMontagen", [M(f"M_Schwer{i}") for i in range(1, 4)])
    for k, n in (("AusweichenVor", "Vor"), ("AusweichenZurueck", "Zurueck"), ("AusweichenLinks", "Links"), ("AusweichenRechts", "Rechts")):
        cdo.set_editor_property(k, M(f"M_Ausweichen_{n}"))
    cdo.set_editor_property("LaufTempo", 500.0)
    cdo.set_editor_property("SprintTempo", 800.0)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print("ASH-W", eal.save_loaded_asset(bp, only_if_is_dirty=False), [m.get_name() for m in cdo.get_editor_property("LeichtMontagen")], cdo.get_editor_property("AusweichenRechts").get_name())

if PART == "inplace":
    abp = unreal.load_asset("/Game/Vendor/BCD_Anims/Demo/Characters/Mannequin_UE4/Meshes/ABP_BCD")
    unreal.SystemLibrary.collect_garbage()
    for n in unreal.ObjectIterator(unreal.AnimGraphNode_SequencePlayer):
        if n.get_outermost() != abp.get_outermost() or "TRASH" in n.get_path_name():
            continue
        k = n.get_editor_property("node")
        s = k.get_editor_property("sequence")
        if s and "/RootMotion/" in s.get_path_name():
            neu = unreal.load_asset(s.get_path_name().split(".")[0].replace("/RootMotion/", "/InPlace/"))
            k.set_editor_property("sequence", neu)
            n.set_editor_property("node", k)
            print("ASH-I", n.get_name(), "->", n.get_editor_property("node").get_editor_property("sequence").get_path_name())
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    print("ASH-I gespeichert", unreal.EditorAssetLibrary.save_loaded_asset(abp, only_if_is_dirty=False))
