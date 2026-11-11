# Aufgabe 8 (ohne neue Datei): Fenster WBP_AshCharacterPick in den Goldrahmen, Namensfeld, Lager-Eintrag Appearance ausblenden.
# Von hm_menue.py per exec geladen. Abschnitte: aus_dump <Datei> | aus_designer | aus_lager
P_PICK2 = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick"

if ABSCHNITT_HM == "aus_dump":   # DSL aller Graphen des Pick-Fensters in eine Datei (für Vorher/Nachher-Vergleich)
    b = unreal.load_asset(P_PICK2)
    out = []
    for n, g in sorted(bt_dsl.graphs(b).items()):
        out.append(f"##### {n}\n{BT.read_graph_dsl(g)}")
    open(ARG_HM[0], "w", encoding="utf-8").write("\n".join(out))
    print(TAG, "Graphen", len(out), "->", ARG_HM[0])
    for e in baum(P_PICK2)[:12]:
        print(TAG, e)


if ABSCHNITT_HM == "aus_erkunden":   # Knoten-Kennungen suchen (Probe-Funktion HmErkunden am Pick-Fenster, danach graph_weg)
    b = unreal.load_asset(P_PICK2)
    g = bt_dsl.ensure_fn(b, "HmErkunden", [("X", "string")])
    for t in ARG_HM:
        print(TAG, t, [x for x in typen(g, t) if x.startswith("Utilities|String") or "TextBox" in x or "Timer" in x][:12])


VPK = "Variables|WBP_AshCharacterPick|Get"
PICK_FRAME_C = f"{bp_pfad(P_FRAME)}_C"
NAME_MAX = 20

if ABSCHNITT_HM == "aus_designer":   # Goldrahmen um den Kasten (Muster rahmen_um aus u4a_a3.py), darunter Namensfeld
    bp = P_PICK2
    unreal.load_asset(bp)
    if not w_(bp, "AshRahmen"):
        add(bp, PICK_FRAME_C, "AshRahmen", "Wurzel")
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.AshRahmen"),
            slotName="Inhalt", widgetClass=ref(C["Overlay"]), widgetName="AshRahmenInhalt")
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.Breite"),
            newParent=ref(f"{bp_pfad(bp)}:WidgetTree.AshRahmenInhalt"), childIndex=0)
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.AshRahmen"),
            newParent=ref(f"{bp_pfad(bp)}:WidgetTree.Kasten"), childIndex=0)
        slot(w_(bp, "Breite"), h="FILL", v="FILL")
    slot(w_(bp, "AshRahmen"), pad=(0, 0, 0, 0), h="FILL", v="FILL")
    w_(bp, "AshRahmen").set_editor_property("Titel", st("fig.appearance"))
    k = w_(bp, "Kasten")
    k.set_editor_property("background", brush(draw="NO_DRAW_TYPE"))   # Grund und Linien malt der Rahmen
    k.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
    vis(w_(bp, "Titel"), "COLLAPSED")        # Titel steht im Rahmen
    vis(w_(bp, "SpielerName"), "COLLAPSED")  # der Name steht im Namensfeld
    if not w_(bp, "NameLabel"):
        nl = htext(bp, "NameLabel", "Inhalt", G_INFO)
        nl.set_editor_property("text", st("hm.ap.name"))
        slot(nl, pad=(0, 6, 0, 4))
        ne = eingabe(bp, "NameFeld", "Inhalt", "")
        ne.set_editor_property("hint_text", st("hm.ap.name_hint"))
        slot(ne, pad=(0, 0, 0, 16), h="FILL")
        for n, i in (("NameLabel", 1), ("NameFeld", 2)):   # direkt unter dem Titel (Titel 0, SpielerName 1 eingeklappt)
            reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"),
                newParent=ref(f"{bp_pfad(bp)}:WidgetTree.Inhalt"), childIndex=i + 1)
    print(TAG, "Variablen neu gesetzt:", variablen(bp, ["AshRahmen", "NameLabel", "NameFeld"]))
    b = unreal.load_asset(bp)
    bt_dsl.ensure_vars(b, [("NameGesetzt", "bool", {})])
    meine.append(bp)
    print(TAG, kompilieren(bp))
    speichern()


HM_NAME_QUELLE = (f"""(fn HmNameQuelle ()
  ; Name des gewählten Charakters aus SAVE_LocalData (AshCurrentCharacter, Name über AshCharacters); leer, wenn es keinen gibt
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "SAVE_LocalData" :UserIndex 0))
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
              (return ""))))))
    (:CastFailed
      (return ""))))""")
HM_NAME_SETZEN = f"""(fn HmNameSetzen ()
  ; einmal beim Öffnen: Namensfeld mit dem Namen des gewählten Charakters füllen (ohne: Steam-Name des Platzes), dann Länge auf {NAME_MAX} halten
  (if (not (Variables|Default|GetNameGesetzt))
    (Variables|Default|SetNameGesetzt true)
    (bind q (CallFunction|HmNameQuelle))
    (Widget|SetText(TextBox) ({VPK}NameFeld) (Utilities|Text|ToText(String) (select (Utilities|String|IsEmpty q) (Utilities|String|ToString(Text) (Class|BPLobbyPod|GetPlayerName :self (Variables|Default|GetPod))) q)))
    (Utilities|Time|SetTimerbyFunctionName self "HmNameKappen" 0.1 true)))"""
HM_NAME_KAPPEN = f"""(fn HmNameKappen ()
  ; Eingabe höchstens {NAME_MAX} Zeichen (das Feld hat keine eigene Grenze)
  (bind t (Utilities|String|ToString(Text) (Widget|GetText(TextBox) ({VPK}NameFeld))))
  (if (> (Utilities|String|Len t) {NAME_MAX})
    (Widget|SetText(TextBox) ({VPK}NameFeld) (Utilities|Text|ToText(String) (Utilities|String|Left t {NAME_MAX})))))"""

if ABSCHNITT_HM == "aus_logik":   # Namensfeld-Funktionen; HmErkunden (Probe) weg
    b = unreal.load_asset(P_PICK2)
    if "HmErkunden" in bt_dsl.graphs(b):
        BT.remove_function_graph(b, "HmErkunden")
    bt_dsl.write_fn(b, "HmNameQuelle", [("Name", "string", "out")], HM_NAME_QUELLE, muss=("SAVE_LocalData", "GetAshCharacters"))
    bt_dsl.write_fn(b, "HmNameKappen", [], HM_NAME_KAPPEN, muss=("Left",))
    bt_dsl.write_fn(b, "HmNameSetzen", [], HM_NAME_SETZEN, muss=("SetTimerbyFunctionName", "HmNameKappen"))
    meine.append(P_PICK2)
    print(TAG, kompilieren(P_PICK2))
    speichern()


if ABSCHNITT_HM == "aus_lager":   # (e) Eintrag Appearance im Lager-Band ausblenden: zurück auf fünf Einträge (05b rückwärts), L4 = Back, L5 eingeklappt (nicht gelöscht)
    bp = P_LAGER
    b = unreal.load_asset(bp)
    l4 = w_(bp, "L4")
    l4.set_editor_property("Label", unreal.Text("Back"))
    l4.set_editor_property("TasteZeichen", unreal.Text(""))
    slot(l4, pad=(0, 0, 0, 30), h="LEFT")
    if w_(bp, "L5"):
        vis(w_(bp, "L5"), "COLLAPSED")
    eg_code = L_EG
    for de, en in (("nur der Host", "host only"), ("noch nicht bereit", "not ready yet"), ("du bist bereit", "you are ready"),
                   ("Lager des Gastgebers", "Host's camp"), ("Eigene Welt", "Own world"), ("Aufbruch in ", "Setting out in ")):
        eg_code = eg_code.replace(f'"{de}"', f'"{en}"')
    assert eg_code.count("(range 5)") == 2
    leeren(BT.get_graph(b, "EventGraph"))
    for gn, code in (("Zeigen", L_ZEIGEN), ("Schritt", L_SCHRITT), ("Bestaetigen", L_BEST), ("OnKeyDown", L_KEY)):
        schreiben(graph_neu(b, gn, []), code)
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "EventGraph"), eg_code)
    print(TAG, kompilieren(bp))
    _, n0 = bt_dsl.compile_errors(b.get_name())
    BT.compile_blueprint(b, True)
    fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
    if fehler:
        raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} – NICHT gespeichert")
    meine.append(bp)
    speichern()


if ABSCHNITT_HM == "aus_lager6":   # Lager-Band wieder auf sechs Einträge mit sichtbarem Appearance (Überwacher 11.11.: bleibt sichtbar, bis die Editor-Figur frei ist); wie u5_u6_05b, plus L5 sichtbar
    PICK_C = "/Game/Ash/UI/Lobby/WBP_AshCharacterPick.WBP_AshCharacterPick_C"
    bp = P_LAGER
    b = unreal.load_asset(bp)
    l4, l5 = w_(bp, "L4"), w_(bp, "L5")
    l4.set_editor_property("Label", unreal.TextLibrary.text_from_string_table("/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI", "fig.appearance"))
    l4.set_editor_property("TasteZeichen", unreal.Text(""))
    l5.set_editor_property("Label", unreal.Text("Back"))
    l5.set_editor_property("TasteZeichen", unreal.Text(""))
    slot(l4, pad=(0, 0, 0, 8), h="LEFT")
    slot(l5, pad=(0, 0, 0, 30), h="LEFT")
    vis(l5, "VISIBLE")
    zeigen = L_ZEIGEN.replace("(range 5)", "(range 6)")
    schritt = L_SCHRITT.replace("(select (< roh 0) 4 (select (> roh 4) 0 roh))", "(select (< roh 0) 5 (select (> roh 5) 0 roh))") \
                       .replace("(select (< roh2 0) 4 (select (> roh2 4) 0 roh2))", "(select (< roh2 0) 5 (select (> roh2 5) 0 roh2))")
    assert "5 (select (> roh 5)" in schritt and "5 (select (> roh2 5)" in schritt
    alt4 = """    (:4
      (if (Variables|Default|GetIstHost)
        (Widget|RemovefromParent self)"""
    assert alt4 in L_BEST
    best = L_BEST.replace(alt4, f"""    (:4
      (bind w (UserInterface|CreateWidget "{PICK_C}" (Widget|GetOwningPlayer)))
      (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
      (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
      (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill"))
    (:5
      (if (Variables|Default|GetIstHost)
        (Widget|RemovefromParent self)""")
    key = L_KEY.replace("(:Back (Variables|Default|SetAuswahl 4) (CallFunction|Bestaetigen)", "(:Back (Variables|Default|SetAuswahl 5) (CallFunction|Bestaetigen)")
    assert "SetAuswahl 5" in key
    eg_code = L_EG.replace("(range 5)", "(range 6)")
    for de, en in (("nur der Host", "host only"), ("noch nicht bereit", "not ready yet"), ("du bist bereit", "you are ready"),
                   ("Lager des Gastgebers", "Host's camp"), ("Eigene Welt", "Own world"), ("Aufbruch in ", "Setting out in ")):
        eg_code = eg_code.replace(f'"{de}"', f'"{en}"')
    assert eg_code.count("(range 6)") == 2
    leeren(BT.get_graph(b, "EventGraph"))
    for gn, code in (("Zeigen", zeigen), ("Schritt", schritt), ("Bestaetigen", best), ("OnKeyDown", key)):
        schreiben(graph_neu(b, gn, []), code)
    BT.compile_blueprint(b, True)
    schreiben(BT.get_graph(b, "EventGraph"), eg_code)
    print(TAG, kompilieren(bp))
    _, n0 = bt_dsl.compile_errors(b.get_name())
    BT.compile_blueprint(b, True)
    fehler, _ = bt_dsl.compile_errors(b.get_name(), n0)
    if fehler:
        raise RuntimeError(f"{TAG}: Kompilierfehler {fehler} – NICHT gespeichert")
    meine.append(bp)
    speichern()
