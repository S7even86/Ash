# ED43 (Nacht 13.11.): Hauptmenü-Nacharbeit. Von hm_menue.py per exec geladen (teilt dessen Globals). Abschnitte: ed43_sperre | ed43_loeschen | ed43_log | ed43_zuletzt
# Hinweis: der zweite Editor schreibt Ash_2.log, bt_dsl.compile_errors liest Ash.log: hier auf das neueste Log umstellen.
import glob as _glob, os as _os
bt_dsl.LOG = max(_glob.glob("H:/ASH/Saved/Logs/Ash*.log"), key=_os.path.getmtime)

if ABSCHNITT_HM == "ed43_sperre":   # 2) Worlds: ohne gewählten Charakter startet Enter nicht (Meldung W_Notification, Log-Zeile, Seite bleibt)
    bw = unreal.load_asset(P_WORLDS)
    bt_dsl.write_fn(bw, "HmCharakterNoetig", [("Noetig", "bool", "out")], M_ED_NOETIG, muss=("GetAshCharakterDateiAn",))
    KEIN = f"""(fn HmKeinChar ()
  ; Enter ohne gewählten Charakter: nur Log-Zeile und kurze Meldung (W_Notification), nichts startet
  (Development|PrintString "[AshStart] Start blocked: no character selected" false true)
  (bind w (UserInterface|CreateWidget "/Game/Ash/UI/W_Notification.W_Notification_C" (Widget|GetOwningPlayer)))
  (Widget|SetText(Text) (Class|WNotification|GetNotificationName :self w) {FMT("hm.ch.one")})
  (Widget|SetText(Text) (Class|WNotification|GetNotification :self w) {FMT("hm.no_char")})
  (UserInterface|Viewport|AddToViewport w 60)
  (UserInterface|Viewport|SetAnchorsInViewport w (Utilities|Struct|MakeAnchors (Math|Vector2D|MakeVector2D 0.45 0.07) (Math|Vector2D|MakeVector2D 0.45 0.07))))"""
    bt_dsl.write_fn(bw, "HmKeinChar", [], KEIN, muss=("GetNotificationName", "AddToViewport", "SetAnchorsInViewport", "PrintString"))
    NEU = AS_AKTION.replace("(fn HmAktion ()\n", "(fn HmAktion ()\n  (bind noetig (CallFunction|HmCharakterNoetig))\n  (if noetig\n    (CallFunction|HmKeinChar)\n    (return))\n", 1)
    assert NEU != AS_AKTION
    bt_dsl.write_fn(bw, "HmAktion", [], NEU, muss=("HmCharakterNoetig", "HmKeinChar", "HmMerken", "servertravel", "SetServerSaveName", "CreateModifySave"))
    meine.append(P_WORLDS)
    print(TAG, "Worlds", kompilieren(P_WORLDS))
    speichern()

if ABSCHNITT_HM == "ed43_loeschen":   # 4) Hauptmenü nach Delete/New/Choose: Name unten rechts und Continue-Zeile ohne Platzhalter (leer, wenn kein Charakter gewählt)
    b = bfl_holen()
    ECHT = ("AktuellerCharakterEcht", [("Name", "string", "out")], f"""(fn AktuellerCharakterEcht ()
  ; echter gewählter Charakter aus SAVE_LocalData (AshCurrentCharacter, Name über AshCharacters); ohne Wahl leer (kein Platzhalter Runa)
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "{OPT_SLOT}" :UserIndex 0))
  (Utilities|Casting|CastToSAV_Options :Object lok
    (:then
      (bind cur (Class|SAVOptions|GetAshCurrentCharacter :self _assav_options))
      (if (Utilities|String|IsEmpty (Utilities|String|ToString(Text) cur))
        (return "")
        (else
          (bind (nm gef) (Utilities|Map|Find (Class|SAVOptions|GetAshCharacters :self _assav_options) cur))
          (if gef
            (return (Utilities|String|ToString(Text) nm))
            (else
              (return (Utilities|String|ToString(Text) cur)))))))
    (:CastFailed
      (return ""))))""")
    bt_dsl.ensure_fn(b, ECHT[0], ECHT[1])
    bt_dsl.write_fn(b, ECHT[0], ECHT[1], ECHT[2], muss=("GetAshCurrentCharacter", "GetAshCharacters"))
    print(TAG, "BFL", kompilieren(P_BFLD))
    bm = unreal.load_asset(P_MAIN)
    NAME = M_NAME.replace(CHAR_AKT, f"({BFL}AktuellerCharakterEcht)")
    assert NAME != M_NAME
    bt_dsl.write_fn(bm, "NameSetzen", [], NAME, muss=("AktuellerCharakterEcht", "GetSteamFriendAvatar"))
    ECHTAUF = f"({BFL}AktuellerCharakterEcht)"   # Continue-Zeile nimmt den echten Namen (ContinueZeile liefert im ersten Feld noch den Platzhalter-Weg AktuellerCharakter)
    HMI = AS_HMINFO.replace('"hm.continue_sub"', '(select (Utilities|String|IsEmpty ' + ECHTAUF + ') "hm.continue_sub_nochar" "hm.continue_sub")').replace(FELD("z", 0), ECHTAUF)
    assert HMI != AS_HMINFO
    bt_dsl.write_fn(bm, "HmInfo", [], HMI, muss=("ZusatzSetzen", "ContinueZeile", "LetzteWelt", "hm.continue_sub_nochar"))
    bc = unreal.load_asset(P_CH)
    AKT = '(Class|WBPAshMainMenu|HmAktualisieren :self (Class|WLobbyMenu|GetAshMain :self (Variables|Default|GetLobby)))'
    JA = CH_JA.replace("(CallFunction|HmZeigen)))", "(CallFunction|HmZeigen)\n    " + AKT + "))")
    assert JA != CH_JA
    bt_dsl.write_fn(bc, "HmJa", [], JA, muss=("HmLoeschen", "HmAktualisieren"))
    NL = """(fn HmNeuLaden ()
  ; nach einer Unterseite (auch dem Aussehen-Fenster): wieder sichtbar, Daten neu holen, Liste neu bauen; Hauptmenü zeigt den (neuen) gewählten Charakter
  (Widget|Transform|SetRenderTranslation self (Math|Vector2D|MakeVector2D 0.0 0.0))
  (Widget|SetRenderOpacity self 1.0)
  (CallFunction|HmDaten)
  (CallFunction|HmFuellen)
  (Variables|Default|SetAuswahl 0)
  (CallFunction|HmZeigen)
  (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName (Variables|Default|GetLobby)) "None")
    """ + AKT + "))"
    bt_dsl.write_fn(bc, "HmNeuLaden", [], NL, muss=("HmZeigen", "RenderTranslation", "HmAktualisieren"))
    meine.extend([P_MAIN, P_CH])
    print(TAG, "Main", kompilieren(P_MAIN), "Characters", kompilieren(P_CH))
    speichern()

if ABSCHNITT_HM == "ed43_restore":   # ContinueZeile aus der Quelle zurueckschreiben (nach fehlgeschlagenem Schreiben)
    b = bfl_holen()
    bt_dsl.write_fn(b, "ContinueZeile", AS_BFL["ContinueZeile"][0], AS_CONT.replace("(CallFunction|ContinueTagUhr 0 Key)", "(CallFunction|ContinueTagUhr Key)"), muss=("AktuellerCharakter", "ContinueTagUhr", "LetzteHost"))
    print(TAG, "BFL", kompilieren(P_BFLD))


# ---------- 5) Log-Zeilen: Menüwechsel [AshMenu] Go to <Seite>, Startschritte [AshStart] <Schritt> (nur Log, keine Bildschirm-Ausgabe) ----------
def _log_knoten(g, text, pos):
    neu = BT.get_node_infos([BT.create_node(g, "Development|PrintString", unreal.IntPoint(*pos))])[0]
    for p in neu.input_pins:
        n = str(p.name)
        if n == "InString":
            BT.set_pin_value(p.pin_id, text)
        elif n == "bPrintToScreen":
            BT.set_pin_value(p.pin_id, "false")
    return neu


def log_vorn(bp, fn, text):
    """Log-Zeile ganz vorn in die Funktion (hinter den Eingang), einmal."""
    g = bt_dsl.graphs(bp)[fn]
    if text in str(BT.read_graph_dsl(g)):
        return "schon da"
    alle = BT.find_nodes(g, "")
    ein = [k for k in alle if "FunctionEntry" in k.get_name()]
    info = BT.get_node_infos(ein)[0]
    then = next(p for p in info.output_pins if str(p.name) == "then")
    ziele = list(then.connected_pins)
    neu = _log_knoten(g, text, (300, -300))
    exe = next(p for p in neu.input_pins if str(p.name) in ("execute", "exec"))
    neu_then = next(p for p in neu.output_pins if str(p.name) == "then")
    for z_ in ziele:
        BT.break_pins(then.pin_id, z_)
    BT.connect_pins(then.pin_id, exe.pin_id)
    for z_ in ziele:
        BT.connect_pins(neu_then.pin_id, z_)
    return "gesetzt"


def log_nach(bp, fn, such, text):
    """Log-Zeile hinter den eindeutigen Knoten `such` der Funktion, einmal."""
    g = bt_dsl.graphs(bp)[fn]
    if text in str(BT.read_graph_dsl(g)):
        return "schon da"
    bt_dsl.hook_after(g, such, "Development|PrintString")
    # der neue Knoten ist der letzte PrintString ohne Text: Text nachtragen
    for k in BT.find_nodes(g, ""):
        i = BT.get_node_infos([k])[0]
        if str(i.type_id).endswith("Development|PrintString"):
            p = next(p for p in i.input_pins if str(p.name) == "InString")
            if not str(p.value) or "Hello" in str(p.value):
                BT.set_pin_value(p.pin_id, text)
                bs = next((p for p in i.input_pins if str(p.name) == "bPrintToScreen"), None)
                if bs is not None:
                    BT.set_pin_value(bs.pin_id, "false")
    return "gesetzt"


if ABSCHNITT_HM == "ed43_log":
    bm, bw, bc = (unreal.load_asset(x) for x in (P_MAIN, P_WORLDS, P_CH))
    for fn, text in (("WorldsAuf", "Worlds"), ("CharactersAuf", "Characters"), ("KoopAuf", "Join Co-op"), ("EinstellungenAuf", "Configuration"),
                     ("HmErsterStartAuf", "Appearance (first start)")):
        print(TAG, "Main", fn, log_vorn(bm, fn, f"[AshMenu] Go to {text}"))
    print(TAG, "Main Weiterspielen", log_vorn(bm, "Weiterspielen", "[AshStart] Continue: last world"))
    for fn, text in (("HmNeuAuf", "New World"), ("HmSicherungenAuf", "Backups"), ("HmEinstAuf", "World settings")):
        print(TAG, "Worlds", fn, log_vorn(bw, fn, f"[AshMenu] Go to {text}"))
    print(TAG, "Worlds HmAktion SetServerSaveName", log_nach(bw, "HmAktion", "SetServerSaveName", "[AshStart] World chosen, save name set"))
    print(TAG, "Worlds HmAktion servertravel", log_nach(bw, "HmAktion", "ExecuteConsoleCommand", "[AshStart] servertravel issued"))
    for fn, text in (("HmNeu", "New Character"), ("HmAussehen", "Appearance")):
        print(TAG, "Characters", fn, log_vorn(bc, fn, f"[AshMenu] Go to {text}"))
    meine.extend([P_MAIN, P_WORLDS, P_CH])
    print(TAG, "Status", kompilieren(P_MAIN), kompilieren(P_WORLDS), kompilieren(P_CH))
    speichern()
