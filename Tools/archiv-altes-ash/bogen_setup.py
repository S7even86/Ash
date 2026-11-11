# Bogen-Kapitel (Plan docs/superpowers/plans/2026-10-17-bogen-kapitel.md): Werte, Assets, Speichern rund um AC_AshBogen / BP_AshPfeil.
# Logik schreibt Tools/add_bogen.mjs (DSL kompiliert nur -> danach immer Teil „speichern“).
# Aufruf (Ash offen, kein Play): Tools/ue_remote.py "G:/Game/Tools/bogen_setup.py <teil>" --timeout 300
#   pfeil     BP_AshPfeil anlegen (Kind von BP_AshArrowProjectile: Stecken, Bruch, Pfeilarten, richtige Art beim Aufheben – Ruling Task 3)
#   umrechnen2 Runde-2-Animationen + PATROUILLE aus Bow_MocapAnimPack auf MetaHuman (nur fehlende; Umrechner RTG_AshBogen_To_MH vom 13.10.)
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
#   mocap     S7even 17.10.: Bogen-Bewegung voll aus dem Mocap-Paket, keine Mischungen, Tempo wie Mocap – misst die Wurzel-Tempi der
#             MH-Kopien und setzt Mischraum-Proben (BS_Ash_BowMocap_Stand/Cr), Richtungs-Tempi an der Figur, Leerlauf-Zeilen (ganzer Körper) und
#             Sprung-Kopien ohne Wurzelweg mit Zeilen für Flug, Fallen und Landung
#   bogen_export  Task 12: die vier Bogen-Modelle als FBX nach Ash/Saved/BogenRig (für Tools/blender/bogen_rig.py)
#   bogen_import  Task 12: SK_<Bogen>.fbx aus Tools/blender/bogen_rig.py als Skelett-Modelle SK_AshBow_<Bogen> (gemeinsames Skelett
#                 SKEL_AshBogen in /Game/Ash/Items), Materialien vom statischen Modell
#   biegen_knoten Task 12: Transform-Knoten in ABP_AshBogenBiegen (Knochen, Modi) + Biege-Winkel ARM_GRAD
#   bogen_einbau  Task 12: Bauteil AshBogenSK (Skelett-Bogen + ABP_AshBogenBiegen) in die vier Bogen-BPs, gleiche Lage wie AshMesh,
#                 AshMesh ausgeblendet (bleibt für Halterung/Vorschau-Bilder)
#   koecher   Task 12: Sockel AshHalter_Ruecken_Koecher am Körper (Start-Lage; --neu setzt S7evens Ausrichtung zurück), Bauteile AshKoecher +
#             AshKoecherPfeile an BP_AshPlayerCharacter, PfeilModelle (Drop-Modell je Pfeilart aus DT_Items) + KoecherLagen in AC_AshBogen
#   patrouille_abp  gesenkter Mischraum-Knoten in ABP_AshFigur -> BS_Ash_BowMocap_Patrol (S7even 17.10. nachmittags; erst mocap)
#   drall_knoten  rechter Unterarm-Drall beim Zielen zurück auf die Hand (DRALL_GRAD, Knoten aus add_bogen.mjs drall; S7even 18.10.)
#   ellbogen_knoten  Bogenarm beim Zielen beugen: Transform-Knoten in ABP_AshFigur (lowerarm_l) + AshEllbogenRot aus ELLBOGEN_GRAD
#   archer_umrechnen / archer_pruefen  Archer Animset Pro -> MetaHuman (IK_UE4Mannequin_Archer, RTG_Archer_To_MH, MH/Archer/*_MH) und Prüfung
#   archer_weichen  Archer-Lauf-Sätze + Sprint in einer Takt-Gruppe (Prüfer 18.10.; Weichen-Zeiten: add_bogen.mjs weichen)
#   archer_tempo  Bogen-Tempo = normales Tempo (RunSpeed/CrouchSpeed/SprintSpeed), Sprint-Animation schneller (S7even 18.10. morgens)
#   archer_drehen / archer_startstopp  Dreh-Schritte (AC_AshKampf.BogenDrehZeilen) und Anlauf-/Stopp-Montagen (Root Motion, AC_AshBogen)
#   archer_misch / archer_abp  Archer-Mischräume BS_Ash_BowMove_Stand/StZiel/Cr/CrZiel, Zielversätze AO_AshArcher_*, Tempo je Richtung, Leerlauf Idle_02;
#             ABP_AshFigur auf die Archer-Mischräume umhängen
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

# Namensordnung 20.10. (Tools/anim_ordnung.py): alte Clip-Namen -> neue (A_Ash_…); Skripte bauen Namen noch aus den Quellnamen, darum nachschlagen
import json as _json
_NAMEN = _json.load(open("G:/Game/Tools/anim_namen.json", encoding="utf-8"))
def neu(name):
    return _NAMEN.get(name, name)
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
KOPIEN = {"A_Ash_BowMocap_Draw": "A_Ash_BowMocap_Draw_ESRPG", "A_Ash_BowMocap_Shoot": "A_Ash_BowMocap_Shoot_ESRPG"}
# Zeile -> (Animation, Vorlage-Zeile)
ZEILEN = {"Ash_Bogen_Spannen": ("A_Ash_BowMocap_Draw", "Charge_Start_Bow"),
          "Ash_Bogen_Schuss_St": ("A_Ash_BowMocap_Shoot", "Charge_Release_Bow"),
          "Ash_Bogen_Schuss_Cr": ("A_Ash_BowMocap_Shoot_Crouch", "Charge_Release_Bow"),
          "Ash_Bogen_Schuss_Hart_St": ("A_Ash_BowMocap_Shoot_Hard", "Charge_Release_Bow"), "Ash_Bogen_Schuss_Hart_Cr": ("A_Ash_BowMocap_Shoot_Hard_Crouch", "Charge_Release_Bow")}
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
    "A_Ash_BowMocap_Draw": [(0.0, "String/SC_Bow_Arrow_Insert"), (0.15, "String/SC_Bow_String_Start")],
    "A_Ash_BowMocap_Shoot": [(0.06, "Shoot/SC_Bow_Shoot")],
    "A_Ash_BowMocap_Shoot_Crouch": [(0.06, "Shoot/SC_Bow_Shoot")],
    "A_Ash_BowMocap_Shoot_Hard": [(0.06, "Shoot/SC_Bow_Shoot"), (0.10, "Shoot/SC_Bow_Shoot_StringVibration")],
    "A_Ash_BowMocap_Shoot_Hard_Crouch": [(0.06, "Shoot/SC_Bow_Shoot"), (0.10, "Shoot/SC_Bow_Shoot_StringVibration")],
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

# S7even 17.10. nachmittags: ohne Zielen die Patrouille-Haltung (Bogen tiefer vor dem Körper) statt Bow_St_Idle/Walk/Run; Nahkampf als Kombo
PATROUILLE = ([f"Bow_Patrol_Idle{i:02d}" for i in range(1, 15)] + ["Bow_Patrol_Walk", "Bow_Patrol_Run", "Bow_Patrol_Act_Walk", "Bow_Patrol_Act_Idle01"]
              + [f"Bow_MeleeHit0{i}" for i in range(1, 10)])

if PART == "umrechnen2":
    RUNDE2 = RUNDE2 + PATROUILLE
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
    ref = unreal.load_asset(f"{MH}/A_Ash_BowMocap_Idle")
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
    # Varianten von vorn (aufrecht): Paket-Reaktionen mit kleinem Rückweg (MeleeHit06 ~50 cm, MeleeHit08 ~15 cm); die großen (02/03/04/09,
    # 80–125 cm Taumeln) bleiben für schwere Treffer (S7even 17.10. nachmittags)
    for zeile, anim in (("Ash_Bogen_Treffer_St_F2", "A_Ash_BowMocap_Hit_F_2"), ("Ash_Bogen_Treffer_St_F3", "A_Ash_BowMocap_Hit_F_3")):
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
    fcdo.set_editor_property("BogenTrefferVorn", [unreal.DataTableRowHandle(data_table=dt, row_name=n) for n in ("Ash_Bogen_Treffer_St_F", "Ash_Bogen_Treffer_St_F2", "Ash_Bogen_Treffer_St_F3")])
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

RICHTUNGEN = (("F",), ("45L", "45R"), ("90L", "90R"), ("135L", "135R"), ("B",))   # 0°, 45°, 90°, 135°, 180° (links/rechts gemittelt)
ZIEL_ANTEIL = 0.72        # Zielen = 72 % des Mocap-Lauftempos der Richtung (Entscheidung 3 „Zielen langsam“; vorwärts ~199 cm/s)
SPRUNG_ARTEN = ("Idle", "Walk", "Run")
FUSS_LUFT = 20.0          # cm: tiefster Fuß höher als das -> in der Luft (Ruhe ~9–11 cm, Laufzyklus bis ~16)


def wurzel_tempo(seq):
    L = AL.get_sequence_length(seq)
    v = AL.get_bone_pose_for_time(seq, "root", L, False).translation - AL.get_bone_pose_for_time(seq, "root", 0.0, False).translation
    return v.length() / L


def fuss_tempo(seq):
    # Tempo, bei dem nichts rutscht: wie schnell der aufstehende Fußballen relativ zur Wurzel nach hinten wandert (Median der Standphase).
    # Messung 17.10.: der Wurzelweg einiger Mocap-Läufe ist schneller als die Füße (Run_F Wurzel 276, Fuß 206; Run_45L 254/175)
    L = AL.get_sequence_length(seq)
    dt, t, prev, werte = 1.0 / 60.0, 0.0, None, []
    while t + dt <= L:
        r = AL.get_bone_pose_for_time(seq, "root", t, False).translation
        bl, br = _cs(seq, "ball_l", t) - r, _cs(seq, "ball_r", t) - r
        seite, tief = ("l", bl) if bl.z < br.z else ("r", br)
        if prev and prev[0] == seite and tief.z < 8.0 and prev[1].z < 8.0:
            werte.append(((tief - prev[1]) * unreal.Vector(1, 1, 0)).length() / dt)
        prev = (seite, tief)
        t += dt
    werte.sort()
    return werte[len(werte) // 2] if werte else wurzel_tempo(seq)


def _cs(seq, bone, t):
    xf = unreal.Transform()
    for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
        xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
    return xf.translation


def sprung_zeiten(seq):
    # Flugphase = längste Spanne, in der beide Füße über FUSS_LUFT sind (im Lauf-Sprung ist zu Beginn schon ein Fuß oben)
    L = AL.get_sequence_length(seq)
    spannen, t, ab = [], 0.0, None
    while t <= L:
        oben = min(_cs(seq, "foot_l", t).z, _cs(seq, "foot_r", t).z) > FUSS_LUFT
        if oben and ab is None:
            ab = t
        elif not oben and ab is not None:
            spannen.append((ab, t))
            ab = None
        t += 1.0 / 60.0
    ab, auf = max(spannen, key=lambda x: x[1] - x[0])
    return ab, auf, L


def zeile_text(anim_pfad, anim, slot, ein, aus, rate, start):
    return (f'(Anim="/Script/Engine.AnimSequence\'{anim_pfad}.{anim}\'",SlotName="{slot}",BlendInTime={ein:.6f},BlendOutTime={aus:.6f},'
            f'InPlayRate={rate:.6f},LoopCount=1,BlendOutTriggerTime=-1.000000,InTimeToStartMontageAt={start:.6f})')


if PART == "mocap":
    B = "/Game/Ash/Characters/Animations/Bewegung"
    out = []
    # 1) Mischraum-Proben = Fuß-Tempo jeder Richtung (vorher pauschal 112/212 -> Füße rutschten 41–61 %)
    tempi = {}
    for haltung in ("St", "Cr"):
        bs = unreal.load_asset(f"{B}/BS_AshBogen_{haltung}")
        smp = list(bs.get_editor_property("sample_data"))
        for s_ in smp:
            a = s_.get_editor_property("animation")
            n = a.get_name() if a else ""
            if "_Walk_" in n or "_Run_" in n:
                v = s_.get_editor_property("sample_value")
                tempi[n] = fuss_tempo(a)
                s_.set_editor_property("sample_value", unreal.Vector(v.x, round(tempi[n], 1), v.z))
        bs.modify()
        bs.set_editor_property("sample_data", smp)
        aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
        aes.open_editor_for_assets([bs])          # Lehre 12.10.: Raster-Tabelle rechnet nur der Blend-Space-Editor neu
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
        aes.close_all_editors_for_asset(bs)
    # 1b) S7even 17.10. nachmittags: gesenkt „Patrouille aktiv“ (Bogen tief vor dem Körper) statt Bow_St_* – BS_Ash_BowMocap_Patrol = Kopie
    # von BS_Ash_BowMocap_Stand (gleiche Achsen), jede Richtung mit den Vorwärts-Animationen (ohne Zielen dreht die Figur in Laufrichtung):
    # Stand Bow_Patrol_Act_Idle01, Gehen Bow_Patrol_Act_Walk, Laufen Bow_Patrol_Run (das Paket hat kein aktives Laufen); Proben = Fuß-Tempo
    pat_bs = f"{B}/BS_Ash_BowMocap_Patrol"
    if not eal.does_asset_exist(pat_bs):
        eal.duplicate_asset(f"{B}/BS_Ash_BowMocap_Stand", pat_bs)
    bs = unreal.load_asset(pat_bs)
    pat = {k: unreal.load_asset(f"{MH}/{n}_MH") for k, n in (("Idle", "Bow_Patrol_Act_Idle01"), ("Walk", "Bow_Patrol_Act_Walk"), ("Run", "Bow_Patrol_Run"))}
    for k in ("Walk", "Run"):
        if not pat[k].get_editor_property("force_root_lock"):   # Wurzelweg im Mischraum sperren (Gedächtnis „Root Lock prüfen“)
            pat[k].set_editor_property("force_root_lock", True)
            eal.save_loaded_asset(pat[k], only_if_is_dirty=False)
    pat_tempo = {k: round(fuss_tempo(pat[k]), 1) for k in ("Walk", "Run")}
    smp = list(bs.get_editor_property("sample_data"))
    for s_ in smp:
        n = s_.get_editor_property("animation").get_name()
        art = "Walk" if "_Walk" in n else "Run" if "_Run" in n else "Idle"
        v = s_.get_editor_property("sample_value")
        s_.set_editor_property("animation", pat[art])
        s_.set_editor_property("sample_value", unreal.Vector(v.x, pat_tempo.get(art, 0.0), v.z))
    bs.modify()
    bs.set_editor_property("sample_data", smp)
    aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
    aes.open_editor_for_assets([bs])
    eal.save_loaded_asset(bs, only_if_is_dirty=False)
    aes.close_all_editors_for_asset(bs)
    out.append(("Patrouille", pat_tempo))
    # 2) Richtungs-Tempi (Lauf) und Sprint an der Figur
    fcdo = unreal.get_default_object(unreal.load_asset(FIGUR).generated_class())
    fcdo.set_editor_property("AshBogenTempoPatrouille", pat_tempo["Run"])
    for haltung, var in (("St", "AshBogenTempoSt"), ("Cr", "AshBogenTempoCr")):
        werte = [round(sum(tempi[f"Bow_{haltung}_Run_{d}_MH"] for d in ds) / len(ds), 1) for ds in RICHTUNGEN]
        fcdo.set_editor_property(var, werte)
        out.append((var, werte))
    sprint = round(fuss_tempo(unreal.load_asset(f"{MH}/A_Ash_BowMocap_Sprint")), 1)
    fcdo.set_editor_property("AshBogenSprintTempo", sprint)
    fcdo.set_editor_property("AshBogenZielAnteil", ZIEL_ANTEIL)
    out.append(("Sprint", sprint))
    fig = unreal.load_asset(FIGUR)
    unreal.BlueprintEditorLibrary.compile_blueprint(fig)
    fig.modify()
    eal.save_loaded_asset(fig, only_if_is_dirty=False)
    # 3) Sprung-Kopien ohne Wurzelweg (die Figur fliegt per Physik) und Zeiten
    cm = fcdo.get_editor_property("character_movement")
    flug = 2.0 * cm.get_editor_property("jump_z_velocity") / (980.0 * cm.get_editor_property("gravity_scale"))
    zeilen = {}
    for i, art in enumerate(SPRUNG_ARTEN):
        quelle, ziel = f"{MH}/Bow_St_Jump_{art}_MH", f"{MH}/Bow_St_Jump_{art}_Ash_MH"
        if not eal.does_asset_exist(ziel):
            eal.duplicate_asset(quelle, ziel)
        kopie = unreal.load_asset(ziel)
        kopie.set_editor_property("force_root_lock", True)
        kopie.set_editor_property("enable_root_motion", False)
        eal.save_loaded_asset(kopie, only_if_is_dirty=False)
        ab, auf, L = sprung_zeiten(kopie)
        rate = (auf - ab) / flug
        an = f"Bow_St_Jump_{art}_Ash_MH"
        zeilen[f"Ash_Bogen_Sprung_{art}"] = zeile_text(f"{MH}/{an}", an, "DefaultSlot", 0.10, 0.25, rate, ab)
        zeilen[f"Ash_Bogen_Landung_{art}"] = zeile_text(f"{MH}/{an}", an, "DefaultSlot", 0.08, 0.25, 1.0, auf)
        if art == "Idle":
            # von einer Kante fallen: Flugpose (Höhepunkt) fast angehalten bis zur Landung
            hoch = ab + 0.55 * (auf - ab)
            zeilen["Ash_Bogen_Fallen"] = zeile_text(f"{MH}/{an}", an, "DefaultSlot", 0.15, 0.25, 0.08, hoch)
        out.append((art, round(ab, 2), round(auf, 2), round(L, 2), round(rate, 2)))
    # 4) Leerlauf-Varianten als ganzer Körper (StateSlot – Laufeingabe beendet sie über BgDrehStopp)
    # stehend aus „Patrouille aktiv“ (Bow_Patrol_Act_Idle02..05, S7even 17.10. nachmittags), geduckt Bow_Cr_Idle02..04
    for pre, namen_ in (("Ash_Bogen_Leerlauf_", [f"Bow_Patrol_Act_Idle0{i}" for i in (2, 3, 4, 5)]), ("Ash_Bogen_LeerlaufCr_", [f"Bow_Cr_Idle0{i}" for i in (2, 3, 4)])):
        for k, nm in enumerate(namen_, start=1):
            an = f"{nm}_MH"
            zeilen[f"{pre}{k}"] = zeile_text(f"{MH}/{an}", an, "StateSlot", 0.25, 0.25, 1.0, 0.0)
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    for name, text in zeilen.items():
        r = [name, "(Montage=None)", text] if name not in namen else rows[namen.index(name)][:1] + ["(Montage=None)", text]
        if name in namen:
            rows[namen.index(name)] = r
        else:
            rows.append(r)
    buf = io.StringIO()
    csv.writer(buf, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, buf.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    # 5) Zeilen-Listen am Bogen-Bauteil
    bp = unreal.load_asset(BOGEN)
    cdo = unreal.get_default_object(bp.generated_class())
    H = lambda n: unreal.DataTableRowHandle(data_table=dt, row_name=n)
    cdo.set_editor_property("LeerlaufZeilen", [H(f"Ash_Bogen_Leerlauf_{k}") for k in (1, 2, 3, 4)])
    cdo.set_editor_property("LeerlaufZeilenCr", [H(f"Ash_Bogen_LeerlaufCr_{k}") for k in (1, 2, 3)])
    cdo.set_editor_property("SprungZeilen", [H(f"Ash_Bogen_Sprung_{a}") for a in SPRUNG_ARTEN] + [H("Ash_Bogen_Fallen")])
    cdo.set_editor_property("LandeZeilen", [H(f"Ash_Bogen_Landung_{a}") for a in SPRUNG_ARTEN] + [H("Ash_Bogen_Landung_Idle")])
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "mocap Flugzeit", round(flug, 2), out)

BOGEN_MODELLE = {   # Bogen -> (statisches Modell, Ordner für das Skelett-Modell)
    "Wood": ("/Game/Vendor/Quixel_Bow_Wood_01/SM_xiwkeab_tier_1/StaticMeshes/SM_xiwkeab_tier_1", "/Game/Ash/Items"),
    "Hunter": ("/Game/Ash/Items/HunterBow/SM_AshHunterBow", "/Game/Ash/Items/HunterBow"),
    "Legend": ("/Game/Ash/Items/LegendBow/SM_AshLegendBow", "/Game/Ash/Items/LegendBow"),
}
RIG_DIR = "G:/Game/Ash/Saved/BogenRig"

if PART == "bogen_export":
    os.makedirs(RIG_DIR, exist_ok=True)
    out = []
    for name, (sm, _) in BOGEN_MODELLE.items():
        task = unreal.AssetExportTask()
        task.set_editor_property("object", unreal.load_asset(sm))
        task.set_editor_property("filename", f"{RIG_DIR}/{name}.fbx")
        task.set_editor_property("automated", True)
        task.set_editor_property("prompt", False)
        task.set_editor_property("replace_identical", True)
        task.set_editor_property("exporter", unreal.StaticMeshExporterFBX())
        ok = unreal.Exporter.run_asset_export_task(task)
        out.append((name, ok, os.path.getsize(f"{RIG_DIR}/{name}.fbx") if os.path.exists(f"{RIG_DIR}/{name}.fbx") else 0))
    print(TAG, "bogen_export", out)

SKEL_BOGEN = "/Game/Ash/Items/SKEL_AshBogen"

if PART == "bogen_import":
    mgr = unreal.InterchangeManager.get_interchange_manager_scripted()
    skel = unreal.load_asset(SKEL_BOGEN) if eal.does_asset_exist(SKEL_BOGEN) else None
    out = []
    neu_import = "neu" in sys.argv[2:]
    nur = [a for a in sys.argv[2:] if a in BOGEN_MODELLE]   # z. B. „neu Wood Long“: nur diese Bögen (18.10.: Sehnen-Fehler)
    for name, (sm_pfad, ordner) in BOGEN_MODELLE.items():
        if nur and name not in nur:
            continue
        ziel = f"{ordner}/SK_AshBow_{name}"
        if neu_import and eal.does_asset_exist(ziel):
            # vorhandenes Asset überschreiben (Verweise bleiben): Datei heißt wie das Asset; Tangenten neu berechnen – ohne waren die Bögen
            # schwarz (Normal-Map ohne Tangenten, S7even 17.10.: „Farbe stimmt nicht“)
            import shutil
            shutil.copyfile(f"{RIG_DIR}/SK_{name}.fbx", f"{RIG_DIR}/SK_AshBow_{name}.fbx")
            pipe = unreal.InterchangeGenericAssetsPipeline()
            pipe.get_editor_property("common_skeletal_meshes_and_animations_properties").set_editor_property("skeleton", skel)
            pipe.get_editor_property("common_meshes_properties").set_editor_property("recompute_tangents", True)
            pipe.get_editor_property("common_meshes_properties").set_editor_property("recompute_normals", True)
            pipe.get_editor_property("mesh_pipeline").set_editor_property("build_nanite", False)
            pipe.get_editor_property("mesh_pipeline").set_editor_property("create_physics_asset", False)
            pipe.get_editor_property("material_pipeline").set_editor_property("import_materials", False)
            pipe.get_editor_property("animation_pipeline").set_editor_property("import_animations", False)
            params = unreal.ImportAssetParameters()
            params.is_automated = True
            params.replace_existing = True
            params.override_pipelines = [unreal.SoftObjectPath(pipe.get_path_name())]
            vorher = set(eal.list_assets(ordner, False, False))
            mgr.import_asset(ordner, unreal.InterchangeManager.create_source_data(f"{RIG_DIR}/SK_AshBow_{name}.fbx"), params)
            out.append((name, "neu importiert", [a.split("/")[-1] for a in eal.list_assets(ordner, False, False) if a not in vorher]))
        if not eal.does_asset_exist(ziel):
            pipe = unreal.InterchangeGenericAssetsPipeline()
            common = pipe.get_editor_property("common_skeletal_meshes_and_animations_properties")
            if skel:
                common.set_editor_property("skeleton", skel)
            pipe.get_editor_property("common_meshes_properties").set_editor_property("recompute_tangents", True)
            pipe.get_editor_property("common_meshes_properties").set_editor_property("recompute_normals", True)
            pipe.get_editor_property("mesh_pipeline").set_editor_property("build_nanite", False)
            pipe.get_editor_property("mesh_pipeline").set_editor_property("create_physics_asset", False)
            pipe.get_editor_property("material_pipeline").set_editor_property("import_materials", False)
            pipe.get_editor_property("animation_pipeline").set_editor_property("import_animations", False)
            params = unreal.ImportAssetParameters()
            params.is_automated = True
            params.override_pipelines = [unreal.SoftObjectPath(pipe.get_path_name())]
            vorher = set(eal.list_assets(ordner, False, False))
            mgr.import_asset(ordner, unreal.InterchangeManager.create_source_data(f"{RIG_DIR}/SK_{name}.fbx"), params)
            neu_ = [a for a in eal.list_assets(ordner, False, False) if a not in vorher]
            for a in neu_:
                obj = unreal.load_asset(a)
                if isinstance(obj, unreal.SkeletalMesh):
                    eal.rename_asset(a, ziel)
                elif isinstance(obj, unreal.Skeleton) and not skel:
                    eal.rename_asset(a, SKEL_BOGEN)
                    skel = unreal.load_asset(SKEL_BOGEN)
            out.append((name, [a.split(".")[0].split("/")[-1] for a in neu_]))
        skm = unreal.load_asset(ziel)
        if not skm:
            fail(f"{ziel} fehlt nach dem Import")
        # Materialien vom statischen Modell (gleiche Slot-Namen; eingesetzte Sehne nutzt ein vorhandenes Material)
        sm = unreal.load_asset(sm_pfad)
        nach_name = {str(m.get_editor_property("material_slot_name")): m.get_editor_property("material_interface") for m in sm.get_editor_property("static_materials")}
        mats = list(skm.get_editor_property("materials"))
        for m in mats:
            slot = str(m.get_editor_property("material_slot_name"))
            mi = nach_name.get(slot) or next(iter(nach_name.values()))
            m.set_editor_property("material_interface", mi)
        skm.set_editor_property("materials", mats)
        b = skm.get_bounds()
        eal.save_loaded_asset(skm, only_if_is_dirty=False)
        out.append((name, "Maße", [round(2 * x) for x in b.box_extent.to_tuple()], "Slots", [str(m.get_editor_property("material_slot_name")) for m in mats],
                    "Skelett", skm.get_editor_property("skeleton").get_name()))
    if skel:
        eal.save_loaded_asset(skel, only_if_is_dirty=False)
    print(TAG, "bogen_import", out)

ARM_GRAD = (-9.0, -6.0)   # Task 12: Drehung der Wurfarme bei voller Spannung (innerer, äußerer Knochen; Grad; ABP: oben × +1, unten × -1).
#                           Negativ: in Unreal liegt die Sehne auf -Y (FBX-Rundweg spiegelt Y), so rücken die Spitzen zusammen (Messung 17.10.)

if PART == "biegen_knoten":
    abp = unreal.load_asset("/Game/Ash/Items/ABP_AshBogenBiegen")
    unreal.SystemLibrary.collect_garbage()
    mods = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_ModifyBone) if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name()]
    mods.sort(key=lambda n: int(n.get_name().rsplit("_", 1)[-1]))   # in Anlege-Reihenfolge (add_bogen.mjs biegen: arm_o_1, arm_o_2, arm_u_1, arm_u_2, sehne)
    if len(mods) != 5:
        fail(f"ABP_AshBogenBiegen: {len(mods)} Transform-Knoten statt 5 (erst add_bogen.mjs biegen)")
    for n, bone in zip(mods, ("arm_o_1", "arm_o_2", "arm_u_1", "arm_u_2", "sehne")):
        node = n.get_editor_property("node")
        br = node.get_editor_property("bone_to_modify")
        br.set_editor_property("bone_name", bone)
        node.set_editor_property("bone_to_modify", br)
        node.set_editor_property("scale_mode", unreal.BoneModificationMode.BMM_IGNORE)
        if bone == "sehne":
            node.set_editor_property("translation_mode", unreal.BoneModificationMode.BMM_REPLACE)
            node.set_editor_property("translation_space", unreal.BoneControlSpace.BCS_WORLD_SPACE)
            node.set_editor_property("rotation_mode", unreal.BoneModificationMode.BMM_IGNORE)
        else:
            node.set_editor_property("translation_mode", unreal.BoneModificationMode.BMM_IGNORE)
            node.set_editor_property("rotation_mode", unreal.BoneModificationMode.BMM_ADDITIVE)
            node.set_editor_property("rotation_space", unreal.BoneControlSpace.BCS_COMPONENT_SPACE)
        n.set_editor_property("node", node)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    cdo = unreal.get_default_object(abp.generated_class())
    cdo.set_editor_property("ArmGrad1", ARM_GRAD[0])
    cdo.set_editor_property("ArmGrad2", ARM_GRAD[1])
    abp.modify()
    print(TAG, "biegen_knoten", [(n.get_name(), str(n.get_editor_property("node").get_editor_property("bone_to_modify").get_editor_property("bone_name"))) for n in mods],
          eal.save_loaded_asset(abp, only_if_is_dirty=False))

BOGEN_BPS = {"Wood": "/Game/Ash/Items/BP_AshBow", "Hunter": "/Game/Ash/Items/HunterBow/BP_AshHunterBow",
             "Legend": "/Game/Ash/Items/LegendBow/BP_AshLegendBow"}

if PART == "bogen_einbau":
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    abp_c = unreal.load_asset("/Game/Ash/Items/ABP_AshBogenBiegen").generated_class()
    out = []
    for name, bp_pfad in BOGEN_BPS.items():
        bp = unreal.load_asset(bp_pfad)
        teile = {}
        for h in sds.k2_gather_subobject_data_for_blueprint(bp):
            d = sds.k2_find_subobject_data_from_handle(h)
            o = sdl.get_associated_object(d)
            if o:
                teile[o.get_name().replace("_GEN_VARIABLE", "")] = (h, d, o)
        ash = teile.get("AshMesh")
        if not ash:
            fail(f"{bp_pfad}: kein AshMesh")
        if "AshBogenSK" not in teile:
            eltern = sdl.get_parent_handle(ash[1]) if hasattr(sdl, "get_parent_handle") else None
            par = unreal.AddNewSubobjectParams(parent_handle=eltern or ash[0], new_class=unreal.SkeletalMeshComponent, blueprint_context=bp)
            h, fehler = sds.add_new_subobject(par)
            sds.rename_subobject(h, unreal.Text("AshBogenSK"))
            if not eltern:
                # an AshMesh angehängt -> Lage relativ zu AshMesh = Null
                pass
            teile["AshBogenSK"] = (h, sds.k2_find_subobject_data_from_handle(h), sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h)))
            out.append((name, "angelegt", "Eltern" if eltern else "an AshMesh"))
        sk = teile["AshBogenSK"][2]
        am = ash[2]
        an_ash = sk.get_attach_parent() == am if hasattr(sk, "get_attach_parent") else False
        for k in ("relative_location", "relative_rotation", "relative_scale3d"):
            sk.set_editor_property(k, am.get_editor_property(k))
        sk.set_editor_property("skeletal_mesh_asset", unreal.load_asset(f"{BOGEN_MODELLE[name][1]}/SK_AshBow_{name}"))
        sk.set_editor_property("animation_mode", unreal.AnimationMode.ANIMATION_BLUEPRINT)
        sk.set_editor_property("anim_class", abp_c)
        sk.set_collision_profile_name("NoCollision")
        sk.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)
        # „im Spiel versteckt“ statt nur unsichtbar: ESRPG schaltet beim Ziehen alle Modelle sichtbar (S7even 17.10.: zwei Bögen in der Hand)
        am.set_editor_property("visible", True)
        am.set_editor_property("hidden_in_game", True)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        bp.modify()
        out.append((name, eal.save_loaded_asset(bp, only_if_is_dirty=False)))
    print(TAG, "bogen_einbau", out)

# S7even 17.10. nachmittags: Köcher auf den RÜCKEN, Quixel-Lederköcher 01 (gekauft 06.10.; leer, 9×11×42 cm, Ursprung am Boden, Öffnung +Z)
# statt des groben Archery-Köchers an der Hüfte
KOECHER = "/Game/Vendor/Quixel_Quiver_Leather_01/SM_xjsjdis_tier_1/StaticMeshes/SM_xjsjdis_tier_1"
KOECHER_SOCKEL = "AshHalter_Ruecken_Koecher"
KOECHER_SOCKEL_ALT = "AshHalter_R_Koecher"   # Hüfte (nie ausgerichtet) -> wird entfernt
KOERPER = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"   # gemeinsamer Körper beider Figuren
# Start-Lage: Köcherboden zu spine_03 (cm) hinter dem Rücken, tiefer, zur Seite (+ rechts); schräg nach rechts oben (Öffnung hinter der
# rechten Schulter) und nach hinten geneigt – S7even richtet danach im Skelett-Editor aus (Add Preview Asset), vorhandener Sockel bleibt
KOECHER_HINTEN, KOECHER_TIEFER, KOECHER_SEITE, KOECHER_SCHRAEG, KOECHER_NEIGUNG = 14.0, 15.0, -4.0, 25.0, 10.0   # Boden an der Taille
# Pfeile im Köcher (Köcher-Raum, Öffnung +Z): Ring um die Köchermitte, Pfeil-Mitte auf Höhe (Spitze 3 cm über dem Boden); Spitze nach unten
KOECHER_RING, KOECHER_HOEHE, KOECHER_MITTE = 2.5, 46.5, (0.7, -0.95)

if PART == "koecher":
    import math
    MM = unreal.MathLibrary
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    out = []
    skm = unreal.load_asset(KOERPER)
    if skm.find_socket(KOECHER_SOCKEL_ALT):
        skm.remove_socket(KOECHER_SOCKEL_ALT)
        skm.modify()
        out.append(("alter Hüft-Sockel entfernt", eal.save_loaded_asset(skm, only_if_is_dirty=False)))
    if skm.find_socket(KOECHER_SOCKEL) and "--neu" in sys.argv:
        skm.remove_socket(KOECHER_SOCKEL)
    if not skm.find_socket(KOECHER_SOCKEL):
        APE = unreal.AnimPoseExtensions
        pose = APE.get_reference_pose(skm.get_editor_property("skeleton"))
        cs = lambda b: APE.get_bone_pose(pose, b, unreal.AnimPoseSpaces.WORLD)
        rechts = cs("thigh_r").translation - cs("thigh_l").translation
        vorn = cs("ball_r").translation - cs("foot_r").translation
        rechts.z, vorn.z = 0.0, 0.0
        rechts, vorn = rechts.normal(), vorn.normal()
        oben = unreal.Vector(0, 0, 1)
        a, b = math.radians(KOECHER_SCHRAEG), math.radians(KOECHER_NEIGUNG)
        z = (oben * math.cos(a) + rechts * math.sin(a)).normal()
        z = (z * math.cos(b) - vorn * math.sin(b)).normal()
        x = (vorn - z * vorn.dot(z)).normal()
        ort = cs("spine_03").translation - vorn * KOECHER_HINTEN - oben * KOECHER_TIEFER + rechts * KOECHER_SEITE
        koecher_cs = unreal.Transform(ort, MM.make_rotation_from_axes(x, z.cross(x), z), unreal.Vector(1, 1, 1))
        sk_ = unreal.new_object(unreal.SkeletalMeshSocket, outer=skm)
        sk_.set_socket_parent(skm, "spine_03")
        sk_.set_socket_local_transform(MM.make_relative_transform(koecher_cs, cs("spine_03")))
        skm.add_socket(sk_, False)
        skm.rename_socket(sk_.get_editor_property("socket_name"), KOECHER_SOCKEL)
        skm.modify()
        out.append(("Sockel neu", eal.save_loaded_asset(skm, only_if_is_dirty=False)))
    player = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    teile = {}
    for h in sds.k2_gather_subobject_data_for_blueprint(player):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(h))
        if o:
            teile.setdefault(o.get_name().replace("_GEN_VARIABLE", ""), h)
    for name, klasse, eltern in (("AshKoecher", unreal.StaticMeshComponent, "CharacterMesh0"),
                                 ("AshKoecherPfeile", unreal.InstancedStaticMeshComponent, "AshKoecher")):
        if name not in teile:
            h, fehler = sds.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=teile[eltern], new_class=klasse, blueprint_context=player))
            sds.rename_subobject(h, unreal.Text(name))
            teile[name] = h
            out.append((name, "angelegt", str(fehler)))
    # Sockel setzt AC_AshBogen.BgKoecherZeigen zur Laufzeit (Parent Socket ist aus Python nicht setzbar); versteckt bis Bogen in der Schnellleiste
    for name, modell in (("AshKoecher", KOECHER), ("AshKoecherPfeile", "/Game/Ash/Items/Arrow/SM_AshArrow_Wood")):
        o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(teile[name]))
        o.set_editor_property("static_mesh", unreal.load_asset(modell))
        o.set_collision_profile_name("NoCollision")
        o.set_editor_property("hidden_in_game", True)
    unreal.BlueprintEditorLibrary.compile_blueprint(player)
    player.modify()
    out.append(("Figur", eal.save_loaded_asset(player, only_if_is_dirty=False)))
    # Werte in AC_AshBogen: Drop-Modell je Pfeilart (DT_Items, Spalte StaticMeshes), 12 Plätze im Köcher
    bg = unreal.load_asset(BOGEN)
    cdo = unreal.get_default_object(bg.generated_class())
    DTL = unreal.DataTableFunctionLibrary
    dt = unreal.load_asset("/Game/EasySurvivalRPG/Blueprints/DataTables/DT_Items")
    zeilen = [str(r) for r in DTL.get_data_table_row_names(dt)]
    spalte = next(c for c in DTL.get_data_table_column_names(dt) if str(c).startswith("StaticMeshes"))
    zellen = DTL.get_data_table_column_as_string(dt, spalte)
    modelle = []
    for a in [str(a) for a in cdo.get_editor_property("PfeilArten")]:
        m = re.search(r'"Drop", "[^\']*\'([^\']+)\'', zellen[zeilen.index(a)]) if a in zeilen else None
        if not m:
            fail(f"Pfeilart {a}: kein Drop-Modell in DT_Items")
        modelle.append(unreal.load_asset(m.group(1)))
    lagen = []
    for i in range(12):
        wi = math.radians(i * 30.0)
        lagen.append(unreal.Transform(unreal.Vector(KOECHER_MITTE[0] + KOECHER_RING * math.cos(wi), KOECHER_MITTE[1] + KOECHER_RING * math.sin(wi), KOECHER_HOEHE - (i % 3) * 1.5),
                                      unreal.Rotator(roll=(i * 47.0) % 360.0, pitch=-90.0, yaw=0.0), unreal.Vector(1, 1, 1)))
    cdo.set_editor_property("PfeilModelle", modelle)
    cdo.set_editor_property("KoecherLagen", lagen)
    cdo.set_editor_property("KoecherAnzahl", -1)
    cdo.set_editor_property("KoecherGezeigt", -1)
    unreal.BlueprintEditorLibrary.compile_blueprint(bg)
    bg.modify()
    out.append(("AC_AshBogen", [m.get_name() for m in modelle], eal.save_loaded_asset(bg, only_if_is_dirty=False)))
    print(TAG, "koecher", out)

if PART == "patrouille_abp":
    # ABP_AshFigur: gesenkter Bogen-Mischraum (der BS_Ash_BowMocap_Stand-Knoten OHNE Zielversatz dahinter = AnimGraphNode_BlendSpacePlayer_4,
    # ermittelt 17.10. über die Verdrahtung; _6 ist die Bein-Grundlage beim Zielen und bleibt) -> BS_Ash_BowMocap_Patrol
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    unreal.SystemLibrary.collect_garbage()
    pat = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/BS_Ash_BowMocap_Patrol")
    knoten = {n.get_name(): n for n in unreal.ObjectIterator(unreal.AnimGraphNode_BlendSpacePlayer)
              if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name()}
    bs_von = lambda n: n.get_editor_property("node").get_editor_property("blend_space")
    k = knoten.get("AnimGraphNode_BlendSpacePlayer_4")
    if not k or bs_von(k).get_name() not in ("BS_Ash_BowMocap_Stand", "BS_Ash_BowMocap_Patrol"):
        fail(f"gesenkter Mischraum-Knoten nicht gefunden: {[(n, bs_von(x).get_name() if bs_von(x) else None) for n, x in knoten.items()]}")
    nd = k.get_editor_property("node")
    nd.set_editor_property("blend_space", pat)
    k.set_editor_property("node", nd)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    abp.modify()
    print(TAG, "patrouille_abp", [(n, bs_von(x).get_name() if bs_von(x) else None) for n, x in sorted(knoten.items())], eal.save_loaded_asset(abp, only_if_is_dirty=False))

# S7even 17.10. nachmittags: Bogenarm beim Zielen zu gestreckt (Mocap 148–151°) -> Beugung im ABP_AshFigur (Teil 4 von add_bogen.mjs abp)
ELLBOGEN_GRAD = 20.0                  # Beugung beim Zielen/Spannen in Grad (Stellknopf)
ELLBOGEN_ACHSE = (0.0, 0.29, 0.96)    # Scharnier im Unterarm lowerarm_l (lokale Achse, gemessen 17.10. an A_Ash_BowMocap_Draw_ESRPG)

if PART == "ellbogen_knoten":
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    unreal.SystemLibrary.collect_garbage()
    mods = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_ModifyBone) if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name()]
    knochen = lambda n: str(n.get_editor_property("node").get_editor_property("bone_to_modify").get_editor_property("bone_name"))
    # schon eingestellt -> diesen; sonst der eine freie (gelöschte Knoten bleiben bis zum Aufräumen im Speicher, 17.10.)
    frei = [n for n in mods if knochen(n) == "lowerarm_l"] or [n for n in mods if knochen(n) in ("None", "")]
    if len(frei) != 1:
        fail(f"ABP_AshFigur: {len(frei)} freie Transform-Knoten (erwartet 1 aus add_bogen.mjs abp Teil 4): {[n.get_name() for n in mods]}")
    k = frei[0]
    node = k.get_editor_property("node")
    br = node.get_editor_property("bone_to_modify")
    br.set_editor_property("bone_name", "lowerarm_l")
    node.set_editor_property("bone_to_modify", br)
    node.set_editor_property("translation_mode", unreal.BoneModificationMode.BMM_IGNORE)
    node.set_editor_property("scale_mode", unreal.BoneModificationMode.BMM_IGNORE)
    node.set_editor_property("rotation_mode", unreal.BoneModificationMode.BMM_ADDITIVE)
    node.set_editor_property("rotation_space", unreal.BoneControlSpace.BCS_BONE_SPACE)
    k.set_editor_property("node", node)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    cdo = unreal.get_default_object(abp.generated_class())
    cdo.set_editor_property("AshEllbogenRot", unreal.MathLibrary.rotator_from_axis_and_angle(unreal.Vector(*ELLBOGEN_ACHSE), ELLBOGEN_GRAD))
    abp.modify()
    print(TAG, "ellbogen_knoten", k.get_name(), cdo.get_editor_property("AshEllbogenRot"), eal.save_loaded_asset(abp, only_if_is_dirty=False))

# Sehnen-Griff (add_bogen.mjs sehne_hand, dritte Two Bone IK auf hand_r): wie halter_ik, aber mit leichtem Strecken – mit dem Ausgleich am
# Ellbogen (ellbogen_gegen) reichte der ausgestreckte Arm beim Zielen 3–6 cm nicht bis an die Sehne (S7even 19.10.)
SEHNE_IK = "AnimGraphNode_TwoBoneIK_2"   # Knoten-Name in ABP_AshFigur (bewegung_setup.py halter_ik lässt ihn aus)
SEHNE_STRECK = 1.15                       # höchstens 15 % länger (Stellknopf)
if PART == "sehne_ik_knoten":
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    ik = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_TwoBoneIK) if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name() and n.get_name() == SEHNE_IK]
    if len(ik) != 1:
        fail(f"ABP_AshFigur: {SEHNE_IK} nicht gefunden")
    node = ik[0].get_editor_property("node")
    txt = node.export_text()
    txt = re.sub(r"IKBone=\(BoneName=\"[^\"]*\"\)", 'IKBone=(BoneName="hand_r")', txt)
    txt = re.sub(r"EffectorLocationSpace=\w+", "EffectorLocationSpace=BCS_WorldSpace", txt)
    txt = re.sub(r"JointTargetLocationSpace=\w+", "JointTargetLocationSpace=BCS_BoneSpace", txt)
    txt = re.sub(r"JointTarget=\(bUseSocket=False,BoneReference=\(BoneName=\"[^\"]*\"\)", 'JointTarget=(bUseSocket=False,BoneReference=(BoneName="lowerarm_r")', txt)
    txt = re.sub(r"MaxStretchScale=[0-9.]+", f"MaxStretchScale={SEHNE_STRECK:.6f}", txt.replace("bAllowStretching=False", "bAllowStretching=True"))
    node.import_text(txt)
    ik[0].set_editor_property("node", node)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    print(TAG, "sehne_ik_knoten", [x for x in ik[0].get_editor_property("node").export_text().split(",") if "Stretch" in x or "IKBone" in x or "EffectorLocationSpace" in x],
          eal.save_loaded_asset(abp, only_if_is_dirty=False))

# S7even 19.10. mittags: die Beugung drehte den Bogen mit (Anker 21 cm neben der Zuglinie) -> Gegendrehung am Handgelenk hand_l
# (Knoten aus add_bogen.mjs ellbogen_gegen): Elternraum (Unterarm), additiv, AshEllbogenGegenRot = Umkehrung von AshEllbogenRot.
# Nach jeder Änderung von ELLBOGEN_GRAD/ELLBOGEN_ACHSE (Teil ellbogen_knoten) diesen Teil mitlaufen lassen
if PART == "ellbogen_gegen_knoten":
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    unreal.SystemLibrary.collect_garbage()
    mods = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_ModifyBone) if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name()]
    knochen = lambda n: str(n.get_editor_property("node").get_editor_property("bone_to_modify").get_editor_property("bone_name"))
    frei = [n for n in mods if knochen(n) == "hand_l"] or [n for n in mods if knochen(n) in ("None", "")]
    if len(frei) != 1:
        fail(f"ABP_AshFigur: {len(frei)} freie Transform-Knoten (erwartet 1 aus add_bogen.mjs ellbogen_gegen): {[(n.get_name(), knochen(n)) for n in mods]}")
    k = frei[0]
    node = k.get_editor_property("node")
    br = node.get_editor_property("bone_to_modify")
    br.set_editor_property("bone_name", "hand_l")
    node.set_editor_property("bone_to_modify", br)
    node.set_editor_property("translation_mode", unreal.BoneModificationMode.BMM_IGNORE)
    node.set_editor_property("scale_mode", unreal.BoneModificationMode.BMM_IGNORE)
    node.set_editor_property("rotation_mode", unreal.BoneModificationMode.BMM_ADDITIVE)
    node.set_editor_property("rotation_space", unreal.BoneControlSpace.BCS_PARENT_BONE_SPACE)
    k.set_editor_property("node", node)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    cdo = unreal.get_default_object(abp.generated_class())
    rot = unreal.MathLibrary.rotator_from_axis_and_angle(unreal.Vector(*ELLBOGEN_ACHSE), ELLBOGEN_GRAD)
    cdo.set_editor_property("AshEllbogenGegenRot", unreal.MathLibrary.negate_rotator(rot))   # NegateRotator = Umkehrung (über Quaternion)
    abp.modify()
    print(TAG, "ellbogen_gegen_knoten", k.get_name(), cdo.get_editor_property("AshEllbogenRot"), cdo.get_editor_property("AshEllbogenGegenRot"),
          eal.save_loaded_asset(abp, only_if_is_dirty=False))

# S7even 18.10. („abstehender Ellenbogen“ rechts beim Zielen): Unterarm-Drall zurücknehmen – lowerarm_r um DRALL_GRAD zurück, hand_r um
# DRALL_GRAD wieder hin (Hand bleibt gleich ausgerichtet), Drehung um die Knochenachse X im Knochenraum. Knoten: add_bogen.mjs drall
DRALL_GRAD = 0.0   # 19.10.: Drall steckt jetzt in den Animationsdaten (Tools/bogen_drall.py) – Knopf aus, sonst doppelt (vorher 60)
if PART == "drall_knoten":
    import re as _re
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    unreal.SystemLibrary.collect_garbage()
    mods = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_ModifyBone) if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name()]
    knochen = lambda n: str(n.get_editor_property("node").get_editor_property("bone_to_modify").get_editor_property("bone_name"))
    nr = lambda n: int((_re.search(r"_([0-9]+)$", n.get_name()) or [0, "0"])[1])
    # neu = die zwei leeren Knoten; schon eingestellt = der hand_r-Knoten und der jüngste lowerarm_r-Knoten (ein älterer lowerarm_r gehört
    # zur Fackel-Haltung, bewegung_abp.mjs fackel_winkel)
    paar = sorted([n for n in mods if knochen(n) in ("None", "")], key=nr)
    if len(paar) != 2:
        hand = [n for n in mods if knochen(n) == "hand_r"]
        arm = sorted([n for n in mods if knochen(n) == "lowerarm_r"], key=nr)[-1:]
        paar = arm + hand if len(hand) == 1 and len(arm) == 1 and nr(arm[0]) > 1 else []
    if len(paar) != 2:
        fail(f"ABP_AshFigur: {len(paar)} Drall-Knoten (erwartet 2 aus add_bogen.mjs drall): {[(n.get_name(), knochen(n)) for n in mods]}")
    for k, bone in zip(paar, ("lowerarm_r", "hand_r")):   # zuerst angelegt = Unterarm (sitzt in der Kette vor der Hand)
        node = k.get_editor_property("node")
        br = node.get_editor_property("bone_to_modify")
        br.set_editor_property("bone_name", bone)
        node.set_editor_property("bone_to_modify", br)
        node.set_editor_property("translation_mode", unreal.BoneModificationMode.BMM_IGNORE)
        node.set_editor_property("scale_mode", unreal.BoneModificationMode.BMM_IGNORE)
        node.set_editor_property("rotation_mode", unreal.BoneModificationMode.BMM_ADDITIVE)
        node.set_editor_property("rotation_space", unreal.BoneControlSpace.BCS_BONE_SPACE)
        k.set_editor_property("node", node)
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    cdo = unreal.get_default_object(abp.generated_class())
    cdo.set_editor_property("AshDrallArmRot", unreal.Rotator(roll=-DRALL_GRAD, pitch=0.0, yaw=0.0))
    cdo.set_editor_property("AshDrallHandRot", unreal.Rotator(roll=DRALL_GRAD, pitch=0.0, yaw=0.0))
    abp.modify()
    print(TAG, "drall_knoten", [(k.get_name(), knochen(k)) for k in paar], DRALL_GRAD, eal.save_loaded_asset(abp, only_if_is_dirty=False))

# ---- Archer Animset Pro (Entwurf docs/superpowers/specs/2026-10-18-bogen-archer-bewegung-design.md, Plan Aufgabe 1)
ARCHER_V = "/Game/Vendor/ArcherAnimsetPro/Animations"
ARCHER_MH = "/Game/Ash/Characters/Animations/Bewegung/MH/Archer"
ARCHER_MESH = "/Game/Vendor/ArcherAnimsetPro/Meshes/UE4_Mannequin/Mesh/SK_Mannequin"
# mit Wurzelweg (der Weg zählt): Drehen, Ausweichen, Treffer, Tod, Sprung – alles andere als In-Place-Fassung
ARCHER_WURZEL = re.compile(r"^(Rotate_|Walk_Rotate|Walk_Turn|Crouch_Turn|Crouch_Trun|Dodge_|Heavy_Hit|Hit_|Crouch_Hit|Death|Crouch_Death|Jump|Crouch_Jump|Landing|Falling)")


def archer_liste():
    """Quell-Pfade (ohne .Objekt): je Animation In-Place oder Root Motion, dazu die 36 Blickrichtungs-Posen"""
    out = []
    for a in sorted(eal.list_assets(f"{ARCHER_V}/InPlace", False, False)):
        n = a.split("/")[-1].split(".")[0]
        suf = n[len("Bow_InPlace_"):]
        out.append(f"{ARCHER_V}/RootMotion/Bow_{suf}" if ARCHER_WURZEL.match(suf) else f"{ARCHER_V}/InPlace/{n}")
    out += sorted(a.split(".")[0] for a in eal.list_assets(f"{ARCHER_V}/AimOffset", False, False))
    return out


if PART == "archer_umrechnen":
    # IK-Rig + Umrechner wie Tools/retarget_combat_anims.py (UE4-Mannequin -> MetaHuman, bewährt bei RTG_CCA_To_MH)
    AN = "/Game/Ash/Characters/Animations"
    at = unreal.AssetToolsHelpers.get_asset_tools()
    SRC, TGT = unreal.RetargetSourceOrTarget.SOURCE, unreal.RetargetSourceOrTarget.TARGET
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    ik_mh = unreal.load_asset("/MetaHumanCharacter/Animation/Retargeting/IK_MH_IKRig")
    src_mesh = unreal.load_asset(ARCHER_MESH)
    if not src_mesh:
        fail(f"{ARCHER_MESH} fehlt")
    ik = unreal.load_asset(f"{AN}/IK_UE4Mannequin_Archer") or at.create_asset("IK_UE4Mannequin_Archer", AN, unreal.IKRigDefinition, unreal.IKRigDefinitionFactory())
    ikc = unreal.IKRigController.get_controller(ik)
    ikc.set_skeletal_mesh(src_mesh)
    ikc.apply_auto_generated_retarget_definition()
    while ikc.get_num_solvers():
        ikc.remove_solver(0)
    ikc.apply_auto_fbik()
    for side in ("Left", "Right"):
        ikc.set_retarget_chain_end_bone(f"{side}Leg", f"ball_{side[0].lower()}")
        ikc.remove_retarget_chain(f"{side}Foot")
    ik.modify()
    eal.save_loaded_asset(ik, only_if_is_dirty=False)
    rtg = unreal.load_asset(f"{AN}/RTG_Archer_To_MH") or at.create_asset("RTG_Archer_To_MH", AN, unreal.IKRetargeter, unreal.IKRetargetFactory())
    rc = unreal.IKRetargeterController.get_controller(rtg)
    rc.set_ik_rig(SRC, ik)
    rc.set_ik_rig(TGT, ik_mh)
    rc.set_preview_mesh(SRC, src_mesh)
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
    for c in unreal.IKRigController.get_controller(ik_mh).get_retarget_chains():
        t = str(c.get_editor_property("chain_name"))
        if t == "Root" or t.endswith("Metacarpal"):
            rc.set_source_chain("None", t)
    try:
        rc.auto_align_all_bones(TGT)
    except Exception as e:
        print(TAG, "Ausrichtung übersprungen:", e)
    rtg.modify()
    eal.save_loaded_asset(rtg, only_if_is_dirty=False)
    liste = archer_liste()
    todo = [eal.find_asset_data(q) for q in liste if not eal.does_asset_exist(f"{ARCHER_MH}/{q.split('/')[-1]}_MH")]
    print(TAG, "archer_umrechnen: Liste", len(liste), "neu", len(todo))
    for k in range(0, len(todo), 40):   # in Häppchen (Speicher)
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(todo[k:k + 40], src_mesh, mh_mesh, rtg, "", "", "", "_MH", ARCHER_MH, False, False, True)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
        unreal.SystemLibrary.collect_garbage()
    doppelt = [q for q in liste if eal.does_asset_exist(f"{ARCHER_MH}/{q.split('/')[-1]}_MH1") or eal.does_asset_exist(f"{ARCHER_MH}/{q.split('/')[-1]}_MH_1")]
    print(TAG, "archer_umrechnen fertig", sum(eal.does_asset_exist(f"{ARCHER_MH}/{q.split('/')[-1]}_MH") for q in liste), "von", len(liste), "Doppel", doppelt[:5])

if PART == "archer_pruefen":
    # Aufgabe 1 Prüfung: alle da, keine _MH1-Kopien, Ellbogen/Knie wie im Original, Fuß-Tempo plausibel
    import math
    liste = archer_liste()
    fehlt = [q.split("/")[-1] for q in liste if not eal.does_asset_exist(f"{ARCHER_MH}/{q.split('/')[-1]}_MH")]
    doppelt = [q.split("/")[-1] for q in liste if eal.does_asset_exist(f"{ARCHER_MH}/{q.split('/')[-1]}_MH1")]
    fehler = []
    if fehlt:
        fehler.append(f"{len(fehlt)} von {len(liste)} fehlen (z. B. {fehlt[:3]})")
    if doppelt:
        fehler.append(f"Doppel-Kopien _MH1: {doppelt[:3]}")

    def winkel(seq, a, b, c, t):
        pa, pb, pc = (_cs(seq, x, t) for x in (a, b, c))
        u, v = (pa - pb).normal(), (pc - pb).normal()
        return math.degrees(math.acos(max(-1.0, min(1.0, u.dot(v)))))
    abw = []
    for n in ("InPlace/Bow_InPlace_Idle_01", "InPlace/Bow_InPlace_Walk_Fwd", "InPlace/Bow_InPlace_Run_Fwd", "InPlace/Bow_InPlace_Idle_Aim_01",
              "InPlace/Bow_InPlace_Crouch_Fwd_Aim", "RootMotion/Bow_Dodge_B_01"):
        q = unreal.load_asset(f"{ARCHER_V}/{n}")
        z = unreal.load_asset(f"{ARCHER_MH}/{n.split('/')[-1]}_MH")
        if not q or not z:
            continue
        L = AL.get_sequence_length(q)
        for t in (0.0, 0.5 * L):
            for sd in "lr":
                for kette in (("upperarm", "lowerarm", "hand"), ("thigh", "calf", "foot")):
                    a = [f"{x}_{sd}" for x in kette]
                    d = abs(winkel(q, *a, t) - winkel(z, *a, t))
                    abw.append((round(d, 1), n.split("/")[-1], kette[1], sd, round(t, 2)))
    abw.sort(reverse=True)
    if abw and abw[0][0] > 10.0:
        fehler.append(f"Gelenkwinkel weichen ab: {abw[:3]}")
    tempo = {n: round(fuss_tempo(unreal.load_asset(f"{ARCHER_MH}/Bow_InPlace_{n}_MH")))
             for n in ("Walk_Fwd", "Run_Fwd", "Crouch_Fwd") if eal.does_asset_exist(f"{ARCHER_MH}/Bow_InPlace_{n}_MH")}
    for n, (lo, hi) in (("Walk_Fwd", (110, 230)), ("Run_Fwd", (260, 480)), ("Crouch_Fwd", (100, 210))):
        if n in tempo and not (lo <= tempo[n] <= hi):
            fehler.append(f"Fuß-Tempo {n} {tempo[n]} außerhalb {lo}–{hi}")
    print(TAG, "archer_pruefen: Liste", len(liste), "fehlt", len(fehlt), "größte Winkel-Abweichungen", abw[:4], "Fuß-Tempo MH", tempo)
    print(TAG, "archer_pruefen", "FAILED " + " | ".join(fehler) if fehler else "PASSED")

# Richtungen der Archer-Mischräume (Grad, wie _RICHTUNG im Bewegungs-Skript); seitlich je eine Führungsfuß-Fassung (LF links, RF rechts)
ARCHER_RICHTUNG = {"Fwd": 0.0, "Fwd_45_R": 45.0, "Right": 90.0, "Bwd_45_R": 135.0, "Bwd": 180.0, "Bwd_45_L": -135.0, "Left": -90.0, "Fwd_45_L": -45.0}
ARCHER_LOOK = {"C": (0, 0), "U": (0, 45), "D": (0, -45), "L": (-45, 0), "R": (45, 0), "LU": (-45, 45), "RU": (45, 45), "LD": (-45, -45), "RD": (45, -45)}


def archer_name(haltung, gang, richtung):
    """MH-Name einer Archer-Fortbewegung: haltung St/StZiel/Cr/CrZiel, gang Walk/Run/None (geduckt), richtung aus ARCHER_RICHTUNG"""
    ziel = haltung.endswith("Ziel")
    if haltung.startswith("Cr"):
        r = richtung
        return f"Bow_InPlace_Crouch_{r}{'_Aim' if ziel else ''}_MH"
    if richtung in ("Left", "Right"):
        fuss = "LF" if richtung == "Left" else "RF"
        if ziel:
            return f"Bow_InPlace_{gang}_{richtung}_{fuss}_Aim_MH" if gang == "Walk" else f"Bow_InPlace_Run_{richtung}_Aim_{fuss}_MH"
        return f"Bow_InPlace_{gang}_{richtung}_{fuss}_MH"
    return f"Bow_InPlace_{gang}_{richtung}{'_Aim' if ziel else ''}_MH"


ARCHER_STAND = {"St": "A_Ash_BowMove_IP_Idle_01", "StZiel": "A_Ash_BowMove_IP_Idle_Aim_01", "Cr": "A_Ash_BowMove_IP_Crouch_Idle", "CrZiel": "A_Ash_BowMove_IP_Crouch_Aim"}
ARCHER_LOOKSET = {"St": "Bow_Idle_LookAt", "StZiel": "Bow_Idle_Aim_LookAt", "Cr": "Bow_Crouch_Idle_LookAt", "CrZiel": "Bow_Crouch_Aim_LookAt"}

if PART == "archer_misch":
    # Aufgabe 2/3: vier Mischräume (Richtung x Tempo, Proben = Fuß-Tempo je Animation) und vier Zielversätze (9 LookAt-Posen, additiv zu C)
    B = "/Game/Ash/Characters/Animations/Bewegung"
    at = unreal.AssetToolsHelpers.get_asset_tools()
    aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
    A = lambda n: unreal.load_asset(f"{ARCHER_MH}/{n}")
    out, tempi = [], {}

    def probe(smp, anim, x, y, rate=1.0):
        s_ = unreal.BlendSample()
        s_.set_editor_property("animation", anim)
        s_.set_editor_property("sample_value", unreal.Vector(x, y, 0))
        s_.set_editor_property("rate_scale", rate)
        smp.append(s_)
    # 18.10. Rutschen seitwärts: obere Reihe (gleiche Animation, schneller) schließt den Mischraum über jeder Richtung ab – sonst liegen
    # Eingaben knapp über dem Proben-Tempo außerhalb und UE mischt die Nachbar-Richtungen (Schräg vor/zurück in Gegenphase) dazu
    OBEN = 600.0
    for h in ("St", "StZiel", "Cr", "CrZiel"):
        ziel = f"{B}/BS_AshArcher_{h}"
        if not eal.does_asset_exist(ziel):
            eal.duplicate_asset(f"{B}/BS_Ash_BowMocap_Stand", ziel)
        bs = unreal.load_asset(ziel)
        smp = []
        for x in (-180.0, -90.0, 0.0, 90.0, 180.0):
            probe(smp, A(ARCHER_STAND[h]), x, 0.0)
        for gang in ((None,) if h.startswith("Cr") else ("Walk", "Run")):
            for r, x in ARCHER_RICHTUNG.items():
                anim = A(archer_name(h, gang, r))
                if not anim:
                    fail(f"{archer_name(h, gang, r)} fehlt")
                v = round(fuss_tempo(anim), 1)
                tempi[(h, gang, r)] = v
                for xx in ((x, -180.0) if r == "Bwd" else (x,)):
                    probe(smp, anim, xx, v)
                    if gang != "Walk":   # schnellste Reihe (Laufen bzw. geduckt)
                        probe(smp, anim, xx, OBEN, round(OBEN / v, 3))
        bs.modify()
        bs.set_editor_property("sample_data", smp)
        bs.set_editor_property("axis_to_scale_animation", unreal.BlendSpaceAxis.BSA_Y)
        bs.set_editor_property("interpolate_using_grid", False)   # Dreiecks-Mischung statt Raster (Raster verschmiert Richtungen)
        aes.open_editor_for_assets([bs])          # Blend-Space-Python-Falle: Raster rechnet nur der Editor neu
        eal.save_loaded_asset(bs, only_if_is_dirty=False)
        aes.close_all_editors_for_asset(bs)
        # Zielversatz
        cc = A(f"{ARCHER_LOOKSET[h]}_C_MH")
        for k in ARCHER_LOOK:
            sq = A(f"{ARCHER_LOOKSET[h]}_{k}_MH")
            sq.set_editor_property("additive_anim_type", unreal.AdditiveAnimationType.AAT_ROTATION_OFFSET_MESH_SPACE)
            sq.set_editor_property("ref_pose_type", unreal.AdditiveBasePoseType.ABPT_ANIM_FRAME)
            sq.set_editor_property("ref_pose_seq", cc)
            sq.set_editor_property("ref_frame_index", 0)
            eal.save_loaded_asset(sq, only_if_is_dirty=False)
        ao_p = f"{B}/AO_AshArcher_{h}"
        ao = unreal.load_asset(ao_p)
        if not ao:
            fac = unreal.AimOffsetBlendSpaceFactoryNew()
            fac.set_editor_property("target_skeleton", cc.get_editor_property("skeleton"))
            ao = at.create_asset(f"AO_AshArcher_{h}", B, unreal.AimOffsetBlendSpace, fac)
        par = list(ao.get_editor_property("blend_parameters"))
        for i, nm in ((0, "Yaw"), (1, "Pitch")):
            par[i].set_editor_property("display_name", nm)
            par[i].set_editor_property("min", -45.0)
            par[i].set_editor_property("max", 45.0)
            par[i].set_editor_property("grid_num", 2)
        ao.set_editor_property("blend_parameters", par)
        smp = []
        for k, (x, y) in ARCHER_LOOK.items():
            probe(smp, A(f"{ARCHER_LOOKSET[h]}_{k}_MH"), float(x), float(y))
        ao.modify()
        ao.set_editor_property("sample_data", smp)
        aes.open_editor_for_assets([ao])
        eal.save_loaded_asset(ao, only_if_is_dirty=False)
        aes.close_all_editors_for_asset(ao)
        out.append((h, len(bs.get_editor_property("sample_data")), len(ao.get_editor_property("sample_data"))))
    # Tempo je Richtung an der Figur: Lauf (stehend) bzw. geduckt, Winkel 0/45/90/135/180 (beide Seiten gemittelt)
    def je_winkel(h, gang):
        w = {0: ["Fwd"], 45: ["Fwd_45_R", "Fwd_45_L"], 90: ["Right", "Left"], 135: ["Bwd_45_R", "Bwd_45_L"], 180: ["Bwd"]}
        return [round(sum(tempi[(h, gang, r)] for r in rs) / len(rs), 1) for rs in w.values()]
    fcdo = unreal.get_default_object(unreal.load_asset(FIGUR).generated_class())
    fcdo.set_editor_property("AshBogenTempoSt", je_winkel("St", "Run"))
    fcdo.set_editor_property("AshBogenTempoCr", je_winkel("Cr", None))
    eal.save_loaded_asset(unreal.load_asset(FIGUR), only_if_is_dirty=False)
    # Leerlauf: nach einer Weile Idle_02 (S7even 18.10.: „B1 und nach einer Zeit B2“); geduckt hat der Satz keine Varianten
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    an = "A_Ash_BowMove_IP_Idle_02"
    text = zeile_text(f"{ARCHER_MH}/{an}", an, "StateSlot", 0.25, 0.25, 1.0, 0.0)
    if "Ash_Bogen_Archer_Leerlauf" in namen:
        rows[namen.index("Ash_Bogen_Archer_Leerlauf")] = ["Ash_Bogen_Archer_Leerlauf", "(Montage=None)", text]
    else:
        rows.append(["Ash_Bogen_Archer_Leerlauf", "(Montage=None)", text])
    buf = io.StringIO()
    csv.writer(buf, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, buf.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    bp = unreal.load_asset(BOGEN)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("LeerlaufZeilen", [unreal.DataTableRowHandle(data_table=dt, row_name="Ash_Bogen_Archer_Leerlauf")])
    cdo.set_editor_property("LeerlaufZeilenCr", [])
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "archer_misch", out, "TempoSt", je_winkel("St", "Run"), "TempoCr", je_winkel("Cr", None), "Gehen", je_winkel("St", "Walk"))

# Aufgabe 4: Dreh-Schritte im Stand; Reihenfolge = AC_AshKampf.BogenDrehZeilen (DrehTick: + 4 geduckt, + 2 bei 180°, + 1 rechts)
ARCHER_DREH = {"L90": "Bow_Rotate_90_L", "R90": "Bow_Rotate_90_R", "L180": "Bow_Rotate_180_L", "R180": "Bow_Rotate_180_R",
               "CrL90": "Bow_Crouch_Turn_90_L", "CrR90": "Bow_Crouch_Turn_90_R", "CrL180": "Bow_Crouch_Turn_180_L", "CrR180": "Bow_Crouch_Trun_180_R"}

DREH_EIN = 0.15   # Prüfer 18.10.: Dreh-Schritte im Stand weich einblenden (die Wurzel-Drehung wirkt im Einblenden nur anteilig – archer_startstopp prüft den Winkel)
if PART == "archer_drehen":
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    vorlage = next(r for r in rows if r[0] == "Faust_Drehen_L90")
    laengen = []
    for k, n in ARCHER_DREH.items():
        pfad = f"{ARCHER_MH}/{n}_MH"
        seq = unreal.load_asset(pfad)
        if not seq:
            fail(f"{pfad} fehlt")
        laengen.append(seq.get_play_length())
        zeile = f"Ash_Bogen_Archer_Drehen_{k}"
        r = [zeile] + list(vorlage[1:])
        r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
        r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{pfad}.{n}_MH'\"", r[2])
        # Prüfer 18.10.: Einblenden 0 ließ den Oberkörper-Zielversatz (bis 45°) in einem Bild verschwinden (Kopf 6–8 cm) -> DREH_EIN
        r[2] = re.sub(r"BlendInTime=[0-9.]+", f"BlendInTime={DREH_EIN:.6f}", r[2])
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
    kcdo.set_editor_property("BogenDrehZeilen", [unreal.DataTableRowHandle(data_table=dt, row_name=f"Ash_Bogen_Archer_Drehen_{k}") for k in ARCHER_DREH])
    kcdo.set_editor_property("BogenDrehLaenge", laengen)
    unreal.BlueprintEditorLibrary.compile_blueprint(kbp)
    kbp.modify()
    print(TAG, "archer_drehen", [round(x, 2) for x in laengen], eal.save_loaded_asset(kbp, only_if_is_dirty=False))

# Aufgabe 4: Anlaufen/Abstoppen als Root-Motion-Montagen (Wurzelweg zählt: Anlauf 1 s bis 277 cm/s, Lauf-Stopp gleitet 1,9 m – die Figur selbst
# beschleunigt in 0,2 s und bremst auf 25 cm, In-Place-Fassungen rutschten). Reihenfolge = AC_AshBogen.AnlaufZeilen (Haltung*4 + Richtung)
# und StoppZeilen (Haltung*8 + Richtung*2 + Fuß); Haltung 0 St (Laufen), 1 StZiel (Gehen mit Zielen), 2 Cr, 3 CrZiel; Richtung 0 vor,
# 1 rechts, 2 zurück, 3 links; Fuß 0 = linker Fuß oben (LU), 1 = rechter (RU). Seitlich beim Anlauf je die Führungsfuß-Fassung wie im Lauf.
ARCHER_AS_RICHTUNG = ("Fwd", "Right", "Bwd", "Left")
ANLAUF_TEMPO = {"St": 1.5, "StZiel": 1.5, "Cr": 1.0, "CrZiel": 1.0}   # Anlauf-Abspieltempo: nach AnlaufDauer (0,45 s) hat die Wurzel etwa das Lauf-Tempo


STOPP_MIND = 0.5


def stopp_einstieg(seq, ziel):
    """Stopp-Montage ohne Ruck: ab dem Bild, in dem die Wurzel das Lauf-Tempo ziel hat (nach dem schnellsten Bild); ist die Animation
    langsamer als ziel, ab dem schnellsten Bild und entsprechend schneller (0,7..1,8). -> (Startzeit, Abspieltempo)"""
    nf = AL.get_num_frames(seq)
    dt = seq.get_play_length() / max(nf, 1)
    v = [(AL.get_bone_pose_for_frame(seq, "root", f + 1, False).translation - AL.get_bone_pose_for_frame(seq, "root", f, False).translation).length() / dt for f in range(nf)]
    spitze = max(range(len(v)), key=lambda i: v[i])
    if v[spitze] <= ziel:
        start, rate = spitze * dt, min(1.8, max(0.7, ziel / max(v[spitze], 1.0)))
    else:
        start, rate = next((i for i in range(spitze, len(v)) if v[i] <= ziel), spitze) * dt, 1.0
    # mindestens STOPP_MIND s Spielzeit – sonst ist der Rest kürzer als das Ausblenden (0,25 s) und UE blendet die Montage sofort aus
    # (Crouch_Bwd_Stop_RU: 0,68 s lang, ab 0,33 s mit Tempo 1,66 = 0,2 s -> lief nie; Abschluss-Prüfung 18.10.)
    L = seq.get_play_length()
    if (L - start) / rate < STOPP_MIND:
        rate = max(0.7, min(rate, (L - start) / STOPP_MIND))
        if (L - start) / rate < STOPP_MIND:
            start = max(0.0, L - STOPP_MIND * rate)
    return start, rate


def archer_anlauf_name(h, r):
    seite = {"Left": "Left_LF", "Right": "Right_RF"}.get(r, r)
    return {"St": f"Bow_Run_{seite}_Start", "StZiel": f"Bow_Walk_{seite}_Start_Aim", "Cr": f"Bow_Crouch_{r}_Start", "CrZiel": f"Bow_Crouch_{r}_Start_Aim"}[h]


def archer_stopp_name(h, r, f):
    return {"St": f"Bow_Run_{r}_Stop_{f}", "StZiel": f"Bow_Walk_{r}_Aim_Stop_{f}", "Cr": f"Bow_Crouch_{r}_Stop_{f}", "CrZiel": f"Bow_Crouch_{r}_Stop_{f}_Aim"}[h]


if PART == "archer_startstopp":
    HALT = ("St", "StZiel", "Cr", "CrZiel")
    anlauf = [archer_anlauf_name(h, r) for h in HALT for r in ARCHER_AS_RICHTUNG]
    stopp = [archer_stopp_name(h, r, f) for h in HALT for r in ARCHER_AS_RICHTUNG for f in ("LU", "RU")]
    RM = f"{ARCHER_V}/RootMotion"
    fehlt = [n for n in anlauf + stopp if not eal.does_asset_exist(f"{RM}/{n}")]
    if fehlt:
        fail(f"Quellen fehlen: {fehlt[:5]}")
    mh_mesh = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    rtg = unreal.load_asset("/Game/Ash/Characters/Animations/RTG_Archer_To_MH")
    todo = [eal.find_asset_data(f"{RM}/{n}") for n in anlauf + stopp if not eal.does_asset_exist(f"{ARCHER_MH}/{n}_MH")]
    for k in range(0, len(todo), 40):
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(todo[k:k + 40], unreal.load_asset(ARCHER_MESH), mh_mesh, rtg, "", "", "", "_MH", ARCHER_MH, False, False, True)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
        unreal.SystemLibrary.collect_garbage()
    weg = {}
    for n in anlauf + stopp:
        seq = unreal.load_asset(f"{ARCHER_MH}/{n}_MH")
        if not seq.get_editor_property("enable_root_motion") or seq.get_editor_property("force_root_lock"):
            seq.set_editor_property("enable_root_motion", True)
            seq.set_editor_property("force_root_lock", False)
            eal.save_loaded_asset(seq, only_if_is_dirty=False)
        nf = AL.get_num_frames(seq)
        weg[n] = round((AL.get_bone_pose_for_frame(seq, "root", nf, False).translation - AL.get_bone_pose_for_frame(seq, "root", 0, False).translation).length())
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    handles, laengen, einstieg = {"Anlauf": [], "Stopp": []}, [], []
    fcdo = unreal.get_default_object(unreal.load_asset(FIGUR).generated_class())
    t_st, t_cr, za = list(fcdo.get_editor_property("AshBogenTempoSt")), list(fcdo.get_editor_property("AshBogenTempoCr")), fcdo.get_editor_property("AshBogenZielAnteil")
    lauf_tempo = {"St": t_st, "StZiel": [za * x for x in t_st], "Cr": t_cr, "CrZiel": [za * x for x in t_cr]}
    winkel = {"Fwd": 0, "Right": 2, "Bwd": 4, "Left": 2}   # Index in AshBogenTempoSt/Cr (0/45/90/135/180°)
    halt_von = {n: (h, r) for h in HALT for r in ARCHER_AS_RICHTUNG for n in [archer_anlauf_name(h, r)] + [archer_stopp_name(h, r, f) for f in ("LU", "RU")]}
    def links_oben(n):
        sq = unreal.load_asset(f"{ARCHER_MH}/{n}_MH")
        h_, r_ = halt_von[n]
        t0 = stopp_einstieg(sq, lauf_tempo[h_][winkel[r_]])[0]
        return _cs(sq, "ball_l", t0).z > _cs(sq, "ball_r", t0).z
    sortiert = []
    for i in range(0, len(stopp), 2):
        a_, b_ = stopp[i], stopp[i + 1]
        la, lb = links_oben(a_), links_oben(b_)
        sortiert += [b_, a_] if (not la and lb) else [a_, b_]
        if la == lb:
            print(TAG, "Stopp-Fuß gleich bei", a_, b_, "links oben" if la else "rechts oben")
    for art, liste_ in (("Anlauf", anlauf), ("Stopp", sortiert)):
        for n in liste_:
            zeile = f"Ash_Bogen_Archer_{art}_{n[4:]}"
            h, rr = halt_von[n]
            seq = unreal.load_asset(f"{ARCHER_MH}/{n}_MH")
            if art == "Anlauf":
                start, rate = 0.0, ANLAUF_TEMPO[h]
            else:
                start, rate = stopp_einstieg(seq, lauf_tempo[h][winkel[rr]])
                laengen.append(round((seq.get_play_length() - start) / rate, 3))
                einstieg.append((n[4:], round(start, 2), round(rate, 2)))
            r = [zeile, "(Montage=None)", zeile_text(f"{ARCHER_MH}/{n}_MH", f"{n}_MH", "StateSlot", 0.15, 0.25, rate, start)]
            if zeile in namen:
                rows[namen.index(zeile)] = r
            else:
                rows.append(r)
                namen.append(zeile)
            handles[art].append(zeile)
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    bp = unreal.load_asset(BOGEN)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("AnlaufZeilen", [unreal.DataTableRowHandle(data_table=dt, row_name=z) for z in handles["Anlauf"]])
    cdo.set_editor_property("StoppZeilen", [unreal.DataTableRowHandle(data_table=dt, row_name=z) for z in handles["Stopp"]])
    cdo.set_editor_property("StoppLaenge", laengen)
    cdo.set_editor_property("AnlaufAn", True)
    cdo.set_editor_property("StoppAn", True)
    cdo.set_editor_property("AnlaufDauer", 0.45)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "archer_startstopp: umgerechnet", len(todo), "Zeilen", len(handles["Anlauf"]), "+", len(handles["Stopp"]),
          "Wurzelweg Anlauf St", [weg[n] for n in anlauf[:4]], "Stopp St", [weg[n] for n in stopp[:8]], "Stopp-Einstieg (Zeile, ab s, Tempo)", einstieg)

# Aufgabe 5a: Treffer und Tod aus dem Archer-Satz; Listen an der Figur mit 8 Plätzen: Richtung w (0 vorn, 1 hinten, 2 links, 3 rechts),
# + 4 beim Zielen/Spannen. Treffer auf der Stelle (Rückstoß macht das Spiel; die Root-Motion-Taumler 1,1–1,5 m bleiben für schwere
# Treffer). Tod: Treffer von vorn -> fällt nach hinten (Beckenmessung 18.10.: St 05 hinten, 01 vorn, 03 rechts, 04 links; Cr 04/01/02/03)
ARCHER_TREFFER = {"St": ["Bow_Hit_Reaction_InPlace_F_01", "Bow_Hit_Reaction_InPlace_B_01", "Bow_Hit_Reaction_InPlace_L_01", "Bow_Hit_Reaction_InPlace_R_01"],
                  "Cr": ["Bow_Crouch_Hit_Reaction_InPlace_01", "Bow_Crouch_Hit_Reaction_InPlace_02", "Bow_Crouch_Hit_Reaction_InPlace_01", "Bow_Crouch_Hit_Reaction_InPlace_01"]}
ARCHER_TREFFER_VORN = ["Bow_Hit_Reaction_InPlace_F_01", "Bow_Hit_Reaction_InPlace_F_02", "Bow_Hit_Reaction_InPlace_F_03"]
ARCHER_TOD = {"St": ["Bow_Death_05", "Bow_Death_01", "Bow_Death_03", "Bow_Death_04"], "Cr": ["Bow_Death_Crouch_04", "Bow_Death_Crouch_01", "Bow_Death_Crouch_02", "Bow_Death_Crouch_03"]}

if PART == "archer_treffer_tod":
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    fig = unreal.load_asset(FIGUR)
    fcdo = unreal.get_default_object(fig.generated_class())
    v_treffer = next(r for r in rows if r[0] == "Ash_HitReact_F")
    v_tod = next(r for r in rows if r[0] == str(fcdo.get_editor_property("AshTodNormal").row_name))

    def zeile(name, vorlage, anim):
        pfad = f"{ARCHER_MH}/{anim}_MH"
        if not eal.does_asset_exist(pfad):
            fail(f"{pfad} fehlt")
        r = [name] + list(vorlage[1:])
        r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
        r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{pfad}.{anim}_MH'\"", r[2])
        if name in namen:
            rows[namen.index(name)] = r
        else:
            rows.append(r)
            namen.append(name)
        return unreal.DataTableRowHandle(data_table=dt, row_name=name)
    listen = {}
    for art, tabelle, vorlage in (("Treffer", ARCHER_TREFFER, v_treffer), ("Tod", ARCHER_TOD, v_tod)):
        for h in ("St", "Cr"):
            listen[(art, h)] = [zeile(f"Ash_Bogen_Archer_{art}_{h}_{w}{z}", vorlage, a + suf) for z, suf in (("", ""), ("_Ziel", "_Aim")) for w, a in enumerate(tabelle[h])]
    vorn = [zeile(f"Ash_Bogen_Archer_Treffer_St_Vorn{k}", v_treffer, a) for k, a in enumerate(ARCHER_TREFFER_VORN)]
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    fcdo.set_editor_property("BogenTreffer", listen[("Treffer", "St")])
    fcdo.set_editor_property("BogenTrefferCr", listen[("Treffer", "Cr")])
    fcdo.set_editor_property("BogenTrefferVorn", vorn)
    fcdo.set_editor_property("BogenTod", listen[("Tod", "St")])
    fcdo.set_editor_property("BogenTodCr", listen[("Tod", "Cr")])
    unreal.BlueprintEditorLibrary.compile_blueprint(fig)
    fig.modify()
    print(TAG, "archer_treffer_tod", eal.save_loaded_asset(fig, only_if_is_dirty=False), [str(x.row_name) for x in fcdo.get_editor_property("BogenTod")])

# Aufgabe 5b: Ausweichen aus dem Archer-Satz mit echtem Wurzelweg (vorn 210, hinten 98, links 94, rechts 132 cm – Füße rutschen nicht;
# die Mocap-Kopien schoben 150 cm mit eingerechnetem Weg). AC_AshDodge.BogenAnims: 16 Plätze = Wahl 0..7 (0 vorn, 1 zurück, 2 links,
# 3 rechts, 4/5 Diagonalen vorn -> vorn, 6/7 hinten -> zurück), + 8 beim Zielen/Spannen. Geduckt bleiben die Mocap-Zeilen (Archer hat keine).
# Prüfer 18.10.: Bogen-Ausweichen bis zum Ende des Wegs (99 % nach ~0,8 s) statt nach 0,45 s abgewürgt, dann weich ausblenden
AUSWEICHEN_EIN, AUSWEICHEN_DAUER, AUSWEICHEN_AUS = 0.15, 0.8, 0.25

if PART == "archer_ausweichen":
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    vorlage = next(r for r in rows if r[0] == "Ash_Dodge_Roll")
    for d in "FBLR":
        for z, suf in (("", ""), ("_Ziel", "_Aim")):
            anim = f"Bow_Dodge_{d}_01{suf}_MH"
            zeile = f"Ash_Bogen_Archer_Ausweichen_{d}{z}"
            r = [zeile] + list(vorlage[1:])
            r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
            r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{ARCHER_MH}/{anim}.{anim}'\"", r[2])
            # Prüfer 18.10.: 0,05 s Einblenden ließ die Pose aus dem Laufen springen -> AUSWEICHEN_EIN
            r[2] = re.sub(r"BlendInTime=[0-9.]+", f"BlendInTime={AUSWEICHEN_EIN:.6f}", r[2])
            # die Rollen-Vorlage blendet 0,5 s vor dem Ende aus (BlendOutTriggerTime) – links liegt dort der halbe Weg (kam nur 78 % an);
            # das Ende macht AC_AshDodge.EndRoll nach BogenSekunden
            r[2] = re.sub(r"BlendOutTriggerTime=-?[0-9.]+", "BlendOutTriggerTime=-1.000000", r[2])
            if zeile in namen:
                rows[namen.index(zeile)] = r
            else:
                rows.append(r)
                namen.append(zeile)
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    dbp = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshDodge")
    dcdo = unreal.get_default_object(dbp.generated_class())
    reihe = ["F", "B", "L", "R", "F", "F", "B", "B"]
    dcdo.set_editor_property("BogenAnims", [unreal.DataTableRowHandle(data_table=dt, row_name=f"Ash_Bogen_Archer_Ausweichen_{d}{z}") for z in ("", "_Ziel") for d in reihe])
    dcdo.set_editor_property("BogenSekunden", AUSWEICHEN_DAUER)
    dcdo.set_editor_property("BogenAusblend", AUSWEICHEN_AUS)
    unreal.BlueprintEditorLibrary.compile_blueprint(dbp)
    dbp.modify()
    print(TAG, "archer_ausweichen", eal.save_loaded_asset(dbp, only_if_is_dirty=False), [str(x.row_name) for x in dcdo.get_editor_property("BogenAnims")][:4])

# Aufgabe 5c: von einer Kante fallen -> Archer-Fallschleife (Kopie ohne Root Motion: die Schleife hat keinen Wurzelweg und würde sonst den
# Schwung nach vorn auf 0 setzen), danach Bow_Landing (32 cm Abfang-Schritt, Root Motion). Der Sprung selbst bleibt Mocap (Archer hat
# keinen Absprung nach oben). SprungZeilen/LandeZeilen Platz 3 (SprungArt 3 = fallen, BgSprung).
if PART == "archer_fallen":
    quelle, ziel = f"{ARCHER_MH}/A_Ash_BowMove_Falling_Loop", f"{ARCHER_MH}/A_Ash_BowMove_Falling_Loop_Edit"
    if not eal.does_asset_exist(ziel):
        eal.duplicate_asset(quelle, ziel)
    kopie = unreal.load_asset(ziel)
    kopie.set_editor_property("enable_root_motion", False)
    kopie.set_editor_property("force_root_lock", True)
    eal.save_loaded_asset(kopie, only_if_is_dirty=False)
    zeilen = {"Ash_Bogen_Archer_Fallen": zeile_text(ziel, "A_Ash_BowMove_Falling_Loop_Edit", "DefaultSlot", 0.2, 0.15, 1.0, 0.0).replace("LoopCount=1,", "LoopCount=50,"),
              "Ash_Bogen_Archer_Landung": zeile_text(f"{ARCHER_MH}/A_Ash_BowMove_Landing", "A_Ash_BowMove_Landing", "DefaultSlot", 0.08, 0.2, 1.0, 0.0)}
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    for name, text in zeilen.items():
        if name in namen:
            rows[namen.index(name)] = [name, "(Montage=None)", text]
        else:
            rows.append([name, "(Montage=None)", text])
    buf = io.StringIO()
    csv.writer(buf, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, buf.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    bp = unreal.load_asset(BOGEN)
    cdo = unreal.get_default_object(bp.generated_class())
    H = lambda n: unreal.DataTableRowHandle(data_table=dt, row_name=n)
    cdo.set_editor_property("SprungZeilen", [H(f"Ash_Bogen_Sprung_{a}") for a in SPRUNG_ARTEN] + [H("Ash_Bogen_Archer_Fallen")])
    cdo.set_editor_property("LandeZeilen", [H(f"Ash_Bogen_Landung_{a}") for a in SPRUNG_ARTEN] + [H("Ash_Bogen_Archer_Landung")])
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "archer_fallen", eal.save_loaded_asset(bp, only_if_is_dirty=False), [str(x.row_name) for x in cdo.get_editor_property("SprungZeilen")])

# Aufgabe 5d: Zielen-Ablauf aus dem Archer-Satz (alles Kanal UpperBody, die Beine laufen weiter). Messung 18.10.: Zielhaltung ist halb gespannt
# (Hände 67 cm), Aim_Pull zieht in 1,5 s auf 75 cm, Shoot_2_Aim zieht auf 85 cm, lässt bei ~0,45 s los und legt nach.
# Spannen: Original Aim_Pull mit Tempo 1,5 (voll nach 1 s Spannzeit), ab 0,6 s übernimmt die Halte-Zeile = dasselbe Original am Endstand
# fast angehalten (Tempo HALTEN_TEMPO -> ~10 s). S7even 18.10. morgens „fetter Unterarm“: die frühere Kopie Aim_Pull_Halten (alle Spuren neu
# geschrieben) hatte gestauchte Armknochen (72 %) – AnimationLibrary liefert die Werte nach der Längen-Umrechnung, geschrieben wurden sie
# als Rohwerte und beim Abspielen noch einmal umgerechnet. Deshalb keine Kopie mehr.
# Schuss: Zeile startet am Loslass-Moment (Pfeil fliegt beim Loslassen der Taste), Schuss-Ton dort.
# Prüfer 18.10.: Heben/Senken (nur im Stand, add_bogen BgZielWechsel). Senken beginnt in der gehaltenen Zielpose -> fast sofort; Heben
# beginnt am Anfang der Stand-Animation, die Figur steht aber irgendwo im Leerlauf-Zyklus -> kurz einblenden. Schuss: die Schuss-
# Animationen haben eigene Zughaltung, am Loslass-Moment 21–35 cm neben der gehaltenen Pose -> nicht 0,05 s, sondern SCHUSS_EIN
ZIEL_EIN, ZIEL_AUS_EIN, SCHUSS_EIN = 0.15, 0.05, 0.12
HALTEN_AB, HALTEN_TEMPO = 1.45, 0.005   # Halte-Zeile ab 1,45 s des Originals (1,5 s lang): (1,5 - 1,45) / 0,005 = 10 s > Spannzeit 1 s + ZitternEnde 8 s


def loslass_zeit(seq):
    """Loslass-Moment: nach dem größten Handabstand das erste Bild, ab dem der Abstand schnell sinkt (> 3 cm je 1/60 s)"""
    L = seq.get_play_length()
    ts = [i / 60.0 for i in range(int(L * 60))]
    d = [(_cs(seq, "hand_r", t) - _cs(seq, "hand_l", t)).length() for t in ts]
    spitze = max(range(len(d) // 2), key=lambda i: d[i])
    return next((ts[i] for i in range(spitze, len(d) - 1) if d[i] - d[i + 1] > 3.0), ts[spitze])


if PART == "archer_zielen":
    # 1) Zeilen
    A = lambda n: unreal.load_asset(f"{ARCHER_MH}/{n}_MH")
    los = {n: round(loslass_zeit(A(n)), 3) for n in ("Bow_InPlace_Shoot_2_Aim", "Bow_InPlace_Shoot_2_Aim_02", "Bow_InPlace_Crouch_Shoot_2_Aim", "Bow_InPlace_Crouch_Shoot_2_Aim_02")}
    T = lambda n, ein, aus, rate, start: zeile_text(f"{ARCHER_MH}/{n}_MH", f"{n}_MH", "UpperBody", ein, aus, rate, start)
    zeilen = {"Ash_Bogen_Archer_Spannen": T("Bow_InPlace_Aim_Pull", 0.2, 0.25, 1.5, 0.0),
              "Ash_Bogen_Archer_Halten": T("Bow_InPlace_Aim_Pull", 0.3, 0.25, HALTEN_TEMPO, HALTEN_AB),
              "Ash_Bogen_Archer_Schuss_St": T("Bow_InPlace_Shoot_2_Aim", SCHUSS_EIN, 0.25, 1.0, los["Bow_InPlace_Shoot_2_Aim"]),
              "Ash_Bogen_Archer_Schuss_Hart_St": T("Bow_InPlace_Shoot_2_Aim_02", SCHUSS_EIN, 0.25, 1.0, los["Bow_InPlace_Shoot_2_Aim_02"]),
              "Ash_Bogen_Archer_Schuss_Cr": T("Bow_InPlace_Crouch_Shoot_2_Aim", SCHUSS_EIN, 0.25, 1.0, los["Bow_InPlace_Crouch_Shoot_2_Aim"]),
              "Ash_Bogen_Archer_Schuss_Hart_Cr": T("Bow_InPlace_Crouch_Shoot_2_Aim_02", SCHUSS_EIN, 0.25, 1.0, los["Bow_InPlace_Crouch_Shoot_2_Aim_02"]),
              "Ash_Bogen_Archer_ZielAn_St": T("Bow_InPlace_Idle_2_Aim_Fast", ZIEL_EIN, 0.2, 1.0, 0.0),
              "Ash_Bogen_Archer_ZielAn_Cr": T("Bow_InPlace_Crouch_Idle_2_Aim_Fast", ZIEL_EIN, 0.2, 1.0, 0.0),
              "Ash_Bogen_Archer_ZielAus": T("Bow_InPlace_Aim_2_Idle", ZIEL_AUS_EIN, 0.25, 1.0, 0.0)}
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    for name, text in zeilen.items():
        if name in namen:
            rows[namen.index(name)] = [name, "(Montage=None)", text]
        else:
            rows.append([name, "(Montage=None)", text])
    buf = io.StringIO()
    csv.writer(buf, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, buf.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    # 3) Töne: Sehne beim Spannen, Schuss am Loslass-Moment (Hart mit Nachschwingen) – wie TOENE bei den Mocap-Animationen
    toene = {"A_Ash_BowMove_IP_Aim_Pull": [(0.02, "String/SC_Bow_String_Start")]}
    for n, t in los.items():
        toene[f"{n}_MH"] = [(t + 0.01, "Shoot/SC_Bow_Shoot")] + ([(t + 0.05, "Shoot/SC_Bow_Shoot_StringVibration")] if n.endswith("_02") else [])
    for anim, liste_ in toene.items():
        sq = unreal.load_asset(f"{ARCHER_MH}/{anim}")
        if "AshTon" in [str(t) for t in AL.get_animation_notify_track_names(sq)]:
            AL.remove_animation_notify_events_by_track(sq, "AshTon")
        else:
            AL.add_animation_notify_track(sq, "AshTon")
        for t, ton in liste_:
            ev = AL.add_animation_notify_event(sq, "AshTon", t, unreal.AnimNotify_PlaySound)
            ev.set_editor_property("sound", unreal.load_asset(f"{BOW_SND}/{ton}"))
        sq.modify()
        eal.save_loaded_asset(sq, only_if_is_dirty=False)
    # 4) Bogen-Bauteil
    bp = unreal.load_asset(BOGEN)
    cdo = unreal.get_default_object(bp.generated_class())
    H = lambda n: unreal.DataTableRowHandle(data_table=dt, row_name=n)
    for var, n in (("SpannZeile", "Spannen"), ("HaltZeile", "Halten"), ("SchussZeileSt", "Schuss_St"), ("SchussZeileCr", "Schuss_Cr"), ("SchussHartSt", "Schuss_Hart_St"),
                   ("SchussHartCr", "Schuss_Hart_Cr"), ("ZielAnSt", "ZielAn_St"), ("ZielAnCr", "ZielAn_Cr"), ("ZielAus", "ZielAus")):
        cdo.set_editor_property(var, H(f"Ash_Bogen_Archer_{n}"))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "archer_zielen: Loslass-Moment", los, eal.save_loaded_asset(bp, only_if_is_dirty=False))

# S7even 18.10. morgens: „Die Bewegungen sollen gleich schnell wie die normalen Bewegungen“ -> Bogen-Tempo = ESRPG-Tempo ohne Bogen
# (RunSpeed in jede Richtung, CrouchSpeed geduckt, SprintSpeed); die Füße passen trotzdem: Mischräume spielen über die obere Probenreihe
# (600, Abspieltempo 600/Fuß-Tempo) entsprechend schneller, die Sprint-Animation bekommt das Abspieltempo SprintSpeed / Fuß-Tempo.
# Zielen bleibt anteilig langsamer (AshBogenZielAnteil). Danach archer_startstopp (Stopp-Einstieg hängt am Tempo).
if PART == "archer_tempo":
    fig = unreal.load_asset(FIGUR)
    fcdo = unreal.get_default_object(fig.generated_class())
    lauf, duck, sprint = fcdo.get_editor_property("RunSpeed"), fcdo.get_editor_property("CrouchSpeed"), fcdo.get_editor_property("SprintSpeed")
    fcdo.set_editor_property("AshBogenTempoSt", [lauf] * 5)
    fcdo.set_editor_property("AshBogenTempoCr", [duck] * 5)
    fcdo.set_editor_property("AshBogenSprintTempo", sprint)
    unreal.BlueprintEditorLibrary.compile_blueprint(fig)
    fig.modify()
    eal.save_loaded_asset(fig, only_if_is_dirty=False)
    # Sprint-Animation schneller abspielen (sonst rutschen die Füße bei SprintSpeed)
    sp = unreal.load_asset(f"{MH}/A_Ash_BowMocap_Sprint")
    rate = round(sprint / max(fuss_tempo(sp), 1.0), 3)
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    getan = []
    for k in unreal.ObjectIterator(unreal.AnimGraphNode_SequencePlayer):
        if k.get_outermost() != abp.get_outermost() or "TRASH" in k.get_path_name():
            continue
        nd = k.get_editor_property("node")
        seq = nd.get_editor_property("sequence")
        if seq and seq.get_name() == "A_Ash_BowMocap_Sprint":
            nd.set_editor_property("play_rate", rate)
            k.set_editor_property("node", nd)
            getan.append(k.get_name())
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    abp.modify()
    print(TAG, "archer_tempo: Laufen", lauf, "geduckt", duck, "Sprint", sprint, "Sprint-Abspieltempo", rate, getan, eal.save_loaded_asset(abp, only_if_is_dirty=False))

# Prüfer 18.10. (Übergänge): Zielen an/aus, Ducken/Aufstehen und Sprint an/aus wechselten zwischen Laufzyklen, die nicht im Takt sind ->
# alle Archer-Lauf-Sätze + Bow_Sprint in einer Takt-Gruppe (gleicher Fuß zur gleichen Zeit). Die Weichen-Zeiten (0,35 s) setzt
# add_bogen.mjs weichen (Wert steht am Pin, die Knoten-Eigenschaft blend_time wirkt nicht)
TAKT_GRUPPE = "AshBogenBeine"
if PART == "archer_weichen":
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    takt = []
    for cls, feld in ((unreal.AnimGraphNode_BlendSpacePlayer, "blend_space"), (unreal.AnimGraphNode_SequencePlayer, "sequence")):
        for k in unreal.ObjectIterator(cls):
            if k.get_outermost() != abp.get_outermost() or "TRASH" in k.get_path_name():
                continue
            nd = k.get_editor_property("node")
            a_ = nd.get_editor_property(feld)
            if a_ and (a_.get_name().startswith("BS_AshArcher_") or a_.get_name() == "A_Ash_BowMocap_Sprint"):
                nd.set_editor_property("group_name", TAKT_GRUPPE)
                nd.set_editor_property("method", unreal.AnimSyncMethod.SYNC_GROUP)
                nd.set_editor_property("group_role", unreal.AnimGroupRole.CAN_BE_LEADER)
                k.set_editor_property("node", nd)
                takt.append(a_.get_name())
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    abp.modify()
    print(TAG, "archer_weichen: Takt-Gruppe", TAKT_GRUPPE, sorted(takt), eal.save_loaded_asset(abp, only_if_is_dirty=False))

if PART == "archer_abp":
    # ABP_AshFigur: Mocap-Mischräume/Zielversätze -> Archer (nach Asset-Namen; die geduckten Knoten in Aufgabe 3 über ihre Namen)
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    unreal.SystemLibrary.collect_garbage()
    B = "/Game/Ash/Characters/Animations/Bewegung"
    tausch = {"BS_Ash_BowMocap_Patrol": "BS_Ash_BowMove_Stand", "BS_Ash_BowMocap_Stand": "BS_Ash_BowMove_Stand_Aim", "AO_Ash_BowMocap_Stand": "AO_Ash_BowMove_Stand_Aim",
              "AO_Ash_BowMocap_Crouch": "AO_Ash_BowMove_Crouch_Aim"}
    knoten = [n for n in unreal.ObjectIterator(unreal.AnimGraphNode_BlendSpacePlayer) if n.get_outermost() == abp.get_outermost() and "TRASH" not in n.get_path_name()]
    # Aufgabe 3: beide geduckten Knoten spielen BS_Ash_BowMocap_Crouch – getrennt nach Knoten (Weiche AshIsCrouching ohne Zielen: _3, mit Zielen: _5)
    geduckt = {"AnimGraphNode_BlendSpacePlayer_3": "BS_Ash_BowMove_Crouch", "AnimGraphNode_BlendSpacePlayer_5": "BS_Ash_BowMove_Crouch_Aim"}
    getan = []
    for k in knoten:
        nd = k.get_editor_property("node")
        bs = nd.get_editor_property("blend_space")
        if bs and bs.get_name() == "BS_Ash_BowMocap_Crouch" and k.get_name() in geduckt:
            neu_bs = unreal.load_asset(f"{B}/{geduckt[k.get_name()]}")
            nd.set_editor_property("blend_space", neu_bs)
            k.set_editor_property("node", nd)
            getan.append((k.get_name(), bs.get_name(), neu_bs.get_name()))
        elif bs and bs.get_name() in tausch:
            neu_bs = unreal.load_asset(f"{B}/{tausch[bs.get_name()]}")
            nd.set_editor_property("blend_space", neu_bs)
            k.set_editor_property("node", nd)
            getan.append((k.get_name(), bs.get_name(), neu_bs.get_name()))
    unreal.BlueprintEditorLibrary.compile_blueprint(abp)
    abp.modify()
    print(TAG, "archer_abp", getan, eal.save_loaded_asset(abp, only_if_is_dirty=False))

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
    # S7even 19.10. abends: Pfeilachse lief mitten durchs Holz -> je Bogen halbe Bogendicke + halber Pfeil zur Seite (bewegung_abp.mjs bogen_pfeil)
    cdo.set_editor_property("PfeilSeite", [float(r.get("pfeil_seite") or 0.0) for r in rows])
    cdo.set_editor_property("BogenKlassen", [r.get("klasse") or "" for r in rows])   # Klassenname des Gegenstands in der Hand (BgBogenIndex vor dem ersten Spannen)
    cdo.set_editor_property("MinSpann", MIN_SPANN)
    cdo.set_editor_property("TempoMin", TEMPO_MIN)
    cdo.set_editor_property("PfeilArten", PFEILARTEN)
    # 19.10. abends: seit Essential (essential_werte) zeigen SpannZeile/SchussZeile* auf Ash_Bogen_Ess_*; die Archer-Zeilen hier nur noch,
    # solange die Ess-Zeilen fehlen. (Ein „werte“-Lauf hatte SpannZeile/SchussZeileSt auf Archer zurückgesetzt – zwei Spann-Animationen
    # hintereinander, S7even 19.10. abends; gefunden über check_bogen.py spann_zuck: Montage zeigte A_Ash_BowMocap_Draw.)
    if "Ash_Bogen_Ess_Spannen_St" not in [str(n) for n in unreal.DataTableFunctionLibrary.get_data_table_row_names(dt)]:
        cdo.set_editor_property("SpannZeile", unreal.DataTableRowHandle(data_table=dt, row_name=SPANN_ZEILE))
        cdo.set_editor_property("SchussZeileSt", unreal.DataTableRowHandle(data_table=dt, row_name=SCHUSS_ZEILE_ST))
        cdo.set_editor_property("SchussZeileCr", unreal.DataTableRowHandle(data_table=dt, row_name=SCHUSS_ZEILE_CR))
    cdo.set_editor_property("PfeilHandle", unreal.DataTableRowHandle(data_table=unreal.load_asset(DT_PROJ), row_name=PFEIL_HANDLE))
    # LeerlaufZeilen/-Cr, SprungZeilen, LandeZeilen setzt der Teil „mocap“ (S7even 17.10.: Ganzkörper aus dem Mocap-Paket)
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
    for pfad in (BOGEN, PFEIL, FIGUR, STECKT, "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur", "/Game/Ash/Systems/Combat/AC_AshKampf", "/Game/Ash/Systems/Combat/AC_AshDodge",
                 "/Game/Ash/Items/ABP_AshBogenBiegen"):
        if not eal.does_asset_exist(pfad):
            continue
        bp = unreal.load_asset(pfad)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        st = str(bp.get_editor_property("status"))
        if "ERROR" in st.upper():
            fail(f"{pfad}: {st}")
        out.append((pfad.split("/")[-1], st.split(".")[-1], eal.save_loaded_asset(bp, only_if_is_dirty=False)))
    print(TAG, "speichern", out)


# ---- Essential Bow (19.10., Plan docs/superpowers/plans/2026-10-19-bogen-essential-zielen.md Aufgabe 1):
# Zielen/Ziehen/Halten/Lösen/Nachladen Stil A (stehend + geduckt) und Stil C (Schnellschuss, stehend) + Zielversatz-Posen (nicht-additiv)
# aus Animation/UE5 mit dem Manny-Umrechner RTG_AshManny_To_MH nach Bewegung/MH/EssentialBow/<Name>_MH. Kein Überschreiben.
EB = "/Game/Vendor/EssentialBowAndArrow"
EB_MANNY = f"{EB}/Demo/Mannequin/UE5_Mannequin/Meshes/SKM_Manny"
EB_MH = "/Game/Ash/Characters/Animations/Bewegung/MH/EssentialBow"
EB_RTG = "/Game/Ash/Characters/Animations/Bewegung/RTG_AshManny_To_MH"
_RICHT = ("BLC", "BLD", "BLU", "BRC", "BRD", "BRU", "FC", "FD", "FU", "LC", "LD", "LU", "RC", "RD", "RU")


def eb_liste():
    d = f"{EB}/Animation/UE5/Sequence"
    out = []
    for stil, haltungen in (("A", ("", "Crouch_")), ("C", ("",))):
        for h in haltungen:
            out += [f"{d}/Draw/UE5_Aim_{h}{stil}_Begin_Seq", f"{d}/Draw/UE5_Aim_{h}{stil}_Loop_Seq", f"{d}/Draw/UE5_Draw_{h}{stil}_Begin_Seq",
                    f"{d}/Draw/UE5_Draw_{h}{stil}_Loop_Seq", f"{d}/Draw/UE5_Release_{h}{stil}_Seq", f"{d}/Draw/UE5_Reload_{h}Back_Seq"]
            out += [f"{d}/Aim_Offset/UE5_AimOffset_{k}_{h}{stil}_{r}_Seq" for k in ("Aim", "Draw") for r in _RICHT]
        out.append(f"{d}/Idle/UE5_{stil}_Idle_Seq")
    # Aufgabe 7 (S7even 19.10.: Nahkampf wie im Paket mit Kombos, Taste F): Bogen-Schläge Attack_01..05 (Rollen B1..B5 in AC_AshKampf)
    out += [f"{d}/Attack/UE5_Attack_0{k}_Seq" for k in range(1, 6)]
    # Handtest 19.10.: Kette wie im Paket (05, 07, 09 Salto) und Schuss-Kombo 10/13/14
    out += [f"{d}/Attack/UE5_Attack_{n}_Seq" for n in ("07", "09_RM2", "10", "13", "14")]
    return sorted(set(out))


if PART == "essential_umrechnen":
    liste = eb_liste()
    fehlt = [p for p in liste if not eal.does_asset_exist(p)]
    if fehlt:
        fail(f"im Paket nicht gefunden: {fehlt[:6]} ({len(fehlt)})")
    neu = [p for p in liste if not eal.does_asset_exist(f"{EB_MH}/{p.split('/')[-1]}_MH")]
    print(TAG, "essential_umrechnen: Liste", len(liste), "neu", len(neu))
    if neu:
        src_mesh, mh_mesh, rtg = unreal.load_asset(EB_MANNY), unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"), unreal.load_asset(EB_RTG)
        if not (src_mesh and mh_mesh and rtg):
            fail(f"Modell/Umrechner fehlt: {src_mesh}, {mh_mesh}, {rtg}")
        for k in range(0, len(neu), 40):
            data = [eal.find_asset_data(p) for p in neu[k:k + 40]]
            res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, src_mesh, mh_mesh, rtg, "", "", "", "_MH", EB_MH, False, False, False)
            unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
            unreal.SystemLibrary.collect_garbage()
            print(TAG, "Häppchen", k // 40 + 1, len(res))
    doppelt = [p for p in liste if eal.does_asset_exist(f"{EB_MH}/{p.split('/')[-1]}_MH1")]
    if doppelt:
        fail(f"Doppel-Kopien: {doppelt[:5]}")
    da = sum(eal.does_asset_exist(f"{EB_MH}/{p.split('/')[-1]}_MH") for p in liste)
    print(TAG, "essential_umrechnen fertig", da, "von", len(liste))


if PART == "essential_pruefen":
    # Quelle gegen MH-Kopie: Ellbogen l/r, Handabstand, Unterarm-Drall rechts (wie umrechner_probe.py), je Clip an fester Stelle
    import math
    MM = unreal.MathLibrary

    def cs(seq, bone, t):
        xf = unreal.Transform()
        for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
            xf = MM.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
        return xf.translation

    def winkel(a, b, c):
        u, v = a - b, c - b
        return math.degrees(math.acos(max(-1.0, min(1.0, u.dot(v) / (u.length() * v.length())))))

    def qm(a, b):
        return (a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0],
                a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2])

    def drall_r(seq, mesh, t):
        mod = unreal.SkeletonModifier()
        mod.set_skeletal_mesh(mesh)
        r0 = mod.get_bone_transform("lowerarm_r", False).rotation
        u = mod.get_bone_transform("hand_r", False).translation
        u = u * (1.0 / u.length())
        r = AL.get_bone_pose_for_time(seq, "lowerarm_r", t, False).rotation
        d = qm((-r0.x, -r0.y, -r0.z, r0.w), (r.x, r.y, r.z, r.w))
        w = math.degrees(2 * math.atan2(d[0] * u.x + d[1] * u.y + d[2] * u.z, d[3]))
        return (w + 180) % 360 - 180

    def mess(seq, mesh, anteil):
        t = seq.get_play_length() * anteil
        p = {b: cs(seq, b, t) for b in ("upperarm_r", "lowerarm_r", "hand_r", "upperarm_l", "lowerarm_l", "hand_l")}
        ell = {s: winkel(p[f"upperarm_{s}"], p[f"lowerarm_{s}"], p[f"hand_{s}"]) for s in ("r", "l")}
        return f"Ellbogen r/l {ell['r']:.0f}/{ell['l']:.0f}°, Hände {(p['hand_r'] - p['hand_l']).length():.0f} cm, Drall r {drall_r(seq, mesh, t):.0f}°"

    src_mesh, mh_mesh = unreal.load_asset(EB_MANNY), unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    schlimm = []
    for n, anteil in (("UE5_Aim_A_Loop_Seq", 0.5), ("UE5_Draw_A_Loop_Seq", 0.5), ("UE5_Release_A_Seq", 0.1), ("UE5_Reload_Back_Seq", 0.5),
                      ("UE5_Aim_C_Loop_Seq", 0.5), ("UE5_Draw_C_Loop_Seq", 0.5), ("UE5_Aim_Crouch_A_Loop_Seq", 0.5), ("UE5_Draw_Crouch_A_Loop_Seq", 0.5)):
        q = unreal.load_asset(next(p for p in eb_liste() if p.endswith("/" + n)))
        m = unreal.load_asset(f"{EB_MH}/{n}_MH")
        print(TAG, n, "Quelle:", mess(q, src_mesh, anteil))
        print(TAG, n, "MH:    ", mess(m, mh_mesh, anteil) if m else "fehlt")
    # Drall über alle Kopien: wo > 50° -> Kandidat für bogen_drall.py
    for p in eb_liste():
        m = unreal.load_asset(f"{EB_MH}/{p.split('/')[-1]}_MH")
        if not m:
            continue
        nf = AL.get_num_frames(m)
        w = max(abs(drall_r(m, mh_mesh, m.get_play_length() * f / max(nf, 1))) for f in range(0, nf + 1, max(1, nf // 10)))
        if w > 50:
            schlimm.append((p.split("/")[-1], round(w)))
    print(TAG, "Drall > 50° in", len(schlimm), "Kopien:", schlimm[:12])


# ---- Essential Bow Aufgabe 3: Zielversätze + Montage-Zeilen (Logik/ABP-Knoten erst in Aufgabe 4, Archer-Zeilen bleiben als Rückfall)
# Zielversatz-Posen: nicht-additive Kopien -> additiv (Drehung im Modellraum) gegen Bild 0 der jeweiligen Schleife; Winkel der Proben werden
# aus der Zielrichtung (Hand links - Hand rechts) der Posen gemessen, nicht geraten.
EB_LOOK = {"FC": (0, 0), "FU": (0, 1), "FD": (0, -1), "LC": (-1, 0), "LU": (-1, 1), "LD": (-1, -1), "RC": (1, 0), "RU": (1, 1), "RD": (1, -1)}
EB_SETS = {"Aim_St": ("Aim", "", "A_Ash_Bow_Aim_Loop"), "Draw_St": ("Draw", "", "A_Ash_Bow_Draw_Loop"),
           "Aim_Cr": ("Aim", "Crouch_", "A_Ash_Bow_Aim_Loop_Crouch"), "Draw_Cr": ("Draw", "Crouch_", "A_Ash_Bow_Draw_Loop_Crouch")}
EB_SCHUSS_EIN, EB_LOOP = 0.12, 100   # Einblenden des Schusses wie Archer; Schleifen-Zeilen laufen 100 Runden (2 s × 100 > jede Haltezeit)


def eb_pose(name):
    return unreal.load_asset(f"{EB_MH}/{neu(name)}")


def eb_richtung(seq, t=0.0):
    # Zielrichtung der Pose: linke Hand (Bogen) minus rechte Hand (Sehne), als Gier/Neigung gegen die Figur (+X vorn)
    import math
    v = _cs(seq, "hand_l", t) - _cs(seq, "hand_r", t)
    return math.degrees(math.atan2(v.y, v.x)), math.degrees(math.atan2(v.z, (v.x ** 2 + v.y ** 2) ** 0.5))


def zeile_text2(anim_pfad, anim, slot, ein, aus, rate, start, loops=1):
    return (f'(Anim="/Script/Engine.AnimSequence\'{anim_pfad}.{anim}\'",SlotName="{slot}",BlendInTime={ein:.6f},BlendOutTime={aus:.6f},'
            f'InPlayRate={rate:.6f},LoopCount={loops},BlendOutTriggerTime=-1.000000,InTimeToStartMontageAt={start:.6f})')


if PART == "essential_zeilen":
    B = "/Game/Ash/Characters/Animations/Bewegung"
    at = unreal.AssetToolsHelpers.get_asset_tools()
    aes = unreal.get_editor_subsystem(unreal.AssetEditorSubsystem)
    out = {}
    # 1) Zielversätze
    for setname, (art, h, basis_name) in EB_SETS.items():
        basis = eb_pose(basis_name)
        y0, p0 = eb_richtung(eb_pose(f"UE5_AimOffset_{art}_{h}A_FC_Seq_MH"))
        gier = {k: eb_richtung(eb_pose(f"UE5_AimOffset_{art}_{h}A_{k}_Seq_MH")) for k in EB_LOOK}
        # Spannweite = mittlerer Ausschlag der Seiten-/Hoch-Posen gegen FC (gerundet auf 5°)
        yw = round(sum(abs(gier[k][0] - y0) for k in ("LC", "RC")) / 2 / 5) * 5
        pw = round(sum(abs(gier[k][1] - p0) for k in ("FU", "FD")) / 2 / 5) * 5
        yw, pw = max(yw, 30), max(pw, 30)
        smp = []
        for k, (sx, sy) in EB_LOOK.items():
            sq = eb_pose(f"UE5_AimOffset_{art}_{h}A_{k}_Seq_MH")
            sq.set_editor_property("additive_anim_type", unreal.AdditiveAnimationType.AAT_ROTATION_OFFSET_MESH_SPACE)
            sq.set_editor_property("ref_pose_type", unreal.AdditiveBasePoseType.ABPT_ANIM_FRAME)
            sq.set_editor_property("ref_pose_seq", basis)
            sq.set_editor_property("ref_frame_index", 0)
            eal.save_loaded_asset(sq, only_if_is_dirty=False)
            s_ = unreal.BlendSample()
            s_.set_editor_property("animation", sq)
            s_.set_editor_property("sample_value", unreal.Vector(sx * yw, sy * pw, 0))
            s_.set_editor_property("rate_scale", 1.0)
            smp.append(s_)
        ao_p = f"{B}/AO_AshEssential_{setname}"
        ao = unreal.load_asset(ao_p)
        if not ao:
            fac = unreal.AimOffsetBlendSpaceFactoryNew()
            fac.set_editor_property("target_skeleton", basis.get_editor_property("skeleton"))
            ao = at.create_asset(f"AO_AshEssential_{setname}", B, unreal.AimOffsetBlendSpace, fac)
        par = list(ao.get_editor_property("blend_parameters"))
        for i, (nm, w) in ((0, ("Yaw", yw)), (1, ("Pitch", pw))):
            par[i].set_editor_property("display_name", nm)
            par[i].set_editor_property("min", -float(w))
            par[i].set_editor_property("max", float(w))
            par[i].set_editor_property("grid_num", 2)
        ao.set_editor_property("blend_parameters", par)
        ao.modify()
        ao.set_editor_property("sample_data", smp)
        aes.open_editor_for_assets([ao])
        eal.save_loaded_asset(ao, only_if_is_dirty=False)
        aes.close_all_editors_for_asset(ao)
        out[setname] = (yw, pw, {k: (round(gier[k][0] - y0), round(gier[k][1] - p0)) for k in ("LC", "RC", "FU", "FD")}, len(ao.get_editor_property("sample_data")))
    # 2) Zeilen (Kanal UpperBody): gezielt Stil A stehend/geduckt, Schnellschuss Stil C stehend
    Z = lambda n, ein, aus, rate=1.0, start=0.0, loops=1: zeile_text2(f"{EB_MH}/{n}_MH", f"{n}_MH", "UpperBody", ein, aus, rate, start, loops)
    zeilen = {}
    for h, s in (("St", ""), ("Cr", "Crouch_")):
        zeilen[f"Ash_Bogen_Ess_ZielAn_{h}"] = Z(f"UE5_Aim_{s}A_Begin_Seq", 0.15, 0.1)
        zeilen[f"Ash_Bogen_Ess_Ziel_{h}"] = Z(f"UE5_Aim_{s}A_Loop_Seq", 0.25, 0.2, 1.0, 0.0, EB_LOOP)   # Einblendung 0,25 (19.10. spät: nach dem Nachladen sprang die Bogenhand bei 0,1 s, bogen_leiter.py zeilen_ein)
        zeilen[f"Ash_Bogen_Ess_Spannen_{h}"] = Z(f"UE5_Draw_{s}A_Begin_Seq", 0.1, 0.1)
        zeilen[f"Ash_Bogen_Ess_Halten_{h}"] = Z(f"UE5_Draw_{s}A_Loop_Seq", 0.1, 0.2, 1.0, 0.0, EB_LOOP)
        zeilen[f"Ash_Bogen_Ess_Schuss_{h}"] = Z(f"UE5_Release_{s}A_Seq", EB_SCHUSS_EIN, 0.2)
        zeilen[f"Ash_Bogen_Ess_Nachladen_{h}"] = Z(f"UE5_Reload_{s}Back_Seq", 0.25, 0.2)   # Einblendung 0,25 (20.10.: Erstladen ohne ZielAn, der Clip hebt den Bogen selbst an)
        zeilen[f"Ash_Bogen_Ess_ZielAus_{h}"] = Z(f"UE5_Aim_{s}A_Begin_Seq", 0.25, 0.25, -1.0, 0.33)   # rückwärts aus der Zielhaltung; Einblendung 0,25 (19.10. spät: nach dem Nachladen sprang die Hand bei 0,05 s um 31 cm, bogen_leiter.py zielaus_ein)
    zeilen["Ash_Bogen_Ess_Schnell_Spannen"] = Z("UE5_Draw_C_Begin_Seq", 0.1, 0.1)
    zeilen["Ash_Bogen_Ess_Schnell_Halten"] = Z("UE5_Draw_C_Loop_Seq", 0.1, 0.2, 1.0, 0.0, EB_LOOP)
    zeilen["Ash_Bogen_Ess_Schnell_Schuss"] = Z("UE5_Release_C_Seq", EB_SCHUSS_EIN, 0.25)
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    for name, text in zeilen.items():
        if name in namen:
            rows[namen.index(name)] = [name, "(Montage=None)", text]
        else:
            rows.append([name, "(Montage=None)", text])
    buf = io.StringIO()
    csv.writer(buf, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, buf.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    # 3) Töne (Spur AshTon): Sehne beim Spannen, Schuss + Nachschwingen beim Lösen (0,10 s), wie bei Archer
    toene = {}
    for s in ("", "Crouch_"):
        toene[f"UE5_Draw_{s}A_Begin_Seq_MH"] = [(0.02, "String/SC_Bow_String_Start")]
        toene[f"UE5_Release_{s}A_Seq_MH"] = [(0.10, "Shoot/SC_Bow_Shoot"), (0.14, "Shoot/SC_Bow_Shoot_StringVibration")]
    toene["A_Ash_Bow_HipDraw_Begin"] = [(0.02, "String/SC_Bow_String_Start")]
    toene["A_Ash_Bow_HipShoot"] = [(0.10, "Shoot/SC_Bow_Shoot"), (0.14, "Shoot/SC_Bow_Shoot_StringVibration")]
    for anim, liste_ in toene.items():
        sq = eb_pose(anim)
        if "AshTon" in [str(t) for t in AL.get_animation_notify_track_names(sq)]:
            AL.remove_animation_notify_events_by_track(sq, "AshTon")
        else:
            AL.add_animation_notify_track(sq, "AshTon")
        for t, ton in liste_:
            ev = AL.add_animation_notify_event(sq, "AshTon", t, unreal.AnimNotify_PlaySound)
            ev.set_editor_property("sound", unreal.load_asset(f"{BOW_SND}/{ton}"))
        sq.modify()
        eal.save_loaded_asset(sq, only_if_is_dirty=False)
    print(TAG, "essential_zeilen: Zielversätze", out, "| Zeilen", len(zeilen), "| Töne", list(toene))


# ---- Essential Bow Aufgabe 4: Werte (Zeilen Ash_Bogen_Ess_*, Zeiten, Sehnen-Griff und Ellbogen-Beugung aus), danach "speichern"
if PART == "essential_werte":
    dt = unreal.load_asset(DT_PLAYER)
    # Spann-Clip (0,5 s) auf die Spannzeit 1,0 s dehnen (ash_boegen.csv: alle Bögen 1,0 s)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    for r in rows:
        if r and r[0] in ("Ash_Bogen_Ess_Spannen_St", "Ash_Bogen_Ess_Spannen_Cr"):
            # 19.10. abends (check_bogen.py spann_zuck: Montage zeigte Rate 1,0 trotz InPlayRate 0,5): ESRPGs TryPlayMontageorAnimation
            # übernimmt die Zeilen-Rate nicht -> Dehnung über rate_scale des Clips (unten), Zeile wieder 1,0
            r[2] = re.sub(r"InPlayRate=[-0-9.]+", "InPlayRate=1.000000", r[2])
        # S7even 19.10. abends („kurz vor voll geladen ein Fehler“): Halte-Schleife 0,25 s weich einblenden, sie startet 0,25 s vor dem
        # Clip-Ende (add_bogen.mjs BGHALTEN) – mit 0,1 s blieb ein kleiner Ruck (Zughand 29 cm/s), Messung check_bogen.py spann_zuck
        if r and r[0] in ("Ash_Bogen_Ess_Halten_St", "Ash_Bogen_Ess_Halten_Cr"):
            r[2] = re.sub(r"BlendInTime=[-0-9.]+", "BlendInTime=0.250000", r[2])
    buf = io.StringIO()
    csv.writer(buf, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, buf.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    # Spann-Clip (0,5 s) auf die Spannzeit 1,0 s (SpannClip) dehnen: rate_scale 0,5 am Clip (gilt auch in dynamischen Montagen)
    for n in ("A_Ash_Bow_Draw_Begin", "A_Ash_Bow_Draw_Begin_Crouch"):
        sq = unreal.load_asset(f"{EB_MH}/{n}")
        sq.set_editor_property("rate_scale", 0.5)
        sq.modify()
        print(TAG, "essential_werte: rate_scale 0,5", n, eal.save_loaded_asset(sq, only_if_is_dirty=False), "Spieldauer", round(sq.get_play_length(), 2))
    bp = unreal.load_asset(BOGEN)
    cdo = unreal.get_default_object(bp.generated_class())
    H = lambda n: unreal.DataTableRowHandle(data_table=dt, row_name=n)
    for var, n in (("SpannZeile", "Spannen_St"), ("SpannZeileCr", "Spannen_Cr"), ("HaltZeile", "Halten_St"), ("HaltZeileCr", "Halten_Cr"),
                   ("SchussZeileSt", "Schuss_St"), ("SchussZeileCr", "Schuss_Cr"), ("SchussHartSt", "Schuss_St"), ("SchussHartCr", "Schuss_Cr"),
                   ("ZielAnSt", "ZielAn_St"), ("ZielAnCr", "ZielAn_Cr"), ("ZielAus", "ZielAus_St"), ("ZielAusCr", "ZielAus_Cr"),
                   ("ZielZeileSt", "Ziel_St"), ("ZielZeileCr", "Ziel_Cr"), ("NachladenSt", "Nachladen_St"), ("NachladenCr", "Nachladen_Cr"),
                   ("SchnellSpannen", "Schnell_Spannen"), ("SchnellHalten", "Schnell_Halten"), ("SchnellSchuss", "Schnell_Schuss")):
        cdo.set_editor_property(var, H(f"Ash_Bogen_Ess_{n}"))
    # ErstladenAb 1,6 s (S7even 19.10. spät): Pfeil ziehen nach dem Bogen-Ziehen frühestens nach dem Zieh-Clip (Equip_Quick 1,58 s), der Clip ist keine Montage
    # NachladenDauer 0,8 (S7even 19.10. spät, Video „nach dem Schuss buggt etwas“): der Reload-Clip (1,0 s) blendet ab 0,8 s aus, die Ziel-Schleife kam erst
    # bei 1,0 s – 0,15 s ohne Montage zeigte die Grundhaltung (Brust kippte 190°, check_bogen.py nachladen_diag); jetzt überlappen sie
    for k, v in (("NachladenAb", 0.6), ("NachladenDauer", 0.8), ("NachladenPfeilAb", 0.5), ("ErstladenAb", 1.6), ("ZielAnDauer", 0.23), ("SpannClip", 1.0),
                 ("SchnellSpannzeit", 0.5), ("SehneHand", 0.0), ("PfeilDehnung", 1.2), ("PfeilKerbe", 0.0)):
        cdo.set_editor_property(k, v)   # ZielAnDauer 0,23: Aim_Begin (0,33 s) blendet ab 0,23 s aus, Schleife überlappend (S7even 19.10. abends „zuckt“); PfeilDehnung 1,2: Pfeil in der Hand 20 % länger (87 -> 104 cm; Finger->Auflage AshArrowRest_L gespannt 87 cm, Spitze soll ~17 cm darüber hinaus); PfeilKerbe 0: Pfeilende genau am Sehnen-Punkt AshString_R (S7even 19.10. abends)
    # Schuss-Kombo (S7even Handtest 19.10.): Pfeil zur Paket-Marke Shoot_Arrow (Animationssekunden, Rate 1,0), feste Spannung;
    # Melee-Versatz: Griff rutscht bei Attack_01..05 im Paket 26 cm den Bogen hinab (griff_paket.py, Bogenraum)
    try:
        cdo.set_editor_property("SchussKomboZeiten", [0.34, 0.16, 0.15])   # Paket-Abgleich 19.10. abends: Tempo 1,0 (kampf_setup SCHLAG_RATE_SCHUSS), Marken = Animationszeit
        cdo.set_editor_property("SchussKomboSpann", 0.6)
        cdo.set_editor_property("SchlagVersatz", unreal.Vector(-24.4, 2.7, 7.9))   # 20.10.: neu gemessen mit S7evens Griff-Lage (melee_rot.py); gilt nur B1–B3
    except Exception as e:
        print(TAG, "Schuss-Kombo-Werte noch nicht da (erst add_bogen.mjs schusskombo):", e)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "essential_werte: Bogen", eal.save_loaded_asset(bp, only_if_is_dirty=False), "SehneHand", cdo.get_editor_property("SehneHand"))
    # Ellbogen-Beugung und Gegendrehung aus (die Essential-Haltungen bringen den gebeugten Arm selbst mit)
    abp = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur")
    acdo = unreal.get_default_object(abp.generated_class())
    for k in ("AshEllbogenRot", "AshEllbogenGegenRot"):
        acdo.set_editor_property(k, unreal.Rotator(0.0, 0.0, 0.0))
    abp.modify()
    print(TAG, "essential_werte: ABP Ellbogen 0", eal.save_loaded_asset(abp, only_if_is_dirty=False))


# ---- Schuss-Kombo-Töne (S7even 19.10.: „Rückmeldung wie im Paket“): Sehne + Schuss + Nachschwingen an der Paket-Marke der Kombo-Clips
if PART == "essential_toene_kombo":
    for n, t in (("A_Ash_Bow_Combo_1", 0.34), ("A_Ash_Bow_Combo_2", 0.16), ("A_Ash_Bow_Combo_3", 0.15)):
        sq = unreal.load_asset(f"{EB_MH}/{n}")
        if "AshTon" in [str(x) for x in AL.get_animation_notify_track_names(sq)]:
            AL.remove_animation_notify_events_by_track(sq, "AshTon")
        else:
            AL.add_animation_notify_track(sq, "AshTon")
        for tt, ton in ((max(t - 0.12, 0.01), "String/SC_Bow_String_Start"), (t, "Shoot/SC_Bow_Shoot"), (t + 0.04, "Shoot/SC_Bow_Shoot_StringVibration")):
            ev = AL.add_animation_notify_event(sq, "AshTon", tt, unreal.AnimNotify_PlaySound)
            ev.set_editor_property("sound", unreal.load_asset(f"{BOW_SND}/{ton}"))
        sq.modify()
        print(TAG, "essential_toene_kombo", n, eal.save_loaded_asset(sq, only_if_is_dirty=False))


# ---- 20.10. (Handtest 5.1, S7even: „bevor er nachlädt, zeigt er kurz die Schieß-Animation“): das Erstladen aus der gesenkten Haltung spielte
# erst Aim_Begin (Bogen hoch) und dann Reload_Back; ohne Aim_Begin verdreht die Einblendung des Reload-Clips den Arm (check_bogen erstladen_glitch
# 5451 cm/s). Jetzt der Paket-Clip Reload_Hip (Nachladen aus der Hüfte, beginnt und endet gesenkt): Umrechnung, Zeilen NachladenHip_St/Cr,
# Zeilen-Variablen in AC_AshBogen (Logik: add_bogen.mjs nachladen_hip, vorher laufen lassen). Danach "speichern".
if PART == "nachladen_hip":
    d = f"{EB}/Animation/UE5/Sequence/Draw"
    quellen = [f"{d}/UE5_Reload_Hip_Seq", f"{d}/UE5_Reload_Crouch_Hip_Seq"]
    ziele = ["A_Ash_Bow_Reload_Hip", "A_Ash_Bow_Reload_Hip_Crouch"]
    neu_ = [q for q, z in zip(quellen, ziele) if not eal.does_asset_exist(f"{EB_MH}/{z}") and not eal.does_asset_exist(f"{EB_MH}/{q.split('/')[-1]}_MH")]
    if neu_:
        src_mesh, mh_mesh, rtg = unreal.load_asset(EB_MANNY), unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"), unreal.load_asset(EB_RTG)
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget([eal.find_asset_data(p) for p in neu_], src_mesh, mh_mesh, rtg, "", "", "", "_MH", EB_MH, False, False, False)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    for q, z in zip(quellen, ziele):
        alt = f"{EB_MH}/{q.split('/')[-1]}_MH"
        if eal.does_asset_exist(alt) and not eal.does_asset_exist(f"{EB_MH}/{z}"):
            eal.rename_asset(alt, f"{EB_MH}/{z}")
        if not eal.does_asset_exist(f"{EB_MH}/{z}"):
            fail(f"Clip fehlt: {z}")
    dt = unreal.load_asset(DT_PLAYER)
    rows = list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))
    namen = [r[0] for r in rows]
    for h, z in (("St", ziele[0]), ("Cr", ziele[1])):
        name = f"Ash_Bogen_Ess_NachladenHip_{h}"
        text = zeile_text2(f"{EB_MH}/{z}", z, "UpperBody", 0.25, 0.2, 1.0, 0.0, 1)
        if name in namen:
            rows[namen.index(name)] = [name, "(Montage=None)", text]
        else:
            rows.append([name, "(Montage=None)", text])
    buf = io.StringIO()
    csv.writer(buf, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, buf.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    bp = unreal.load_asset(BOGEN)
    cdo = unreal.get_default_object(bp.generated_class())
    for var, n in (("NachladenHipSt", "NachladenHip_St"), ("NachladenHipCr", "NachladenHip_Cr")):
        cdo.set_editor_property(var, unreal.DataTableRowHandle(data_table=dt, row_name=f"Ash_Bogen_Ess_{n}"))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "nachladen_hip: Clips", [eal.does_asset_exist(f"{EB_MH}/{z}") for z in ziele], "Zeilen gesetzt, Längen",
          [round(unreal.load_asset(f"{EB_MH}/{z}").get_play_length(), 2) for z in ziele])


# 20.10. (E2): Effekt-Vorgaben für Schweif und Mündung (add_bogen.mjs schweif_fx legt die Variablen an), danach "speichern"
if PART == "schweif_fx":
    bp = unreal.load_asset(BOGEN)
    cdo = unreal.get_default_object(bp.generated_class())
    for var, pfad in (("SchweifFX", "/Game/Vendor/EssentialBowAndArrow/Demo/Particles/P_Trail"), ("MuendungFX", "/Game/Vendor/EssentialBowAndArrow/Demo/Particles/P_ShootingPulse")):
        cdo.set_editor_property(var, unreal.load_asset(pfad))
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "schweif_fx", [cdo.get_editor_property(v).get_name() for v in ("SchweifFX", "MuendungFX")])


# 20.10. (S7even: „beim Schlagen verdreht er zu stark den Körper“): erster Bogen-Schlag = Paket Attack_04 (Brust 31° gegen Becken statt 110°).
# Umrechnen, Namen A_Ash_Bow_Melee_1_Calm; danach kampf_setup.py: ASH_KAMPF_NUR=B1 marken, einstieg, dann speichern
if PART == "melee_calm":
    q = f"{EB}/Animation/UE5/Sequence/Attack/UE5_Attack_04_Seq"
    z = "A_Ash_Bow_Melee_1_Calm"
    if not eal.does_asset_exist(f"{EB_MH}/{z}") and not eal.does_asset_exist(f"{EB_MH}/UE5_Attack_04_Seq_MH"):
        src_mesh, mh_mesh, rtg = unreal.load_asset(EB_MANNY), unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"), unreal.load_asset(EB_RTG)
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget([eal.find_asset_data(q)], src_mesh, mh_mesh, rtg, "", "", "", "_MH", EB_MH, False, False, False)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(r.package_name)) for r in res], True)
    if eal.does_asset_exist(f"{EB_MH}/UE5_Attack_04_Seq_MH") and not eal.does_asset_exist(f"{EB_MH}/{z}"):
        eal.rename_asset(f"{EB_MH}/UE5_Attack_04_Seq_MH", f"{EB_MH}/{z}")
    sq = unreal.load_asset(f"{EB_MH}/{z}")
    print(TAG, "melee_calm", z, "Länge", round(sq.get_play_length(), 2), "RootMotion", sq.get_editor_property("enable_root_motion"))
