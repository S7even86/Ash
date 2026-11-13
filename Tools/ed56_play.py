# ED56 Play-Pruefung: Kopf-Slot (SAV_AshKopf) - Schreiben, Lesen, Nachschreiben, Loeschen. Laeuft ueber Tools/ed56_play.sh (sichert Spielstaende).
# Aktuelle Karte bleibt, es wird nichts geladen oder gespeichert. Testspielstaende heissen ED56*, echte Charakter-Datei kommt als Kopie aus H:/ASH/Saved/qa/hm/ed56_vorlage.
import json, os, re, shutil
import unreal

TAG = "ED56-PLAY"
SD = "H:/ASH/Saved/SaveGames"
VORLAGE = "H:/ASH/Saved/qa/hm/ed56_vorlage"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft schon")
BFL = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/Save/BFL_AshSicher").generated_class())
SAVS = unreal.load_asset("/Game/Ash/Core/Save/SAV_ServerData").generated_class()
SAVC = unreal.load_asset("/Game/Ash/Core/Save/SAV_AshCharacter").generated_class()
SAVK = unreal.load_asset("/Game/Ash/Core/Save/SAV_AshKopf").generated_class()
SAVZ = unreal.load_asset("/Game/Ash/Core/Save/SAV_Customization").generated_class()
st = {"t": 0.0, "i": 0, "ts": 0.0, "fehler": [], "o": {}}
KOPFF = ("KVersion", "KArt", "KTag", "KUhr", "KSpielzeit", "KHerkunft", "KStufe", "KWerDarf", "KZuletzt", "KSicherungen", "KLevel", "KSkillS", "KSkillA", "KSkillP", "KGetragen", "KWelt")


def welt():
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)]
    return ws[-1] if ws else None


def ok(name, bed, info=""):
    print(f"{TAG} {'OK  ' if bed else 'FAIL'} {name} {info}")
    if not bed:
        st["fehler"].append(name)


def p(slot, ext=""):
    return f"{SD}/{slot}{ext}.sav"


def bfl(fn, w, *args):
    """BFL-Aufruf; mit versteckter Welt-Kontext-Angabe (Editor-Sitzung mit frisch kompilierter Bibliothek) oder ohne (frisch geladen): beide Formen probieren."""
    for a in (args + (w,), (w,) + args, args):
        try:
            return BFL.call_method(fn, a)
        except TypeError as e:
            letzter = e
    raise letzter


def rueck(r):
    return r[0] if isinstance(r, tuple) else r


def kopf_felder(o):
    return {f: (list(o.get_editor_property(f)) if f == "KSicherungen" else o.get_editor_property(f)) for f in KOPFF}


def s_welt_schreiben(w):
    q = [f for f in os.listdir(VORLAGE) if f.startswith("SAVE_93E10061")][0]
    shutil.copy(f"{VORLAGE}/{q}", p("ED56Q"))
    o = unreal.GameplayStatics.load_game_from_slot("ED56Q", 0)
    print(f"{TAG} Welt-Vorlage {q} geladen: {o} existiert={os.path.exists(p('ED56Q'))} groesse={os.path.getsize(p('ED56Q'))}")
    os.remove(p("ED56Q"))
    st["o"]["welt"] = o
    r = bfl("SicherSpeichern", w, w, o, "ED56W")
    ok("1 Welt: SicherSpeichern liefert true, Slot, _neu und _kopf liegen da", rueck(r) and all(os.path.exists(p("ED56W", e)) for e in ("", "_neu", "_kopf")),
       f"ret={r} " + str({e: os.path.getsize(p('ED56W', e)) if os.path.exists(p('ED56W', e)) else '-' for e in ('', '_neu', '_kopf')}))
    k = unreal.GameplayStatics.load_game_from_slot("ED56W_kopf", 0)
    ok("1 Welt: Kopf ist SAV_AshKopf", k is not None and "AshKopf" in k.get_class().get_name(), str(k.get_class().get_name() if k else None))
    if k:
        fe = kopf_felder(k)
        print(f"{TAG} Kopf-Felder Welt: {fe}")
        soll = {"KArt": 1, "KVersion": 1, "KTag": o.get_editor_property("AshTag"), "KUhr": o.get_editor_property("AshUhrzeit"), "KSpielzeit": o.get_editor_property("AshSpielzeit"), "KHerkunft": o.get_editor_property("AshHerkunft"),
                "KStufe": o.get_editor_property("AshReiseStufe"), "KWerDarf": o.get_editor_property("AshWerDarf"), "KZuletzt": o.get_editor_property("AshZuletzt")}
        ok("1 Welt: Kopf-Felder = Stand", all(fe[a_] == b_ for a_, b_ in soll.items()), str(soll))


def s_sich(w):
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    wd = unreal.new_object(unreal.load_asset("/Game/Ash/UI/Menus/WBP_AshBackups").generated_class(), pc)
    import time as _t
    n = int(_t.time())
    wd.call_method("HmTestSich", args=("ED56W", "B1", str(n - 3600), "", 5))
    wd.call_method("HmTestSich", args=("ED56W", "N1", str(n - 3 * 86400), "Before the ruin", 3))
    voll = unreal.GameplayStatics.load_game_from_slot("ED56W", 0)
    sich = dict(voll.get_editor_property("AshSicherungen"))
    print(f"{TAG} voller Stand nach HmTestSich: Sicherungen={sich}")
    ok("2a Sicherungen im vollen Stand angelegt (reiner SaveGameToSlot, Kopf bleibt veraltet)", len(sich) == 2, str(sich))
    st["o"]["welt"] = voll


def s_char_schreiben(w):
    # Spielerdaten mit Ausruestung und Fertigkeits-Stufen (wie hm_play "rucksack"), Datei ueber die Test-Hilfsfunktion des AC, dann echtes SicherSpeichern
    ps = unreal.get_default_object(SAVC).get_editor_property("PlayerData")
    arm = ps.get_editor_property("Armor")
    arm.set_editor_property("Chest Armor", "Ash_Cloth_Linen_Body")
    arm.set_editor_property("Legs Armor", "Ash_Cloth_Linen_Legs")
    ps.set_editor_property("Armor", arm)
    for nm, lv in (("Survivor Skill Data", 3), ("Agility Skill Data", 2), ("Power Skill Data", 4)):
        sd = ps.get_editor_property(nm)
        sd.set_editor_property("Level", lv)
        ps.set_editor_property(nm, sd)
    ps.set_editor_property("Level", 7)
    ac = unreal.get_default_object(unreal.load_class(None, "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"))
    ac.call_method("TestDateiSchreiben", ("ED56C", "ED56C", "Pruefa", ps))
    o = unreal.GameplayStatics.load_game_from_slot("ED56C", 0)
    for e in ("_neu", "_kopf"):
        if os.path.exists(p("ED56C", e)):
            os.remove(p("ED56C", e))
    st["o"]["char"] = o
    pd_ = o.get_editor_property("PlayerData").export_text()
    r = bfl("SicherSpeichern", w, w, o, "ED56C")
    ok("2 Charakter: SicherSpeichern liefert true, Slot, _neu und _kopf liegen da", rueck(r) and all(os.path.exists(p("ED56C", e)) for e in ("", "_neu", "_kopf")), f"ret={r}")
    k = unreal.GameplayStatics.load_game_from_slot("ED56C_kopf", 0)
    fe = kopf_felder(k)
    print(f"{TAG} Kopf-Felder Charakter: {fe}")
    lvl = int(re.search(r"Level_16_[0-9A-F]+=(\d+)", pd_).group(1))
    sk = [int(x) for x in re.findall(r"(?:Survivor|Agility|Power)SkillData_\d+_[0-9A-F]+=\(.*?Level_8_[0-9A-F]+=(\d+)", pd_)]
    print(f"{TAG} erwartet Level={lvl} Skills={sk} Spielzeit={o.get_editor_property('Spielzeit')} Welt={o.get_editor_property('LetzteWelt')!r}")
    ok("2 Charakter: Level, Fertigkeiten, Spielzeit, Welt stimmen", fe["KArt"] == 2 and fe["KLevel"] == lvl == 7 and [fe["KSkillS"], fe["KSkillA"], fe["KSkillP"]] == sk == [3, 2, 4] and abs(fe["KSpielzeit"] - o.get_editor_property("Spielzeit")) < 1e-3 and fe["KWelt"] == o.get_editor_property("LetzteWelt"), "")
    print(f"{TAG} Getragen im Kopf: {fe['KGetragen']}")
    ok("2 Charakter: Getragen = Kopf|Brust|Beine|Fuesse|Rucksack|Weste|Maske|Schild", fe["KGetragen"].split("|")[1:3] == ["Ash_Cloth_Linen_Body", "Ash_Cloth_Linen_Legs"] and len(fe["KGetragen"].split("|")) == 8, fe["KGetragen"])


def s_lesen(w):
    for slot in ("ED56W", "ED56C"):
        k = rueck(bfl("KopfLesen", w, w, slot))
        ok(f"3 KopfLesen {slot}: Kopf aus Datei (kein Nachschreiben)", k is not None and k.get_editor_property("KArt") in (1, 2), "")
    z = rueck(bfl("KopfStand", w, w, "ED56W"))
    ok("3 KopfStand Welt: leichter SAV_ServerData", z is not None and z.get_class().get_name().startswith("SAV_ServerData"), str(z.get_class().get_name() if z else None))
    if z is not None:
        v = st["o"]["welt"]
        gl = all(z.get_editor_property(f) == v.get_editor_property(f) for f in ("AshTag", "AshUhrzeit", "AshSpielzeit", "AshHerkunft", "AshReiseStufe", "AshWerDarf", "AshZuletzt"))
        ok("3 KopfStand: Anzeige-Felder wie im vollen Stand", gl, "")
        ok("3 KopfStand: Sicherungen wie im vollen Stand", dict(z.get_editor_property("AshSicherungen")) == dict(v.get_editor_property("AshSicherungen")), str(dict(z.get_editor_property("AshSicherungen"))))
        ok("3 KopfStand: kein Spieler-Inhalt (Players Save leer)", len(z.get_editor_property("Players Save")) == 0, "")


def s_kopf_weg(w):
    for slot in ("ED56W", "ED56C"):
        os.remove(p(slot, "_kopf"))
    z = rueck(bfl("KopfStand", w, w, "ED56W"))
    ok("4 Kopf geloescht: KopfStand zeigt die Welt trotzdem, mit den Sicherungen des vollen Standes", z is not None and z.get_class().get_name().startswith("SAV_ServerData") and z.get_editor_property("AshTag") == st["o"]["welt"].get_editor_property("AshTag") and dict(z.get_editor_property("AshSicherungen")) == dict(st["o"]["welt"].get_editor_property("AshSicherungen")), str(dict(z.get_editor_property("AshSicherungen"))))
    ok("4 Kopf der Welt wurde nachgeschrieben", os.path.exists(p("ED56W", "_kopf")), "")
    k = rueck(bfl("KopfLesen", w, w, "ED56C"))
    ok("4 Kopf geloescht: KopfLesen Charakter liefert Kopf", k is not None and k.get_editor_property("KArt") == 2, "")
    ok("4 Kopf des Charakters wurde nachgeschrieben", os.path.exists(p("ED56C", "_kopf")), "")


def s_unlesbar(w):
    open(p("ED56W", "_kopf"), "wb").close()
    z = rueck(bfl("KopfStand", w, w, "ED56W"))
    ok("5 Kopf unlesbar (0 Byte): Welt trotzdem sichtbar, Kopf neu", z is not None and z.get_editor_property("AshTag") == st["o"]["welt"].get_editor_property("AshTag") and os.path.getsize(p("ED56W", "_kopf")) > 0, f"groesse={os.path.getsize(p('ED56W', '_kopf'))}")
    daten = open(p("ED56C", "_kopf"), "rb").read()
    with open(p("ED56C", "_kopf"), "wb") as f:
        f.write(daten[:len(daten) // 2])   # abgeschnitten, wie nach einem Abbruch beim Schreiben (Muell ohne gueltigen Kopfsatz stuerzt die Engine ab, siehe Bericht)
    k = rueck(bfl("KopfLesen", w, w, "ED56C"))
    ok("5 Kopf abgeschnitten (halbe Datei): Charakter trotzdem sichtbar, Kopf neu", k is not None and k.get_editor_property("KArt") == 2 and os.path.getsize(p("ED56C", "_kopf")) >= len(daten) - 8, f"alt={len(daten)} neu={os.path.getsize(p('ED56C', '_kopf'))}")


def s_ohne_voll(w):
    os.remove(p("ED56W", "_kopf")); os.remove(p("ED56W")); os.remove(p("ED56W", "_neu"))
    z = rueck(bfl("KopfStand", w, w, "ED56W"))
    ok("6 weder Stand noch Kopf: kein SAV_ServerData (Liste zeigt nichts, kein Absturz)", z is None or not z.get_class().get_name().startswith("SAV_ServerData"), str(z.get_class().get_name() if z else None))
    ok("6 kein Kopf aus dem Nichts", not os.path.exists(p("ED56W", "_kopf")), "")


def s_sonst(w):
    o = unreal.GameplayStatics.create_save_game_object(SAVZ)
    bfl("SicherSpeichern", w, w, o, "ED56K")
    ok("7 anderes SaveGame (Customization): Slot da, kein Kopf", os.path.exists(p("ED56K")) and not os.path.exists(p("ED56K", "_kopf")), "")
    bfl("SicherSpeichern", w, w, st["o"]["welt"], "ED56X_DELETED")
    ok("7 Slot *_DELETED: Slot da, kein Kopf", os.path.exists(p("ED56X_DELETED")) and not os.path.exists(p("ED56X_DELETED", "_kopf")), "")
    bfl("SicherLoeschen", w, "ED56K"); bfl("SicherLoeschen", w, "ED56X_DELETED")
    gi = unreal.GameplayStatics.get_game_instance(w)
    lok = gi.call_method("BPI_GameInstance_GetLocalSaveObject")
    saves = [str(k) for k in dict(lok.get_editor_property("Saves")).keys()] if lok else []
    ok("8 Weltregistrierung enthaelt nie _kopf oder _neu", not [k for k in saves if k.endswith("_kopf") or k.endswith("_neu")], str(saves))


def s_loeschen(w):
    bfl("SicherSpeichern", w, w, st["o"]["welt"], "ED56W")
    ok("9 vor Loeschen: Welt, _neu, _kopf da", all(os.path.exists(p("ED56W", e)) for e in ("", "_neu", "_kopf")), "")
    for slot in ("ED56W_B1", "ED56W_N1", "ED56W", "ED56C"):   # B1/N1: Sicherungs-Staende, die HmTestSich angelegt hat
        bfl("SicherLoeschen", w, slot)
    ok("9 SicherLoeschen entfernt Slot, _neu und _kopf (Welt und Charakter)", not [f for f in os.listdir(SD) if f.startswith("ED56")], str([f for f in os.listdir(SD) if f.startswith("ED56")]))


SCHRITTE = [(s_welt_schreiben, 0.5), (s_char_schreiben, 0.5), (s_lesen, 0.5), (s_sich, 0.5), (s_kopf_weg, 0.5), (s_unlesbar, 0.5), (s_ohne_voll, 0.5), (s_sonst, 0.5), (s_loeschen, 0.5)]


def innen(dt):
    st["t"] += dt
    if st.get("fertig"):
        if not les.is_in_play_in_editor():
            unreal.unregister_slate_post_tick_callback(h)
        return
    w = welt()
    if w is None:
        if st["t"] > 60:
            raise RuntimeError("keine Play-Welt nach 60 s")
        return
    if st["i"] >= len(SCHRITTE):
        print(f"{TAG} " + ("PASSED" if not st["fehler"] else "FAILED: " + " | ".join(st["fehler"])))
        st["fertig"] = True
        les.editor_request_end_play()
        return
    fn, wait = SCHRITTE[st["i"]]
    if st["t"] - st["ts"] < max(wait, 3.0 if st["i"] == 0 else wait):
        return
    st["i"] += 1
    st["ts"] = st["t"]
    print(f"{TAG} Schritt {fn.__name__}")
    fn(w)


def tick(dt):
    try:
        innen(dt)
    except Exception as e:  # noqa: BLE001
        print(f"{TAG} FAILED: Fehler im Pruef-Tick: {e.__class__.__name__}: {e}")
        unreal.unregister_slate_post_tick_callback(h)
        if les.is_in_play_in_editor():
            les.editor_request_end_play()


r = unreal.ToolsetRegistry.execute_tool("EditorToolset.EditorAppToolset", "StartPIE", json.dumps({"options": {"playMode": "PlayMode_InEditorFloating", "warmupSeconds": 2}}))
print(f"{TAG} StartPIE: {str(r.error) or 'ok'}")
h = unreal.register_slate_post_tick_callback(tick)
print(f"{TAG} gestartet")
