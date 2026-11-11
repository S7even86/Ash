# Aufgabe 6, Teil 3: Korrekturen nach der Bildprüfung und Host-Seite (Reise-Regel in der Sitzung). Von hm_coop.py per exec geladen.
# Abschnitte: coop_korr | coop_host
if ABSCHNITT_HM == "coop_korr":
    bp = P_CP
    for n in ("TafelWelten", "TafelFreunde", "TafelCode"):   # Listen füllen die Breite des Rahmens (waren links ausgerichtet, Zeilen nur 80 % breit)
        w_(bp, n).slot.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_FILL)
    w_(bp, "JName").set_editor_property("wrapping_policy", unreal.TextWrappingPolicy.ALLOW_PER_CHARACTER_WRAPPING)   # ein langes Wort ohne Leerzeichen bricht um
    text(w_(bp, "KnopfEinladenText"), "", hfont(G_KNOPF), lin(G_KNOPF[4]), upper=True)   # „Join anyway“: heller Text (der alte Knopf ist nicht golden)
    w_(bp, "KnopfEinladenText").set_editor_property("text", st("hm.c.anyway"))
    meine.append(bp)
    print(TAG, "Seite", kompilieren(bp))
    speichern()


# ---------- Host: Reise-Regel und „Wer darf beitreten“ in die Sitzung (Worlds -> Enter -> Lager) ----------
# Der Sitzungs-Code liegt in WBP_AshCoop (LagerAuf, SitzungAendern). Worlds ruft HmSitzungStart; LagerAuf nimmt die Regel (AshReise) als Sitzungs-Eigenschaft auf.
CP_START = """(fn HmSitzungStart (Name Reise Wer)
  ; Host startet eine offene Welt: Name, Reise-Regel und Wer-darf in die Sitzung, danach das Lager (LagerAuf)
  (Variables|Default|SetHmReise Reise)
  (Variables|Default|SetHmWer Wer)
  (Widget|SetText(TextBox) (Variables|WBP_AshCoop|GetWeltname) (Utilities|Text|ToText(String) Name))
  (CallFunction|LagerAuf))"""
_REISE_ZEILE = '(Utilities|Array|Add (Variables|Default|GetExtra) (Online|AdvancedSessions|SessionInfo|Literals|MakeLiteralSessionPropertyString "AshReise" (Utilities|String|ToString(Integer) (Variables|Default|GetHmReise))))'
_PW_ZEILE = '(Utilities|Array|Add (Variables|Default|GetExtra) (Online|AdvancedSessions|SessionInfo|Literals|MakeLiteralSessionPropertyString "AshPasswort" pw))'
CP_LAGER = (C_LAGER.replace(_PW_ZEILE, _PW_ZEILE + chr(10) + "  " + _REISE_ZEILE)
            .replace("(Variables|Default|SetFreundeNur (and ff (== fr 1)))", "(Variables|Default|SetFreundeNur (== (Variables|Default|GetHmWer) 1))"))
assert _REISE_ZEILE in CP_LAGER and "GetHmWer" in CP_LAGER, "C_LAGER passt nicht mehr"

if ABSCHNITT_HM == "coop_host":
    b = unreal.load_asset(P_CP)
    bt_dsl.ensure_vars(b, [("HmReise", "int", {}), ("HmWer", "int", {})])
    bt_dsl.ensure_fn(b, "HmSitzungStart", [("Name", "string"), ("Reise", "int"), ("Wer", "int")])
    BT.compile_blueprint(b, True)
    bt_dsl.write_fn(b, "HmSitzungStart", [("Name", "string"), ("Reise", "int"), ("Wer", "int")], CP_START, muss=("LagerAuf",))
    dsl = bt_dsl.write_fn(b, "LagerAuf", [], CP_LAGER, muss=("AshReise", "GetHmWer", "AshCode", "SitzungAendern", "WBP_AshLager"))
    meine.append(P_CP)
    print(TAG, "Coop", kompilieren(P_CP))
    bw = unreal.load_asset(P_WORLDS)
    bt_dsl.write_fn(bw, "HmAktion", [], W_AKTION, muss=("HmSitzungStart", "CreateModifySave"))
    meine.append(P_WORLDS)
    print(TAG, "Worlds", kompilieren(P_WORLDS))
    speichern()


# ---------- Code-Beitritt läuft über dieselbe Warnung ----------
# CodeSuchen (EventGraph) rief JoinToSession direkt. Der Aufruf wird durch HmCodeGefunden(Sitzung) ersetzt: eine Zeile für die gefundene Sitzung anlegen,
# rechts auswählen; beigetreten wird mit dem Hauptknopf (und bei Bedarf nach der Rückfrage).
CP_CODE = f"""(fn HmCodeGefunden (Sitzung)
  (bind row (UserInterface|CreateWidget "{WRC}" (Widget|GetOwningPlayer)))
  (Class|WBPAshWorldRow|Setzen :self row :Neu Sitzung)
  (Widget|Panel|AddChild ({VCP}Welten) row)
  (Variables|Default|SetHmRec (Class|WBPAshWorldRow|GetRec :self row))
  (CallFunction|HmZustaende))"""

if ABSCHNITT_HM == "coop_code":
    b = unreal.load_asset(P_CP)
    sess = unreal.find_object(None, "/Script/OnlineSubsystemUtils.BlueprintSessionResult")
    assert sess is not None, "BlueprintSessionResult nicht gefunden"
    bt_dsl.ensure_fn(b, "HmCodeGefunden", [("Sitzung", sess)])
    BT.compile_blueprint(b, True)
    print(bt_dsl.write_fn(b, "HmCodeGefunden", [("Sitzung", sess)], CP_CODE, muss=("Setzen",))[:200])
    eg = BT.get_graph(b, "EventGraph")
    alt = _knoten(eg, "|JointoSession")
    if not alt:
        print(TAG, "JoinToSession-Aufruf nicht mehr da (schon umgehängt?)")
    for n, info in alt:
        pins = {str(p.name): p for p in info.input_pins}
        neuk = BT.get_node_infos([BT.create_node(eg, "CallFunction|HmCodeGefunden", unreal.IntPoint(0, 2400))])[0]
        nein = {str(p.name): p for p in neuk.input_pins}
        for alt_name, neu_name in (("execute", "execute"), ("Session to Join", "Sitzung")):
            for c in list(pins[alt_name].connected_pins):
                BT.break_pins(c, pins[alt_name].pin_id)
                BT.connect_pins(c, nein[neu_name].pin_id)
        # der alte Aufruf und sein Lobby-Bauteil-Knoten (nur dafür da) fallen weg
        selfq = [str(c) for c in pins["self"].connected_pins]
        BT.delete_node(n)
        for m, mi in _knoten(eg, "|GetLobbyComponent"):
            if any(str(p.pin_id) in selfq or str(p.pin_id).split("(0x")[0] in [q.split("(0x")[0] for q in selfq] for p in mi.output_pins):
                BT.delete_node(m)
        print(TAG, "JoinToSession ersetzt durch HmCodeGefunden")
    meine.append(P_CP)
    print(TAG, "Status", kompilieren(P_CP))
    speichern()


# ---------- Mangel 3: feste deutsche Koop-Meldungen im EventGraph auf ST_AshUI (knotengenau, ohne Tasten-Hinweis) ----------
TEXT_PINS = {   # Knoten (Name) -> Schlüssel für den Eingang InText
    "K2Node_CallFunction_133": "coop.searching_for_open_worlds", "K2Node_CallFunction_142": "coop.search_unavailable_steam_not_connected",
    "K2Node_CallFunction_144": "coop.loading_friends", "K2Node_CallFunction_153": "coop.steam_not_connected_your_friends",
    "K2Node_CallFunction_154": "coop.searching", "K2Node_CallFunction_166": "coop.no_world_found_with_this",
    "K2Node_CallFunction_167": "coop.search_unavailable_steam_not_connected"}
LIT_KEYS = {"Keine offene Welt gefunden. Mit R neu suchen.": "hm.c.no_worlds", "Offene Welten ohne Passwort. Volle Welten sind gedimmt.": "coop.open_worlds_without_a_password",
            "Keine Steam-Freunde gefunden.": "coop.no_steam_friends_found", "Freunde, die Ash spielen, stehen oben. Offline gedimmt.": "coop.friends_playing_ash_are_at"}

if ABSCHNITT_HM == "coop_texte":
    import re as _re
    kk = lambda s_: _re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(s_))
    b = unreal.load_asset(P_CP)
    eg = BT.get_graph(b, "EventGraph")
    ns = BT.find_nodes(eg, "")
    infos = BT.get_node_infos(ns)
    for n, i in zip(ns, infos):
        key = TEXT_PINS.get(n.get_name())
        if key and str(i.type_id).endswith("SetText(Text)"):
            p_ = next(p for p in i.input_pins if str(p.name) == "InText")
            BT.set_pin_value(p_.pin_id, f'LOCTABLE("{ST_ID}", "{key}")')
            print(TAG, n.get_name(), "->", key)
    for n, i in zip(ns, infos):   # MakeLiteralString -> Text aus der Tabelle -> ToString(Text)
        if str(i.type_id) != "Utilities|String|MakeLiteralString":
            continue
        wert = str(next(p for p in i.input_pins).value)
        key = LIT_KEYS.get(wert)
        if not key:
            continue
        ziel = [c for p in i.output_pins for c in p.connected_pins]
        mk = BT.get_node_infos([BT.create_node(eg, "Utilities|Text|MakeTextfromStringTable(Advanced)", unreal.IntPoint(0, 3200))])[0]
        ts = BT.get_node_infos([BT.create_node(eg, "Utilities|String|ToString(Text)", unreal.IntPoint(300, 3200))])[0]
        mp = {str(p.name): p for p in mk.input_pins}
        BT.set_pin_value(mp["TableId"].pin_id, ST_ID)
        BT.set_pin_value(mp["Key"].pin_id, key)
        mo = next(p for p in mk.output_pins)
        BT.connect_pins(mo.pin_id, next(p for p in ts.input_pins if str(p.name) not in ("execute",)).pin_id)
        so = next(p for p in ts.output_pins)
        for c in ziel:
            BT.break_pins(next(p for p in i.output_pins).pin_id, c)
            BT.connect_pins(so.pin_id, c)
        BT.delete_node(n)
        print(TAG, "Literal ersetzt:", wert[:40], "->", key)
    meine.append(P_CP)
    print(TAG, "Status", kompilieren(P_CP))
    speichern()


# ---------- Anschluss-Plan Aufgabe 3: „Bleibt zurück“ aus der echten Charakter-Datei über BFL_AshReise.BleibtZurueck ----------
BFL_PLATZ = ("BeitrittPlatzhalter", [("Regel", "int"), ("Satz", "string", "out")], """(fn BeitrittPlatzhalter (Regel)
  ; ohne echten Charakter: Platzhalter wie bisher
  (if (== Regel 1)
    (return "20 Wood, 6 Bread;Ashen Vale")
    (else
      (return ";Ashen Vale"))))""")
_PL = '(bind pl (CallFunction|BeitrittPlatzhalter :Regel Regel))\n      (return pl)'
BFL_BEITRITT2 = ("Beitritt", [("Regel", "int"), ("Satz", "string", "out")], f"""(fn Beitritt (Regel)
  ; Satz „Liste;Welt“: was bei dieser Reise-Regel im Beutel des gewählten Charakters zurückbleibt (BFL_AshReise) und die Welt, in der es liegt
  (bind lok (SaveGame|LoadGamefromSlot :SlotName "SAVE_LocalData" :UserIndex 0))
  (Utilities|Casting|CastToSAV_Options :Object lok
    (:then
      (bind cur (Utilities|String|ToString(Text) (Class|SAVOptions|GetAshCurrentCharacter :self _assav_options)))
      (if (Utilities|String|IsEmpty cur)
        {_PL}
        (else
          (bind cf (SaveGame|LoadGamefromSlot :SlotName (Utilities|String|Append "CHAR_" (Utilities|String|Append cur (select (Development|IsPackagedforDistribution) "" "_Host"))) :UserIndex 0))
          (Utilities|Casting|CastToSAV_AshCharacter :Object cf
            (:then
              (bind liste (Class|BFLAshReise|BleibtZurueck :PlayerData (Class|SAVAshCharacter|GetPlayerData :self _assav_ash_character) :Stufe Regel))
              (bind welt (Utilities|String|ToString(Text) (Class|SAVAshCharacter|GetLetzteWelt :self _assav_ash_character)))
              (return (Utilities|String|Append (Utilities|String|JoinStringArray liste ", ") (Utilities|String|Append ";" (select (Utilities|String|IsEmpty welt) "—" welt)))))
            (:CastFailed
              {_PL})))))
    (:CastFailed
      {_PL})))""")

if ABSCHNITT_HM == "anschl_beitritt":
    b = bfl_holen()
    for name, params, code in (BFL_PLATZ, BFL_BEITRITT2):
        try:
            bt_dsl.ensure_fn(b, name, params)
            bt_dsl.write_fn(b, name, params, code)
            print(TAG, "Funktion", name, "ok")
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:1200])
    print(TAG, "Status", kompilieren(P_BFLD))
    speichern()


# ---------- Aufgabe 9 Schritt 3: Zurück der Koop-Seite als eigene Funktion (Rückfrage zu, sonst Seite zu), von Esc genutzt ----------
CP_ZURUECK = f"""(fn HmZurueck ()
  (if (Widget|IsVisible ({VCP}Rueckfrage))
    (CallFunction|HmNein)
    (else
      (Widget|RemovefromParent self))))"""
if ABSCHNITT_HM == "coop_zurueck":
    b = unreal.load_asset(P_CP)
    bt_dsl.ensure_fn(b, "HmZurueck", [])
    BT.compile_blueprint(b, True)
    bt_dsl.write_fn(b, "HmZurueck", [], CP_ZURUECK, muss=("HmNein", "RemoveFromParent"))
    BT.compile_blueprint(b, True)
    neu_key = CP_KEY.replace("""(:Back
              (if (Widget|IsVisible ({VCP}Rueckfrage))
                (CallFunction|HmNein)
                (else
                  (Widget|RemovefromParent self)))
              {H})""".replace("{VCP}", VCP).replace("{H}", H), "(:Back (CallFunction|HmZurueck) " + H + ")")
    assert neu_key != CP_KEY
    schreiben(graph_neu(b, "OnKeyDown"), neu_key)
    meine.append(P_CP)
    print(TAG, "Status", kompilieren(P_CP))
    speichern()


# ---------- Anschluss 3 Schritt 3 (Lese-Seite): die Zeile liest die Reise-Regel aus der Sitzungs-Einstellung AshStufe (Speicher-Chat), sonst AshReise (eigene) ----------
_ALT_REISE = '(bind reise (CallFunction|EigenschaftW :Sitzung Neu :Schluessel "AshReise"))'
ROW_SESSION2 = ROW_SESSION.replace(_ALT_REISE, '''(bind reise0 (CallFunction|EigenschaftW :Sitzung Neu :Schluessel "AshStufe"))
  (bind reise1 (CallFunction|EigenschaftW :Sitzung Neu :Schluessel "AshReise"))
  (bind reise (select (Utilities|String|IsEmpty reise0) reise1 reise0))''')
assert ROW_SESSION2 != ROW_SESSION
if ABSCHNITT_HM == "coop_zeile_stufe":
    b = unreal.load_asset(P_WR)
    dsl = bt_dsl.write_fn(b, "Setzen", [], ROW_SESSION2, muss=("HmKoopSetzen", "GetCurrentPlayers", "AshStufe"))
    meine.append(P_WR)
    print(TAG, "Setzen", len(dsl.splitlines()), "Zeilen", kompilieren(P_WR))
    speichern()
