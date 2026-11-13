# ED55 Play-Pruefung: atomares Speichern (SicherSpeichern/Laden/Loeschen, Rueckfall), Speicher-Sperre (Warteschleife), Code-Welt-Eigenschaften.
# Laeuft ueber Tools/ed55_play.sh (sichert Spielstaende). Aktuelle Karte bleibt, es wird nichts geladen oder gespeichert.
import json, os, hashlib, time
import unreal

TAG = "ED55-PLAY"
SD = "H:/ASH/Saved/SaveGames"
les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
if les.is_in_play_in_editor():
    raise RuntimeError(f"{TAG}: Play laeuft schon")
BFL = unreal.get_default_object(unreal.load_asset("/Game/Ash/Core/Save/BFL_AshSicher").generated_class())
SAVS = unreal.load_asset("/Game/Ash/Core/Save/SAV_ServerData").generated_class()
SAVC = unreal.load_asset("/Game/Ash/Core/Save/SAV_AshCharacter").generated_class()
LC = unreal.load_asset("/Game/Ash/Core/BP_LobbyController").generated_class()
st = {"t": 0.0, "i": 0, "ts": 0.0, "fehler": [], "o": {}}


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest() if os.path.exists(p) else "fehlt"


def welt():
    ws = [x for x in unreal.EditorLevelLibrary.get_pie_worlds(False)]
    return ws[-1] if ws else None


def ok(name, bed, info=""):
    print(f"{TAG} {'OK  ' if bed else 'FAIL'} {name} {info}")
    if not bed:
        st["fehler"].append(name)


def s_speichern(w):
    for slot, cls, feld, wert in (("ED55W", SAVS, None, None), ("ED55C", SAVC, None, None)):
        o = unreal.GameplayStatics.create_save_game_object(cls)
        if feld:
            o.set_editor_property(feld, wert)
        print(f"{TAG} Objekt {o} Klasse {cls} Welt {w}")
        r = BFL.call_method("SicherSpeichern", (w, w, o, slot))
        a, b = f"{SD}/{slot}.sav", f"{SD}/{slot}_neu.sav"
        ok(f"SicherSpeichern {slot}", r and os.path.exists(a) and os.path.exists(b) and md5(a) == md5(b), f"ret={r} real={os.path.getsize(a) if os.path.exists(a) else '-'} neu={os.path.getsize(b) if os.path.exists(b) else '-'}")
    gi = unreal.GameplayStatics.get_game_instance(w)
    print(f"{TAG} Merker nach Speichern: {gi.get_editor_property('AshSpeichertGerade')}")
    ok("Merker danach aus", not gi.get_editor_property("AshSpeichertGerade"))


def s_laden(w):
    for slot, erw, cls in (("ED55W", "SAV_ServerData", SAVS), ("ED55C", "SAV_AshCharacter", SAVC)):
        a = f"{SD}/{slot}.sav"
        o = BFL.call_method("SicherLaden", (w, w, slot, erw))
        o = o[0] if isinstance(o, tuple) else o
        ok(f"SicherLaden normal {slot}", o is not None and erw in o.get_class().get_name(), f"{o.get_class().get_name() if o else None}")
        open(a, "wb").close()   # echte Datei auf 0 Byte kuerzen
        ok(f"{slot}.sav ist 0 Byte", os.path.getsize(a) == 0)
        o = BFL.call_method("SicherLaden", (w, w, slot, erw))
        o = o[0] if isinstance(o, tuple) else o
        daten = "-"
        ok(f"SicherLaden Rueckfall {slot}", o is not None and erw in o.get_class().get_name(), f"{o.get_class().get_name() if o else None}")
        # falsche Klasse erwartet: echte Datei zerstoert und Neben-Slot falsche Klasse -> None-artig
        o = BFL.call_method("SicherLaden", (w, w, slot, "SAV_Gibtsnicht"))
        o = o[0] if isinstance(o, tuple) else o
        print(f"{TAG} falsche Klasse erwartet -> {o.get_class().get_name() if o else None} (Rueckgabe des echten Slots, hier None)")
    # echter Slot fehlt ganz: kein Rueckfall (geloeschte Welt darf nicht auferstehen)
    os.remove(f"{SD}/ED55C.sav")
    o = BFL.call_method("SicherLaden", (w, w, "ED55C", "SAV_AshCharacter")); o = o[0] if isinstance(o, tuple) else o
    ok("fehlender Slot -> kein Rueckfall", o is None, str(o))


def s_loeschen(w):
    r = BFL.call_method("SicherLoeschen", (w, "ED55W")); BFL.call_method("SicherLoeschen", (w, "ED55C"))
    ok("SicherLoeschen beide weg", not os.path.exists(f"{SD}/ED55W.sav") and not os.path.exists(f"{SD}/ED55W_neu.sav") and not os.path.exists(f"{SD}/ED55C_neu.sav"))
    left = [f for f in os.listdir(SD) if f.startswith("ED55")]
    ok("keine ED55-Reste", not left, str(left))


def s_sperre1(w):
    gi = unreal.GameplayStatics.get_game_instance(w)
    gi.call_method("AshSpeichertSetzen", (True,))
    print(f"{TAG} Merker an, AshAktionStart Art 3 (nur Log)")
    gi.call_method("AshAktionStart", (3, "None", "", "", None))
    st["ts_sperre"] = st["t"]


def s_sperre2(w):
    gi = unreal.GameplayStatics.get_game_instance(w)
    print(f"{TAG} Merker aus (nach {st['t'] - st['ts_sperre']:.1f} s)")
    gi.call_method("AshSpeichertSetzen", (False,))


def s_sperre3(w):
    gi = unreal.GameplayStatics.get_game_instance(w)
    print(f"{TAG} ohne Merker: AshAktionStart sofort")
    gi.call_method("AshAktionStart", (3, "None", "", "", None))


def s_code(w):
    gi = unreal.GameplayStatics.get_game_instance(w)
    unreal.SystemLibrary.execute_console_command(w, "summon /Game/Ash/Core/BP_LobbyController.BP_LobbyController_C", unreal.GameplayStatics.get_player_controller(w, 0))
    st["warte_pc"] = True
    return
    pc = None
    st["o"]["pc"] = pc
    if pc is None:
        st["fehler"].append("Controller nicht erzeugt"); return
    for wer in (3, 2, 1):
        r = pc.call_method("AshSitzungExtras", ([], wer))
        print(f"{TAG} AshSitzungExtras Wer={wer} -> {r}")
        n = len(r[1]) if isinstance(r, tuple) else -1
        anz = r[2] if isinstance(r, tuple) else None
        ok(f"Wer={wer} Eigenschaften={n} Anzeigen={anz}", (n == 2 and anz is True) if wer == 3 else (n == 0 and anz == (wer >= 2)))


def s_code2(w):
    pcs = unreal.GameplayStatics.get_all_actors_of_class(w, LC)
    pc = pcs[0] if pcs else None
    print(f"{TAG} Lobby-Controller {pc}")
    if pc is None:
        st["fehler"].append("Controller nicht erzeugt"); return
    opts = unreal.GameplayStatics.get_game_instance(w).call_method("BPI_GameInstance_GetLocalSaveObject")
    for wer in (3, 2, 1):
        r = pc.call_method("AshSitzungExtras", ([], wer))
        print(f"{TAG} AshSitzungExtras Wer={wer} -> {r}")
        n = len(r[1]) if isinstance(r, tuple) else -1
        anz = r[2] if isinstance(r, tuple) else None
        ok(f"Wer={wer} Eigenschaften={n} Anzeigen={anz}", (n == 2 and anz is True) if wer == 3 else (n == 0 and anz == (wer >= 2)))


def s_real(w):
    gm = unreal.GameplayStatics.get_game_mode(w)
    print(f"{TAG} GameMode {gm.get_class().get_name() if gm else None}")
    for pfad, fn in (("/Game/Ash/Core/Components/BPC_ServerSaveSystem", "ServerSaveDataImmediate"), ("/Game/Ash/Core/Components/BPC_AshWeltDaten", "ZuletztSetzen")):
        cls = unreal.load_asset(pfad).generated_class()
        comp = gm.get_component_by_class(cls) if gm else None
        print(f"{TAG} {pfad.rsplit('/', 1)[1]} -> {comp}")
        if comp is not None:
            for nm in (fn, "Server Save Data Immediate", "ServerSaveDataImmediate_0", "SaveServerData") if fn.startswith("Server") else (fn,):
                try:
                    comp.call_method(nm, (0.0,) if nm == "SaveServerData" else ()); print(f"{TAG} gerufen {nm}"); break
                except Exception as e:  # noqa: BLE001
                    print(f"{TAG} {nm}: {str(e)[:70]}")
    fs = sorted(f for f in os.listdir(SD) if "DefaultServerSave" in f or f.startswith("SAVE_"))
    print(f"{TAG} Dateien nach Real-Speichern: {fs}")
    a, b = f"{SD}/DefaultServerSave.sav", f"{SD}/DefaultServerSave_neu.sav"
    ok("Real: Welt-Datei und _neu da", os.path.exists(a) and os.path.exists(b) and md5(a) == md5(b), f"{os.path.getsize(a) if os.path.exists(a) else '-'}/{os.path.getsize(b) if os.path.exists(b) else '-'}")


def s_rueck(w):
    ACC = unreal.load_asset("/Game/Ash/Core/Components/AC_AshCharakterClient").generated_class()
    pc = unreal.GameplayStatics.get_player_controller(w, 0)
    comp = None
    for host in (pc, pc.get_controlled_pawn() if pc else None, unreal.GameplayStatics.get_game_mode(w), unreal.GameplayStatics.get_game_state(w)):
        comp = host.get_component_by_class(ACC) if host else None
        if comp is not None: break
    print(f"{TAG} AC_AshCharakterClient -> {comp}")
    if comp is None:
        st["fehler"].append("AC nicht gefunden"); return
    for slot in ("ED55R_B1", "ED55R"):
        o = unreal.GameplayStatics.create_save_game_object(SAVS)
        BFL.call_method("SicherSpeichern", (w, w, o, slot))
    b1 = md5(f"{SD}/ED55R_B1.sav")
    os.remove(f"{SD}/ED55R_neu.sav")   # _neu der Ziel-Welt vorher weg, damit sichtbar wird, ob WeltRueck es neu schreibt
    r = comp.call_method("SicherungZurueckholen", ("ED55R", "B1"))
    print(f"{TAG} SicherungZurueckholen -> {r}")
    a, n = f"{SD}/ED55R.sav", f"{SD}/ED55R_neu.sav"
    ok("SicherungZurueckholen (WeltRueck, ParkRueck, CharRueck): Welt und _neu geschrieben", (r is True or (isinstance(r, tuple) and r[0] is True) or r) and os.path.exists(a) and os.path.exists(n) and md5(a) == md5(n), f"ret={r} real={md5(a)[:8]} neu={md5(n)[:8]}")
    for slot in ("ED55R", "ED55R_B1"):
        BFL.call_method("SicherLoeschen", (w, slot))
    ok("Rueck-Aufraeumen", not [f for f in os.listdir(SD) if f.startswith("ED55")], str([f for f in os.listdir(SD) if f.startswith("ED55")]))


SCHRITTE = [(s_speichern, 0.5), (s_laden, 0.5), (s_loeschen, 0.5), (s_sperre1, 0.7), (s_sperre2, 0.8), (s_sperre3, 0.5), (s_code, 0.5), (s_code2, 1.0), (s_real, 2.0), (s_rueck, 1.0)]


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
