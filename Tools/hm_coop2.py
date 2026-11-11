# Aufgabe 6, Teil 2: Logik der Koop-Seite. Wird von hm_coop.py per exec geladen (teilt dessen Globals). Abschnitte: coop_logik | coop_events
def _durch(lw, body):   # Schleife über die Kinder einer Liste, nur WorldRow-Zeilen; body nutzt r
    return f"""(for i (range (Widget|Panel|GetChildrenCount {lw}))
    (bind r (Utilities|Casting|CastToWBP_AshWorldRow :Object (Widget|Panel|GetChildAt {lw} i))
      (:then
        {body})
      (:CastFailed)))"""


def _rec(r):
    return f"(Class|WBPAshWorldRow|GetRec :self {r})"


_GEWAEHLT = '(and (not (Utilities|String|IsEmpty (Variables|Default|GetHmRec))) (Utilities|String|EqualExactly(String) {rec} (Variables|Default|GetHmRec)))'
_SETZE_REC = "(if (Widget|IsHovered r) (Variables|Default|SetHmRec {rec}))"
_ZUSTAND = "(Class|WBPAshWorldRow|HmKoopZustand :self r :Wahl {g})"

CP_WAEHLE = f"""(fn HmWaehle ()
  ; Klick: die Zeile unter der Maus (offene Welten oder Einladungen) wird gewählt
  (bind lw ({VCP}Welten))
  (bind le ({VCP}Einladungen))
  {_durch("lw", _SETZE_REC.format(rec=_rec("r")))}
  {_durch("le", _SETZE_REC.format(rec=_rec("r")))}
  (CallFunction|HmZustaende))"""

CP_ZUSTAENDE = f"""(fn HmZustaende ()
  ; alle Zeilen ziehen den Auswahl-Rand nach, rechts steht die gewählte Welt
  (bind lw ({VCP}Welten))
  (bind le ({VCP}Einladungen))
  {_durch("lw", _ZUSTAND.format(g=_GEWAEHLT.format(rec=_rec("r"))))}
  {_durch("le", _ZUSTAND.format(g=_GEWAEHLT.format(rec=_rec("r"))))}
  (CallFunction|HmDetail))"""

CP_TESTWAHL = f"""(fn HmTestWahl (Satz)
  ; nur für Prüfungen: eine Zeile über ihren Satz wählen (statt Mausklick)
  (Variables|Default|SetHmRec Satz)
  (CallFunction|HmZustaende))"""

CP_DETAIL = f"""(fn HmDetail ()
  ; rechtes Fenster „Join“ aus der gewählten Zeile; Reise-Regel 0 alles, 1 Ausrüstung und Können, 2 nur Welt-Charaktere
  (CallFunction|HmPruefeWahl)
  (if (Utilities|String|IsEmpty (Variables|Default|GetHmRec))
    (Widget|SetVisibility ({VCP}JLeer) "HitTestInvisible")
    (Widget|SetVisibility ({VCP}JDaten) "Collapsed")
    {GESPERRT(VCP, "KnopfStart")}
    (else
      (bind rec (Variables|Default|GetHmRec))
      (bind regel {ganz(FELD("rec", 4))})
      (bind bt ({BFL}Beitritt :Regel regel))
      (bind bleibt ({BFL}Kuerzen :Liste {FELD("bt", 0)}))
      (Widget|SetVisibility ({VCP}JLeer) "Collapsed")
      (Widget|SetVisibility ({VCP}JDaten) "SelfHitTestInvisible")
      {FREI(VCP, "KnopfStart")}
      (Widget|SetText(Text) ({VCP}JName) {AUS(FELD("rec", 0))})
      (if (Utilities|String|EqualExactly(String) {FELD("rec", 5)} "i")
        (Widget|SetText(Text) ({VCP}JZeile) {FMT("hm.c.row_inv", FELD("rec", 1), FELD("rec", 2), FELD("rec", 3))})
        (else
          (Widget|SetText(Text) ({VCP}JZeile) {FMT("hm.c.row_line", FELD("rec", 1), FELD("rec", 2), FELD("rec", 3))})))
      (Widget|SetText(Text) ({VCP}JW1) {reise_text("regel")})
      (Widget|SetText(Text) ({VCP}KnopfStartText) {FMT("hm.c.join_as", CHAR)})
      (Variables|Default|SetHmWarn "")
      (Widget|SetVisibility ({VCP}JWarn) "Collapsed")
      (if (== regel 2)
        (Widget|SetVisibility ({VCP}JW2Zeile) "Collapsed")
        (Widget|SetVisibility ({VCP}JW3Zeile) "Collapsed")
        (Widget|SetVisibility ({VCP}JSatz) "HitTestInvisible")
        (if (Utilities|String|IsEmpty {FELD("rec", 6)})
          (Widget|SetText(Text) ({VCP}JSatz) {FMT("hm.c.fresh")})
          (else
            (Widget|SetText(Text) ({VCP}JSatz) {FMT("hm.c.yours", FELD("rec", 6))})))
        (else
          (Widget|SetVisibility ({VCP}JSatz) "Collapsed")
          (Widget|SetVisibility ({VCP}JW2Zeile) "SelfHitTestInvisible")
          (Widget|SetVisibility ({VCP}JW3Zeile) "SelfHitTestInvisible")
          (if (== regel 0)
            (Widget|SetText(Text) ({VCP}JW2) {FMT("hm.c.you_bring_all")})
            (else
              (Widget|SetText(Text) ({VCP}JW2) {FMT("hm.c.you_bring_gear")})))
          (Widget|SetText(Text) ({VCP}JW3Label) {FMT("hm.c.stays", FELD("bt", 1))})
          (if (Utilities|String|IsEmpty bleibt)
            (Widget|SetText(Text) ({VCP}JW3) {FMT("hm.c.stays_none")})
            (else
              (Widget|SetText(Text) ({VCP}JW3) {AUS("bleibt")})
              (bind warn {FMT("hm.c.warn", "bleibt", FELD("bt", 1))})
              (Widget|SetText(Text) ({VCP}JWarn) warn)
              (Variables|Default|SetHmWarn (Utilities|String|ToString(Text) warn))
              (Widget|SetVisibility ({VCP}JWarn) "HitTestInvisible"))))))))"""

CP_BEITRETEN = f"""(fn HmBeitreten ()
  ; Hauptknopf: bleibt etwas zurück, zuerst die Rückfrage, sonst gleich beitreten
  (if (not (Utilities|String|IsEmpty (Variables|Default|GetHmRec)))
    (if (not (Utilities|String|IsEmpty (Variables|Default|GetHmWarn)))
      (Widget|SetText(Text) ({VCP}FrageText) {AUS("(Variables|Default|GetHmWarn)")})
      (Widget|SetVisibility ({VCP}Rueckfrage) "Visible")
      (Class|WBPAshWindowFrame|Oeffnen :self ({VCP}FrageRahmen))
      (else
        (CallFunction|HmGehe)))))"""

_BEI = "(if (Utilities|String|EqualExactly(String) {rec} rec) (Class|BPCLobbyComponent|JoinToSession (Class|BFLLobby|GetLobbyComponent (Game|GetPlayerController 0)) (Class|WBPAshWorldRow|GetErgebnis :self r)))"
CP_GEHE = f"""(fn HmGehe ()
  ; beitreten: die Zeile mit dem gewählten Satz suchen, ihre Sitzung betreten. Prüf-Zeilen (Art t) betreten nichts.
  (Widget|SetVisibility ({VCP}Rueckfrage) "Collapsed")
  (bind rec (Variables|Default|GetHmRec))
  (if (Utilities|String|EqualExactly(String) {FELD("rec", 5)} "t")
    (Development|PrintString (Utilities|String|Append "Hauptmenue: Test-Beitritt zu " {FELD("rec", 0)}))
    (else
      (bind lw ({VCP}Welten))
      (bind le ({VCP}Einladungen))
      {_durch("lw", _BEI.format(rec=_rec("r")))}
      {_durch("le", _BEI.format(rec=_rec("r")))})))"""

_GLEICH = "(if (Utilities|String|EqualExactly(String) {rec} (Variables|Default|GetHmRec)) (Variables|Default|SetHmGef true))"
CP_PRUEFE = f"""(fn HmPruefeWahl ()
  ; die gewählte Welt muss noch in einer der Listen stehen (die Suche baut sie neu), sonst gilt nichts als gewählt
  (Variables|Default|SetHmGef false)
  (bind lw ({VCP}Welten))
  (bind le ({VCP}Einladungen))
  {_durch("lw", _GLEICH.format(rec=_rec("r")))}
  {_durch("le", _GLEICH.format(rec=_rec("r")))}
  (if (not (Variables|Default|GetHmGef))
    (Variables|Default|SetHmRec "")))"""

CP_NEIN = f"""(fn HmNein ()
  (Widget|SetVisibility ({VCP}Rueckfrage) "Collapsed"))"""

CP_TEST = f"""(fn HmTest (S)
  ; nur für Prüfungen: Sätze (mit ~ getrennt) als Zeilen in „Open Worlds“ setzen
  (Variables|Default|SetHmRec "")
  (Widget|Panel|ClearChildren ({VCP}Welten))
  (bind teile {SPLIT("S", "~")})
  (for i (range (Utilities|Array|Length teile))
    (bind row (UserInterface|CreateWidget "{WRC}" (Widget|GetOwningPlayer)))
    (Class|WBPAshWorldRow|HmKoopSetzen :self row :NeuRec (Utilities|Array|Get(acopy) teile i))
    (Widget|Panel|AddChild ({VCP}Welten) row))
  (CallFunction|HmDetail))"""

CP_KEY = f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (bind name (Utilities|String|ToString(Text) (Input|Key|GetKeyDisplayName (Input|KeyEvent|GetKey InKeyEvent))))
  (if (Utilities|String|EqualExactly(String) name "Q")
    (CallFunction|ReiterZeigen :Nr (select (== (Variables|Default|GetTab) 0) 2 (- (Variables|Default|GetTab) 1)))
    {H}
    (elif (Utilities|String|EqualExactly(String) name "E")
      (CallFunction|ReiterZeigen :Nr (select (== (Variables|Default|GetTab) 2) 0 (+ (Variables|Default|GetTab) 1)))
      {H}
      (elif (Utilities|String|EqualExactly(String) name "R")
        (CallFunction|Suchen)
        {H}
        (else
          (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
            (:Back
              (if (Widget|IsVisible ({VCP}Rueckfrage))
                (CallFunction|HmNein)
                (else
                  (Widget|RemovefromParent self)))
              {H})
            (:Accept
              (if (Widget|IsVisible ({VCP}Rueckfrage))
                (CallFunction|HmGehe)
                (else
                  (CallFunction|HmBeitreten)))
              {H})
            (:Invalid {U})))))))"""

CP_MAUS = f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (Widget|IsVisible ({VCP}Rueckfrage))
    {U}
    (else
      (if (Widget|IsHovered ({VCP}C0))
        (CallFunction|ReiterZeigen :Nr 0)
        (elif (Widget|IsHovered ({VCP}C1))
          (CallFunction|ReiterZeigen :Nr 1)
          (elif (Widget|IsHovered ({VCP}C2))
            (CallFunction|ReiterZeigen :Nr 2)
            (else
              (CallFunction|HmWaehle)))))
      {H})))"""

CP_FN = {"HmPruefeWahl": ([], CP_PRUEFE), "HmWaehle": ([], CP_WAEHLE), "HmZustaende": ([], CP_ZUSTAENDE), "HmTestWahl": ([("Satz", "string")], CP_TESTWAHL), "HmDetail": ([], CP_DETAIL), "HmBeitreten": ([], CP_BEITRETEN), "HmGehe": ([], CP_GEHE), "HmNein": ([], CP_NEIN),
         "HmTest": ([("S", "string")], CP_TEST)}

if ABSCHNITT_HM == "coop_logik":
    b = unreal.load_asset(P_CP)
    bt_dsl.ensure_vars(b, [("HmGef", "bool", {})])
    for name, (params, code) in CP_FN.items():
        bt_dsl.ensure_fn(b, name, params)
    BT.compile_blueprint(b, True)
    MUSS = {"HmWaehle": ("GetRec",), "HmZustaende": ("HmKoopZustand",), "HmDetail": ("Beitritt", "Kuerzen"), "HmGehe": ("JoinToSession",), "HmBeitreten": ("Oeffnen",)}
    for name, (params, code) in CP_FN.items():
        if ARG_HM and name not in ARG_HM:
            continue
        try:
            dsl = bt_dsl.write_fn(b, name, params, code, muss=MUSS.get(name, ()))
            print(TAG, "Funktion", name, "Zeilen", len(dsl.splitlines()))
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:900])
    if not ARG_HM:
        BT.compile_blueprint(b, True)
        schreiben(graph_neu(b, "OnKeyDown"), CP_KEY)
        schreiben(graph_neu(b, "OnMouseButtonDown"), CP_MAUS)
    meine.append(P_CP)
    print(TAG, "Status", kompilieren(P_CP))
    speichern()


def _knoten(eg, tail):
    """Knoten des Graphen, deren Kennung auf tail endet: Liste (Knoten, Info)."""
    ns = BT.find_nodes(eg, "")
    infos = BT.get_node_infos(ns)
    return [(n, i) for n, i in zip(ns, infos) if str(i.type_id).endswith(tail)]


if ABSCHNITT_HM == "coop_events":   # alte Klick-Ereignisse auf die neuen Funktionen umhängen (nur 3 Knoten, EventGraph bleibt sonst unberührt)
    b = unreal.load_asset(P_CP)
    eg = BT.get_graph(b, "EventGraph")
    for ev, alt, neu in (("KlickStart", "LagerAuf", "HmBeitreten"), ("KlickEinladen", "Einladen", "HmGehe"), ("KlickStand", "StandWaehlen", "HmNein")):
        evn = _knoten(eg, "|" + ev)
        alte = [x for x in _knoten(eg, "|" + alt) if "AddEvent" not in str(x[1].type_id)]
        if not evn:
            print(TAG, "Ereignis fehlt", ev)
            continue
        if not alte:
            print(TAG, "Aufruf fehlt (schon umgehängt?)", alt)
            continue
        then = next(p for p in evn[0][1].output_pins if str(p.name) == "then")
        for n, _ in alte:
            BT.delete_node(n)
        neuk = BT.get_node_infos([BT.create_node(eg, f"CallFunction|{neu}", unreal.IntPoint(-1200, 300 + 40 * len(ev)))])[0]
        ein = next(p for p in neuk.input_pins if str(p.name) in ("execute", "exec"))
        BT.connect_pins(then.pin_id, ein.pin_id)
        print(TAG, "umgehängt", ev, alt, "->", neu)
    meine.append(P_CP)
    print(TAG, "Status", kompilieren(P_CP))
    speichern()
