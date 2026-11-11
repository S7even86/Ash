# Bausteine für die Listen-Seiten (Worlds, Backups, Characters) und ihre Zeilen. Wird von hm_menue.py per exec geladen
# (teilt dessen Globals: add, slot, text, knopf, reg, w_, BT, bt_dsl, ...).
FRAME_C = f"{bp_pfad(P_FRAME)}_C"
BFL = "Class|BFLAshMenuDaten|"
TABLE = f'"{ST_ID}"'


def FMT(key, a0='""', a1='""', a2='""', a3='""'):
    return f'({BFL}Fmt :Key "{key}" :A0 {a0} :A1 {a1} :A2 {a2} :A3 {a3})'


def SPLIT(s, trenner):
    return f'(Utilities|String|ParseIntoArray {s} "{trenner}" {"true" if trenner == "~" else "false"})'


def FELD(rec, i):   # i-tes Feld eines Datensatzes (Felder mit ;)
    return f"(Utilities|Array|Get(acopy) {SPLIT(rec, ';')} {i})"


def AUS(s):   # Zeichenkette -> Text
    return f"(Utilities|Text|ToText(String) {s})"


def GESPERRT(V, btn):
    """DSL: Hauptknopf gesperrt = sichtbar, aber gedimmt, Beschriftung hell (nie ein leerer dunkler Kasten)."""
    return (f'(Widget|SetVisibility ({V}{btn}) "Visible")' + chr(10) + f'(Widget|SetIsEnabled ({V}{btn}) false)' + chr(10) + f'(Widget|SetRenderOpacity ({V}{btn}) 0.5)' + chr(10) +
            f'(Class|Text|SetColorandOpacity :self ({V}{btn}Text) :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor "{lc("#FFFFFF")}" :ColorUseRule "UseColor_Specified"))')


def FREI(V, btn):
    return (f'(Widget|SetVisibility ({V}{btn}) "Visible")' + chr(10) + f'(Widget|SetIsEnabled ({V}{btn}) true)' + chr(10) + f'(Widget|SetRenderOpacity ({V}{btn}) 1.0)' + chr(10) +
            f'(Class|Text|SetColorandOpacity :self ({V}{btn}Text) :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor "{lc(G_HAUPT[4])}" :ColorUseRule "UseColor_Specified"))')


def hknopf(bp, name, parent, key, haupt=False):
    """Knopf der neuen Seiten: nur Klicken (kein Tasten-Kästchen), Größe nach Plan, nicht fokussierbar."""
    k = knopf(bp, name, parent, "", None, haupt)
    g = G_HAUPT if haupt else G_KNOPF
    t = w_(bp, name + "Text")
    text(t, "", hfont(g), lin(g[4]), upper=True)
    t.set_editor_property("text", st(key))
    k.set_editor_property("is_focusable", False)
    return k


def htext(bp, name, parent, g, t="", upper=False, wrap=False, farbe=None, shadow=None):
    w = add(bp, C["TextBlock"], name, parent)
    text(w, t, hfont(g), lin(farbe or g[4]), upper=upper, wrap=wrap, shadow=shadow)
    return w


def hwert(bp, parent, name, label_key=None):
    """Wertzeile der Zusatzinfo (klein, grau): Beschriftung links, Wert rechts."""
    h = add(bp, C["HorizontalBox"], name + "Zeile", parent)
    slot(h, pad=(0, 5, 0, 0), h="FILL")
    l = htext(bp, name + "Label", name + "Zeile", G_INFO)
    if label_key:
        l.set_editor_property("text", st(label_key))
    slot(l, fill=True)
    return htext(bp, name, name + "Zeile", G_WERT)


def variablen(bp, namen):
    antwort = reg("GetWidgets", widgetBlueprint=ref(bp_pfad(bp)))
    if isinstance(antwort, dict):
        antwort = antwort.get("widgets") or antwort.get("returnValue", {}).get("widgets") or []
    ist_var = {w.get("widgetName"): bool(w.get("bIsVariable")) for w in antwort}
    n = 0
    for nm in namen:
        if not ist_var.get(nm, False):
            reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{nm}"), bIsVariable=True)
            n += 1
    return n


def zeilen_widget(bp, marke=True):
    """Eine Listen-Zeile (Muster WBP_AshSaveRow): Name, Info, Marke rechts; gewählt Goldrahmen."""
    neues_wbp(bp)
    ab = add(bp, C["Border"], "Abstand")
    ab.set_editor_property("background", brush(tint=lin("#000000", 0.0)))
    ab.set_editor_property("padding", unreal.Margin(0, 0, 0, 6))
    vis(ab, "SELF_HIT_TEST_INVISIBLE")
    r = add(bp, C["Overlay"], "Rahmen", "Abstand")
    vis(r, "VISIBLE")
    for n, tint, ol in (("GrundNormal", lin("#121216", 0.5), (1, lin("#FFFFFF", 0.08))),
                        ("GrundWahl", lin("#D9A84A", 0.08), (1, lin("#D9A84A")))):
        i = add(bp, C["Image"], n, "Rahmen")
        image(i, brush(draw="ROUNDED_BOX", tint=tint, outline=ol))
        slot(i, h="FILL", v="FILL")
        vis(i, "HIT_TEST_INVISIBLE")
    w_(bp, "GrundWahl").set_editor_property("render_opacity", 0.0)
    z = add(bp, C["HorizontalBox"], "Zeile", "Rahmen")
    slot(z, pad=(14, 10, 14, 10), h="FILL", v="CENTER")
    vis(z, "HIT_TEST_INVISIBLE")
    tx = add(bp, C["VerticalBox"], "Texte", "Zeile")
    slot(tx, fill=True, v="CENTER")
    nm = htext(bp, "Name", "Texte", G_ZEILENNAME)
    nm.set_editor_property("text_overflow_policy", unreal.TextOverflowPolicy.ELLIPSIS)
    inf = htext(bp, "Info", "Texte", G_INFO)
    inf.set_editor_property("text_overflow_policy", unreal.TextOverflowPolicy.ELLIPSIS)
    namen = ["GrundWahl", "Name", "Info"]
    if marke:
        mk = htext(bp, "Marke", "Zeile", G_MARKE, upper=True)
        slot(mk, pad=(12, 0, 0, 0), v="CENTER")
        namen.append("Marke")
    print(TAG, "Zeilen-Variablen neu:", variablen(bp, namen))
    variable(bp, "Rec", "string")
    variable(bp, "Gewaehlt", "bool")
    variable(bp, "Alpha", "float")
    return unreal.load_asset(bp)


def row_zustand_code():
    """HmZustand: Gewählt setzen; der Goldrand (GrundWahl) ist sonst eingeklappt, weil ein Rundkasten-Rand die Deckkraft 0 nicht mitmacht."""
    return """(fn HmZustand (Wahl)
  (Variables|Default|SetGewaehlt Wahl)
  (if Wahl
    (Widget|SetVisibility (Variables|Default|GetGrundWahlRef) "HitTestInvisible")))"""


def row_tick_code(cls):
    return f"""(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind ziel (select (Variables|Default|GetGewaehlt) 1.0 0.0))
  (if (!= (Variables|Default|GetAlpha) ziel)
    (Variables|Default|SetAlpha (Math|Interpolation|FInterptoConstant (Variables|Default|GetAlpha) ziel InDeltaTime 6.666667))
    (Widget|SetRenderOpacity (Variables|{cls}|GetGrundWahl) (Variables|Default|GetAlpha))
    (if (<= (Variables|Default|GetAlpha) 0.0)
      (Widget|SetVisibility (Variables|{cls}|GetGrundWahl) "Collapsed"))))"""


def zeilen_logik(bp, setzen_code):
    """Zustand + Setzen(NeuRec) + Tick-Übergang; setzen_code = DSL-Text der Funktion Setzen."""
    cls = bp.rsplit("/", 1)[1]
    b = unreal.load_asset(bp)
    bt_dsl.write_fn(b, "HmZustand", [("Wahl", "bool")], row_zustand_code().replace("(Variables|Default|GetGrundWahlRef)", f"(Variables|{cls}|GetGrundWahl)"))
    bt_dsl.write_fn(b, "HmSetzen", [("NeuRec", "string")], setzen_code)
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, row_tick_code(cls))
    vis(w_(bp, "GrundWahl"), "COLLAPSED")
    meine.append(bp)
    return kompilieren(bp)


def listen_seite(bp, links, rechts, neu_knopf, wert_namen, knoepfe, leer_key, bild=True, frage_titel="hm.cancel"):
    """Seite aus zwei Rahmen (Liste links, Einzelheiten rechts) in der mittigen 16:9-Fläche.
    wert_namen = [(Name, Label-Schlüssel oder None)], knoepfe = [(Name, Schlüssel, haupt)] (links nach rechts)."""
    neues_wbp(bp)
    add(bp, C["Overlay"], "Wurzel")
    ab = add(bp, C["Image"], "Abdunklung", "Wurzel")
    image(ab, brush(tint=lin("#08080A", 0.80)))
    slot(ab, h="FILL", v="FILL")
    sbx = add(bp, C["SizeBox"], "Mitte169", "Wurzel")
    sbx.set_width_override(1920.0)
    slot(sbx, h="CENTER", v="FILL")
    add(bp, C["Overlay"], "Mitte169O", "Mitte169")
    lr = add(bp, FRAME_C, "ListeRahmen", "Mitte169O")
    slot(lr, pad=(96, 130, 864, 108), h="FILL", v="FILL")
    lr.set_editor_property("Titel", st(links))
    dr = add(bp, FRAME_C, "DetailRahmen", "Mitte169O")
    slot(dr, pad=(1094, 130, 96, 108), h="FILL", v="FILL")
    dr.set_editor_property("Titel", st(rechts))
    for host, inhalt in (("ListeRahmen", "ListeInhalt"), ("DetailRahmen", "DetailInhalt")):
        if not w_(bp, inhalt):
            reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.{host}"),
                slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName=inhalt)
    sb = add(bp, C["ScrollBox"], "Liste", "ListeInhalt")
    slot(sb, fill=True, h="FILL")
    leer = htext(bp, "Leer", "ListeInhalt", G_WERT, wrap=True)
    leer.set_editor_property("text", st(leer_key))
    vis(leer, "COLLAPSED")
    reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.Leer"),
        newParent=ref(f"{bp_pfad(bp)}:WidgetTree.ListeInhalt"), childIndex=0)       # der Leer-Satz steht oben in der Liste
    lk = add(bp, C["HorizontalBox"], "ListeKnoepfe", "ListeInhalt")
    slot(lk, pad=(0, 17, 0, 0), h="LEFT")
    if neu_knopf:
        hknopf(bp, "KnopfNeu", "ListeKnoepfe", neu_knopf)
    dd = add(bp, C["VerticalBox"], "DetailDaten", "DetailInhalt")
    slot(dd, fill=True, h="FILL")
    if bild:
        bb = add(bp, C["SizeBox"], "BildBox", "DetailDaten")
        bb.set_height_override(330)
        bd = add(bp, C["Border"], "Bild", "BildBox")
        bd.set_editor_property("background", brush(res=f"{MENUS}/T_AshMenu_Siegelbild"))
        bd.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
        rb = add(bp, C["Image"], "BildRand", "Bild")
        image(rb, brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.0), outline=(1, lin("#FFFFFF", 0.15))))
        slot(rb, h="FILL", v="FILL")
    dn = htext(bp, "DName", "DetailDaten", G_NAME, upper=True, shadow=SCHATTEN, wrap=True)   # lange Namen brechen um statt über den Rahmen zu laufen
    slot(dn, pad=(0, 14, 0, 0), h="FILL")
    dz = htext(bp, "DZeile", "DetailDaten", G_INFO)
    slot(dz, pad=(0, 4, 0, 8))
    for n, lk_key in wert_namen:
        hwert(bp, "DetailDaten", n, lk_key)
    kn = add(bp, C["HorizontalBox"], "Knoepfe", "DetailInhalt")
    slot(kn, pad=(0, 17, 0, 0), h="RIGHT")
    for j, (n, key, haupt) in enumerate(knoepfe):
        k = hknopf(bp, n, "Knoepfe", key or "hm.back", haupt)
        slot(k, pad=(0 if j == 0 else 8, 0, 0, 0))
    rf = add(bp, C["Border"], "Rueckfrage", "Wurzel")
    rf.set_editor_property("background", brush(tint=lin("#000000", 0.55)))
    rf.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    rf.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    slot(rf, h="FILL", v="FILL")
    vis(rf, "COLLAPSED")
    fb = add(bp, C["SizeBox"], "FrageBreite", "Rueckfrage")
    fb.set_width_override(440)
    fr = add(bp, FRAME_C, "FrageRahmen", "FrageBreite")
    fr.set_editor_property("Titel", st(frage_titel))
    if not w_(bp, "FrageInhalt"):
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.FrageRahmen"),
            slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName="FrageInhalt")
    htext(bp, "FrageText", "FrageInhalt", G_EINST, wrap=True)
    fk = add(bp, C["HorizontalBox"], "FrageKnoepfe", "FrageInhalt")
    slot(fk, pad=(0, 17, 0, 0), h="RIGHT")
    hknopf(bp, "FrageNein", "FrageKnoepfe", "hm.back")
    slot(hknopf(bp, "FrageJa", "FrageKnoepfe", "hm.yes", True), pad=(8, 0, 0, 0))
    namen = (["Liste", "Leer", "DetailDaten", "DName", "DZeile", "Knoepfe", "Rueckfrage", "FrageRahmen", "FrageText", "FrageJa", "FrageNein",
              "ListeRahmen", "DetailRahmen"] + [n for n, _ in wert_namen] + [n + "Label" for n, _ in wert_namen] + [n for n, _, _ in knoepfe] +
             [n + "Text" for n, _, _ in knoepfe] + (["KnopfNeu"] if neu_knopf else []) + (["Bild"] if bild else []))
    print(TAG, "Variablen neu gesetzt:", variablen(bp, namen))
    variable(bp, "Auswahl", "int")
    b = unreal.load_asset(bp)
    bt_dsl.ensure_vars(b, [("Recs", "string", {"container": "ARRAY"}), ("Lobby", unreal.load_asset(LOBBY).generated_class(), {}),
                           ("Ueberdeckt", "bool", {}), ("Unter", unreal.UserWidget.static_class(), {})])
    meine.append(bp)
    return b


# ---------- gemeinsame Logik der Listen-Seiten (Vorlagen nach S_ZEIGEN, S_SCHRITT, S_KEY, S_MAUS aus u4b_menue.py) ----------
def listen_logik(bp, rowc, rown, daten, knopf_events, extra_funktionen, aktion, back_code, detail_code, nur=None, setzen="HmSetzen", daten_code=None):
    """Schreibt HmFuellen, HmZeigen, HmSchritt, HmDetail, HmAktion, OnKeyDown, OnMouseButtonDown und den EventGraph.
    daten = DSL-Ausdruck mit den Datensätzen (Zeichenkette, ~-getrennt); rowc = Klassenpfad der Zeile (_C), rown = Klassenname ohne Unterstrich
    (WBPAshSaveRow); knopf_events = {Knopfname: (Ereignisname, DSL-Code)}; extra_funktionen = [(Name, Parameter, Code)];
    aktion = Code der Funktion HmAktion (Enter); back_code = Code, wenn Esc/Zurück gedrückt (ohne offene Rückfrage); detail_code = Funktion HmDetail."""
    V = f"Variables|{bp.rsplit('/', 1)[1]}|Get"
    cls = bp.rsplit("/", 1)[1]
    b = unreal.load_asset(bp)
    R = "(Variables|Default|GetRecs)"
    bt_dsl.ensure_vars(b, [("Ueberdeckt", "bool", {}), ("Unter", unreal.UserWidget.static_class(), {})])
    for gn_alt in ("EventGraph", "OnKeyDown", "OnMouseButtonDown"):   # kaputte Reste mit Verweisen auf fehlende Funktionen blockieren sonst jedes Kompilieren
        if not nur and gn_alt in bt_dsl.graphs(b):   # mit nur=… bleiben die Ereignisse stehen (sie werden dann nicht neu geschrieben, 11.11.)
            leeren(bt_dsl.graphs(b)[gn_alt])
    BT.compile_blueprint(b, True)
    fn = {
        "HmFuellen": ([], f"""(fn HmFuellen ()
  (bind liste ({V}Liste))
  (Widget|Panel|ClearChildren liste)
  (for i (range (Utilities|Array|Length {R}))
    (bind row (UserInterface|CreateWidget "{rowc}" (Widget|GetOwningPlayer)))
    (Class|{rown}|{setzen} :self row :NeuRec (Utilities|Array|Get(acopy) {R} i))
    (Widget|Panel|AddChild liste row)))"""),
        "HmDaten": ([], daten_code or f"""(fn HmDaten ()
  (Variables|Default|SetRecs {SPLIT(daten, "~")}))"""),
        "HmNeuLaden": ([], """(fn HmNeuLaden ()
  ; nach einer Unterseite (New World, …): wieder sichtbar, Daten neu holen, Liste neu bauen
  (Widget|SetRenderOpacity self 1.0)
  (CallFunction|HmDaten)
  (CallFunction|HmFuellen)
  (Variables|Default|SetAuswahl 0)
  (CallFunction|HmZeigen))"""),
        "HmTest": ([("S", "string")], f"""(fn HmTest (S)
  ; nur für Prüfungen: Datensätze (mit ~ getrennt) setzen und die Liste neu bauen
  (Variables|Default|SetRecs {SPLIT("S", "~")})
  (Variables|Default|SetAuswahl 0)
  (CallFunction|HmFuellen)
  (CallFunction|HmZeigen))"""),
        "HmZeigen": ([], f"""(fn HmZeigen ()
  (bind liste ({V}Liste))
  (for i (range (Utilities|Array|Length {R}))
    (bind r (Utilities|Casting|CastTo{cls_row(rowc)} :Object (Widget|Panel|GetChildAt liste i))
      (:then
        (Class|{rown}|HmZustand :self r :Wahl (== i (Variables|Default|GetAuswahl))))
      (:CastFailed)))
  (CallFunction|HmDetail))"""),
        "HmSchritt": ([("Richtung", "int")], f"""(fn HmSchritt (Richtung)
  (bind n (Utilities|Array|Length {R}))
  (if (> n 0)
    (Variables|Default|SetAuswahl (Math|Integer|Clamp(Integer) (+ (Variables|Default|GetAuswahl) Richtung) 0 (- n 1)))
    (CallFunction|HmZeigen)
    (Widget|ScrollWidgetIntoView ({V}Liste) (Widget|Panel|GetChildAt ({V}Liste) (Variables|Default|GetAuswahl)))))"""),
        "HmDetail": ([], detail_code),
        "HmAktion": ([], aktion),
        "HmZurueck": ([], f"""(fn HmZurueck ()
  (if (Widget|IsVisible ({V}Rueckfrage))
    (Widget|SetVisibility ({V}Rueckfrage) "Collapsed")
    (else
      {back_code})))"""),
    }
    for name, params, code in extra_funktionen:
        fn[name] = (params, code)
    for name, (params, code) in fn.items():   # erst alle Funktionen anlegen (leer), sonst findet die DSL Aufrufe auf spätere Funktionen nicht
        bt_dsl.ensure_fn(b, name, [(p[0], p[1]) for p in params])
    BT.compile_blueprint(b, True)
    MUSS = {"HmFuellen": ("ClearChildren", "CreateWidget", "AddChild"), "HmDaten": ("ParseIntoArray",), "HmZeigen": ("Zustand", "HmDetail"), "HmSchritt": ("Clamp",), "HmDetail": ("SetText",)}
    for name, (params, code) in fn.items():
        if nur and name not in nur:
            continue
        pp = [(p[0], p[1]) for p in params]
        dsl = bt_dsl.write_fn(b, name, pp, code, muss=MUSS.get(name, ()))
        print(TAG, "Funktion", name, "Zeilen", len(dsl.splitlines()))
        if nur:
            print(dsl)
    if nur:
        return "teil"
    BT.compile_blueprint(b, True)
    schreiben(graph_neu(b, "OnKeyDown"), f"""(fn OnKeyDown (MyGeometry InKeyEvent)
  (switch Utilities|FlowControl|Switch|SwitchonEUINavigationAction (Input|KeyEvent|GetKeyEventNavigationAction InKeyEvent)
    (:Accept
      (if (Widget|IsVisible ({V}Rueckfrage))
        (CallFunction|HmJa)
        (else
          (CallFunction|HmAktion)))
      {H})
    (:Back (CallFunction|HmZurueck) {H})
    (:Invalid
      (if (Widget|IsVisible ({V}Rueckfrage))
        {U}
        (else
          (switch Utilities|FlowControl|Switch|SwitchonEUINavigation (Input|KeyEvent|GetKeyEventNavigationDirection InKeyEvent)
            (:Up (CallFunction|HmSchritt :Richtung -1) {H})
            (:Down (CallFunction|HmSchritt :Richtung 1) {H})
            (:Invalid {U})))))))""")
    schreiben(graph_neu(b, "OnMouseButtonDown"), f"""(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (Widget|IsVisible ({V}Rueckfrage))
    {U}
    (else
      (bind liste ({V}Liste))
      (for i (range (Utilities|Array|Length {R}))
        (if (Widget|IsHovered (Widget|Panel|GetChildAt liste i))
          (Variables|Default|SetAuswahl i)
          (CallFunction|HmZeigen)))
      {H})))""")
    BT.compile_blueprint(b, True)
    events = dict(knopf_events)
    events["FrageJa"] = ("KlickJa", "(CallFunction|HmJa)")
    events["FrageNein"] = ("KlickNein", f'(Widget|SetVisibility ({V}Rueckfrage) "Collapsed")')
    eg_text = "\n\n".join(f"(event Custom|{ev}\n  {code})" for _, (ev, code) in events.items())
    binds = " ".join(f"(Button|Event|BindEventtoOnClicked :self ({V}{n}))" for n in events)
    eg_text += f"""

(event UserInterface|EventDestruct
  (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Collapsed"))

(event UserInterface|EventConstruct
  (Variables|Default|SetLobby (Utilities|Array|Get(acopy) (Widget|GetAllWidgetsOfClass {LOB}) 0))
  (Widget|SetVisibility (Class|WLobbyMenu|GetBackButton :self (Variables|Default|GetLobby)) "Collapsed")
  {binds}
  (Variables|Default|SetAuswahl 0)
  (CallFunction|HmDaten)
  (CallFunction|HmFuellen)
  (CallFunction|HmZeigen)
  (Class|WBPAshWindowFrame|Oeffnen :self ({V}ListeRahmen))
  (Class|WBPAshWindowFrame|Oeffnen :self ({V}DetailRahmen))
  (Widget|SetKeyboardFocus self))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (if (Variables|Default|GetUeberdeckt)
    (if (Utilities|String|EqualExactly(String) (Utilities|GetObjectName (Widget|GetParent (Variables|Default|GetUnter))) "None")
      (Variables|Default|SetUeberdeckt false)
      (CallFunction|HmNeuLaden)))
  (if (and (not (Variables|Default|GetUeberdeckt)) (not (Widget|HasAnyUserFocusedDescendants self)))
    (Widget|SetKeyboardFocus self)))"""
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    try:
        schreiben(eg, eg_text)
    except RuntimeError as e:
        if "Event Dispatcher pin is not connected" not in str(e):
            raise
    knopf_delegaten(eg, {"Get" + n: ev for n, (ev, _) in events.items()})
    kompilieren(bp)
    unreal.get_default_object(b.generated_class()).set_editor_property("is_focusable", True)
    return kompilieren(bp)


def cls_row(rowc):   # "/Game/.../WBP_AshSaveRow.WBP_AshSaveRow_C" -> "WBP_AshSaveRow"
    return rowc.rsplit(".", 1)[1][:-2]
