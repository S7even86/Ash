"""Play-Prüfung Kleidung (Plan docs/superpowers/plans/2026-10-25-kleidung.md, Aufgabe 3/4/6). Muster Tools/check_bogen.py.
Teile:
  anlegen  – Lederwams geben und anlegen -> AshCloth_Body trägt SK_Leather_Chest, Körper-Maske AshMask_Body gesetzt; ablegen -> leer, Maske weiß.
             Prüft damit auch die Enum-Zuordnung der ESRPG-Plätze (Body = NewEnumerator1).
  alle     – alle acht Zeilen aus ash_kleidung.csv nacheinander anlegen (Körper/Beine/Füße), je Zeile Modell und Maske prüfen; Hose -> Bruche unsichtbar,
             Hose ab -> Bruche-Maske (Knee) statt Weiß auf AshMask_Legs.
  fremd    – ESRPG Equipment_TShirt anlegen -> AshCloth_Body bleibt leer, Maske weiß, keine Ausnahme.
  ich_sicht – Ich-Sicht an, Kleidung sichtbar (kein AshHideInFirstPerson, is_visible).
  koop_beitritt – 2 Spieler (ListenServer nur für den Lauf): Host legt Lederwams an -> die Host-Figur in der Gast-Welt trägt SK_Leather_Chest;
             Gast legt Lederhose an -> die Gast-Figur in der Host-Welt trägt SK_Leather_Pants (AC_AshKleidung liest die replizierte Ausrüstung).
  respawn  – Host angezogen (Lederwams), Tod (ChangeHealth), Wiederbeleben (RespawnPlayerCharacter_Server) -> neue Figur trägt das Wams wieder.
Aufruf: ue_remote.py "G:/Game/Tools/check_kleidung.py <Teil>" --project Ash --timeout 180   (Editor offen, kein Play; startet Play selbst)
Letzte Zeile: ASH-KLEIDUNGCHECK PASSED <Teil> | FAILED <Teil> (n Fehler)"""
import csv
import re
import sys

import unreal

TAG = "ASH-KLEIDUNGCHECK"
PART = sys.argv[1] if len(sys.argv) > 1 else "anlegen"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play läuft – erst beenden")
st = {"t": 0.0, "i": 0, "errs": []}
WEISS = "T_AshClothMask_White"
BRUCHE_MASKE = "T_AshClothMask_Knee"   # ohne Hose liegt die Maske der Bruche (apply_kleidung.py FEST BrucheMaske) auf AshMask_Legs
ZEILEN = list(csv.DictReader(open("G:/Game/Tools/ash_tables/ash_kleidung.csv", encoding="utf-8")))
SLOT_ENUM = {"Body": 1, "Legs": 2, "Feet": 4}   # E_EquipmentSlot NewEnumerator1/2/4 (Head 0, Body 1, Pants 2, Hands 3, Feet 4, Backpack 11)


def err(t):
    st["errs"].append(t)
    print(f"{TAG} FEHLER {t}")


def world():
    return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)[0]


def pawn():
    return unreal.GameplayStatics.get_player_controller(world(), 0).get_controlled_pawn()


def pcm():
    pc = pawn().get_controller()
    return pc, [c for c in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in c.get_class().get_name()][0]


def slots(c, n):
    out = []
    for k in range(n):
        try:
            t = c.call_method("GetItem", (k,)).export_text()
        except Exception:
            break
        row = re.search(r'RowName="([^"]*)"', t)
        out.append(row.group(1) if row and row.group(1) != "None" else "")
    return out


def behaelter():
    pc, man = pcm()
    return pc.call_method("GetInventoryContainer_BPI"), man.get_editor_property("PlayerEquipment")


def teil(name):
    return next((c for c in pawn().get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == name), None)


def maske(param):
    mid = pawn().get_editor_property("mesh").get_material(0)
    try:
        t = mid.get_texture_parameter_value(param)
        return t.get_name() if t else None
    except Exception as e:
        return f"?{e}"


def geben(item, n=1):
    def fn():
        next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", (item, n))
    return fn


def anlegen(item):
    def fn():
        geben(item)()
        inv, eq = behaelter()
        ir = slots(inv, 40)
        if item not in ir:
            err(f"{item} nicht im Inventar ({[r for r in ir if r]})")
            return
        ok = eq.call_method("TryAddItemFromContainer", (inv, ir.index(item), True))
        print(f"{TAG} anlegen {item}: {ok}; Ausrüstung {[r for r in slots(eq, 8) if r]}")
    return fn


def ablegen(item):
    def fn():
        inv, eq = behaelter()
        er = slots(eq, 8)
        if item not in er:
            err(f"{item} nicht in der Ausrüstung ({[r for r in er if r]})")
            return
        ok = inv.call_method("TryAddItemFromContainer", (eq, er.index(item), True))
        print(f"{TAG} ablegen {item}: {ok}")
    return fn


def erwartet(bauteil, mesh_name, param, maske_name, label):
    def fn():
        c = teil(bauteil)
        if not c:
            err(f"{label}: Bauteil {bauteil} fehlt")
            return
        m = c.get_skeletal_mesh_asset()
        ist = m.get_name() if m else None
        mk = maske(param)
        print(f"{TAG} {label}: {bauteil} = {ist}, {param} = {mk}")
        if ist != mesh_name:
            err(f"{label}: {bauteil} trägt {ist}, erwartet {mesh_name}")
        if maske_name is not None and mk != maske_name:
            err(f"{label}: {param} = {mk}, erwartet {maske_name}")
    return fn


def bruche_unsichtbar(soll):
    def fn():
        o = teil("MH_Outfit")
        m = o.get_material(0) if o else None
        ist = (m.get_name() == "M_AshUnsichtbar") if m else None
        print(f"{TAG} Bruche unsichtbar: {ist}")
        if ist != soll:
            err(f"Bruche unsichtbar = {ist}, erwartet {soll}")
    return fn


def zeile(row):
    return next(r for r in ZEILEN if r["row"] == row)


def name_of(path):
    return path.rsplit("/", 1)[1] if path else None


if PART == "anlegen":
    z = zeile("Ash_Cloth_Leather_Body")
    STEPS = [(6.0, erwartet("AshCloth_Body", None, "AshMask_Body", None, "Start")),
             (6.5, anlegen("Ash_Cloth_Leather_Body")),
             (8.0, erwartet("AshCloth_Body", name_of(z["mesh"]), "AshMask_Body", name_of(z["mask"]) or WEISS, "angelegt")),
             (8.2, ablegen("Ash_Cloth_Leather_Body")),
             (9.7, erwartet("AshCloth_Body", None, "AshMask_Body", WEISS, "abgelegt")),
             (10.0, None)]

elif PART == "alle":
    STEPS = [(6.0, bruche_unsichtbar(False))]
    t = 6.5
    teile = {"Body": "AshCloth_Body", "Legs": "AshCloth_Legs", "Feet": "AshCloth_Feet"}
    for z in ZEILEN:
        b, p = teile[z["slot"]], f"AshMask_{z['slot']}"
        STEPS += [(t, anlegen(z["row"])), (t + 1.5, erwartet(b, name_of(z["mesh"]), p, name_of(z["mask"]) or WEISS, z["row"]))]
        if z["slot"] == "Legs":
            STEPS.append((t + 1.6, bruche_unsichtbar(True)))
        STEPS += [(t + 1.8, ablegen(z["row"])), (t + 3.3, erwartet(b, None, p, BRUCHE_MASKE if z["slot"] == "Legs" else WEISS, z["row"] + " ab"))]
        t += 3.6
    STEPS += [(t, bruche_unsichtbar(False)), (t + 0.3, None)]

elif PART == "fremd":
    STEPS = [(6.0, anlegen("Equipment_TShirt")),
             (7.5, erwartet("AshCloth_Body", None, "AshMask_Body", WEISS, "fremd")),
             (7.7, ablegen("Equipment_TShirt")),
             (8.5, None)]

elif PART == "ich_sicht":
    def fp(an):
        def fn():
            cm = next(c for c in pawn().get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshCameraMode")
            cm.call_method("SetFirstPerson", (an, False))   # wie Tools/check_first_person.py set_fp
        return fn

    def sichtbar():
        for n in ("AshCloth_Body", "AshCloth_Legs", "AshCloth_Feet"):
            c = teil(n)
            if not c:
                err(f"{n} fehlt")
                continue
            tags = [str(t) for t in c.get_editor_property("component_tags")]
            print(f"{TAG} {n}: sichtbar {c.is_visible()}, Marken {tags}")
            if "AshHideInFirstPerson" in tags or not c.is_visible():
                err(f"{n} in der Ich-Sicht ausgeblendet")
    STEPS = [(6.0, anlegen("Ash_Cloth_Leather_Body")), (6.2, anlegen("Ash_Cloth_Leather_Legs")), (6.4, anlegen("Ash_Cloth_Leather_Feet")),
             (8.0, fp(True)), (9.0, sichtbar), (9.5, fp(False)), (10.0, None)]
elif PART in ("koop_beitritt", "respawn"):
    import json
    LEDER_B, LEDER_L = zeile("Ash_Cloth_Leather_Body"), zeile("Ash_Cloth_Leather_Legs")

    def welten():
        return sorted(unreal.EditorLevelLibrary.get_pie_worlds(False), key=lambda w: unreal.GameplayStatics.get_game_mode(w) is None)

    def figuren(w):
        cls = unreal.load_asset("/Game/Ash/Characters/Player/BP_AshPlayerCharacter").generated_class()
        return list(unreal.GameplayStatics.get_all_actors_of_class(w, cls))

    def eigene(w):
        return unreal.GameplayStatics.get_player_controller(w, 0).get_controlled_pawn()

    def fremde(w):
        e = eigene(w)
        return next((f for f in figuren(w) if f != e), None)

    def teil_von(figur, name):
        return next((c for c in figur.get_components_by_class(unreal.SkeletalMeshComponent) if c.get_name() == name), None)

    def pruefe(figur, bauteil, mesh_name, label):
        c = teil_von(figur, bauteil) if figur else None
        m = c.get_skeletal_mesh_asset() if c else None
        ist = m.get_name() if m else None
        print(f"{TAG} {label}: {bauteil} = {ist}")
        if figur is None:
            err(f"{label}: Figur nicht gefunden")
        elif ist != mesh_name:
            err(f"{label}: {bauteil} trägt {ist}, erwartet {mesh_name}")

    def gast_pc():
        host = unreal.GameplayStatics.get_player_controller(welten()[0], 0)
        return [x for x in unreal.GameplayStatics.get_all_actors_of_class(welten()[0], unreal.PlayerController) if x != host][0]

    def gast_anlegen(item):
        def fn():
            pc = gast_pc(); gp = pc.get_controlled_pawn()
            next(c for c in gp.get_components_by_class(unreal.ActorComponent) if c.get_name() == "AshWater").call_method("DebugGiveItem", (item, 1))
            man = [x for x in pc.get_components_by_class(unreal.ActorComponent) if "PlayerManager" in x.get_class().get_name()][0]
            inv, eq = pc.call_method("GetInventoryContainer_BPI"), man.get_editor_property("PlayerEquipment")
            ir = slots(inv, 40)
            if item not in ir:
                err(f"Gast: {item} nicht im Inventar ({[r for r in ir if r]})"); return
            print(f"{TAG} Gast legt an {item}: {eq.call_method('TryAddItemFromContainer', (inv, ir.index(item), True))}")
        return fn

    def koop_pruefen():
        srv, cli = welten()[0], welten()[1]
        pruefe(eigene(srv), "AshCloth_Body", name_of(LEDER_B["mesh"]), "Host in Host-Welt")
        pruefe(fremde(cli), "AshCloth_Body", name_of(LEDER_B["mesh"]), "Host in Gast-Welt")
        pruefe(eigene(cli), "AshCloth_Legs", name_of(LEDER_L["mesh"]), "Gast in Gast-Welt")
        pruefe(fremde(srv), "AshCloth_Legs", name_of(LEDER_L["mesh"]), "Gast in Host-Welt")

    def tod():
        st["alt"] = pawn()
        pawn().call_method("ChangeHealth", (-100000.0, False, None))
        print(f"{TAG} Tod ausgelöst")

    def wiederbeleben():
        pc, man = pcm()
        man.call_method("RespawnPlayerCharacter_Server")
        print(f"{TAG} Wiederbeleben ausgelöst")

    def nach_respawn():
        p = pawn()
        print(f"{TAG} neue Figur: {p is not None and p != st.get('alt')}")
        if p is None or p == st.get("alt"):
            err("keine neue Figur nach dem Wiederbeleben")
        pruefe(p, "AshCloth_Body", name_of(LEDER_B["mesh"]), "nach Wiederbeleben")
        mk = maske("AshMask_Body")
        if mk != (name_of(LEDER_B["mask"]) or WEISS):
            err(f"nach Wiederbeleben: AshMask_Body = {mk}, erwartet {name_of(LEDER_B['mask']) or WEISS}")

    if PART == "koop_beitritt":
        STEPS = [(8.0, anlegen("Ash_Cloth_Leather_Body")), (8.5, gast_anlegen("Ash_Cloth_Leather_Legs")), (11.5, koop_pruefen), (12.0, None)]
    else:
        STEPS = [(6.0, anlegen("Ash_Cloth_Leather_Body")), (7.5, erwartet("AshCloth_Body", name_of(LEDER_B["mesh"]), "AshMask_Body", name_of(LEDER_B["mask"]) or WEISS, "vor dem Tod")),
                 (8.0, tod), (10.0, wiederbeleben), (15.5, nach_respawn), (16.0, None)]   # 5,5 s nach dem Wiederbeleben: mit 3 s war die Kleidung einmal noch nicht gesetzt (27.10.)

    # Spielerzahl nur für den Lauf (Muster check_bogen.py), Grafik leicht (Grafikspeicher, Bluescreen 0x18)
    cfg = unreal.get_default_object(unreal.ConfigSettingsToolset)
    SEC = ("Editor", "LevelEditor", "PlayIn")
    st["before"] = json.loads(cfg.call_method("GetSectionPropertyValues", (*SEC, ["PlayNumberOfClients", "PlayNetMode"])))
    cfg.call_method("SetSectionProperties", (*SEC, json.dumps({"PlayNumberOfClients": 2, "PlayNetMode": "PIE_ListenServer"} if PART == "koop_beitritt" else {"PlayNumberOfClients": 1})))
    LEICHT = {"r.ScreenPercentage": 50, "r.Shadow.Virtual.Enable": 0, "r.DynamicGlobalIlluminationMethod": 0, "r.ReflectionMethod": 0}
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    st["cvars"] = {n: unreal.SystemLibrary.get_console_variable_float_value(n) for n in LEICHT}
    for n, v in LEICHT.items():
        unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), f"{n} {v}")
else:
    raise RuntimeError(f"{TAG}: unbekannter Teil {PART} – nichts verändert, kein Play")


def tick(dt):
    if not les.is_in_play_in_editor() and st["i"] == 0:
        return
    st["t"] += dt
    if st["i"] >= len(STEPS):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
            if "before" in st:   # Spielerzahl und Grafik zurück
                cfg.call_method("SetSectionProperties", (*SEC, json.dumps(st.pop("before"))))
                for n, v in st.pop("cvars").items():
                    unreal.SystemLibrary.execute_console_command(ues.get_editor_world(), f"{n} {v:g}")
            print(f"{TAG} {'PASSED' if not st['errs'] else 'FAILED'} {PART} ({len(st['errs'])} Fehler)")
        return
    tt, fn = STEPS[st["i"]]
    if st["t"] < tt:
        return
    st["i"] += 1
    try:
        fn() if fn else les.editor_request_end_play()
    except Exception as e:
        err(f"Ausnahme: {e}")


les.editor_request_begin_play()
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet {PART}")
