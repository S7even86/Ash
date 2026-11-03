"""Test-Figur für Schwert-Animationssätze (Plan docs/superpowers/plans/2026-10-24-anim-testfigur.md, S7even 24.10.: „unterschiedliche anims
… pro pack einen und gemischt … einen Test charakter welchen ich spielen und bewegen kann“). Je Satz die ganze Schwert-Belegung (Stehen,
Gehen/Joggen je Richtung, Sprint, leichte/schwere Kombo, Lauf-Angriff, Konter, Block, Ziehen/Wegstecken). Fehlende Rollen eines Pakets
kommen aus dem heutigen Spiel-Satz (BCD V3, Clips der echten Figur unverändert, nur gelesen).
Schreibt nur: /Game/Ash/Dev/AnimTest (Clips, DT_AshAnimTest, BS_AnimTest_<Satz>) und die Listen der Test-Figur BP_AshAnimTestFigur
(Variablen aus Tools/add_animtest.mjs figur). DT_AshAnimations_Player, AC_AshKampf, AC_AshHolster und die Sockel bleiben unberührt.
Aufruf: ue_remote.py "G:/Game/Tools/anim_testsaetze.py <teil>" --project Ash   (kein Play)
Teile: anlegen | abp_pin | abp | liste (Clips je Satz auflösen, nichts schreiben) | umrechnen | bauen (Marken, Zeilen, Bewegungsräume, Listen der Figur)
       | tor | tor_setzen | aufrichten | aufrichten_messen | pruefen (Reihenfolge: Kopf von Tools/add_animtest.mjs, Anleitung §51)"""
import csv
import io
import math
import re
import sys
import unreal

TAG = "ASH-ANIMTEST"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError(f"{TAG}: Play läuft")
PART = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
eal = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
MM = unreal.MathLibrary
MH_MESH = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
RTG_UE5 = "/Game/Ash/Characters/Animations/Bewegung/RTG_AshManny_To_MH"
RTG_UE4 = "/Game/Ash/Characters/Animations/Kampf/RTG_AshAuto_Fight_To_MH"
ZIEL = "/Game/Ash/Dev/AnimTest"
CLIPS = f"{ZIEL}/Clips"
DT_TEST = f"{ZIEL}/DT_AshAnimTest"
FIGUR = f"{ZIEL}/BP_AshAnimTestFigur"
DT_PLAYER = "/Game/Ash/Characters/Animations/DT_AshAnimations_Player"
SPIEL = "/Game/Ash/Characters/Animations/Kampf/Schwert"
BS_SPIEL = f"{SPIEL}/BS_Ash_Sword_Combat"
FAUST = "/Game/Ash/Characters/Animations/Bewegung/MH/AS_BH_Attack_01_Seq_MH"
SCHWUNG = "/Game/Vendor/RealisticSwordSoundEffects/Cues/Sword_Swoosh/Swoosh_{}_Cue"

SCHLAEGE = ["W1", "W2", "W3", "W4", "WH", "WLauf", "WKonter", "WH2", "WH3"]   # Reihenfolge = AC_AshKampf-Rollen 19..27
OBEN = ["W1", "W2", "W3", "W4", "WKonter"]   # im Laufen nur Oberkörper (Zeile _Oben, Kanal UpperBody)
RICHT = {"F": 0.0, "FL": -45.0, "FR": 45.0, "L": -90.0, "R": 90.0, "BL": -135.0, "BR": 135.0, "B": 180.0}
TEMPO = {"Gehen": 206.0, "Joggen": 515.0, "Sprint": 721.0}   # Spiel-Tempo wie BS_Ash_Sword_Combat (Gehen-Taste / Laufen / Sprint)
SCHRITT_MAX = {"W": 100.0, "WH": 120.0, "WLauf": 330.0, "WKonter": 100.0}   # wie schwert_kampf.py
WEITER_AB, ABBRUCH_AB = 0.55, 0.60

PAKETE = {   # Kürzel -> Ordner (rekursiv gesucht; gibt es einen Clip doppelt, gewinnt die Root-Motion-Fassung)
    "BCD3": "/Game/Vendor/BCD_Anims/Animations/CoolSwordV3Anims", "BCD2": "/Game/Vendor/BCD_Anims/Animations/CoolSwordV2Animations",
    "BCD1": "/Game/Vendor/BCD_Anims/Animations/CoolSwordAnims", "KUB": "/Game/Vendor/SwordAnimsetPro/Animations",
    "SNS": "/Game/Vendor/SnSAnimsetPro/Animations", "9CG": "/Game/Vendor/SwordAnimations9CG/Animations/Sequence2",
    "ESS": "/Game/Vendor/EssentialSwordShieldAnimationPack", "SS": "/Game/Vendor/SimpleSurvivalAnimationPack",
    "FLEX": "/Game/Vendor/FlexibleCombatSystem/Animations", "QUAT": "/Game/Vendor/QuaterniusUAL",
    "OWL": "/Game/Vendor/OpenWorldLocomotion/Animations/UE5_Skeleton", "RAM": "/Game/Vendor/RamsterZ_FreeAnims_Volume1",
    "FAM": "/Game/Vendor/FreeAnimsMixPack/Animation",
    "PS": "/Game/Vendor/CombatMasterAnimBundle/Animations/PowerfulSwordAnims/RM"}
# Satz-Tempo fest statt aus dem Raster (Plan 2026-10-25-schwert-ps-bewegung: Werte der Lager-Figur BP_PS_Player, Sprint 9CG bei 750)
TEMPO_SATZ = {"PS": {"Gehen": 150.0, "Joggen": 350.0, "Sprint": 750.0}}
SCHRITT_FREI = ("PS",)
SATZ_SPIEL = "PS"   # dieser Satz nutzt BS_Ash_Sword_Combat der echten Figur (schwert_kampf.py Teil 4); BCD3 bekommt seit 25.10. einen eigenen   # S7even 25.10.: Schritt nach vorn der PS-Hiebe „ganz lassen wie im Lager“ (nicht stauchen)


def gang(pak, muster, richt=RICHT):
    # muster mit {} für die Richtung; richt: Richtung -> Teil des Namens
    return {d: f"{pak}:{muster.format(n)}" for d, n in richt.items()}


def mh(name):
    return f"MH:{SPIEL}/A_Ash_Sword_{name}"


# Heutiger Spiel-Satz (schwert_kampf.py A, BCD V3) – Clips der echten Figur, nur gelesen; füllt fehlende Rollen aller Sätze
HEUTE = {"Stehen": mh("Anim_CS3_Idle"), "Sprint": mh("Run_Fast_Combat_Loop_RM"), "Block": mh("Block_Loop"),
         "Ziehen": mh("Sword1h_Equip"), "Weg": mh("Sword1h_Holster"),
         "W1": mh("Anim_CS3_Combo_A01"), "W2": mh("Anim_CS3_Combo_A02"), "W3": mh("Anim_CS3_Combo_E02"), "W4": mh("Anim_CS3_Combo_E03"),
         "WH": mh("Anim_CS3_Combo_B01"), "WH2": mh("Anim_CS3_Combo_B02"), "WH3": mh("Anim_CS3_Combo_B03"),
         "WLauf": mh("Anim_CS3_Combo_D01"), "WKonter": mh("Anim_CS3_Combo_D02"),
         "Gehen": {d: mh(f"Anim_CS3_Walk_{d}") for d in RICHT}, "Joggen": {d: mh(f"Anim_CS3_Run_{d}") for d in RICHT}}
KUB_GEHEN = {"F": "WalkFwdLoop", "B": "WalkBwdLoop", "L": "StrafeLeftLoop", "R": "StrafeRightLoop", "FL": "Strafe45LeftLoop",
             "FR": "Strafe45RightLoop", "BL": "Strafe135LeftLoop", "BR": "Strafe135RighttLoop"}
KUB_JOGGEN = {"F": "RunFwdLoop", "B": "RunBwdLoop", "L": "RunLtLoop", "R": "RunRtLoop", "FL": "RunLt45Loop", "FR": "RunRt45Loop",
              "BL": "RunLt135Loop", "BR": "RunRt135Loop"}
SNS_GEHEN = {"F": "WalkFwd", "B": "WalkBwd", "L": "StrafeLeft", "R": "StrafeRight", "FL": "StrafeLeft45", "FR": "StrafeRight45",
             "BL": "StrafeLeft135", "BR": "StrafeRight135"}
SNS_JOGGEN = {"F": "RunFwd", "B": "RunBwd", "L": "StrafeRunLeft", "R": "StrafeRunRight", "FL": "RunStrafeLeft45", "FR": "RunStrafeRight45",
              "BL": "RunStrafeLeft135", "BR": "RunStrafeRight135"}
G9 = {"F": "F_0", "FL": "F_L_45", "FR": "F_R_45", "L": "F_L_90", "R": "F_R_90", "BL": "B_L_45", "BR": "B_R_45", "B": "B_180"}
SECHS = {"F": "F", "B": "B", "L": "L", "R": "R", "BL": "BL", "BR": "BR"}   # ESS / Simple Survival: ohne schräg vorn (der Raum mischt F mit L/R)
VIER = {"F": "Fwd", "B": "Bwd", "L": "Left", "R": "Right"}

BEW = {   # Bewegungs-Teile je Paket (für Paket- und Misch-Sätze)
    "BCD3": dict(Stehen="BCD3:Anim_CS3_Idle_RM", Gehen=gang("BCD3", "Anim_CS3_Walk_{}_RM", {d: d for d in RICHT}),
                 Joggen=gang("BCD3", "Anim_CS3_Run_{}_RM", {d: d for d in RICHT})),
    "KUB": dict(Stehen="KUB:Sword1h_Idle", Gehen=gang("KUB", "Sword1h_{}", KUB_GEHEN), Joggen=gang("KUB", "Sword1h_{}", KUB_JOGGEN),
                Block="KUB:Sword1h_Guarding_Idle_1", Ziehen="KUB:Sword1h_Equip", Weg="KUB:Sword1h_Holster"),
    "9CG": dict(Stehen="9CG:Idle_Combat", Gehen=gang("9CG", "Walk_Combat_Loop_{}", G9), Joggen=gang("9CG", "Run_Combat_Loop_{}", G9),
                Sprint="9CG:Run_Fast_Combat_Loop_RM", Block="9CG:Block_Loop"),
    "SS": dict(Stehen="SS:AS_1H_Idle_Seq", Gehen=gang("SS", "AS_1H_Walk_{}_Seq", SECHS), Joggen=gang("SS", "AS_1H_Jog_{}_Seq", SECHS),
               Sprint="SS:AS_1H_Run_F_Seq"),
}
BCD3_HIEBE = {k: HEUTE[k] for k in SCHLAEGE}
KUB_HIEBE = dict(W1="KUB:Attack_Place_fast_Rdown_1", W2="KUB:Attack_Place_fast_Ldown_1", W3="KUB:Attack_Place_med_R_1",
                 W4="KUB:Attack_Place_fast_T_1", WH="KUB:Attack_Move_strong_Rdown_1", WH2="KUB:Attack_Move_strong_Ldown_1",
                 WH3="KUB:Attack_Move_slow_T_1", WLauf="KUB:Attack_Run_Achilles", WKonter="KUB:Attack_Place_snap_R_1")
SNS_HIEBE = dict(W1="SNS:Sword_Attack_R", W2="SNS:Sword_Attack_Ld", W3="SNS:Sword_Attack_Rd", W4="SNS:Sword_Attack_U2",
                 WH="SNS:Sword_Attack_Sp_R", WH2="SNS:Sword_Attack_Sp_RRound", WH3="SNS:Sword_Attack_Sp_U",
                 WLauf="SNS:Sword_Attack_R_Whirlwind", WKonter="SNS:Sword_Counter_R")
BCD2_HIEBE = dict(W1="BCD2:Anim_SwordV2_Combo01_01_RM", W2="BCD2:Anim_SwordV2_Combo01_02_RM", W3="BCD2:Anim_SwordV2_Combo02_01_RM",
                  W4="BCD2:Anim_SwordV2_Combo02_02_RM", WH="BCD2:Anim_SwordV2_Combo03_01_RM", WH2="BCD2:Anim_SwordV2_Combo03_02_RM",
                  WH3="BCD2:Anim_SwordV2_Combo03_03_RM", WLauf="BCD2:Anim_SwordV2_Stab01_RM", WKonter="BCD2:Anim_SwordV2_Slash01_RM")

# (Kürzel, Anzeige-Name, Rollen). Griff: 9CG trägt das Schwert am eigenen Knochen anders als BCD/Kubold; alle 9CG-Clips tragen die Kurve
# AshGriff9CG, AC_AshKampf.GriffKurve versetzt das Schwert danach (wie in der echten Figur, blendet mit der Animation über).
SAETZE = [
    ("BCD3", "BCD CoolSword V3 (bis 25.10. im Spiel)", dict(HEUTE)),
    ("BCD2", "BCD CoolSword V2", dict(BCD2_HIEBE, Gehen=gang("BCD2", "Anim_SwordV2_Walk_{}_RM", {d: d for d in RICHT}),
                                               Joggen=gang("BCD2", "Anim_SwordV2_Run_{}_RM", {d: d for d in RICHT}))),
    ("BCD1", "BCD CoolSword (erste Fassung)", dict(
        W1="BCD1:Anim_Sword_Attack_Slash01_Root", W2="BCD1:Anim_Sword_Attack_Slash02_Root", W3="BCD1:Anim_Sword_Attack_Slash03_Root",
        W4="BCD1:Anim_Sword_Attack_Slash05_Root", WH="BCD1:Anim_Sword_Attack_Stab01_Root", WH2="BCD1:Anim_Sword_Attack_Stab02_Root",
        WH3="BCD1:Anim_Sword_Attack_Stab03_Root", WLauf="BCD1:Anim_Sword_Air_Attack1_Root", WKonter="BCD1:Anim_Sword_Attack_Slash02_Root",
        Gehen=gang("BCD1", "Anim_Sword_Walk_{}_Root", {d: d for d in RICHT}))),
    ("KUB", "Kubold Sword Animset Pro", dict(BEW["KUB"], **KUB_HIEBE)),
    ("SNS", "Kubold SnS Animset Pro (Schwert und Schild)", dict(
        SNS_HIEBE, Stehen="SNS:Sword_Idle", Gehen=gang("SNS", "Sword_{}", SNS_GEHEN), Joggen=gang("SNS", "Sword_{}", SNS_JOGGEN),
        Block="SNS:Sword_Block_U", Ziehen="SNS:Sword_Equip", Weg="SNS:Sword_Holster")),
    ("9CG", "9CG Sword Animation Pack", dict(
        BEW["9CG"], W1="9CG:Combo_Attack_Wave_05_01", W2="9CG:Combo_Attack_Wave_05_02", W3="9CG:Combo_Attack_Wave_05_03",
        W4="9CG:Combo_Attack_Wave_05_04", WH="9CG:Combo_Attack_03_03", WH2="9CG:Combo_Attack_03_04", WH3="9CG:Combo_Attack_02_04",
        WLauf="9CG:Run_Attack_01", WKonter="9CG:Parry_Counter_Attack_R", Ziehen="9CG:Idle_To_Idle_Combat", Weg="9CG:Idle_Combat_To_Idle")),
    ("ESS", "Essential Sword & Shield (linker Arm in Schild-Haltung)", dict(
        Stehen="ESS:SSH_Idle_Combat_Seq", Gehen=gang("ESS", "SSH_Walk_{}_Seq", SECHS), Joggen=gang("ESS", "SSH_Jog_{}_Seq", SECHS),
        Sprint="ESS:SSH_Run_01_Seq", W1="ESS:SSH_Attack_01_Seq", W2="ESS:SSH_Attack_02_Seq", W3="ESS:SSH_Attack_03_Seq",
        W4="ESS:SSH_Attack_04_Seq", WH="ESS:SSH_Power_01_Seq", WH2="ESS:SSH_Power_02_Seq", WH3="ESS:SSH_Attack_Charge_End_Seq",
        WLauf="ESS:SSH_Thrust_F_Seq", WKonter="ESS:SSH_Attack_06_Seq", Block="ESS:SSH_Guard_Idle_Seq",
        Ziehen="ESS:SSH_Sword_Unsheathe_Hip_Seq", Weg="ESS:SSH_Sword_Sheathe_Hip_Seq")),
    ("SS", "Simple Survival (Einhand)", dict(
        BEW["SS"], W1="SS:AS_1H_Attack_01_Seq", W2="SS:AS_1H_Attack_02_Seq", W3="SS:AS_1H_Attack_03_Seq",
        WLauf="SS:AS_1H_Run-To-Attack_01_Seq", Ziehen="MH:/Game/Ash/Characters/Animations/Bewegung/MH/AS_Equip_BH-To-1H_Seq_MH",
        Weg="MH:/Game/Ash/Characters/Animations/Bewegung/MH/AS_Unequip_1H-To-BH_Seq_MH")),
    ("FLEX", "Flexible Combat (Axt-und-Schild-Satz)", dict(
        Stehen="FLEX:AxeAndShield_Idle", Gehen=gang("FLEX", "AxeAndShield_Walk_{}", VIER), Joggen=gang("FLEX", "AxeAndShield_Jog_{}", VIER),
        W1="FLEX:AxeAndShield_Attack_A", W2="FLEX:AxeAndShield_Attack_B", W3="FLEX:AxeAndShield_Attack_C", W4="FLEX:AxeAndShield_Attack_D",
        Block="FLEX:AxeAndShield_Block", Ziehen="FLEX:AxeAndShield_DrawWeapon", Weg="FLEX:AxeAndShield_SheatheWeapon")),
    ("QUAT", "Quaternius (Bewegung aus BCD, die Paket-Läufe sind ohne Schwert)", dict(
        Stehen="QUAT:UAL1_StandardSword_Idle", W1="QUAT:UAL2_StandardSword_Regular_A", W2="QUAT:UAL2_StandardSword_Regular_B",
        W3="QUAT:UAL2_StandardSword_Regular_C", W4="QUAT:UAL1_StandardSword_Attack", WH="QUAT:UAL2_StandardSword_Heavy_Combo",
        WLauf="QUAT:UAL2_StandardSword_Dash", Block="QUAT:UAL2_StandardSword_Block")),
    # Mischungen (Vorschläge Claude, S7even 24.10.: „baue ruhig mehr Vorschläge“)
    ("M1", "Mischung: BCD-Hiebe + Kubold-Bewegung, -Block, -Ziehen", dict(BEW["KUB"])),
    ("M2", "Mischung: BCD-Hiebe + 9CG-Bewegung und -Block", {k: v for k, v in BEW["9CG"].items()}),
    ("M3", "Mischung: Kubold-Hiebe + BCD-Bewegung", dict(KUB_HIEBE, Block=BEW["KUB"]["Block"])),
    ("M4", "Mischung: BCD-Hiebe + Simple-Survival-Bewegung", dict(BEW["SS"])),
    ("M5", "Mischung: SnS-Hiebe + Kubold-Bewegung", dict(BEW["KUB"], **SNS_HIEBE)),
    ("M6", "Mischung: BCD-V2-Hiebe + BCD-V3-Bewegung", dict(BCD2_HIEBE)),
    ("M7", "Mischung: Kubold leichte Kombo + BCD schwere Kombo + Kubold-Bewegung", dict(
        BEW["KUB"], **{k: KUB_HIEBE[k] for k in ("W1", "W2", "W3", "W4", "WKonter")})),
    ("M8", "Mischung: kleine Pakete (RamsterZ, Open World, Free Anims Mix) + BCD", dict(
        Stehen="RAM:1HM_Idle", W1="FAM:AS_SwingSword", W2="RAM:1HM_AerialSwing01_Forward",
        Ziehen="OWL:Sword_PullOut_Anim", Weg="OWL:Sword_PutAway_Anim")),
    # S7even 25.10. (Lager-Figur BP_PS_Player): „genau so soll sich mein char in ash steuern“ – Bewegung + beide Kombos, Sprint 9CG (HEUTE)
    ("PS", "Powerful Sword (seit 25.10. im Spiel, wie die Lager-Figur)", dict(
        Stehen="PS:Anim_PS_Idle_RM", Gehen=gang("PS", "Anim_PS_Hit_Walk_{}_RM", {d: d for d in RICHT}),
        Joggen=gang("PS", "Anim_PS_Hit_Run_{}_RM", {d: d for d in RICHT}),
        W1="PS:Anim_PS_Combo_A1_RM", W2="PS:Anim_PS_Combo_A2_RM", W3="PS:Anim_PS_Combo_A3_RM", W4="PS:Anim_PS_Combo_A4_RM",
        WH="PS:Anim_PS_Combo_C1_RM", WH2="PS:Anim_PS_Combo_C2_RM", WH3="PS:Anim_PS_Combo_C3_RM")),
]
ROLLEN = ["Stehen", "Sprint", "Block", "Ziehen", "Weg"] + SCHLAEGE
WORT = {"Stehen": "Stehen", "Sprint": "Sprint", "Block": "Block", "Ziehen": "Ziehen", "Weg": "Ziehen", "Gehen": "Gehen", "Joggen": "Joggen"}


def fail(t):
    raise RuntimeError(f"{TAG} FEHLER {t}")


def voll(rollen):
    # Satz mit Lücken aus HEUTE; geliehen = Wörter der Teile, die (ganz oder teilweise) aus HEUTE kommen
    v, geliehen = {}, []
    for r in ROLLEN:
        v[r] = rollen.get(r, HEUTE[r])
        if r not in rollen:
            geliehen.append(WORT.get(r, "Hiebe" if r in ("W1", "W2", "W3", "W4") else "schwere Kombo" if r.startswith("WH") else
                                   "Lauf-Angriff" if r == "WLauf" else "Konter"))
    for g in ("Gehen", "Joggen"):
        # Prüfer 24.10.: fremde Schrägen aus BCD mischten zwei Gangarten -> nur die eigenen Richtungen (der Raum mischt zwischen ihnen),
        # BCD nur, wenn das Paket diese Gangart gar nicht hat
        eigen = rollen.get(g, {})
        v[g] = dict(eigen) if eigen else dict(HEUTE[g])
        if not eigen:
            geliehen.append(g)
    return v, list(dict.fromkeys(geliehen))


_cache = {}


def suche(quelle):
    # "PAK:Name" -> Paket-Clip; "MH:/Pfad" -> fertiger MetaHuman-Clip
    if quelle.startswith("MH:"):
        return quelle[3:]
    pak, name = quelle.split(":", 1)
    if pak not in _cache:
        d = {}
        for p in eal.list_assets(PAKETE[pak], recursive=True, include_folder=False):
            d.setdefault(p.split(".")[0].split("/")[-1], []).append(p.split(".")[0])
        _cache[pak] = d
    treffer = _cache[pak].get(name) or _cache[pak].get(name + "_Seq", [])   # 9CG/ESS/SS: Paket-Namen enden auf _Seq
    if not treffer:
        fail(f"{quelle}: nicht im Paket ({PAKETE[pak]})")
    rm = [p for p in treffer if "RootMotion" in p or "/Root/" in p or "_RM/" in p]
    return (rm or treffer)[0]


def ziel(quelle):
    # Pfad der MetaHuman-Kopie
    if quelle.startswith("MH:"):
        return quelle[3:]
    return f"{CLIPS}/{quelle.split(':')[0]}/A_AT_{suche(quelle).split('/')[-1]}"   # Name des Paket-Clips (9CG: mit _Seq)


def alle_quellen():
    q = set()
    for _, _, rollen in SAETZE:
        v, _ = voll(rollen)
        for r in ROLLEN:
            q.add(v[r])
        for g in ("Gehen", "Joggen"):
            q.update(v[g].values())
    return sorted(q)


def cs(seq, bone, t):
    xf = unreal.Transform()
    for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
        xf = MM.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
    return xf


def peak_time(seq):
    # Schwung-Moment: schnellste rechte Hand im Komponenten-Raum ohne Wurzel (wie schwert_kampf.peak_time)
    L = seq.get_play_length()
    n = max(int(L * 60), 4)
    path = [b for b in reversed(list(AL.find_bone_path_to_root(seq, "hand_r"))) if str(b) != "root"]
    pos = []
    for i in range(n + 1):
        xf = unreal.Transform()
        for b in path:
            xf = MM.compose_transforms(AL.get_bone_pose_for_time(seq, b, L * i / n, False), xf)
        pos.append(xf.translation)
    return max(((pos[i + 1] - pos[i]).length(), L * (i + 0.5) / n) for i in range(n))[1]


def kurve9(seq):
    # Kurve AshGriff9CG = 1 über den ganzen Clip (schwert_kampf.py griffkurve macht dasselbe für die 9CG-Clips der echten Figur)
    if AL.does_curve_exist(seq, "AshGriff9CG", unreal.RawCurveTrackTypes.RCT_FLOAT):
        AL.remove_curve(seq, "AshGriff9CG", False)
    AL.add_curve(seq, "AshGriff9CG", unreal.RawCurveTrackTypes.RCT_FLOAT, False)
    AL.add_float_curve_keys(seq, "AshGriff9CG", [0.0, seq.get_play_length()], [1.0, 1.0])
    eal.save_loaded_asset(seq, only_if_is_dirty=False)


def eigen(pfad):
    return pfad.startswith(CLIPS)


if PART == "anlegen":
    # Test-Figur = Kind der Spielfigur (erbt alles; Variablen und Tasten danach mit node Tools/add_animtest.mjs figur)
    if not eal.does_asset_exist(FIGUR):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class())
        bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset(FIGUR.split("/")[-1], ZIEL, unreal.Blueprint, f)
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "anlegen", eal.does_asset_exist(FIGUR))

if PART == "abp_pin":
    # Eingang „Blend Space“ am Schwert-Abspieler (BS_Ash_Sword_Combat) einblenden; sichtbar wird er erst nach einem Editor-Neustart
    # (der Editor baut den Knoten beim Laden neu, ein Werkzeug dafür gibt es nicht) -> speichern, neu starten, dann add_animtest.mjs abp_link
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    unreal.SystemLibrary.collect_garbage()
    n = 0
    for k in unreal.ObjectIterator(unreal.AnimGraphNode_BlendSpacePlayer):
        bs = k.get_editor_property("node").get_editor_property("blend_space") if k.get_outermost() == abp.get_outermost() and "TRASH" not in k.get_path_name() else None
        if bs and bs.get_name() == "BS_Ash_Sword_Combat":
            sp = list(k.get_editor_property("show_pin_for_properties"))
            for p in sp:
                if str(p.get_editor_property("property_name")) == "BlendSpace":
                    p.set_editor_property("show_pin", True)
            k.set_editor_property("show_pin_for_properties", sp)
            n += 1
    abp.modify()
    print(TAG, "abp_pin", n, "Knoten", eal.save_loaded_asset(abp, only_if_is_dirty=False), "-> Editor neu starten, dann add_animtest.mjs abp_link")

if PART == "abp":
    # nach add_animtest.mjs abp/abp_link: Standard der Variable = heutiger Bewegungsraum, sonst hätte die echte Figur keine Schwert-Beine
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    cdo = unreal.get_default_object(abp.generated_class())
    cdo.set_editor_property("AshSchwertBS", unreal.load_asset(BS_SPIEL))
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    abp.modify()
    print(TAG, "abp", eal.save_loaded_asset(abp, only_if_is_dirty=False),
          unreal.get_default_object(abp.generated_class()).get_editor_property("AshSchwertBS").get_name())

if PART == "liste":
    for k, name, rollen in SAETZE:
        v, geliehen = voll(rollen)
        print(TAG, k, name, "| geliehen:", ", ".join(geliehen) or "-")
    fehlt = []
    for q in alle_quellen():
        try:
            p = suche(q)
            if not eal.does_asset_exist(p):
                fehlt.append(q)
        except RuntimeError as e:
            fehlt.append(str(e))
    print(TAG, "liste", len(alle_quellen()), "Clips, fehlen", len(fehlt), fehlt)

if PART == "umrechnen":
    tgt = unreal.load_asset(MH_MESH)
    gruppen = {}   # (Paket, Quell-Skelett) -> Clips
    for q in alle_quellen():
        if q.startswith("MH:") or eal.does_asset_exist(ziel(q)):
            continue
        s = unreal.load_asset(suche(q))
        gruppen.setdefault((q.split(":")[0], s.get_editor_property("skeleton").get_path_name()), []).append((q, s))
    ar = unreal.AssetRegistryHelpers.get_asset_registry()
    flt = unreal.ARFilter(package_paths=["/Game/Vendor"], class_paths=[unreal.TopLevelAssetPath("/Script/Engine", "SkeletalMesh")], recursive_paths=True)
    modelle = [str(d.package_name) for d in ar.get_assets(flt)]
    for (pak, skel), clips in gruppen.items():
        oben_ordner = "/".join(PAKETE[pak].split("/")[:4]) + "/"   # /Game/Vendor/<Paket>/
        mesh = next((m for m in (unreal.load_asset(p) for p in modelle if p.startswith(oben_ordner))
                     if m.get_editor_property("skeleton").get_path_name() == skel), None)
        if not mesh:
            fail(f"{pak}: kein Modell zum Skelett {skel}")
        # UE5-Skelett (Manny) hat spine_05, UE4-Mannequin (auch Quaternius) nur spine_01..03 (find_bone_path_to_root meldet fehlende Knochen nicht)
        rtg = RTG_UE5 if "spine_05" in [str(b) for b in AL.get_animation_track_names(clips[0][1])] else RTG_UE4
        res = list(unreal.IKRetargetBatchOperation.duplicate_and_retarget([eal.find_asset_data(s.get_path_name()) for _, s in clips], mesh, tgt,
                   unreal.load_asset(rtg), "", "", "A_AT_", "", f"{CLIPS}/{pak}", False, False, False))
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(x.package_name)) for x in res], True)
        unreal.SystemLibrary.collect_garbage()
        print(TAG, "umrechnen", pak, mesh.get_name(), rtg.split("/")[-1], len(res), "von", len(clips))
    fehlt = [q for q in alle_quellen() if not eal.does_asset_exist(ziel(q))]
    doppelt = [q for q in alle_quellen() if eal.does_asset_exist(ziel(q) + "1")]
    if fehlt or doppelt:
        fail(f"nach dem Umrechnen fehlen {fehlt}, Doppel {doppelt}")
    print(TAG, "umrechnen fertig", len(alle_quellen()), "Clips")


def schlag_vorbereiten(seq, rolle):
    # eigene Kopien: Marken wie schwert_kampf.py marken (ESRPG-Zustände + TraceDamage am Schwung-Moment), Schwung-Ton, Wurzelweg kappen,
    # Root Motion an. Die Clips der echten Figur (MH:) sind schon fertig und werden nicht angefasst.
    def obj(e):
        return e.get_editor_property("notify") or e.get_editor_property("notify_state_class")
    for spur in ("AshKampf", "AshTon"):
        if spur in [str(t) for t in AL.get_animation_notify_track_names(seq)]:
            AL.remove_animation_notify_events_by_track(seq, spur)
        else:
            AL.add_animation_notify_track(seq, spur)
    faust = unreal.load_asset(FAUST)
    vorher = {obj(e).get_path_name() for e in AL.get_animation_notify_events(seq) if obj(e)}
    AL.copy_anim_notifies_from_sequence(faust, seq, False)
    frisch = [e for e in AL.get_animation_notify_events(seq) if obj(e) and obj(e).get_path_name() not in vorher]
    L, k = seq.get_play_length(), seq.get_play_length() / faust.get_play_length()
    items = [(obj(e), AL.get_anim_notify_event_trigger_time(e), AL.get_anim_notify_event_duration(e), str(e.get_editor_property("notify_name")),
              e.get_editor_property("notify_state_class") is not None) for e in frisch]
    for nm in {it[3] for it in items}:
        AL.remove_animation_notify_events_by_name(seq, nm)
    pk = peak_time(seq)
    for o, t, d, nm, zustand in items:
        c = o.get_class().get_name()
        if "ContinueAttack" in c or not (zustand or "TraceDamage" in c):
            continue
        t2 = pk if "TraceDamage" in c else max(0.0, min(t * k, L - 0.01))
        if zustand:
            AL.add_animation_notify_state_event_object(seq, t2, min(max(d * k, 0.01), L - t2), o, "AshKampf")
        else:
            AL.add_animation_notify_event_object(seq, t2, o, "AshKampf")
    if not any("TraceDamage" in it[0].get_class().get_name() for it in items):
        # Clip kürzer als die Faust-Marke (0,48 s, z. B. Quaternius 0,43 s): Kopieren lässt sie fallen -> Marke derselben Klasse neu
        # ponytail: Standardwerte der Marken-Klasse statt der Faust-Einstellungen; reicht ohne Gegner, für echten Einbau übertragen
        cls = next(obj(e).get_class() for e in AL.get_animation_notify_events(faust) if obj(e) and "TraceDamage" in obj(e).get_class().get_name())
        AL.add_animation_notify_event(seq, "AshKampf", pk, cls)
    no = AL.add_animation_notify_event(seq, "AshTon", max(0.0, pk - 0.1), unreal.AnimNotify_PlaySound)
    no.set_editor_property("sound", unreal.load_asset(SCHWUNG.format(SCHLAEGE.index(rolle) % 6 + 1)))
    no.set_editor_property("volume_multiplier", 0.8 * (1.25 if rolle in ("WH", "WLauf", "WKonter") else 1.0))
    art = "WH" if rolle.startswith("WH") else rolle if rolle in SCHRITT_MAX else "W"
    nf = AL.get_num_frames(seq)
    keys = [AL.get_bone_pose_for_frame(seq, "root", f, False) for f in range(nf + 1)]
    t0 = keys[0].translation
    weit = max((x.translation - t0).length() for x in keys)
    f = min(1.0, SCHRITT_MAX[art] / weit) if weit > 5.0 else 1.0
    if f < 0.999 and not any(f"{CLIPS}/{pak}/" in seq.get_path_name() for pak in SCHRITT_FREI):
        seq.get_editor_property("controller").set_bone_track_keys(
            "root", [t0 + (x.translation - t0) * f for x in keys], [x.rotation for x in keys], [x.scale3d for x in keys], True)
        AL.set_bone_compression_settings(seq, AL.get_bone_compression_settings(seq))
    seq.set_editor_property("enable_root_motion", True)
    seq.set_editor_property("force_root_lock", False)
    seq.modify()
    eal.save_loaded_asset(seq, only_if_is_dirty=False)


def oben_pfad(pfad):
    # Oberkörper-Kopie: bei Spiel-Clips die vorhandene _Upper (schwert_kampf.py zeilen), sonst eigene _Oben im Test-Ordner
    if not eigen(pfad) and eal.does_asset_exist(pfad + "_Upper"):
        return pfad + "_Upper"
    o = (pfad if eigen(pfad) else f"{CLIPS}/Spiel/{pfad.split('/')[-1]}") + "_Oben"
    if not eal.does_asset_exist(o):
        eal.duplicate_asset(pfad, o)
    k = unreal.load_asset(o)
    k.set_editor_property("enable_root_motion", False)
    k.set_editor_property("force_root_lock", True)
    eal.save_loaded_asset(k, only_if_is_dirty=False)
    return o


def standfuss_tempo(seq):
    # Tempo eines Clips ohne Wurzelweg: waagrechtes Tempo von Fuß/Ballen, solange sie am Boden sind (Komponenten-Raum ohne Wurzel), Median.
    # Gegenprobe an Clips mit Wurzelweg (24.10.): liegt 5–14 % darunter (BCD Lauf 449/523, Kubold 362/398, Gehen 162/170) -> × 1,1
    import statistics
    L, n = seq.get_play_length(), 90
    def pos(bone, t):
        xf = unreal.Transform()
        for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
            if str(b) != "root":
                xf = MM.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
        return xf.translation
    v = []
    for fuss in ("foot_l", "foot_r", "ball_l", "ball_r"):
        pts = [pos(fuss, L * i / n) for i in range(n + 1)]
        zmin = min(p.z for p in pts)
        v += [math.hypot(pts[i + 1].x - pts[i].x, pts[i + 1].y - pts[i].y) / (L / n) for i in range(n) if max(pts[i].z, pts[i + 1].z) < zmin + 2.0]
    return statistics.median(v) * 1.1 if v else 0.0


def griff_zeit(seq):
    # Ziehen/Wegstecken: Moment, in dem die rechte Hand der linken Hüfte oder dem oberen Rücken am nächsten ist (15..85 % des Clips)
    L = seq.get_play_length()
    n = max(int(L * 30), 8)
    ts = [L * i / n for i in range(n + 1) if 0.15 <= i / n <= 0.85]
    def abstand(t):
        h = cs(seq, "hand_r", t).translation
        return min((h - cs(seq, "pelvis", t).translation).length(), (h - cs(seq, "spine_05", t).translation).length())
    return round(min(ts, key=abstand), 2)


if PART == "bauen":
    dtp = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dtp))))
    kopf, vorlage = rows[0], {r[0]: r for r in rows[1:]}
    if not eal.does_asset_exist(DT_TEST):
        eal.duplicate_asset(DT_PLAYER, DT_TEST)   # gleiche Zeilen-Struktur; Inhalt wird unten ganz ersetzt
    dt = unreal.load_asset(DT_TEST)

    def zeile(name, vorlage_name, clip, slot=None):
        z = [name] + list(vorlage[vorlage_name][1:])
        n = clip.split("/")[-1]
        z[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{clip}.{n}'\"", z[2])
        z[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", z[1])
        if slot:
            z[2] = re.sub(r"SlotName=\"?[A-Za-z]+\"?", f'SlotName="{slot}"', z[2])
        return z

    fertig, neu_rows, kurve_fertig = set(), [kopf], set()
    L_ = {k: [] for k in ("Namen", "Info", "Zeilen", "ZeilenOben", "WeiterVon", "WeiterBis", "Abbruch", "Block", "Haltung", "BS",
                          "Zieh", "Weg", "ZiehGriff", "WegGriff", "ZiehLaenge", "WegLaenge", "TempoGehen", "TempoJoggen", "TempoSprint")}
    dtk = unreal.load_asset(DT_TEST)
    for k, name, rollen in SAETZE:
        v, geliehen = voll(rollen)
        for r in SCHLAEGE:
            p = ziel(v[r])
            if eigen(p) and p not in fertig:
                schlag_vorbereiten(unreal.load_asset(p), r)
                fertig.add(p)
            neu_rows.append(zeile(f"{k}_{r}", "Faust_L1", p))
            neu_rows.append(zeile(f"{k}_{r}_Oben", "Faust_L1_Oben", oben_pfad(p) if r in OBEN else p, "UpperBody" if r in OBEN else None))
            L = unreal.load_asset(p).get_play_length()
            L_["Zeilen"].append(unreal.DataTableRowHandle(data_table=dtk, row_name=f"{k}_{r}"))
            L_["ZeilenOben"].append(unreal.DataTableRowHandle(data_table=dtk, row_name=f"{k}_{r}_Oben"))
            L_["WeiterVon"].append(L * WEITER_AB)
            L_["WeiterBis"].append(L)
            L_["Abbruch"].append(L * ABBRUCH_AB)
        for r in ("Stehen", "Block", "Sprint", "Ziehen", "Weg"):   # Schleifen und Zieh-Clips: Oberkörper/Kapsel, ohne Wurzelweg
            p = ziel(v[r])
            if eigen(p) and p not in fertig:
                s = unreal.load_asset(p)
                s.set_editor_property("enable_root_motion", False)
                s.set_editor_property("force_root_lock", True)
                eal.save_loaded_asset(s, only_if_is_dirty=False)
        # Bewegungsraum: heutiger Satz = BS_Ash_Sword_Combat; sonst je Satz neu (Proben wie schwert_kampf.py bewegung)
        if k == SATZ_SPIEL:   # Satz der echten Figur: deren Bewegungsraum und Tempo (seit 25.10. PS, vorher BCD3 mit TEMPO)
            bs = unreal.load_asset(BS_SPIEL)
            tempo_satz = tuple(TEMPO_SATZ[k][g] for g in ("Gehen", "Joggen", "Sprint"))
        else:
            def probe(anim, x, y, rate=1.0):
                s_ = unreal.BlendSample()
                s_.set_editor_property("animation", anim)
                s_.set_editor_property("sample_value", unreal.Vector(x, y, 0.0))
                s_.set_editor_property("rate_scale", rate)
                return s_
            stehen = unreal.load_asset(ziel(v["Stehen"]))
            tempi = []
            smp = [probe(stehen, x, 0.0) for x in (-180.0, -90.0, 0.0, 90.0, 180.0)]
            # 24.10. (Tempo-Ausgabe: Kubold joggt im Original 398, SnS 376, ESS 304 cm/s – aufs Spiel-Tempo 515 beschleunigt wirkte das
            # hektisch): jede Probe liegt beim eigenen Tempo des Clips und läuft mit Rate 1,0; die Test-Figur bekommt dieses Tempo
            # (SatzTempo*), die echte Figur bleibt beim Spiel-Tempo. Überlappen Gangarten (Joggen kaum schneller als Gehen), wird die
            # schnellere auf das 1,4-fache gehoben und dafür schneller abgespielt.
            gem = {}
            for g, d, q in [(g, d, v[g][d]) for g in ("Gehen", "Joggen") for d in v[g]] + [("Sprint", "F", v["Sprint"])]:
                p = ziel(q)
                s_ = unreal.load_asset(p)
                L = s_.get_play_length()
                a = AL.get_bone_pose_for_time(s_, "root", 0.0, False).translation
                e = AL.get_bone_pose_for_time(s_, "root", L, False).translation
                tempo, quelle_t = math.hypot(e.x - a.x, e.y - a.y) / L, "Wurzel"
                if tempo <= 10.0:   # Clip auf der Stelle: Tempo des Standfußes (Prüfer 24.10.)
                    tempo, quelle_t = standfuss_tempo(s_), "Standfuß"
                # eigene Abspielrate des Clips zählt mit (Prüfer 24.10.: Flexible Gehen = Joggen-Daten mit Rate 0,75); die Probe-Rate unten
                # gilt zusätzlich zu ihr, deshalb Probe-Rate = Linie / (Tempo × Clip-Rate)
                tempo *= s_.get_editor_property("rate_scale")
                if eigen(p):
                    s_.set_editor_property("enable_root_motion", False)
                    s_.set_editor_property("force_root_lock", True)
                    eal.save_loaded_asset(s_, only_if_is_dirty=False)
                gem[(g, d)] = (s_, tempo, quelle_t)
            vorn = {g: next((gem[(g, d)][1] for d in ("F", "FL", "FR", "L", "R", "B") if (g, d) in gem), 0.0) for g in ("Gehen", "Joggen", "Sprint")}
            # Raster (Prüfung 24.10., Satz 5 SnS): der Bewegungsraum rechnet auf einem 50-cm/s-Raster vor und mischt dazwischen – liegt eine
            # Gangart zwischen zwei Linien (376), kommt der Geh-Clip anteilig dazu. Darum liegt jede Gangart genau auf einer Rasterlinie und
            # alle ihre Richtungen auf derselben Linie (Rate je Clip = Linie / eigenes Tempo, Füße bleiben am Boden).
            raster = lambda t_: max(50.0, round(t_ / 50.0) * 50.0)
            ziel_t = {"Gehen": raster(vorn["Gehen"])}
            ziel_t["Joggen"] = raster(max(vorn["Joggen"], ziel_t["Gehen"] * 1.4))
            ziel_t["Sprint"] = min(raster(max(vorn["Sprint"], ziel_t["Joggen"] * 1.3)), 800.0)
            ziel_t.update(TEMPO_SATZ.get(k, {}))
            for (g, d), (s_, tempo, quelle_t) in gem.items():
                y = ziel_t[g]
                rate = round(y / tempo, 3) if tempo > 10.0 else 1.0
                x = RICHT[d]
                smp.append(probe(s_, x, y, rate))
                if x == 180.0:
                    smp.append(probe(s_, -180.0, y, rate))
                tempi.append(f"{s_.get_name().replace('A_AT_', '')} {tempo:.0f} ({quelle_t}) -> {y:.0f} x{rate}")
            tempo_satz = (ziel_t["Gehen"], ziel_t["Joggen"], ziel_t["Sprint"])
            pfad = f"{ZIEL}/BS_AnimTest_{k}"
            bs = unreal.load_asset(pfad)
            if not bs:
                f = unreal.BlendSpaceFactoryNew()
                f.set_editor_property("target_skeleton", unreal.load_asset(MH_MESH).get_editor_property("skeleton"))
                bs = unreal.AssetToolsHelpers.get_asset_tools().create_asset(pfad.split("/")[-1], ZIEL, unreal.BlendSpace, f)
            ps = list(bs.get_editor_property("blend_parameters"))
            for i, (dn, lo, hi, gn) in enumerate((("Direction", -180.0, 180.0, 8), ("Speed", 0.0, 800.0, 16))):
                ps[i].set_editor_property("display_name", dn)
                ps[i].set_editor_property("min", lo)
                ps[i].set_editor_property("max", hi)
                ps[i].set_editor_property("grid_num", gn)
            bs.set_editor_property("blend_parameters", ps)
            bs.set_editor_property("sample_data", smp)
            bs.modify()
            unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bs])   # Raster rechnet nur der Editor (Falle 12.10.)
            eal.save_loaded_asset(bs, only_if_is_dirty=False)
            unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).close_all_editors_for_asset(bs)
            print(TAG, "Tempo", k, "; ".join(tempi))
        zs, ws = unreal.load_asset(ziel(v["Ziehen"])), unreal.load_asset(ziel(v["Weg"]))
        for feld, t_ in zip(("TempoGehen", "TempoJoggen", "TempoSprint"), tempo_satz):
            L_[feld].append(round(t_))
        L_["Namen"].append(name)
        L_["Info"].append("geliehen aus BCD V3: " + ", ".join(geliehen) if geliehen else "")
        L_["Block"].append(unreal.load_asset(ziel(v["Block"])))
        L_["Haltung"].append(unreal.load_asset(ziel(v["Stehen"])))
        L_["BS"].append(bs)
        L_["Zieh"].append(zs)
        L_["Weg"].append(ws)
        L_["ZiehLaenge"].append(zs.get_play_length())
        L_["WegLaenge"].append(ws.get_play_length())
        L_["ZiehGriff"].append(0.20 if v["Ziehen"] == HEUTE["Ziehen"] else griff_zeit(zs))   # heutiger Wert wie bewegung_setup ZIEH_GRIFF_FEST
        L_["WegGriff"].append(0.72 if v["Weg"] == HEUTE["Weg"] else griff_zeit(ws))
        for q in [v[r] for r in ROLLEN] + [x for g in ("Gehen", "Joggen") for x in v[g].values()]:   # 9CG-Clips: Griff-Kurve
            p = ziel(q)
            if p.startswith(f"{CLIPS}/9CG/") and p not in kurve_fertig:
                kurve9(unreal.load_asset(p))
                kurve_fertig.add(p)
            for o in ([p + "_Oben"] if eal.does_asset_exist(p + "_Oben") and p.startswith(f"{CLIPS}/9CG/") and p + "_Oben" not in kurve_fertig else []):
                kurve9(unreal.load_asset(o))
                kurve_fertig.add(o)
        print(TAG, "Satz", k, "fertig", "| geliehen:", ", ".join(geliehen) or "-")
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(neu_rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    fig = unreal.load_asset(FIGUR)
    if not fig:
        fail("Test-Figur fehlt (erst node Tools/add_animtest.mjs figur)")
    cdo = unreal.get_default_object(fig.generated_class())
    for feld, werte in L_.items():
        cdo.set_editor_property("Satz" + feld, werte)
    unreal.BlueprintEditorLibrary.compile_blueprint(fig)
    fig.modify()
    print(TAG, "bauen", eal.save_loaded_asset(fig, only_if_is_dirty=False), len(SAETZE), "Sätze,", len(neu_rows) - 1, "Zeilen,", len(fertig), "Schläge vorbereitet")

if PART in ("aufrichten", "aufrichten_messen"):
    # Steh-Clips aufrichten wie schwert_kampf.py aufrichten (S7even 24.10.: „riesen Bauch“, „richte die Steh-Clips der Test-Sätze genauso
    # auf“). Zwei Stellen, je nur wenn sie zurücklehnen: Lende (Abschnitt spine_01->02) auf LENDE_ZIEL – spine_01 vor, spine_03 gleich zurück
    # (Brust/Arme/Schwert unverändert); oberer Rücken (Mittel spine_04->05 und spine_05->neck_01) auf BRUST_ZIEL – spine_04 vor, neck_01 zurück
    # (Kopf behält die Richtung, Arme kippen mit der Brust). „Vorn“ aus der Zehen-Richtung (24.10.: über den Kopf bestimmt, kippte die Richtung
    # bei Simple Survival, dessen Oberkörper zurücklehnt). Nur eigene Clips (/AnimTest/Clips). Sicherung je Clip /Game/Ash/Dev/AnimTest/Sicherung/
    # <Clip>_original; jeder Lauf rechnet vom Original. aufrichten_messen: nur messen.
    LENDE_ZIEL, BRUST_ZIEL = -3.0, 3.0   # Grad, Vorbild: Stehen ohne Waffe (GASP) 0°/+3° bzw. +3,5°/+3,8°

    def cs_f(seq, bone, f):
        xf = unreal.Transform()
        for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
            xf = MM.compose_transforms(AL.get_bone_pose_for_frame(seq, b, f, False), xf)
        return xf

    def achsen(seq):
        f = AL.get_num_frames(seq) // 2
        hl, hr = cs_f(seq, "thigh_l", f).translation, cs_f(seq, "thigh_r", f).translation
        quer = unreal.Vector(hl.x - hr.x, hl.y - hr.y, 0.0)
        quer = quer * (1.0 / quer.length())
        vorn = unreal.Vector(-quer.y, quer.x, 0.0)
        zehen = sum(((cs_f(seq, f"ball_{s_}", f).translation - cs_f(seq, f"foot_{s_}", f).translation) for s_ in "lr"), unreal.Vector(0, 0, 0))
        return vorn * -1.0 if zehen.dot(vorn) < 0 else vorn

    def seg(seq, vorn, a, b):
        nf = AL.get_num_frames(seq)
        fs = range(0, nf + 1, max(1, nf // 10))
        w = 0.0
        for f in fs:
            d = cs_f(seq, b, f).translation - cs_f(seq, a, f).translation
            w += math.degrees(math.atan2(d.dot(vorn), d.z))
        return w / len(fs)

    def drehung(achse, vorn, grad):
        probe = MM.transform_direction(unreal.Transform(rotation=MM.rotator_from_axis_and_angle(achse, grad)), unreal.Vector(0, 0, 1))
        g = grad if probe.dot(vorn) > 0 else -grad
        return MM.rotator_from_axis_and_angle(achse, g)

    clips = sorted({ziel(voll(r)[0]["Stehen"]) for _, _, r in SAETZE if eigen(ziel(voll(r)[0]["Stehen"]))})
    ergebnis = []
    for pfad in clips:
        seq = unreal.load_asset(pfad)
        sich = f"/Game/Ash/Dev/AnimTest/Sicherung/{seq.get_name()}_original"
        alt = unreal.load_asset(sich) if eal.does_asset_exist(sich) else seq
        vorn = achsen(alt)
        lende_alt = seg(alt, vorn, "spine_01", "spine_02")
        brust_alt = (seg(alt, vorn, "spine_04", "spine_05") + seg(alt, vorn, "spine_05", "neck_01")) / 2
        g_lende = max(0.0, LENDE_ZIEL - lende_alt)
        g_brust = max(0.0, BRUST_ZIEL - brust_alt)
        g_lende, g_brust = (g_lende if g_lende > 1.0 else 0.0), (g_brust if g_brust > 1.0 else 0.0)
        if PART == "aufrichten_messen":
            ergebnis.append((seq.get_name(), "Lende", round(lende_alt, 1), "+", round(g_lende, 1), "Brust", round(brust_alt, 1), "+", round(g_brust, 1)))
            continue
        if g_lende == 0.0 and g_brust == 0.0 and alt is seq:
            ergebnis.append((seq.get_name(), "bleibt", round(lende_alt, 1), round(brust_alt, 1)))
            continue
        if not eal.does_asset_exist(sich):
            eal.duplicate_asset(pfad, sich)
            eal.save_asset(sich, only_if_is_dirty=False)
            alt = unreal.load_asset(sich)
        achse = unreal.Vector(0, 0, 1).cross(vorn)
        r_lende, r_brust = drehung(achse, vorn, g_lende), drehung(achse, vorn, g_brust)
        lok = lambda b, f: AL.get_bone_pose_for_frame(alt, b, f, False)
        nf = AL.get_num_frames(alt)
        spuren = {b: ([], [], []) for b in ("spine_01", "spine_03", "spine_04", "neck_01")}
        for f in range(nf + 1):
            p_cs, s1, s3, hals = cs_f(alt, "pelvis", f), cs_f(alt, "spine_01", f), cs_f(alt, "spine_03", f), cs_f(alt, "neck_01", f)
            s1_n = unreal.Transform(s1.translation, MM.compose_rotators(s1.rotation.rotator(), r_lende), s1.scale3d)
            s2_n = MM.compose_transforms(lok("spine_02", f), s1_n)
            s3_n = unreal.Transform(MM.compose_transforms(lok("spine_03", f), s2_n).translation, s3.rotation.rotator(), s3.scale3d)
            s4 = MM.compose_transforms(lok("spine_04", f), s3_n)
            s4_n = unreal.Transform(s4.translation, MM.compose_rotators(s4.rotation.rotator(), r_brust), s4.scale3d)
            s5_n = MM.compose_transforms(lok("spine_05", f), s4_n)
            hals_n = unreal.Transform(MM.compose_transforms(lok("neck_01", f), s5_n).translation, hals.rotation.rotator(), hals.scale3d)
            for b, x in (("spine_01", MM.make_relative_transform(s1_n, p_cs)), ("spine_03", MM.make_relative_transform(s3_n, s2_n)),
                         ("spine_04", MM.make_relative_transform(s4_n, s3_n)), ("neck_01", MM.make_relative_transform(hals_n, s5_n))):
                spuren[b][0].append(x.translation)
                spuren[b][1].append(x.rotation)
                spuren[b][2].append(x.scale3d)
        ctrl = seq.get_editor_property("controller")
        for b, (lo, ro, sk) in spuren.items():
            ctrl.set_bone_track_keys(b, lo, ro, sk, True)
        AL.set_bone_compression_settings(seq, AL.get_bone_compression_settings(seq))
        seq.modify()
        eal.save_loaded_asset(seq, only_if_is_dirty=False)
        ergebnis.append((seq.get_name(), "Lende", round(lende_alt, 1), "->", round(seg(seq, vorn, "spine_01", "spine_02"), 1),
                         "Brust", round(brust_alt, 1), "->", round((seg(seq, vorn, "spine_04", "spine_05") + seg(seq, vorn, "spine_05", "neck_01")) / 2, 1)))
    print(TAG, PART, ergebnis)

if PART == "pruefen":
    bad = []
    fig = unreal.load_asset(FIGUR)
    cdo = unreal.get_default_object(fig.generated_class()) if fig else None
    if not cdo:
        bad.append("Test-Figur fehlt")
    else:
        n = len(SAETZE)
        for feld, laenge in (("Namen", n), ("Zeilen", n * 9), ("ZeilenOben", n * 9), ("WeiterBis", n * 9), ("BS", n), ("Zieh", n)):
            if len(cdo.get_editor_property("Satz" + feld)) != laenge:
                bad.append(f"Satz{feld} hat {len(cdo.get_editor_property('Satz' + feld))} statt {laenge}")
        if any(x is None for f in ("Block", "Haltung", "BS", "Zieh", "Weg") for x in cdo.get_editor_property("Satz" + f)):
            bad.append("leere Einträge in Block/Haltung/BS/Zieh/Weg")
    dt = unreal.load_asset(DT_TEST)
    namen = set(str(x) for x in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt)) if dt else set()
    for k, _, rollen in SAETZE:
        v, _ = voll(rollen)
        for r in SCHLAEGE:
            if f"{k}_{r}" not in namen or f"{k}_{r}_Oben" not in namen:
                bad.append(f"Zeile {k}_{r} fehlt")
            s = unreal.load_asset(ziel(v[r]))
            nt = sum(1 for e in AL.get_animation_notify_events(s) if e.get_editor_property("notify") and "TraceDamage" in e.get_editor_property("notify").get_class().get_name())
            if nt != 1:
                bad.append(f"{k} {r}: {nt} Treffer-Marken")
    print(TAG, "FAILED " + "; ".join(bad) if bad else f"PASSED {len(SAETZE)} Sätze")

if PART == "tor":
    # Test-Ecke auf L_AshTests_V2 (Hof 2 Waffen): Tor = Kasten zum Hineinlaufen + blaues Schild; Test-Figur startet mit
    # Schwert in der Schnellleiste (eigene Zeile Ash_AnimTest in DT_StartingEquipment, ESRPG-Tabelle -> docs/esrpg-changes.md)
    se = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_StartingEquipment")
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(se))))
    if not any(r[0] == "Ash_AnimTest" for r in rows):
        z = list(next(r for r in rows if r[0] == "Ash_Start"))
        z[0] = "Ash_AnimTest"
        z[1] = z[1].replace("Ash_Start", "Ash_AnimTest")
        z[-1] = z[-1].replace("Weapon_Torch", "Weapon_Sword")
        rows.append(z)
        out = io.StringIO()
        csv.writer(out, lineterminator=chr(10)).writerows(rows)
        unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(se, out.getvalue())
        eal.save_loaded_asset(se, only_if_is_dirty=False)
    fig = unreal.load_asset(FIGUR)
    unreal.get_default_object(fig.generated_class()).set_editor_property("StartingEquipmentHandle", unreal.DataTableRowHandle(data_table=se, row_name="Ash_AnimTest"))
    unreal.BlueprintEditorLibrary.compile_blueprint(fig)
    eal.save_loaded_asset(fig, only_if_is_dirty=False)
    TOR = f"{ZIEL}/BP_AshAnimTestTor"
    if not eal.does_asset_exist(TOR):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.Actor)
        bp = unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshAnimTestTor", ZIEL, unreal.Blueprint, f)
        sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
        wurzel = sds.k2_gather_subobject_data_for_blueprint(bp)[0]
        for name, cls in (("Feld", unreal.BoxComponent), ("Schild", unreal.TextRenderComponent)):
            h, _ = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=wurzel, new_class=cls, blueprint_context=bp))
            sds.rename_subobject(h, unreal.Text(name))
            o = unreal.SubobjectDataBlueprintFunctionLibrary.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
            if name == "Feld":
                o.set_editor_property("box_extent", unreal.Vector(250, 250, 200))
                o.set_editor_property("relative_location", unreal.Vector(0, 0, 200))
                o.set_collision_profile_name("Trigger")
                o.set_editor_property("hidden_in_game", False)
                o.set_editor_property("line_thickness", 4.0)
            else:
                o.set_editor_property("text", "Animations-Test\nhineinlaufen = Test-Figur\nBild auf / Bild ab = Satz wechseln")
                o.set_editor_property("text_render_color", unreal.Color(r=60, g=140, b=255, a=255))   # Schilder blau (S7even)
                o.set_editor_property("horizontal_alignment", unreal.HorizTextAligment.EHTA_CENTER)
                o.set_editor_property("world_size", 40.0)
                o.set_editor_property("relative_location", unreal.Vector(0, 0, 520))
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "tor", eal.does_asset_exist(TOR), "Startausrüstung", unreal.get_default_object(fig.generated_class()).get_editor_property("StartingEquipmentHandle").row_name)

if PART == "tor_setzen":
    # eine Tor-Instanz in L_AshTests_V2 (offen). Die Karte ist eine Datei für alle Objekte und wird ganz gespeichert: bricht ab, wenn sie schon Ungespeichertes hat
    w = unreal.EditorLevelLibrary.get_editor_world()
    if w.get_name() != "L_AshTests_V2":
        fail(f"offen ist {w.get_name()}, nicht L_AshTests_V2")
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        fail("die Karte hat Ungespeichertes, erst klären")
    da = [a for a in unreal.EditorLevelLibrary.get_all_level_actors() if a.get_actor_label() == "Ash_Test_AnimTest_Tor"]
    a = da[0] if da else unreal.EditorLevelLibrary.spawn_actor_from_class(unreal.load_asset(f"{ZIEL}/BP_AshAnimTestTor").generated_class(), unreal.Vector(4500, 3000, 0))
    a.set_actor_label("Ash_Test_AnimTest_Tor")
    a.set_actor_rotation(unreal.Rotator(0, 0, 180), False)
    pk = a.get_package()
    print(TAG, "tor_setzen", a.get_actor_location(), pk.get_name(), unreal.EditorLoadingAndSavingUtils.save_packages([pk], False))
