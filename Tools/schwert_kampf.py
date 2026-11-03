"""Schwert-Kampf Teil 2 (Plan docs/superpowers/plans/2026-10-23-schwert-teil2.md): Clips aus dem 9CG Sword Animation Pack
(Ash/Content/Vendor/SwordAnimations9CG, git-ignoriert; Inhalt docs/reference/9cg-schwert-animationen.md) auf den MetaHuman, Zeilen,
Treffer-Marken und AC_AshKampf-Werte der Schwert-Rollen 19..25 (W1..W4 leicht, WH schwer, WLauf, WKonter). Muster: Tools/kampf_setup.py.
Teil 3 (Plan docs/superpowers/plans/2026-10-23-schwert-bcd.md, S7even 23.10. abends): Schläge, Stehen und Kampfbewegung aus BCD
CoolSword V3 (Ash/Content/Vendor/BCD_Anims, UE4-Mannequin, Umrechner der Faust-Clips); Block, Parade, Ziehen bleiben 9CG.
Rollen 19..27: W1..W4 leicht, WH schwer, WLauf, WKonter, WH2, WH3 (schwere Kombo).
Teil 4 (Plan docs/superpowers/plans/2026-10-25-schwert-ps-bewegung.md, S7even 25.10.: „genau so soll sich mein char in ash steuern“):
Hiebe, Stehen und Kampfbewegung aus Combat Master Powerful Sword (Ash/Content/Vendor/CombatMasterAnimBundle), Rolle 28 = WH4 (C4).
Aufruf: ue_remote.py "G:/Game/Tools/schwert_kampf.py <teil>" --project Ash   (kein Play)
Teile: umrechnen | zeilen | marken | werte | griffkurve | aufrichten | becken_zurueck | pruefen
Teil 4 (PS) Reihenfolge: umrechnen, zeilen, marken, zeilen, schwung, werte, griffps, griffkurve, bewegung, pruefen"""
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
BCD = "/Game/Vendor/BCD_Anims"
BCD_Q = f"{BCD}/Animations/CoolSwordV3Anims/RootMotion"   # Root-Motion-Fassungen (Schritt nach vorn messbar, SCHRITT_MAX staucht)
BCD_MESH = f"{BCD}/Demo/Characters/Mannequin_UE4/Meshes/SK_Mannequin_CS3"
BCD_RTG = "/Game/Ash/Characters/Animations/Kampf/RTG_AshAuto_Fight_To_MH"   # UE4-Mannequin -> MetaHuman (Faust-Clips)
PS_Q = "/Game/Vendor/CombatMasterAnimBundle/Animations/PowerfulSwordAnims/RM"   # Powerful Sword, alle Clips mit Wurzelweg
PS_MESH = "/Game/Vendor/CombatMasterAnimBundle/Demo/Characters/Mannequin_UE4/Meshes/SK_Mannequin_PowerfulSword"
ZIEL = "/Game/Ash/Characters/Animations/Kampf/Schwert"
DT_PLAYER = "/Game/Ash/Characters/Animations/DT_AshAnimations_Player"
KAMPF = "/Game/Ash/Systems/Combat/AC_AshKampf"

# Rolle -> 9CG-Quellclip (Sequence2, ohne _Seq). S7even 22.10. nachts: Kombo, schwerer Schlag, Konter nach Parade
# S7even 23.10. nach den Filmstreifen: „bleib bei 9CG, nimm die ruhigsten Clips ohne Sprünge“ -> Kombo Wave 05 (auf der Stelle, kein Sprung),
# schwerer Schlag Combo_Attack_03_03 (Ausholen über Kopf, kein Sprung; Power_Attack_End sprang 3 m hoch). Messung: Füße/Becken je Clip.
# S7even 23.10. abends: 9CG „Style sieht nicht gut aus“ -> BCD (Wahl Claude nach Filmstreifen, Seite PZqfnKCeSuX5K7yUcTSs8k): leichte Kombo aus
# den bodennahen Teilschritten C01, C02, A02, C03 (je < 80 cm), schwere Kombo B01-B03 (Überkopf), Lauf D01, Konter A03, Stehen Idle.
# S7even 24.10. (bewegte Clips, Urteile auf der Seite; Vorschlag Claude angenommen): Linksklick A01 -> A02 -> E02 -> E03 (alle „Gefällt mir“;
# C01/C02/C03 nur „Geht so“), Konter D02 statt A03; schwere Kombo, Lauf, Stehen und Bewegung bleiben.
# S7even 25.10. (Lager-Figur BP_PS_Player, Teil 4): Linksklick PS_Combo_A1–A4, Rechtsklick C1–C4 („C4 als vierten Hieb“), Stehen PS_Idle;
# Lauf-Angriff und Konter bleiben BCD. BCD vorher: leicht A01/A02/E02/E03, schwer B01–B03, Stehen Anim_CS3_Idle_RM.
A = {"W1": "Anim_PS_Combo_A1_RM", "W2": "Anim_PS_Combo_A2_RM", "W3": "Anim_PS_Combo_A3_RM", "W4": "Anim_PS_Combo_A4_RM",
     "WH": "Anim_PS_Combo_C1_RM", "WLauf": "Anim_CS3_Combo_D01_RM", "WKonter": "Anim_CS3_Combo_D02_RM",
     "WH2": "Anim_PS_Combo_C2_RM", "WH3": "Anim_PS_Combo_C3_RM", "WH4": "Anim_PS_Combo_C4_RM", "Stehen": "Anim_PS_Idle_RM",
     "Sprint": "Run_Fast_Combat_Loop_RM",   # S7even 24.10. (Seite Schwert Joggen): Sprinten = 9CG schnelles Kampf-Laufen (BCD hat nur ein Rennen)
     "Block": "Block_Loop", "Haltung": "Idle_Combat", "HaltungNormal": "Idle", "BlockTreffer": "Block_Hit", "BlockBruch": "Block_Hit_Break", "Parade": "Parry_R",
     "ExecVorn": "Execution_01", "ExecHinten": "Execution_02", "Schleich": "Execution_03",
     "ZiehenStand": "Sword1h_Equip", "WegStand": "Sword1h_Holster",   # 24.10.: Kubold statt 9CG (S7even; Kubold hält das Schwert wie BCD) "ZiehenGehen": "Walk_to_Walk_Combat",
     "WegGehen": "Walk_Combat_to_Walk", "ZiehenLaufen": "Run_to_Run_Combat", "WegLaufen": "Run_Combat_to_Run"}
SCHLAEGE = ["W1", "W2", "W3", "W4", "WH", "WLauf", "WKonter", "WH2", "WH3", "WH4"]   # Rollen 19..28 in AC_AshKampf (Reihenfolge = Index)
ERSTE_ROLLE = 19
SCHLEIFEN = ["Block", "Haltung", "Stehen", "Sprint"]   # Root Lock (Oberkörper-Schleifen im ABP)
OBEN = ["W1", "W2", "W3", "W4", "WKonter"]   # im Laufen nur Oberkörper (wie Faust)
EXEC = {"ExecVorn": "Attack_Sword_ExecVorn", "ExecHinten": "Attack_Sword_ExecHinten", "Schleich": "Attack_Sword_Schleich"}   # ESRPG-Zeilen (AshLaufAngriff)
# Stellknöpfe (Anleitung §43): Tempo, Wurzelweg je Schlag höchstens (S7even 22.10.: höchstens 1,5 m), Fenster, Faktor, Ausdauer
SCHLAG_RATE = float(os.environ.get("ASH_SCHWERT_RATE", "1.0"))
# S7even 25.10.: Schritt der PS-Hiebe „ganz lassen wie im Lager“ -> leicht/schwer ohne Grenze (vorher 100/120; nur stauchen, nie strecken)
SCHRITT_MAX = {"W": float("inf"), "WH": float("inf"), "WLauf": 330.0, "WKonter": 100.0}
exec(open("G:/Game/Tools/ash_tables/schaden_csv.py", encoding="utf-8").read())   # Kapitel 8: Zahlen aus ash_schaden.csv
FAKTOR = schaden_gruppe("Schwert", "Faktor_")
AUSDAUER = {"W": 8.0, "WH": 15.0, "WLauf": 10.0, "WKonter": 0.0}
WEITER_AB, ABBRUCH_AB = 0.55, 0.60
LADE_VOR, LADE_MAX, LADE_BONUS = 0.12, 1.5, schaden("Schwert", "LadeBonus")   # Aufladen: Haltepunkt vor dem Schwung (s), höchstens (s), Schaden × (1 + Bonus × Anteil)
LADE_AN = False   # S7even 24.10.: „mach erstmal den aufgeladenen Schlag wieder weg“ – aus = kein LadePunkt, der Hieb hält nie an


def fail(t):
    raise RuntimeError(f"{TAG} FEHLER {t}")


def art(r):
    return "WH" if r.startswith("WH") else r if r in FAKTOR else r[0]


KUBOLD_Q = "/Game/Vendor/SwordAnimsetPro/Animations/InPlace"   # Kubold Sword Animset Pro (Ziehen/Wegstecken, 24.10.)
KUBOLD_MESH = "/Game/Vendor/SwordAnimsetPro/UE4_Mannequin/Mesh/SK_Mannequin"


def ist_kubold(rolle):
    return A[rolle].startswith("Sword1h_")


def ist_bcd(rolle):
    return A[rolle].startswith("Anim_CS3_")


def ist_ps(rolle):
    return A[rolle].startswith("Anim_PS_")


def quelle(rolle):
    if ist_kubold(rolle):
        return f"{KUBOLD_Q}/{A[rolle]}"
    if ist_bcd(rolle) or ist_ps(rolle):   # BCD/PS legen Attack/Idle/Locomotion in Unterordner
        q = PS_Q if ist_ps(rolle) else BCD_Q
        hits = [p.split(".")[0] for p in eal.list_assets(q, recursive=True, include_folder=False) if p.split(".")[0].endswith("/" + A[rolle])]
        if not hits:
            fail(f"{rolle}: {A[rolle]} nicht in {q}")
        return hits[0]
    hits = [p for p in eal.list_assets(Q, recursive=True, include_folder=False) if p.split(".")[0].endswith("/" + A[rolle] + "_Seq")]
    if not hits:
        fail(f"{rolle}: {A[rolle]}_Seq nicht im Paket")
    return hits[0].split(".")[0]


def mh(rolle):
    n = A[rolle]
    return f"{ZIEL}/A_Ash_Sword_{n[:-3] if (n.endswith('_RM') and (ist_bcd(rolle) or ist_ps(rolle))) else n}"   # 9CG-Namen behalten ihr _RM (Umrechnen ersetzt nur _Seq)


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
        data = [eal.find_asset_data(quelle(r)) for r in neu if not (ist_bcd(r) or ist_kubold(r) or ist_ps(r))]
        res = list(unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, src, tgt, rtg, "_Seq", "", "A_Ash_Sword_", "", ZIEL, False, False, False)) if data else []
        data = [eal.find_asset_data(quelle(r)) for r in neu if ist_kubold(r)]
        if data:   # Kubold: eigenes UE4-Mannequin, Umrechner wie BCD, Name unverändert
            res += list(unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, unreal.load_asset(KUBOLD_MESH), tgt, unreal.load_asset(BCD_RTG),
                                                                                "", "", "A_Ash_Sword_", "", ZIEL, False, False, False))
        data = [eal.find_asset_data(quelle(r)) for r in neu if ist_bcd(r)]
        if data:   # BCD: eigenes Quell-Modell und Umrechner, Name ohne _RM
            res += list(unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, unreal.load_asset(BCD_MESH), tgt, unreal.load_asset(BCD_RTG),
                                                                                "_RM", "", "A_Ash_Sword_", "", ZIEL, False, False, False))
        data = [eal.find_asset_data(quelle(r)) for r in neu if ist_ps(r)]
        if data:   # Powerful Sword: eigenes UE4-Mannequin, Umrechner wie BCD, Name ohne _RM
            res += list(unreal.IKRetargetBatchOperation.duplicate_and_retarget(data, unreal.load_asset(PS_MESH), tgt, unreal.load_asset(BCD_RTG),
                                                                                "_RM", "", "A_Ash_Sword_", "", ZIEL, False, False, False))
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
    bk_ps = "G:/Game/Tools/ash_tables/backup/DT_AshAnimations_Player_vor_ps.csv"   # Teil 4: Stand mit den BCD-Hieben (25.10.)
    if not os.path.exists(bk_ps):
        open(bk_ps, "w", encoding="utf-8", newline="").write(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))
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
    # Teil 3 Aufladen (Rechtsklick halten): schwere Hiebe halten am Scheitel des Ausholens an – höchste Schwerthand vor dem Schwung-Moment
    # (Bildserie 23.10.: LADE_VOR s vor dem Schwung hielt mitten im Abwärtsschlag); Variablen aus add_kampf.mjs schwert5
    def scheitel(seq):
        L, pk = seq.get_play_length(), peak_time(seq)
        path = [b for b in reversed(list(AL.find_bone_path_to_root(seq, "hand_r"))) if str(b) != "root"]
        best = (-1e9, max(0.05, pk - LADE_VOR))
        for i in range(int(pk * 60) + 1):
            t_ = i / 60.0
            xf = unreal.Transform()
            for b in path:
                xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, b, t_, False), xf)
            best = max(best, (xf.translation.z, t_))
        return max(0.05, best[1])
    try:
        lp = list(cdo.get_editor_property("LadePunkt"))
        lp = (lp + [0.0] * ERSTE_ROLLE)[:ERSTE_ROLLE] + [scheitel(unreal.load_asset(mh(r))) / SCHLAG_RATE if (LADE_AN and art(r) == "WH") else 0.0 for r in SCHLAEGE]
        cdo.set_editor_property("LadePunkt", lp)
        cdo.set_editor_property("LadeMax", LADE_MAX)
        cdo.set_editor_property("LadeBonus", LADE_BONUS)
    except Exception as e:
        print(TAG, "Hinweis: Lade-Werte fehlen noch (erst add_kampf.mjs schwert5)", e)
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
    for feld, rolle in (("BlockAnimSchwert", "Block"), ("HaltungAnimSchwert", "Stehen")):   # Teil 3: Stehen = BCD Idle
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
    # Ziehen/Wegstecken der Schwerter = 9CG-Übergänge normal <-> Kampf im Stand (Überarbeitung 23.10.: die Scheide sitzt im Paket quer an
    # der linken Hüfte, Griff vorn am Bauch – genau unsere Halterung; die Hüft-Sockel stehen seit griff9cg an dieser Stelle). Griff-Momente
    # aus dem Waffen-Knochen weapon_r1 des Pakets gemessen (Hand erreicht/verlässt das Schwert). Halter-Index 12/13 (Tools/add_holster.mjs).
    # Vorher (Nacht 23.10.): Essential Sword & Shield Kandidat 26 – endete in Schild-Haltung, Scheide passte nicht.
    ZIEH = [("ZiehenStand", 0.20), ("WegStand", 0.72)]   # 24.10. Kubold: Hand der linken Hüfte am nächsten (vorher 9CG 0,55/0,49)
    hb = unreal.load_asset("/Game/Ash/Systems/Combat/AC_AshHolster")
    hc = unreal.get_default_object(hb.generated_class())
    anims, griffe, laengen = list(hc.get_editor_property("ZiehAnims")), list(hc.get_editor_property("ZiehGriff")), list(hc.get_editor_property("ZiehLaenge"))
    if len(anims) < 12:
        fail(f"ZiehAnims hat {len(anims)} statt 12 Einträge")
    neu_s = [unreal.load_asset(mh(r)) for r, _ in ZIEH]
    for s in neu_s:
        s.set_editor_property("enable_root_motion", False)
        s.set_editor_property("force_root_lock", True)
        eal.save_loaded_asset(s, only_if_is_dirty=False)
    anims, griffe, laengen = anims[:12] + neu_s, griffe[:12] + [g for _, g in ZIEH], laengen[:12] + [s.get_play_length() for s in neu_s]
    hc.set_editor_property("ZiehAnims", anims)
    hc.set_editor_property("ZiehGriff", griffe)
    hc.set_editor_property("ZiehLaenge", laengen)
    unreal.BlueprintEditorLibrary.compile_blueprint(hb)
    hb.modify()
    print(TAG, "ziehen", eal.save_loaded_asset(hb, only_if_is_dirty=False), "Index 12/13", [(s.get_name(), round(L, 2), g) for s, L, g in zip(neu_s, laengen[12:], griffe[12:])])

if PART in ("griff9cg", "griffbcd", "griffps"):
    # Überarbeitung 23.10. (S7even: „passt alles noch nicht“; Bildserie schwert_serie_bew): das 9CG-Skelett trägt das Schwert am eigenen
    # Knochen weapon_r1 – in allen Kampf-Clips fest an der Hand, in der normalen Haltung quer an der linken Hüfte (Griff vorn am Bauch).
    # Der MetaHuman hat den Knochen nicht -> Griff-Sockel AshGrip_Sword_<K> und Hüft-Sockel AshHalter_L_<Name> übernehmen genau diese Lagen.
    # Unsere Modelle stehen längs -Z (Drehpunkt Griffmitte), das 9CG-Schwert längs +Y mit der Parierstange bei y=0 -> Umrechnung je Modell
    # über die Parierstange (wie schwert_griff.parierstange). Alte Sockel-Lagen: Tools/ash_tables/backup/schwert_sockel_vor_9cg.json.
    import json
    BODY = "/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh"
    skm = unreal.load_asset(BODY)
    MM = unreal.MathLibrary
    sds = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    sdl = unreal.SubobjectDataBlueprintFunctionLibrary
    SCHW = {"Iron": ("/Game/Ash/Items/Sword/BP_AshSword", "Sword"), "Wood": ("/Game/Ash/Items/WoodSword/BP_AshWoodSword", "WoodSword"),
            "Steel": ("/Game/Ash/Items/SteelSword/BP_AshSteelSword", "SteelSword"), "Legend": ("/Game/Ash/Items/LegendSword/BP_AshLegendSword", "LegendSword")}

    def ash_mesh(bp):
        for hd in sds.k2_gather_subobject_data_for_blueprint(bp):
            o = sdl.get_associated_object(sds.k2_find_subobject_data_from_handle(hd))
            if o and o.get_name().replace("_GEN_VARIABLE", "") == "AshMesh":
                return o
        fail(f"{bp.get_name()} ohne AshMesh")

    def parierstange(sm, mit_achse=False):
        # Höhe (z) der breitesten Scheibe = Parierstange; mit_achse: dazu, ob sie längs x oder y liegt (Teil 3, BCD-Schwert)
        md = unreal.GeometryScript_AssetUtils.copy_mesh_from_static_mesh(sm, unreal.DynamicMesh(), unreal.GeometryScriptCopyMeshFromAssetOptions(),
                                                                          unreal.GeometryScriptMeshReadLOD())[0]
        MQ = unreal.GeometryScript_MeshQueries
        pts = [p for p, ok in (MQ.get_vertex_position(md, i) for i in range(MQ.get_vertex_count(md))) if ok]
        zs = [p.z for p in pts]
        lo, hi = min(zs), max(zs)
        bx, by = [0.0] * 80, [0.0] * 80
        for p in pts:
            i = min(79, int((p.z - lo) / (hi - lo) * 80))
            bx[i], by[i] = max(bx[i], abs(p.x)), max(by[i], abs(p.y))
        breite = [max(a, b) for a, b in zip(bx, by)] if mit_achse else bx
        i = max(range(80), key=lambda k: breite[k])
        z = lo + (i + 0.5) * (hi - lo) / 80
        return (z, "x" if bx[i] >= by[i] else "y") if mit_achse else z

    def cs(seq, bone, t):
        xf = unreal.Transform()
        for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
            xf = MM.compose_transforms(AL.get_bone_pose_for_time(seq, b, t, False), xf)
        return xf

    def waffe_zu(quelle_seq, mh_seq, knochen):
        # Lage von weapon_r1 (Manny-Clip) im Raum des Knochens <knochen> der MetaHuman-Kopie: Drehung aus dem Komponenten-Raum, Versatz zum
        # Knochen aus dem Manny-Clip (Proportionen verschieden), beide bei t=0
        w, bm, bh = cs(quelle_seq, "weapon_r1", 0.0), cs(quelle_seq, knochen, 0.0), cs(mh_seq, knochen, 0.0)
        ausgerichtet = unreal.Transform(bh.translation + (w.translation - bm.translation), w.rotation.rotator(), unreal.Vector(1, 1, 1))
        return MM.make_relative_transform(ausgerichtet, bh)

    kampf = waffe_zu(unreal.load_asset(quelle("Haltung")), unreal.load_asset(mh("Haltung")), "hand_r")
    scheide = waffe_zu(unreal.load_asset(quelle("HaltungNormal")), unreal.load_asset(mh("HaltungNormal")), "pelvis")
    R = MM.make_rot_from_xz(unreal.Vector(1, 0, 0), unreal.Vector(0, -1, 0))   # unser +X -> 9CG +X (Parierstange), unser +Z -> 9CG -Y (Klinge +Y)
    if PART in ("griffbcd", "griffps"):
        # Teil 3 (23.10. abends): Hand-Sockel aus dem BCD-Sockel S_SwordV3_R (Lage des BCD-Schwerts in der Hand, BCD-Stehen). Das BCD-Schwert
        # steht wie unsere Modelle längs -Z -> Umrechnung nur über die Höhe der Parierstange (und 90° Gier, falls sie quer liegt).
        # Hüft-Sockel bleiben (Ziehen/Wegstecken weiter 9CG). Vorige Lagen: Tools/ash_tables/backup/schwert_sockel_vor_bcd.json
        # Teil 4 (griffps, 25.10.): dasselbe mit dem Powerful-Sword-Sockel S_SwordR (PS hält die Klinge 23° anders als BCD; die PS-Hiebe sind
        # für diesen Griff gemacht). Das PS-Schwert steht längs +Z -> zusätzlich 180° Rollen. Vorige Lagen: backup/schwert_sockel_vor_ps.json
        src, mhs = unreal.load_asset(quelle("Stehen")), unreal.load_asset(mh("Stehen"))
        bso = unreal.load_asset(PS_MESH if PART == "griffps" else BCD_MESH).find_socket("S_SwordR" if PART == "griffps" else "S_SwordV3_R")
        w = MM.compose_transforms(bso.get_socket_local_transform(), cs(src, str(bso.get_editor_property("bone_name")), 0.0))
        bm, bh = cs(src, "hand_r", 0.0), cs(mhs, "hand_r", 0.0)
        kampf = MM.make_relative_transform(unreal.Transform(bh.translation + (w.translation - bm.translation), w.rotation.rotator(), unreal.Vector(1, 1, 1)), bh)
        gb, achse_b = parierstange(unreal.load_asset("/Game/Vendor/CombatMasterAnimBundle/Weapon/Sword/SM_PowerfulSword" if PART == "griffps"
                                                     else f"{BCD}/Weapons/SM_CS3_LongSword"), True)
    alt, neu = {}, []
    for k, (bp_pfad, name) in SCHW.items():
        m = ash_mesh(unreal.load_asset(bp_pfad))
        s = m.get_editor_property("relative_scale3d").z
        g = parierstange(m.get_editor_property("static_mesh")) * s
        M = unreal.Transform(unreal.Vector(0, g, 0), R, unreal.Vector(1, 1, 1))   # Parierstange (0,0,g) -> 9CG (0,0,0)
        paare = ((f"AshGrip_Sword_{k}", kampf, "hand_r"), (f"AshHalter_L_{name}", scheide, "pelvis"))
        if PART in ("griffbcd", "griffps"):
            go, achse_o = parierstange(m.get_editor_property("static_mesh"), True)
            flip = PART == "griffps"   # PS-Klinge +Z: unsere -Z-Klinge um X umklappen, Parierstange z -> -z
            Rb = unreal.Rotator(roll=180.0 if flip else 0.0, pitch=0, yaw=0.0 if achse_o == achse_b else 90.0)
            M = unreal.Transform(unreal.Vector(0, 0, gb + go * s if flip else gb - go * s), Rb, unreal.Vector(1, 1, 1))   # unsere -> Vorlagen-Parierstange
            paare = paare[:1]
        for sn, ziel, knochen in paare:
            so = skm.find_socket(sn)
            if not so:
                fail(f"Sockel {sn} fehlt am Körper")
            if str(so.get_editor_property("bone_name")) != knochen:
                so.set_socket_parent(skm, knochen)
            x = so.get_socket_local_transform()
            alt[sn] = [x.translation.x, x.translation.y, x.translation.z, x.rotation.rotator().roll, x.rotation.rotator().pitch, x.rotation.rotator().yaw]
            lage = MM.compose_transforms(M, ziel)
            so.set_socket_local_transform(unreal.Transform(lage.translation, lage.rotation.rotator(), unreal.Vector(1, 1, 1)))
            neu.append((sn, knochen, [round(v) for v in (lage.translation.x, lage.translation.y, lage.translation.z)]))
    bk = "G:/Game/Tools/ash_tables/backup/" + {"griffbcd": "schwert_sockel_vor_bcd.json", "griffps": "schwert_sockel_vor_ps.json"}.get(PART, "schwert_sockel_vor_9cg.json")
    if not os.path.exists(bk):
        json.dump(alt, open(bk, "w", encoding="utf-8"), indent=1)
    skm.modify()
    print(TAG, PART, eal.save_loaded_asset(skm, only_if_is_dirty=False), neu)

# ---- Kampfbewegung mit Schwert (S7even 23.10.: „bau zuerst die 9CG-Kampfbewegung für die Beine“): 9CG Walk_Combat/Run_Combat je Richtung
# (die _RM-Fassungen, damit Tempo und Richtung messbar sind; danach Root Lock, das Tempo macht die Kapsel) -> BS_Ash_Sword_Combat wie
# kampf_setup.py bewegung_bs (Richtung -180..180, Tempo 0..800; Stand = Idle_Combat; Sprint vorwärts = Run_Fast_Combat).
# Teil 3 (23.10. abends): BCD CoolSword V3 Walk/Run je Richtung statt 9CG; Sprint vorwärts = Run_F schneller abgespielt (BCD hat keinen Sprint).
BEW_RICHTUNG = {"F": 0.0, "FL": -45.0, "FR": 45.0, "L": -90.0, "R": 90.0, "BL": -135.0, "BR": 135.0, "B": 180.0}
# Teil 4 (25.10.): Powerful Sword Gehen 150 / Joggen 350 in 8 Richtungen, Sprint 9CG bei 750 – Werte der Lager-Figur (Plan 2026-10-25),
# Rate je Clip = Linie / Wurzel-Tempo; das Tempo mit Schwert setzt BP_AshPlayerCharacter.AshSchwertSteuer (add_kampf.mjs schwert_steuer).
# BCD vorher: {"Anim_CS3_Walk_": 206.0, "Anim_CS3_Run_": 515.0}, Sprint 721, Quelle BCD_Q.
BEW_GANG = {"Anim_PS_Hit_Walk_": 150.0, "Anim_PS_Hit_Run_": 350.0}
BEW_SPRINT = ("Sprint", 750.0)
BEW_Q, BEW_MESH = PS_Q, PS_MESH
BEW_GLAETTEN = (0.1, 0.12)   # Glättung Richtung / Tempo in s (Average), Richtung mit Wrap Input – wie BS_PS_Bewegung im Lager
# Paket-Fehler (25.10.): PS Walk_FR läuft schon in der Quelle geradeaus (Wurzel 0°, 119 cm/s) -> weglassen, der Raum mischt F mit R
BEW_OHNE = {"Anim_PS_Hit_Walk_FR_RM"}
BS_SCHWERT = f"{ZIEL}/BS_Ash_Sword_Combat"


def bew_quellen():
    namen = [f"{g}{d}_RM" for g in BEW_GANG for d in BEW_RICHTUNG if f"{g}{d}_RM" not in BEW_OHNE]
    alle = {p.split(".")[0].split("/")[-1]: p.split(".")[0] for p in eal.list_assets(BEW_Q, recursive=True, include_folder=False)}
    fehlt = [n for n in namen if n not in alle]
    if fehlt:
        fail(f"bewegung: fehlt im Paket {fehlt}")
    return {n: alle[n] for n in namen}


if PART == "bewegung":
    import math
    qs = bew_quellen()
    ziel = lambda n: f"{ZIEL}/A_Ash_Sword_{n[:-3]}"   # ohne _RM
    neu = [n for n in qs if not eal.does_asset_exist(ziel(n))]
    if neu:
        res = unreal.IKRetargetBatchOperation.duplicate_and_retarget([eal.find_asset_data(qs[n]) for n in neu], unreal.load_asset(BEW_MESH),
              unreal.load_asset(MH_MESH), unreal.load_asset(BCD_RTG), "_RM", "", "A_Ash_Sword_", "", ZIEL, False, False, False)
        unreal.EditorLoadingAndSavingUtils.save_packages([unreal.load_package(str(x.package_name)) for x in res], True)
        unreal.SystemLibrary.collect_garbage()

    def probe(anim, x, y, rate=1.0):
        s_ = unreal.BlendSample()
        s_.set_editor_property("animation", anim)
        s_.set_editor_property("sample_value", unreal.Vector(x, y, 0.0))
        s_.set_editor_property("rate_scale", rate)
        return s_

    idle = unreal.load_asset(mh("Stehen"))
    smp = [probe(idle, x, 0.0) for x in (-180.0, -90.0, 0.0, 90.0, 180.0)]
    mess = []
    for n in list(qs) + [BEW_SPRINT[0] + "#Sprint"]:
        s_ = unreal.load_asset(mh(BEW_SPRINT[0]) if n.endswith("#Sprint") else ziel(n))
        if not s_:
            fail(f"bewegung: {ziel(n)} fehlt nach dem Umrechnen")
        L = s_.get_play_length()
        a = AL.get_bone_pose_for_time(s_, "root", 0.0, False).translation
        e = AL.get_bone_pose_for_time(s_, "root", L, False).translation
        tempo, winkel = math.hypot(e.x - a.x, e.y - a.y) / L, math.degrees(math.atan2(a.x - e.x, e.y - a.y))   # MetaHuman: vorn = +Y, rechts = -X
        s_.set_editor_property("enable_root_motion", False)
        s_.set_editor_property("force_root_lock", True)
        eal.save_loaded_asset(s_, only_if_is_dirty=False)
        if n.endswith("#Sprint"):
            x, y = 0.0, BEW_SPRINT[1]
        else:
            g = next(k for k in BEW_GANG if n.startswith(k))
            x, y = BEW_RICHTUNG[n[len(g):-3]], BEW_GANG[g]
        rate = round(y / tempo, 3) if tempo > 10.0 else 1.0
        smp.append(probe(s_, x, y, rate))
        if x == 180.0:
            smp.append(probe(s_, -180.0, y, rate))
        mess.append((n.replace("_Loop", "").replace("_RM", ""), round(tempo), round(winkel), x, rate))
        if tempo > 10.0 and abs((winkel - x + 540.0) % 360.0 - 180.0) > 30.0:
            fail(f"bewegung: {n} läuft nach {winkel:.0f}°, erwartet {x}° (Richtungs-Vorzeichen prüfen)")
    bs = unreal.load_asset(BS_SCHWERT)
    if not bs:
        f = unreal.BlendSpaceFactoryNew()
        f.set_editor_property("target_skeleton", unreal.load_asset(MH_MESH).get_editor_property("skeleton"))
        bs = unreal.AssetToolsHelpers.get_asset_tools().create_asset(BS_SCHWERT.split("/")[-1], ZIEL, unreal.BlendSpace, f)
    ps = list(bs.get_editor_property("blend_parameters"))
    for i, (dn, lo, hi, gn) in enumerate((("Direction", -180.0, 180.0, 8), ("Speed", 0.0, 800.0, 16))):
        ps[i].set_editor_property("display_name", dn)
        ps[i].set_editor_property("min", lo)
        ps[i].set_editor_property("max", hi)
        ps[i].set_editor_property("grid_num", gn)
    ps[0].set_editor_property("wrap_input", True)   # Richtung: Glättung über ±180 hinweg ohne Umweg über vorn (Lager-Figur)
    bs.set_editor_property("blend_parameters", ps)
    ip = list(bs.get_editor_property("interpolation_param"))
    for i, zeit in enumerate(BEW_GLAETTEN):
        ip[i].set_editor_property("interpolation_time", zeit)
        ip[i].set_editor_property("interpolation_type", unreal.FilterInterpolationType.BSIT_AVERAGE)
    bs.set_editor_property("interpolation_param", ip)
    bs.set_editor_property("sample_data", smp)
    bs.modify()
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([bs])   # Raster-Tabelle rechnet nur der Blend-Space-Editor (Falle 12.10.)
    eal.save_loaded_asset(bs, only_if_is_dirty=False)
    print(TAG, "bewegung", len(smp), "Proben (Name, cm/s, Grad gemessen, Grad im BS, Rate)", mess)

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

# ---- Griff der 9CG-Clips (24.10., S7even: „repariere den Griff von Sprint und Block in der echten Figur“): 9CG hält das Schwert am
# eigenen Knochen 32° steiler als der heutige BCD-Hand-Sockel. Die 9CG-Rollen bekommen die Kurve AshGriff9CG = 1; AC_AshKampf.GriffKurve
# (add_kampf.mjs griff9cg) versetzt das Schwert jedes Bild um Kurve × Korrektur des Sockels – blendet mit der Animation über.
# Korrektur = 9CG-Sockel-Lage (Sicherung vor BCD) im heutigen Sockel, je Schwert (gleiche Drehung, Versatz je Parierstange 5–8 cm).
GRIFF9_ROLLEN = ["Sprint", "Block", "BlockTreffer", "BlockBruch", "Parade"]
if PART == "griffkurve":
    import json
    fertig = []
    for r in GRIFF9_ROLLEN:
        s_ = unreal.load_asset(mh(r))
        if not s_:
            fail(f"griffkurve: {mh(r)} fehlt")
        if ist_bcd(r) or ist_kubold(r):
            fail(f"griffkurve: {r} ist kein 9CG-Clip mehr ({A[r]}) – Liste GRIFF9_ROLLEN anpassen")
        if AL.does_curve_exist(s_, "AshGriff9CG", unreal.RawCurveTrackTypes.RCT_FLOAT):
            AL.remove_curve(s_, "AshGriff9CG", False)
        AL.add_curve(s_, "AshGriff9CG", unreal.RawCurveTrackTypes.RCT_FLOAT, False)
        AL.add_float_curve_keys(s_, "AshGriff9CG", [0.0, s_.get_play_length()], [1.0, 1.0])
        eal.save_loaded_asset(s_, only_if_is_dirty=False)
        fertig.append(s_.get_name())
    skm = unreal.load_asset("/Game/MetaHumans/MH_Ash_M/Body/SKM_MH_Ash_M_BodyMesh")
    alt = json.load(open("G:/Game/Tools/ash_tables/backup/schwert_sockel_vor_bcd.json", encoding="utf-8"))
    namen, korr = [], []
    for sn, g in alt.items():
        x = unreal.Transform(unreal.Vector(*g[:3]), unreal.Rotator(roll=g[3], pitch=g[4], yaw=g[5]), unreal.Vector(1, 1, 1))
        namen.append(sn)
        korr.append(unreal.MathLibrary.make_relative_transform(x, skm.find_socket(sn).get_socket_local_transform()))
    bp = unreal.load_asset(KAMPF)
    cdo = unreal.get_default_object(bp.generated_class())
    cdo.set_editor_property("Griff9Namen", namen)
    cdo.set_editor_property("Griff9Korr", korr)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    print(TAG, "griffkurve", eal.save_loaded_asset(bp, only_if_is_dirty=False), fertig,
          [(n, round(k.translation.length(), 1), round(k.rotation.rotator().pitch, 1)) for n, k in zip(namen, korr)])

# ---- Rücken aufrichten (24.10., S7even: „die idle sieht aus als hat der typ einen riesen bauch“): der BCD-Steh-Clip lehnt den unteren
# Rücken zurück (Abschnitt spine_01->02 -13°, spine_02->03 -7°; ohne Waffe 0°/+3°) und lässt Hals/Kopf vorhängen – am Mannequin unauffällig,
# am MetaHuman-Körper wölbt sich der Bauch. (Becken allein drehen half nicht – Profilbilder 24.10.)
# Dreht spine_01 um AUFRICHTEN Grad nach vorn (um die Körper-Querachse) und spine_03 genauso zurück: Lendenwirbel gerade, Brust/Arme/Schwert
# behalten ihre Richtung und rücken nur ein paar cm vor. Sicherung des Originals: SICHERUNG (einmalig); rückgängig: Teil becken_zurueck.
AUFRICHTEN = 10.0   # Grad
BECKEN_ROLLEN = ["Stehen"]
SICHERUNG = "/Game/Ash/Dev/AnimTest/Sicherung/{}_vor_becken"   # Name aus dem ersten Versuch (Becken einrollen), enthält das Original
if PART == "aufrichten":
    import math
    MM = unreal.MathLibrary

    def cs_xf(seq, bone, f):
        xf = unreal.Transform()
        for b in reversed(list(AL.find_bone_path_to_root(seq, bone))):
            xf = MM.compose_transforms(AL.get_bone_pose_for_frame(seq, b, f, False), xf)
        return xf

    def segment(seq, f, a, b, vorn):
        d = cs_xf(seq, b, f).translation - cs_xf(seq, a, f).translation
        return math.degrees(math.atan2(d.dot(vorn), d.z))

    fertig = []
    for r in BECKEN_ROLLEN:
        seq = unreal.load_asset(mh(r))
        sich = SICHERUNG.format(seq.get_name())
        if not eal.does_asset_exist(sich):
            eal.duplicate_asset(mh(r), sich)
        alt = unreal.load_asset(sich)
        nf = AL.get_num_frames(alt)
        # Körper-Achsen aus dem Original (Mitte des Clips): quer = Hüftlinie waagrecht, vorn senkrecht dazu Richtung Kopf
        hl, hr = cs_xf(alt, "thigh_l", nf // 2).translation, cs_xf(alt, "thigh_r", nf // 2).translation
        quer = unreal.Vector(hl.x - hr.x, hl.y - hr.y, 0.0)
        quer = quer * (1.0 / quer.length())
        vorn = unreal.Vector(-quer.y, quer.x, 0.0)
        if (cs_xf(alt, "head", nf // 2).translation - cs_xf(alt, "pelvis", nf // 2).translation).dot(vorn) < 0:
            vorn = vorn * -1.0
        achse = unreal.Vector(0, 0, 1).cross(vorn)
        # Vorzeichen prüfen: die Drehung muss „oben“ nach vorn bringen
        probe = MM.transform_direction(unreal.Transform(rotation=MM.rotator_from_axis_and_angle(achse, AUFRICHTEN)), unreal.Vector(0, 0, 1))
        grad = AUFRICHTEN if probe.dot(vorn) > 0 else -AUFRICHTEN
        vor, zur = MM.rotator_from_axis_and_angle(achse, grad), MM.rotator_from_axis_and_angle(achse, -grad)
        spuren = {b: ([], [], []) for b in ("spine_01", "spine_03")}
        for f in range(nf + 1):
            p_cs, s1, s2, s3 = (cs_xf(alt, b, f) for b in ("pelvis", "spine_01", "spine_02", "spine_03"))
            s1_neu = unreal.Transform(s1.translation, MM.compose_rotators(s1.rotation.rotator(), vor), s1.scale3d)
            s2_neu = MM.compose_transforms(AL.get_bone_pose_for_frame(alt, "spine_02", f, False), s1_neu)   # spine_02 dreht mit
            s3_pos = MM.compose_transforms(AL.get_bone_pose_for_frame(alt, "spine_03", f, False), s2_neu).translation
            s3_neu = unreal.Transform(s3_pos, s3.rotation.rotator(), s3.scale3d)   # Richtung wie im Original -> Brust/Arme unverändert
            for b, x in (("spine_01", MM.make_relative_transform(s1_neu, p_cs)), ("spine_03", MM.make_relative_transform(s3_neu, s2_neu))):
                spuren[b][0].append(x.translation)
                spuren[b][1].append(x.rotation)
                spuren[b][2].append(x.scale3d)
        ctrl = seq.get_editor_property("controller")
        for b, (lo, ro, sk) in spuren.items():
            ctrl.set_bone_track_keys(b, lo, ro, sk, True)
        AL.set_bone_compression_settings(seq, AL.get_bone_compression_settings(seq))
        seq.modify()
        eal.save_loaded_asset(seq, only_if_is_dirty=False)
        m = lambda q, a_, b_: round(sum(segment(q, f, a_, b_, vorn) for f in range(0, nf + 1, max(1, nf // 10))) / len(range(0, nf + 1, max(1, nf // 10))), 1)
        fertig.append((seq.get_name(), "spine_01->02", m(alt, "spine_01", "spine_02"), "->", m(seq, "spine_01", "spine_02"),
                       "spine_02->03", m(alt, "spine_02", "spine_03"), "->", m(seq, "spine_02", "spine_03"),
                       "Brust 04->05", m(alt, "spine_04", "spine_05"), "->", m(seq, "spine_04", "spine_05")))
    print(TAG, "aufrichten", AUFRICHTEN, fertig)

if PART == "becken_zurueck":
    # Aufrichten (und den früheren Becken-Versuch) rückgängig: Spuren aus der Sicherung zurück (Clip bleibt am Platz, Verweise bleiben)
    zurueck = []
    for r in BECKEN_ROLLEN:
        seq = unreal.load_asset(mh(r))
        alt = unreal.load_asset(SICHERUNG.format(seq.get_name()))
        if not alt:
            fail(f"becken_zurueck: keine Sicherung für {seq.get_name()}")
        nf = AL.get_num_frames(alt)
        ctrl = seq.get_editor_property("controller")
        for b in ("pelvis", "thigh_l", "thigh_r", "spine_01", "spine_03"):
            k = [AL.get_bone_pose_for_frame(alt, b, f, False) for f in range(nf + 1)]
            ctrl.set_bone_track_keys(b, [x.translation for x in k], [x.rotation for x in k], [x.scale3d for x in k], True)
        AL.set_bone_compression_settings(seq, AL.get_bone_compression_settings(seq))
        seq.modify()
        eal.save_loaded_asset(seq, only_if_is_dirty=False)
        zurueck.append(seq.get_name())
    print(TAG, "becken_zurueck", zurueck)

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
