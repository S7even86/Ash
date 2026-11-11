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
    (Widget|SetVisibility ({VBK}KnopfRestore) "Collapsed")
    (else
      (Widget|SetVisibility ({VBK}Leer) "Collapsed")
      (Widget|SetVisibility ({VBK}DetailDaten) "SelfHitTestInvisible")
      (Widget|SetVisibility ({VBK}KnopfRestore) "Visible")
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
