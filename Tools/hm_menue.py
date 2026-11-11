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
REC_WELT = "Key;Name;Tag;Uhr;Zuletzt;Regel(0 Niemand,1 Freunde,2 Alle);Reise(0 nur Welt,1 Ausruestung,2 Alles);Zurueck;Sicherung"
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
