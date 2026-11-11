# Aufgabe 5: Backups (Liste links, Zurückholen rechts). Wird von hm_menue.py per exec geladen. Abschnitte: backups_designer | backups_logik
P_BK, P_BKROW = f"{MENUS}/WBP_AshBackups", f"{MENUS}/WBP_AshBackupRow"
BKROWC = f"{P_BKROW}.WBP_AshBackupRow_C"
VBK = "Variables|WBP_AshBackups|Get"
VBR = "Variables|WBP_AshBackupRow|Get"
ACC = "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"

BK_ROW_SETZEN = f"""(fn HmSetzen (NeuRec)
  (Variables|Default|SetRec NeuRec)
  (Widget|SetText(Text) ({VBR}Name) {AUS(FELD("NeuRec", 1))})
  (Widget|SetText(Text) ({VBR}Info) {FMT("hm.b.line", FELD("NeuRec", 2), FELD("NeuRec", 3), FELD("NeuRec", 4))})
  (if (== {ganz(FELD("NeuRec", 5))} 1)
    (Widget|SetText(Text) ({VBR}Marke) {FMT("hm.b.named")})
    (Class|Text|SetColorandOpacity :self ({VBR}Marke) :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor "{lc(G_MARKE_GOLD)}" :ColorUseRule "UseColor_Specified"))
    (else
      (Widget|SetText(Text) ({VBR}Marke) {FMT("hm.b.auto")}))))"""

BK_DETAIL = f"""(fn HmDetail ()
  (bind n (Utilities|Array|Length (Variables|Default|GetRecs)))
  (if (== n 0)
    (Widget|SetVisibility ({VBK}Leer) "HitTestInvisible")
    (Widget|SetVisibility ({VBK}DetailDaten) "Hidden")
    {GESPERRT(VBK, "KnopfRestore")}
    (else
      (Widget|SetVisibility ({VBK}Leer) "Collapsed")
      (Widget|SetVisibility ({VBK}DetailDaten) "SelfHitTestInvisible")
      {FREI(VBK, "KnopfRestore")}
      (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
      (Widget|SetText(Text) ({VBK}DName) {AUS(FELD("rec", 1))})
      (Widget|SetText(Text) ({VBK}DZeile) {FMT("hm.b.line", FELD("rec", 2), FELD("rec", 3), FELD("rec", 4))})
      (Widget|SetText(Text) ({VBK}WCharLabel) {FMT("hm.b.char", CHAR)})
      (Widget|SetText(Text) ({VBK}WChar) {AUS(FELD("rec", 6))})
      (Widget|SetText(Text) ({VBK}WVerlust) {FMT("hm.b.lost_after", FELD("rec", 7))}))))"""

# Restore: Rückfrage mit dem, was verloren geht (Enter / Knopf). Ja: SicherungZurueckholen(Welt, Kürzel) am Charakter-Bauteil des Spielers; ohne die Welt-Datei nur Log.
BK_AKTION = f"""(fn HmAktion ()
  (if (> (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
    (Widget|SetText(Text) ({VBK}FrageText) {FMT("hm.b.ask", CHAR, FELD("rec", 7))})
    (Widget|SetVisibility ({VBK}Rueckfrage) "Visible")
    (Class|WBPAshWindowFrame|Oeffnen :self ({VBK}FrageRahmen))))"""
BK_JA = f"""(fn HmJa ()
  (Widget|SetVisibility ({VBK}Rueckfrage) "Collapsed")
  (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
  (bind ac (Actor|GetComponentbyClass :self (Game|GetPlayerController 0) :ComponentClass "{ACC}"))
  (if (and (SaveGame|DoesSaveGameExist (Variables|Default|GetWeltKey) 0) (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName ac) "None"))
    (Class|ACAshCharakterClient|SicherungZurueckholen :self ac :Welt (Variables|Default|GetWeltKey) :Suffix {FELD("rec", 0)})
    (Development|PrintString (Utilities|String|Append "Hauptmenue: Sicherung zurueckgeholt " {FELD("rec", 0)}))
    (else
      (Development|PrintString (Utilities|String|Append "Hauptmenue: Platzhalter-Sicherung, nichts zurueckgeholt " {FELD("rec", 0)}))))
  (CallFunction|HmZurueck))"""
BK_WELT = """(fn HmWelt (NeuKey NeuName)
  (Variables|Default|SetWeltKey NeuKey)
  (Variables|Default|SetWeltName NeuName))"""
BK_DATEN = f"""(fn HmDaten ()
  (Variables|Default|SetRecs {SPLIT(f"({BFL}Sicherungen :Key (Variables|Default|GetWeltKey))", "~")}))"""


def bk_knoepfe():
    return {"KnopfRestore": ("KlickRestore", "(CallFunction|HmAktion)"), "KnopfZurueck": ("KlickZurueck", "(CallFunction|HmZurueck)")}


if ABSCHNITT_HM == "backups_designer":
    # Zeile: Kopie des Zeilen-Musters; Seite: Listen-Seite ohne Neu-Knopf
    zeilen_widget(P_BKROW)
    b_ = unreal.load_asset(P_BKROW)
    print(TAG, "Zeile", kompilieren(P_BKROW))
    listen_seite(P_BK, "hm.backups", "hm.b.restore", None, [("WChar", None), ("WVerlust", "hm.b.lost")],
                 [("KnopfZurueck", "hm.back", False), ("KnopfRestore", "hm.b.restore", True)], "hm.b.empty", frage_titel="hm.b.ask_title")
    bt_dsl.ensure_vars(unreal.load_asset(P_BK), [("WeltKey", "string", {}), ("WeltName", "string", {})])
    print(TAG, "Seite", kompilieren(P_BK))
    speichern()

if ABSCHNITT_HM == "backups_logik":
    nur = ARG_HM or None
    if not nur:
        print(TAG, "Zeile", zeilen_logik(P_BKROW, BK_ROW_SETZEN))
    b = unreal.load_asset(P_BK)
    bt_dsl.ensure_fn(b, "HmWelt", [("NeuKey", "string"), ("NeuName", "string")])
    bt_dsl.write_fn(b, "HmWelt", [("NeuKey", "string"), ("NeuName", "string")], BK_WELT)
    st_ = listen_logik(P_BK, BKROWC, "WBPAshBackupRow", "", bk_knoepfe(), [("HmJa", [], BK_JA)], BK_AKTION,
                       "(Widget|RemovefromParent self)", BK_DETAIL, nur=nur, setzen="HmSetzen", daten_code=BK_DATEN)
    print(TAG, "Logik", st_)
    speichern()


if ABSCHNITT_HM == "bk_erkunden":   # Knoten-Kennungen suchen (Probe-Funktion HmErkunden an der Backups-Seite, danach graph_weg)
    b = unreal.load_asset(P_BK)
    g = bt_dsl.ensure_fn(b, "HmErkunden", [("X", "string")])
    for t in ARG_HM:
        print(TAG, t, typen(g, t)[:14])


# ---------- Anschluss 4: echte Sicherungen aus dem Welt-Stand (SAV_ServerData.AshSicherungen: Kürzel|Unix-Zeit|Name|Nr|CharId) ----------
_LOKAL = """(bind dt (Math|DateTime|FromUnixTimestamp (Utilities|String|StringToInteger64 Unix)))
  (bind off (Math|DateTime|DateTime-DateTime (Math|DateTime|Now) (Math|DateTime|UTCNow)))
  (bind ld (Math|DateTime|DateTime+Timespan dt off))"""
BFL_SICH_UHR = ("SicherungUhr", [("Unix", "string"), ("Uhr", "string", "out")], f"""(fn SicherungUhr (Unix)
  ; Ortszeit HH:MM einer Unix-Zeit
  {_LOKAL}
  (return (Utilities|String|Append (select (< (Math|DateTime|GetHour ld) 10) "0" "") (Utilities|String|Append (Utilities|String|ToString(Integer) (Math|DateTime|GetHour ld)) (Utilities|String|Append ":" (Utilities|String|Append (select (< (Math|DateTime|GetMinute ld) 10) "0" "") (Utilities|String|ToString(Integer) (Math|DateTime|GetMinute ld))))))))""")
BFL_SICH_TEXT = ("SicherungText", [("Unix", "string"), ("Text", "string", "out")], f"""(fn SicherungText (Unix)
  ; Today HH:MM, Yesterday HH:MM oder Datum und Uhrzeit (Ortszeit)
  {_LOKAL}
  (bind jetzt (Math|DateTime|Now))
  (bind uhr (CallFunction|SicherungUhr :Unix Unix))
  (if (and (== (Math|DateTime|GetYear ld) (Math|DateTime|GetYear jetzt)) (== (Math|DateTime|GetDayOfYear ld) (Math|DateTime|GetDayOfYear jetzt)))
    (bind t1 (CallFunction|Fmt :Key "hm.b.today" :A0 uhr :A1 "" :A2 "" :A3 ""))
    (return (Utilities|String|ToString(Text) t1))
    (elif (and (== (Math|DateTime|GetYear ld) (Math|DateTime|GetYear jetzt)) (== (Math|DateTime|GetDayOfYear ld) (- (Math|DateTime|GetDayOfYear jetzt) 1)))
      (bind t2 (CallFunction|Fmt :Key "hm.b.yesterday" :A0 uhr :A1 "" :A2 "" :A3 ""))
      (return (Utilities|String|ToString(Text) t2))
      (else
        (return (Utilities|String|ToString(Text) (Utilities|Text|AsDateTime ld)))))))""")
BFL_CHARNAME = ("CharName", [("Id", "string"), ("Name", "string", "out")], f"""(fn CharName (Id)
  ; Anzeigename eines Charakters aus den Optionen (AshCharacters), sonst Strich
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "SAVE_LocalData" :UserIndex 0))
  (Utilities|Casting|CastToSAV_Options :Object lok
    (:then
      (bind (nm gef) (Utilities|Map|Find (Class|SAVOptions|GetAshCharacters :self _assav_options) (Utilities|Text|ToText(String) Id)))
      (if gef
        (return (Utilities|String|ToString(Text) nm))
        (else
          (return "—"))))
    (:CastFailed
      (return "—"))))""")

if ABSCHNITT_HM == "bk_bfl":
    b = bfl_holen()
    for name, params, code in (BFL_SICH_UHR, BFL_SICH_TEXT, BFL_CHARNAME):
        try:
            bt_dsl.ensure_fn(b, name, params)
            bt_dsl.write_fn(b, name, params, code)
            print(TAG, "Funktion", name, "ok")
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:1500])
    print(TAG, "Status", kompilieren(P_BFLD))
    speichern()


_SV2 = "_assav_server_data"
_T = lambda i: f"(Utilities|Array|Get(acopy) teile {i})"
BK_ROH = f"""(fn HmRoh ()
  ; Roh-Liste "Unix|Kürzel|Unix|Name|Nr|CharId" aus dem Verzeichnis des Welt-Stands (AshSicherungen)
  (Utilities|Array|Clear (Variables|Default|GetRoh))
  (if (SaveGame|DoesSaveGameExist (Variables|Default|GetWeltKey) 0)
    (bind so (SaveGame|LoadGamefromSlot (Variables|Default|GetWeltKey) 0))
    (Utilities|Casting|CastToSAV_ServerData :Object so
      (:then
        (for e (Utilities|Map|Values (Class|SAVServerData|GetAshSicherungen :self {_SV2}))
          (bind teile (Utilities|String|ParseIntoArray e "|" false))
          (if (>= (Utilities|Array|Length teile) 5)
            (Utilities|Array|Add (Variables|Default|GetRoh) (Utilities|String|Append {_T(1)} (Utilities|String|Append "|" e))))))
      (:CastFailed))))"""
_REC_B = lambda tag, uhr: JOIN([_T(1), "titel2", "(Variables|Default|GetWeltName)", tag, uhr, '(select (Utilities|String|IsEmpty ' + _T(3) + ') "0" "1")', "cname", "uhr"])
BK_EINTRAG = f"""(fn HmEintrag (Zeile)
  ; ein Eintrag der Liste: Welt-Stand der Sicherung (Tag, Uhrzeit), Name oder Zeitpunkt, Charakter, Uhr
  (bind teile (Utilities|String|ParseIntoArray Zeile "|" false))
  (bind titel (Class|BFLAshMenuDaten|SicherungText :Unix {_T(2)}))
  (bind uhr (Class|BFLAshMenuDaten|SicherungUhr :Unix {_T(2)}))
  (bind cname (Class|BFLAshMenuDaten|CharName :Id {_T(5)}))
  (bind titel2 (select (Utilities|String|IsEmpty {_T(3)}) titel {_T(3)}))
  (bind so2 (SaveGame|LoadGamefromSlot (Utilities|String|Append (Variables|Default|GetWeltKey) (Utilities|String|Append "_" {_T(1)})) 0))
  (Utilities|Casting|CastToSAV_ServerData :Object so2
    (:then
      (Utilities|Array|Insert (Variables|Default|GetRecs) {_REC_B(f"(Utilities|String|ToString(Integer) (Class|SAVServerData|GetAshTag :self {_SV2}))", UHR(f"(Class|SAVServerData|GetAshUhrzeit :self {_SV2})"))} 0))
    (:CastFailed
      (Utilities|Array|Insert (Variables|Default|GetRecs) {_REC_B('"—"', '"—"')} 0))))"""
BK_DATEN2 = f"""(fn HmDaten ()
  ; echte Sicherungen der Welt, neueste zuerst; Platzhalter-Welt (keine Datei): die Platzhalter-Sicherungen
  (Utilities|Array|Clear (Variables|Default|GetRecs))
  (CallFunction|HmRoh)
  (if (SaveGame|DoesSaveGameExist (Variables|Default|GetWeltKey) 0)
    (Utilities|Array|Sort|SortStringArray (Variables|Default|GetRoh))
    (for i (range (Utilities|Array|Length (Variables|Default|GetRoh)))
      (CallFunction|HmEintrag :Zeile (Utilities|Array|Get(acopy) (Variables|Default|GetRoh) i)))
    (else
      (Variables|Default|SetRecs {SPLIT(f"({BFL}Sicherungen :Key (Variables|Default|GetWeltKey))", "~")}))))"""

if ABSCHNITT_HM == "bk_daten":
    b = unreal.load_asset(P_BK)
    bt_dsl.ensure_vars(b, [("Roh", "string", {"container": "ARRAY"})])
    for name, params in (("HmRoh", []), ("HmEintrag", [("Zeile", "string")])):
        bt_dsl.ensure_fn(b, name, params)
    BT.compile_blueprint(b, True)
    for name, params, code, muss in (("HmRoh", [], BK_ROH, ("GetAshSicherungen",)), ("HmEintrag", [("Zeile", "string")], BK_EINTRAG, ("SicherungText", "Insert")),
                                     ("HmDaten", [], BK_DATEN2, ("HmRoh", "HmEintrag", "Sort"))):
        dsl = bt_dsl.write_fn(b, name, params, code, muss=muss)
        print(TAG, "Funktion", name, "Zeilen", len(dsl.splitlines()))
    meine.append(P_BK)
    print(TAG, "Status", kompilieren(P_BK))
    speichern()


BK_TESTSICH = f"""(fn HmTestSich (Key Kuerzel Unix Name Tag)
  ; nur für Prüfungen: Eintrag im Verzeichnis der Welt (AshSicherungen) und den Sicherungs-Stand unter <Welt>_<Kürzel> anlegen
  (bind so (SaveGame|LoadGamefromSlot :SlotName Key :UserIndex 0))
  (Utilities|Casting|CastToSAV_ServerData :Object so
    (:then
      (Utilities|Map|Add (Class|SAVServerData|GetAshSicherungen :self {_SV2}) Kuerzel (Utilities|String|Append Kuerzel (Utilities|String|Append "|" (Utilities|String|Append Unix (Utilities|String|Append "|" (Utilities|String|Append Name "|1|C1"))))))
      (SaveGame|SaveGametoSlot :SaveGameObject {_SV2} :SlotName Key :UserIndex 0)
      (bind sb (SaveGame|CreateSaveGameObject "/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C"))
      (Utilities|Casting|CastToSAV_ServerData :Object sb
        (:then
          (Class|SAVServerData|SetAshTag :self {_SV2} :AshTag Tag)
          (Class|SAVServerData|SetAshUhrzeit :self {_SV2} :AshUhrzeit 9.5)
          (SaveGame|SaveGametoSlot :SaveGameObject {_SV2} :SlotName (Utilities|String|Append Key (Utilities|String|Append "_" Kuerzel)) :UserIndex 0))
        (:CastFailed)))
    (:CastFailed)))"""
if ABSCHNITT_HM == "bk_testsich":
    b = unreal.load_asset(P_BK)
    pr = [("Key", "string"), ("Kuerzel", "string"), ("Unix", "string"), ("Name", "string"), ("Tag", "int")]
    bt_dsl.ensure_fn(b, "HmTestSich", pr)
    BT.compile_blueprint(b, True)
    dsl = bt_dsl.write_fn(b, "HmTestSich", pr, BK_TESTSICH, muss=("SaveGameToSlot", "Map|Add"))
    print(TAG, "HmTestSich", len(dsl.splitlines()), "Zeilen")
    meine.append(P_BK)
    print(TAG, "Status", kompilieren(P_BK))
    speichern()
