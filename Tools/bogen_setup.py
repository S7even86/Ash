# Bogen-Kapitel (Plan docs/superpowers/plans/2026-10-17-bogen-kapitel.md): Werte, Assets, Speichern rund um AC_AshBogen / BP_AshPfeil.
# Logik schreibt Tools/add_bogen.mjs (DSL kompiliert nur -> danach immer Teil „speichern“).
# Aufruf (Ash offen, kein Play): Tools/ue_remote.py "G:/Game/Tools/bogen_setup.py <teil>" --timeout 300
#   pfeil     BP_AshPfeil anlegen (Kind von BP_AshArrowProjectile: Stecken, Bruch, Pfeilarten, richtige Art beim Aufheben – Ruling Task 3)
#   umrechnen2 Runde-2-Animationen aus Bow_MocapAnimPack auf MetaHuman (nur fehlende; Umrechner RTG_AshBogen_To_MH vom 13.10.)
#   pruefen2  Runde-2-Kopien: Wurzelweg/Becken je Animation, Force Root Lock für Schleifen auf der Stelle (Leerlauf, Betäubung-Schleife)
#   ausweichen Bogen-Ausweichen (Task 8): Kopien Bow_St/Cr_Dodge_B/L/R_Ash_MH mit eingerechnetem Wurzelweg (Original: Becken pendelt
#             nur auf der Stelle) + Zeilen Ash_Bogen_Ausweichen_<St|Cr>_<B|L|R> (Vorlage Ash_Dodge_Roll)
#   treffer   Zeilen Ash_Bogen_Treffer_<St|Cr>_<F|B|L|R> (Vorlage Ash_HitReact_F, Kanal wie dort) + Listen BogenTreffer/BogenTrefferCr an der Figur
#   drehen    Drehen auf der Stelle (Task 8): Kopien Bow_St_Idle_Turn90L/90R/180_Ash_MH mit Wurzel-Drehung (90R/180 drehen im Original nur das
#             Becken) + Zeilen Ash_Bogen_Drehen_L90/R90/180 (Vorlage Faust_Drehen_L90) + AC_AshKampf BogenDrehZeilen/BogenDrehLaenge
#   tod       Zeilen Ash_Bogen_Tod_<St|Cr>_<F|B|L|R> (Vorlage = heutige DeathDefaultAnim-Zeile) + Listen BogenTod/BogenTodCr, AshTodNormal
#   toene     Ton-Marken (Spur AshTon) in Spann-/Schuss-Animationen (TOENE): Einlegen, Sehne, Schuss, Nachschwingen – an alle Rechner mit der Montage
#   steckt    BP_AshPfeilSteckt anlegen (Task 11): Pfeil, der in einer Figur steckt (Bauteil „Mesh“ SM_AshArrow_Wood, ohne Kollision, repliziert)
#   fokus     SoundMix_AshFokus anlegen (Task 13): Fokus im Koop – Effekte/Musik leiser und dumpf (Tiefpass)
#   kopien    markenfreie Kopien der Spann-/Schuss-Animationen (ESRPG-Marken SetChargedState/CheckChargeReleasing/Shoot hätten einen
#             zweiten ESRPG-Pfeil ausgelöst; Ton-Marken bleiben)
#   zeilen    Zeilen Ash_Bogen_* in DT_AshAnimations_Player (Vorlage Charge_Start_Bow / Charge_Release_Bow, Kanal UpperBody)
#   werte     Stellknöpfe (Abschnitt WERTE) + ash_boegen.csv in AC_AshBogen schreiben
#   speichern AC_AshBogen, BP_AshPfeil, BP_AshPlayerCharacter kompilieren und speichern
import csv
import io
import os
import re
import sys
import unreal

TAG = "ASH-BOGENSETUP"
PART = sys.argv[1] if len(sys.argv) > 1 else "werte"
if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
eal = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
BOGEN = "/Game/Ash/Systems/Combat/AC_AshBogen"
PFEIL = "/Game/Ash/Items/Arrow/BP_AshPfeil"
FIGUR = "/Game/Ash/Characters/Player/BP_AshPlayerCharacter"
DT_PLAYER = "/Game/Ash/Characters/Animations/DT_AshAnimations_Player"
DT_PROJ = "/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Projectiles"

# ---- WERTE (Stellknöpfe)
MIN_SPANN = 0.25           # darunter kein Schuss, kein Pfeil verbraucht (Spec Runde 1)
TEMPO_MIN = 0.35           # Pfeil-Tempo = pfeil_tempo × (TEMPO_MIN + (1 - TEMPO_MIN) × Spann)
PFEILARTEN = ["Ammo_Arrow_Wood", "Ammo_Arrow", "Ammo_Arrow_Iron", "Ammo_Arrow_Steel"]   # Reihenfolge für Mausrad (Runde 4) und Ersatzwahl
MH = "/Game/Ash/Characters/Animations/Bewegung/MH/Bogen"
KOPIEN = {"Bow_St_Spannen_Ash_MH": "Bow_St_Spannen_MH", "Bow_St_Shoot_Light_Ash_MH": "Bow_St_Shoot_Light_MH"}
# Zeile -> (Animation, Vorlage-Zeile)
ZEILEN = {"Ash_Bogen_Leerlauf_1": ("Bow_Patrol_Act_Idle02_MH", "Charge_Start_Bow"), "Ash_Bogen_Leerlauf_2": ("Bow_Patrol_Act_Idle03_MH", "Charge_Start_Bow"),
          "Ash_Bogen_Leerlauf_3": ("Bow_Patrol_Act_Idle04_MH", "Charge_Start_Bow"), "Ash_Bogen_Leerlauf_4": ("Bow_Patrol_Act_Idle05_MH", "Charge_Start_Bow"),
          "Ash_Bogen_Spannen": ("Bow_St_Spannen_Ash_MH", "Charge_Start_Bow"),
          "Ash_Bogen_Schuss_St": ("Bow_St_Shoot_Light_Ash_MH", "Charge_Release_Bow"),
          "Ash_Bogen_Schuss_Cr": ("Bow_Cr_Shoot_Light_MH", "Charge_Release_Bow"),
          "Ash_Bogen_Schuss_Hart_St": ("Bow_St_Shoot_Hard_MH", "Charge_Release_Bow"), "Ash_Bogen_Schuss_Hart_Cr": ("Bow_Cr_Shoot_Hard_MH", "Charge_Release_Bow")}
SPANN_ZEILE = "Ash_Bogen_Spannen"
SCHUSS_ZEILE_ST = "Ash_Bogen_Schuss_St"
SCHUSS_ZEILE_CR = "Ash_Bogen_Schuss_Cr"
PFEIL_HANDLE = "Ammo_Bow_Arrow"
LEERLAUF = (8.0, 12.0)    # s im Stand mit gesenktem Bogen bis zur nächsten Leerlauf-Variante
STARK_AB = 0.9            # Runde 3: ab dieser Spannung starker Schuss (Bow_*_Shoot_Hard)
ZITTERN_AB, ZITTERN_ENDE = 4.0, 8.0   # s voll gespannt: ab 4 s Zielwackeln, nach 8 s lässt die Figur ab
ZITTERN_GRAD = 1.2        # größtes Pendeln der Zielrichtung (Grad, Gier; Neigung 70 %)
RUCK_LEICHT, RUCK_STARK = 0.3, 0.7   # Kamera-Ruck beim Loslassen (Faktor für BP_AshTrefferStoss; Faust leicht = 1,0)
STECKT = "/Game/Ash/Items/Arrow/BP_AshPfeilSteckt"
STECKT_MAX = 8            # Runde 3: höchstens so viele steckende Pfeile je Figur (älteste verschwinden)
TREFFER_CSV = "G:/Game/Tools/ash_tables/ash_pfeil_treffer.csv"   # Fläche -> Ton, Effekt, steckt (ja/nein = prallt ab)
ZEITLUPE_DAUER, ZEITLUPE_FAKTOR, ZEITLUPE_ABKLING = 1.5, 0.4, 6.0   # Task 13: allein globale Zeit 0,4 höchstens 1,5 s, dann 6 s Pause
FOKUS_MIX = "/Game/Ash/Systems/Combat/SoundMix_AshFokus"
FOKUS_LEISER = {"SL_Effect": (0.45, 1800.0), "SL_Music": (0.6, 1800.0)}   # Tonklasse -> (Lautstärke, Tiefpass Hz) im Fokus
BOW_SND = "/Game/EasySurvivalRPG/Audio/Sounds/Interactions/Ranged/Bow"
TOENE = {   # Animation -> [(Zeit s, Ton)]; Schuss-Moment 0,06 s (13.10. gemessen an der schnellsten Öffnung der Hände)
    "Bow_St_Spannen_Ash_MH": [(0.0, "String/SC_Bow_Arrow_Insert"), (0.15, "String/SC_Bow_String_Start")],
    "Bow_St_Shoot_Light_Ash_MH": [(0.06, "Shoot/SC_Bow_Shoot")],
    "Bow_Cr_Shoot_Light_MH": [(0.06, "Shoot/SC_Bow_Shoot")],
    "Bow_St_Shoot_Hard_MH": [(0.06, "Shoot/SC_Bow_Shoot"), (0.10, "Shoot/SC_Bow_Shoot_StringVibration")],
    "Bow_Cr_Shoot_Hard_MH": [(0.06, "Shoot/SC_Bow_Shoot"), (0.10, "Shoot/SC_Bow_Shoot_StringVibration")],
}       # DT_Projectiles-Zeile der Pfeile (InitialSpeed 12000, Schaden aus den Attributen des Schützen)


def fail(t):
    print(f"{TAG} FEHLER {t}")
    raise RuntimeError(t)


if PART == "pfeil":
    if not eal.does_asset_exist(PFEIL):
        parent = unreal.load_asset("/Game/Ash/Items/Arrow/BP_AshArrowProjectile").generated_class()
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", parent)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshPfeil", "/Game/Ash/Items/Arrow", None, f)
        print(TAG, "angelegt", PFEIL)
    bp = unreal.load_asset(PFEIL)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    print(TAG, "pfeil gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False))

# Runde 2 (Task 6, S7even 17.10. nachts: „so viele Animationen von Mocap Bow wie besprochen, umfangreich und flüssig“)
RUNDE2 = (["Bow_Melee01"] + [f"Bow_Melee0{i}_{k}" for i in range(2, 6) for k in ("Light", "Hard")]
          + [f"Bow_{h}_Dodge_{d}" for h in ("St", "Cr") for d in "BLR"]
          + [f"Bow_St_Hit_{k}_{d}" for k in ("Ligjt", "Hard") for d in "FBLR"] + [f"Bow_Cr_Hit_{d}" for d in "FBLR"]
          + [f"Bow_{h}_Death_{d}" for h in ("St", "Cr") for d in "FBLR"]
          + [f"Bow_{h}_Stun_{p}" for h in ("St", "Cr") for p in ("Start", "Loop", "End")]
          + [f"Bow_{h}_Idle_Turn{t}" for h in ("St", "Cr") for t in ("90L", "90R", "180")]
          + [f"Bow_{h}_Turn_Linear_90{s}" for h in ("St", "Cr") for s in "LR"]
          + ["Bow_St_Jump_Idle", "Bow_St_Jump_Walk", "Bow_St_Jump_Run", "Bow_St_to_Cr", "Bow_Cr_to_St", "Bow_Patrol_Act_to_St", "Bow_Patrol_St_to_Act"]
          + [f"Bow_{h}_PickUp_{k}" for h in ("St", "Cr") for k in ("Low", "Mid")]
          + [f"Bow_{h}_Idle0{i}" for h in ("St", "Cr") for i in (2, 3, 4)] + [f"Bow_Patrol_Act_Idle0{i}" for i in (2, 3, 4, 5)])

if PART == "umrechnen2":
    reg = unreal.AssetRegistryHelpers.get_asset_registry()
    paket = {str(a.asset_name): a for a in reg.get_assets_by_path("/Game/Vendor/Bow_MocapAnimPack/Animations", recursive=True)
             if str(a.asset_class_path.asset_name) == "AnimSequence"}
    fehlt_paket = [n for n in RUNDE2 if n not in paket]
    if fehlt_paket:
        fail(f"im Paket nicht gefunden: {fehlt_paket}")
    neu = [n for n in RUNDE2 if not eal.does_asset_exist(f"{MH}/{n}_MH")]
    print(TAG, "umrechnen2: vorhanden", len(RUNDE2) - len(neu), "neu", len(neu))
    if neu:
        bmesh = unreal.load_asset("/Game/Vendor/Bow_MocapAnimPack/Demo/Model/Mesh/Bow_Mannequin_A")
        mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
        rtg = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/RTG_AshBogen_To_MH")
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget([paket[n] for n in neu], bmesh, mh_mesh, rtg, "", "", "", "_MH", MH, False, False, True)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
        print(TAG, "umrechnen2 umgerechnet", len(res))
    doppelt = [n for n in RUNDE2 if eal.does_asset_exist(f"{MH}/{n}_MH1") or eal.does_asset_exist(f"{MH}/{n}_MH_1")]
    if doppelt:
        fail(f"Doppel-Kopien (_MH1): {doppelt}")
    print(TAG, "umrechnen2 fertig", len([n for n in RUNDE2 if eal.does_asset_exist(f"{MH}/{n}_MH")]), "von", len(RUNDE2))

if PART == "pruefen2":
    AL = unreal.AnimationLibrary

    def cs(seq, bone, t):
        xf = unreal.Transform()
        for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
            xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
        return xf
    ref = unreal.load_asset(f"{MH}/Bow_St_Idle01_MH")
    ref_z = cs(ref, "pelvis", 0.0).translation.z
    gesperrt, fehler = [], []
    for n in RUNDE2:
        seq = unreal.load_asset(f"{MH}/{n}_MH")
        L = seq.get_play_length()
        w = cs(seq, "root", L).translation - cs(seq, "root", 0.0).translation
        b0 = cs(seq, "pelvis", 0.0).translation
        schleife = "Idle0" in n or n.endswith("_Loop")
        if schleife and not seq.get_editor_property("force_root_lock"):
            seq.set_editor_property("force_root_lock", True)
            eal.save_loaded_asset(seq, only_if_is_dirty=False)
            gesperrt.append(n)
        if n.startswith("Bow_St_Idle0") and abs(b0.z - ref_z) > 8.0:
            fehler.append(f"{n}: Becken {b0.z:.0f} statt ~{ref_z:.0f}")
        print(TAG, f"pruefen2 {n}: L={L:.2f} Wurzel ({w.x:.0f},{w.y:.0f},{w.z:.0f}) Becken z {b0.z:.0f}")
    print(TAG, "pruefen2 Root Lock gesetzt", gesperrt)
    if fehler:
        fail(f"pruefen2: {fehler}")
    print(TAG, "pruefen2 OK", len(RUNDE2))

# ---- Ausweichen mit Bogen (Task 8): Weg und Zeitfenster (Anteil der Länge) des eingerechneten Wurzelwegs
AUSWEICH_WEG = {"St": 150.0, "Cr": 120.0}     # cm, wie der normale Ausweichschritt (150)
AUSWEICH_FENSTER = (0.12, 0.55)               # Beckenmessung 17.10.: größte Auslenkung bei 0,45–0,52 der Länge
AUSWEICH_RICHTUNG = {"B": (0.0, -1.0), "L": (1.0, 0.0), "R": (-1.0, 0.0)}   # MetaHuman-Raum: +Y vorn, +X links


def _glatt(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3.0 - 2.0 * x)


if PART == "ausweichen":
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    vorlage = next(r for r in rows if r[0] == "Ash_Dodge_Roll")
    fertig = []
    for h in ("St", "Cr"):
        for d, (dx, dy) in AUSWEICH_RICHTUNG.items():
            quelle, ziel = f"{MH}/Bow_{h}_Dodge_{d}_MH", f"{MH}/Bow_{h}_Dodge_{d}_Ash_MH"
            if not eal.does_asset_exist(ziel):
                eal.duplicate_asset(quelle, ziel)
            seq, orig = unreal.load_asset(ziel), unreal.load_asset(quelle)
            nf = AL.get_num_frames(orig)
            L = orig.get_play_length()
            keys = [AL.get_bone_pose_for_frame(orig, "root", f, False) for f in range(nf + 1)]   # immer vom Original (wiederholbar)
            a, b = AUSWEICH_FENSTER
            locs = []
            for f, k in enumerate(keys):
                w = _glatt(((f / max(nf, 1)) - a) / (b - a)) * AUSWEICH_WEG[h]
                locs.append(k.translation + unreal.Vector(dx * w, dy * w, 0.0))
            seq.get_editor_property("controller").set_bone_track_keys("root", locs, [k.rotation for k in keys], [k.scale3d for k in keys], True)
            AL.set_bone_compression_settings(seq, AL.get_bone_compression_settings(seq))   # neu komprimieren (Lehre kampf_setup werte)
            seq.set_editor_property("enable_root_motion", True)
            seq.set_editor_property("force_root_lock", False)
            seq.modify()
            eal.save_loaded_asset(seq, only_if_is_dirty=False)
            zeile = f"Ash_Bogen_Ausweichen_{h}_{d}"
            r = [zeile] + list(vorlage[1:])
            r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
            r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{ziel}.{ziel.split('/')[-1]}'\"", r[2])
            if zeile in namen:
                rows[namen.index(zeile)] = r
            else:
                rows.append(r)
                namen.append(zeile)
            ende = AL.get_bone_pose_for_frame(seq, "root", nf, False).translation
            fertig.append((zeile, round(L, 2), round(ende.x), round(ende.y)))
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    print(TAG, "ausweichen", eal.save_loaded_asset(dt, only_if_is_dirty=False), fertig)
    # AC_AshDodge: Wahl 0 vorn, 1 zurück, 2 links, 3 rechts, 4..7 Diagonalen (benutzt werden 1..3; Rest = zurück)
    dbp = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshDodge")
    dcdo = unreal.get_default_object(dbp.generated_class())
    for var, h in (("BogenAnims", "St"), ("BogenAnimsCr", "Cr")):
        reihe = ["B", "B", "L", "R", "B", "B", "B", "B"]
        dcdo.set_editor_property(var, [unreal.DataTableRowHandle(data_table=dt, row_name=f"Ash_Bogen_Ausweichen_{h}_{d}") for d in reihe])
    unreal.BlueprintEditorLibrary.compile_blueprint(dbp)
    dbp.modify()
    print(TAG, "AC_AshDodge Bogen-Zeilen", eal.save_loaded_asset(dbp, only_if_is_dirty=False), [str(x.row_name) for x in dcdo.get_editor_property("BogenAnims")][:4])

if PART == "treffer":
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    vorlage = next(r for r in rows if r[0] == "Ash_HitReact_F")
    QUELLE = {"St": "Bow_St_Hit_Ligjt_{d}_MH", "Cr": "Bow_Cr_Hit_{d}_MH"}
    for h in ("St", "Cr"):
        for d in "FBLR":
            anim = QUELLE[h].format(d=d)
            zeile = f"Ash_Bogen_Treffer_{h}_{d}"
            r = [zeile] + list(vorlage[1:])
            r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
            r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{MH}/{anim}.{anim}'\"", r[2])
            if zeile in namen:
                rows[namen.index(zeile)] = r
            else:
                rows.append(r)
                namen.append(zeile)
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    fig = unreal.load_asset(FIGUR)
    fcdo = unreal.get_default_object(fig.generated_class())
    for var, h in (("BogenTreffer", "St"), ("BogenTrefferCr", "Cr")):
        fcdo.set_editor_property(var, [unreal.DataTableRowHandle(data_table=dt, row_name=f"Ash_Bogen_Treffer_{h}_{d}") for d in "FBLR"])   # 0 F 1 B 2 L 3 R
    unreal.BlueprintEditorLibrary.compile_blueprint(fig)
    fig.modify()
    print(TAG, "treffer", eal.save_loaded_asset(fig, only_if_is_dirty=False), [str(x.row_name) for x in fcdo.get_editor_property("BogenTreffer")])

DREH = {"L90": "Bow_St_Idle_Turn90L", "R90": "Bow_St_Idle_Turn90R", "180": "Bow_St_Idle_Turn180"}   # Reihenfolge = AC_AshKampf.BogenDrehZeilen

if PART == "drehen":
    ML = unreal.MathLibrary
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    vorlage = next(r for r in rows if r[0] == "Faust_Drehen_L90")
    laengen, info = [], []
    for k, name in DREH.items():
        quelle, ziel = f"{MH}/{name}_MH", f"{MH}/{name}_Ash_MH"
        if not eal.does_asset_exist(ziel):
            eal.duplicate_asset(quelle, ziel)
        orig, seq = unreal.load_asset(quelle), unreal.load_asset(ziel)
        nf = AL.get_num_frames(orig)
        roots = [AL.get_bone_pose_for_frame(orig, "root", f, False) for f in range(nf + 1)]
        pelv = [AL.get_bone_pose_for_frame(orig, "pelvis", f, False) for f in range(nf + 1)]
        gier_wurzel = roots[-1].rotation.rotator().yaw - roots[0].rotation.rotator().yaw
        if abs(gier_wurzel) < 5.0:
            # Becken-Gier (Komponenten-Raum = Wurzel × Becken) auf die Wurzel übertragen, Becken dazu gegendrehen
            g0 = ML.compose_transforms(pelv[0], roots[0]).rotation.rotator().yaw
            r_loc, r_rot, p_loc, p_rot, p_sca = [], [], [], [], []
            vorher = None
            for rt, pt in zip(roots, pelv):
                cs = ML.compose_transforms(pt, rt)
                g = cs.rotation.rotator().yaw - g0
                if vorher is not None:   # Sprung über ±180 glätten
                    while g - vorher > 180.0:
                        g -= 360.0
                    while g - vorher < -180.0:
                        g += 360.0
                vorher = g
                neu_root = unreal.Transform(location=rt.translation, rotation=unreal.Rotator(roll=0.0, pitch=0.0, yaw=g), scale=rt.scale3d)
                rel = ML.make_relative_transform(cs, neu_root)
                r_loc.append(neu_root.translation); r_rot.append(neu_root.rotation)
                p_loc.append(rel.translation); p_rot.append(rel.rotation); p_sca.append(rel.scale3d)
            ctrl = seq.get_editor_property("controller")
            ctrl.set_bone_track_keys("root", r_loc, r_rot, [rt.scale3d for rt in roots], True)
            ctrl.set_bone_track_keys("pelvis", p_loc, p_rot, p_sca, True)
            AL.set_bone_compression_settings(seq, AL.get_bone_compression_settings(seq))
        seq.set_editor_property("enable_root_motion", True)
        seq.set_editor_property("force_root_lock", False)
        seq.modify()
        eal.save_loaded_asset(seq, only_if_is_dirty=False)
        end_yaw = AL.get_bone_pose_for_frame(seq, "root", AL.get_num_frames(seq), False).rotation.rotator().yaw
        laengen.append(seq.get_play_length())
        info.append((k, round(gier_wurzel), round(end_yaw)))
        zeile = f"Ash_Bogen_Drehen_{k}"
        r = [zeile] + list(vorlage[1:])
        r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
        r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{ziel}.{ziel.split('/')[-1]}'\"", r[2])
        if zeile in namen:
            rows[namen.index(zeile)] = r
        else:
            rows.append(r)
            namen.append(zeile)
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    kbp = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshKampf")
    kcdo = unreal.get_default_object(kbp.generated_class())
    kcdo.set_editor_property("BogenDrehZeilen", [unreal.DataTableRowHandle(data_table=dt, row_name=f"Ash_Bogen_Drehen_{k}") for k in DREH])
    kcdo.set_editor_property("BogenDrehLaenge", laengen)
    unreal.BlueprintEditorLibrary.compile_blueprint(kbp)
    kbp.modify()
    print(TAG, "drehen (Zeile, Wurzel-Gier vorher, Wurzel-Gier jetzt)", info, eal.save_loaded_asset(kbp, only_if_is_dirty=False))

# Trefferrichtung (0 vorn, 1 hinten, 2 links, 3 rechts) -> Fallrichtung der Bogen-Tod-Animation (Beckenmessung: Death_F fällt nach vorn)
TOD_FALL = ["B", "F", "R", "L"]

if PART == "tod":
    dt = unreal.load_asset(DT_PLAYER)
    fig = unreal.load_asset(FIGUR)
    fcdo = unreal.get_default_object(fig.generated_class())
    normal = fcdo.get_editor_property("DeathDefaultAnim")
    if str(normal.row_name).startswith("Ash_Bogen_Tod"):
        normal = fcdo.get_editor_property("AshTodNormal")   # schon umgestellt -> gemerkte normale Zeile behalten
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    vorlage = next(r for r in rows if r[0] == str(normal.row_name))
    for h in ("St", "Cr"):
        for d in "FBLR":
            anim = f"Bow_{h}_Death_{d}_MH"
            zeile = f"Ash_Bogen_Tod_{h}_{d}"
            r = [zeile] + list(vorlage[1:])
            r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
            r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{MH}/{anim}.{anim}'\"", r[2])
            if zeile in namen:
                rows[namen.index(zeile)] = r
            else:
                rows.append(r)
                namen.append(zeile)
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    fcdo.set_editor_property("AshTodNormal", normal)
    for var, h in (("BogenTod", "St"), ("BogenTodCr", "Cr")):
        fcdo.set_editor_property(var, [unreal.DataTableRowHandle(data_table=dt, row_name=f"Ash_Bogen_Tod_{h}_{TOD_FALL[w]}") for w in range(4)])
    unreal.BlueprintEditorLibrary.compile_blueprint(fig)
    fig.modify()
    print(TAG, "tod normal", str(normal.row_name), "Vorlage", vorlage[2][:120], [str(x.row_name) for x in fcdo.get_editor_property("BogenTod")],
          eal.save_loaded_asset(fig, only_if_is_dirty=False))

if PART == "toene":
    fertig = []
    for anim, liste in TOENE.items():
        seq = unreal.load_asset(f"{MH}/{anim}")
        if "AshTon" in [str(t) for t in AL.get_animation_notify_track_names(seq)]:
            AL.remove_animation_notify_events_by_track(seq, "AshTon")
        else:
            AL.add_animation_notify_track(seq, "AshTon")
        for t, ton in liste:
            n = AL.add_animation_notify_event(seq, "AshTon", t, unreal.AnimNotify_PlaySound)
            n.set_editor_property("sound", unreal.load_asset(f"{BOW_SND}/{ton}"))
        seq.modify()
        eal.save_loaded_asset(seq, only_if_is_dirty=False)
        fertig.append((anim, len(liste)))
    print(TAG, "toene", fertig)

if PART == "steckt":
    if not eal.does_asset_exist(STECKT):
        f = unreal.BlueprintFactory()
        f.set_editor_property("parent_class", unreal.Actor)
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("BP_AshPfeilSteckt", "/Game/Ash/Items/Arrow", None, f)
    bp = unreal.load_asset(STECKT)
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    def teile():
        out = []
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
            if o:
                out.append((h, o))
        return out
    if not any(o.get_name().startswith("Mesh") for _, o in teile()):
        h, fail = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=teile()[0][0], new_class=unreal.StaticMeshComponent, blueprint_context=bp))
        sds.rename_subobject(h, unreal.Text("Mesh"))
    for _, o in teile():
        if o.get_name().startswith("Mesh"):
            o.set_editor_property("static_mesh", unreal.load_asset("/Game/Ash/Items/Arrow/SM_AshArrow_Wood"))
            o.set_collision_profile_name("NoCollision")
            o.set_editor_property("cast_shadow", False)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("replicates", True)
    cdo.set_editor_property("replicate_movement", True)
    bp.modify()
    print(TAG, "steckt", eal.save_loaded_asset(bp, only_if_is_dirty=False), [o.get_name() for _, o in teile()])

if PART == "fokus":
    if not eal.does_asset_exist(FOKUS_MIX):
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("SoundMix_AshFokus", "/Game/Ash/Systems/Combat", unreal.SoundMix, unreal.SoundMixFactory())
    mix = unreal.load_asset(FOKUS_MIX)
    adj = []
    for name, (vol, lp) in FOKUS_LEISER.items():
        a = unreal.SoundClassAdjuster()
        a.set_editor_property("sound_class_object", unreal.load_asset(f"/Game/EasySurvivalRPG/Audio/SoundClasses/{name}"))
        a.set_editor_property("volume_adjuster", vol)
        a.set_editor_property("apply_to_children", True)
        try:
            a.set_editor_property("low_pass_filter_frequency", lp)
        except Exception as e:
            print(TAG, "kein Tiefpass", e)
        adj.append(a)
    mix.set_editor_property("sound_class_effects", adj)
    mix.set_editor_property("fade_in_time", 0.3)
    mix.set_editor_property("fade_out_time", 0.6)
    print(TAG, "fokus", eal.save_loaded_asset(mix, only_if_is_dirty=False))

if PART == "kopien":
    AL = unreal.AnimationLibrary
    for neu, alt in KOPIEN.items():
        ziel = f"{MH}/{neu}"
        if not eal.does_asset_exist(ziel):
            eal.duplicate_asset(f"{MH}/{alt}", ziel)
        seq = unreal.load_asset(ziel)
        weg = set()
        for e in AL.get_animation_notify_events(seq):
            obj = e.get_editor_property("notify") or e.get_editor_property("notify_state_class")
            if obj and obj.get_class().get_name().startswith("BP_"):
                weg.add(str(e.get_editor_property("notify_name")))
        for name in weg:
            AL.remove_animation_notify_events_by_name(seq, name)
        rest = [(e.get_editor_property("notify") or e.get_editor_property("notify_state_class")).get_class().get_name()
                for e in AL.get_animation_notify_events(seq) if (e.get_editor_property("notify") or e.get_editor_property("notify_state_class"))]
        print(TAG, "kopie", neu, "entfernt", sorted(weg), "bleibt", rest, eal.save_loaded_asset(seq, only_if_is_dirty=False))
        if any(r.startswith("BP_") for r in rest):
            fail(f"{neu}: ESRPG-Marken übrig {rest}")

if PART == "zeilen":
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    bk = "G:/Game/Tools/ash_tables/backup/DT_AshAnimations_Player_vor_bogen.csv"
    if not os.path.exists(bk):
        open(bk, "w", encoding="utf-8", newline="").write(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))
    namen = [r[0] for r in rows]
    for zeile, (anim, vorlage) in ZEILEN.items():
        v = next(r for r in rows if r[0] == vorlage)
        pfad = f"{MH}/{anim}"
        r = [zeile] + list(v[1:])
        r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
        r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{pfad}.{anim}'\"", r[2])
        if zeile in namen:
            rows[namen.index(zeile)] = r
        else:
            rows.append(r)
        print(TAG, "zeile", zeile, r[2][:160])
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    print(TAG, "zeilen gespeichert", eal.save_loaded_asset(dt, only_if_is_dirty=False), len(rows))

if PART == "werte":
    bp = unreal.load_asset(BOGEN)
    cdo = unreal.get_default_object(bp.generated_class())
    rows = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_boegen.csv", encoding="utf-8")))
    dt = unreal.load_asset(DT_PLAYER)
    cdo.set_editor_property("BogenNamen", [r["row"] for r in rows])
    cdo.set_editor_property("BogenSpannzeit", [float(r["spannzeit"]) for r in rows])
    cdo.set_editor_property("BogenKraft", [float(r["kraft"]) for r in rows])
    cdo.set_editor_property("BogenTempo", [float(r["pfeil_tempo"]) for r in rows])
    cdo.set_editor_property("MinSpann", MIN_SPANN)
    cdo.set_editor_property("TempoMin", TEMPO_MIN)
    cdo.set_editor_property("PfeilArten", PFEILARTEN)
    cdo.set_editor_property("SpannZeile", unreal.DataTableRowHandle(data_table=dt, row_name=SPANN_ZEILE))
    cdo.set_editor_property("SchussZeileSt", unreal.DataTableRowHandle(data_table=dt, row_name=SCHUSS_ZEILE_ST))
    cdo.set_editor_property("SchussZeileCr", unreal.DataTableRowHandle(data_table=dt, row_name=SCHUSS_ZEILE_CR))
    cdo.set_editor_property("PfeilHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset(DT_PROJ), row_name=PFEIL_HANDLE))
    cdo.set_editor_property("LeerlaufZeilen", [unreal.DataTableRowHandle(data_table=dt, row_name=f"Ash_Bogen_Leerlauf_{i}") for i in range(1, 5)])
    cdo.set_editor_property("LeerlaufVon", LEERLAUF[0])
    cdo.set_editor_property("LeerlaufBis", LEERLAUF[1])
    cdo.set_editor_property("SchussHartSt", unreal.DataTableRowHandle(data_table=dt, row_name="Ash_Bogen_Schuss_Hart_St"))
    cdo.set_editor_property("SchussHartCr", unreal.DataTableRowHandle(data_table=dt, row_name="Ash_Bogen_Schuss_Hart_Cr"))
    for k, v in (("StarkAb", STARK_AB), ("ZitternAb", ZITTERN_AB), ("ZitternEnde", ZITTERN_ENDE), ("ZitternGrad", ZITTERN_GRAD), ("RuckLeicht", RUCK_LEICHT), ("RuckStark", RUCK_STARK)):
        cdo.set_editor_property(k, v)
    # Runde 3 (Task 11) am Spieler-Pfeil (Banditen-Pfeil BP_AshArrowProjectile bleibt): Treffer-Töne/-Effekte je Fläche aus
    # ash_pfeil_treffer.csv (Metal kennt ESRPG nicht -> eigene MetalHit*), Flächen mit steckt=nein -> PrallFlaechen, Höchstzahl steckender Pfeile
    flaechen = {"Default": 0}
    for m in re.finditer(r'Type=SurfaceType(\d+),Name="(\w+)"', open("G:/Game/Ash/Config/DefaultEngine.ini", encoding="utf-8").read()):
        flaechen[m.group(2)] = int(m.group(1))
    pbp = unreal.load_asset(PFEIL)
    pcdo = unreal.get_default_object(pbp.generated_class())
    prall = []
    with open(TREFFER_CSV, encoding="utf-8") as fh:
        for z in csv.DictReader(fh):
            pcdo.set_editor_property(f"{z['flaeche']}HitSound", unreal.load_asset(z["ton"]) if z["ton"] else None)
            if z["effekt"]:
                pcdo.set_editor_property(f"{z['flaeche']}HitParticle", unreal.load_asset(z["effekt"]))
            if z["steckt"] == "nein":
                prall.append(flaechen[z["flaeche"]])
    pcdo.set_editor_property("PrallFlaechen", prall)
    pcdo.set_editor_property("SteckMax", STECKT_MAX)
    for k, v in (("ZeitlupeDauer", ZEITLUPE_DAUER), ("ZeitlupeFaktor", ZEITLUPE_FAKTOR), ("ZeitlupeAbkling", ZEITLUPE_ABKLING)):
        cdo.set_editor_property(k, v)
    unreal.BlueprintEditorLibrary.compile_blueprint(pbp)
    pbp.modify()
    print(TAG, "Pfeil-Treffer", prall, eal.save_loaded_asset(pbp, only_if_is_dirty=False))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "werte gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False), cdo.get_editor_property("BogenNamen"))
    # Bein-Variante gesenkt (bogen_fakten BEINE: a normale Bewegung, b Kampfhaltungs-Beine, c Bogen-Satz) als Standard im ABP
    fakten = {}
    exec(open("G:/Game/Tools/bogen_fakten.py", encoding="utf-8").read(), fakten)
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    acdo = unreal.get_default_object(abp.generated_class())
    acdo.set_editor_property("AshBogenBeine", {"a": 1, "b": 2, "c": 0}.get(fakten.get("BEINE") or "a", 1))
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    abp.modify()
    print(TAG, "ABP AshBogenBeine", acdo.get_editor_property("AshBogenBeine"), eal.save_loaded_asset(abp, only_if_is_dirty=False))

if PART == "speichern":
    out = []
    for pfad in (BOGEN, PFEIL, FIGUR, STECKT, "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur", "/Game/Ash/Systems/Combat/AC_AshKampf", "/Game/Ash/Systems/Combat/AC_AshDodge"):
        if not eal.does_asset_exist(pfad):
            continue
        bp = unreal.load_asset(pfad)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        st = str(bp.get_editor_property("status"))
        if "ERROR" in st.upper():
            fail(f"{pfad}: {st}")
        out.append((pfad.split("/")[-1], st.split(".")[-1], eal.save_loaded_asset(bp, only_if_is_dirty=False)))
    print(TAG, "speichern", out)
