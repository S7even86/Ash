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
