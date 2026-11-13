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
