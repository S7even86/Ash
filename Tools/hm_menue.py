# Hauptmenü-Umbau (Plan docs/superpowers/plans/2026-11-10-hauptmenue-umbau.md): Bau-Skript, ein Abschnitt je Aufgabe.
# Lädt Tools/u4b_menue.py als Helfer (Muster Tools/u5_u6_05_fenster.py). Aufruf (kein Play, Oberfläche Englisch, Editor-Sperre beachten):
#   python -I Tools/ue_remote.py "G:/Game/Tools/hm_menue.py <abschnitt>" --project Ash --timeout 600
# Abschnitte: lesen | st | bfl | worlds | band | neuewelt | backups | coop | characters | lager | aussehen | start | groessen
import sys
import unreal

ABSCHNITT_HM = sys.argv[1] if len(sys.argv) > 1 else "lesen"
ARG_HM = sys.argv[2:]
sys.argv_hm = list(ARG_HM)
sys.argv = [sys.argv[0], "-"]   # u4b_menue.py nur als Helfer laden: kein Abschnitt heißt „-“, dort läuft nichts
exec(open("G:/Game/Tools/u4b_menue.py", encoding="utf-8").read())
sys.path.insert(0, "G:/Game/Tools")
import bt_dsl
import importlib
importlib.reload(bt_dsl)
TAG = "ASH-HM"
ST_PATH = "/Game/Ash/UI/Localization/ST_AshUI"
ST_ID = ST_PATH + ".ST_AshUI"
ST_CSV = "G:/Game/Tools/ash_tables/ash_st_texte.csv"
P_BFLD = f"{MENUS}/BFL_AshMenuDaten"
P_FRAME = f"{MENUS}/WBP_AshWindowFrame"

# ---- Größen-Regel (S7even 10.11.): Groß und hell nur Anklickbares und Überschriften, Zusatzinfo klein und grau. UMG-Punkt. ----
# (Familie, Schnitt, Größe, Sperrung, Farbe)
G_BAND = ("F_AshCinzel", "SemiBold", 24, 140, "#C9BFA9")          # gewählt #F0CF7A
G_BAND_WAHL = "#F0CF7A"
G_TITEL = ("F_AshCinzel", "Medium", 18, 180, "#E6C784")            # Fenstertitel
G_NAME = ("F_AshCinzel", "Medium", 28, 60, "#ECE4D2")              # Name im rechten Fenster
G_ZEILENNAME = ("F_AshCinzel", "Medium", 19, 60, "#ECE4D2")        # Zeilen-Name
G_KNOPF = ("F_AshOswald", "Regular", 12, 60, "#ECE4D2")
G_HAUPT = ("F_AshCinzel", "SemiBold", 12, 60, "#1A130A")           # auf Gold
G_EINST = ("F_AshSourceSans", "Regular", 13, 0, "#ECE4D2")         # Einstellungs-Zeile, Wert Oswald 14 #F0CF7A
G_EINST_WERT = ("F_AshOswald", "Regular", 14, 0, "#F0CF7A")
G_UNTER_BAND = ("F_AshSourceSans", "Regular", 8, 0, "#8D887E")     # Zusatzinfo: Unterzeile im Band
G_INFO = ("F_AshSourceSans", "Regular", 9, 0, "#8D887E")           # Info-Zeile, Wertzeilen (Wert #B5AB97), Zeile unter dem Namen
G_WERT = ("F_AshSourceSans", "Regular", 9, 0, "#B5AB97")
G_MARKE = ("F_AshOswald", "Regular", 8, 80, "#8D887E")             # Marke rechts in der Zeile, abweichend #C9963E
G_MARKE_GOLD = "#C9963E"


def hfont(g):
    return font(g[0], g[1], g[2], g[3])


def st(key):
    if not unreal.StringTableLibrary.is_registered_table_entry(ST_ID, key):
        raise RuntimeError(f"{TAG}: ST_AshUI ohne {key} (hm_menue.py st)")
    return unreal.TextLibrary.text_from_string_table(ST_ID, key)


def mitte169(bp, inhalt, pads):
    """Mittige 16:9-Fläche: SizeBox 1920 (Override) mit Overlay in Wurzel, die Rahmen aus `inhalt` hinein; pads = {Name: (l,o,r,u)}."""
    if not w_(bp, "Mitte169"):
        sbx = add(bp, C["SizeBox"], "Mitte169", "Wurzel")
        sbx.set_width_override(1920.0)
        slot(sbx, h="CENTER", v="FILL")
        add(bp, C["Overlay"], "Mitte169O", "Mitte169")
    w_(bp, "Mitte169").set_width_override(1920.0)
    for n in inhalt:
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{n}"),
            newParent=ref(f"{bp_pfad(bp)}:WidgetTree.Mitte169O"), childIndex=-1)
        slot(w_(bp, n), pad=pads[n], h="FILL", v="FILL")


def dump(bp):
    for e in baum(bp):
        print(TAG, bp.rsplit("/", 1)[1], e)


if ABSCHNITT_HM == "lesen":
    for p in ARG_HM or ["WBP_AshSaveWindow", "WBP_AshSaveRow"]:
        pp = f"{MENUS}/{p}"
        dump(pp)
        b = unreal.load_asset(pp)
        print(TAG, p, "Graphen", [g.get_name() for g in BT.list_graphs(b)])
        print(TAG, p, "Variablen", list(BT.list_variables(b)))


def bfl_holen():
    """BFL_AshMenuDaten anlegen (Funktionsbibliothek) und im Editor öffnen (sonst fehlt der Graph-Editor für die DSL)."""
    if not eal.does_asset_exist(P_BFLD):
        tools.create_asset("BFL_AshMenuDaten", MENUS, unreal.Blueprint, unreal.BlueprintFunctionLibraryFactory())
        print(TAG, "angelegt", P_BFLD)
    b = unreal.load_asset(P_BFLD)
    unreal.get_editor_subsystem(unreal.AssetEditorSubsystem).open_editor_for_assets([b])
    meine.append(P_BFLD)
    return b


def typen(g, teil):
    return [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, teil)]


if ABSCHNITT_HM == "erkunden":
    b = bfl_holen()
    g = bt_dsl.ensure_fn(b, "Erkunden", [("Liste", "string", "out", "ARRAY")])
    for t in ARG_HM:
        print(TAG, t, typen(g, t)[:12])


def typen_filter(g, teil, praefix):
    return [t for t in typen(g, teil) if t.startswith(praefix)]


if ABSCHNITT_HM == "erkunden2":
    b = unreal.load_asset(P_BFLD)
    g = bt_dsl.graphs(b)["Erkunden"]
    for t, pre in (("Replace", "Utilities|String"), ("Format", "Utilities|Text"), ("Format", "Utilities|String"), ("ToText", "Utilities|Text"), ("MakeText", "Utilities|Text"),
                   ("ToInt", "Utilities|String"), ("Conv", "Utilities|String"), ("Length", "Utilities|Array"), ("Get", "Utilities|Array"), ("Add", "Utilities|Array")):
        print(TAG, t, typen_filter(g, t, pre)[:14])


if ABSCHNITT_HM == "st":
    import csv as _csv, io as _io
    sys.path.insert(0, "G:/Game/Tools")
    import hm_texte
    importlib.reload(hm_texte)
    zeilen = list(_csv.DictReader(open(ST_CSV, encoding="utf-8")))
    vorher = len(zeilen)
    have_keys = {z["Key"] for z in zeilen}
    neu = [(k, en, de) for k, en, de in hm_texte.HM_TEXTE if k not in have_keys]
    if neu:
        with open(ST_CSV, "a", encoding="utf-8", newline="") as f:
            w = _csv.writer(f, lineterminator="\n")
            for k, en, de in neu:
                w.writerow([k, en, de])
        zeilen = list(_csv.DictReader(open(ST_CSV, encoding="utf-8")))
    assert len({z["Key"] for z in zeilen}) == len(zeilen), "doppelte Keys"
    print(TAG, "CSV-Zeilen vorher", vorher, "nachher", len(zeilen), "neu", len(neu))
    st_t = unreal.load_asset(ST_PATH)
    out = _io.StringIO(); w = _csv.writer(out, lineterminator="\n"); w.writerow(["Key", "SourceString"])
    for z in zeilen:
        w.writerow([z["Key"], z["SourceString"]])
    vor_st = len(unreal.StringTableLibrary.get_keys_from_string_table(ST_ID))
    have = {k: unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
    if have != {z["Key"]: z["SourceString"] for z in zeilen}:
        st_t.modify()
        assert unreal.StringTableLibrary.import_table_from_csv_string(ST_ID, out.getvalue()), "ST nicht eingelesen"
        meine.append(ST_PATH)
    nach_st = len(unreal.StringTableLibrary.get_keys_from_string_table(ST_ID))
    fehlt = [k for k, _, _ in hm_texte.HM_TEXTE if not unreal.StringTableLibrary.is_registered_table_entry(ST_ID, k)]
    print(TAG, "ST_AshUI Einträge vorher", vor_st, "nachher", nach_st, "hm.* fehlen:", fehlt)
    speichern()


# ---------- Aufgabe 1 Schritt 3: BFL_AshMenuDaten (Platzhalter-Daten, später Aufrufe in den Speicher-Umbau) ----------
# Datensätze sind Zeichenketten mit „;“. Ersetzen später nur die Funktionskörper, nicht die Aufrufer.
REC_CHAR = "Id;Name;Stufe;Stunden;LetzteWelt;Koennen;Traegt"
REC_WELT = "Key;Name;Tag;Uhr;Zuletzt;Regel(0 Niemand,1 Freunde,2 Alle);Reise(0 Alles,1 Ausruestung,2 nur Welt);Zurueck;Sicherung"
REC_SICH = "N;Zeit;Welt;Tag;Uhr;Art(0 auto,1 benannt);Charakter;Verlust"
CHARS = ["Runa;Runa;7;14;Ashen Vale;Melee 4 · Survival 3 · Crafting 2;Iron Sword, Hunter Bow, Leather Armor",
         "Halvar;Halvar;2;3;Greywater;Melee 1 · Survival 1;Wooden Club"]
WELTEN = ["W1;Ashen Vale;12;9:35;yesterday;1;1;20 Wood, 6 Bread;Today 15:40",
          "W2;Greywater;3;7:10;4 days ago;0;1;;—"]
SICHERUNGEN = ["1;Today 15:40;Ashen Vale;12;9:35;0;Level 7 · Iron Sword · 20 Wood;15:40",
               "2;Today 15:30;Ashen Vale;12;9:10;0;Level 7 · Iron Sword · 18 Wood;15:30",
               "3;Before the ruin;Ashen Vale;11;18:20;1;Level 7 · Iron Sword · 2 Wood;18:20",
               "4;Yesterday 21:10;Ashen Vale;9;20:05;0;Level 6 · Iron Sword;21:10"]


def q(s):
    return '"' + s.replace('"', '\\"') + '"'


def feld(rec, i):   # i-tes Feld eines Platzhalter-Datensatzes
    return rec.split(";")[i]


BFL_DSL = {
    "Fmt": [[("Key", "string"), ("A0", "string"), ("A1", "string"), ("A2", "string"), ("A3", "string"), ("Ergebnis", "text", "out")],
            f"""(fn Fmt (Key A0 A1 A2 A3)
  ; Text aus ST_AshUI, {{0}} … {{3}} ersetzt
  (bind s (Utilities|String|ToString(Text) (Utilities|Text|MakeTextfromStringTable(Advanced) :TableId "{ST_ID}" :Key Key)))
  (bind s0 (Utilities|String|Replace s "{{0}}" A0))
  (bind s1 (Utilities|String|Replace s0 "{{1}}" A1))
  (bind s2 (Utilities|String|Replace s1 "{{2}}" A2))
  (bind s3 (Utilities|String|Replace s2 "{{3}}" A3))
  (return (Utilities|Text|ToText(String) s3)))"""],
    "AktuellerCharakter": [[("Name", "string", "out")],
                           f"""(fn AktuellerCharakter ()
  ; Platzhalter: der gewählte Charakter (später aus AshCurrentCharacter)
  (return {q(feld(CHARS[0], 1))}))"""],
    "Charaktere": [[("Liste", "string", "out")],
                   f"""(fn Charaktere ()
  ; {REC_CHAR}; Datensätze getrennt durch ~
  (return {q("~".join(CHARS))}))"""],
    "Welten": [[("Liste", "string", "out")],
               f"""(fn Welten ()
  ; {REC_WELT}; Datensätze getrennt durch ~
  (return {q("~".join(WELTEN))}))"""],
    "WeltEinzelheiten": [[("Key", "string"), ("Satz", "string", "out")],
                         f"""(fn WeltEinzelheiten (Key)
  (if (Utilities|String|EqualExactly(String) Key "W1")
    (return {q(WELTEN[0])})
    (elif (Utilities|String|EqualExactly(String) Key "W2")
      (return {q(WELTEN[1])})
      (else
        (return "")))))"""],
    "Sicherungen": [[("Key", "string"), ("Liste", "string", "out")],
                    f"""(fn Sicherungen (Key)
  ; {REC_SICH}; Datensätze getrennt durch ~
  (return {q("~".join(SICHERUNGEN))}))"""],
}

if ABSCHNITT_HM == "bfl":
    b = bfl_holen()
    for alt in ("Erkunden",) + (tuple(ARG_HM) if "neu" in sys.argv_hm else ()):
        if alt in bt_dsl.graphs(b):
            BT.remove_function_graph(b, alt)
    for name, (params, code) in BFL_DSL.items():
        if [a for a in ARG_HM if a != "neu"] and name not in ARG_HM:
            continue
        try:
            bt_dsl.write_fn(b, name, params, code)
            print(TAG, "Funktion", name, "ok")
        except Exception as e:  # noqa: BLE001
            print(TAG, "FEHLER", name, str(e)[:500])
    print(TAG, "Status", kompilieren(P_BFLD))
    speichern()


if ABSCHNITT_HM == "bfl_lesen":
    b = unreal.load_asset(P_BFLD)
    for n in ARG_HM or ["Welten"]:
        print(TAG, n, BT.read_graph_dsl(bt_dsl.graphs(b)[n]))


if ABSCHNITT_HM == "bfl_graphen":
    b = unreal.load_asset(P_BFLD)
    print(TAG, "Graphen", list(bt_dsl.graphs(b)))


if ABSCHNITT_HM == "bfl_weg":   # eigene Graphen der BFL entfernen (Namen als Argumente)
    b = unreal.load_asset(P_BFLD)
    for n in ARG_HM:
        if n in bt_dsl.graphs(b):
            BT.remove_function_graph(b, n)
            print(TAG, "entfernt", n)
    print(TAG, "Graphen", list(bt_dsl.graphs(b)))


exec(open("G:/Game/Tools/hm_bausteine.py", encoding="utf-8").read())

# =====================================================================================================================
# Aufgabe 2: Worlds (aus der Spielstände-Seite)
# =====================================================================================================================
P_WORLDS, P_SROW = f"{MENUS}/WBP_AshWorlds", f"{MENUS}/WBP_AshSaveRow"
SROWC = f"{P_SROW}.WBP_AshSaveRow_C"
VWR = "Variables|WBP_AshWorlds|Get"
CHAR = f"({BFL}AktuellerCharakter)"
LAGER_C = "/Game/Ash/UI/Menus/WBP_AshLager.WBP_AshLager_C"


def reise_text(i):   # Reise-Stufe 0/1/2 -> Text aus der Tabelle
    return (f'(Utilities|Text|MakeTextfromStringTable(Advanced) :TableId {TABLE} :Key (select (== {i} 0) "hm.travel.all" (select (== {i} 1) "hm.travel.gear" "hm.travel.world")))')


def ganz(s):   # Zeichenkette -> ganze Zahl
    return f"(Utilities|String|StringToInteger {s})"


def worlds_zeile():
    """WBP_AshSaveRow bekommt SetzenRec(NeuRec): Name, Info (Tag, zuletzt), Marke (Wer beitreten darf). Alte Funktion Setzen bleibt."""
    b = unreal.load_asset(P_SROW)
    text(w_(P_SROW, "Welt"), "", hfont(G_ZEILENNAME), lin(G_ZEILENNAME[4]))
    text(w_(P_SROW, "Info"), "", hfont(G_INFO), lin(G_INFO[4]))
    text(w_(P_SROW, "Herkunft"), "", hfont(G_MARKE), lin(G_MARKE[4]), upper=True)
    for n in ("Welt", "Info"):
        w_(P_SROW, n).set_editor_property("text_overflow_policy", unreal.TextOverflowPolicy.ELLIPSIS)
    bt_dsl.ensure_vars(b, [("Rec", "string", {})])
    bt_dsl.write_fn(b, "HmZustand", [("Wahl", "bool")], "(fn HmZustand (Wahl)\n  (Variables|Default|SetGewaehlt Wahl))")
    r = ganz(FELD("NeuRec", 5))
    bt_dsl.write_fn(b, "SetzenRec", [("NeuRec", "string")], f"""(fn SetzenRec (NeuRec)
  (Variables|Default|SetRec NeuRec)
  (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetWelt) {AUS(FELD("NeuRec", 1))})
  (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetInfo) {FMT("hm.w.line", FELD("NeuRec", 2), FELD("NeuRec", 4))})
  (if (== {r} 0)
    (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetHerkunft) {FMT("hm.mark.solo")})
    (elif (== {r} 1)
      (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetHerkunft) {FMT("hm.mark.friends")})
      (else
        (Widget|SetText(Text) (Variables|WBP_AshSaveRow|GetHerkunft) {FMT("hm.mark.everyone")})))))""")
    meine.append(P_SROW)
    return kompilieren(P_SROW)


W_WERTE = [("WGaeste", "hm.w.guests"), ("WLinks", None), ("WSicherung", "hm.w.backup")]
W_KNOEPFE = [("KnopfSicherungen", "hm.backups", False), ("KnopfEinst", "hm.settings", False), ("KnopfZurueck", "hm.back", False), ("KnopfEnter", "hm.w.enter_as", True)]

W_DETAIL = f"""(fn HmDetail ()
  (bind n (Utilities|Array|Length (Variables|Default|GetRecs)))
  (if (== n 0)
    (Widget|SetVisibility ({VWR}Leer) "HitTestInvisible")
    (Widget|SetVisibility ({VWR}DetailDaten) "Hidden")
    {GESPERRT(VWR, "KnopfEnter")}
    (Widget|SetVisibility ({VWR}KnopfSicherungen) "Collapsed")
    (Widget|SetVisibility ({VWR}KnopfEinst) "Collapsed")
    (else
      (Widget|SetVisibility ({VWR}Leer) "Collapsed")
      (Widget|SetVisibility ({VWR}DetailDaten) "SelfHitTestInvisible")
      {FREI(VWR, "KnopfEnter")}
      (Widget|SetVisibility ({VWR}KnopfSicherungen) "Visible")
      (Widget|SetVisibility ({VWR}KnopfEinst) "Visible")
      (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
      (Widget|SetText(Text) ({VWR}DName) {AUS(FELD("rec", 1))})
      (Widget|SetText(Text) ({VWR}DZeile) {FMT("hm.day_time", FELD("rec", 2), FELD("rec", 3))})
      (Widget|SetText(Text) ({VWR}WGaeste) {reise_text(ganz(FELD("rec", 6)))})
      (Widget|SetText(Text) ({VWR}WLinksLabel) {FMT("hm.w.left", CHAR)})
      (if (Utilities|String|EqualExactly(String) {FELD("rec", 7)} "")
        (Widget|SetText(Text) ({VWR}WLinks) {FMT("hm.w.nothing")})
        (else
          (Widget|SetText(Text) ({VWR}WLinks) {AUS(FELD("rec", 7))})))
      (Widget|SetText(Text) ({VWR}WSicherung) {AUS(FELD("rec", 8))})
      (Widget|SetText(Text) ({VWR}KnopfEnterText) {FMT("hm.w.enter_as", CHAR)}))))"""

GETSAVES_HM = "(Class|BPIGameInstance|BPIGameInstanceGetSaves(Message) (Game|GetGameInstance))"
# Enter: wie heute Laden (CreateModifySave, SetServerSaveName, StartGame). Ist „Wer beitreten darf“ nicht Niemand, geht es ins Lager (Koop-Muster LagerAuf), sonst direkt in die Welt: gleich servertravel (ed40: ohne StartGame, das lief über Zähler mit Tick-Ton, Ausblenden und 1 s Warten; die nahtlose Reise zeigt das Ladebild des Plugins sofort).
W_AKTION = f"""(fn HmAktion ()
  (if (> (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
    (bind key {FELD("rec", 0)})
    (if (SaveGame|DoesSaveGameExist key 0)
      (bind (d gef) (Utilities|Map|Find {GETSAVES_HM} key))
      (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
      (Class|BPIGameInstance|BPIGameInstanceCreateModifySave(Message) (Game|GetGameInstance) key (Utilities|Struct|MakeSSaveSelectorData sn (Math|DateTime|UTCNow) ct lv))
      (Class|BPIGameInstance|BPIGameInstanceSetServerSaveName(Message) (Game|GetGameInstance) key)
      (if (== {ganz(FELD("rec", 5))} 0)
        (Development|ExecuteConsoleCommand (Utilities|String|Append "servertravel " (Utilities|String|Append lv "?listen")) (Game|GetPlayerController 0))
        (Widget|RemovefromParent self)
        (else
          (bind c (UserInterface|CreateWidget "{MENUS}/WBP_AshCoop.WBP_AshCoop_C" (Widget|GetOwningPlayer)))
          (Class|WBPAshCoop|HmSitzungStart :self c :Name {FELD("rec", 1)} :Reise {ganz(FELD("rec", 6))} :Wer {ganz(FELD("rec", 5))})
          (Widget|RemovefromParent self)))
      (else
        (Development|PrintString (Utilities|String|Append "Hauptmenue: Platzhalter-Welt " key))))))"""
W_FRAGE_JA = f"""(fn HmJa ()
  (Widget|SetVisibility ({VWR}Rueckfrage) "Collapsed"))"""


NWC = f"{MENUS}/WBP_AshNewWorld.WBP_AshNewWorld_C"
SAVSD_W = "/Game/Ash/Core/Save/SAV_ServerData.SAV_ServerData_C"
# AshUhrzeit steht als Stunde*100 (1901.20 = 19:00): erst durch 100, dann Stunden und Minuten (ed43, vorher wurde der Rohwert als Stunden gezeigt)
_UHR0 = lambda f: (f'(Utilities|String|Append (Utilities|String|ToString(Integer) (Math|Float|Truncate {f})) (Utilities|String|Append ":" '
                 f'(Utilities|String|Append (select (< (Math|Float|Truncate (* (- {f} (Math|Float|Truncate {f})) 60.0)) 10) "0" "") '
                 f'(Utilities|String|ToString(Integer) (Math|Float|Truncate (* (- {f} (Math|Float|Truncate {f})) 60.0))))))')
UHR = lambda f: _UHR0(f"(/ {f} 100.0)")
# Daten: echte Spielstände (Schlüssel;Name;Tag;Uhr;zuletzt;Wer;Reise;zurückgelassen;Sicherung), gibt es keine, die Platzhalter
def JOIN(teile):   # Zeichenketten-Ausdrücke mit ; verbinden
    acc = teile[-1]
    for t_ in reversed(teile[:-1]):
        acc = f'(Utilities|String|Append {t_} (Utilities|String|Append ";" {acc}))'
    return acc


_SV = "_assav_server_data"
_TAG = f"(Class|SAVServerData|GetAshTag :self {_SV})"
W_REC = JOIN(["k", "(Utilities|String|ToString(Name) sn)",
              f"(Utilities|String|ToString(Integer) (select (< {_TAG} 1) 1 {_TAG}))",
              UHR(f"(Class|SAVServerData|GetAshUhrzeit :self {_SV})"),
              "(Utilities|String|ToString(Text) (Utilities|Text|AsDateTime(fromUTC) lp))",
              f"(Utilities|String|ToString(Integer) (Class|SAVServerData|GetAshWerDarf :self {_SV}))", f"(Utilities|String|ToString(Integer) (Class|SAVServerData|GetAshReiseStufe :self {_SV}))", '""', '"—"'])
W_DATEN = f"""(fn HmDaten ()
  (Utilities|Array|Clear (Variables|Default|GetRecs))
  (bind saves {GETSAVES_HM})
  (for k (Utilities|Map|Keys saves)
    (if (SaveGame|DoesSaveGameExist k 0)
      (bind (d gef) (Utilities|Map|Find saves k))
      (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData d))
      (bind so (SaveGame|LoadGamefromSlot k 0))
      (Utilities|Casting|CastToSAV_ServerData :Object so
        (:then
          (Utilities|Array|Add (Variables|Default|GetRecs) {W_REC}))
        (:CastFailed))))
  (if (== (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (Variables|Default|SetRecs {SPLIT(f"({BFL}Welten)", "~")})))"""
W_NEU_AUF = f"""(fn HmNeuAuf ()
  (bind w (UserInterface|CreateWidget "{NWC}" (Widget|GetOwningPlayer)))
  (Variables|Default|SetUnter w)
  (Variables|Default|SetUeberdeckt true)
  (Widget|SetRenderOpacity self 0.0)
  (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
  (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
  (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill"))"""
W_SICH_AUF = f"""(fn HmSicherungenAuf ()
  (if (> (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
    (bind w (UserInterface|CreateWidget "{MENUS}/WBP_AshBackups.WBP_AshBackups_C" (Widget|GetOwningPlayer)))
    (Class|WBPAshBackups|HmWelt :self w :NeuKey {FELD("rec", 0)} :NeuName {FELD("rec", 1)})
    (Variables|Default|SetUnter w)
    (Variables|Default|SetUeberdeckt true)
    (Widget|SetRenderOpacity self 0.0)
    (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
    (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
    (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill")))"""
W_EINST_AUF = f"""(fn HmEinstAuf ()
  ; Welt-Einstellungen: New World im Änderungs-Modus für die gewählte Welt
  (if (> (Utilities|Array|Length (Variables|Default|GetRecs)) 0)
    (bind rec (Utilities|Array|Get(acopy) (Variables|Default|GetRecs) (Variables|Default|GetAuswahl)))
    (bind w (UserInterface|CreateWidget "{NWC}" (Widget|GetOwningPlayer)))
    (Class|WBPAshNewWorld|HmModus :self w :NeuKey {FELD("rec", 0)} :NeuName {FELD("rec", 1)} :NeuReise {ganz(FELD("rec", 6))} :NeuWer {ganz(FELD("rec", 5))})
    (Variables|Default|SetUnter w)
    (Variables|Default|SetUeberdeckt true)
    (Widget|SetRenderOpacity self 0.0)
    (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
    (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
    (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill")))"""


def worlds_knoepfe():
    return {"KnopfEnter": ("KlickEnter", "(CallFunction|HmAktion)"), "KnopfZurueck": ("KlickZurueck", "(CallFunction|HmZurueck)"),
            "KnopfSicherungen": ("KlickSicherungen", "(CallFunction|HmSicherungenAuf)"),
            "KnopfEinst": ("KlickEinst", "(CallFunction|HmEinstAuf)"),
            "KnopfNeu": ("KlickNeu", "(CallFunction|HmNeuAuf)")}


if ABSCHNITT_HM == "worlds_designer":
    zeile = worlds_zeile()
    b = listen_seite(P_WORLDS, "hm.worlds", "hm.w.enter", "hm.w.new", W_WERTE, W_KNOEPFE, "hm.w.empty")
    print(TAG, "Zeile", zeile, "Seite", kompilieren(P_WORLDS))
    speichern()

if ABSCHNITT_HM == "worlds_logik":
    st_ = listen_logik(P_WORLDS, SROWC, "WBPAshSaveRow", f"({BFL}Welten)", worlds_knoepfe(), [("HmJa", [], W_FRAGE_JA), ("HmNeuAuf", [], W_NEU_AUF), ("HmEinstAuf", [], W_EINST_AUF), ("HmSicherungenAuf", [], W_SICH_AUF)],
                       W_AKTION, "(Widget|RemovefromParent self)", W_DETAIL, nur=ARG_HM or None, setzen="SetzenRec", daten_code=W_DATEN)
    print(TAG, "Logik", st_)
    speichern()


if ABSCHNITT_HM == "graph_weg":   # Graphen eines Widget-Blueprints entfernen: <BP-Name> <Graph> ...
    bp_ = f"{MENUS}/{ARG_HM[0]}"
    b = unreal.load_asset(bp_)
    for n in ARG_HM[1:]:
        if n in bt_dsl.graphs(b):
            BT.remove_function_graph(b, n)
            print(TAG, "entfernt", n)
    meine.append(bp_)
    print(TAG, "Graphen", list(bt_dsl.graphs(b)))


if ABSCHNITT_HM == "dsl_lesen":   # DSL von Graphen lesen: <BP-Pfad ab Menus/> <Graph> ...
    bp_ = f"{MENUS}/{ARG_HM[0]}"
    b = unreal.load_asset(bp_)
    print(TAG, "Graphen", list(bt_dsl.graphs(b)))
    for n in ARG_HM[1:]:
        print(TAG, "-----", n)
        print(BT.read_graph_dsl(bt_dsl.graphs(b)[n]))


def seite_auf_code(fname, bp_name):   # Seite im SecondaryMenu des Lobby-Menüs öffnen (Muster M_LADENAUF)
    return f"""(fn {fname} ()
  (bind w (UserInterface|CreateWidget "{MENUS}/{bp_name}.{bp_name}_C" (Widget|GetOwningPlayer)))
  (bind sl (Widget|AddChildtoOverlay (Class|WLobbyMenu|GetSecondaryMenu :self (Variables|Default|GetLobby)) w))
  (Layout|OverlaySlot|SetHorizontalAlignment sl "HAlign_Fill")
  (Layout|OverlaySlot|SetVerticalAlignment sl "VAlign_Fill"))"""


if ABSCHNITT_HM == "main_auf":   # <Funktion>=<Seite> …: Öffner-Funktionen am Hauptmenü anlegen
    b = unreal.load_asset(P_MAIN)
    for paar in ARG_HM:
        fname, bp_name = paar.split("=")
        bt_dsl.write_fn(b, fname, [], seite_auf_code(fname, bp_name))
        print(TAG, "Öffner", fname, "->", bp_name)
    meine.append(P_MAIN)
    kompilieren(P_MAIN)
    speichern()


if ABSCHNITT_HM == "dsl_probe":   # <BP-Name> <Code-Datei>: Code in eine Probe-Funktion schreiben und zurücklesen (Funktion bleibt zum Löschen: graph_weg)
    bp_ = f"{MENUS}/{ARG_HM[0]}"
    b = unreal.load_asset(bp_)
    code_ = open(ARG_HM[1], encoding="utf-8").read()
    name_ = code_.split("(fn ")[1].split()[0]
    try:
        print(bt_dsl.write_fn(b, name_, [], code_))
    except Exception as e:  # noqa: BLE001
        print("FEHLER", str(e)[:1500])


if ABSCHNITT_HM == "bfl_rect":   # ScreenRect(Widget) -> Pos, Size (Bildschirmlage in Pixeln der Ansicht; für Tools/hm_pruefung.py, Muster add_hud.mjs)
    b = bfl_holen()
    if "ScreenRect" in bt_dsl.graphs(b):
        BT.remove_function_graph(b, "ScreenRect")
    v2 = unreal.Vector2D.static_struct()
    bt_dsl.write_fn(b, "ScreenRect", [("Widget", unreal.Widget.static_class()), ("Pos", v2, "out"), ("Size", v2, "out")], """(fn ScreenRect (Widget)
  (bind g (Widget|GetCachedGeometry :self Widget))
  (bind (p0 v0) (UserInterface|Geometry|LocaltoViewport :Geometry g :LocalCoordinate (Math|Vector2D|MakeVector2D 0.0 0.0)))
  (bind (p1 v1) (UserInterface|Geometry|LocaltoViewport :Geometry g :LocalCoordinate (UserInterface|Geometry|GetLocalSize g)))
  (return p0 (- p1 p0)))""")
    print(TAG, "Status", kompilieren(P_BFLD))
    speichern()


# =====================================================================================================================
# Aufgabe 3: Band mit sechs Einträgen und Continue
# =====================================================================================================================
BAND_KEYS = ["hm.continue", "hm.worlds", "hm.coop", "hm.characters", "hm.config", "hm.quit"]
VM = "Variables|WBP_AshMainMenu|Get"
CHAR_AKT = f"({BFL}AktuellerCharakter)"
M_HMINFO = f"""(fn HmInfo ()
  ; Unterzeile von Continue aus den Menü-Daten; Freundes-Welt nicht erreichbar -> gedimmt, Grund, Klick führt nach Worlds
  (bind z (Class|BFLAshMenuDaten|ContinueZeile))
  (Variables|Default|SetOffline (not (Utilities|String|EqualExactly(String) {FELD("z", 4)} "")))
  (if (Variables|Default|GetOffline)
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({VM}E0) :Neu {FMT("hm.offline", FELD("z", 4))})
    (else
      (Class|WBPAshMenuItem|ZusatzSetzen :self ({VM}E0) :Neu {FMT("hm.continue_sub", FELD("z", 0), FELD("z", 1), FELD("z", 2), FELD("z", 3))}))))"""
M_ZEIGEN = f"""(fn Zeigen ()
  (CallFunction|HmInfo)
  (bind liste ({VM}Liste))
  (bind hat (Variables|Default|GetHatStand))
  (bind aw (Variables|Default|GetAuswahl))
  (for i (range 6)
    (bind it (Utilities|Casting|CastToWBP_AshMenuItem :Object (Widget|Panel|GetChildAt liste i))
      (:then
        (Class|WBPAshMenuItem|Zustand :self it :Wahl (== i aw) :Dimm (and (== i 0) (or (not hat) (Variables|Default|GetOffline)))))
      (:CastFailed))))"""
M_BESTAETIGEN = """(fn Bestaetigen ()
  (CallFunction|AshTonBestK)
  (switch Utilities|FlowControl|Switch|SwitchonInt (Variables|Default|GetAuswahl)
    (:0
      (if (Variables|Default|GetOffline)
        (CallFunction|WorldsAuf)
        (else
          (CallFunction|Weiterspielen))))
    (:1
      (CallFunction|WorldsAuf))
    (:2
      (CallFunction|KoopAuf))
    (:3
      (CallFunction|CharactersAuf))
    (:4
      (CallFunction|EinstellungenAuf))
    (:5
      (CallFunction|RueckAuf))))"""

M_NAME = f"""(fn NameSetzen ()
  ; unten rechts: Name des gewählten Charakters, Steam-Bild bleibt
  (Variables|Default|SetNameGesetzt true)
  (Widget|SetText(Text) ({VM}Spielername) {AUS(CHAR_AKT)})
  (bind id (Online|AdvancedFriends|SteamAPI|GetLocalSteamIDFromSteam))
  (if (Online|AdvancedSessions|PlayerInfo|PlayerID|IsValidUniqueNetID id)
    (bind bild (Online|AdvancedFriends|SteamAPI|GetSteamFriendAvatar :UniqueNetId id :AvatarSize "SteamAvatar_Medium")
      (:OnSuccess
        (Appearance|SetBrushfromTexture :self ({VM}Avatar) :Texture bild))
      (:AsyncLoading
        (Variables|Default|SetNameGesetzt false))
      (:OnFailure))))"""

BFL_CONTINUE = ("ContinueZeile", [("Satz", "string", "out")], """(fn ContinueZeile ()
  ; Platzhalter: Charakter;Welt;Tag;Uhr;Host (Host nur gefüllt, wenn die letzte Welt einem Freund gehört, der nicht erreichbar ist)
  (return "Runa;Ashen Vale;12;9:35;"))""")


def schrift(w, g, farbe=None):
    """Nur Schrift und Farbe setzen, der Text bleibt."""
    w.set_editor_property("font", hfont(g))
    w.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin(farbe or g[4])))


def quelle_ersetzen(g, ziel_typ_ende, neu_typ_ende):
    """Eingang jedes Knotens vom Typ …ziel_typ_ende (ToText(String)) von seiner Quelle lösen und an einen neuen Aufruf neu_typ_ende hängen."""
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    ziele = [i for i in infos if str(i.type_id).endswith(ziel_typ_ende)]
    typ = [t for t in typen(g, neu_typ_ende) if t.endswith("|" + neu_typ_ende)][0]
    n = 0
    for z in ziele:
        ein = next(p for p in z.input_pins if str(p.name) not in ("execute", "exec"))
        for c in list(ein.connected_pins):
            BT.break_pins(c, ein.pin_id)
        neu = BT.get_node_infos([BT.create_node(g, typ, unreal.IntPoint(-400, 200 + 120 * n))])[0]
        aus = next(p for p in neu.output_pins if str(p.name) not in ("then", "execute"))
        BT.connect_pins(aus.pin_id, ein.pin_id)
        n += 1
    return n


if ABSCHNITT_HM == "band_daten":
    b = bfl_holen()
    name, params, code = BFL_CONTINUE[0], BFL_CONTINUE[1], BFL_CONTINUE[2]
    bt_dsl.write_fn(b, name, params, code)
    print(TAG, "Status", kompilieren(P_BFLD))
    speichern()

if ABSCHNITT_HM == "band":
    b = unreal.load_asset(P_MAIN)
    for i, k in enumerate(BAND_KEYS):
        w_(P_MAIN, f"E{i}").set_editor_property("Label", st(k))
    bt_dsl.ensure_vars(b, [("Offline", "bool", {})])
    bt_dsl.write_fn(b, "HmInfo", [], M_HMINFO, muss=("ZusatzSetzen",))
    bt_dsl.write_fn(b, "Zeigen", [], M_ZEIGEN, muss=("HmInfo", "Zustand"))
    bt_dsl.write_fn(b, "CharactersAuf", [], seite_auf_code("CharactersAuf", "WBP_AshCharacters"), muss=("CreateWidget",)) if eal.does_asset_exist(f"{MENUS}/WBP_AshCharacters") else print(TAG, "WBP_AshCharacters fehlt noch: CharactersAuf folgt")
    bt_dsl.write_fn(b, "Bestaetigen", [], M_BESTAETIGEN if "CharactersAuf" in bt_dsl.graphs(b) else M_BESTAETIGEN.replace("(CallFunction|CharactersAuf)", '(Development|PrintString "Hauptmenue: Characters folgt (Aufgabe 7)")'), muss=("WorldsAuf",))
    bt_dsl.write_fn(b, "NameSetzen", [], M_NAME, muss=("GetSteamFriendAvatar", "AktuellerCharakter"))
    # Größen-Regel: Unterzeile im Band 8, Untertitel und Versionszeile 9
    for bpn, wn, g in ((P_ITEM, "ZusatzText", G_UNTER_BAND), (P_BAND, "Untertitel", G_INFO), (P_MAIN, "Version", G_INFO)):
        schrift(w_(bpn, wn), g)
        meine.append(bpn)
    meine.append(P_MAIN)
    print(TAG, "Item", kompilieren(P_ITEM), "Band", kompilieren(P_BAND), "Main", kompilieren(P_MAIN))
    speichern()


if ABSCHNITT_HM == "dsl_pruefen":   # Fremd-Klassenaufrufe in den eigenen Graphen finden: <BP-Name> …  (Aufrufe Class|WBP…|… auf andere Widget-Klassen sind verdächtig)
    import re as _re
    for bn in ARG_HM:
        b = unreal.load_asset(f"{MENUS}/{bn}")
        eigen = bn.replace("_", "")
        for gn, g in bt_dsl.graphs(b).items():
            for z in str(BT.read_graph_dsl(g)).splitlines():
                for m in _re.finditer(r"Class\|(WBP[A-Za-z]+|BFL[A-Za-z]+)\|([A-Za-z]+)", z):
                    erlaubt = m.group(1) in (eigen, "WBPAshWindowFrame", "BFLAshMenuDaten") or m.group(2) in ("HmZustand", "HmSetzen", "SetzenRec", "ZusatzSetzen", "Zustand", "Oeffnen")
                    if not erlaubt:
                        print(TAG, "VERDACHT", bn, gn, m.group(0))
        print(TAG, "geprüft", bn)


# =====================================================================================================================
# Korrekturen 11.11. (Prüfung der Bilder band_1920 / worlds_1920): Continue hell bei Stand, Zeilenrand nicht gewählt
# =====================================================================================================================
M_HMINFO2 = f"""(fn HmInfo ()
  ; Unterzeile von Continue aus den Menü-Daten. Leer = kein Stand: Eintrag grau, Satz sagt das. Sonst hell und beim ersten Öffnen gewählt.
  (bind z (Class|BFLAshMenuDaten|ContinueZeile))
  (if (Utilities|String|IsEmpty z)
    (Variables|Default|SetHatStand false)
    (Variables|Default|SetOffline false)
    (if (== (Variables|Default|GetAuswahl) 0)
      (Variables|Default|SetAuswahl 1))
    (Class|WBPAshMenuItem|ZusatzSetzen :self ({VM}E0) :Neu {FMT("hm.continue_none")})
    (else
      (if (not (Variables|Default|GetHatStand))
        (Variables|Default|SetHatStand true)
        (Variables|Default|SetAuswahl 0))
      (Variables|Default|SetOffline (not (Utilities|String|EqualExactly(String) {FELD("z", 4)} "")))
      (if (Variables|Default|GetOffline)
        (Class|WBPAshMenuItem|ZusatzSetzen :self ({VM}E0) :Neu {FMT("hm.offline", FELD("z", 4))})
        (else
          (Class|WBPAshMenuItem|ZusatzSetzen :self ({VM}E0) :Neu {FMT("hm.continue_sub", FELD("z", 0), FELD("z", 1), FELD("z", 2), FELD("z", 3))}))))))"""

if ABSCHNITT_HM == "korr_band":
    b = unreal.load_asset(P_MAIN)
    bt_dsl.write_fn(b, "HmInfo", [], M_HMINFO2, muss=("ZusatzSetzen",))
    meine.append(P_MAIN)
    print(TAG, "Main", kompilieren(P_MAIN))
    speichern()

if ABSCHNITT_HM == "korr_zeile":   # nicht gewählte Zeile: dünner heller Rand (weiß 8 %), gewählt bleibt Goldrand
    for bp_ in (P_SROW,):
        n = w_(bp_, "GrundNormal")
        image(n, brush(draw="ROUNDED_BOX", tint=lin("#121216", 0.5), outline=(1, lin("#FFFFFF", 0.08))))
        meine.append(bp_)
        print(TAG, bp_, kompilieren(bp_))
    speichern()

if ABSCHNITT_HM == "korr_zeile2":   # Goldrand nur bei gewählter Zeile (eingeklappt, wenn nicht gewählt); Rand der Normal-Zeile weiß 8 %
    b = unreal.load_asset(P_SROW)
    image(w_(P_SROW, "GrundNormal"), brush(draw="ROUNDED_BOX", tint=lin("#121216", 0.5), outline=(1, lin("#FFFFFF", 0.08))))
    bt_dsl.write_fn(b, "HmZustand", [("Wahl", "bool")], row_zustand_code().replace("(Variables|Default|GetGrundWahlRef)", "(Variables|WBP_AshSaveRow|GetGrundWahl)"))
    eg = BT.get_graph(b, "EventGraph")
    leeren(eg)
    schreiben(eg, row_tick_code("WBP_AshSaveRow"))
    vis(w_(P_SROW, "GrundWahl"), "COLLAPSED")
    meine.append(P_SROW)
    print(TAG, kompilieren(P_SROW))
    speichern()


if ABSCHNITT_HM == "var_lesen":   # Variablen eines Blueprints: <voller Pfad>
    for p_ in ARG_HM:
        print(TAG, p_, list(BT.list_variables(unreal.load_asset(p_))))


exec(open("G:/Game/Tools/hm_neuewelt.py", encoding="utf-8").read())   # Aufgabe 4: New World

exec(open("G:/Game/Tools/hm_backups.py", encoding="utf-8").read())   # Aufgabe 5: Backups


exec(open("G:/Game/Tools/hm_coop.py", encoding="utf-8").read())   # Aufgabe 6: Join Co-op

exec(open("G:/Game/Tools/hm_chars.py", encoding="utf-8").read())   # Aufgabe 7: Characters
exec(open("G:/Game/Tools/hm_aussehen.py", encoding="utf-8").read())   # Aufgabe 8: Appearance
exec(open("G:/Game/Tools/hm_editor2.py", encoding="utf-8").read())   # Aufgabe 8: Editor-Platz (BP_AshEditorFigur)
exec(open("G:/Game/Tools/hm_anschluss.py", encoding="utf-8").read())   # Anschluss-Plan, Menue-Teil 2
exec(open("G:/Game/Tools/ed42_widgets.py", encoding="utf-8").read())   # ED42: Lager-Titel, Hide clothing
exec(open("G:/Game/Tools/ed43_menue.py", encoding="utf-8").read())   # ED43: Sperre ohne Charakter, Löschen, Log, zuletzt gespielt
