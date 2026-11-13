# Anschluss-Plan (Menue-Teil), Teil 2: Continue, Worlds-Zeilen, Characters-Werte, Charaktername. Von hm_menue.py per exec geladen (teilt dessen Globals).
# Abschnitte: as_vars | as_bfl | as_main | as_schreiben
P_OPT = "/Game/Ash/Core/Save/SAV_Options"

if ABSCHNITT_HM == "as_vars":   # SAV_Options: AshLetzteWelt (Slot-Schluessel oder Weltname) und AshLetzteWeltHost (Name des Hosts, leer = eigene Welt)
    b = unreal.load_asset(P_OPT)
    bt_dsl.ensure_vars(b, [("AshLetzteWelt", "string", {}), ("AshLetzteWeltHost", "string", {})])
    print(TAG, "Status", kompilieren(P_OPT))
    meine.append(P_OPT)
    speichern()


def AP(*t):   # Zeichenketten verketten (verschachteltes Append)
    s = t[-1]
    for x in reversed(t[:-1]):
        s = f"(Utilities|String|Append {x} {s})"
    return s


_OPT = '(Utilities|Casting|CastToSAV_Options (SaveGame|LoadGameFromSlot "SAVE_LocalData"))'
AS_BFL = {
    "LetzteWelt": ([("Welt", "string", "out")], f"""(fn LetzteWelt ()
  (bind _assav_options {_OPT}
    (:then
      (return (Class|SAVOptions|GetAshLetzteWelt _assav_options)))
    (:CastFailed
      (return ""))))"""),
    "LetzteHost": ([("Host", "string", "out")], f"""(fn LetzteHost ()
  (bind _assav_options {_OPT}
    (:then
      (return (Class|SAVOptions|GetAshLetzteWeltHost _assav_options)))
    (:CastFailed
      (return ""))))"""),
    "ContinueTagUhr": ([("Key", "string"), ("TagUhr", "string", "out")], f"""(fn ContinueTagUhr (Key)
  ; Tag;Uhr aus der Welt-Datei. AshUhrzeit steht als Stunde*100+Hundertstel (1901.20 = 19:00), wie UhrText in BPC_AshWeltDaten: Stunden = Wert/100, Minuten = Rest*60
  (bind _assav_server_data (Utilities|Casting|CastToSAV_ServerData (SaveGame|LoadGameFromSlot Key))
    (:then
      (bind tag (Class|SAVServerData|GetAshTag _assav_server_data))
      (bind u (Class|SAVServerData|GetAshUhrzeit _assav_server_data))
      (bind h (Math|Float|Truncate (/ u 100.0)))
      (bind m (Math|Float|Truncate (* (- (/ u 100.0) h) 60.0)))
      (return {AP("(Utilities|String|ToString(Integer) (select (< tag 1) 1 tag))", '";"', "(Utilities|String|ToString(Integer) h)", '":"', '(select (< m 10) "0" "")', "(Utilities|String|ToString(Integer) m)")}))
    (:CastFailed
      (return "1;0:00"))))"""),
    "ContinueZeile": ([("Welt", "string"), ("Key", "string"), ("Satz", "string", "out")], f"""(fn ContinueZeile (Welt Key)
  ; Charakter;Welt;Tag;Uhr;Host. Welt/Key kommen vom Hauptmenue (Name und Platz der eigenen Welt). Host gefuellt = Welt eines anderen Hosts (nicht erreichbar)
  (bind c (CallFunction|AktuellerCharakter 0))
  (bind h (CallFunction|LetzteHost 0))
  (if (Utilities|String|IsEmpty h)
    (if (Utilities|String|IsEmpty Key)
      (return {AP("c", '";;;;"')})
      (else
        (bind td (CallFunction|ContinueTagUhr Key))
        (return {AP("c", '";"', "Welt", '";"', "td", '";"')})))
    (else
      (bind lw (CallFunction|LetzteWelt 0))
      (return {AP("c", '";"', "lw", '";;;"', "h")}))))"""),
}

AS_CONT = AS_BFL["ContinueZeile"][1]

if ABSCHNITT_HM == "as_bfl":
    b = bfl_holen()
    for name in ("LetzteWelt", "LetzteHost", "ContinueTagUhr", "ContinueZeile"):
        params, code = AS_BFL[name]
        bt_dsl.ensure_fn(b, name, params)
        try:
            bt_dsl.write_fn(b, name, params, code)
            print(TAG, "Funktion", name, "ok")
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:900])
    print(TAG, "Status", kompilieren(P_BFLD))
    meine.append(P_BFLD)
    speichern()


AS_HMINFO = f"""(fn HmInfo ()
  ; Unterzeile von Continue: letzte Welt aus den Optionen (AshLetzteWelt), sonst die zuletzt gespielte. Welt eines anderen Hosts: gedimmt mit Grund, Klick fuehrt nach Worlds
  (bind saves (Class|BPIGameInstance|BPIGameInstanceGetSaves(Message) (Game|GetGameInstance)))
  (bind lw (Class|BFLAshMenuDaten|LetzteWelt))
  (if (and (Utilities|String|IsEmpty (Class|BFLAshMenuDaten|LetzteHost)) (and (not (Utilities|String|IsEmpty lw)) (and (Utilities|Map|Contains saves lw) (SaveGame|DoesSaveGameExist lw))))
    (Variables|Default|SetStandName lw)
    (Variables|Default|SetStandDaten (Utilities|Map|Find saves lw))
    (Variables|Default|SetHatStand true))
  (bind z (Class|BFLAshMenuDaten|ContinueZeile (select (Variables|Default|GetHatStand) (Utilities|String|ToString(Name) (Utilities|Struct|BreakSSaveSelectorData (Variables|Default|GetStandDaten))) "") (select (Variables|Default|GetHatStand) (Variables|Default|GetStandName) "")))
  (Variables|Default|SetOffline (not (Utilities|String|EqualExactly(String) {FELD("z", 4)} "")))
  (if (Variables|Default|GetOffline)
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({VM}E0) :Neu {FMT("hm.offline", FELD("z", 4))})
    (elif (not (Variables|Default|GetHatStand))
      (Class|WBPAshMenuItem|ZusatzSetzen :self ({VM}E0) :Neu (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId {TABLE} :Key "hm.continue_none"))
      (else
        (Class|WBPAshMenuItem|ZusatzSetzen :self ({VM}E0) :Neu {FMT("hm.continue_sub", FELD("z", 0), FELD("z", 1), FELD("z", 2), FELD("z", 3))})))))"""

if ABSCHNITT_HM == "as_main":
    b = unreal.load_asset(P_MAIN)
    bt_dsl.write_fn(b, "HmInfo", [], AS_HMINFO, muss=("ZusatzSetzen", "ContinueZeile", "LetzteWelt"))
    meine.append(P_MAIN)
    print(TAG, "Main", kompilieren(P_MAIN))
    speichern()


# Merken: Enter (Worlds) und Join (Coop) schreiben AshLetzteWelt / AshLetzteWeltHost in die Optionen (Spielinstanz-Objekt + Speichern, wie Choose)
AS_MERKEN = f"""(fn HmMerken (Welt Host)
  (Class|SAVOptions|SetAshLetzteWelt :self {_OPT_LOK} :AshLetzteWelt Welt)
  (Class|SAVOptions|SetAshLetzteWeltHost :self {_OPT_LOK} :AshLetzteWeltHost Host)
  (Class|BPIGameInstance|BPIGameInstanceRequestLocalSave(Message) (Game|GetGameInstance)))"""

AS_GEHE = CP_GEHE.replace("      (bind lw (", "      (CallFunction|HmMerken :Welt " + FELD("rec", 0) + " :Host " + FELD("rec", 1) + ")" + chr(10) + "      (bind lw (", 1)
assert "HmMerken" in AS_GEHE
AS_AKTION = W_AKTION.replace("(Class|BPIGameInstance|BPIGameInstanceSetServerSaveName(Message) (Game|GetGameInstance) key)", "(Class|BPIGameInstance|BPIGameInstanceSetServerSaveName(Message) (Game|GetGameInstance) key)" + chr(10) + '      (CallFunction|HmMerken :Welt key :Host (Utilities|String|Append "" ""))')


if ABSCHNITT_HM == "as_schreiben":
    # Worlds: HmAktion ruft nach SetServerSaveName HmMerken(Key, "")
    bw = unreal.load_asset(P_WORLDS)
    bt_dsl.ensure_fn(bw, "HmMerken", [("Welt", "string"), ("Host", "string")])
    bt_dsl.write_fn(bw, "HmMerken", [("Welt", "string"), ("Host", "string")], AS_MERKEN, muss=("RequestLocalSave",))
    kompilieren(P_WORLDS)
    if "HmMerken" not in BT.read_graph_dsl(bt_dsl.graphs(bw)["HmAktion"]):
        bt_dsl.write_fn(bw, "HmAktion", [], AS_AKTION, muss=("HmMerken", "servertravel", "SetServerSaveName", "CreateModifySave"))
    print(TAG, "HmAktion enthaelt HmMerken:", "HmMerken" in BT.read_graph_dsl(bt_dsl.graphs(bw)["HmAktion"]))
    # Coop: HmGehe ruft vor dem Beitritt HmMerken(Weltname, Hostname) (Felder 0 und 1 des Satzes)
    bc = unreal.load_asset(P_CP)
    bt_dsl.ensure_fn(bc, "HmMerken", [("Welt", "string"), ("Host", "string")])
    bt_dsl.write_fn(bc, "HmMerken", [("Welt", "string"), ("Host", "string")], AS_MERKEN, muss=("RequestLocalSave",))
    kompilieren(P_CP)
    if "HmMerken" not in BT.read_graph_dsl(bt_dsl.graphs(bc)["HmGehe"]):
        bt_dsl.write_fn(bc, "HmGehe", [], AS_GEHE, muss=("HmMerken", "JoinToSession"))
    print(TAG, "HmGehe enthaelt HmMerken:", "HmMerken" in BT.read_graph_dsl(bt_dsl.graphs(bc)["HmGehe"]))
    meine.extend([P_WORLDS, P_CP])
    print(TAG, "Worlds", kompilieren(P_WORLDS), "Coop", kompilieren(P_CP))
    speichern()


if ABSCHNITT_HM == "as_probe":   # DSL-Text direkt schreiben und die Rueckgabe zeigen: as_probe <BP> <Funktion> <Variable-in-diesem-Skript>
    bp_ = unreal.load_asset(f"{MENUS}/{ARG_HM[0]}")
    g_ = bt_dsl.graphs(bp_)[ARG_HM[1]]
    print(TAG, "RUECKGABE", BT.write_graph_dsl(g_, globals()[ARG_HM[2]]))


if ABSCHNITT_HM == "as_erk":   # Knotentypen suchen (in einer Probe-Funktion der Coop-Seite): Teile als Argumente
    b = unreal.load_asset(P_CP)
    g = bt_dsl.ensure_fn(b, "HmErkunden", [("X", "string")])
    for t in ARG_HM:
        print(TAG, t, typen(g, t)[:8])


# ---------- Worlds: "<Charakter> left here" und "Last backup" ----------
AS_W_BFL = {
    "AktuellerId": ([("Id", "string", "out")], f"""(fn AktuellerId ()
  (bind _assav_options {_OPT}
    (:then
      (return (Utilities|String|ToString(Text) (Class|SAVOptions|GetAshCurrentCharacter _assav_options))))
    (:CastFailed
      (return ""))))"""),
    "LinksPark": ([("Key", "string"), ("Id", "string"), ("Stufe", "int"), ("Liste", "string", "out")], """(fn LinksPark (Key Id Stufe)
  ; Park-Platz <Welt>_PARK_<Id> (Objekt SAV_AshCharacter): was dort bei dieser Reise-Stufe zurueckbleibt; "?" = kein Platz
  (bind _assav_ash_character (Utilities|Casting|CastToSAV_AshCharacter (SaveGame|LoadGameFromSlot (Utilities|String|Append Key (Utilities|String|Append "_PARK_" Id))))
    (:then
      (bind lst (Class|BFLAshReise|BleibtZurueck 0 (Class|SAVAshCharacter|GetPlayerData :self _assav_ash_character) Stufe))
      (return (Utilities|String|JoinStringArray lst ", ")))
    (:CastFailed
      (return "?"))))"""),
    "LinksWelt": ([("Key", "string"), ("Id", "string"), ("Stufe", "int"), ("Liste", "string", "out")], """(fn LinksWelt (Key Id Stufe)
  ; Eintrag des Charakters in der Welt-Datei (Kennung ueber AshUidZuChar, Daten in Players Save); "?" = nicht in dieser Welt
  (bind _assav_server_data (Utilities|Casting|CastToSAV_ServerData (SaveGame|LoadGameFromSlot Key))
    (:then
      (for k (Utilities|Map|Keys (Class|SAVServerData|GetAshUidZuChar _assav_server_data))
        (if (Utilities|String|EqualExactly(String) (Utilities|Map|Find (Class|SAVServerData|GetAshUidZuChar _assav_server_data) k) Id)
          (bind lst (Class|BFLAshReise|BleibtZurueck 0 (Utilities|Map|Find (Class|SAVServerData|GetPlayersSave _assav_server_data) k) Stufe))
          (return (Utilities|String|JoinStringArray lst ", "))))
      (return "?"))
    (:CastFailed
      (return "?"))))"""),
    "Links": ([("Key", "string"), ("Stufe", "int"), ("Liste", "string", "out")], """(fn Links (Key Stufe)
  ; was der aktuelle Charakter in dieser Welt zurueckgelassen hat (leer = nichts)
  (bind id (CallFunction|AktuellerId 0))
  (bind p (CallFunction|LinksPark 0 Key id Stufe))
  (bind w (CallFunction|LinksWelt 0 Key id Stufe))
  (return (select (not (Utilities|String|EqualExactly(String) p "?")) p (select (not (Utilities|String|EqualExactly(String) w "?")) w ""))))"""),
}
AS_LP = AS_W_BFL["LinksPark"][1]

if ABSCHNITT_HM == "as_w_bfl":
    b = bfl_holen()
    for name in ("AktuellerId", "LinksPark", "LinksWelt", "Links"):
        params, code = AS_W_BFL[name]
        bt_dsl.ensure_fn(b, name, params)
        try:
            dsl = bt_dsl.write_fn(b, name, params, code, muss=("return",))
            print(TAG, "Funktion", name, "ok", len(dsl.splitlines()), "Zeilen")
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:900])
    print(TAG, "Status", kompilieren(P_BFLD))
    meine.append(P_BFLD)
    speichern()





AS_W_LETZTE = """(fn HmLetzte (Key)
  ; Zeitpunkt der neuesten Sicherung der Welt (aus AshSicherungen), sonst der Leer-Satz
  (Utilities|Array|Clear (Variables|Default|GetRoh))
  (bind so (SaveGame|LoadGamefromSlot :SlotName Key :UserIndex 0))
  (bind nb (Class|BFLAshMenuDaten|Fmt :Key "hm.w.nobackup" :A0 "" :A1 "" :A2 "" :A3 ""))
  (Utilities|Casting|CastToSAV_ServerData :Object so
    (:then
      (for e (Utilities|Map|Values (Class|SAVServerData|GetAshSicherungen :self _assav_server_data))
        (bind teile (Utilities|String|ParseIntoArray e "|" false))
        (if (>= (Utilities|Array|Length teile) 5)
          (Utilities|Array|Add (Variables|Default|GetRoh) (Utilities|String|Append (Utilities|Array|Get(acopy) teile 1) (Utilities|String|Append "|" e)))))
      (if (== (Utilities|Array|Length (Variables|Default|GetRoh)) 0)
        (return (Utilities|String|ToString(Text) nb))
        (else
          (Utilities|Array|Sort|SortStringArray (Variables|Default|GetRoh))
          (bind erste (Utilities|String|ParseIntoArray (Utilities|Array|Get(acopy) (Variables|Default|GetRoh) (- (Utilities|Array|Length (Variables|Default|GetRoh)) 1)) "|" false))
          (bind t (Class|BFLAshMenuDaten|SicherungText :Unix (Utilities|Array|Get(acopy) erste 0)))
          (return t))))
    (:CastFailed
      (return (Utilities|String|ToString(Text) nb)))))"""
_STUFE = f"(Class|SAVServerData|GetAshReiseStufe :self {_SV})"
W_REC2 = JOIN(["k", "(Utilities|String|ToString(Name) sn)",
               f"(Utilities|String|ToString(Integer) (select (< {_TAG} 1) 1 {_TAG}))",
               UHR(f"(Class|SAVServerData|GetAshUhrzeit :self {_SV})"),
               "(Utilities|String|ToString(Text) (Utilities|Text|AsDateTime(fromUTC) lp))",
               f"(Utilities|String|ToString(Integer) (Class|SAVServerData|GetAshWerDarf :self {_SV}))", f"(Utilities|String|ToString(Integer) {_STUFE})", "lk", "ls"])
AS_W_DATEN = W_DATEN.replace("(Utilities|Array|Add (Variables|Default|GetRecs) " + W_REC + ")",
                             f"(bind lk (Class|BFLAshMenuDaten|Links :Key k :Stufe {_STUFE}))" + chr(10) + "          (bind ls (CallFunction|HmLetzte :Key k))" + chr(10) + "          (Utilities|Array|Add (Variables|Default|GetRecs) " + W_REC2 + ")")
assert AS_W_DATEN != W_DATEN

if ABSCHNITT_HM == "as_w_seite":
    bw = unreal.load_asset(P_WORLDS)
    bt_dsl.ensure_vars(bw, [("Roh", "string", {"container": "ARRAY"})])
    bt_dsl.ensure_fn(bw, "HmLetzte", [("Key", "string"), ("Text", "string", "out")])
    BT.compile_blueprint(bw, True)
    bt_dsl.write_fn(bw, "HmLetzte", [("Key", "string"), ("Text", "string", "out")], AS_W_LETZTE, muss=("SicherungText", "SortStringArray"))
    bt_dsl.write_fn(bw, "HmDaten", [], AS_W_DATEN, muss=("HmLetzte", "Links", "GetAshReiseStufe"))
    meine.append(P_WORLDS)
    print(TAG, "Worlds", kompilieren(P_WORLDS))
    speichern()





# ---------- Characters: "Skills" und "Carries" aus PlayerData ----------
_PSS = "/Game/Ash/Core/Structs/S_PlayerSave.S_PlayerSave"
_TBL_TXT = lambda key: f'(Utilities|String|ToString(Text) (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId {TABLE} :Key "{key}"))'
_IT = lambda n, x: f'(bind {n} (CallFunction|NameVonId 0 (Utilities|String|ToString(Name) {x})))'
AS_C_BFL = {
    "NameVonId": ([("Id", "string"), ("Anzeige", "string", "out")], """(fn NameVonId (Id)
  ; Anzeigename eines Gegenstands aus seiner Kennung (leer bleibt leer)
  (if (or (Utilities|String|IsEmpty Id) (Utilities|String|EqualExactly(String) Id "None"))
    (return "")
    (else
      (bind (ok dd) (InventorySystem|GetItemDataFromID (Utilities|String|StringToName Id)))
      (bind nm (Utilities|String|ToString(Text) (Utilities|Text|ToText(Name) (Utilities|Struct|BreakSInventoryItemData dd))))
      (return (select (Utilities|String|IsEmpty nm) Id nm)))))"""),
    "KoennenText": ([("PlayerData", "PS"), ("Satz", "string", "out")], """(fn KoennenText (PlayerData)
  ; Stufen der drei Fertigkeitsbaeume (Survivor, Agility, Power)
  (bind (inv arm lvl xp hol unl cur sv ag pw) (Utilities|Struct|BreakSPlayerSave PlayerData))
  (bind (sp1 ex1 l1) (Utilities|Struct|BreakSSkillDataSave sv))
  (bind (sp2 ex2 l2) (Utilities|Struct|BreakSSkillDataSave ag))
  (bind (sp3 ex3 l3) (Utilities|Struct|BreakSSkillDataSave pw))
  (bind t (CallFunction|Fmt :Key "hm.ch.skills_line" :A0 (Utilities|String|ToString(Integer) l1) :A1 (Utilities|String|ToString(Integer) l2) :A2 (Utilities|String|ToString(Integer) l3) :A3 ""))
  (return (Utilities|String|ToString(Text) t)))"""),
    "TraegtText": ([("PlayerData", "PS"), ("Satz", "string", "out")], f"""(fn TraegtText (PlayerData)
  ; getragene Ausruestung (Rüstungsplaetze) mit Anzeigenamen, leer = Leer-Satz
  (bind (inv arm) (Utilities|Struct|BreakSPlayerSave PlayerData))
  (bind (h c l f b v m s) (Utilities|Struct|BreakSPlayerArmor arm))
  {_IT("n1", "h")}
  {_IT("n2", "c")}
  {_IT("n3", "l")}
  {_IT("n4", "f")}
  {_IT("n5", "b")}
  {_IT("n6", "v")}
  {_IT("n7", "m")}
  {_IT("n8", "s")}
  (bind teile (Utilities|String|ParseIntoArray {AP("n1", '"|"', "n2", '"|"', "n3", '"|"', "n4", '"|"', "n5", '"|"', "n6", '"|"', "n7", '"|"', "n8")} "|" true))
  (if (== (Utilities|Array|Length teile) 0)
    (return {_TBL_TXT("hm.ch.nogear")})
    (else
      (return (Utilities|String|JoinStringArray teile ", ")))))"""),
}
AS_NV = AS_C_BFL["NameVonId"][1]
AS_KT = AS_C_BFL["KoennenText"][1]

if ABSCHNITT_HM == "as_c_bfl":
    b = bfl_holen()
    ps_ = unreal.load_object(None, _PSS)
    for name in ("NameVonId", "KoennenText", "TraegtText"):
        params, code = AS_C_BFL[name]
        params = [(p[0], ps_) + tuple(p[2:]) if p[1] == "PS" else p for p in params]
        bt_dsl.ensure_fn(b, name, params)
        try:
            dsl = bt_dsl.write_fn(b, name, params, code, muss=("return",))
            print(TAG, "Funktion", name, "ok", len(dsl.splitlines()), "Zeilen")
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:900])
    print(TAG, "Status", kompilieren(P_BFLD))
    meine.append(P_BFLD)
    speichern()





_PD = "(Class|SAVAshCharacter|GetPlayerData :self _assav_ash_character)"
_rec2 = lambda welt, k5="kt", k6="tt": JOIN(["(Utilities|String|ToString(Text) k)", "(Utilities|String|ToString(Text) nm)", "(Utilities|String|ToString(Integer) lvl)", STD, welt, k5, k6])
_a1, _a2 = _rec_ech("(Utilities|String|ToString(Name) sn2)"), _rec_ech('""')
AS_C_ECHT = CH_ECHT.replace(_a1, _rec2("(Utilities|String|ToString(Name) sn2)")).replace(_a2, _rec2('""'))
AS_C_ECHT = AS_C_ECHT.replace("            (bind (d2 gef2)", f"            (bind kt (Class|BFLAshMenuDaten|KoennenText :PlayerData {_PD}))\n            (bind tt (Class|BFLAshMenuDaten|TraegtText :PlayerData {_PD}))\n            (bind (d2 gef2)", 1)
AS_C_ECHT = AS_C_ECHT.replace("            (Utilities|Array|Add (Variables|Default|GetRecs) " + _REC_OHNE + ")",
                              f"            (bind ns {_TBL_TXT('hm.ch.noskills')})\n            (bind ng {_TBL_TXT('hm.ch.nogear')})\n            (Utilities|Array|Add (Variables|Default|GetRecs) " + JOIN(["(Utilities|String|ToString(Text) k)", "(Utilities|String|ToString(Text) nm)", '"1"', '""', '""', "ns", "ng"]) + ")", 1)
assert AS_C_ECHT.count("KoennenText") == 1 and "noskills" in AS_C_ECHT and _a1 not in AS_C_ECHT and _a2 not in AS_C_ECHT

if ABSCHNITT_HM == "as_c_seite":
    bch = unreal.load_asset(P_CH)
    bt_dsl.write_fn(bch, "HmEcht", [], AS_C_ECHT, muss=("KoennenText", "TraegtText", "BreakSPlayerSave"))
    meine.append(P_CH)
    print(TAG, "Characters", kompilieren(P_CH))
    speichern()





def _wert2(widget, i, key):   # Wertzeile: Feld i des Satzes oder der Leer-Satz aus der Tabelle
    return (f"(if (Utilities|String|IsEmpty {FELD('rec', i)})\n"
            f'        (Widget|SetText(Text) ({VCH}{widget}) (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId {TABLE} :Key "{key}"))\n'
            f"        (else\n          (Widget|SetText(Text) ({VCH}{widget}) {AUS(FELD('rec', i))})))")


AS_C_DETAIL = (CH_DETAIL.replace(_wert("WKoennen", 5), _wert2("WKoennen", 5, "hm.ch.noskills"))
               .replace(_wert("WTraegt", 6), _wert2("WTraegt", 6, "hm.ch.nogear"))
               .replace(_wert("WWelt", 4), _wert2("WWelt", 4, "hm.ch.noworld")))
assert AS_C_DETAIL.count("noskills") == 1 and AS_C_DETAIL.count("noworld") == 1 and AS_C_DETAIL.count("nogear") == 1
AS_C_ROW = CH_ROW_SETZEN.replace(f"(Widget|SetText(Text) ({VCR}Info) {AUS(chr(34) + STRICH + chr(34))})",
                                 f'(Widget|SetText(Text) ({VCR}Info) (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId {TABLE} :Key "hm.ch.noworld"))')
assert AS_C_ROW != CH_ROW_SETZEN

if ABSCHNITT_HM == "as_c_detail":
    bch = unreal.load_asset(P_CH)
    bt_dsl.write_fn(bch, "HmDetail", [], AS_C_DETAIL, muss=("noworld", "noskills", "nogear", "KnopfWaehlen"))
    meine.append(P_CH)
    bcr = unreal.load_asset(P_CHROW)
    bt_dsl.write_fn(bcr, "HmSetzen", [("NeuRec", "string")], AS_C_ROW, muss=("noworld", "hm.ch.last"))
    meine.append(P_CHROW)
    print(TAG, "Characters", kompilieren(P_CH), "Zeile", kompilieren(P_CHROW))
    speichern()





if ABSCHNITT_HM == "as_namen":   # Knoten mit "PlayerName" in den Widgets der Namensstellen auflisten: as_namen <Pfad> ...
    for pf in ARG_HM:
        bp_ = unreal.load_asset(pf)
        for gn, g in bt_dsl.graphs(bp_).items():
            try:
                infos = BT.get_node_infos(BT.find_nodes(g, ""))
            except Exception as e:  # noqa: BLE001
                print(TAG, pf.rsplit("/", 1)[1], gn, "FEHLER", str(e)[:80]); continue
            for i in infos:
                t_ = str(i.type_id)
                if "PlayerName" in t_:
                    print(TAG, pf.rsplit("/", 1)[1], gn, t_)
        for gn, g in {"EventGraph": None}.items():
            pass





if ABSCHNITT_HM == "as_dslzeilen":   # DSL eines Graphen (Pfad Graph) nach Zeilen mit einem Suchwort durchsuchen, mit Kontext: as_dslzeilen <Pfad> <Graph> <Wort> [Kontext]
    bp_ = unreal.load_asset(ARG_HM[0])
    z_ = str(BT.read_graph_dsl(bt_dsl.graphs(bp_)[ARG_HM[1]])).splitlines()
    k_ = int(ARG_HM[3]) if len(ARG_HM) > 3 else 3
    for n_, z in enumerate(z_):
        if ARG_HM[2] in z:
            print(TAG, f"--- Zeile {n_}")
            for y in z_[max(0, n_ - k_):n_ + k_ + 1]:
                print(y[:600])





if ABSCHNITT_HM == "as_suche":   # in allen Graphen der Blueprints nach Knotentypen mit einem Wort suchen: as_suche <Wort> <Pfad> ...
    for pf in ARG_HM[1:]:
        bp_ = unreal.load_asset(pf)
        for gn, g in bt_dsl.graphs(bp_).items():
            try:
                for i in BT.get_node_infos(BT.find_nodes(g, "")):
                    if ARG_HM[0] in str(i.type_id):
                        print(TAG, pf.rsplit("/", 1)[1], gn, str(i.type_id))
            except Exception as e:  # noqa: BLE001
                pass





if ABSCHNITT_HM == "as_dslvoll":   # voller DSL-Text eines Graphen: as_dslvoll <Pfad> <Graph>
    bp_ = unreal.load_asset(ARG_HM[0])
    print(TAG, ARG_HM[1], "Graphen", list(bt_dsl.graphs(bp_)))
    print(BT.read_graph_dsl(bt_dsl.graphs(bp_)[ARG_HM[1].replace("_", " ")]))





# ---------- Charaktername statt Steam-Name: AnzeigeName(Standard, Controller) ----------
_AIF = "/Game/Ash/Characters/Player/Figur/AC_AshFigur.AC_AshFigur_C"
AS_N_BFL = {
    "AnzeigeNameFigur": ([("Controller", unreal.PlayerController.static_class()), ("Name", "string", "out")], f"""(fn AnzeigeNameFigur (Controller)
  ; CharakterName der Figur dieses Spielers (AC_AshFigur, vom Host gesetzt und an alle repliziert), leer wenn keine Figur oder noch kein Name
  (bind _asac_ash_figur (Utilities|Casting|CastToAC_AshFigur (Actor|GetComponentByClass (Pawn|GetControlledPawn Controller) "{_AIF}"))
    (:then
      (return (Utilities|String|ToString(Text) (Class|ACAshFigur|GetCharakterName :self _asac_ash_figur))))
    (:CastFailed
      (return ""))))"""),
    "AnzeigeName": ([("Standard", "string"), ("Controller", unreal.PlayerController.static_class()), ("Name", "string", "out")], """(fn AnzeigeName (Standard Controller)
  ; Spielername im Spiel: Charaktername, wenn der Schalter AshCharakterDateiAn an ist und der Spieler einen hat, sonst der Steam-Name (Standard)
  (bind _asbp_ash_game_instance (Utilities|Casting|CastToBP_AshGameInstance (Game|GetGameInstance))
    (:then
      (if (not (Class|BPAshGameInstance|GetAshCharakterDateiAn :self _asbp_ash_game_instance))
        (return Standard)
        (else
          (bind f (CallFunction|AnzeigeNameFigur 0 Controller))
          (bind id (CallFunction|AktuellerId 0))
          (bind cn (CallFunction|CharName 0 id))
          (bind l (select (and (Pawn|IsLocalController Controller) (and (not (Utilities|String|IsEmpty id)) (not (Utilities|String|IsEmpty cn)))) cn ""))
          (return (select (not (Utilities|String|IsEmpty f)) f (select (not (Utilities|String|IsEmpty l)) l Standard))))))
    (:CastFailed
      (return Standard))))"""),
}
AS_AN = AS_N_BFL["AnzeigeName"][1]
if ABSCHNITT_HM == "as_n_bfl":
    b = bfl_holen()
    for name in ("AnzeigeNameFigur", "AnzeigeName"):
        params, code = AS_N_BFL[name]
        bt_dsl.ensure_fn(b, name, params)
        try:
            dsl = bt_dsl.write_fn(b, name, params, code, muss=("return",))
            print(TAG, "Funktion", name, "ok", len(dsl.splitlines()), "Zeilen")
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:900])
    print(TAG, "Status", kompilieren(P_BFLD))
    meine.append(P_BFLD)
    speichern()


if ABSCHNITT_HM == "as_aus":   # DSL-Variable in eine Datei schreiben: as_aus <Variable> <Datei>
    open(ARG_HM[1], "w", encoding="utf-8").write(globals()[ARG_HM[0]])


if ABSCHNITT_HM == "as_aufrufer":   # BFL-GetPlayerName-Aufrufe: gebundene Variable und alle Zeilen, die sie nutzen: as_aufrufer <Pfad> ...
    import re as _re
    for pf in ARG_HM:
        bp_ = unreal.load_asset(pf)
        for gn, g in bt_dsl.graphs(bp_).items():
            z_ = str(BT.read_graph_dsl(g)).splitlines()
            for n_, z in enumerate(z_):
                if "GetPlayerName" in z and "OnRep" not in z and "Non-Editable|GetPlayerName" not in z:
                    m_ = _re.search(r"\(bind (\S+) ", z)
                    v_ = m_.group(1) if m_ else None
                    print(TAG, "###", pf.rsplit("/", 1)[1], gn, "Z", n_, z.strip()[:400])
                    if v_:
                        for k_, y in enumerate(z_):
                            if k_ != n_ and _re.search(r"[\s(]" + _re.escape(v_) + r"[\s)]", y):
                                print(TAG, "   >", y.strip()[:420])


if ABSCHNITT_HM == "as_aufrufer2":   # Knoten mit GetPlayerName: volle Infos (Typ, Klasse): as_aufrufer2 <Pfad> ...
    for pf in ARG_HM:
        bp_ = unreal.load_asset(pf)
        for gn, g in bt_dsl.graphs(bp_).items():
            try:
                for i in BT.get_node_infos(BT.find_nodes(g, "")):
                    if "GetPlayerName" in str(i.type_id):
                        print(TAG, "###", pf.rsplit("/", 1)[1], gn, str(i)[:600].replace("\n", " "))
            except Exception as e:  # noqa: BLE001
                pass


# ---------- Charaktername im Spiel (Nacht 12.11.): BPC_PlayerComponent.SetData setzt PlayerInfo.PlayerName über BFL_AshMenuDaten.AnzeigeName ----------
# Knotenchirurgie, kein Umschreiben des EventGraphs: GetPlayerName (Steam) -> Standard-Pin, Controller wie bisher, Ergebnis statt des Steam-Namens in den Setzen-Knoten.
P_PC = "/Game/Ash/Core/Components/BPC_PlayerComponent"
if ABSCHNITT_HM == "as_name_pc":
    b = unreal.load_asset(P_PC)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([b])
    g = bt_dsl.graphs(b)["EventGraph"]
    alle = BT.find_nodes(g, "")
    infos = BT.get_node_infos(alle)
    vorh = [k.get_name() for k, i in zip(alle, infos) if "AnzeigeName" in str(i.type_id) and "Figur" not in str(i.type_id)]
    if vorh:
        print(TAG, "schon umgebaut", vorh)
    else:
        by = {k.get_name(): i for k, i in zip(alle, infos)}
        n60 = by["K2Node_CallFunction_60"]
        assert "GetPlayerName" in str(n60.type_id)
        pin = lambda i, nm, ausg: next(p for p in (i.output_pins if ausg else i.input_pins) if str(p.name) == nm)
        ctrl_in, name_out = pin(n60, "Controller", False), pin(n60, "Name", True)
        quelle = list(ctrl_in.connected_pins)[0]
        ziele = list(name_out.connected_pins)
        assert len(ziele) == 1 and "VariableSet" in str(ziele[0].node), ziele
        ids = [t for t in typen(g, "AnzeigeName") if "Figur" not in t and "AshMenuDaten" in t]
        print(TAG, "Typen", ids)
        neu = BT.get_node_infos([BT.create_node(g, ids[0], unreal.IntPoint(1200, 400))])[0]
        BT.break_pins(name_out.pin_id, ziele[0])
        BT.connect_pins(quelle, pin(neu, "Controller", False).pin_id)
        BT.connect_pins(name_out.pin_id, pin(neu, "Standard", False).pin_id)
        BT.connect_pins(pin(neu, "Name", True).pin_id, ziele[0])
    _, n0 = bt_dsl.compile_errors("BPC_PlayerComponent")
    print(TAG, "Status", kompilieren(P_PC))
    print(TAG, "Fehler", bt_dsl.compile_errors("BPC_PlayerComponent", n0)[0])
    dsl = str(BT.read_graph_dsl(g)).splitlines()
    print(TAG, "SetData-Zeilen:", [z.strip()[:300] for z in dsl if "AnzeigeName" in z])
    meine.append(P_PC)
    if "speichern" in ARG_HM:
        speichern()
