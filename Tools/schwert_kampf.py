"""Schwert-Kampf Teil 2 (Plan docs/superpowers/plans/2026-10-23-schwert-teil2.md): Clips aus dem 9CG Sword Animation Pack
(Ash/Content/Vendor/SwordAnimations9CG, git-ignoriert; Inhalt docs/reference/9cg-schwert-animationen.md) auf den MetaHuman, Zeilen,
Treffer-Marken und AC_AshKampf-Werte der Schwert-Rollen 19..25 (W1..W4 leicht, WH schwer, WLauf, WKonter). Muster: Tools/kampf_setup.py.
Aufruf: ue_remote.py "G:/Game/Tools/schwert_kampf.py <teil>" --project Ash   (kein Play)
Teile: umrechnen | zeilen | marken | werte | pruefen"""
import csv
import io
import os
import re
import sys
import unreal

TAG = "ASH-SCHWERT"
if unreal.EditorLevelLibrary.get_pie_worlds(False):
    raise RuntimeError(f"{TAG}: Play läuft")
PART = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
eal = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
V = "/Game/Vendor/SwordAnimations9CG"
Q = f"{V}/Animations/Sequence2"
MANNY = f"{V}/Demo/Mannequins/Character/Meshes/SKM_Manny"
MH_MESH = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
RTG = "/Game/Ash/Characters/Animations/Bewegung/RTG_AshManny_To_MH"   # Manny -> MetaHuman (wie Essential-Bogen, bewegung_setup.py umrechner)
ZIEL = "/Game/Ash/Characters/Animations/Kampf/Schwert"
DT_PLAYER = "/Game/Ash/Characters/Animations/DT_AshAnimations_Player"
KAMPF = "/Game/Ash/Systems/Combat/AC_AshKampf"

# Rolle -> 9CG-Quellclip (Sequence2, ohne _Seq). S7even 22.10. nachts: Kombo 05 (kürzester Wurzelweg), schwerer Schlag, Konter nach Parade
A = {"W1": "Combo_Attack_05_01", "W2": "Combo_Attack_05_02", "W3": "Combo_Attack_05_03", "W4": "Combo_Attack_05_04",
     "WH": "Power_Attack_End", "WLauf": "Run_Attack_01", "WKonter": "Parry_Counter_Attack_R",
     "Block": "Block_Loop", "Haltung": "Idle_Combat", "BlockTreffer": "Block_Hit", "BlockBruch": "Block_Hit_Break", "Parade": "Parry_R",
     "ExecVorn": "Execution_01", "ExecHinten": "Execution_02", "Schleich": "Execution_03",
     "ZiehenStand": "Idle_To_Idle_Combat", "WegStand": "Idle_Combat_To_Idle", "ZiehenGehen": "Walk_to_Walk_Combat",
     "WegGehen": "Walk_Combat_to_Walk", "ZiehenLaufen": "Run_to_Run_Combat", "WegLaufen": "Run_Combat_to_Run"}
SCHLAEGE = ["W1", "W2", "W3", "W4", "WH", "WLauf", "WKonter"]   # Rollen 19..25 in AC_AshKampf (Reihenfolge = Index)
ERSTE_ROLLE = 19
SCHLEIFEN = ["Block", "Haltung"]   # Root Lock (Oberkörper-Schleifen im ABP)
OBEN = ["W1", "W2", "W3", "W4", "WKonter"]   # im Laufen nur Oberkörper (wie Faust)
EXEC = {"ExecVorn": "Attack_Sword_ExecVorn", "ExecHinten": "Attack_Sword_ExecHinten", "Schleich": "Attack_Sword_Schleich"}   # ESRPG-Zeilen (AshLaufAngriff)
# Stellknöpfe (Anleitung §43): Tempo, Wurzelweg je Schlag höchstens (S7even 22.10.: höchstens 1,5 m), Fenster, Faktor, Ausdauer
SCHLAG_RATE = float(os.environ.get("ASH_SCHWERT_RATE", "1.0"))
SCHRITT_MAX = {"W": 100.0, "WH": 120.0, "WLauf": 330.0, "WKonter": 100.0}
FAKTOR = {"W": 1.0, "WH": 2.0, "WLauf": 1.3, "WKonter": 1.5}
AUSDAUER = {"W": 8.0, "WH": 15.0, "WLauf": 10.0, "WKonter": 0.0}
WEITER_AB, ABBRUCH_AB = 0.55, 0.60


def fail(t):
    raise RuntimeError(f"{TAG} FEHLER {t}")


def art(r):
    return r if r in FAKTOR else r[0]


def quelle(rolle):
    hits = [p for p in eal.list_assets(Q, recursive=True, include_folder=False) if p.split(".")[0].endswith("/" + A[rolle] + "_Seq")]
    if not hits:
        fail(f"{rolle}: {A[rolle]}_Seq nicht im Paket")
    return hits[0].split(".")[0]


def mh(rolle):
    return f"{ZIEL}/A_Ash_Sword_{A[rolle]}"


def oben(rolle):
    return mh(rolle) + "_Upper"


def dt_rows():
    dt = unreal.load_asset(DT_PLAYER)
    return dt, list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))


def peak_time(seq):
    # Schwung-Moment: schnellste rechte Hand (Schwerthand) im Komponenten-Raum ohne Wurzel (wie kampf_setup.peak_time)
    L = seq.get_play_length()
    n = max(int(L * 60), 4)
    path = [b for b in reversed(list(AL.find_bone_path_to_root(seq, "hand_r"))) if str(b) != "root"]
    pos = []
    for i in range(n + 1):
        xf = unreal.Transform()
        for b in path:
            xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, b, L * i / n, False), xf)
        pos.append(xf.translation)
    v, t = max(((pos[i + 1] - pos[i]).length(), L * (i + 0.5) / n) for i in range(n))
    return t


def schreibe_dt(dt, rows):
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)


if PART == "umrechnen":
    neu = [r for r in A if not eal.does_asset_exist(mh(r))]
    print(TAG, "umrechnen: Rollen", len(A), "neu", len(neu))
    if neu:
        src, tgt, rtg = unreal.load_asset(MANNY), unreal.load_asset(MH_MESH), unreal.load_asset(RTG)
        if not (src and tgt and rtg):
            fail(f"Modell/Umrechner fehlt: {src}, {tgt}, {rtg}")
        data = [eal.find_asset_data(quelle(r)) for r in neu]
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, src, tgt, rtg, "_Seq", "", "A_Ash_Sword_", "", ZIEL, False, False, False)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(x.package_name)) for x in res], True)
        unreal.SystemLibrary.collect_garbage()
    for r in A:
        s = unreal.load_asset(mh(r))
        if not s:
            fail(f"{r}: {mh(r)} fehlt nach dem Umrechnen")
        lock = r in SCHLEIFEN or r.startswith(("Ziehen", "Weg"))   # Schleifen und Zieh-Clips (Oberkörper) ohne Wurzelweg
        s.set_editor_property("force_root_lock", lock)
        s.set_editor_property("enable_root_motion", not lock)
        eal.save_loaded_asset(s, only_if_is_dirty=False)
    doppelt = [r for r in A if eal.does_asset_exist(mh(r) + "1")]
    if doppelt:
        fail(f"Doppel-Kopien: {doppelt}")
    print(TAG, "umrechnen fertig", [mh(r).split("/")[-1] for r in A][:4], "…")

if PART == "zeilen":
    dt, rows = dt_rows()
    bk = "G:/Game/Tools/ash_tables/backup/DT_AshAnimations_Player_vor_schwert.csv"
    if not os.path.exists(bk):
        open(bk, "w", encoding="utf-8", newline="").write(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))
    namen = [r[0] for r in rows]
    for r in OBEN:
        if not eal.does_asset_exist(oben(r)):
            eal.duplicate_asset(mh(r), oben(r))
        k = unreal.load_asset(oben(r))
        k.set_editor_property("enable_root_motion", False)
        k.set_editor_property("force_root_lock", True)
        eal.save_loaded_asset(k, only_if_is_dirty=False)

    def setze(zeile, vorlage_name, ziel, slot=None, rate=None):
        vorlage = next(x for x in rows if x[0] == vorlage_name)
        name = ziel.split("/")[-1]
        z = [zeile] + list(vorlage[1:])
        z[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{ziel}.{name}'\"", z[2])
        z[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", z[1])
        if slot:
            z[2] = re.sub(r"SlotName=\"?[A-Za-z]+\"?", f'SlotName="{slot}"', z[2])
        if rate is not None:
            z[2] = re.sub(r"BlendInTime=[0-9.]+", "BlendInTime=0.100000", z[2])
            z[2] = re.sub(r"InPlayRate=[0-9.]+", f"InPlayRate={rate:.6f}", z[2])
            z[2] = re.sub(r"InTimeToStartMontageAt=[0-9.]+", "InTimeToStartMontageAt=0.000000", z[2])
            z[2] = re.sub(r"BlendOutTime=[0-9.]+", "BlendOutTime=0.200000", z[2])
        if zeile in namen:
            rows[namen.index(zeile)] = z
        else:
            rows.append(z)
            namen.append(zeile)
        return zeile

    neu = []
    for r in SCHLAEGE:
        neu.append(setze(f"Faust_{r}", "Faust_L1", mh(r), rate=SCHLAG_RATE))
    for r in OBEN:
        neu.append(setze(f"Faust_{r}_Oben", "Faust_L1_Oben", oben(r), slot="UpperBody", rate=SCHLAG_RATE))
    neu.append(setze("Faust_WBlockTreffer", "Faust_BlockTreffer", mh("BlockTreffer")))
    # Hinrichtung/Schleich bleiben auf den bisherigen Clips (23.10.): sie sind mit den Opfer-Animationen der Gegner aus demselben Paket
    # gepaart, der Schleich-Angriff braucht seine Treffer-Marke (bewegung_setup.py aktionen_pruefen). Ein früherer Lauf hatte sie auf 9CG
    # gestellt -> aus der Sicherung zurückholen. 9CG-Hinrichtungen (A_Ash_Sword_Execution_*) liegen bereit für später (mit Opfer-Clips).
    alt = {x[0]: x for x in csv.reader(open(bk, encoding="utf-8"))}
    for zeile in EXEC.values():
        rows[namen.index(zeile)] = alt[zeile]
        neu.append(zeile + " (zurück)")
    schreibe_dt(dt, rows)
    print(TAG, "zeilen", neu)

if PART == "marken":
    # wie kampf_setup.py marken: ESRPG-Marken des Faustschlags kopieren, nur Zustände + TraceDamage, TraceDamage auf den Schwung-Moment.
    # Hinrichtungen: alle Marken der bisherigen Hinrichtungs-Clips (ESRPG-Weg) anteilig übernehmen, ohne TraceDamage.
    def obj(e):
        return e.get_editor_property("notify") or e.get_editor_property("notify_state_class")

    def uebertrage(quelle_seq, n, nur_zustand_und_treffer, treffer):
        if "AshKampf" in [str(t) for t in AL.get_animation_notify_track_names(n)]:
            AL.remove_animation_notify_events_by_track(n, "AshKampf")
        else:
            AL.add_animation_notify_track(n, "AshKampf")
        vorher = {obj(e).get_path_name() for e in AL.get_animation_notify_events(n) if obj(e)}
        AL.copy_anim_notifies_from_sequence(quelle_seq, n, False)
        frisch = [e for e in AL.get_animation_notify_events(n) if obj(e) and obj(e).get_path_name() not in vorher]
        Ln, k = n.get_play_length(), n.get_play_length() / quelle_seq.get_play_length()
        items = [(obj(e), AL.get_anim_notify_event_trigger_time(e), AL.get_anim_notify_event_duration(e), str(e.get_editor_property("notify_name")),
                  e.get_editor_property("notify_state_class") is not None) for e in frisch]
        for name in {it[3] for it in items}:
            AL.remove_animation_notify_events_by_name(n, name)
        gesetzt = []
        for o, t, d, nm, zustand in items:
            c = o.get_class().get_name()
            if "ContinueAttack" in c:
                continue
            if nur_zustand_und_treffer and not (zustand or "TraceDamage" in c):
                continue
            if not nur_zustand_und_treffer and "TraceDamage" in c:
                continue
            t2 = treffer if "TraceDamage" in c else max(0.0, min(t * k, Ln - 0.01))
            if zustand:
                AL.add_animation_notify_state_event_object(n, t2, min(max(d * k, 0.01), Ln - t2), o, "AshKampf")
            else:
                AL.add_animation_notify_event_object(n, t2, o, "AshKampf")
            gesetzt.append((c.replace("BP_Notify", "").replace("_C", ""), round(t2, 2)))
        n.modify()
        eal.save_loaded_asset(n, only_if_is_dirty=False)
        return gesetzt

    faust = unreal.load_asset("/Game/Ash/Characters/Animations/Bewegung/MH/AS_BH_Attack_01_Seq_MH")
    fertig = []
    for r in SCHLAEGE:
        n = unreal.load_asset(mh(r))
        fertig.append((r, round(n.get_play_length(), 2), uebertrage(faust, n, True, peak_time(n))))
    alt = {"ExecVorn": "AS_1H_Execution_02_Seq_Sword_MH", "ExecHinten": "AS_1H_Execution_01_Seq_Sword_MH", "Schleich": "AS_1H_Crouch_Attack_01_Seq_Sword_MH"}
    for r, a in alt.items():
        q = unreal.load_asset(f"/Game/Ash/Characters/Animations/Bewegung/MH/{a}")
        if not q:
            fail(f"alter Hinrichtungs-Clip {a} fehlt")
        fertig.append((r, uebertrage(q, unreal.load_asset(mh(r)), False, 0.0)))
    # Oberkörper-Kopien neu ziehen (sie tragen die Marken mit)
    for r in OBEN:
        if eal.does_asset_exist(oben(r)):
            eal.delete_asset(oben(r))
    print(TAG, "marken", fertig, "-> danach zeilen neu laufen lassen (Oberkörper-Kopien)")

if PART == "werte":
    dt = unreal.load_asset(DT_PLAYER)
    bp = unreal.load_asset(KAMPF)
    cdo = unreal.get_default_object(bp.generated_class())
    laenge = [unreal.load_asset(mh(r)).get_play_length() / SCHLAG_RATE for r in SCHLAEGE]

    def verlaengert(feld, werte):
        a = list(cdo.get_editor_property(feld))
        if len(a) < ERSTE_ROLLE:
            fail(f"{feld} hat nur {len(a)} Einträge (Faust/Bogen-Werte fehlen – erst kampf_setup.py werte)")
        a = a[:ERSTE_ROLLE] + werte
        cdo.set_editor_property(feld, a)
        return len(a)

    h = lambda z: unreal.DataTableRowHandle(data_table=dt, row_name=z)
    n = verlaengert("Zeilen", [h(f"Faust_{r}") for r in SCHLAEGE])
    verlaengert("ZeilenOben", [h(f"Faust_{r}_Oben" if r in OBEN else f"Faust_{r}") for r in SCHLAEGE])
    verlaengert("WeiterVon", [L * WEITER_AB for L in laenge])
    verlaengert("WeiterBis", laenge)
    verlaengert("Abbruch", [L * ABBRUCH_AB for L in laenge])
    verlaengert("Faktor", [FAKTOR[art(r)] for r in SCHLAEGE])
    verlaengert("Ausdauer", [AUSDAUER[art(r)] for r in SCHLAEGE])
    # Wurzelweg nach vorn höchstens SCHRITT_MAX (nur stauchen, wiederholbar), Root Motion an (wie kampf_setup.py werte)
    schritt = []
    for r in SCHLAEGE:
        s_ = unreal.load_asset(mh(r))
        nf = AL.get_num_frames(s_)
        keys = [AL.get_bone_pose_for_frame(s_, "root", f, False) for f in range(nf + 1)]
        t0 = keys[0].translation
        weit = max((k.translation - t0).length() for k in keys)
        f = min(1.0, SCHRITT_MAX[art(r)] / weit) if weit > 5.0 else 1.0
        if f < 0.999:
            s_.get_editor_property("controller").set_bone_track_keys(
                "root", [t0 + (k.translation - t0) * f for k in keys], [k.rotation for k in keys], [k.scale3d for k in keys], True)
            AL.set_bone_compression_settings(s_, AL.get_bone_compression_settings(s_))
        s_.set_editor_property("enable_root_motion", True)
        s_.set_editor_property("force_root_lock", False)
        s_.modify()
        eal.save_loaded_asset(s_, only_if_is_dirty=False)
        schritt.append((r, round(weit), round(weit * f)))
    # Block-/Haltungs-Schleife je Waffe (Variablen aus Tools/add_kampf.mjs schwert; KameraTick wählt nach Haltung)
    for feld, rolle in (("BlockAnimSchwert", "Block"), ("HaltungAnimSchwert", "Haltung")):
        try:
            cdo.set_editor_property(feld, unreal.load_asset(mh(rolle)))
        except Exception as e:
            print(TAG, "Hinweis:", feld, "fehlt noch (erst add_kampf.mjs schwert)", e)
    for feld, quelle_feld in (("BlockAnimFaust", "BlockAnim"), ("HaltungAnimFaust", "HaltungAnim")):
        try:
            if not cdo.get_editor_property(feld):
                cdo.set_editor_property(feld, cdo.get_editor_property(quelle_feld))
        except Exception as e:
            print(TAG, "Hinweis:", feld, "fehlt noch", e)
    # Block-Treffer mit Schwert (ESRPG HitBlocked spielt BlockHitReactionAnims[Stance])
    fig = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    fcdo = unreal.get_default_object(fig.generated_class())
    m = fcdo.get_editor_property("BlockHitReactionAnims")
    E = type(next(iter(m.keys())))
    m[E.SWORD] = h("Faust_WBlockTreffer")
    fcdo.set_editor_property("BlockHitReactionAnims", m)
    unreal.BlueprintEditorLibrary.compile_blueprint(fig)
    fig.modify()
    eal.save_loaded_asset(fig, only_if_is_dirty=False)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    ok = eal.save_loaded_asset(bp, only_if_is_dirty=False)
    print(TAG, "werte", ok, "Einträge", n, "Längen", [(r, round(L, 2)) for r, L in zip(SCHLAEGE, laenge)], "Schritt (Rolle, vorher, jetzt cm)", schritt)

if PART == "ziehen":
    # Die 9CG-Übergänge normal <-> Kampf sind keine Zieh-Animationen (gemessen 23.10.: rechte Hand bleibt vor dem Körper, das Paket trägt
    # das Schwert immer in der Hand) -> vereinbarter Rückfall Kandidat 26: Essential Sword & Shield SSH_Sword_Unsheathe_Hip / _Sheathe_Hip
    # (UE4, Umrechner RTG_Archer_To_MH) als Zieh-Clips 12/13 von AC_AshHolster (Art 1 = Hüfte, im Stand; Tools/add_holster.mjs zieh_ein).
    ESS = "/Game/Vendor/EssentialSwordShieldAnimationPack"
    paare = [("SSH_Sword_Unsheathe_Hip_Seq", "A_Ash_Sword_Hip_Draw"), ("SSH_Sword_Sheathe_Hip_Seq", "A_Ash_Sword_Hip_Sheathe")]
    for q, z in paare:
        if not eal.does_asset_exist(f"{ZIEL}/{z}"):
            src = [p.split(".")[0] for p in eal.list_assets(f"{ESS}/Animation", recursive=True, include_folder=False) if p.split(".")[0].endswith("/" + q)]
            if not src:
                fail(f"{q} nicht im ESS-Paket")
            res = unreal.IKRetargetBatchOperation.duplicate_and_retarget([eal.find_asset_data(src[0])], unreal.load_asset(f"{ESS}/Demo/Mannequin/Character/Mesh/SK_Mannequin"),
                unreal.load_asset(MH_MESH), unreal.load_asset("/Game/Ash/Characters/Animations/RTG_Archer_To_MH"), q, z, "", "", ZIEL, False, False, False)
            unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(x.package_name)) for x in res], True)
        s = unreal.load_asset(f"{ZIEL}/{z}")
        if not s:
            fail(f"{z} fehlt nach dem Umrechnen")
        s.set_editor_property("enable_root_motion", False)   # wie halterung_daten: Montage ohne Wurzelbewegung
        s.set_editor_property("force_root_lock", True)
        eal.save_loaded_asset(s, only_if_is_dirty=False)

    def griff(seq):
        # Griff-/Ablege-Moment = rechte Hand am nächsten an der linken Hüfte (thigh_l), zwischen 15 % und 85 %
        L = seq.get_play_length()
        n = max(int(L * 30), 8)

        def cs(bone, t):
            xf = unreal.Transform()
            for b in [b for b in reversed(list(AL.find_bone_path_to_root(seq, bone))) if str(b) != "root"]:
                xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
            return xf.translation
        ts = [L * i / n for i in range(n + 1) if 0.15 <= i / n <= 0.85]
        return min(ts, key=lambda t: (cs("hand_r", t) - cs("thigh_l", t)).length())
    hb = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshHolster")
    hc = unreal.get_default_object(hb.generated_class())
    anims, griffe, laengen = list(hc.get_editor_property("ZiehAnims")), list(hc.get_editor_property("ZiehGriff")), list(hc.get_editor_property("ZiehLaenge"))
    if len(anims) < 12:
        fail(f"ZiehAnims hat {len(anims)} statt 12 Einträge")
    neu = [unreal.load_asset(f"{ZIEL}/{z}") for _, z in paare]
    anims, griffe, laengen = anims[:12] + neu, griffe[:12] + [griff(s) for s in neu], laengen[:12] + [s.get_play_length() for s in neu]
    hc.set_editor_property("ZiehAnims", anims)
    hc.set_editor_property("ZiehGriff", griffe)
    hc.set_editor_property("ZiehLaenge", laengen)
    unreal.BlueprintEditorLibrary.compile_blueprint(hb)
    hb.modify()
    print(TAG, "ziehen", eal.save_loaded_asset(hb, only_if_is_dirty=False), "Index 12/13", [(s.get_name(), round(L, 2), round(g, 2)) for s, L, g in zip(neu, laengen[12:], griffe[12:])])

if PART == "schwung":
    # Schwung-Ton wie kampf_setup.py schwung (Spur AshTon, kurz vor dem Schwung-Moment), fürs Schwert lauter und tiefer als die Faust
    SCHWUNG = "/Game/Vendor/RealisticSwordSoundEffects/Cues/Sword_Swoosh/Swoosh_{}_Cue"
    LAUT, HOEHE, VOR = 0.8, 1.0, 0.1
    fertig = []
    for k, r in enumerate(SCHLAEGE):
        for pfad in [mh(r)] + ([oben(r)] if r in OBEN else []):
            n = unreal.load_asset(pfad)
            if not n:
                fail(f"{pfad} fehlt")
            if "AshTon" in [str(t) for t in AL.get_animation_notify_track_names(n)]:
                AL.remove_animation_notify_events_by_track(n, "AshTon")
            else:
                AL.add_animation_notify_track(n, "AshTon")
            t = max(0.0, peak_time(n) - VOR)
            no = AL.add_animation_notify_event(n, "AshTon", t, unreal.AnimNotify_PlaySound)
            no.set_editor_property("sound", unreal.load_asset(SCHWUNG.format(k % 6 + 1)))
            no.set_editor_property("volume_multiplier", LAUT * (1.25 if r in ("WH", "WLauf", "WKonter") else 1.0))
            no.set_editor_property("pitch_multiplier", HOEHE * (0.9 if r == "WH" else 1.0))
            n.modify()
            eal.save_loaded_asset(n, only_if_is_dirty=False)
            fertig.append((n.get_name().replace("A_Ash_Sword_", ""), round(t, 2)))
    print(TAG, "schwung", len(fertig), fertig)

if PART == "pruefen":
    bad = []
    _, rows = dt_rows()
    zeilen = {r[0]: r for r in rows}
    for r in A:
        s = unreal.load_asset(mh(r))
        if not s:
            bad.append(f"{r}: Clip fehlt")
            continue
        if r in SCHLEIFEN and not s.get_editor_property("force_root_lock"):
            bad.append(f"{r}: kein Root Lock")
        if r in SCHLAEGE:
            z = zeilen.get(f"Faust_{r}")
            if not z or mh(r).split("/")[-1] not in z[2]:
                bad.append(f"Zeile Faust_{r} fehlt/falsch")
            nt = sum(1 for e in AL.get_animation_notify_events(s) if e.get_editor_property("notify") and "TraceDamage" in e.get_editor_property("notify").get_class().get_name())
            if nt != 1:
                bad.append(f"{r}: {nt} Treffer-Marken")
            if not s.get_editor_property("enable_root_motion"):
                bad.append(f"{r}: Root Motion aus")
    for zeile in EXEC.values():
        if "/Bewegung/MH/" not in zeilen.get(zeile, ["", "", ""])[2]:
            bad.append(f"{zeile} zeigt nicht mehr auf den bisherigen Clip")
    cdo = unreal.get_default_object(unreal.load_asset(KAMPF).generated_class())
    zl = [str(x.row_name) for x in cdo.get_editor_property("Zeilen")]
    if zl[ERSTE_ROLLE:ERSTE_ROLLE + len(SCHLAEGE)] != [f"Faust_{r}" for r in SCHLAEGE]:
        bad.append(f"AC_AshKampf.Zeilen ab {ERSTE_ROLLE}: {zl[ERSTE_ROLLE:]}")
    if len(zl) < ERSTE_ROLLE or zl[1] != "Faust_L1" or zl[11] != "Faust_B1":
        bad.append(f"Faust/Bogen-Zeilen verändert: {zl[:12]}")
    for feld in ("WeiterVon", "WeiterBis", "Abbruch", "Faktor", "Ausdauer", "ZeilenOben"):
        if len(cdo.get_editor_property(feld)) != len(zl):
            bad.append(f"{feld} hat {len(cdo.get_editor_property(feld))} statt {len(zl)} Einträge")
    if bad:
        print(TAG, "FAILED", "; ".join(bad))
    else:
        print(TAG, "PASSED", len(A), "Clips,", len(SCHLAEGE), "Rollen ab", ERSTE_ROLLE)
