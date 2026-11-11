# Aufgabe 7: Characters (Liste der Charaktere, rechts Einzelheiten, Choose/Delete). Von hm_menue.py per exec geladen (teilt dessen Globals).
# Abschnitte: chars_erkunden | chars_bfl | chars_zeile | chars_designer | chars_logik | chars_main
P_CH, P_CHROW = f"{MENUS}/WBP_AshCharacters", f"{MENUS}/WBP_AshCharacterRow"
CHROWC = f"{P_CHROW}.WBP_AshCharacterRow_C"
VCH = "Variables|WBP_AshCharacters|Get"
VCR = "Variables|WBP_AshCharacterRow|Get"
OPT_SLOT = "SAVE_LocalData"
STRICH = "—"
PACKED = "(Development|IsPackagedforDistribution)"


if ABSCHNITT_HM == "chars_erkunden":   # Knoten-Kennungen suchen: Teile als Argumente (in einer Probe-Funktion der Coop-Seite)
    b = unreal.load_asset(P_CP)
    g = bt_dsl.ensure_fn(b, "HmErkunden", [("X", "string")])
    for t in ARG_HM:
        print(TAG, t, [x for x in typen(g, t) if "SaveGame|" in x or "Map|" in x or "Packaged" in x][:10])


# ---------- BFL: der gewählte Charakter aus der Optionen-Datei (ohne Welt-Bezug lesbar), Continue-Zeile nimmt ihn ----------
BFL_AKT = ("AktuellerCharakter", [("Name", "string", "out")], f"""(fn AktuellerCharakter ()
  ; gewählter Charakter aus SAVE_LocalData (AshCurrentCharacter, Name über AshCharacters); ohne Eintrag der Platzhalter Runa
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "{OPT_SLOT}" :UserIndex 0))
  (Utilities|Casting|CastToSAV_Options :Object lok
    (:then
      (bind cur (Class|SAVOptions|GetAshCurrentCharacter :self _assav_options))
      (if (Utilities|String|IsEmpty (Utilities|String|ToString(Text) cur))
        (return "Runa")
        (else
          (bind (nm gef) (Utilities|Map|Find (Class|SAVOptions|GetAshCharacters :self _assav_options) cur))
          (if gef
            (return (Utilities|String|ToString(Text) nm))
            (else
              (return (Utilities|String|ToString(Text) cur)))))))
    (:CastFailed
      (return "Runa"))))""")
BFL_CONT = ("ContinueZeile", [("Satz", "string", "out")], """(fn ContinueZeile ()
  ; Platzhalter für Welt, Tag und Uhr (Anschluss an die Welt-Dateien folgt); der Charakter ist der gewählte
  (bind c (CallFunction|AktuellerCharakter))
  (return (Utilities|String|Append c ";Ashen Vale;12;9:35;")))""")

if ABSCHNITT_HM == "chars_bfl":
    b = bfl_holen()
    for name, params, code in (BFL_AKT, BFL_CONT):
        try:
            bt_dsl.ensure_fn(b, name, params)
            bt_dsl.write_fn(b, name, params, code)
            print(TAG, "Funktion", name, "ok")
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:900])
    print(TAG, "Status", kompilieren(P_BFLD))
    speichern()


# ---------- Zeile ----------
CH_ROW_SETZEN = f"""(fn HmSetzen (NeuRec)
  ; Satz: Id;Name;Stufe;Stunden;Letzte Welt;Können;Trägt (leer = unbekannt)
  (Variables|Default|SetRec NeuRec)
  (Widget|SetText(Text) ({VCR}Name) {AUS(FELD("NeuRec", 1))})
  (if (Utilities|String|IsEmpty {FELD("NeuRec", 4)})
    (Widget|SetText(Text) ({VCR}Info) {AUS('"' + STRICH + '"')})
    (else
      (Widget|SetText(Text) ({VCR}Info) {FMT("hm.ch.last", FELD("NeuRec", 4), FELD("NeuRec", 3))})))
  (Widget|SetText(Text) ({VCR}Marke) {FMT("hm.ch.level", FELD("NeuRec", 2))}))"""

CH_WERTE = [("WKoennen", "hm.ch.skills"), ("WTraegt", "hm.ch.carries"), ("WWelt", "hm.ch.lastworld")]
CH_KNOEPFE = [("KnopfLoeschen", "hm.ch.delete", False), ("KnopfAussehen", "hm.ch.appearance", False), ("KnopfZurueck", "hm.back", False), ("KnopfWaehlen", "hm.ch.choose", True)]

if ABSCHNITT_HM == "chars_zeile":
    zeilen_widget(P_CHROW)
    print(TAG, "Zeile", kompilieren(P_CHROW))
    speichern()

if ABSCHNITT_HM == "chars_designer":
    b = listen_seite(P_CH, "hm.characters", "hm.ch.one", "hm.ch.new", CH_WERTE, CH_KNOEPFE, "hm.ch.empty", frage_titel="hm.ch.del_title")
    print(TAG, "Seite", kompilieren(P_CH))
    speichern()


# ---------- Seite: Daten, Detail, Aktionen ----------
def _wert(widget, i):   # Wertzeile: Feld i des Satzes oder Strich
    return (f"(if (Utilities|String|IsEmpty {FELD('rec', i)})\n"
            f'        (Widget|SetText(Text) ({VCH}{widget}) {AUS(chr(34) + STRICH + chr(34))})\n'
            f"        (else\n          (Widget|SetText(Text) ({VCH}{widget}) {AUS(FELD('rec', i))})))")


def _DIMM(btn):   # Appearance und New Character öffnen das Aussehen-Fenster erst, wenn die Editor-Figur freigegeben ist: sichtbar, aber gedimmt und gesperrt
    return (f'(Widget|SetVisibility ({VCH}{btn}) "Visible")' + chr(10) + f'      (Widget|SetIsEnabled ({VCH}{btn}) false)' + chr(10) + f'      (Widget|SetRenderOpacity ({VCH}{btn}) 0.5)')


CH_DETAIL = f"""(fn HmDetail ()
  (bind n (Utilities|Array|Length (Variables|Default|GetRecs)))
  (if (== n 0)
    (Widget|SetVisibility ({VCH}Leer) "HitTestInvisible")
    (Widget|SetVisibility ({VCH}DetailDaten) "Hidden")
    {GESPERRT(VCH, "KnopfWaehlen")}
    (Widget|SetVisibility ({VCH}KnopfLoeschen) "Collapsed")
    (Widget|SetVisibility ({VCH}KnopfAussehen) "Collapsed")
    {_DIMM("KnopfNeu")}
    (else
      (Widget|SetVisibility ({VCH}Leer) "Collapsed")
      (Widget|SetVisibility ({VCH}DetailDaten) "SelfHitTestInvisible")
      {FREI(VCH, "KnopfWaehlen")}
      (Widget|SetVisibility ({VCH}KnopfLoeschen) "Visible")
      {_DIMM("KnopfAussehen")}
      {_DIMM("KnopfNeu")}
      (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
      (Widget|SetText(Text) ({VCH}DName) {AUS(FELD("rec", 1))})
      (if (Utilities|String|IsEmpty {FELD("rec", 3)})
        (Widget|SetText(Text) ({VCH}DZeile) {FMT("hm.ch.level", FELD("rec", 2))})
        (else
          (Widget|SetText(Text) ({VCH}DZeile) {FMT("hm.ch.level_played", FELD("rec", 2), FELD("rec", 3))})))
      {_wert("WKoennen", 5)}
      {_wert("WTraegt", 6)}
      {_wert("WWelt", 4)})))"""

_OPT_LOK = "(Class|BPIGameInstance|BPIGameInstanceGetLocalSaveObject(Message) (Game|GetGameInstance))"
_REC_ECHT = JOIN(["(Utilities|String|ToString(Text) k)", "(Utilities|String|ToString(Text) nm)", "lvl", '""', '""', '""', '""'])
_REC_OHNE = JOIN(["(Utilities|String|ToString(Text) k)", "(Utilities|String|ToString(Text) nm)", '"1"', '""', '""', '""', '""'])
_PLATZ = f'(Utilities|String|Append "CHAR_" (Utilities|String|Append (Utilities|String|ToString(Text) k) (select {PACKED} "" "_Host")))'
def _rec_ech(welt):
    return JOIN(["(Utilities|String|ToString(Text) k)", "(Utilities|String|ToString(Text) nm)", "(Utilities|String|ToString(Integer) lvl)", STD, welt, '""', '""'])


STD = '(select (> sz 0.0) (Utilities|String|ToString(Integer) (Math|Float|Truncate (/ sz 3600.0))) "")'
CH_ECHT = f"""(fn HmEcht ()
  ; echte Charaktere: Namen aus AshCharacters der Optionen-Datei, Stufe aus der Charakter-Datei (Platzname wie AC_AshCharakterClient.CharakterPlatzName)
  (bind saves {GETSAVES_HM})
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "{OPT_SLOT}" :UserIndex 0))
  (Utilities|Casting|CastToSAV_Options :Object lok
    (:then
      (bind chars (Class|SAVOptions|GetAshCharacters :self _assav_options))
      (for k (Utilities|Map|Keys chars)
        (bind (nm gef) (Utilities|Map|Find chars k))
        (bind cf (SaveGame|LoadGamefromSlot :SlotName {_PLATZ} :UserIndex 0))
        (Utilities|Casting|CastToSAV_AshCharacter :Object cf
          (:then
            (bind (inv arm lvl) (Utilities|Struct|BreakSPlayerSave (Class|SAVAshCharacter|GetPlayerData :self _assav_ash_character)))
            (bind sz (Class|SAVAshCharacter|GetSpielzeit :self _assav_ash_character))
            (bind lws (Utilities|String|ToString(Text) (Class|SAVAshCharacter|GetLetzteWelt :self _assav_ash_character)))
            (bind (d2 gef2) (Utilities|Map|Find saves lws))
            (if gef2
              (bind (sn2 lp2 ct2 lv2) (Utilities|Struct|BreakSSaveSelectorData d2))
              (Utilities|Array|Add (Variables|Default|GetRecs) {_rec_ech("(Utilities|String|ToString(Name) sn2)")})
              (else
                (Utilities|Array|Add (Variables|Default|GetRecs) {_rec_ech('""')}))))
          (:CastFailed
            (Utilities|Array|Add (Variables|Default|GetRecs) {_REC_OHNE})))))
    (:CastFailed)))"""
CH_DATEN = f"""(fn HmDaten ()
  ; echte Charaktere; gibt es keinen, die Platzhalter aus BFL_AshMenuDaten
  (Utilities|Array|Clear (Variables|Default|GetRecs))
  (CallFunction|HmEcht)
  (if (== (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (Variables|Default|SetRecs {SPLIT(f"({BFL}Charaktere)", "~")})))"""

# Choose: aktueller Charakter in die Optionen (im Speicher und in die Datei), Hauptmenü zeigt Namen und Continue-Zeile neu, Seite schließt
ACC_CH = "/Game/Ash/Core/Components/AC_AshCharakterClient.AC_AshCharakterClient_C"
CH_AKTION = f"""(fn HmAktion ()
  (if (> (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
    (Class|SAVOptions|SetAshCurrentCharacter :self {_OPT_LOK} :AshCurrentCharacter {AUS(FELD("rec", 0))})
    (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance))
    (bind ac (Actor|GetComponentbyClass :self (Game|GetPlayerController 0) :ComponentClass "{ACC_CH}"))
    (if (Utilities|String|NotEqualExactly(String) (Utilities|GetObjectName ac) "None")
      (Class|ACAshCharakterClient|AussehenHolen :self ac))
    (Class|WBPAshMainMenu|HmAktualisieren :self (Class|WLobbyMenu|GetAshMain :self (Variables|Default|GetLobby)))
    (Widget|RemovefromParent self)))"""
CH_FRAGE = f"""(fn HmLoeschenFrage ()
  (if (> (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
    (Widget|SetText(Text) ({VCH}FrageText) {FMT("hm.ch.del_ask", FELD("rec", 1))})
    (Widget|SetVisibility ({VCH}Rueckfrage) "Visible")
    (Class|WBPAshWindowFrame|Oeffnen :self ({VCH}FrageRahmen))))"""
# Delete: Datei als CHAR_<Id>_DELETED beiseitelegen (erst die Kopie schreiben, nur wenn sie da ist die alte entfernen), aus AshCharacters nehmen
CH_LOESCHEN = f"""(fn HmLoeschen (Id)
  (bind platz (Utilities|String|Append "CHAR_" (Utilities|String|Append Id (select {PACKED} "" "_Host"))))
  (bind ziel (Utilities|String|Append platz "_DELETED"))
  (if (SaveGame|DoesSaveGameExist platz 0)
    (bind so (SaveGame|LoadGamefromSlot :SlotName platz :UserIndex 0))
    (SaveGame|SaveGametoSlot :SaveGameObject so :SlotName ziel :UserIndex 0)
    (if (SaveGame|DoesSaveGameExist ziel 0)
      (SaveGame|DeleteGameinSlot :SlotName platz :UserIndex 0)))
  (Utilities|Map|Remove (Class|SAVOptions|GetAshCharacters :self {_OPT_LOK}) (Utilities|Text|ToText(String) Id))
  (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Text) (Class|SAVOptions|GetAshCurrentCharacter :self {_OPT_LOK})) Id)
    (Class|SAVOptions|SetAshCurrentCharacter :self {_OPT_LOK} :AshCurrentCharacter ""))
  (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance)))"""
CH_JA = f"""(fn HmJa ()
  (Widget|SetVisibility ({VCH}Rueckfrage) "Collapsed")
  (if (> (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
    (CallFunction|HmLoeschen :Id {FELD("rec", 0)})
    (CallFunction|HmDaten)
    (CallFunction|HmFuellen)
    (Variables|Default|SetAuswahl 0)
    (CallFunction|HmZeigen)))"""
CH_NEU = """(fn HmNeu ()
  (Development|PrintString "Hauptmenue: New Character folgt mit Aufgabe 8 (Aussehen auf der Lager-Karte)"))"""
CH_AUSSEHEN = """(fn HmAussehen ()
  (Development|PrintString "Hauptmenue: Appearance folgt mit Aufgabe 8 (Aussehen auf der Lager-Karte)"))"""


CH_TESTOPT = f"""(fn HmTestOptionen (Id Name)
  ; nur für Prüfungen: Charakter in die Optionen eintragen (Speicher und Datei), als gewählten setzen, Liste neu laden
  (Utilities|Map|Add (Class|SAVOptions|GetAshCharacters :self {_OPT_LOK}) (Utilities|Text|ToText(String) Id) (Utilities|Text|ToText(String) Name))
  (Class|SAVOptions|SetAshCurrentCharacter :self {_OPT_LOK} :AshCurrentCharacter (Utilities|Text|ToText(String) Id))
  (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance))
  (CallFunction|HmNeuLaden))"""


CH_TESTCHAR = f"""(fn HmTestChar (Id Name Welt Sek)
  ; nur für Prüfungen: Charakter-Datei mit Name, letzter Welt und Spielzeit schreiben (Platzname wie im Spiel)
  (bind so (SaveGame|CreateSaveGameObject "/Game/Ash/Core/Save/SAV_AshCharacter.SAV_AshCharacter_C"))
  (Utilities|Casting|CastToSAV_AshCharacter :Object so
    (:then
      (Class|SAVAshCharacter|SetCharacterName :self _assav_ash_character :CharacterName (Utilities|Text|ToText(String) Name))
      (Class|SAVAshCharacter|SetLetzteWelt :self _assav_ash_character :LetzteWelt (Utilities|Text|ToText(String) Welt))
      (Class|SAVAshCharacter|SetSpielzeit :self _assav_ash_character :Spielzeit Sek)
      (SaveGame|SaveGametoSlot :SaveGameObject _assav_ash_character :SlotName (Utilities|String|Append "CHAR_" (Utilities|String|Append Id (select {PACKED} "" "_Host"))) :UserIndex 0))
    (:CastFailed)))"""


def ch_knoepfe():
    return {"KnopfWaehlen": ("KlickWaehlen", "(CallFunction|HmAktion)"), "KnopfZurueck": ("KlickZurueck", "(CallFunction|HmZurueck)"),
            "KnopfLoeschen": ("KlickLoeschen", "(CallFunction|HmLoeschenFrage)"), "KnopfAussehen": ("KlickAussehen", "(CallFunction|HmAussehen)"),
            "KnopfNeu": ("KlickNeu", "(CallFunction|HmNeu)")}


if ABSCHNITT_HM == "chars_logik":
    nur = ARG_HM or None
    if not nur:
        print(TAG, "Zeile", zeilen_logik(P_CHROW, CH_ROW_SETZEN))
    extra = [("HmJa", [], CH_JA), ("HmEcht", [], CH_ECHT), ("HmLoeschen", [("Id", "string")], CH_LOESCHEN), ("HmLoeschenFrage", [], CH_FRAGE),
             ("HmNeu", [], CH_NEU), ("HmAussehen", [], CH_AUSSEHEN), ("HmTestOptionen", [("Id", "string"), ("Name", "string")], CH_TESTOPT),
             ("HmTestChar", [("Id", "string"), ("Name", "string"), ("Welt", "string"), ("Sek", "float")], CH_TESTCHAR)]
    st_ = listen_logik(P_CH, CHROWC, "WBPAshCharacterRow", "", ch_knoepfe(), extra, CH_AKTION, "(Widget|RemovefromParent self)", CH_DETAIL,
                       nur=nur, setzen="HmSetzen", daten_code=CH_DATEN)
    print(TAG, "Logik", st_)
    bch = unreal.load_asset(P_CH)   # ein Aufruf auf eine fehlende Funktion lässt den Schreiber die ganze Funktion leer lassen: Inhalt prüfen
    for fn_, tok in (("HmAktion", "HmAktualisieren"), ("HmJa", "HmLoeschen"), ("HmLoeschenFrage", "FrageText"), ("HmLoeschen", "DeleteGameInSlot"), ("HmEcht", "BreakSPlayerSave")):
        if (not nur or fn_ in nur) and tok not in str(BT.read_graph_dsl(bt_dsl.graphs(bch)[fn_])):
            raise RuntimeError(f"{TAG}: {fn_} ist leer oder ohne {tok} (Aufrufziel fehlt beim Schreiben?)")
    meine.append(P_CH)
    speichern()


# ---------- Hauptmenü: öffnet Characters, aktualisiert Namen und Continue-Zeile ----------
M_AKTUALISIEREN = """(fn HmAktualisieren ()
  ; nach Choose: Name unten rechts und Unterzeile von Continue neu setzen
  (CallFunction|NameSetzen)
  (CallFunction|Zeigen))"""
if ABSCHNITT_HM == "chars_main":
    b = unreal.load_asset(P_MAIN)
    bt_dsl.ensure_fn(b, "HmAktualisieren", [])
    bt_dsl.write_fn(b, "CharactersAuf", [], seite_auf_code("CharactersAuf", "WBP_AshCharacters"), muss=("CreateWidget",))
    BT.compile_blueprint(b, True)
    bt_dsl.write_fn(b, "HmAktualisieren", [], M_AKTUALISIEREN, muss=("NameSetzen", "Zeigen"))
    bt_dsl.write_fn(b, "Bestaetigen", [], M_BESTAETIGEN, muss=("CharactersAuf",))
    meine.append(P_MAIN)
    print(TAG, "Main", kompilieren(P_MAIN))
    speichern()


if ABSCHNITT_HM == "korr_wrap":   # lange Namen ohne Leerzeichen brechen im rechten Fenster um (statt über den Rahmen zu laufen)
    for bpn in ("WBP_AshWorlds", "WBP_AshBackups", "WBP_AshCharacters"):
        w_(f"{MENUS}/{bpn}", "DName").set_editor_property("wrapping_policy", unreal.TextWrappingPolicy.ALLOW_PER_CHARACTER_WRAPPING)
        meine.append(f"{MENUS}/{bpn}")
        print(TAG, bpn, kompilieren(f"{MENUS}/{bpn}"))
    speichern()
