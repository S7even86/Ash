# Aufgabe 6: Join Co-op (Reise-Regel in der Zeile, rechts „Join“ mit Warn-Rückfrage). Wird von hm_menue.py per exec geladen (teilt dessen Globals).
# Abschnitte: coop_erkunden | coop_bfl | coop_zeile | coop_seite | coop_logik | coop_events | coop_host
P_WR, P_CP = f"{MENUS}/WBP_AshWorldRow", f"{MENUS}/WBP_AshCoop"
VR = "Variables|WBP_AshWorldRow|Get"
VCP = "Variables|WBP_AshCoop|Get"
WRC = f"{P_WR}.WBP_AshWorldRow_C"


if ABSCHNITT_HM == "coop_erkunden":   # Knoten-Kennungen suchen: Teile als Argumente
    b = unreal.load_asset(P_CP)
    g = bt_dsl.ensure_fn(b, "HmErkunden", [("X", "string")])
    for t in ARG_HM:
        print(TAG, t, [x for x in typen(g, t) if "Widget|" in x or "Session" in x or "Panel" in x][:12])


# ---------- BFL: Beitritt (Platzhalter) und Kuerzen ----------
BFL_BEITRITT = ("Beitritt", [("Regel", "int"), ("Satz", "string", "out")], """(fn Beitritt (Regel)
  ; Platzhalter: Bleibt;Welt. Später aus der Charakter-Datei: Vorräte, die bei dieser Reise-Regel nicht mitkommen, und die Welt, in der sie liegen
  (if (== Regel 1)
    (return "20 Wood, 6 Bread;Ashen Vale")
    (else
      (return ";Ashen Vale"))))""")
BFL_KUERZEN = ("Kuerzen", [("Liste", "string"), ("Satz", "string", "out")], """(fn Kuerzen (Liste)
  ; höchstens vier Einträge, dahinter „and N more“
  (bind teile (Utilities|String|ParseIntoArray Liste ", " true))
  (bind n (Utilities|Array|Length teile))
  (if (<= n 4)
    (return Liste)
    (else
      (bind mehr (CallFunction|Fmt :Key "hm.c.more" :A0 (Utilities|String|ToString(Integer) (- n 4)) :A1 "" :A2 "" :A3 ""))
      (bind s1 (Utilities|String|Append (Utilities|Array|Get(acopy) teile 0) ", "))
      (bind s2 (Utilities|String|Append s1 (Utilities|String|Append (Utilities|Array|Get(acopy) teile 1) ", ")))
      (bind s3 (Utilities|String|Append s2 (Utilities|String|Append (Utilities|Array|Get(acopy) teile 2) ", ")))
      (bind s4 (Utilities|String|Append s3 (Utilities|Array|Get(acopy) teile 3)))
      (return (Utilities|String|Append s4 (Utilities|String|Append " " (Utilities|String|ToString(Text) mehr)))))))""")

if ABSCHNITT_HM == "coop_bfl":
    b = bfl_holen()
    for name, params, code in (BFL_BEITRITT, BFL_KUERZEN):
        if name in bt_dsl.graphs(b):
            BT.remove_function_graph(b, name)
    for name, params, code in (BFL_BEITRITT, BFL_KUERZEN):
        try:
            bt_dsl.write_fn(b, name, params, code)
            print(TAG, "Funktion", name, "ok")
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:600])
    print(TAG, "Status", kompilieren(P_BFLD))
    speichern()


# ---------- WBP_AshWorldRow: Marke rechts, Auswahl-Rand, Satz-Schnittstelle ----------
# Satz (Felder mit ;): Name;Host;Spieler;Max;Regel(0 alles,1 Ausrüstung,2 nur Welt);Art(w Welt, i Einladung, t Test);Stufe in dieser Welt (leer = keiner)
ROW_ZUSTAND = f"""(fn HmKoopZustand (Wahl)
  (Variables|Default|SetGewaehlt Wahl)
  (if Wahl
    (Widget|SetVisibility ({VR}GrundWahl) "HitTestInvisible")))"""
ROW_SETZEN = f"""(fn HmKoopSetzen (NeuRec)
  (Variables|Default|SetRec NeuRec)
  (Widget|SetText(Text) ({VR}Name) {AUS(FELD("NeuRec", 0))})
  (if (Utilities|String|EqualExactly(String) {FELD("NeuRec", 5)} "i")
    (Widget|SetText(Text) ({VR}Info) {FMT("hm.c.row_inv", FELD("NeuRec", 1), FELD("NeuRec", 2), FELD("NeuRec", 3))})
    (else
      (Widget|SetText(Text) ({VR}Info) {FMT("hm.c.row_line", FELD("NeuRec", 1), FELD("NeuRec", 2), FELD("NeuRec", 3))})))
  (Widget|SetText(Text) ({VR}Marke) {reise_text(ganz(FELD("NeuRec", 4)))})
  (if (!= {ganz(FELD("NeuRec", 4))} 1)
    (Class|Text|SetColorandOpacity :self ({VR}Marke) :ColorAndOpacity (Utilities|Struct|MakeSlateColor :SpecifiedColor "{lc(G_MARKE_GOLD)}" :ColorUseRule "UseColor_Specified"))))"""
ROW_NAME = ('(Utilities|String|Replace {x} ";" ",")')
ROW_SESSION = f"""(fn Setzen (Neu)
  ; Sitzung -> Satz. Regel kommt aus den Sitzungs-Einstellungen (AshReise, vom Host beim Start gesetzt), ohne Angabe die mittlere Stufe 1.
  (bind spieler (Online|Session|GetCurrentPlayers Neu))
  (bind maxi (Online|Session|GetMaxPlayers Neu))
  (Variables|Default|SetErgebnis Neu)
  (bind welt (CallFunction|EigenschaftW :Sitzung Neu :Schluessel "AshWelt"))
  (bind pw (CallFunction|EigenschaftW :Sitzung Neu :Schluessel "AshPasswort"))
  (bind reise (CallFunction|EigenschaftW :Sitzung Neu :Schluessel "AshReise"))
  (bind host (Online|Session|GetServerName Neu))
  (if (not (Utilities|String|IsEmpty pw))
    (Widget|SetVisibility self "Collapsed"))
  (CallFunction|HmKoopSetzen :NeuRec {JOIN([ROW_NAME.format(x="(select (Utilities|String|IsEmpty welt) host welt)"), ROW_NAME.format(x="host"), "(Utilities|String|ToString(Integer) spieler)", "(Utilities|String|ToString(Integer) maxi)", '(select (Utilities|String|IsEmpty reise) "1" reise)', '"w"', '""'])})
  (if (>= spieler maxi)
    (Widget|SetVisibility ({VR}Voll) "HitTestInvisible")
    (Widget|SetRenderOpacity ({VR}Texte) 0.5)))"""

if ABSCHNITT_HM == "coop_zeile":
    bp = P_WR
    b = unreal.load_asset(bp)
    # Aussehen: Auswahl-Rand (eingeklappt, wenn nicht gewählt), Marke rechts, Schriften nach Größen-Regel, alter Beitreten-Knopf weg (Beitritt über die Seite rechts)
    gw = add(bp, C["Image"], "GrundWahl", "Rahmen")
    image(gw, brush(draw="ROUNDED_BOX", tint=lin("#D9A84A", 0.08), outline=(1, lin("#D9A84A"))))
    slot(gw, h="FILL", v="FILL")
    vis(gw, "COLLAPSED")
    image(w_(bp, "Grund"), brush(draw="ROUNDED_BOX", tint=lin("#121216", 0.5), outline=(1, lin("#FFFFFF", 0.08))))
    mk = htext(bp, "Marke", "Zeile", G_MARKE, upper=True)
    slot(mk, pad=(12, 0, 0, 0), v="CENTER")
    text(w_(bp, "Name"), "", hfont(G_ZEILENNAME), lin(G_ZEILENNAME[4]))
    text(w_(bp, "Info"), "", hfont(G_INFO), lin(G_INFO[4]))
    for n in ("Name", "Info"):
        w_(bp, n).set_editor_property("text_overflow_policy", unreal.TextOverflowPolicy.ELLIPSIS)
    vis(w_(bp, "KnopfBeitreten"), "COLLAPSED")
    print(TAG, "Zeilen-Variablen neu:", variablen(bp, ["GrundWahl", "Marke", "Name", "Info", "Texte", "Voll"]))
    bt_dsl.ensure_vars(b, [("Rec", "string", {}), ("Gewaehlt", "bool", {}), ("Alpha", "float", {})])
    BT.compile_blueprint(b, True)
    for name, params in (("HmKoopZustand", [("Wahl", "bool")]), ("HmKoopSetzen", [("NeuRec", "string")])):
        bt_dsl.ensure_fn(b, name, params)
    BT.compile_blueprint(b, True)
    bt_dsl.write_fn(b, "HmKoopZustand", [("Wahl", "bool")], ROW_ZUSTAND)
    bt_dsl.write_fn(b, "HmKoopSetzen", [("NeuRec", "string")], ROW_SETZEN)
    bt_dsl.write_fn(b, "Setzen", [], ROW_SESSION, muss=("HmKoopSetzen", "GetCurrentPlayers"))
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, row_tick_code("WBP_AshWorldRow").replace("HmZustand", "HmKoopZustand"))
    vis(w_(bp, "GrundWahl"), "COLLAPSED")
    meine.append(bp)
    print(TAG, "Zeile", kompilieren(bp))
    speichern()


# ---------- WBP_AshCoop: Seite ----------
if ABSCHNITT_HM == "coop_seite":
    bp = P_CP
    b = unreal.load_asset(bp)
    mitte169(bp, ["BeitretenRahmen", "EigeneRahmen"], {"BeitretenRahmen": (96, 130, 864, 108), "EigeneRahmen": (1094, 130, 96, 108)})
    w_(bp, "BeitretenRahmen").set_editor_property("Titel", st("hm.c.title"))
    w_(bp, "EigeneRahmen").set_editor_property("Titel", st("hm.c.join"))
    for n in ("ReiterQ", "ReiterE", "Weltname", "Passwort", "CodeAnzeige", "EigeneStand", "EigeneZeilen"):   # ausblenden, nicht löschen (Eröffnen ersetzt Worlds)
        vis(w_(bp, n), "COLLAPSED")
    ei = "EigeneInhalt"
    jl = htext(bp, "JLeer", ei, G_WERT, wrap=True)
    jl.set_editor_property("text", st("hm.c.pick"))
    slot(jl, pad=(0, 4, 0, 0), h="FILL")
    jd = add(bp, C["VerticalBox"], "JDaten", ei)
    slot(jd, h="FILL")
    vis(jd, "COLLAPSED")
    bb = add(bp, C["SizeBox"], "JBildBox", "JDaten")
    bb.set_height_override(300)
    bd = add(bp, C["Border"], "JBild", "JBildBox")
    bd.set_editor_property("background", brush(res=f"{MENUS}/T_AshMenu_Siegelbild"))
    bd.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
    rb = add(bp, C["Image"], "JBildRand", "JBild")
    image(rb, brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.0), outline=(1, lin("#FFFFFF", 0.15))))
    slot(rb, h="FILL", v="FILL")
    jn = htext(bp, "JName", "JDaten", G_NAME, upper=True, shadow=SCHATTEN, wrap=True)
    slot(jn, pad=(0, 14, 0, 0), h="FILL")
    jz = htext(bp, "JZeile", "JDaten", G_INFO)
    slot(jz, pad=(0, 4, 0, 8))
    hwert(bp, "JDaten", "JW1", "hm.w.guests")
    hwert(bp, "JDaten", "JW2", "hm.c.you_bring")
    hwert(bp, "JDaten", "JW3", None)
    js = htext(bp, "JSatz", "JDaten", G_INFO, wrap=True)
    slot(js, pad=(0, 6, 0, 0), h="FILL")
    vis(js, "COLLAPSED")
    jw = htext(bp, "JWarn", "JDaten", G_INFO, wrap=True, farbe=G_MARKE_GOLD)
    slot(jw, pad=(0, 10, 0, 0), h="FILL")
    vis(jw, "COLLAPSED")
    for i, n in enumerate(("JLeer", "JDaten")):   # vor den Platzhalter und die Knöpfe
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), newParent=ref(f"{bp_pfad(bp)}:WidgetTree.{ei}"), childIndex=i)
    # Rückfrage (Muster FrageRahmen der Listen-Seiten); die Knöpfe sind die alten, nicht mehr gebrauchten Knöpfe „Spielstand wählen“ und „Freunde einladen“
    rf = add(bp, C["Border"], "Rueckfrage", "Wurzel")
    rf.set_editor_property("background", brush(tint=lin("#000000", 0.55)))
    rf.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    rf.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_CENTER)
    slot(rf, h="FILL", v="FILL")
    vis(rf, "COLLAPSED")
    fb = add(bp, C["SizeBox"], "FrageBreite", "Rueckfrage")
    fb.set_width_override(440)
    fr = add(bp, FRAME_C, "FrageRahmen", "FrageBreite")
    fr.set_editor_property("Titel", st("hm.c.warn_title"))
    if not w_(bp, "FrageInhalt"):
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.FrageRahmen"),
            slotName="Inhalt", widgetClass=ref(C["VerticalBox"]), widgetName="FrageInhalt")
    htext(bp, "FrageText", "FrageInhalt", G_EINST, wrap=True)
    fk = add(bp, C["HorizontalBox"], "FrageKnoepfe", "FrageInhalt")
    slot(fk, pad=(0, 17, 0, 0), h="RIGHT")
    for j, n in enumerate(("KnopfStand", "KnopfEinladen")):
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"), newParent=ref(f"{bp_pfad(bp)}:WidgetTree.FrageKnoepfe"), childIndex=j)
        slot(w_(bp, n), pad=(0 if j == 0 else 8, 0, 0, 0))
    for n, g, key in (("KnopfStandText", G_KNOPF, "hm.back"), ("KnopfZurueckText", G_KNOPF, "hm.back"), ("KnopfEinladenText", G_HAUPT, "hm.c.anyway"), ("KnopfStartText", G_HAUPT, "hm.c.join")):
        text(w_(bp, n), "", hfont(g), lin(g[4]), upper=True)
        w_(bp, n).set_editor_property("text", st(key))
    for n in ("KnopfStart", "KnopfStand", "KnopfEinladen", "KnopfZurueck"):
        w_(bp, n).set_editor_property("is_focusable", False)
    vis(w_(bp, "KnopfStart"), "COLLAPSED")
    namen = ["JLeer", "JDaten", "JName", "JZeile", "JW1", "JW1Label", "JW2", "JW2Label", "JW3", "JW3Label", "JW2Zeile", "JW3Zeile", "JSatz", "JWarn",
             "Rueckfrage", "FrageRahmen", "FrageText", "KnopfStart", "KnopfStartText", "C0", "C1", "C2"]
    print(TAG, "Variablen neu gesetzt:", variablen(bp, namen))
    bt_dsl.ensure_vars(b, [("HmRec", "string", {}), ("HmWarn", "string", {})])
    meine.append(bp)
    print(TAG, "Seite", kompilieren(bp))
    speichern()


if ABSCHNITT_HM == "speichere":   # Blueprints unter Menus/ kompilieren und speichern: <Name> …
    for n in ARG_HM:
        meine.append(f"{MENUS}/{n}")
        print(TAG, n, kompilieren(f"{MENUS}/{n}"))
    speichern()


exec(open("G:/Game/Tools/hm_coop2.py", encoding="utf-8").read())   # Teil 2: Logik

exec(open("G:/Game/Tools/hm_coop3.py", encoding="utf-8").read())   # Teil 3: Korrekturen, Host
