# Logik der Seite New World (Aufgabe 4). Wird von hm_neuewelt.py per exec geladen.
SAVSD = "/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C"
WORLDS_C = f"{MENUS}/WBP_AshWorlds.WBP_AshWorlds_C"
NW_ANDERS = lambda keys, cur, off: opt_text(keys, f"(Math|Integer|%(Integer) (+ {cur} {off}) 3)")
NW_TITEL = lambda text_: f"(Widget|SetText(Text) (Class|WBPAshWindowFrame|GetTitelText :self ({VN}DetailRahmen)) {text_})"
NW_NAME = f"(Utilities|String|ToString(Text) (Widget|GetText(TextBox) ({VN}Eingabe)))"
RGET = "(Variables|Default|GetReise)"
WGET = "(Variables|Default|GetWer)"
# Sichtbarkeit je Welt (ED54): vier Stufen. Werte 0 Nobody, 1 Friends, 2 Everyone, 3 Code; Anzeige-Reihenfolge Nobody, Friends, Code, Everyone
WER_K4 = ["hm.who.nobody", "hm.who.friends", "hm.who.everyone", "hm.who.code"]   # nach Wert
SW = lambda e: f"(select (== {e} 3) 2 (select (== {e} 2) 3 {e}))"   # Wert <-> Platz (2 und 3 vertauscht, gilt in beide Richtungen)


def wer_text(v, suffix=""):
    k = [x + suffix for x in WER_K4]
    return (f'(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId {TABLE} :Key '
            f'(select (== {v} 0) "{k[0]}" (select (== {v} 1) "{k[1]}" (select (== {v} 2) "{k[2]}" "{k[3]}"))))')


def wer_nach(off):
    """Wert der Stufe, die off Plaetze hinter der gewaehlten liegt (off 1 oder 3)."""
    return f"{SW('(Math|Integer|%(Integer) (+ ' + SW(WGET) + ' ' + str(off) + ') 4)')}"


def nw_zeile_vis(i):
    return f'''(if (== (Variables|Default|GetAuswahl) {i})
    (Widget|SetVisibility ({VN}Z{i}Wahl) "HitTestInvisible")
    (else
      (Widget|SetVisibility ({VN}Z{i}Wahl) "Collapsed")))'''


def nw_anders_block_wer():
    return f'''(bind wa {wer_nach(1)})
      (bind wb {wer_nach(3)})
      (Widget|SetText(Text) ({VN}DGross) {wer_text(WGET)})
      (Widget|SetText(Text) ({VN}DText) {wer_text(WGET, "_desc")})
      (Widget|SetVisibility ({VN}DAnders) "HitTestInvisible")
      (Widget|SetVisibility ({VN}WAZeile) "HitTestInvisible")
      (Widget|SetVisibility ({VN}WBZeile) "HitTestInvisible")
      (Widget|SetText(Text) ({VN}WALabel) {wer_text("wa")})
      (Widget|SetText(Text) ({VN}WA) {wer_text("wa", "_desc")})
      (Widget|SetText(Text) ({VN}WBLabel) {wer_text("wb")})
      (Widget|SetText(Text) ({VN}WB) {wer_text("wb", "_desc")})'''


def nw_anders_block(keys, cur):
    d = [k + "_desc" for k in keys]
    return f'''(Widget|SetText(Text) ({VN}DGross) {opt_text(keys, cur)})
      (Widget|SetText(Text) ({VN}DText) {opt_text(keys, cur, "_desc")})
      (Widget|SetVisibility ({VN}DAnders) "HitTestInvisible")
      (Widget|SetVisibility ({VN}WAZeile) "HitTestInvisible")
      (Widget|SetVisibility ({VN}WBZeile) "HitTestInvisible")
      (Widget|SetText(Text) ({VN}WALabel) {NW_ANDERS(keys, cur, 1)})
      (Widget|SetText(Text) ({VN}WA) {NW_ANDERS(d, cur, 1)})
      (Widget|SetText(Text) ({VN}WBLabel) {NW_ANDERS(keys, cur, 2)})
      (Widget|SetText(Text) ({VN}WB) {NW_ANDERS(d, cur, 2)})'''


NW_FN = {
    "HmZeigen": ([], f"""(fn HmZeigen ()
  {nw_zeile_vis(0)}
  {nw_zeile_vis(1)}
  {nw_zeile_vis(2)}
  (Widget|SetText(Text) ({VN}Z1Wert) {opt_text(REISE_K, RGET)})
  (Widget|SetText(Text) ({VN}Z2Wert) {wer_text(WGET)})
  (if (Utilities|String|IsEmpty (Variables|Default|GetFehler))
    (Widget|SetVisibility ({VN}Grund) "Collapsed")
    {FREI(VN, "KnopfAnlegen")}
    (else
      (Widget|SetVisibility ({VN}Grund) "HitTestInvisible")
      {GESPERRT(VN, "KnopfAnlegen")}
      (if (Utilities|String|EqualExactly(String) (Variables|Default|GetFehler) "D")
        (Widget|SetText(Text) ({VN}Grund) {FMT("hm.nw.err_dup")})
        (else
          (Widget|SetText(Text) ({VN}Grund) {FMT("hm.nw.err_empty")})))))
  (CallFunction|HmDetail))"""),
    "HmDetail": ([], f"""(fn HmDetail ()
  (bind a (Variables|Default|GetAuswahl))
  (if (== a 0)
    {NW_TITEL(FMT("hm.nw.name"))}
    (Widget|SetText(Text) ({VN}DGross) {FMT("hm.nw.name")})
    (Widget|SetText(Text) ({VN}DText) {FMT("hm.nw.name_desc")})
    (Widget|SetVisibility ({VN}DAnders) "Collapsed")
    (Widget|SetVisibility ({VN}WAZeile) "Collapsed")
    (Widget|SetVisibility ({VN}WBZeile) "Collapsed")
    (elif (== a 1)
      {NW_TITEL(FMT("hm.w.guests"))}
      {nw_anders_block(REISE_K, RGET)}
      (else
        {NW_TITEL(FMT("hm.nw.who"))}
        {nw_anders_block_wer()}))))"""),
    "HmPruefen": ([], f"""(fn HmPruefen ()
  ; Name prüfen: leer oder schon vergeben -> Fehler (E / D), Anlegen gedimmt. Im Änderungs-Modus gibt es nichts zu prüfen.
  (bind n {NW_NAME})
  (Variables|Default|SetLetzterName n)
  (Variables|Default|SetFehler "")
  (if (== (Variables|Default|GetModus) 0)
    (if (Utilities|String|IsEmpty n)
      (Variables|Default|SetFehler "E")
      (else
        (bind saves {GETSAVES_HM})
        (for k (Utilities|Map|Keys saves)
          (bind (d gef) (Utilities|Map|Find saves k))
          (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
          (if (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) sn) n)
            (Variables|Default|SetFehler "D")))
        (for rec (Utilities|String|ParseIntoArray ({BFL}Welten) "~" true)
          (if (Utilities|String|EqualExactly(String) {FELD("rec", 1)} n)
            (Variables|Default|SetFehler "D"))))))
  (CallFunction|HmZeigen))"""),
    "HmSchritt": ([("Richtung", "int")], f"""(fn HmSchritt (Richtung)
  (Variables|Default|SetAuswahl (Math|Integer|Clamp(Integer) (+ (Variables|Default|GetAuswahl) Richtung) 0 2))
  (if (and (== (Variables|Default|GetAuswahl) 0) (== (Variables|Default|GetModus) 0))
    (Widget|SetKeyboardFocus ({VN}Eingabe))
    (else
      (Widget|SetKeyboardFocus self)))
  (CallFunction|HmZeigen))"""),
    "HmWaehle": ([("Zeile", "int")], f"""(fn HmWaehle (Zeile)
  (Variables|Default|SetAuswahl Zeile)
  (if (and (== Zeile 0) (== (Variables|Default|GetModus) 0))
    (Widget|SetKeyboardFocus ({VN}Eingabe))
    (else
      (Widget|SetKeyboardFocus self)))
  (CallFunction|HmZeigen))"""),
    "HmWechsel": ([("Zeile", "int"), ("Delta", "int")], f"""(fn HmWechsel (Zeile Delta)
  (if (== Zeile 1)
    (Variables|Default|SetReise (Math|Integer|%(Integer) (+ (+ {RGET} Delta) 3) 3))
    (elif (== Zeile 2)
      (Variables|Default|SetWer {SW("(Math|Integer|%(Integer) (+ (+ " + SW(WGET) + " Delta) 4) 4)")})))
  (CallFunction|HmZeigen))"""),
    # Änderungs-Modus: Schlüssel, Name und Reise-Regel der Welt setzen, bevor die Seite erscheint (Titel, Knopf, Eingabe gesperrt)
    "HmModus": ([("NeuKey", "string"), ("NeuName", "string"), ("NeuReise", "int"), ("NeuWer", "int")], f"""(fn HmModus (NeuKey NeuName NeuReise NeuWer)
  (Variables|Default|SetModus 1)
  (Variables|Default|SetSchluessel NeuKey)
  (Variables|Default|SetReise NeuReise)
  (Variables|Default|SetWer NeuWer)
  (Widget|SetText(Text) (Class|WBPAshWindowFrame|GetTitelText :self ({VN}ListeRahmen)) {FMT("hm.nw.change")})
  (Widget|SetText(Text) ({VN}KnopfAnlegenText) {FMT("hm.nw.save")})
  (Widget|SetText(TextBox) ({VN}Eingabe) {AUS("NeuName")})
  (Widget|SetIsEnabled ({VN}Eingabe) false)
  (Variables|Default|SetAuswahl 1))"""),
    "HmHinein": ([], f"""(fn HmHinein ()
  ; Anlegen (Modus 0) oder Speichern (Modus 1)
  (CallFunction|HmPruefen)
  (if (Utilities|String|IsEmpty (Variables|Default|GetFehler))
    (if (== (Variables|Default|GetModus) 0)
      (Variables|Default|SetNeuId (InventorySystem|GenerateRandomTimestampID "SAVE_"))
      (bind jetzt (Math|DateTime|UTCNow))
      (Class|BPIGameInstance|BPIGameInstanceCreateModifySave(Message) (Game|GetGameInstance) (Variables|Default|GetNeuId) (Utilities|Struct|MakeSSaveSelectorData (Utilities|String|StringToName {NW_NAME}) jetzt jetzt "L_AshWorld"))
      (bind so (SaveGame|CreateSaveGameObject "{SAVSD}"))
      (Utilities|Casting|CastToSAV_ServerData :Object so
        (:then
          (Class|SAVServerData|SetAshReiseStufe :self _assav_server_data :AshReiseStufe {RGET})
          (Class|SAVServerData|SetAshWerDarf :self _assav_server_data :AshWerDarf {WGET})
          (SaveGame|SaveGametoSlot _assav_server_data (Variables|Default|GetNeuId) 0)
          (CallFunction|HmFertig))
        (:CastFailed))
      (else
        (bind so2 (SaveGame|LoadGamefromSlot (Variables|Default|GetSchluessel) 0))
        (Utilities|Casting|CastToSAV_ServerData :Object so2
          (:then
            (Class|SAVServerData|SetAshReiseStufe :self _assav_server_data :AshReiseStufe {RGET})
            (Class|SAVServerData|SetAshWerDarf :self _assav_server_data :AshWerDarf {WGET})
            (SaveGame|SaveGametoSlot _assav_server_data (Variables|Default|GetSchluessel) 0)
            (CallFunction|HmFertig))
          (:CastFailed))))))"""),
    "HmFertig": ([], """(fn HmFertig ()
  (Widget|RemovefromParent self))"""),
    "HmZurueck": ([], """(fn HmZurueck ()
  (Widget|RemovefromParent self))"""),
}
NW_OBEN = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
    (:Accept
      (if (== (Variables|Default|GetAuswahl) 0)
        (CallFunction|HmSchritt :Richtung 1)
        (else
          (CallFunction|HmHinein)))
      {H})
    (:Back (CallFunction|HmZurueck) {H})
    (:Invalid
      (switch Utilities|FlowControl|Switch|SwitchonEUINavigation (Input|KeyEvent|GetKeyEventNavigationDirection InKeyEvent)
        (:Up (CallFunction|HmSchritt :Richtung -1) {H})
        (:Down (CallFunction|HmSchritt :Richtung 1) {H})
        (:Left (CallFunction|HmWechsel :Zeile (Variables|Default|GetAuswahl) :Delta -1) {H})
        (:Right (CallFunction|HmWechsel :Zeile (Variables|Default|GetAuswahl) :Delta 1) {H})
        (:Invalid {U})))))"""
def _maus_kette():
    faelle = [("Z1Pl", ["(CallFunction|HmWaehle :Zeile 1)", "(CallFunction|HmWechsel :Zeile 1 :Delta -1)"]),
              ("Z1Pr", ["(CallFunction|HmWaehle :Zeile 1)", "(CallFunction|HmWechsel :Zeile 1 :Delta 1)"]),
              ("Z2Pl", ["(CallFunction|HmWaehle :Zeile 2)", "(CallFunction|HmWechsel :Zeile 2 :Delta -1)"]),
              ("Z2Pr", ["(CallFunction|HmWaehle :Zeile 2)", "(CallFunction|HmWechsel :Zeile 2 :Delta 1)"]),
              ("Z0", ["(CallFunction|HmWaehle :Zeile 0)"]), ("Z1", ["(CallFunction|HmWaehle :Zeile 1)"]), ("Z2", ["(CallFunction|HmWaehle :Zeile 2)"])]
    NL = chr(10)
    code = ""
    for i, (w, body) in enumerate(reversed(faelle)):
        kopf = "(elif" if i < len(faelle) - 1 else "(if"
        code = kopf + f" (Widget|IsHovered ({VN}{w}))" + NL + "    " + (NL + "    ").join(body) + ((NL + "    " + code) if code else "") + ")"
    return code


NW_MAUS = "(fn OnMouseButtonDown (MyGeometry MouseEvent)" + chr(10) + "  " + _maus_kette() + chr(10) + "  " + H + ")"
NW_EG = f"""(event Custom|KlickAnlegen
  (CallFunction|HmHinein))

(event Custom|KlickZurueck
  (CallFunction|HmZurueck))

(event UserInterface|EventDestruct
  (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Collapsed"))

(event UserInterface|EventConstruct
  (Variables|Default|SetLobby (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass {LOB}) 0))
  (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Collapsed")
  (Button|Event|BindEventtoOnClicked :self ({VN}KnopfAnlegen))
  (Button|Event|BindEventtoOnClicked :self ({VN}KnopfZurueck))
  (if (== (Variables|Default|GetModus) 0)
    (Variables|Default|SetReise 1)
    (Variables|Default|SetWer 1)
    (Variables|Default|SetAuswahl 0)
    (Widget|SetKeyboardFocus ({VN}Eingabe))
    (else
      (Widget|SetKeyboardFocus self)))
  (CallFunction|HmPruefen)
  (Class|WBPAshWindowFrame|Oeffnen :self ({VN}ListeRahmen))
  (Class|WBPAshWindowFrame|Oeffnen :self ({VN}DetailRahmen)))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (if (not (Widget|HasAnyUserFocusedDescendants self))
    (Widget|SetKeyboardFocus self))
  (if (not (Utilities|String|EqualExactly(String) (Variables|Default|GetLetzterName) {NW_NAME}))
    (CallFunction|HmPruefen)))"""

if ABSCHNITT_HM == "neuewelt_logik":
    b = unreal.load_asset(P_NW)
    for gn_alt in ("EventGraph", "OnKeyDown", "OnMouseButtonDown", "HmErkunden"):
        if gn_alt in bt_dsl.graphs(b) and (not ARG_HM or gn_alt == "HmErkunden"):
            if gn_alt == "HmErkunden":
                BT.remove_function_graph(b, gn_alt)
            else:
                leeren(bt_dsl.graphs(b)[gn_alt])
    bt_dsl.ensure_vars(b, [("NeuId", "string", {})])
    BT.compile_blueprint(b, True)
    for name, (params, code) in NW_FN.items():
        bt_dsl.ensure_fn(b, name, [(p[0], p[1]) for p in params])
    BT.compile_blueprint(b, True)
    MUSS = {"HmZeigen": ("SetText",), "HmDetail": ("SetText",), "HmPruefen": ("ParseIntoArray",), "HmWechsel": ("%",), "HmHinein": ("CreateModifySave", "SaveGameToSlot")}
    nur = ARG_HM or None
    for name, (params, code) in NW_FN.items():
        if nur and name not in nur:
            continue
        try:
            dsl = bt_dsl.write_fn(b, name, [(p[0], p[1]) for p in params], code, muss=MUSS.get(name, ()))
            print(TAG, "Funktion", name, "Zeilen", len(dsl.splitlines()))
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:600])
    if not nur:
        BT.compile_blueprint(b, True)
        schreiben(graph_neu(b, "OnKeyDown"), NW_OBEN)
        schreiben(graph_neu(b, "OnMouseButtonDown"), NW_MAUS)
        BT.compile_blueprint(b, True)
        eg = BT.get_graph(b, "EventGraph")
        leeren(eg)
        try:
            schreiben(eg, NW_EG)
        except RuntimeError as e:
            if "Event Dispatcher pin is not connected" not in str(e):
                raise
        knopf_delegaten(eg, {"GetKnopfAnlegen": "KlickAnlegen", "GetKnopfZurueck": "KlickZurueck"})
    meine.append(P_NW)
    print(TAG, "Status", kompilieren(P_NW))
    unreal.get_default_object(b.generated_class()).set_editor_property("is_focusable", True)
    kompilieren(P_NW)
    speichern()


if ABSCHNITT_HM == "neuewelt_probe":   # eine Funktion direkt schreiben und die echte Fehlermeldung zeigen: <Name>
    b = unreal.load_asset(P_NW)
    name, (params, code) = ARG_HM[0], NW_FN[ARG_HM[0]]
    g = bt_dsl.ensure_fn(b, name, [(p[0], p[1]) for p in params])
    for k in BT.find_nodes(g, ""):
        if "FunctionEntry" not in k.get_name() and "FunctionResult" not in k.get_name():
            BT.delete_node(k)
    try:
        r = BT.write_graph_dsl(g, code)
        print(TAG, "write ->", str(r)[:300])
    except Exception as e:  # noqa: BLE001
        print(TAG, "FEHLER", str(e)[:1500])
    print(TAG, str(BT.read_graph_dsl(g))[:1500])
