"""Werkzeuge Teil 1 (Plan docs/superpowers/plans/2026-10-15-werkzeuge-beil-hacke-messer.md), Python-Schritte im Ash-Editor (kein Play).
Aufruf: ue_remote.py "G:/Game/Tools/werkzeug_setup.py <teil>" --project Ash
Teile: pruefen (Zeilen/Kopien/Marken vollständig?), kopien, zeilen, marken (ESRPG-Werkzeug-Marken + Treffer am Schwung-Moment + Schwung-Ton),
       wurzel (Schleifen ohne Wurzelweg)."""
import csv
import io
import os
import re
import sys
import unreal
sys.stdout.reconfigure(encoding="utf-8")
TAG = "ASH-WZ"
PART = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
eal = unreal.EditorAssetLibrary
AL = unreal.AnimationLibrary
MH = "/Game/Ash/Characters/Animations/Bewegung/MH"
RET = "/Game/Ash/Characters/Animations/Retargeted"
ZIEL = "/Game/Ash/Characters/Animations/Werkzeug"

# Namensordnung 20.10. (Tools/anim_ordnung.py): alte Clip-Namen -> neue (A_Ash_…)
import json as _json
_NAMEN = _json.load(open("G:/Game/Tools/anim_namen.json", encoding="utf-8"))
def neu(name):
    return _NAMEN.get(name, name)
DT_PLAYER = "/Game/Ash/Characters/Animations/DT_AshAnimations_Player"
# Zeile -> (Paket-Animation in MH, Werkzeug-Endung der Kopie, Art)  Art: hieb = ein Treffer, schleife = Treffer je Hieb, ohne = kein Treffer
ROLLEN = {
    "Werkzeug_Beil_Hoch1": ("AS_1H_Attack_01_Seq_MH", "Beil", "hieb"),
    "Werkzeug_Beil_Hoch2": ("AS_1H_Attack_02_Seq_MH", "Beil", "hieb"),
    "Werkzeug_Beil_Tief": ("AS_1H_Attack_03_Seq_MH", "Beil", "hieb"),
    "Werkzeug_Beil_Geduckt": ("AS_1H_Crouch_Attack_01_Seq_MH", "Beil", "hieb"),
    "Werkzeug_Beil_Halten_Start": ("AS_BH_Wood-Chopping_Start_Seq_MH", "Beil", "ohne"),
    "Werkzeug_Beil_Halten_Loop": ("AS_BH_Wood-Chopping_Loop_Seq_MH", "Beil", "schleife"),
    "Werkzeug_Beil_Halten_End": ("AS_BH_Wood-Chopping_End_Seq_MH", "Beil", "ohne"),
    "Werkzeug_Hacke_Hoch1": ("AS_2H_Attack_01_Seq_MH", "Hacke", "hieb"),
    "Werkzeug_Hacke_Hoch2": ("AS_2H_Attack_02_Seq_MH", "Hacke", "hieb"),
    "Werkzeug_Hacke_Tief": ("AS_2H_Attack_03_Seq_MH", "Hacke", "hieb"),
    "Werkzeug_Hacke_Geduckt": ("AS_2H_Crouch_Attack_Seq_MH", "Hacke", "hieb"),
    "Werkzeug_Hacke_Halten_Loop": ("AS_BH_Mining_Loop_Seq_MH", "Hacke", "schleife"),
    "Werkzeug_Hacke_Halten_End": ("AS_BH_Mining_Idle_Seq_MH", "Hacke", "ohne"),
    "Werkzeug_Messer_Stich": ("AS_1H_Attack_01_Seq_MH", "Messer", "hieb"),
    "Werkzeug_Messer_Geduckt": ("AS_1H_Crouch_Attack_01_Seq_MH", "Messer", "hieb"),
    "Haeuten": ("AS_BH_Skinning_Seq_MH", "Messer", "ohne"),
    "Haeuten_Geduckt": ("AS_BH_Crouch_Skinning_Seq_MH", "Messer", "ohne"),
}
# ESRPG-Werkzeug-Marken (Zustand Werkzeug-Nutzung, Platz gesperrt, Treffer) aus den heutigen Jess-Fehlschlägen je Werkzeug
MARKEN_QUELLE = {"Beil": "A_Jess_Hatchet_Miss_MH", "Hacke": "A_Jess_Pickaxe_Miss_MH", "Messer": "A_Jess_Stone_Miss_MH"}
SCHWUNG = "/Game/Vendor/RealisticSwordSoundEffects/Cues/Sword_Swoosh/Swoosh_{}_Cue"
SCHWUNG_LAUT, SCHWUNG_HOEHE, SCHWUNG_VOR = 0.45, 1.0, 0.1   # Lautstärke, Tonhöhe (tiefer als Faust 1,2: schwereres Werkzeug), s vor dem Treffer
SCHLEIFE_SCHWELLE, SCHLEIFE_ABSTAND = 0.6, 0.4   # Treffer in Schleifen: Hand schneller als 60 % der schnellsten Stelle, Spitzen ≥ 0,4 s auseinander
WURZEL_MAX = 5.0   # cm Wurzelweg in Schleifen/Start/Ende, darüber Root Lock


def fail(t):
    raise RuntimeError(f"{TAG} FEHLER {t}")


def kopie(zeile):
    quelle, wz, _ = ROLLEN[zeile]
    alt = f"{quelle[:-len('_MH')]}_{wz}_MH" if zeile not in ("Haeuten", "Haeuten_Geduckt") else f"{quelle[:-len('_MH')]}_Haeuten_MH"
    return f"{ZIEL}/{neu(alt)}"   # Namensordnung 20.10.: Kopien heißen A_Ash_Tool_… (Tools/anim_namen.json)


def hand_geschw(seq, bone="hand_r"):
    # Geschwindigkeit der Hand im Komponenten-Raum ohne Wurzel, 60 Proben je Sekunde -> [(Zeit, cm je Probe)]
    L = seq.get_play_length()
    n = max(int(L * 60), 4)
    path = [b for b in reversed(list(AL.find_bone_path_to_root(seq, bone))) if str(b) != "root"]
    pos = []
    for i in range(n + 1):
        xf = unreal.Transform()
        for b in path:
            xf = unreal.MathLibrary.compose_transforms(AL.get_bone_pose_for_time(seq, b, L * i / n, False), xf)
        pos.append(xf.translation)
    return [(L * (i + 0.5) / n, (pos[i + 1] - pos[i]).length()) for i in range(n)]


def treffer_zeiten(seq, art):
    v = hand_geschw(seq, "hand_r")
    if art == "hieb":
        return [max(v, key=lambda x: x[1])[0]]
    if art != "schleife":
        return []
    top = max(x[1] for x in v)
    spitzen = [v[i] for i in range(1, len(v) - 1) if v[i][1] >= SCHLEIFE_SCHWELLE * top and v[i][1] >= v[i - 1][1] and v[i][1] >= v[i + 1][1]]
    out = []
    for t, s in sorted(spitzen, key=lambda x: -x[1]):
        if all(abs(t - o) >= SCHLEIFE_ABSTAND for o in out):
            out.append(t)
    return sorted(out)


def obj(e):
    return e.get_editor_property("notify") or e.get_editor_property("notify_state_class")


def ereignisse(seq, spur=None):
    return [(obj(e).get_class().get_name() if obj(e) else str(e.get_editor_property("notify_name")), AL.get_anim_notify_event_trigger_time(e))
            for e in (AL.get_animation_notify_events(seq) if spur is None else AL.get_animation_notify_events_for_track(seq, spur))]


def dt_rows():
    dt = unreal.load_asset(DT_PLAYER)
    return dt, list(csv.reader(io.StringIO(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))))


if PART == "pruefen":
    dt, rows = dt_rows()
    zeilen = {r[0]: r for r in rows}
    gesehen, fehler, info = set(), [], []
    for zeile, (quelle, wz, art) in ROLLEN.items():
        if zeile not in zeilen:
            fehler.append(f"Zeile {zeile} fehlt")
            continue
        m = re.search(r"AnimSequence'([^.']+)\.", zeilen[zeile][2])
        pfad = m.group(1) if m else None
        if pfad != kopie(zeile):
            fehler.append(f"{zeile}: Animation {pfad} statt eigener Kopie {kopie(zeile)}")
            continue
        if pfad in gesehen:
            fehler.append(f"{zeile}: Kopie {pfad} von zwei Zeilen benutzt")
        gesehen.add(pfad)
        seq = unreal.load_asset(pfad)
        ev = ereignisse(seq)
        tr = sorted(t for c, t in ev if "TraceDamage" in c)
        ton = sorted(t for c, t in ereignisse(seq, "AshTon"))
        info.append((zeile, round(seq.get_play_length(), 2), [round(t, 2) for t in tr]))
        if art == "hieb" and len(tr) != 1:
            fehler.append(f"{zeile}: {len(tr)} Treffer-Marken statt 1")
        if art == "schleife" and len(tr) < 1:
            fehler.append(f"{zeile}: Schleife ohne Treffer-Marke")
        if art == "ohne" and tr:
            fehler.append(f"{zeile}: Treffer-Marke in einer Zeile ohne Hieb")
        if art != "ohne" and (len(ton) != len(tr) or any(not (0.0 < t - s <= SCHWUNG_VOR + 0.02) for s, t in zip(ton, tr))):
            fehler.append(f"{zeile}: Schwung-Ton {[round(x, 2) for x in ton]} passt nicht zu Treffern {[round(x, 2) for x in tr]}")
        if art in ("hieb", "schleife") and not any("InteractionState" in c for c, _ in ev):
            fehler.append(f"{zeile}: ohne ESRPG-Zustandsmarke (Werkzeug-Nutzung)")
        if zeile.endswith(("_Loop", "_End", "_Start")) and not seq.get_editor_property("force_root_lock"):
            fehler.append(f"{zeile}: Schleife/Start/Ende ohne Root Lock")
    print(TAG, "pruefen", info)
    if fehler:
        fail("; ".join(fehler))
    print(TAG, "pruefen OK", len(ROLLEN), "Zeilen")

if PART == "kopien":
    if not eal.does_directory_exist(ZIEL):
        eal.make_directory(ZIEL)
    neu = []
    for zeile, (quelle, wz, art) in ROLLEN.items():
        if not eal.does_asset_exist(kopie(zeile)):   # nie überschreiben
            if not eal.duplicate_asset(f"{MH}/{quelle}", kopie(zeile)):
                fail(f"Kopie {kopie(zeile)} nicht angelegt")
            neu.append(kopie(zeile).split("/")[-1])
    print(TAG, "kopien neu", neu)

if PART == "zeilen":
    dt, rows = dt_rows()
    bk = "G:/Game/Tools/ash_tables/backup/DT_AshAnimations_Player_vor_werkzeug.csv"
    if not os.path.exists(bk):
        open(bk, "w", encoding="utf-8", newline="").write(unreal.DataTableFunctionLibrary.export_data_table_to_csv_string(dt))
    namen = [r[0] for r in rows]
    vorlage = next(r for r in rows if r[0] == "Attack_Common_A1")   # Kanal StateSlot wie die Faust-Zeilen
    for zeile in ROLLEN:
        ziel = kopie(zeile)
        r = [zeile] + list(vorlage[1:])
        r[1] = re.sub(r"Montage=(None|\"[^\"]*\")", "Montage=None", r[1])
        r[2] = re.sub(r"Anim=(None|\"[^\"]*\")", f"Anim=\"/Script/Engine.AnimSequence'{ziel}.{ziel.split('/')[-1]}'\"", r[2])
        r[2] = re.sub(r"BlendInTime=[0-9.]+", "BlendInTime=0.100000", r[2])
        r[2] = re.sub(r"BlendOutTime=[0-9.]+", "BlendOutTime=0.250000", r[2])
        r[2] = re.sub(r"LoopCount=[0-9]+", "LoopCount=" + ("99" if zeile.endswith("_Loop") else "1"), r[2])
        if zeile in namen:
            rows[namen.index(zeile)] = r
        else:
            rows.append(r)
    out = io.StringIO()
    csv.writer(out, lineterminator=chr(10)).writerows(rows)
    unreal.DataTableFunctionLibrary.fill_data_table_from_csv_string(dt, out.getvalue())
    eal.save_loaded_asset(dt, only_if_is_dirty=False)
    print(TAG, "zeilen", len(ROLLEN))

if PART == "marken":
    # ESRPG-Marken (Zustand/Platz gesperrt/Treffer) der Jess-Fehlschläge kopieren, Zustände anteilig strecken, Treffer auf den
    # Schwung-Moment (schnellste rechte Hand; Schleifen: je Hieb), Schwung-Ton kurz davor. Spuren AshWerkzeug + AshTon, wiederholbar.
    fertig = []
    for zeile, (_q, wz, art) in ROLLEN.items():
        n = unreal.load_asset(kopie(zeile))
        # Kopien erben die Kombo-Marken der Waffen (TraceDamage, ContinueAttack -> liefe in die Schwert-Kombo): alles leeren, neu setzen
        for spur in [str(t) for t in AL.get_animation_notify_track_names(n)]:
            AL.remove_animation_notify_events_by_track(n, spur)
        for spur in ("AshWerkzeug", "AshTon"):
            if spur not in [str(t) for t in AL.get_animation_notify_track_names(n)]:
                AL.add_animation_notify_track(n, spur)
        if art == "ohne":
            n.modify()
            eal.save_loaded_asset(n, only_if_is_dirty=False)
            fertig.append((zeile, 0))
            continue
        quelle = unreal.load_asset(f"{RET}/{MARKEN_QUELLE[wz]}")
        vorher = {obj(e).get_path_name() for e in AL.get_animation_notify_events(n) if obj(e)}
        AL.copy_anim_notifies_from_sequence(quelle, n, False)
        frisch = [e for e in AL.get_animation_notify_events(n) if obj(e) and obj(e).get_path_name() not in vorher]
        Ln, k = n.get_play_length(), n.get_play_length() / quelle.get_play_length()
        items = [(obj(e), AL.get_anim_notify_event_trigger_time(e), AL.get_anim_notify_event_duration(e), str(e.get_editor_property("notify_name")),
                  e.get_editor_property("notify_state_class") is not None) for e in frisch]
        for name in {it[3] for it in items}:
            AL.remove_animation_notify_events_by_name(n, name)
        treffer = treffer_zeiten(n, art)
        for o, t, d, nm, ist_zustand in items:
            c = o.get_class().get_name()
            if ist_zustand:
                t2 = max(0.0, min(t * k, Ln - 0.01))
                AL.add_animation_notify_state_event_object(n, t2, Ln - t2 if art == "schleife" else min(max(d * k, 0.01), Ln - t2), o, "AshWerkzeug")
            elif "TraceDamage" in c:
                # 16.10.: eigene Treffer-Marke AN_AshToolTrace (tiefer Hieb = Schlag-Kasten nach unten, sonst ESRPG TraceDealDamage)
                tr = unreal.load_asset(f"{ZIEL}/AN_AshToolTrace")
                for t2 in treffer:
                    if tr:
                        AL.add_animation_notify_event(n, "AshWerkzeug", t2, tr.generated_class())
                    else:
                        AL.add_animation_notify_event_object(n, t2, o, "AshWerkzeug")
        AL.remove_animation_notify_events_by_track(n, "AshTon")   # Jess-Klang landet beim Kopieren in dieser Spur (Spur-Index), raus
        for i, t2 in enumerate(treffer):
            no = AL.add_animation_notify_event(n, "AshTon", max(0.0, t2 - SCHWUNG_VOR), unreal.AnimNotify_PlaySound)
            no.set_editor_property("sound", unreal.load_asset(SCHWUNG.format(i % 6 + 1)))
            no.set_editor_property("volume_multiplier", SCHWUNG_LAUT)
            no.set_editor_property("pitch_multiplier", SCHWUNG_HOEHE)
        n.modify()
        eal.save_loaded_asset(n, only_if_is_dirty=False)
        fertig.append((zeile, [round(t, 2) for t in treffer]))
    print(TAG, "marken", fertig)

if PART == "trace_anlegen":
    # Handtest 16.10. (Befund Ressourcen-Chat): eigene Treffer-Marke für Werkzeug-Hiebe (Kopie von ESRPG BP_Notify_PlaySound, Graph schreibt
    # add_werkzeug.mjs werkzeug_trace); danach trace_umstellen
    z = f"{ZIEL}/AN_AshToolTrace"
    if not eal.does_asset_exist(z):
        eal.duplicate_asset("/Game/EasySurvivalRPG/Blueprints/AnimNotifyes/BP_Notify_PlaySound", z)
    print(TAG, "trace_anlegen", eal.does_asset_exist(z))

if PART == "trace_umstellen":
    # ESRPG-Treffer-Marke (BP_Notify_TraceDamage) in den Werkzeug-Animationen gegen AN_AshToolTrace tauschen, gleiche Zeit und Spur
    tr = unreal.load_asset(f"{ZIEL}/AN_AshToolTrace")
    unreal.BlueprintEditorLibrary.remove_unused_variables(tr)
    unreal.BlueprintEditorLibrary.compile_blueprint(tr)
    eal.save_loaded_asset(tr, only_if_is_dirty=False)
    out = []
    for pfad in eal.list_assets(ZIEL, recursive=False):
        n = unreal.load_asset(pfad)
        if not isinstance(n, unreal.AnimSequence):
            continue
        alt = [(AL.get_anim_notify_event_trigger_time(e), str(e.get_editor_property("track_index")) if False else None, str(e.get_editor_property("notify_name")))
               for e in AL.get_animation_notify_events(n) if e.notify and "TraceDamage" in e.notify.get_class().get_name()]
        if not alt:
            continue
        for name in {a[2] for a in alt}:
            AL.remove_animation_notify_events_by_name(n, name)
        if "AshWerkzeug" not in [str(t) for t in AL.get_animation_notify_track_names(n)]:
            AL.add_animation_notify_track(n, "AshWerkzeug")
        for t, _, _ in alt:
            AL.add_animation_notify_event(n, "AshWerkzeug", t, tr.generated_class())
        n.modify()
        eal.save_loaded_asset(n, only_if_is_dirty=False)
        out.append((n.get_name(), [round(a[0], 2) for a in alt]))
    print(TAG, "trace_umstellen", out)

if PART == "wurzel":
    out = []
    for zeile in ROLLEN:
        if not zeile.endswith(("_Loop", "_End", "_Start")):
            continue
        n = unreal.load_asset(kopie(zeile))
        L = n.get_play_length()
        a, b = AL.get_bone_pose_for_time(n, "root", 0.0, False).translation, AL.get_bone_pose_for_time(n, "root", L, False).translation
        weg = (b - a).length()
        n.set_editor_property("force_root_lock", True)   # Schleifen/Start/Ende im Stand: immer fest (Handlung am Ort)
        n.set_editor_property("enable_root_motion", False)
        n.modify()
        eal.save_loaded_asset(n, only_if_is_dirty=False)
        out.append((zeile, round(weg, 1)))
    print(TAG, "wurzel (Zeile, Wurzelweg cm vor Root Lock)", out)

# ---- Task 3: Werte von AC_AshWerkzeug. Zeilen-Index = (Art-1)*4 + Lage (Art 1 Beil, 2 Hacke, 3 Messer; Lage 0 Hoch1, 1 Hoch2, 2 Tief, 3 Geduckt)
WZ = "/Game/Ash/Systems/Combat/AC_AshWerkzeug"
HIEB_ZEILEN = ["Werkzeug_Beil_Hoch1", "Werkzeug_Beil_Hoch2", "Werkzeug_Beil_Tief", "Werkzeug_Beil_Geduckt",
               "Werkzeug_Hacke_Hoch1", "Werkzeug_Hacke_Hoch2", "Werkzeug_Hacke_Tief", "Werkzeug_Hacke_Geduckt",
               "Werkzeug_Messer_Stich", "Werkzeug_Messer_Stich", "Werkzeug_Messer_Stich", "Werkzeug_Messer_Geduckt"]
HALTEN_ZEILEN = ["Werkzeug_Beil_Halten_Start", "Werkzeug_Beil_Halten_Loop", "Werkzeug_Beil_Halten_End",
                 "Werkzeug_Hacke_Halten_Loop", "Werkzeug_Hacke_Halten_Loop", "Werkzeug_Hacke_Halten_End"]
WERKZEUG_STOSS = 0.8    # Kamera-Stoß beim Werkzeug-Treffer am Rohstoff (Faktor auf BP_AshTrefferStoss; Faustschlag 1,0; S7even 16.10. Handtest: „klein bisschen mehr“, 0,6 -> 0,8)
HACKE_HALTEZEIT = 8.0   # s Zweihand-Haltung der Spitzhacke nach dem Hieb (S7even 15.10.), Loslaufen beendet sie früher
KOMBO_FENSTER = 2.8   # s ab Hieb-Beginn: nächster gerader Hieb wechselt Hoch1 <-> Hoch2 (Hieb 1,4–1,8 s + ~1 s Pause)
STRAHL_WEITE, KNIE_HOEHE = 150.0, 55.0   # cm nach vorn; Knie-Strahl so weit unter der Kapselmitte (~35 cm über dem Boden)

if PART == "werte":
    bp = unreal.load_asset(WZ)
    cdo = unreal.get_default_object(bp.generated_class())
    dt = unreal.load_asset(DT_PLAYER)
    cdo.set_editor_property("Zeilen", [unreal.DataTableRowHandle(data_table=dt, row_name=z) for z in HIEB_ZEILEN])
    ch = unreal.get_default_object(unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class())
    cdo.set_editor_property("HiebAusdauer", abs(float(ch.get_editor_property("ToolInteractionEnergyConsumption"))))   # wie heute (ESRPG)
    for k, v in (("KomboFenster", KOMBO_FENSTER), ("StrahlWeite", STRAHL_WEITE), ("KnieHoehe", KNIE_HOEHE)):
        cdo.set_editor_property(k, v)
    # Task 4: Halten-Schleife (Index (Art-1)*3 + 0 Start, 1 Loop, 2 Ende; Hacke ohne Start -> Loop) und Hacken-Haltung
    cdo.set_editor_property("HaltenZeilen", [unreal.DataTableRowHandle(data_table=dt, row_name=z) for z in HALTEN_ZEILEN])
    cdo.set_editor_property("StartDauer", unreal.load_asset(kopie("Werkzeug_Beil_Halten_Start")).get_play_length() - 0.1)
    cdo.set_editor_property("LoopDauer", [unreal.load_asset(kopie(z)).get_play_length() for z in ("Werkzeug_Beil_Halten_Loop", "Werkzeug_Hacke_Halten_Loop")])
    cdo.set_editor_property("HackeHaltezeit", HACKE_HALTEZEIT)
    cdo.set_editor_property("HaltungAnim", unreal.load_asset(f"{MH}/AS_2H_Idle_Seq_MH"))
    cdo.set_editor_property("WerkzeugStoss", WERKZEUG_STOSS)   # Task 5: Kamera-Stoß je Treffer an Baum/Stein (Faust leicht = 1,0)
    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    bp.modify()
    # Treffer-Animationen (ESRPG CheckToolHitAnimation, ein Ereignis – nicht vorschaltbar): Beil 0, Hacke 1, Stein/Messer 4 raus, sonst
    # springt der Paket-Hieb nach dem Treffer in die Jess-Treffer-Animation (Task 0). Scharfer Stein verliert damit seine Jess-Folge-
    # Animation bis zu seiner eigenen Runde.
    chbp = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter")
    th = {k: v for k, v in dict(ch.get_editor_property("ToolHitAnims")).items() if int(getattr(k, "value", k)) not in (0, 1, 4)}
    ch.set_editor_property("ToolHitAnims", th)
    chbp.modify()
    print(TAG, "ToolHitAnims", {str(k): str(v.get_editor_property("row_name")) for k, v in dict(ch.get_editor_property("ToolHitAnims")).items()},
          "Figur gespeichert", eal.save_loaded_asset(chbp, only_if_is_dirty=False))
    print(TAG, "werte gespeichert", eal.save_loaded_asset(bp, only_if_is_dirty=False), [str(h.get_editor_property("row_name")) for h in cdo.get_editor_property("Zeilen")][:3],
          cdo.get_editor_property("HiebAusdauer"))

if PART == "speichern":
    # nach jedem add_werkzeug.mjs-Lauf (DSL kompiliert nur): Bauteil, Figur, Kadaver kompilieren und speichern (Gesamtprüfung 16.10. Befund 1)
    out = []
    for pfad in (WZ, "/Game/Ash/Characters/Player/BP_AshPlayerCharacter", "/Game/Ash/Items/BP_AshCarcass"):
        bp = unreal.load_asset(pfad)
        unreal.BlueprintEditorLibrary.compile_blueprint(bp)
        st = str(bp.get_editor_property("status"))
        if "ERROR" in st.upper():
            fail(f"{pfad}: {st}")
        out.append((pfad.split("/")[-1], eal.save_loaded_asset(bp, only_if_is_dirty=False)))
    print(TAG, "speichern", out)
