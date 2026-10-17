# Bogen-Kapitel (Plan docs/superpowers/plans/2026-10-17-bogen-kapitel.md): Werte, Assets, Speichern rund um AC_AshBogen / BP_AshPfeil.
# Logik schreibt Tools/add_bogen.mjs (DSL kompiliert nur -> danach immer Teil „speichern“).
# Aufruf (Ash offen, kein Play): Tools/ue_remote.py "G:/Game/Tools/bogen_setup.py <teil>" --timeout 300
#   pfeil     BP_AshPfeil anlegen (Kind von BP_AshArrowProjectile: Stecken, Bruch, Pfeilarten, richtige Art beim Aufheben – Ruling Task 3)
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
ZEILEN = {"Ash_Bogen_Spannen": ("Bow_St_Spannen_Ash_MH", "Charge_Start_Bow"),
          "Ash_Bogen_Schuss_St": ("Bow_St_Shoot_Light_Ash_MH", "Charge_Release_Bow"),
          "Ash_Bogen_Schuss_Cr": ("Bow_Cr_Shoot_Light_MH", "Charge_Release_Bow")}
SPANN_ZEILE = "Ash_Bogen_Spannen"
SCHUSS_ZEILE_ST = "Ash_Bogen_Schuss_St"
SCHUSS_ZEILE_CR = "Ash_Bogen_Schuss_Cr"
PFEIL_HANDLE = "Ammo_Bow_Arrow"       # DT_Projectiles-Zeile der Pfeile (InitialSpeed 12000, Schaden aus den Attributen des Schützen)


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
    for pfad in (BOGEN, PFEIL, FIGUR, "/Game/Ash/Characters/Animations/Bewegung/ABP_AshFigur"):
        if not eal.does_asset_exist(pfad):
            continue
        bp = unreal.load_asset(pfad)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        st = str(bp.get_editor_property("status"))
        if "ERROR" in st.upper():
            fail(f"{pfad}: {st}")
        out.append((pfad.split("/")[-1], st.split(".")[-1], eal.save_loaded_asset(bp, only_if_is_dirty=False)))
    print(TAG, "speichern", out)
