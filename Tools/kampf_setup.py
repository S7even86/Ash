"""Unbewaffneter Kampf (Plan docs/superpowers/plans/2026-10-14-unbewaffneter-kampf.md, Task 1): Faust-Animationen (Auswahl Tools/kampf_auswahl.txt;
seit 25.10. Combat Master Hand-to-Hand aus Ash/Content/Vendor/CombatMasterAnimBundle, Block aus Fight Animations; beide git-ignoriert)
auf den MetaHuman, Zeilen, Treffer-Marken.
Aufruf: ue_remote.py "G:/Game/Tools/kampf_setup.py <teil> [Rollen,Komma]" --project Ash   (kein Play; 2. Parameter = NUR, z. B. L1,L2,Konter)
Teile: pruefen | umrechner | umrechnen | zeilen | marken | werte (AC_AshKampf, Task 2) | strg (Strg duckt nicht mehr) | speichern
Tausch der Faust-Clips (25.10.): umrechnen -> zeilen -> marken <10 Faust-Rollen> -> werte <10 Faust-Rollen> -> einstieg (Bogen-Zeilen zurück)
-> schwert_kampf.py werte (Rollen 19+) -> stand (Stand-Punkte des Kampf-Bewegungssatzes) -> pruefen"""
import csv
import io
import re
import sys
import unreal

TAG = "ASH-KAMPF"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError(f"{TAG}: Play läuft")
PART = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
eal = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
V = "/Game/Vendor/FightAnimations"
CM = "/Game/Vendor/CombatMasterAnimBundle"   # 25.10.: Hand-to-Hand-Clips (kampf_auswahl.txt), eigenes UE4-Mannequin SK_Mannequin_DHTH
ZIEL = "/Game/Ash/Characters/Animations/Kampf/Faust"
RTG = "/Game/Ash/Characters/Animations/Kampf/RTG_AshAuto_Fight_To_MH"
IK_MH = "/Game/Ash/Characters/Animations/GASP/IK_AshAuto_MH"   # automatischer MH-Rig aus der Grundbewegung
DT_PLAYER = "/Game/Ash/Characters/Animations/DT_AshAnimations_Player"

# Namensordnung 20.10. (Tools/anim_ordnung.py): alte Clip-Namen -> neue (A_Ash_…); Skripte bauen Namen noch aus den Quellnamen, darum nachschlagen
import json as _json
_NAMEN = _json.load(open("G:/Game/Tools/anim_namen.json", encoding="utf-8"))
def neu(name):
    return _NAMEN.get(name, name)
SCHLAEGE = ["L1", "L2", "L3", "L4", "H0", "H1", "H2", "H3", "Lauf", "Konter", "B1", "B2", "B3", "B4", "B5", "S1", "S2", "S3"]   # S1..S3 = Schuss-Kombo (Essential Attack_10/13/14, Linksklick ohne Zielen, 19.10.)   # B1..B5 = Bogen-Schlag (Bogen-Kapitel Task 7, 17.10.: Rollen 11..15, Linksklick ohne Zielen)
SCHLEIFEN = ["Block", "Haltung"]   # fürs ABP (Oberkörper-Schicht), keine Zeile, Root Lock
SCHLAG_RATE_BOGEN = 1.3   # Bogen-Kapitel 17.10.: Mocap-Bogen-Schläge sind 1,7–2,3 s lang (mit Ausklang) -> schneller, sonst wirkt die Kombo träge
SCHLAG_RATE_DHTH = 1.0   # 25.10.: Hand-to-Hand-Clips in Paketlänge (D-Schläge 0,57–0,65 s); 0,8 galt für Fight Animations – Knopf für den Handtest
SCHLAG_RATE_SCHUSS = 1.0  # Schuss-Kombo S1..S3 (Paket-Abgleich 19.10. abends): das Paket spielt Attack_10/13/14 mit 1,0 (Zustandsautomat, Sequence Player Rate 1.0)
SCHLAG_RATE = 0.8   # S7even 14.10.: „Schlag- und Tritt-Animationen zu schnell“ -> alle Faust-Schläge/Tritte mit 80 % Tempo (Zeilen InPlayRate)   # Handtest 14.10.: echter Schritt, gekürzt auf etwa so viele cm
OBEN = ["L1", "L2", "L3", "L4", "Konter"]
# S7even 18.10. mittags: auch die Bogen-Schläge im Laufen nur mit dem Oberkörper (sonst stoppte die Root Motion die Figur schlagartig)
OBEN_BOGEN = ["B1", "B2", "B3", "B4", "B5", "S1", "S2", "S3"]
OBEN_ALLE = OBEN + OBEN_BOGEN
DREH_ZEILEN = {"L45": "A_Rotate45_L", "R45": "A_Rotate45_R", "L90": "A_Rotate90_L", "R90": "A_Rotate90_R", "180": "A_Rotate180_R"}   # Reihenfolge = AC_AshKampf.DrehZeilen   # Handtest 14.10.: im Laufen nur Oberkörper (Beine joggen weiter) – Kopien <Datei>_Oben
VORLAGE = {"BlockTreffer": "Block_HitReaction_Sword"}   # sonst Attack_Common_A1 (Kanal/Blendzeiten wie der heutige Faustschlag)


def fail(t):
    raise RuntimeError(f"{TAG} FEHLER {t}")


def auswahl():
    out = {}
    for z in open("G:/Game/Tools/kampf_auswahl.txt", encoding="utf-8"):
        if "=" in z and not z.startswith("#"):
            rolle, rest = z.split("=", 1)
            out[rolle.strip()] = rest.split("|")[1].strip().replace("/Game/FightAnimations/", V + "/")
    return out


def mh(pfad):
    n = pfad.split('/')[-1]
    if n.startswith("Anim_DHTH_"):   # 25.10. Hand-to-Hand: A_Ash_Fist_<Rest>, z. B. A_Ash_Fist_Combo_D1_RM (Namensordnung 20.10.)
        return f"{ZIEL}/A_Ash_Fist_{n[10:]}"
    # Bogen-Schläge (Rollen B1..B5) liegen bei den Bogen-Kopien (Bogen-Kapitel, bogen_setup.py umrechnen2)
    # Essential Bow (19.10., Aufgabe 7): Bogen-Schläge aus dem Paket liegen unter MH/EssentialBow
    if n.startswith("UE5_"):
        return f"/Game/Ash/Characters/Animations/Bewegung/MH/EssentialBow/{neu(n + '_MH')}"
    return f"/Game/Ash/Characters/Animations/Bewegung/MH/Bogen/{neu(n + '_MH')}" if n.startswith("Bow_") else f"{ZIEL}/{neu(n + '_MH')}"


def rate(rolle):
    if "DHTH" in A.get(rolle, ""):
        return SCHLAG_RATE_DHTH
    if rolle[0] == "S":
        return SCHLAG_RATE_SCHUSS
    return SCHLAG_RATE_BOGEN if rolle[0] == "B" else SCHLAG_RATE


def dt_rows():
    dt = unreal.load_asset(DT_PLAYER)
    return dt, list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))


def peak_time(seq):
    # Schwung-Moment: schnellste Hand ODER schnellster Fuß (Tritte), Komponenten-Raum ohne Wurzel (wie peak_hand_time)
    L = seq.get_play_length()
    n = max(int(L * 60), 4)
    best = (0.0, 0.0)
    for bone in ("hand_l", "hand_r", "foot_l", "foot_r"):
        path = [b for b in reversed(list(AL.find_bone_path_to_root(seq, bone))) if str(b) != "root"]
        pos = []
        for i in range(n + 1):
            xf = unreal.Transform()
            for b in path:
                xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, b, L * i / n, False), xf)
            pos.append(xf.translation)
        for i in range(n):
            v = (pos[i + 1] - pos[i]).length()
            if v > best[0]:
                best = (v, L * (i + 0.5) / n)
    return best[1]


A = auswahl()
# Bogen-Kapitel Task 7; S7even 17.10. nachmittags: harte Paket-Schläge in die Kombo -> drei leichte, dann zwei harte als Abschluss
# S7even 18.10. nachmittags („aimt während den Schlägen kurz“): Bow_Melee03_Light zieht mitten im Schlag die Hand 0,4 s zum Gesicht wie
# beim Spannen -> dritter Schlag Bow_Melee04_Light (leicht, ohne Zielhaltung in der Mitte; Marken und 40-cm-Schritt hatte er schon)
A.update({"B1": "Bow_Melee01", "B2": "Bow_Melee02_Light", "B3": "Bow_Melee04_Light", "B4": "Bow_Melee04_Hard", "B5": "Bow_Melee05_Hard"})
# S7even 19.10.: Nahkampf wie im Essential-Paket (Kombo Attack_01..05 auf Taste F), die Mocap-Bogen-Schläge sind damit abgelöst
A.update({"B1": "UE5_Attack_01_Seq", "B2": "UE5_Attack_02_Seq", "B3": "UE5_Attack_03_Seq", "B4": "UE5_Attack_04_Seq", "B5": "UE5_Attack_05_Seq"})
# S7even 19.10. Handtest: Nahkampf-Kette wie im Paket-Zustandsautomaten (Melee: Attack_01 -> 02 -> 05 -> 07 -> 09_RM2, der Salto),
# Schuss-Kombo wie im Paket (Range Combo: Attack_10 -> 13 -> 14, Pfeil bei 0,34/0,16/0,15 s Animationszeit)
A.update({"B3": "UE5_Attack_05_Seq", "B4": "UE5_Attack_07_Seq", "B5": "UE5_Attack_09_RM2_Seq", "S1": "UE5_Attack_10_Seq", "S2": "UE5_Attack_13_Seq", "S3": "UE5_Attack_14_Seq"})
# S7even 20.10. („beim Schlagen verdreht er zu stark den Körper“, gemessen: Attack_01 dreht die Brust 110° gegen das Becken): erster Schlag = Attack_04 (31°)
A.update({"B1": "UE5_Attack_04_Seq"})
# S7even 20.10. nach dem Test: 1 und 3 tauschen -> B1 = Attack_05 (A_Ash_Bow_Melee_3), B3 = Attack_04 (A_Ash_Bow_Melee_1_Calm)
A.update({"B1": "UE5_Attack_05_Seq", "B3": "UE5_Attack_04_Seq"})


def oben(quelle):
    # Oberkörper-Kopie eines Clips: seit der Namensordnung 20.10. heißen sie …_Upper (Zuordnung anim_namen.json), neue Kopien ebenso
    n = quelle.split('/')[-1]
    if n.startswith("Anim_DHTH_"):
        return mh(quelle) + "_Upper"
    kopie = _NAMEN.get(n + "_MH_Oben", n + "_MH_Oben")   # nicht neu(): in "einstieg" heißt eine Liste so
    if kopie != n + "_MH_Oben":
        return mh(quelle).rsplit('/', 1)[0] + '/' + kopie
    return mh(quelle) + "_Oben"
SCHUSS_ZEIT = {"S1": 0.34, "S2": 0.16, "S3": 0.15}   # Paket-Marke Shoot_Arrow (Animationssekunden; im Spiel / SCHLAG_RATE_SCHUSS = 1,0 -> gleich)
import os
NUR = [r for r in (sys.argv[2] if len(sys.argv) > 2 else os.environ.get("ASH_KAMPF_NUR", "")).split(",") if r]   # 25.10.: auch als 2. Parameter (Fernsteuerung kennt die Umgebung der Shell nicht)   # z. B. ASH_KAMPF_NUR=B1,B2,B3,B4,B5: marken/werte nur für diese Rollen
# S7even 18.10. morgens: „Wenn ich nur links klicke, zielt er zuerst kurz“ – die Mocap-Bogen-Schläge beginnen in der Zielhaltung, Bow_Melee01
# hält die Zughand 0,27 s am Gesicht (gemessen: Zughand relativ zum Becken erst ab 0,27 s vor der Schulterlinie). Der erste Schlag startet
# deshalb dort (Zeilen-Feld InTimeToStartMontageAt, Animations-Sekunden); Fenster und Abbruch rechnen ab dem Startpunkt.
# B2..B5 setzen mitten im vorigen Schlag ein und lösen die Zughand nach 0,07–0,15 s – dort sieht man nichts (Prüfung schlag_einstieg).
# Alle Mocap-Bogen-Schläge beginnen und enden in der Zielhaltung (Zughand am Gesicht, gemessen 18.10.): Start erst, wenn die Hand das Gesicht
# verlassen hat (EINSTIEG), Ausblenden AUSBLEND_VOR s bevor sie zurückkommt (ZIEL_ENDE, Animations-Sekunden). Kombo-Fenster endet dort.
EINSTIEG = {"B1": 0.0, "B2": 0.0, "B3": 0.0, "B4": 0.0, "B5": 0.0, "S1": 0.0, "S2": 0.0, "S3": 0.0}   # Essential-Schläge beginnen in der Kampf-Leerlaufhaltung
ZIEL_ENDE = {}   # Essential: Ausblenden 0,4 s vor dem Clip-Ende (ziel_ende), die Mocap-Werte (B1 1,77 …) sind abgelöst


def ziel_ende(rolle):
    return ZIEL_ENDE.get(rolle) or unreal.load_asset(mh(A[rolle])).get_play_length() - 0.4
AUSBLEND_VOR = 0.2
# S7even 20.10.: „bei Anim 1 im Gehen dreht sich nur der Oberkörper“ – die Oberkörper-Fassung im Lauf nimmt für B1 den ruhigen Clip von B3
# (Attack_04, Brust 31° gegen Becken) statt Attack_05 (112°); im Stand bleibt B1 Attack_05
# S7even 20.10.: „jetzt buggen 4 und 5 im Laufen“ – Attack_07 (Becken dreht 173°) und der Salto taugen nicht als Oberkörper-Fassung; im Lauf
# spielen B4/B5 die Ganzkörper-Zeile (None = Faust_<Rolle>), wie im Paket – der Schlag hält den Lauf kurz an
OBEN_ERSATZ = {"B1": "B3", "B4": None, "B5": None}
BOGEN_EIN = 0.2   # Prüfer 18.10.: Bogen-Schläge mit 0,1 s Einblenden – Hand 12–14 cm in einem Bild (Teil einstieg setzt es für B1..B5)

if PART == "pruefen":
    bad = []
    if len(auswahl()) != 13:   # 25.10.: A enthält zusätzlich die Bogen-/Schuss-Rollen (A.update), die Datei bleibt bei 13
        bad.append(f"Auswahl hat {len(A)} statt 13 Rollen")
    _, rows = dt_rows()
    zeilen = {r[0]: r for r in rows}
    for rolle, pfad in A.items():
        s = unreal.load_asset(mh(pfad))
        if not s:
            bad.append(f"{rolle}: {mh(pfad)} fehlt")
            continue
        if rolle in SCHLEIFEN:
            if not s.get_editor_property("force_root_lock"):
                bad.append(f"{rolle}: kein Root Lock")
            continue
        z = zeilen.get(f"Faust_{rolle}")
        if not z or mh(pfad).split("/")[-1] not in z[2]:
            bad.append(f"Zeile Faust_{rolle} fehlt/falsche Animation")
        if rolle in SCHLAEGE and not rolle.startswith("S"):   # Schuss-Kombo trifft nicht (Pfeil), keine Treffer-Marken
            n = sum(1 for e in AL.get_animation_notify_events(s) if (e.get_editor_property("notify") and "TraceDamage" in e.get_editor_property("notify").get_class().get_name()))
            if n != 1:
                bad.append(f"{rolle}: {n} Treffer-Marken")
    if bad:
        fail("; ".join(bad))
    print(TAG, "pruefen OK")

if PART == "umrechner":
    # wie bewegung_setup.py gasp_umrechner (Standard seit 14.10.): automatische Rigs + Pose angleichen + Mittelhand-/Wurzel-Regeln
    at = unreal.AssetToolsHelpers.get_asset_tools()
    SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
    d = RTG.rsplit("/", 1)[0]
    quelle = unreal.load_asset(V + "/Mannequin/Character/Mesh/SK_Mannequin")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    ik = unreal.load_asset(f"{d}/IK_AshAuto_Fight") or at.create_asset("IK_AshAuto_Fight", d, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    ic = unreal.IKRigController.get_controller(ik)
    ic.set_skeletal_mesh(quelle)
    if not ic.get_retarget_chains():
        ic.apply_auto_generated_retarget_definition()
    if ic.get_num_solvers() == 0:
        ic.apply_auto_fbik()
    eal.save_loaded_asset(ik, only_if_is_dirty=False)
    ik_mh = unreal.load_asset(IK_MH)
    rtg = unreal.load_asset(RTG) or at.create_asset(RTG.rsplit("/", 1)[1], d, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(SRC, ik)
    rc.set_ik_rig(TGT, ik_mh)
    rc.set_preview_mesh(SRC, quelle)
    rc.set_preview_mesh(TGT, mh_mesh)
    if rc.get_num_retarget_ops() == 0:
        rc.add_default_ops()
    rc.assign_ik_rig_to_all_ops(SRC, ik)
    rc.assign_ik_rig_to_all_ops(TGT, ik_mh)
    rc.auto_map_chains(unreal.AutoMapChainType.FUZZY, True)
    op = rc.get_op_controller(rc.get_index_of_op_by_name("Root Motion"))
    op.set_source_root_bone("root")
    op.set_target_root_bone("root")
    op.set_target_pelvis_bone("pelvis")
    tc = unreal.IKRigController.get_controller(ik_mh)
    for c in tc.get_retarget_chains():
        cn = str(c.get_editor_property("chain_name"))
        if cn == "Root" or ("Metacarpal" in cn and "Metacarpal" not in str(rc.get_source_chain(cn))):
            rc.set_source_chain("None", cn)
    if "AshAngeglichen" not in [str(x) for x in rc.get_retarget_poses(TGT)]:
        rc.create_retarget_pose("AshAngeglichen", TGT)
        rc.auto_align_all_bones(TGT)
    rtg.modify()
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    print(TAG, "umrechner OK", [f"{c.get_editor_property('chain_name')}<-{rc.get_source_chain(c.get_editor_property('chain_name'))}" for c in tc.get_retarget_chains()][:8])

if PART == "umrechnen":
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    reg.scan_paths_synchronous([V, CM], True)
    # 25.10.: zwei Quell-Mannequins (Fight Animations, Combat Master Hand-to-Hand) über denselben Umrechner; nur noch fehlende Ziele
    res = []
    for mesh, dhth, such, ersatz, suffix in ((V + "/Mannequin/Character/Mesh/SK_Mannequin", False, "", "", "_MH"),
                                              (CM + "/Demo/Characters/Mannequin_UE4/Meshes/SK_Mannequin_DHTH", True, "Anim_DHTH_", "A_Ash_Fist_", "")):
        data = []
        for rolle, pfad in A.items():
            if ("DHTH" in pfad) != dhth or eal.does_asset_exist(mh(pfad)):
                continue
            hit = reg.get_assets_by_package_name(pfad)
            if not hit:
                fail(f"{rolle}: {pfad} fehlt in Ash")
            data.append(hit[0])
        if data:
            res += list(unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, unreal.load_asset(mesh),
                unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"), unreal.load_asset(RTG), such, ersatz, "", suffix, ZIEL, False, False, True))
    for rolle in SCHLEIFEN:
        s = unreal.load_asset(mh(A[rolle]))
        if s and not s.get_editor_property("force_root_lock"):
            s.set_editor_property("force_root_lock", True)
    for rolle in SCHLAEGE[:10]:   # 25.10.: Hand-to-Hand-Kopien kommen ohne Root Motion an; die Ganzkörper-Schläge brauchen sie (Schritt, werte staucht ihn)
        s = unreal.load_asset(mh(A[rolle]))
        if s and not s.get_editor_property("enable_root_motion"):
            s.set_editor_property("enable_root_motion", True)
            res.append(eal.find_asset_data(mh(A[rolle])))
    unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    print(TAG, "umrechnen neu:", [str(r.asset_name) for r in res], "RootMotion:", [(r_, unreal.load_asset(mh(A[r_])).get_editor_property("enable_root_motion")) for r_ in SCHLAEGE[:10]])

if PART == "zeilen":
    dt, rows = dt_rows()
    bk = "G:/Game/Tools/ash_tables/backup/DT_AshAnimations_Player_vor_faust.csv"
    import os
    if not os.path.exists(bk):
        open(bk, "w", encoding="utf-8", newline="").write(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))
    namen = [r[0] for r in rows]
    neue = []   # 25.10.: hieß „neu“ und verdeckte die Namensfunktion neu() (TypeError bei den Bogen-Kopien)
    # Oberkörper-Kopien (ohne Root Motion, Root Lock): einmal anlegen. Nach `marken` die *_Oben-Dateien löschen und `zeilen` neu laufen lassen.
    for rolle in OBEN_ALLE:
        if not eal.does_asset_exist(oben(A[rolle])):
            eal.duplicate_asset(mh(A[rolle]), oben(A[rolle]))
        k = unreal.load_asset(oben(A[rolle]))
        k.set_editor_property("enable_root_motion", False)
        k.set_editor_property("force_root_lock", True)
        eal.save_loaded_asset(k, only_if_is_dirty=False)
    for rolle in SCHLAEGE + ["BlockTreffer"] + [r + "_Oben" for r in OBEN_ALLE] + ["Drehen_" + d for d in DREH_ZEILEN]:
        zeile = f"Faust_{rolle}"
        vorlage = next(r for r in rows if r[0] == VORLAGE.get(rolle, "Attack_Common_A1"))
        ziel = (f"{ZIEL}/{neu(DREH_ZEILEN[rolle[7:]] + chr(95) + chr(77) + chr(72))}" if rolle.startswith("Drehen_") else
                mh(A[rolle]) if not rolle.endswith("_Oben") else oben(A[rolle[:-5]]))
        name = ziel.split("/")[-1]
        r = [zeile] + list(vorlage[1:])
        r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{ziel}.{name}'\"", r[2])
        r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
        if rolle.endswith("_Oben"):
            r[2] = re.sub(r"SlotName=\"?[A-Za-z]+\"?", 'SlotName="UpperBody"', r[2])
        if rolle.startswith("Drehen_"):
            # Dreh-Schritt: sofort einblenden – im Einblenden wirkt die Wurzel-Drehung nur anteilig (90° drehte sonst nur 68°)
            r[2] = re.sub(r"BlendInTime=[0-9.]+", "BlendInTime=0.000000", r[2])
            r[2] = re.sub(r"BlendOutTime=[0-9.]+", "BlendOutTime=0.100000", r[2])
        elif rolle in SCHLAEGE or rolle.endswith("_Oben"):
            # Handtest 14.10.: kurz einblenden – sonst wirkt der Wurzelschritt (Root Motion) im Einblenden nur anteilig und das Modell
            # läuft der Kapsel davon; knackiger Schlagbeginn
            r[2] = re.sub(r"BlendInTime=[0-9.]+", "BlendInTime=0.100000", r[2])
            r[2] = re.sub(r"InPlayRate=[0-9.]+", f"InPlayRate={rate(rolle):.6f}", r[2])
            r[2] = re.sub(r"InTimeToStartMontageAt=[0-9.]+", f"InTimeToStartMontageAt={EINSTIEG.get(rolle, 0.0):.6f}", r[2])
            r[2] = re.sub(r"BlendOutTime=[0-9.]+", "BlendOutTime=0.200000", r[2])
        if zeile in namen:
            rows[namen.index(zeile)] = r
        else:
            rows.append(r)
        neue.append(zeile)
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "zeilen", neue)

if PART == "marken":
    # ESRPG-Marken des heutigen Faustschlags (AS_BH_Attack_01) kopieren (Python kommt nicht an ihre Einstellungen), nur Zustand
    # (InteractionState/BlockUsedSlot) + TraceDamage behalten (ContinueAttack = ESRPG-Kombo, Ash-Kampf führt selbst), Zeiten anteilig,
    # TraceDamage auf den Schwung-Moment (schnellste Hand oder Fuß). Spur AshKampf, wiederholbar.
    quelle = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/MH/AS_BH_Attack_01_Seq_MH")
    Lo = quelle.get_play_length()

    def obj(e):
        return e.get_editor_property("notify") or e.get_editor_property("notify_state_class")
    fertig = []
    rollen = [r_ for r_ in SCHLAEGE if (not NUR or r_ in NUR) and not r_.startswith("S")]   # Schuss-Kombo trifft nicht (Pfeil), keine Treffer-Marken
    # 25.10.: auch die Oberkörper-Kopien (…_Oben/_Upper) markieren, statt sie nach „marken“ zu löschen und „zeilen“ zu wiederholen
    for rolle, pfad in [(r_, mh(A[r_])) for r_ in rollen] + [(r_ + "_Oben", oben(A[r_])) for r_ in rollen if r_ in OBEN_ALLE and eal.does_asset_exist(oben(A[r_]))]:
        n = unreal.load_asset(pfad)
        if "AshKampf" in [str(t) for t in AL.get_animation_notify_track_names(n)]:
            AL.remove_animation_notify_events_by_track(n, "AshKampf")
        else:
            AL.add_animation_notify_track(n, "AshKampf")
        vorher = {obj(e).get_path_name() for e in AL.get_animation_notify_events(n) if obj(e)}
        AL.copy_anim_notifies_from_sequence(quelle, n, False)
        frisch = [e for e in AL.get_animation_notify_events(n) if obj(e) and obj(e).get_path_name() not in vorher]
        Ln = n.get_play_length()
        k = Ln / Lo
        items = [(obj(e), AL.get_anim_notify_event_trigger_time(e), AL.get_anim_notify_event_duration(e), str(e.get_editor_property("notify_name")),
                  e.get_editor_property("notify_state_class") is not None) for e in frisch]
        for name in {it[3] for it in items}:
            AL.remove_animation_notify_events_by_name(n, name)
        treffer = peak_time(n)
        gesetzt = []
        for o, t, d, nm, ist_zustand in items:
            c = o.get_class().get_name()
            if not (ist_zustand or "TraceDamage" in c) or "ContinueAttack" in c:
                continue
            t2 = treffer if "TraceDamage" in c else max(0.0, min(t * k, Ln - 0.01))
            if ist_zustand:
                AL.add_animation_notify_state_event_object(n, t2, min(max(d * k, 0.01), Ln - t2), o, "AshKampf")
            else:
                AL.add_animation_notify_event_object(n, t2, o, "AshKampf")
            gesetzt.append((c.replace("BP_Notify", "").replace("_C", ""), round(t2, 2)))
        if not any("TraceDamage" in g[0] for g in gesetzt):
            # 25.10.: der 0,38-s-Konter (Hand-to-Hand C3) nahm das kopierte Marken-Objekt still nicht an -> Marke neu aus der Klasse
            tr = next((o_ for o_, *_ in items if "TraceDamage" in o_.get_class().get_name()), None)
            if tr and AL.add_animation_notify_event(n, "AshKampf", treffer, tr.get_class()):
                gesetzt.append(("TraceDamage(neu)", round(treffer, 2)))
        n.modify()
        eal.save_loaded_asset(n, only_if_is_dirty=False)
        fertig.append((rolle, round(Ln, 2), round(treffer, 2), len(gesetzt)))
    print(TAG, "marken (Rolle, Länge, Treffer, Marken)", fertig)

# ---- Task 2: Werte von AC_AshKampf (Rollen 1..10, Index 0 = frei) – Fenster aus der Länge der Schlag-Animation
ROLLEN = ["", "L1", "L2", "L3", "L4", "H0", "H1", "H2", "H3", "Lauf", "Konter", "B1", "B2", "B3", "B4", "B5", "S1", "S2", "S3"]   # 11..15 Bogen-Schlag, 16..18 Schuss-Kombo
exec(open("G:/Game/Tools/ash_tables/schaden_csv.py", encoding="utf-8").read())   # Kapitel 8: Zahlen aus ash_schaden.csv
FAKTOR = schaden_gruppe("Faust", "Faktor_")   # B: Bogen-Schlag schwach, schafft Abstand; B4/B5 hart     # Schadens-Faktor (Task 3)
AUSDAUER = {"L": 8.0, "H": 15.0, "Lauf": 10.0, "Konter": 0.0, "B": 6.0, "B4": 10.0, "B5": 10.0, "S": 4.0}
WEITER_AB, ABBRUCH_AB = 0.55, 0.60   # Weiter-Fenster = letzte 45 %, Abbruch-Punkt (Rolle) = 60 % der Schlag-Länge
WEITER_AB_BOGEN, ABBRUCH_AB_BOGEN = 0.40, 0.45   # gilt für B- und S-Rollen (Abbruch); Weiter-Fenster der S-Rollen siehe WEITER_AB_SCHUSS
WEITER_AB_SCHUSS = 0.20   # Paket-Abgleich 19.10. abends: Range Combo wechselt bei isAttack und „Time Remaining (ratio) < 0,8“, also ab 20 % des Clips (0,5 s); Ausstieg nach dem dritten ab 50 %   # Bogen-Schläge: langer Ausklang in den Mocap-Animationen -> früher weiter/abbrechen (17.10.)
SCHRITT_CM = {"L": 30.0, "H": 70.0, "Lauf": 330.0, "Konter": 30.0, "B": 40.0, "B4": 40.0, "B5": 120.0, "S": 41.0}   # S: Paket-Wurzelweg (Attack_10/13 = 0, Attack_14 = 41 cm, voll wie im Paket; Abgleich 19.10. abends)   # B5 = Salto (Attack_09_RM2) darf weiter springen   # Lauf 120 -> 330: S7even 14.10. „im Sprint weiter, mehr Wumms“, dann „mach mal 3,5 m“ (im Spiel ca. 20 cm Schwung dazu)
KAMPF = "/Game/Ash/Systems/Combat/AC_AshKampf"


def art(rolle):
    return rolle if rolle in FAKTOR else rolle[0]


def weiter_ab(rolle):
    return WEITER_AB_SCHUSS if rolle[:1] == "S" else WEITER_AB_BOGEN if rolle[:1] == "B" else WEITER_AB


if PART == "werte":
    # Schwert Teil 2 (23.10.): dieser Teil schreibt die Felder nur bis Rolle 18 -> danach schwert_kampf.py werte (Rollen 19..25) wiederholen
    dt = unreal.load_asset(DT_PLAYER)
    bp = unreal.load_asset(KAMPF)
    cdo = unreal.get_default_object(bp.generated_class())
    # Spieldauer = Animationslänge / SCHLAG_RATE (die Zeilen spielen langsamer; Fenster und Abbruch-Punkt in echten Sekunden)
    laenge = [0.0] + [(unreal.load_asset(mh(A[r])).get_play_length() - EINSTIEG.get(r, 0.0)) / rate(r) for r in ROLLEN[1:]]
    cdo.set_editor_property("Zeilen", [unreal.DataTableRowHandle(data_table=dt, row_name=f"Faust_{r}" if r else "None") for r in ROLLEN])
    cdo.set_editor_property("WeiterVon", [L * weiter_ab(r) for L, r in zip(laenge, ROLLEN)])
    cdo.set_editor_property("WeiterBis", laenge)
    cdo.set_editor_property("Abbruch", [L * (ABBRUCH_AB_BOGEN if r[:1] in ("B", "S") else ABBRUCH_AB) for L, r in zip(laenge, ROLLEN)])
    cdo.set_editor_property("Faktor", [1.0] + [FAKTOR[art(r)] for r in ROLLEN[1:]])
    cdo.set_editor_property("Ausdauer", [0.0] + [AUSDAUER[art(r)] for r in ROLLEN[1:]])
    # Handtest 14.10. („bewegt sich beim Schlagen vor“): Root Motion an (sonst läuft das Modell aus der Kapsel vor und springt
    # zurück) und Wurzelweg nach vorn auf SCHRITT_CM gestaucht (S7even: „echter Schritt, gekürzt“). Gerechnet auf die Zielweite,
    # nicht mit einem Faktor -> wiederholbar. (Laufzeit-Skala SetAnimRootMotionTranslationScale gibt es in UE 5.8 nicht als Knoten.)
    schritt = []
    for r in [r_ for r_ in ROLLEN[1:] if not NUR or r_ in NUR]:
        s_ = unreal.load_asset(mh(A[r]))
        nf = AL.get_num_frames(s_)
        keys = [AL.get_bone_pose_for_frame(s_, "root", f, False) for f in range(nf + 1)]
        t0 = keys[0].translation
        weit = max(k.translation.y - t0.y for k in keys)
        f = SCHRITT_CM[art(r)] / weit if weit > 5.0 else 1.0   # stauchen oder strecken (Lauf-Angriff 14.10. länger)
        if abs(f - 1.0) > 0.001:
            s_.get_editor_property("controller").set_bone_track_keys(
                "root", [t0 + (k.translation - t0) * f for k in keys], [k.rotation for k in keys], [k.scale3d for k in keys], True)
            AL.set_bone_compression_settings(s_, AL.get_bone_compression_settings(s_))   # neu komprimieren, sonst spielt das Spiel die alten Daten
        s_.set_editor_property("enable_root_motion", True)
        s_.set_editor_property("force_root_lock", False)
        s_.modify()
        eal.save_loaded_asset(s_, only_if_is_dirty=False)
        schritt.append((r, round(weit), round(weit * f)))
    print(TAG, "Schritt (Rolle, Wurzelweg vorher, jetzt cm)", schritt)
    cdo.set_editor_property("SprintTempo", 560.0)   # Joggen 515 (Obergrenze), Sprint 721 – Lauf-Angriff schon beim Beschleunigen
    cdo.set_editor_property("AshSchadenFaktor", 1.0)
    cdo.set_editor_property("KonterDauer", 1.0)      # Task 4: Konter-Fenster nach einer Parade (s)
    # Handtest 14.10.: ab ObenTempo (cm/s) spielen leichte Schläge/Konter nur auf dem Oberkörper (Zeile Faust_<Rolle>_Oben)
    cdo.set_editor_property("ZeilenOben", [unreal.DataTableRowHandle(data_table=dt, row_name=(f"Faust_{r}_Oben" if r in OBEN_ALLE else f"Faust_{r}") if r else "None") for r in ROLLEN])
    cdo.set_editor_property("ObenTempo", 150.0)
    cdo.set_editor_property("BlockAnim", unreal.load_asset(mh(A["Block"])))   # Task 4: Oberkörper-Schleife beim Faust-Block
    cdo.set_editor_property("HaltungAnim", unreal.load_asset(mh(A["Haltung"])))   # Task 5: Kampfhaltung (nur Arme, Variante 4 vom 14.10.)
    for feld in ("BlockAnimFaust", "HaltungAnimFaust"):   # 25.10.: KameraTick wählt je Waffe aus diesen Feldern (add_kampf.mjs schwert); schwert_kampf.py füllt sie nur, wenn leer
        try:
            cdo.set_editor_property(feld, cdo.get_editor_property(feld[:-5]))
        except Exception as e:
            print(TAG, "Hinweis:", feld, "fehlt noch", e)
    cdo.set_editor_property("HaltungDauer", 8.0)
    # Drehen auf der Stelle (14.10.): Zeilen in der Reihenfolge L45 R45 L90 R90 180, Länge je Dreh-Schritt, Grenze 60°
    cdo.set_editor_property("DrehZeilen", [unreal.DataTableRowHandle(data_table=dt, row_name=f"Faust_Drehen_{d}") for d in DREH_ZEILEN])
    cdo.set_editor_property("DrehLaenge", [unreal.load_asset(f"{ZIEL}/{neu(n + chr(95) + chr(77) + chr(72))}").get_play_length() for n in DREH_ZEILEN.values()])
    cdo.set_editor_property("DrehAb", 60.0)
    cdo.set_editor_property("BogenDrehAb", 45.0)   # S7even 19.10. abends: mit Bogen im Stand früher mitdrehen (Dreh-Schritt 90° ab 45° statt 60°)   # Task 5: so lange nach dem letzten Schlag/Block bleibt die Kampfhaltung (s)
    # Task 4: Block-Treffer ohne Waffe (ESRPG HitBlocked spielt BlockHitReactionAnims[Stance]; COMMON fehlte)
    fig = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    fcdo = unreal.get_default_object(fig.generated_class())
    m = fcdo.get_editor_property("BlockHitReactionAnims")
    E = type(next(iter(m.keys())))   # Blueprint-Aufzählung E_Stance (nicht als unreal.E_Stance erreichbar)
    m[E.COMMON] = unreal.DataTableRowHandle(data_table=dt, row_name="Faust_BlockTreffer")
    fcdo.set_editor_property("BlockHitReactionAnims", m)
    unreal.BlueprintEditorLibrary.compile_blueprint(fig)
    fig.modify()
    eal.save_loaded_asset(fig, only_if_is_dirty=False)
    print(TAG, "Block-Treffer ohne Waffe:", str(unreal.get_default_object(fig.generated_class()).get_editor_property("BlockHitReactionAnims")[E.COMMON].row_name))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    gespeichert = [eal.save_loaded_asset(unreal.load_asset(a), only_if_is_dirty=False) for a in (KAMPF, "/Game/Ash/Systems/Combat/AC_AshDodge")]
    cdo = unreal.get_default_object(bp.generated_class())
    print(TAG, "werte", gespeichert, [(r, round(L, 2)) for r, L in zip(ROLLEN[1:], laenge[1:])],
          "Zeilen", [str(h.row_name) for h in cdo.get_editor_property("Zeilen")][1:3], "Faktor", list(cdo.get_editor_property("Faktor")))

if PART == "einstieg":
    # Bogen-Schläge gezielt: Startpunkt (EINSTIEG), Einblenden (BOGEN_EIN), Oberkörper-Fassungen fürs Laufen (OBEN_BOGEN: Kopien *_Oben,
    # Zeilen Faust_B*_Oben, ZeilenOben) und die Fenster – ohne „werte“ (schreibt Wurzel-Spuren und Figur neu) und ohne „zeilen“ (baut alle
    # Faust-Zeilen neu). Rechnung wie dort; nach einem „zeilen“-Lauf diesen Teil wiederholen.
    dt, rows = dt_rows()
    namen = [x[0] for x in rows]
    for rolle in OBEN_BOGEN:
        # Oberkörper-Kopie wie bei den Faust-Schlägen (zeilen): ohne Root Motion, Wurzel gesperrt; Zeile = Ganzkörper-Zeile im Kanal UpperBody
        ziel = oben(A[rolle])
        if not eal.does_asset_exist(ziel):
            eal.duplicate_asset(mh(A[rolle]), ziel)
        k = unreal.load_asset(ziel)
        k.set_editor_property("enable_root_motion", False)
        k.set_editor_property("force_root_lock", True)
        eal.save_loaded_asset(k, only_if_is_dirty=False)
        voll = next(x for x in rows if x[0] == f"Faust_{rolle}")
        name = ziel.split("/")[-1]
        neu_zeile = [f"Faust_{rolle}_Oben", voll[1], re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{ziel}.{name}'\"", voll[2])]
        neu_zeile[2] = re.sub(r"SlotName=\"?[A-Za-z]+\"?", 'SlotName="UpperBody"', neu_zeile[2])
        if neu_zeile[0] in namen:
            rows[namen.index(neu_zeile[0])] = neu_zeile
        else:
            rows.append(neu_zeile)
            namen.append(neu_zeile[0])
    for rolle in [r_ for r_ in ROLLEN if r_[:1] in ("B", "S")]:
        for zn in (f"Faust_{rolle}", f"Faust_{rolle}_Oben"):
            r = next(x for x in rows if x[0] == zn)
            if not zn.endswith("_Oben"):
                # Animation nach A (B3 getauscht 18.10.)
                pf = mh(A[rolle])
                r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{pf}.{pf.split('/')[-1]}'\"", r[2])
            r[2] = re.sub(r"InTimeToStartMontageAt=[0-9.]+", f"InTimeToStartMontageAt={EINSTIEG.get(rolle, 0.0):.6f}", r[2])
            r[2] = re.sub(r"BlendInTime=[0-9.]+", f"BlendInTime={BOGEN_EIN:.6f}", r[2])
            r[2] = re.sub(r"InPlayRate=[0-9.]+", f"InPlayRate={rate(rolle):.6f}", r[2])   # S-Rollen 1,0 (Paket), B-Rollen 1,3
            # BlendOutTriggerTime = Zeit vor dem Animationsende, ab der ausgeblendet wird
            L_ = unreal.load_asset(mh(A[rolle])).get_play_length()
            r[2] = re.sub(r"BlendOutTriggerTime=-?[0-9.]+", f"BlendOutTriggerTime={max(L_ - (ziel_ende(rolle) - AUSBLEND_VOR), 0.0):.6f}", r[2])
            r[2] = re.sub(r"BlendOutTime=[0-9.]+", f"BlendOutTime={AUSBLEND_VOR:.6f}", r[2])
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    bp = unreal.load_asset(KAMPF)
    cdo = unreal.get_default_object(bp.generated_class())
    von, bis, abbruch = (list(cdo.get_editor_property(n)) for n in ("WeiterVon", "WeiterBis", "Abbruch"))
    for rolle, ab in EINSTIEG.items():
        i = ROLLEN.index(rolle)
        L = (unreal.load_asset(mh(A[rolle])).get_play_length() - ab) / rate(rolle)
        # Weiter-Fenster und Abbruch wie bisher (der Treffer-Moment bleibt davor), das Fenster endet beim Ausblenden
        von[i], bis[i], abbruch[i] = L * weiter_ab(rolle), (ziel_ende(rolle) - AUSBLEND_VOR - ab) / rate(rolle), L * ABBRUCH_AB_BOGEN
        if bis[i] <= von[i] + 0.1:
            fail(f"{rolle}: Kombo-Fenster zu kurz ({von[i]:.2f}..{bis[i]:.2f})")
    for n, v in (("WeiterVon", von), ("WeiterBis", bis), ("Abbruch", abbruch)):
        cdo.set_editor_property(n, v)
    oben = list(cdo.get_editor_property("ZeilenOben"))
    for rolle in OBEN_BOGEN:
        e = OBEN_ERSATZ.get(rolle, rolle)
        oben[ROLLEN.index(rolle)] = unreal.DataTableRowHandle(data_table=dt, row_name=f"Faust_{e}_Oben" if e else f"Faust_{rolle}")
    cdo.set_editor_property("ZeilenOben", oben)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    zeile = next(x for x in dt_rows()[1] if x[0] == "Faust_B1")[2]
    print(TAG, "einstieg", eal.save_loaded_asset(bp, only_if_is_dirty=False), re.search(r"InTimeToStartMontageAt=[0-9.]+", zeile).group(0),
          "ZeilenOben", [str(h.row_name) for h in cdo.get_editor_property("ZeilenOben")][11:],
          [(r, round(von[ROLLEN.index(r)], 2), round(bis[ROLLEN.index(r)], 2)) for r in EINSTIEG])

if PART == "strg":
    # Strg = Blocken (Task 4): Ducken nur noch auf C; Tauchen (Dive) bleibt auf Strg
    s_ = unreal.InputSettings.get_input_settings()
    weg = [m for m in s_.get_editor_property("action_mappings")
           if str(m.get_editor_property("action_name")) == "Crouch" and str(m.get_editor_property("key").get_editor_property("key_name")) == "LeftControl"]
    for m in weg:
        s_.remove_action_mapping(m, True)
    s_.save_key_mappings()   # schreibt nur Saved/Config – DefaultInput.ini (Projekt, git) selbst anpassen
    ini = "G:/Game/Ash/Config/DefaultInput.ini"
    zeilen = open(ini, encoding="utf-8").read().split("\n")
    open(ini, "w", encoding="utf-8").write("\n".join(z for z in zeilen if not ('ActionName="Crouch"' in z and "Key=LeftControl)" in z)))
    print(TAG, "strg: entfernt", len(weg), "Ducken-Tasten jetzt",
          [str(m.get_editor_property("key").get_editor_property("key_name")) for m in s_.get_editor_property("action_mappings") if str(m.get_editor_property("action_name")) == "Crouch"])

if PART == "speichern":
    # nur speichern, wenn alle drei fehlerfrei kompilieren (add_kampf/add_dodge übergehen die harmlosen TRASH-Meldungen)
    bps = [unreal.load_asset(a) for a in (KAMPF, "/Game/Ash/Systems/Combat/AC_AshDodge", "/Game/Ash/Characters/Player/BP_AshPlayerCharacter",
                                          "/Game/Ash/Characters/Animations/GASP/ABP_AshPlayer_MH",
                                          "/Game/Ash/Characters/Animations/Bewegung/ABP_AshJessSchicht",   # Task 4: Jess-Schicht (AshHasItem)
                                          "/Game/EasySurvivalRPG/Blueprints/Characters/Base/BP_Character_Player")]   # Task 5: R antippen (Inputs)
    for bp in bps:
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    status = {bp.get_name(): str(bp.get_editor_property("status")) for bp in bps}
    if any("ERROR" in v for v in status.values()):
        fail(f"Kompilierfehler, nicht gespeichert: {status}")
    for bp in bps:
        print(TAG, "gespeichert", bp.get_name(), eal.save_loaded_asset(bp, only_if_is_dirty=False))


# ---- Ganzkörper-Kampfhaltung (S7even 14.10.: „beim Kampf die ganzen Animationen, Oberkörper und Beine“): Kampf-Gehen/-Laufen in
# 8 Richtungen aus dem Fight Animations Pack -> BS_Ash_Fist_Combat (Richtung -180..180, Tempo 0..600; Stand = A_Idle_Active)
RICHTUNG = {"F": "F", "FL": "F_L", "FR": "F_R", "L": "L", "R": "R", "BL": "B_L", "BR": "B_R", "B": "B"}
BEW_QUELLE = {"Gehen": V + "/Animations/Base/Walk/A_Move_", "Laufen": V + "/Animations/Base/Run/A_Run_"}
BEW_TEMPO = {"Gehen": 206.0, "Laufen": 515.0}   # Spiel-Tempo (Geh-Taste Y / Joggen) – Proben laufen mit rate = Spiel-Tempo / Animations-Tempo


def bew_mh(gang, d):
    return f"{ZIEL}/{BEW_QUELLE[gang].split('/')[-1]}{RICHTUNG[d]}_MH"


def wurzel_weg(s_):
    # waagerechter Wurzelweg je Sekunde und Richtung (Grad, 0 = vorn); MetaHuman: vorn = +Y
    import math
    L = s_.get_play_length()
    a = AL.get_bone_pose_for_time(s_, "root", 0.0, False).translation
    e = AL.get_bone_pose_for_time(s_, "root", L, False).translation
    dx, dy = e.x - a.x, e.y - a.y
    return math.hypot(dx, dy) / L, math.degrees(math.atan2(dx, dy))


if PART == "bewegung_umrechnen":
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    reg.scan_paths_synchronous([V], True)
    data = [reg.get_assets_by_package_name(BEW_QUELLE[g] + RICHTUNG[d])[0] for g in BEW_QUELLE for d in RICHTUNG
            if not eal.does_asset_exist(bew_mh(g, d))]
    if data:
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, unreal.load_asset(V + "/Mannequin/Character/Mesh/SK_Mannequin"),
            unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"), unreal.load_asset(RTG), "", "", "", "_MH", ZIEL, False, False, True)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    out = []
    for g in BEW_QUELLE:
        for d in RICHTUNG:
            s_ = unreal.load_asset(bew_mh(g, d))
            v, w = wurzel_weg(s_)
            s_.set_editor_property("enable_root_motion", False)
            s_.set_editor_property("force_root_lock", True)   # Schleife auf der Stelle, das Tempo macht die Kapsel
            eal.save_loaded_asset(s_, only_if_is_dirty=True)
            out.append((g, d, round(v), round(w)))
    print(TAG, "bewegung_umrechnen (Gang, Richtung, cm/s, Grad)", out)

BS_KAMPF = f"{ZIEL}/BS_Ash_Fist_Combat"
BS_WINKEL = {"F": 0.0, "FL": -45.0, "FR": 45.0, "L": -90.0, "R": 90.0, "BL": -135.0, "BR": 135.0, "B": 180.0}   # wie CalculateDirection: rechts +

if PART == "bewegung_bs":
    at = unreal.AssetToolsHelpers.get_asset_tools()
    sk = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh").get_editor_property("skeleton")

    def probe(anim, x, y, rate=1.0):
        s_ = unreal.BlendSample()
        s_.set_editor_property("animation", anim)
        s_.set_editor_property("sample_value", unreal.Vector(x, y, 0.0))
        s_.set_editor_property("rate_scale", rate)
        return s_

    bs = unreal.load_asset(BS_KAMPF)
    if not bs:
        f = unreal.BlendSpaceFactoryNew()
        f.set_editor_property("target_skeleton", sk)
        bs = at.create_asset(BS_KAMPF.split("/")[-1], ZIEL, unreal.BlendSpace, f)
    ps = list(bs.get_editor_property("blend_parameters"))
    for i, (dn, lo, hi, g) in enumerate((("Direction", -180.0, 180.0, 8), ("Speed", 0.0, 600.0, 12))):
        ps[i].set_editor_property("display_name", dn)
        ps[i].set_editor_property("min", lo)
        ps[i].set_editor_property("max", hi)
        ps[i].set_editor_property("grid_num", g)
    bs.set_editor_property("blend_parameters", ps)
    # Stand: aufrechte Fassung (idle_aufrecht, S7even 14.10.), sonst das Original
    idle = unreal.load_asset(f"{ZIEL}/A_Ash_Fist_Idle_Upright") or unreal.load_asset(mh(A["Haltung"]))
    smp = [probe(idle, x, 0.0) for x in (-180.0, -90.0, 0.0, 90.0, 180.0)]
    raten = []
    for g in BEW_QUELLE:
        for d in RICHTUNG:
            a_ = unreal.load_asset(bew_mh(g, d))

            L = a_.get_play_length()
            r0 = AL.get_bone_pose_for_time(a_, "root", 0.0, False).translation
            r1 = AL.get_bone_pose_for_time(a_, "root", L, False).translation
            tempo = ((r1.x - r0.x) ** 2 + (r1.y - r0.y) ** 2) ** 0.5 / L
            rate = round(BEW_TEMPO[g] / tempo, 3) if tempo > 10.0 else 1.0
            smp.append(probe(a_, BS_WINKEL[d], BEW_TEMPO[g], rate))
            if d == "B":
                smp.append(probe(a_, -180.0, BEW_TEMPO[g], rate))
            raten.append((g, d, rate))
    bs.set_editor_property("sample_data", smp)
    bs.modify()
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bs])   # Raster-Tabelle rechnet nur der Blend-Space-Editor (Falle 12.10.)
    eal.save_loaded_asset(bs, only_if_is_dirty=False)
    print(TAG, "bewegung_bs", len(smp), "Proben, Raten", raten)

# ---- Drehen auf der Stelle in der Kampfhaltung (S7even 14.10.: „turn in place fehlt“): Fight-Pack A_Rotate45/90/180
DREH = ["A_Rotate45_L", "A_Rotate45_R", "A_Rotate90_L", "A_Rotate90_R", "A_Rotate180_R", "A_Rotate"]


def wurzel_dreh(s_):
    # Gier-Drehung des Wurzelknochens über die ganze Animation (Grad; Vorzeichen wie die Animation)
    L = s_.get_play_length()
    a = AL.get_bone_pose_for_time(s_, "root", 0.0, False).rotation.rotator().yaw
    e = AL.get_bone_pose_for_time(s_, "root", L, False).rotation.rotator().yaw
    return (e - a + 540.0) % 360.0 - 180.0


if PART == "drehen_umrechnen":
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    reg.scan_paths_synchronous([V], True)
    data = [reg.get_assets_by_package_name(f"{V}/Animations/Base/{n}")[0] for n in DREH if not eal.does_asset_exist(f"{ZIEL}/{n}_MH")]
    if data:
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, unreal.load_asset(V + "/Mannequin/Character/Mesh/SK_Mannequin"),
            unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"), unreal.load_asset(RTG), "", "", "", "_MH", ZIEL, False, False, True)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    out = []
    for n in DREH:
        s_ = unreal.load_asset(f"{ZIEL}/{n}_MH")
        s_.set_editor_property("enable_root_motion", True)   # die Drehung der Wurzel dreht die Kapsel
        s_.set_editor_property("force_root_lock", False)
        eal.save_loaded_asset(s_, only_if_is_dirty=True)
        q = unreal.load_asset(f"{V}/Animations/Base/{n}")
        out.append((n, round(s_.get_play_length(), 2), "MH", round(wurzel_dreh(s_)), "Quelle", round(wurzel_dreh(q)),
                    "Weg", round(wurzel_weg(s_)[0] * s_.get_play_length())))
    print(TAG, "drehen_umrechnen (Name, Länge, Gier MH, Gier Quelle, Wurzelweg cm)", out)

# ---- Kampf-Stand aufrechter (S7even 14.10.: „kannst du ihn etwas aufrechter machen?“): Kopie A_Ash_Fist_Idle_Upright, Wirbelsäule ab
# spine_01 um GRAD nach hinten (über alle Bilder gleich), Hals gleicht 80 % aus (Blick bleibt vorn). Immer vom Original gerechnet.
IDLE_AUFRECHT = f"{ZIEL}/A_Ash_Fist_Idle_Upright"


def kette_rot(seq, bone, f):
    # Drehung des Knochens im Komponenten-Raum (Wurzel -> Knochen)
    xf = unreal.Transform()
    for b_ in [b for b in reversed(list(AL.find_bone_path_to_root(seq, bone)))]:
        xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_frame(seq, b_, f, False), xf)
    return xf


if PART == "idle_aufrecht":
    grad = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
    quelle = unreal.load_asset(mh(A["Haltung"]))
    if not eal.does_asset_exist(IDLE_AUFRECHT):
        eal.duplicate_asset(mh(A["Haltung"]), IDLE_AUFRECHT)
    ziel = unreal.load_asset(IDLE_AUFRECHT)
    ziel.set_editor_property("rate_scale", quelle.get_editor_property("rate_scale"))
    nf = AL.get_num_frames(quelle)
    R = unreal.Rotator(roll=grad, pitch=0.0, yaw=0.0).quaternion()          # um die Querachse (X) – Vorzeichen per Kopf-Messung geprüft
    R2 = unreal.Rotator(roll=-0.8 * grad, pitch=0.0, yaw=0.0).quaternion()
    neu = {"spine_01": [], "neck_01": []}
    for f in range(nf + 1):
        Ls = AL.get_bone_pose_for_frame(quelle, "spine_01", f, False)
        Ps = kette_rot(quelle, "pelvis", f).rotation
        Ln = AL.get_bone_pose_for_frame(quelle, "neck_01", f, False)
        Pn = kette_rot(quelle, "spine_05", f).rotation
        # neu lokal = Eltern^-1 * R * Eltern * lokal (Drehung im Komponenten-Raum um den eigenen Gelenkpunkt)
        neu["spine_01"].append(Ps.inversed() * R * Ps * Ls.rotation)
        Pn2 = R * Pn   # Eltern des Halses haben sich mitgedreht
        neu["neck_01"].append(Pn2.inversed() * R2 * Pn2 * Ln.rotation)
    for k, rots in neu.items():
        keys = [AL.get_bone_pose_for_frame(quelle, k, f, False) for f in range(nf + 1)]
        ziel.get_editor_property("controller").set_bone_track_keys(k, [x.translation for x in keys], rots, [x.scale3d for x in keys], True)
    AL.set_bone_compression_settings(ziel, AL.get_bone_compression_settings(ziel))
    ziel.modify()
    eal.save_loaded_asset(ziel, only_if_is_dirty=False)
    k0, k1 = kette_rot(quelle, "head", 0).translation, kette_rot(ziel, "head", 0).translation
    print(TAG, f"idle_aufrecht {grad}°: Kopf vorher y {k0.y:.1f} z {k0.z:.1f} -> nachher y {k1.y:.1f} z {k1.z:.1f} (vorn = +y)")
    # in die fünf Stand-Punkte des Bewegungssatzes eintragen (Raten der Punkte bleiben)
    bs = unreal.load_asset(BS_KAMPF)
    smp = list(bs.get_editor_property("sample_data"))
    for x in smp:
        if x.get_editor_property("sample_value").y < 1.0:
            x.set_editor_property("animation", ziel)
    bs.set_editor_property("sample_data", smp)
    bs.modify()
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bs])
    eal.save_loaded_asset(bs, only_if_is_dirty=False)
    print(TAG, "idle_aufrecht: Stand-Punkte ->", ziel.get_name())

if PART == "stand":
    # 25.10.: die fünf Stand-Punkte des Kampf-Bewegungssatzes auf die Kampfhaltung aus kampf_auswahl.txt (Hand-to-Hand Idle), ohne
    # Aufricht-Kopie (A_Ash_Fist_Idle_Upright gehörte zum alten Fight-Animations-Stehen). Blend-Space-Falle: erst öffnen, dann wirkt es.
    bs = unreal.load_asset(BS_KAMPF)
    ziel = unreal.load_asset(mh(A["Haltung"]))
    smp = list(bs.get_editor_property("sample_data"))
    for x in smp:
        if x.get_editor_property("sample_value").y < 1.0:
            x.set_editor_property("animation", ziel)
    bs.set_editor_property("sample_data", smp)
    bs.modify()
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bs])
    eal.save_loaded_asset(bs, only_if_is_dirty=False)
    print(TAG, "stand: Stand-Punkte ->", ziel.get_name())

# ---- Rollen in 8 Richtungen (S7even 14.10.: „rückwärts rollen buggt, andere Animation, in alle Richtungen“ -> Survival-Pack-Rollen)
# Reihenfolge = AC_AshDodge.DodgeDir: 0 vorn, 1 zurück, 2 links, 3 rechts, 4 vorn-links, 5 vorn-rechts, 6 hinten-links, 7 hinten-rechts.
# Gemessen 14.10.: alle 1,28 s, 301 cm, keine Wurzel-Drehung; „BL“ rollt gerade zurück (über die linke Schulter).
ROLL_MH = "/Game/Ash/Characters/Animations/Bewegung/MH"
ROLL_RICHTUNG = [("F", "F"), ("B", "BL"), ("L", "L"), ("R", "R"), ("FL", "L_45"), ("FR", "R_45"), ("BL", "BL_45"), ("BR", "BR_45")]
ROLL_WEITE = 1.5   # wie die bisherige Rolle (bewegung_setup.py ROLLE_WEITE, Handtest 12.10.)

def ausweich_kopien(art, richtungen, weite, rate, zeile_fn, feld):
    # Kopien AS_BH_<art>_<n>_Seq_Ash_MH (Wurzelweg x weite vom Original), Zeilen nach Vorlage Ash_Dodge_Roll (Tempo rate),
    # Griffe in AC_AshDodge.<feld> (Reihenfolge = DodgeDir 0..7)
    dt, rows = dt_rows()
    vorlage = next(r for r in rows if r[0] == "Ash_Dodge_Roll")   # Ein-/Ausblenden der bisherigen Rolle übernehmen
    namen = [r[0] for r in rows]
    griffe, fertig = [], []
    for d, n in richtungen:
        quelle, kopie = f"{ROLL_MH}/AS_BH_{art}_{n}_Seq_MH", f"{ROLL_MH}/AS_BH_{art}_{n}_Seq_Ash_MH"
        if not eal.does_asset_exist(kopie):
            eal.duplicate_asset(quelle, kopie)
        rb, rn = unreal.load_asset(quelle), unreal.load_asset(kopie)
        nf = AL.get_num_frames(rb)
        keys = [AL.get_bone_pose_for_frame(rb, "root", f, False) for f in range(nf + 1)]
        rn.get_editor_property("controller").set_bone_track_keys("root", [k.translation * weite for k in keys], [k.rotation for k in keys], [k.scale3d for k in keys], True)
        AL.set_bone_compression_settings(rn, AL.get_bone_compression_settings(rn))
        rn.set_editor_property("enable_root_motion", True)
        rn.modify()
        eal.save_loaded_asset(rn, only_if_is_dirty=False)
        zeile = zeile_fn(d)
        r = [zeile] + list(vorlage[1:])
        name = kopie.split("/")[-1]
        r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{kopie}.{name}'\"", r[2])
        if rate:
            r[2] = re.sub(r"InPlayRate=[0-9.]+", f"InPlayRate={rate:.6f}", r[2])
        if zeile in namen:
            rows[namen.index(zeile)] = r
        else:
            rows.append(r)
            namen.append(zeile)
        griffe.append(unreal.DataTableRowHandle(data_table=dt, row_name=zeile))
        fertig.append((d, n))
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    dg = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshDodge")
    cdo = unreal.get_default_object(dg.generated_class())
    cdo.set_editor_property(feld, griffe)
    return dg, fertig


if PART == "rollen":
    dg, fertig = ausweich_kopien("Roll", ROLL_RICHTUNG, ROLL_WEITE, None, lambda d: "Ash_Dodge_Roll" if d == "F" else f"Ash_Dodge_Roll_{d}", "DodgeAnims")
    unreal.BlueprintEditorLibrary.compile_blueprint(dg)
    dg.modify()
    eal.save_loaded_asset(dg, only_if_is_dirty=False)
    cdo = unreal.get_default_object(dg.generated_class())
    print(TAG, "rollen", fertig, "DodgeAnims", [str(h.row_name) for h in cdo.get_editor_property("DodgeAnims")])

# ---- Kurzer Ausweichschritt (S7even 15.10., Liste A2): Survival-Pack „Dodge“ – Alt kurz tippen (sonst halten = Rolle; AC_AshDodge.AltLos).
# Gemessen 15.10.: alle 1,17 s, 250 cm, keine Wurzel-Drehung; FL/FR beide gerade vorn, BL/BR beide gerade zurück.
SCHRITT_RICHTUNG = [("F", "FL"), ("B", "BL"), ("L", "L"), ("R", "R"), ("FL", "L_45"), ("FR", "R_45"), ("BL", "BL_45"), ("BR", "BR_45")]
SCHRITT_WEITE, SCHRITT_TEMPO = 0.6, 1.4    # 150 cm, ~0,84 s
SCHRITT_SEKUNDEN, SCHRITT_KOSTEN = 0.45, 10.0   # Ende (Weg nach 0,42 s fertig, dann Animation ausblenden), Ausdauer (Rolle 20)
ALT_HALTEN = 0.2   # S7even 15.10.: Alt kurz tippen = Schritt, länger halten = Rolle (überall)
if PART == "schritte_kampf":
    dg, fertig = ausweich_kopien("Dodge", SCHRITT_RICHTUNG, SCHRITT_WEITE, SCHRITT_TEMPO, lambda d: f"Ash_Kampf_Schritt_{d}", "SchrittAnims")
    cdo = unreal.get_default_object(dg.generated_class())
    cdo.set_editor_property("SchrittSekunden", SCHRITT_SEKUNDEN)
    cdo.set_editor_property("SchrittKosten", SCHRITT_KOSTEN)
    cdo.set_editor_property("AltHaltenSek", ALT_HALTEN)
    unreal.BlueprintEditorLibrary.compile_blueprint(dg)
    dg.modify()
    eal.save_loaded_asset(dg, only_if_is_dirty=False)
    cdo = unreal.get_default_object(dg.generated_class())
    print(TAG, "schritte", fertig, [str(h.row_name) for h in cdo.get_editor_property("SchrittAnims")], cdo.get_editor_property("SchrittSekunden"), cdo.get_editor_property("SchrittKosten"))

# ---- Treffer-Reaktion je Richtung bei Banditen (S7even 15.10., Liste A3): Zeilen Gegner_Treffer_F/B/L/R mit den Jess-Kopien der
# Survival-Pack-Treffer (bewegung_setup.py treffer_jess); Format wie ESRPGs HitReaction_Default (Kanal, Ein-/Ausblenden).
# Der Treffer-Haken (BFL_AshWorld.AshTrefferRichtung) stellt beim Banditen DefaultHitReactionAnim je Schlagrichtung um.
if PART == "gegner_treffer":
    dt, rows = dt_rows()
    esrpg = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Animations_Player")
    e_rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(esrpg))))
    if e_rows[0][1:] != rows[0][1:]:
        raise RuntimeError(f"{TAG}: Spalten unterschiedlich {e_rows[0]} / {rows[0]}")
    vorlage = next(r for r in e_rows if r[0] == "HitReaction_Default")
    namen = [r[0] for r in rows]
    J = "/Game/Ash/Characters/Animations/Bewegung/Jess"
    for d in "FBLR":
        n = f"AS_BH_Hurt_Light_{d}_Seq_Jess"
        r = [f"Gegner_Treffer_{d}"] + list(vorlage[1:])
        r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{J}/{n}.{n}'\"", r[2])
        # S7even 15.10. „kein Unterschied“: die Richtung steckt im Stolpern des ganzen Körpers (Wurzelweg 45–70 cm), der
        # Oberkörper-Kanal Shooting der Vorlage schluckt es -> Ganzkörper DefaultSlot mit Wurzelbewegung (wie Hinrichtungen)
        r[2] = r[2].replace('SlotName="Shooting"', 'SlotName="DefaultSlot"')
        if r[0] in namen:
            rows[namen.index(r[0])] = r
        else:
            rows.append(r)
            namen.append(r[0])
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "gegner_treffer", [r for r in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt) if str(r).startswith("Gegner_Treffer")], vorlage[2][:120])


# ---- Liste A4 (S7even 15.10.): Schwung-Ton – Luftzug (Realistic Sword Sound Effects, Swoosh 1–6) als Ton-Marke kurz vor dem
# Schwung-Moment jeder Schlag-Animation (Spur AshTon). Montagen laufen auf allen Rechnern -> alle hören es. Fäuste leiser/höher
# als ein Schwert. Auch die _Oben-Kopien (Laufen). Wiederholbar. Stimme (Anstrengung/Schmerz/Tod): add_kampf.mjs stimme.
SCHWUNG = "/Game/Vendor/RealisticSwordSoundEffects/Cues/Sword_Swoosh/Swoosh_{}_Cue"
SCHWUNG_LAUT, SCHWUNG_HOEHE, SCHWUNG_VOR = 0.45, 1.2, 0.1   # Lautstärke, Tonhöhe, s vor dem Schwung-Moment
if PART == "schwung":
    A = auswahl()
    fertig = []
    for k, rolle in enumerate(SCHLAEGE):
        for pfad in [mh(A[rolle])] + ([oben(A[rolle])] if rolle in OBEN_ALLE else []):
            n = unreal.load_asset(pfad)
            if "AshTon" in [str(t) for t in AL.get_animation_notify_track_names(n)]:
                AL.remove_animation_notify_events_by_track(n, "AshTon")
            else:
                AL.add_animation_notify_track(n, "AshTon")
            t = max(0.0, peak_time(n) - SCHWUNG_VOR)
            no = AL.add_animation_notify_event(n, "AshTon", t, unreal.AnimNotify_PlaySound)
            no.set_editor_property("sound", unreal.load_asset(SCHWUNG.format(k % 6 + 1)))
            no.set_editor_property("volume_multiplier", SCHWUNG_LAUT * (1.3 if rolle.startswith("H") or rolle in ("Lauf", "Konter") else 1.0))
            no.set_editor_property("pitch_multiplier", SCHWUNG_HOEHE)
            n.modify()
            eal.save_loaded_asset(n, only_if_is_dirty=False)
            fertig.append((n.get_name().replace("_Seq_MH", ""), round(t, 2)))
    print(TAG, "schwung", len(fertig), fertig)

