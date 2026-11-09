# U4a Aufgabe 10c/10d/10f/10h/10k (Leitung 09.11., S7even „mach alles fertig“): Tagebuch, Fertigkeiten, Bauen, Tod, Figur im Stil A3.
# Nur Baum, Optik und Anordnung, keine neue Spiellogik. Eigene Datei (u4a_a3.py hat offene Änderungen der Leitung); lädt u4a_a3.py
# als Helfer (rahmen_um, a3-Farben, stil, fach_brush, lage …). Widget-Namen aus H:/ASH/Saved/u4a_a3/<W>__baum.txt (gelesen 09.11.).
# VORBEREITET OHNE EDITOR, UNGEPRÜFT. Vorher Abschnitt „st“ in u4a_a3.py (neue Rahmentitel frame.quest/survivor/agility/power).
# Aufruf je Abschnitt (kein Play, Oberfläche Englisch):
#   ue_remote.py "G:/Game/Tools/u4a_a3_u10.py <abschnitt>" --project Ash --timeout 300
# Abschnitte: u10c_tagebuch | u10d_fertigkeiten | u10f_bauen | u10h_tod | u10k_figur
import sys

U10 = sys.argv[1] if len(sys.argv) > 1 else ""
sys.argv = [sys.argv[0], "-"]   # u4a_a3.py nur als Helfer laden: kein Abschnitt heißt „-“
exec(open("G:/Game/Tools/u4a_a3.py", encoding="utf-8").read())
TAG = "Ash u10:"
# Speicher-Sperre (Leitung 09.11., Vorfall kaelte): speichern() speichert nicht, wenn in diesem Lauf ein Blueprint mit Fehler kompilierte.
_KOMPILIEREN_U4B, _SPEICHERN_U4B, _KOMPILIER_FEHLER = kompilieren, speichern, []


def kompilieren(bp):
    st = _KOMPILIEREN_U4B(bp)
    if "ERROR" in str(st).upper():
        _KOMPILIER_FEHLER.append(bp)
    return st


def speichern():
    if _KOMPILIER_FEHLER:
        raise RuntimeError(f"Kompilierfehler, NICHT gespeichert: {_KOMPILIER_FEHLER} (Editor ohne Speichern neu starten)")
    _SPEICHERN_U4B()
KOPF_FARBE = lin("#D9A84A")   # Zeilenkopf wie WBP_AshSettingRow.Kopf (Oswald 13, Sperrung 80, groß)
TEXT_HELL2 = lin("#D8CFBE")


def pruefe(bp, namen):
    unreal.load_asset(bp)
    fehlt = [n for n in namen if not w_(bp, n)]
    if fehlt:
        raise RuntimeError(f"{bp}: Widgets fehlen {fehlt} (Baum neu lesen: u4a_a3.py lesen_rest)")


def kasten_um(bp, inhalt, kname):
    """Leere Border mit Platz und Slot-Werten des Inhalts davor, damit rahmen_um den Inhalt hineinziehen kann (idempotent)."""
    if w_(bp, kname):
        return
    par = eltern(bp, inhalt)
    alt = w_(bp, inhalt).get_editor_property("slot")
    add(bp, C["Border"], kname, par, kinder(bp, par).index(inhalt))
    neu = w_(bp, kname).get_editor_property("slot")
    for pr in ("padding", "horizontal_alignment", "vertical_alignment", "size", "layout_data", "z_order"):
        try:
            neu.set_editor_property(pr, alt.get_editor_property(pr))
        except Exception:
            pass


def rahmen(bp, inhalt, kname, titel, kopf=None):
    kasten_um(bp, inhalt, kname)
    rahmen_um(bp, kname, inhalt, kname + "Rahmen", titel, kopf)
    w_(bp, kname + "Rahmen").set_editor_property("SelbstOeffnen", True)   # öffnet mit der Rahmen-Animation (0,6 s)


def linie_unten(bp, overlay, name):
    """Haarlinie 1 px unten wie WBP_AshSettingRow.Linie."""
    ln = add(bp, C["Image"], name, overlay)
    image(ln, brush(size=(1, 1)), lin("#FFFFFF", 0.06))
    slot(ln, h="FILL", v="BOTTOM")
    vis(ln, "HIT_TEST_INVISIBLE")


def ohne_grund(w, pad=None):
    w.set_editor_property("background", brush(draw="NO_DRAW_TYPE"))
    if pad:
        w.set_editor_property("padding", unreal.Margin(*pad))


def spur(pb):   # Fortschritt wie Schieber-Spur (§3b), Füllung bleibt
    st = pb.get_editor_property("widget_style")
    st.set_editor_property("background_image", brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.45), outline=(1, lin("#C9963E", 0.45))))
    pb.set_editor_property("widget_style", st)


def hud_kasten():   # §3 HUD-Kasten rgba(8,8,10,.6), Saum wie Fach
    return brush(draw="ROUNDED_BOX", tint=lin("#08080A", 0.6), outline=(1, lin("#C9963E", 0.32)))


def taste_grund():  # Tasten-Kästchen wie taste_box
    return brush(draw="ROUNDED_BOX", tint=KNOPF_GRUND, outline=(1, KNOPF_RAND))


def knopf_a3(bp, name, inhalt):
    """Nebenknopf (dunkel, Messingrand, Schein) mit Innenabstand 11/7; Inhalt = Box im Button."""
    w_(bp, name).set_editor_property("widget_style", knopf_stil(False))
    knopf_schein(bp, name)
    slot(w_(bp, inhalt), pad=(11, 7, 11, 7), h="CENTER", v="CENTER")


def messing_zeile(bp, border, text, bild=None):
    """Gelber Balken -> schlanke Messing-Zeile: Grund Messing 12 %, Rand 1 px Messing 45 %, Kopfschrift Oswald 13."""
    b = w_(bp, border)
    b.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#C9963E", 0.12), outline=(1, lin("#C9963E", 0.45))))
    b.set_editor_property("padding", unreal.Margin(10, 4, 10, 4))
    stil(w_(bp, text), font("F_AshOswald", "Regular", 13, 80), KOPF_FARBE)
    if bild:
        w_(bp, bild).set_editor_property("color_and_opacity", HELL)


def farbtext(c):
    return f"(R={c.r:.6f},G={c.g:.6f},B={c.b:.6f},A={c.a:.6f})"


def farben_tauschen(bp, graph, tausch):
    """Nur feste Farbwerte an vorhandenen Knoten ersetzen (keine neue Logik): tausch = [(Knotentyp-Teil, alter Wert-Anfang, neuer Wert)]."""
    b = unreal.load_asset(bp)
    n = 0
    for ni in BT.get_node_infos(BT.find_nodes(BT.get_graph(b, graph), "")):
        for typ, alt, neu in tausch:
            if typ in str(ni.type_id):
                for p in ni.input_pins:
                    if str(p.value).startswith(alt):
                        BT.set_pin_value(p.pin_id, neu)
                        n += 1
    print(TAG, bp.rsplit("/", 1)[1], graph, "Farbwerte getauscht", n)


def feld_grund(w, dunkel_):
    """Kasten, den der Graph per SetBrushColor einfärbt: Pinsel weiß mit Rand, Grundfarbe über brush_color (sonst bleibt alles schwarz)."""
    w.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#FFFFFF"), outline=(1, lin("#C9963E", 0.32))))
    w.set_editor_property("brush_color", dunkel_)


MESSING_AKTIV = lin("#C9963E", 0.35)


def fertig(liste):
    for p in dict.fromkeys(liste):
        meine.append(p)
        kompilieren(p)
    speichern()


# ===================== 10c Tagebuch (§3): Rahmen um Liste und Detail, Messing-Zeile, Knöpfe =====================
if U10 == "u10c_tagebuch":
    pm, pq, pc, pl, pr = pfad("W_Menu"), pfad("W_QuestInformation"), pfad("W_QuestLogCategory"), pfad("W_Quest_InQuestLog"), pfad("W_RewardItem")
    pruefe(pm, ["QuestLogPanel", "W_QuestInformation", "Image_47", "HorizontalBox_1"])
    pruefe(pq, ["Border", "TextBlock_146", "Image_100", "Border_0", "Border_1", "Border_2", "QuestTitle", "QuestOverviewText",
                "Description_Text", "TextBlock", "Level_Text", "QuestMode_Text", "MaxPlayers_Text", "Interaction_Button",
                "Interaction_Button_1", "Invite_Button", "HorizontalBox_157", "HorizontalBox", "HorizontalBox_158",
                "Button_Text", "Button_Text_1", "TextBlock_0"])
    pruefe(pc, ["Border_0", "TextBlock_146", "Image_100"])
    pruefe(pl, ["Border_0", "Quest_Name", "Quest_Level"])
    pruefe(pr, ["Border_29", "AmountText", "Name"])
    # zwei Kästen wie im Inventar: links Liste „Journal“, rechts Auftrag „Quest“; Trennstrich entfällt
    rahmen(pm, "QuestLogPanel", "AshQList", "Journal")
    rahmen(pm, "W_QuestInformation", "AshQInfo", "Quest")
    vis(w_(pm, "Image_47"), "COLLAPSED")
    # Auftrag: gelber Balken „MAIN QUEST“ -> Messing-Zeile, Kästen innen wie Fächer, Schrift nach §3a
    messing_zeile(pq, "Border", "TextBlock_146", "Image_100")
    for b in ("Border_0", "Border_1", "Border_2"):
        w_(pq, b).set_editor_property("background", fach_brush())
    w_(pq, "Border_1").set_editor_property("padding", unreal.Margin(10, 6, 10, 6))
    w_(pq, "Border_2").set_editor_property("padding", unreal.Margin(10, 6, 10, 6))
    stil(w_(pq, "QuestTitle"), font("F_AshCinzel", "SemiBold", 30, 60), TITEL_A3, upper=False)
    stil(w_(pq, "QuestOverviewText"), font("F_AshOswald", "Regular", 13, 80), KOPF_FARBE)
    stil(w_(pq, "Description_Text"), font("F_AshSourceSans", "Regular", 15), TEXT_HELL2, upper=False)
    for t in ("TextBlock", "QuestMode_Text"):
        stil(w_(pq, t), font("F_AshSourceSans", "Regular", 13), NEBEN)
    for t in ("Level_Text", "MaxPlayers_Text"):
        stil(w_(pq, t), font("F_AshOswald", "Regular", 15), TEXT_A3, upper=False)
    for k, inhalt in (("Interaction_Button", "HorizontalBox_157"), ("Interaction_Button_1", "HorizontalBox"), ("Invite_Button", "HorizontalBox_158")):
        knopf_a3(pq, k, inhalt)
    for t in ("Button_Text", "Button_Text_1", "TextBlock_0"):
        stil(w_(pq, t), font("F_AshOswald", "Regular", 13, 60), HELL)
    # Liste: Gruppenkopf ebenfalls Messing-Zeile, Einträge wie Fächer
    messing_zeile(pc, "Border_0", "TextBlock_146", "Image_100")
    feld_grund(w_(pl, "Border_0"), lin("#0A0908", 0.45))   # aktiver Auftrag: Graph färbt grün -> Messing
    farben_tauschen(pl, "Load Quest Log Widget", [("SetBrushColor", "(R=0.150948,G=0.500000", farbtext(MESSING_AKTIV))])
    stil(w_(pl, "Quest_Name"), font("F_AshSourceSans", "Regular", 15), TEXT_A3, upper=False)
    stil(w_(pl, "Quest_Level"), font("F_AshSourceSans", "Regular", 12), NEBEN, upper=False)
    # Belohnungen wie Fächer, Zahl Oswald (Signalfarbe bleibt)
    w_(pr, "Border_29").set_editor_property("background", fach_brush())
    stil(w_(pr, "Name"), font("F_AshSourceSans", "Regular", 15), TEXT_A3, upper=False)
    w_(pr, "AmountText").set_editor_property("font", font("F_AshOswald", "Regular", 15))
    fertig([pm, pq, pc, pl, pr])


# ===================== 10d Fertigkeiten (§7): drei Kästen mit Rahmen, Werte-Zeilen wie WBP_AshSettingRow =====================
SK_REIHEN = [("Border_6", "Overlay_2", "TextBlock_2", "Level_Text"), ("Border_8", "Overlay_3", "TextBlock_4", "XP_Text"),
             ("Border_5", "Overlay_4", "TextBlock_6", "NextLevel_Text")]

if U10 == "u10d_fertigkeiten":
    pk, ps, pt = pfad("W_SkillCategoryMenu"), pfad("W_SkillCategory"), pfad("W_SkillTreeMenu")
    pruefe(pk, ["W_SkillCategory_2", "W_SkillCategory_3", "W_SkillCategory_4"])
    pruefe(ps, ["Border_0", "Border_1", "Border_2", "Border_3", "Border_4", "SizeBox_1", "ProgressBar", "Overlay_5", "TextBlock_8",
                "Points_Text"] + [x for r in SK_REIHEN for x in r])
    # Reihenfolge im Bild r_fertigkeiten.png: Survivor, Agility, Power (Instanzen _2, _3, _4); Titel fest, der Name im Kasten entfällt
    for inst, titel in (("W_SkillCategory_2", "Survivor"), ("W_SkillCategory_3", "Agility"), ("W_SkillCategory_4", "Power")):
        rahmen(pk, inst, "AshSk" + inst[-1], titel)
    vis(w_(ps, "SizeBox_1"), "COLLAPSED")   # Kopf „SURVIVOR / Level“ steht jetzt im Rahmen
    for b in ("Border_1", "Border_2", "Border_4"):
        ohne_grund(w_(ps, b))
    for b, ov, lab, wert in SK_REIHEN:   # Zeile: kein Kasten, Haarlinie unten, Name links, Zahl rechts
        ohne_grund(w_(ps, b), (10, 7, 10, 7))
        linie_unten(ps, ov, "AshLinie_" + b)
        stil(w_(ps, lab), font("F_AshSourceSans", "Regular", 15), TEXT_A3, upper=False)
        stil(w_(ps, wert), font("F_AshOswald", "Regular", 15), TEXT_A3, upper=False)
        slot(w_(ps, wert), h="RIGHT", v="CENTER")
    ohne_grund(w_(ps, "Border_3"), (10, 7, 10, 7))   # Punkte: Kopf links, Zahl groß rechts
    linie_unten(ps, "Overlay_5", "AshLinie_Border_3")
    stil(w_(ps, "TextBlock_8"), font("F_AshOswald", "Regular", 13, 80), KOPF_FARBE)
    stil(w_(ps, "Points_Text"), font("F_AshOswald", "Regular", 24), HELL, upper=False)
    slot(w_(ps, "Points_Text"), h="RIGHT", v="CENTER")
    spur(w_(ps, "ProgressBar"))
    liste = [pk, ps]
    if eal.does_asset_exist(pt):   # Fertigkeitsbaum einer Gruppe: gleiche Zeilen-Optik, Kästen wie Fächer
        unreal.load_asset(pt)
        for b in ("Border_0", "Border_1", "Border_2", "Border_3", "Border_5", "Border_6", "Border_7"):
            if w_(pt, b):
                w_(pt, b).set_editor_property("background", fach_brush())
        for lab in ("TextBlock_5", "TextBlock_6", "TextBlock_7", "TextBlock_2"):
            if w_(pt, lab):
                stil(w_(pt, lab), font("F_AshSourceSans", "Regular", 15), TEXT_A3, upper=False)
        for z in ("Level_Text", "XP_Text", "NextLevel_Text"):
            if w_(pt, z):
                stil(w_(pt, z), font("F_AshOswald", "Regular", 15), TEXT_A3, upper=False)
        for k in ("TextBlock_12", "TextBlock_15", "Status_Text"):
            if w_(pt, k):
                stil(w_(pt, k), font("F_AshOswald", "Regular", 13, 80), KOPF_FARBE)
        if w_(pt, "SkillCategory_Text"):
            stil(w_(pt, "SkillCategory_Text"), font("F_AshCinzel", "SemiBold", 24, 60), TITEL_A3, upper=False)
        if w_(pt, "SkillName_Text"):
            stil(w_(pt, "SkillName_Text"), font("F_AshCinzel", "SemiBold", 20, 60), TITEL_A3, upper=False)
        if w_(pt, "SkillPoints_Text"):
            stil(w_(pt, "SkillPoints_Text"), font("F_AshOswald", "Regular", 24), HELL, upper=False)
        if w_(pt, "Description_Text"):
            stil(w_(pt, "Description_Text"), font("F_AshSourceSans", "Regular", 15), TEXT_HELL2, upper=False)
        if w_(pt, "ProgressBar"):
            spur(w_(pt, "ProgressBar"))
        liste.append(pt)
    fertig(liste)


# ===================== 10f Bauen: HUD-Stil (Kasten 60 %, Tasten als Kästchen, Source Sans 13) =====================
if U10 == "u10f_bauen":
    pres, pinfo = pfad("W_BuildingResources"), pfad("W_BuildingInfo")
    pruefe(pres, ["txtMode", "SelectBuildHelp", "Border_1", "Resources", "Image_4", "Image", "InputText", "InputText_1",
                  "TextHold", "TextInteract", "TextHold_1", "TextInteract_1", "Overlay_5", "Overlay"])
    pruefe(pinfo, ["TextFuel", "BuildingHealth"])
    for b in ("SelectBuildHelp", "Border_1"):
        w_(pres, b).set_editor_property("background", hud_kasten())
        w_(pres, b).set_editor_property("padding", unreal.Margin(12, 6, 12, 6))
    stil(w_(pres, "txtMode"), font("F_AshOswald", "Regular", 13, 80), KOPF_FARBE, shadow=SCHATTEN)
    for t in ("TextHold", "TextInteract", "TextHold_1", "TextInteract_1"):
        stil(w_(pres, t), font("F_AshSourceSans", "Regular", 13), TEXT_A3, upper=False, shadow=SCHATTEN)
    for bild, t in (("Image_4", "InputText"), ("Image", "InputText_1")):   # Paket-Tastenbild -> Ash-Kästchen
        image(w_(pres, bild), taste_grund())
        stil(w_(pres, t), font("F_AshOswald", "Regular", 13), HELL, upper=False)
        slot(w_(pres, t), pad=(6, 2, 6, 2), h="CENTER", v="CENTER")
    stil(w_(pinfo, "TextFuel"), font("F_AshOswald", "Regular", 13), TEXT_A3, upper=False, shadow=SCHATTEN)
    spur(w_(pinfo, "BuildingHealth"))
    liste = [pres, pinfo]
    for n in ("W_RadialPart", "W_RadialPart_Building"):   # Bau-Rad: Beschreibung wie HUD-Text (Rad-Grafik bleibt)
        p = pfad(n)
        pruefe(p, ["TextBlock_50", "TextBlock"])
        stil(w_(p, "TextBlock_50"), font("F_AshCinzel", "SemiBold", 18, 60), TITEL_A3, upper=False, shadow=SCHATTEN)
        stil(w_(p, "TextBlock"), font("F_AshSourceSans", "Regular", 13), TEXT_A3, upper=False, shadow=SCHATTEN)
        liste.append(p)
    fertig(liste)


# ===================== 10h Tod: W_Defeated und Niedergeschlagen-Anzeige in W_PlayerStats =====================
if U10 == "u10h_tod":
    pd = pfad("W_Defeated")
    pruefe(pd, ["TextBlock_30", "LevelText"])
    stil(w_(pd, "TextBlock_30"), font("F_AshCinzel", "SemiBold", 40, 120), TITEL_A3, shadow=SCHATTEN)
    stil(w_(pd, "LevelText"), font("F_AshSourceSans", "Regular", 18), TEXT_A3, upper=False, shadow=SCHATTEN)
    pruefe(P_STATS, ["TextKnocked", "TextHold", "TextInteract", "KnockedButtonImg", "InputText", "Image_68"])
    stil(w_(P_STATS, "TextKnocked"), font("F_AshCinzel", "SemiBold", 32, 120), TITEL_A3, shadow=SCHATTEN)
    for t in ("TextHold", "TextInteract"):
        stil(w_(P_STATS, t), font("F_AshSourceSans", "Regular", 15), TEXT_A3, upper=False, shadow=SCHATTEN)
    image(w_(P_STATS, "KnockedButtonImg"), taste_grund())   # Taste als Kästchen
    stil(w_(P_STATS, "InputText"), font("F_AshOswald", "Regular", 13), HELL, upper=False)
    slot(w_(P_STATS, "InputText"), pad=(6, 2, 6, 2), h="CENTER", v="CENTER")
    image(w_(P_STATS, "Image_68"), hud_kasten())             # Grund der Hinweiszeile wie HUD-Kasten
    fertig([pd, P_STATS])


# ===================== 10k Figur (Lobby): Rahmen „Character“, Zeilen wie Einstellungen, Farbfelder wie Fächer =====================
if U10 == "u10k_figur":
    pc = pfad("W_Customization")
    pruefe(pc, ["ScrollBox_0", "VerticalBox_0", "TextBlock"])
    rahmen(pc, "ScrollBox_0", "AshFig", "Character", "VerticalBox_0")   # Kopf „CUSTOMIZATION“ steht jetzt im Rahmen
    liste = [pc]
    for n in ("W_Customization_Color", "W_Customization_Item", "W_Customization_Gender"):
        p = pfad(n)
        pruefe(p, ["Border_0", "Text"])
        feld_grund(w_(p, "Border_0"), lin("#020202", 0.6))   # wie der Graph beim Verlassen setzt
        w_(p, "Border_0").set_editor_property("padding", unreal.Margin(10, 7, 10, 7))
        if n != "W_Customization_Color":   # Maus/Fokus: Paket-Orange mit schwarzer Schrift -> Messing, Schrift bleibt hell
            farben_tauschen(p, "EventGraph", [("SetBrushColor", "(R=1.000000,G=0.520000", farbtext(MESSING_AKTIV)),
                                              ("ContentColor", "(R=0.000000,G=0.000000,B=0.000000", farbtext(lin("#FFFFFF")))])
        stil(w_(p, "Text"), font("F_AshOswald", "Regular", 13, 80), KOPF_FARBE)
        if w_(p, "ItemName"):
            stil(w_(p, "ItemName"), font("F_AshSourceSans", "Regular", 15), TEXT_A3, upper=False)
        for k in ("Previous", "Next"):   # Pfeilknöpfe: Ash-Knopf ohne Schein (Inhalt ist ein Bild)
            if w_(p, k):
                w_(p, k).set_editor_property("widget_style", knopf_stil(False))
        liste.append(p)
    pb = pfad("W_ColorButton")   # Farbfeld: Grund weiß (SetBackgroundColor färbt), Rand wie Fach, Maus 2 px hell
    pruefe(pb, ["Button_41"])
    st = unreal.ButtonStyle()
    n_ = brush(draw="ROUNDED_BOX", tint=lin("#FFFFFF"), outline=(1, lin("#C9963E", 0.32)))
    h_ = brush(draw="ROUNDED_BOX", tint=lin("#FFFFFF"), outline=(2, HELL))
    for k, b in (("normal", n_), ("hovered", h_), ("pressed", h_), ("disabled", n_)):
        st.set_editor_property(k, b)
    w_(pb, "Button_41").set_editor_property("widget_style", st)
    liste.append(pb)
    fertig(liste)


# ===================== Leitung 09.11.: Tagebuch-Liste so hoch wie die Quest (Bild r_tagebuch: Liste nur so hoch wie ihr Inhalt) =====================
if U10 == "u10c_hoehe":
    p = pfad("W_Menu")
    unreal.load_asset(p)
    sl = w_(p, "AshQList").get_editor_property("slot")
    sl.set_editor_property("vertical_alignment", unreal.VerticalAlignment.V_ALIGN_FILL)
    meine.append(p)
    kompilieren(p)
    speichern()


# ===================== F17 (Leitung 09.11.): Paket-Suchfeld „Search“ in Herstellen nie einblenden (Ash hat AshCSearch) =====================
# Das Paket setzt es bei Maus/Tastatur auf „Visible“ (EventGraph: select HasGamepadInput "Collapsed" "Visible") -> zweites Suchfeld.
if U10 == "f17_suche":
    p = pfad("W_Crafting")
    b = unreal.load_asset(p)
    n = 0
    for ni in BT.get_node_infos(BT.find_nodes(BT.get_graph(b, "EventGraph"), "")):
        for pin in ni.input_pins:
            if str(pin.value) == "Visible" and not list(pin.connected_pins) and "Select" in str(ni.type_id):
                BT.set_pin_value(pin.pin_id, "Collapsed")
                n += 1
    print(TAG, "Search-Zweige auf Collapsed", n)
    vis(w_(p, "Search"), "COLLAPSED")
    meine.append(p)
    kompilieren(p)
    speichern()


# ===================== F12 (Leitung 09.11.): Feuer-Fächer gleich groß, leere Art ohne „0“ =====================
FACH_ZAEHLEN2 = """(fn ZaehlenK ()
  (bind inv (Class|BFLShortcuts|GetInventoryComponent (Widget|GetOwningPlayer)))
  (bind n (Default|FindItemAmount inv (Variables|Default|GetItemID)))
  (if (> n 0)
    (Widget|SetText(Text) (Variables|WBP_AshFeuerFach|GetZahl) (Utilities|Text|ToText(String) (Utilities|String|ToString(Integer) n)))
    (Widget|SetRenderOpacity self 1.0)
    (else
      (Widget|SetText(Text) (Variables|WBP_AshFeuerFach|GetZahl) (Utilities|Text|ToText(String) ""))
      (Widget|SetRenderOpacity self 0.35))))"""

if U10 == "f12_feuer":
    p = f"{MENUS}/WBP_AshFeuerFach"
    b = unreal.load_asset(p)
    g = BT.get_graph(b, "ZaehlenK")
    leeren(g)
    schreiben(g, FACH_ZAEHLEN2)
    sb = w_(p, "Groesse")
    sb.set_width_override(56)
    sb.set_height_override(56)
    meine.append(p)
    kompilieren(p)
    speichern()


# ===================== Prüfer 09.11.: gesperrter Hauptknopf lesbar (Gold auf Gold) =====================
# Schrift nimmt die Vordergrundfarbe des Knopfs: aktiv Gold-Grund + dunkle Schrift, gesperrt dunkler Grund + helle Schrift.
if U10 == "hauptknopf":
    p = P_CRAFT
    unreal.load_asset(p)
    btn = w_(p, "ButtonCraftItem")
    st = btn.get_editor_property("widget_style")
    st.set_editor_property("disabled", knopf_stil(False).get_editor_property("normal"))
    dunkel_fg = unreal.SlateColor(specified_color=lin("#1A130A"))
    for f in ("normal_foreground", "hovered_foreground", "pressed_foreground"):
        st.set_editor_property(f, dunkel_fg)
    st.set_editor_property("disabled_foreground", unreal.SlateColor(specified_color=lin("#B5AB97")))
    btn.set_editor_property("widget_style", st)
    fg = unreal.SlateColor()
    fg.set_editor_property("color_use_rule", unreal.SlateColorStylingMode.USE_COLOR_FOREGROUND)
    b = baum(p)
    n = 0
    for name, kl, par, _ in b:
        if kl == "TextBlock" and "ButtonCraftItem" in vorfahren(b, name):
            if any(v.endswith("K") or v.endswith("_K") for v in vorfahren(b, name)):   # Tasten-Kästchen behält helle Schrift
                w_(p, name).set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=HELL))
                continue
            w_(p, name).set_editor_property("color_and_opacity", fg)
            n += 1
    print(TAG, "Hauptknopf: Texte mit Vordergrundfarbe", n)
    meine.append(p)
    kompilieren(p)
    speichern()


# ===================== Sprache L2b Art a (Leitung 09.11.): feste Graph-Texte über ST_AshUI =====================
# Je Zeile der Umsetzungsliste (art a/b+a): in Widget/Funktion jedes ToText(String) mit Literal = Englisch oder Deutsch des Schlüssels
# durch MakeTextfromStringTable(Advanced)(ST_AshUI, Key) ersetzen (Ausgänge umgesteckt, alter Knoten gelöscht).
def l2b_ersetze(g, texte, key, kp):
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    n = 0
    for ni in infos:
        if not str(ni.type_id).endswith("ToText(String)"):
            continue
        pin = next((p for p in ni.input_pins if str(p.name) == "InString"), None)
        if pin is None or list(pin.connected_pins) or str(pin.value).strip() not in texte:
            continue
        ziele = [c for p in ni.output_pins for c in p.connected_pins]
        neu = BT.get_node_infos([BT.create_node(g, "Utilities|Text|MakeTextfromStringTable(Advanced)", unreal.IntPoint(0, 0))])[0]
        for p in neu.input_pins:
            if str(p.name) == "TableId":
                BT.set_pin_value(p.pin_id, ST_ID)
            elif str(p.name) == "Key":
                BT.set_pin_value(p.pin_id, key)
        aus = next(p for p in neu.output_pins if str(p.name) == "ReturnValue")
        BT.delete_node(ni.node)
        for z in ziele:
            BT.connect_pins(aus.pin_id, z)
        n += 1
    return n


if U10 == "l2b_a":
    import csv as _c, collections as _col
    tab = {z["Key"]: (z["SourceString"].strip(), z["de"].strip()) for z in _c.DictReader(open(ST_CSV, encoding="utf-8"))}
    zeilen = [z for z in _c.DictReader(open("G:/Game/Tools/ash_tables/ash_st_texte_umsetzung.csv", encoding="utf-8")) if z["art"] in ("a", "b+a") and z["key"]]
    zahl, fehlt = _col.Counter(), []
    for z in zeilen:
        key = z["key"].split()[0]
        if key not in tab:
            fehlt.append((z["widget"], key, "kein Key")); continue
        p = pfad(z["widget"])
        if not eal.does_asset_exist(p):
            fehlt.append((z["widget"], key, "kein Widget")); continue
        b = unreal.load_asset(p)
        gn = [x.get_name() for x in BT.list_graphs(b) if x.get_name() == z["funktion"]] or ["EventGraph"]
        n = l2b_ersetze(BT.get_graph(b, gn[0]), set(tab[key]), key, p)
        if n:
            zahl[z["widget"]] += n
            meine.append(p)
        else:
            fehlt.append((z["widget"], key, z["funktion"]))
    print(TAG, "L2b a ersetzt", dict(zahl), "ohne Treffer", len(fehlt))
    for f in fehlt[:40]:
        print(TAG, "OHNE", ascii(f))
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()


# ===================== Prüfer 2.1/2.4 (Leitung 09.11.): Rauten-Zahlen lesbar, Feuer-Anordnung wie Inventar (Rucksack links) =====================
if U10 == "f13_rauten":
    ps = P_STATS
    unreal.load_asset(ps)
    for k in ("Hunger", "Thirst", "Cold", "Heat", "Poison", "Air"):
        w = w_(ps, f"AshD{k}_N")
        if w:
            fi = w.get_editor_property("font")
            fi.set_editor_property("size", 14)
            w.set_editor_property("font", fi)
            w.set_editor_property("shadow_offset", unreal.Vector2D(0, 1))
            w.set_editor_property("shadow_color_and_opacity", lin("#000000", 0.9))
    meine.append(ps)
    p = P_INV
    b = unreal.load_asset(p)
    g = BT.get_graph(b, "AshLayout")
    n = 0
    for ni in BT.get_node_infos(BT.find_nodes(g, "")):
        for pin in ni.input_pins:
            if str(pin.value) == "(Minimum=(X=0.282500,Y=0.120000),Maximum=(X=0.717500,Y=0.660000))":
                n += 1   # Fall 1 (Herstellen) und 3 (Feuer) haben denselben Wert; nur Feuer ändern: Fall 3 ist der zweite Treffer
    treffer = 0
    for ni in BT.get_node_infos(BT.find_nodes(g, "")):
        for pin in ni.input_pins:
            if str(pin.value) == "(Minimum=(X=0.282500,Y=0.120000),Maximum=(X=0.717500,Y=0.660000))":
                treffer += 1
                if treffer == 2:
                    BT.set_pin_value(pin.pin_id, "(Minimum=(X=0.050000,Y=0.120000),Maximum=(X=0.490100,Y=0.660000))")
    s = w_(p, "AshRefineryBox").get_editor_property("slot")
    ld = s.get_editor_property("layout_data"); an = ld.get_editor_property("anchors")
    an.set_editor_property("minimum", unreal.Vector2D(0.5055, 0.12)); an.set_editor_property("maximum", unreal.Vector2D(0.73, 0.83))
    ld.set_editor_property("anchors", an); s.set_editor_property("layout_data", ld)
    print(TAG, "Anker-Treffer", n)
    meine.append(p)
    for x in (ps, p):
        kompilieren(x)
    speichern()


# ===================== Sprache L2b Art b (Leitung 09.11.): Format-Texte und Hilfsfunktionen übersetzt (UNGEPRÜFT) =====================
# Muster wie u4b „sprache_einstellungen“: AshTxK (src:<Englisch> aus ST_AshUI, sonst Text selbst) je Blueprint unter eigenem Namen
# (CallFunction|Name löst sonst auf gleichnamige Funktionen anderer Blueprints auf), Muster holen, {0}/{1} per String|Replace füllen.
# AshTxK-Aufrufe stehen immer als eigene (bind …). Nur skripteigene Funktionen aus u4b_menue.py werden neu geschrieben (aus den
# Konstanten dort); AshBenchTick (W_Inventory) wird gelesen und nur in der einen Zeile geändert.
# Offen (nächster Schub): Lager (Code/Aufbruch/Rauswurf), Koop-Code, Hilfe-Seitenzahl, Weltzeile, Karte (Art · m), Händlerposten (je).
def txk_fn(bp, name):
    b = unreal.load_asset(bp)
    g = graph_neu(b, name, [("S", "string", True), ("T", "text", False)])
    BT.compile_blueprint(b, True)
    schreiben(g, ASH_TXK.replace("(fn AshTxK (S)", f"(fn {name} (S)", 1))
    BT.compile_blueprint(b, True)


def neu_schreiben(bp, graph, code):
    b = unreal.load_asset(bp)
    g = BT.get_graph(b, graph)
    if g is None:
        raise RuntimeError(f"{bp}: Graph {graph} fehlt")
    leeren(g)
    schreiben(g, code)


def _t(v):
    return f"(Utilities|String|ToString(Text) {v})"


def _rp(s, a, b_):
    return f'(Utilities|String|Replace {s} "{a}" {b_})'


def _txk(var, fn, en):
    return f'(bind {var} (CallFunction|{fn} :S "{en}"))'


L_ORT = """(fn OrtName (Level)
  (bind t1 (CallFunction|TXK :S "Aschtal"))
  (bind t2 (CallFunction|TXK :S "Proving grounds"))
  (bind t3 (CallFunction|TXK :S "unknown place"))
  (if (Utilities|String|EqualExactly(String) Level "L_AshWorld")
    (return (Utilities|String|ToString(Text) t1))
    (elif (Utilities|String|EqualExactly(String) Level "L_AshTests")
      (return (Utilities|String|ToString(Text) t2))
      (else
        (return (Utilities|String|ToString(Text) t3))))))"""
_TAG = "(Utilities|String|ToString(Integer) tag)"
L_TAGUHR = _ersetze(_ersetze(N_TAGUHR,
    f"""          (bind uhr ({SV}GetAshUhrzeit :self Sv))""",
    f"""          (bind uhr ({SV}GetAshUhrzeit :self Sv))
          {_txk("m1", "TXK", "Day {0}")}
          {_txk("m2", "TXK", "Day {0} · {1}")}
          {_txk("m3", "TXK", "Day {0}, {1}")}"""),
    f"(return {ap(chr(34) + 'Tag ' + chr(34), _TAG)})", f'(return {_rp(_t("m1"), "{0}", _TAG)})')
L_TAGUHR = _ersetze(L_TAGUHR, f"""(return {ap(chr(34) + 'Tag ' + chr(34), _TAG, '(select Komma ", " " · ")', 'ut')})""",
                    f"""(return {_rp(_rp(f'(select Komma {_t("m3")} {_t("m2")})', "{0}", _TAG), "{1}", "ut")})""")
L_HERKUNFT = f"""(fn HerkunftText (Sv)
  (bind ta (CallFunction|TXK :S "Autosave"))
  (Utilities|IsValid Sv
    (:"Is Not Valid"
      (return {_t("ta")}))
    (:"Is Valid"
      (if (Utilities|String|IsEmpty ({SV}GetAshHerkunft :self Sv))
        (return {_t("ta")})
        (else
          (bind th (CallFunction|TXK :S ({SV}GetAshHerkunft :self Sv)))
          (return {_t("th")}))))))"""
L_DATUM = _ersetze(_ersetze(_ersetze(N_DATUM,
    "      (if (== tag heute)", f"""      {_txk("mh", "TXK", "today {0}")}
      {_txk("mg", "TXK", "yesterday {0}")}
      (if (== tag heute)"""),
    f"(return {ap(chr(34) + 'heute ' + chr(34), 'uhr')})", f'(return {_rp(_t("mh"), "{0}", "uhr")})'),
    f"(return {ap(chr(34) + 'gestern ' + chr(34), 'uhr')})", f'(return {_rp(_t("mg"), "{0}", "uhr")})')
_NAME = '(select (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Name) sn) "New Save Game") (Utilities|String|ToString(Text) tw) (Utilities|String|ToString(Name) sn))'
L_ZEILE_MAIN = f"""(fn StandZeile (Daten)
  (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData Daten))
  (bind ort (CallFunction|OrtName :Level lv))
  (bind tu (CallFunction|TagUhr :Sv (CallFunction|StandLaden :Key (Variables|Default|GetStandName)) :Komma true))
  (bind tw (CallFunction|TXK :S "Test world"))
  (bind mz (CallFunction|TXK :S "{{0}} · {{1}}"))
  (bind z1 {_rp(_t("mz"), "{0}", _NAME)})
  (if (Utilities|String|IsEmpty tu)
    (return {_rp("z1", "{1}", "ort")})
    (else
      (return {_rp("z1", "{1}", "tu")}))))"""
L_ZEILE_ROW = f"""(fn StandZeile (Daten)
  (bind (sn lp ct lv) (Utilities|Struct|BreakSSaveSelectorData Daten))
  (bind ort (CallFunction|OrtName :Level lv))
  (bind tu (CallFunction|TagUhr :Sv (CallFunction|StandLaden :Key (Variables|Default|GetKey)) :Komma false))
  (bind mz (CallFunction|TXK :S "{{0}} · {{1}}"))
  (bind z1 {_rp(_t("mz"), "{1}", "ort")})
  (if (Utilities|String|IsEmpty tu)
    (return {_rp("z1", "{0}", chr(34) + "–" + chr(34))})
    (else
      (return {_rp("z1", "{0}", "tu")}))))"""
assert N_ZEILE_ROW.count("GetKey") == 1 and N_ZEILE_MAIN.count("GetStandName") == 1   # Bindungen wie in u4b_menue.py
# Pausemenü
L_LAGER = _ersetze(_ersetze(P5_LAGER, '(Variables|Default|SetOrtText "Bett")', '(Variables|Default|SetOrtText "Bed")'),
                   '(Variables|Default|SetOrtText "Dorf")', '(Variables|Default|SetOrtText "Village")')   # gespeicherter Ort künftig englisch (src:Bed/src:Village)
L_ZULETZT = _ersetze(P5_ZULETZT, """  (return (Utilities|String|Append "zuletzt " (Utilities|String|Replace t "heute " ""))))""",
    f"""  {_txk("mh", "TXK", "today {0}")}
  {_txk("ml", "TXK", "last {0}")}
  (bind vorn {_rp(_t("mh"), "{0}", '""')})
  (return {_rp(_t("ml"), "{0}", '(Utilities|String|Replace t vorn "")')}))""")
L_ZEILE_P = _ersetze(_ersetze(_ersetze(P5_ZEILE,
    "  (bind p (PlayerState|GetPawn St))", f"""  {_txk("mh", "TXK", "Host · {0}")}
  {_txk("tw", "TXK", "on the way")}
  {_txk("tl", "TXK", "in camp")}
  {_txk("tg", "TXK", "in game")}
  (bind p (PlayerState|GetPawn St))"""),
    '(bind zu (select (Utilities|String|IsEmpty ort) "unterwegs" "im Lager"))', f'(bind zu (select (Utilities|String|IsEmpty ort) {_t("tw")} {_t("tl")}))'),
    '(select Host (Utilities|String|Append "Host · " zu) zu)', f'(select Host {_rp(_t("mh"), "{0}", "zu")} zu)')
L_ZEILE_P = _ersetze(L_ZEILE_P, '(select Host "Host · im Spiel" "im Spiel")', f'(select Host {_rp(_t("mh"), "{0}", _t("tg"))} {_t("tg")})')
_GK = f"""  (Widget|SetText(Text) ({V5}GruppeKopf) (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append "Gruppe · " (Utilities|String|ToString(Integer) n)) " von 4")))"""
L_GRUPPE = _ersetze(p5_gruppe(), _GK, f"""  {_txk("mgk", "TXK", "Group · {0} of 4")}
  (Widget|SetText(Text) ({V5}GruppeKopf) (Utilities|Text|ToText(String) {_rp(_t("mgk"), "{0}", "(Utilities|String|ToString(Integer) n)")}))""")
L_SPEICHERN = _ersetze(P5_SPEICHERN, """        (bind z (CallFunction|ZuletztP))
        (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P5) :Neu (Utilities|Text|ToText(String) (Utilities|String|Append "gespeichert · " (Utilities|String|Replace z "zuletzt " ""))))""".replace("{V5}", V5),
    f"""        (bind z (CallFunction|ZuletztP))
        {_txk("ms", "TXK", "saved · {0}")}
        {_txk("ml", "TXK", "last {0}")}
        (bind vorn {_rp(_t("ml"), "{0}", '""')})
        (Class|WBPAshMenuItem|ZusatzSetzen :self ({V5}P5) :Neu (Utilities|Text|ToText(String) {_rp(_t("ms"), "{0}", '(Utilities|String|Replace z vorn "")')}))""")
# Händler: Gewicht (KorbZeigenK) und Ort (KopfK)
_W = f"(Utilities|String|ToString(Integer) (Math|Float|Round (Class|BPCMasterInventoryComponent|GetWeight :self {S_INV})))"
_WM = f"(Utilities|String|ToString(Integer) (Math|Float|Round (Class|BPCMasterInventoryComponent|GetMaximumWeight :self {S_INV})))"
_GEW_ALT = f"""  (Widget|SetText(Text) ({VS}VerkaufInfo) (Utilities|Text|ToText(String) (Utilities|String|Append "Gewicht " (Utilities|String|Append {_W} (Utilities|String|Append " / " (Utilities|String|Append {_WM} " kg"))))))"""
L_KORB = _ersetze(S_ZEIGEN5, _GEW_ALT, f"""  {_txk("mw", "TXK", "Weight {0} / {1} kg")}
  (Widget|SetText(Text) ({VS}VerkaufInfo) (Utilities|Text|ToText(String) {_rp(_rp(_t("mw"), "{0}", _W), "{1}", _WM)}))""")
_ORT_ALT = f"""      (Widget|SetText(Text) ({VS}HaendlerOrt) (Utilities|Text|ToText(String) (Utilities|String|Append (Class|BPNPCTrader|GetAshOrt :self h) " · kauft und verkauft")))"""
L_KOPF = _ersetze(S_KOPF3, _ORT_ALT, f"""      {_txk("mo", "TXK", "{0} · buys and sells")}
      (Widget|SetText(Text) ({VS}HaendlerOrt) (Utilities|Text|ToText(String) {_rp(_t("mo"), "{0}", "(Class|BPNPCTrader|GetAshOrt :self h)")}))""")
# Feuer: Restzeit
_FU_ALT = """  (Widget|SetText(Text) ({VR}Text_Fuel) (Utilities|Text|ToText(String) (Utilities|String|Append "Brennstoff · brennt noch " (Utilities|String|Append (Utilities|String|ToString(Integer) mi) (Utilities|String|Append (select (< se 10) ":0" ":") (Utilities|String|ToString(Integer) se))))))"""
L_FUEL = _ersetze(R_FUEL, _FU_ALT.replace("{VR}", VR), f"""  {_txk("mfx", "TXK", "Fuel · burns for {0}:{1}")}
  (Widget|SetText(Text) ({VR}Text_Fuel) (Utilities|Text|ToText(String) {_rp(_rp(_t("mfx"), "{0}", "(Utilities|String|ToString(Integer) mi)"), "{1}", '(Utilities|String|Append (select (< se 10) "0" "") (Utilities|String|ToString(Integer) se))')}))""")
# Werkbank (F15): Name aus AshEigenerName statt PlayerState
_WB_ALT = '(Widget|SetText(Text) (Variables|W_Inventory|GetAshBenchWho) (Utilities|Text|ToText(String) (Utilities|String|Append (PlayerState|GetPlayerName (Game|GetPlayerState 0)) " is working here")))'
_WB_NEU = f"""{_txk("mwb", "AshTxKInv", "{0} is working here")}
    (bind wbn (CallFunction|EigenerNameK))
    (Widget|SetText(Text) (Variables|W_Inventory|GetAshBenchWho) (Utilities|Text|ToText(String) {_rp(_t("mwb"), "{0}", "wbn")}))"""

L2B_B = [   # (Blueprint, Name der AshTxK-Kopie, [(Graph, Code)], Suffix für eigen())
    (P_MAIN, "AshTxKMain", [("OrtName", L_ORT), ("TagUhr", L_TAGUHR), ("StandZeile", L_ZEILE_MAIN)], ""),
    (P_ROW, "AshTxKRow", [("OrtNameR", L_ORT), ("TagUhrR", L_TAGUHR), ("HerkunftTextR", L_HERKUNFT), ("StandZeileR", L_ZEILE_ROW)], "R"),
    (P_SAVE, "AshTxKSave", [("OrtNameF", L_ORT), ("TagUhrF", L_TAGUHR), ("HerkunftTextF", L_HERKUNFT), ("DatumF", L_DATUM),
                            ("StandZeileF", L_ZEILE_ROW)], "F"),
    (P_PAUSE, "AshTxKPause", [("DatumP", L_DATUM), ("LagerArtP", L_LAGER), ("ZuletztP", L_ZULETZT), ("ZeileP", L_ZEILE_P),
                              ("Gruppe", L_GRUPPE), ("Speichern", L_SPEICHERN)], "P"),
    (P_SHOP, "AshTxKShop", [("KorbZeigenK", L_KORB), ("KopfK", L_KOPF)], ""),
    (P_REF, "AshTxKFire", [("Update Fuel", L_FUEL)], ""),
]

if U10 == "l2b_b":
    for nm in [x[1] for x in L2B_B] + ["AshTxKInv"]:   # eindeutige Namen (eine Kopie je Blueprint)
        assert sum(nm == y[1] for y in L2B_B) <= 1, nm
    for bp, fn, graphen, suf in L2B_B:
        txk_fn(bp, fn)
        for gn, code in graphen:
            neu_schreiben(bp, gn, eigen(code.replace("CallFunction|TXK ", f"CallFunction|{fn} "), suf))
        meine.append(bp)
        print(TAG, bp.rsplit("/", 1)[1], fn, [g for g, _ in graphen], kompilieren(bp))
    b = unreal.load_asset(P_INV)
    txk_fn(P_INV, "AshTxKInv")
    g = BT.get_graph(b, "AshBenchTick")
    alt = str(BT.read_graph_dsl(g))
    if "AshBenchSet" not in alt:   # Graph nach abgebrochenem Lauf leer: gesicherte Fassung (Baum-Abzug 09.11. 08:55)
        alt = open("H:/ASH/Saved/u4a_a3/W_Inventory__AshBenchTick.dsl", encoding="utf-8").read()
    alt = re.sub(r"\(CallFunction\|AshBenchSet (\d+) ", r"(CallFunction|AshBenchSet :I \1 :W ", alt)   # Lesefassung ist positional, Schreiben braucht Namen
    if _WB_ALT not in alt:
        raise RuntimeError("AshBenchTick: Zeile „is working here“ nicht gefunden (Graph geändert?) – Werkbank ausgelassen")
    leeren(g)
    schreiben(g, alt.replace(_WB_ALT, _WB_NEU, 1))
    meine.append(P_INV)
    print(TAG, "W_Inventory AshBenchTick", kompilieren(P_INV))
    speichern()


# ===================== Rest-Funde (Leitung 09.11., gemeinsames Konzept Abschnitt 3) =====================
# 1. Tastenhinweis „Zurück“ (W_InputHelp_3.Info) war fest deutsch → me.back. 2. F2: Rucksack- und Kisten-Bildlauf zeigen unten einen
# dunklen Rand, solange es weitergeht (angeschnittene Reihe liest sich als „mehr“). 3. F1: AshLayout schaltet AshFigBox über den
# Namen (Variable AshFigBox; GetWidgetFromName ist in Blueprints nicht aufrufbar) statt über die Stelle in AshCanvas. 4. F10: Werkbank-Suche mit kurzem Hinweis wie im Inventar.
# ponytail: Rand als Farbband ohne Verlauf (keine Verlaufs-Textur im Projekt); Verlauf, falls S7even es weicher will.
def fig_getter(b, g):
    """AshFigBox als Variable (Getter nach Namen), Ausgabe-Pin eines neuen Getters."""
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(P_INV)), widget=ref(f"{bp_pfad(P_INV)}:WidgetTree.AshFigBox"), bIsVariable=True)
    BT.compile_blueprint(b, True)
    typ = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, "AshFigBox")]
    print(TAG, "Getter-Typen", typ)
    n = BT.get_node_infos([BT.create_node(g, [t for t in typ if t.endswith("GetAshFigBox")][0], unreal.IntPoint(200, 0))])[0]
    return n.output_pins[0].pin_id


if U10 == "rest_funde":
    bp = P_INV
    b = unreal.load_asset(bp)
    w_(bp, "W_InputHelp_3").set_editor_property("Info", unreal.TextLibrary.text_from_string_table(ST_ID, "me.back"))
    for n in ("ScrollBox_82", "ScrollBox"):
        w = w_(bp, n)
        st = w.get_editor_property("widget_style")
        br = unreal.SlateBrush()
        br.set_editor_property("draw_as", unreal.SlateBrushDrawType.IMAGE)
        isz = br.get_editor_property("image_size")
        isz.import_text("(X=8,Y=28)")
        br.set_editor_property("image_size", isz)
        br.set_editor_property("tint_color", unreal.SlateColor(specified_color=unreal.LinearColor(0.004, 0.004, 0.005, 0.85)))
        st.set_editor_property("bottom_shadow_brush", br)
        w.set_editor_property("widget_style", st)
    g = BT.get_graph(b, "AshLayout")
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    gca = [n for n in infos if str(n.type_id).endswith("Panel|GetChildAt")]
    if not gca and not any(str(n.type_id).endswith("GetAshFigBox") for n in infos):   # nach abgebrochenem Lauf: freier W-Pin an AshVis
        frei = [p.pin_id for n in infos if str(n.type_id).endswith("|AshVis") for p in n.input_pins if str(p.name) == "W" and not p.connected_pins]
        assert len(frei) == 1, frei
        BT.connect_pins(fig_getter(b, g), frei[0])
    if gca:
        assert len(gca) == 1, len(gca)
        ziel = [c for p in gca[0].output_pins if str(p.name) == "ReturnValue" for c in p.connected_pins]
        quelle = [re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(c)) for p in gca[0].input_pins if str(p.name) == "self" for c in p.connected_pins]
        for n in infos:   # GetAshCanvas vor GetChildAt mit entfernen
            if quelle and str(n.type_id).endswith("GetAshCanvas") and any(re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(p.pin_id)) == quelle[0] for p in n.output_pins):
                BT.delete_node(n.node)
        BT.delete_node(gca[0].node)
        for z in ziel:
            BT.connect_pins(fig_getter(b, g), z)
    print(TAG, "AshLayout", [z.strip() for z in BT.read_graph_dsl(g).splitlines() if "AshFigBox" in z or "GetChildAt" in z])
    meine.append(bp)
    cb = "/Game/Ash/UI/W_Crafting"
    unreal.load_asset(cb)
    for name, kl, par, _ in baum(cb):
        w = w_(cb, name)
        if isinstance(w, unreal.EditableTextBox) and "Search recipe" in str(w.get_editor_property("hint_text")):
            w.set_editor_property("hint_text", unreal.TextLibrary.text_from_string_table(ST_ID, "src:Search …"))
            print(TAG, "Suche", name)
            meine.append(cb)
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()


# ===================== Ring auf Deutsch (Leitung 09.11., Bild ring_de_inventar) =====================
# 1. Knopfzeilen laufen auf Deutsch über den Kasten (SORTIEREN ragt in Ausrüstung): ScaleBox „nur verkleinern“ um die Zeile.
# 2. Ausrüstungsfach „Chest“ lief über src:Chest = Kiste → eq.chest (Brust).
SKALIER_ZEILEN = [(P_INV, "AshBagBtns")]


def skalier_um(bp, inhalt):
    sb = inhalt + "_Skal"
    if not w_(bp, sb):
        par = eltern(bp, inhalt)
        alt = w_(bp, inhalt).get_editor_property("slot")
        add(bp, "/Script/UMG.ScaleBox", sb, par, [c.get_name() for c in w_(bp, par).get_all_children()].index(inhalt))   # Slot-Reihenfolge, nicht kinder()
        neu = w_(bp, sb).get_editor_property("slot")
        for pr in ("padding", "horizontal_alignment", "vertical_alignment", "size", "layout_data", "z_order"):
            try:
                neu.set_editor_property(pr, alt.get_editor_property(pr))
            except Exception:
                pass
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{inhalt}"),
            newParent=ref(f"{bp_pfad(bp)}:WidgetTree.{sb}"), childIndex=0)
    s = w_(bp, sb)
    s.set_editor_property("stretch", unreal.Stretch.SCALE_TO_FIT)
    s.set_editor_property("stretch_direction", unreal.StretchDirection.DOWN_ONLY)
    print(TAG, "ScaleBox", bp.rsplit("/", 1)[1], inhalt, "in", eltern(bp, sb))


if U10 == "ring_de":
    for bp, n in SKALIER_ZEILEN:
        unreal.load_asset(bp)
        skalier_um(bp, n)
        meine.append(bp)
    # Erstlauf setzte die ScaleBox an Platz 0 (kinder() ist nicht die Slot-Reihenfolge): zurück unter das Raster
    ord_ = [c.get_name() for c in w_(P_INV, "AshBagBox_V").get_all_children()]
    print(TAG, "Rucksack vorher", ord_)
    if ord_.index("AshBagBtns_Skal") != ord_.index("AshGridSize") + 1:
        ziel = ord_.index("AshGridSize") + 1   # MoveWidget zählt den eigenen Platz mit
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(P_INV)), widget=ref(f"{bp_pfad(P_INV)}:WidgetTree.AshBagBtns_Skal"),
            newParent=ref(f"{bp_pfad(P_INV)}:WidgetTree.AshBagBox_V"), childIndex=ziel)
    print(TAG, "Rucksack nachher", [c.get_name() for c in w_(P_INV, "AshBagBox_V").get_all_children()])
    ap = pfad("W_ArmorPanel")
    unreal.load_asset(ap)
    for name, kl, par, _ in baum(ap):
        w = w_(ap, name)
        if isinstance(w, unreal.TextBlock) and str(w.get_editor_property("text")).strip().lower() == "chest":
            w.set_editor_property("text", unreal.TextLibrary.text_from_string_table(ST_ID, "eq.chest"))
            print(TAG, "Brust", name)
            meine.append(ap)
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()


# ===================== Konzept 2.6/2.8 (Leitung 09.11., Bilder ring_de_fertigkeiten/tagebuch) =====================
# Fertigkeiten: Paket-Tastenzeile „LMB Wählen · TAB Inventar schließen“ aus (Esc = Zurück überall). Tagebuch: die zwei leeren
# Kategorie-Knöpfe neben „ALLE QUESTS“ werden Pfeilknöpfe ‹ › im A3-Stil (Funktion des Pakets bleibt, Gamepad blendet sie weiter aus).
if U10 == "tasten_pfeile":
    sm = pfad("W_SkillMenu")
    unreal.load_asset(sm)
    for n in ("W_InputHelp_3", "W_InputHelp"):
        w_(sm, n).set_visibility(unreal.SlateVisibility.COLLAPSED)
    meine.append(sm)
    mn = pfad("W_Menu")
    unreal.load_asset(mn)
    spiegel = w_(mn, "Category_Left").get_editor_property("render_transform").get_editor_property("scale").x < 0
    print(TAG, "Category_Left gespiegelt", spiegel)
    for n, z in (("Category_Left", "\u203a" if spiegel else "\u2039"), ("Category_Right", "\u203a")):   # Paket spiegelt den linken Knopf
        t = n + "_T"
        if not w_(mn, t):
            add(mn, C["TextBlock"], t, n)
        stil(w_(mn, t), font("F_AshOswald", "Regular", 18), TEXT_HELL2, upper=False)
        w_(mn, t).set_editor_property("text", unreal.Text(z))
        knopf_a3(mn, n, t)
    meine.append(mn)
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()


# ===================== Sprache L2b c (Leitung 09.11.): Werkbank/Herstellen deutsch (UNGEPRÜFT, ohne Editor vorbereitet) =====================
# Die Graphen hier (AshC*, AshR*, W_CraftingListing …) stammen nicht aus u4b_menue.py. Darum KEIN Neuschreiben ganzer Funktionen,
# sondern Knoten-Eingriffe (nur reine Knoten: Append, Replace, ToString(Text/Name), MakeTextfromStringTable(Advanced)):
#   wort   ToText(String)/ToText(Name) -> MakeTextfromStringTable(ST, Append("src:", x))       (Wörter, Gegenstandsnamen)
#   satz   Append(Text, Literal) bzw. Append(Literal, x) -> Replace(ST-Muster, "{0}", x)        (Time {0}, Queue · {0}, {0} running …)
#   fehlt  Append(Append(Name, " missing "), n) -> Replace(Replace(„{0} missing {1}“, …), …)
#   zeile  Zeichenkette an einem Eingang -> ToString(MakeTextfromStringTable(ST, „src:“ + x))  (Gruppenkopf, Klapp-Vergleich)
# Fundstellen (Graphen gelesen 09.11., H:/ASH/Saved/u4a_a3/*.dsl):
#   W_Crafting.AshCRegroupNow   Gruppenköpfe Tools/Weapons/… (ToText aus select)                     -> wort
#   W_AshCraftHeader.AshFoldSet Kopf „+  Tools“; erkennt die Gruppe per Contains(Kopftext, "Tools") -> zeile an Kopf UND an jedem
#                               Contains-Wort (sonst klappt im Deutschen die falsche Gruppe); „Building“ -> „Building parts“
#   W_Crafting.AshCStatus       „All parts“ (wort), „<Name> missing <n>“ (fehlt, Name über src:)
#   W_Crafting.AshRStatsTick    Durability/Protection, Weight, Stack/Cold protection, Value          -> wort
#   W_Crafting.AshRDmgSet/AshRFoodSet  Damage; Food/Health/Water                                    -> wort
#   W_Crafting.AshRecipeTick    Art (AshTypeText: Food, Tool, Weapon, Material …) -> wort; „Queue · “ + Station/„by hand“ -> zeile + satz
#   W_Crafting.AshRecipeExtra   „Time “ + m (danach :ss)                                             -> satz (Zeit {0})
#   W_Crafting.AshCQTick        „{n} running · Click an order…“ -> satz; „Click an order to cancel it“ -> zeile
#   W_CraftingListing/W_CraftingRecipe.EventGraph  Name (ToText(Name))                              -> wort (Name)
#   W_Crafting „Update Crafting Information“, W_CraftingQueue.EventGraph  FormatText {name} (FName) -> Argument als Text über src:
# Gegenstandsnamen (F19): Name ist FName ohne Schlüssel -> „src:<Name>“ (alle 538 Namen aus dem DT-Export vom 05.11. in ST_AshUI;
# neue Gegenstände brauchen einen neuen Export, sonst „MISSING“). Beschreibungen sind FText mit Schlüssel -> laufen über die PO.
MAKE_ST = "Utilities|Text|MakeTextfromStringTable(Advanced)"
CRAFT_WOERTER = {"Tools", "Weapons", "Clothing", "Survival", "Material", "Building parts", "Other", "Food", "Tool", "Weapon",
                 "Building part", "Attachment", "Protection", "Durability", "Weight", "Cold protection", "Stack", "Value", "Damage",
                 "Health", "Water", "All parts"}


def _kp(pid):
    return re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(pid))


def _infos(g):
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    pins = {}
    for ni in infos:
        for p in list(ni.input_pins) + list(ni.output_pins):
            pins[_kp(p.pin_id)] = (ni, p)
    return infos, pins


def _pin(ni, name, aus=False):
    return next(p for p in (ni.output_pins if aus else ni.input_pins) if str(p.name) == name)


def _neu(g, typ, werte=None):
    ni = BT.get_node_infos([BT.create_node(g, typ, unreal.IntPoint(0, 0))])[0]
    for p in ni.input_pins:
        if werte and str(p.name) in werte:
            BT.set_pin_value(p.pin_id, werte[str(p.name)])
    return ni


def _quelle(p, pins):
    c = list(p.connected_pins)
    return pins.get(_kp(c[0])) if c else None


def _st_aus(g, quelle_pin=None, literal=None, name=False, key=None):
    """Text-Ausgang von MakeTextfromStringTable(ST, Key); Key = key, „src:“+literal oder Append("src:", Quelle)."""
    mt = _neu(g, MAKE_ST, {"TableId": ST_ID})
    if key or literal is not None:
        BT.set_pin_value(_pin(mt, "Key").pin_id, key or "src:" + literal)
    else:
        if name:
            tn = _neu(g, "Utilities|String|ToString(Name)")
            BT.connect_pins(quelle_pin, _pin(tn, "InName").pin_id)
            quelle_pin = _pin(tn, "ReturnValue", True).pin_id
        ap_ = _neu(g, "Utilities|String|Append", {"A": "src:"})
        BT.connect_pins(quelle_pin, _pin(ap_, "B").pin_id)
        BT.connect_pins(_pin(ap_, "ReturnValue", True).pin_id, _pin(mt, "Key").pin_id)
    return _pin(mt, "ReturnValue", True).pin_id


def _als_string(g, text_pin):
    ts = _neu(g, "Utilities|String|ToString(Text)")
    BT.connect_pins(text_pin, _pin(ts, "InText").pin_id)
    return _pin(ts, "ReturnValue", True).pin_id


def _umstecken(ni, neu_aus):
    ziele = [c for p in ni.output_pins for c in p.connected_pins]
    BT.delete_node(ni.node)
    for z in ziele:
        BT.connect_pins(neu_aus, z)


def _optionen_ok(p, pins, woerter, tiefe=0):
    """Eingang ist ein Wort aus der Liste oder ein select, dessen Wahl-Eingänge (rekursiv) nur Wörter sind."""
    if not list(p.connected_pins):
        return str(p.value).strip() in woerter
    q = _quelle(p, pins)
    if not q or "select" not in str(q[0].type_id).lower() or tiefe > 8:
        return False
    opts = [x for x in q[0].input_pins if not re.match(r"(Index|b?Pick|Condition|self)", str(x.name), re.I)]
    return bool(opts) and all(_optionen_ok(x, pins, woerter, tiefe + 1) for x in opts)


def wort(g, woerter=None, quelle_typ=None, namen=False):
    """ToText(String) mit Wort-Eingang (oder Eingang aus quelle_typ) bzw. alle ToText(Name) -> MakeText(ST, „src:“ + x)."""
    n = 0
    while True:
        infos, pins = _infos(g)
        treffer = None
        for ni in infos:
            t = str(ni.type_id)
            if namen and t.endswith("ToText(Name)"):
                q = _quelle(_pin(ni, "InName"), pins)
                if q and "BreakSInventoryItemData" in str(q[0].type_id):   # nur Gegenstandsnamen
                    treffer = (ni, _pin(ni, "InName"), True)
            elif not namen and t.endswith("ToText(String)"):
                p = _pin(ni, "InString")
                q = _quelle(p, pins)
                if (woerter and _optionen_ok(p, pins, woerter)) or (quelle_typ and q and str(q[0].type_id).endswith(quelle_typ)):
                    treffer = (ni, p, False)
            if treffer:
                break
        if not treffer:
            return n
        ni, p, ist_name = treffer
        if list(p.connected_pins):
            aus = _st_aus(g, quelle_pin=list(p.connected_pins)[0], name=ist_name)
        else:
            aus = _st_aus(g, literal=str(p.value).strip())
        _umstecken(ni, aus)
        n += 1


def zeile(g, ni, pin_name):
    """Zeichenkette an Eingang pin_name (Literal oder Verbindung) durch ToString(MakeText(ST, „src:“ + x)) ersetzen."""
    p = _pin(ni, pin_name)
    c = list(p.connected_pins)
    if c:
        BT.break_pins(c[0], p.pin_id)
        aus = _st_aus(g, quelle_pin=c[0])
    else:
        aus = _st_aus(g, literal=str(p.value).strip())
    BT.connect_pins(_als_string(g, aus), p.pin_id)


def satz(g, literal, key, n_erwartet=1):
    """Append mit einem Literal-Eingang == literal -> Replace(ToString(MakeText(ST, key)), "{0}", anderer Eingang)."""
    n = 0
    while True:
        infos, pins = _infos(g)
        ap_ = next((ni for ni in infos if str(ni.type_id).endswith("String|Append") and any(
            not list(p.connected_pins) and str(p.value) == literal for p in ni.input_pins if str(p.name) in ("A", "B"))), None)
        if not ap_:
            break
        anderer = next(p for p in ap_.input_pins if str(p.name) in ("A", "B") and str(p.value) != literal)
        rp = _neu(g, "Utilities|String|Replace", {"From": "{0}"})
        BT.connect_pins(_als_string(g, _st_aus(g, key=key)), _pin(rp, "SourceString").pin_id)
        if list(anderer.connected_pins):
            BT.connect_pins(list(anderer.connected_pins)[0], _pin(rp, "To").pin_id)
        else:
            BT.set_pin_value(_pin(rp, "To").pin_id, str(anderer.value))
        _umstecken(ap_, _pin(rp, "ReturnValue", True).pin_id)
        n += 1
    if n != n_erwartet:
        print(TAG, "ACHTUNG satz", repr(literal), "Treffer", n, "erwartet", n_erwartet)
    return n


def fehlt_satz(g, key="craft.missing"):
    """Append(Append(Name, " missing "), n) -> Replace(Replace(Muster, "{0}", Name), "{1}", n)."""
    infos, pins = _infos(g)
    innen = next(ni for ni in infos if str(ni.type_id).endswith("String|Append") and str(_pin(ni, "B").value) == " missing ")
    aussen = None
    for ni in infos:   # das äußere Append hängt mit A am inneren
        if str(ni.type_id).endswith("String|Append"):
            q = _quelle(_pin(ni, "A"), pins)
            if q and q[0].node == innen.node:
                aussen = ni
    name_q = list(_pin(innen, "A").connected_pins)[0]
    zahl_q = list(_pin(aussen, "B").connected_pins)[0]
    r1 = _neu(g, "Utilities|String|Replace", {"From": "{0}"})
    BT.connect_pins(_als_string(g, _st_aus(g, key=key)), _pin(r1, "SourceString").pin_id)
    BT.connect_pins(name_q, _pin(r1, "To").pin_id)
    r2 = _neu(g, "Utilities|String|Replace", {"From": "{1}"})
    BT.connect_pins(_pin(r1, "ReturnValue", True).pin_id, _pin(r2, "SourceString").pin_id)
    BT.connect_pins(zahl_q, _pin(r2, "To").pin_id)
    _umstecken(aussen, _pin(r2, "ReturnValue", True).pin_id)
    BT.delete_node(innen.node)


def format_name_arg(g, arg="name"):
    """FormatText-Argument {name} (FName) -> Text über src: (Name des Gegenstands)."""
    n = 0
    infos, pins = _infos(g)
    for ni in infos:
        if "FormatText" not in str(ni.type_id):
            continue
        p = next((x for x in ni.input_pins if str(x.name) == arg), None)
        if p is None or not list(p.connected_pins):
            continue
        q = _quelle(p, pins)
        if q and "MakeTextfromStringTable" in str(q[0].type_id):
            continue   # schon umgestellt
        c = list(p.connected_pins)[0]
        BT.break_pins(c, p.pin_id)
        try:   # Platzhalter-Eingang war als Name aufgelöst; lehnt er Text ab, bleibt die alte Verbindung
            BT.connect_pins(_st_aus(g, quelle_pin=c, name=True), p.pin_id)
            n += 1
        except Exception as e:
            BT.connect_pins(c, p.pin_id)
            print(TAG, "ACHTUNG FormatText {name} nicht umgestellt:", e)
    return n


if U10 == "l2b_c":
    pc, ph, pl, pr, pq = P_CRAFT, pfad("W_AshCraftHeader"), pfad("W_CraftingListing"), pfad("W_CraftingRecipe"), pfad("W_CraftingQueue")
    b = unreal.load_asset(pc)
    G = lambda bp, n: BT.get_graph(unreal.load_asset(bp), n)
    erg = {}
    erg["Gruppenkopf"] = wort(G(pc, "AshCRegroupNow"), CRAFT_WOERTER)
    erg["Status Wort"] = wort(G(pc, "AshCStatus"), CRAFT_WOERTER)
    erg["Status Name"] = wort(G(pc, "AshCStatus"), namen=True)
    fehlt_satz(G(pc, "AshCStatus"))
    erg["Rezept Werte"] = wort(G(pc, "AshRStatsTick"), CRAFT_WOERTER)
    erg["Schaden"] = wort(G(pc, "AshRDmgSet"), CRAFT_WOERTER)
    erg["Essen"] = wort(G(pc, "AshRFoodSet"), CRAFT_WOERTER)
    erg["Art"] = wort(G(pc, "AshRecipeTick"), quelle_typ="AshTypeText")
    g = G(pc, "AshRecipeTick")   # Warteschlangen-Titel: Station übersetzen, dann „Queue · {0}“
    infos, pins = _infos(g)
    kopf = next(ni for ni in infos if str(ni.type_id).endswith("String|Append") and str(_pin(ni, "A").value) == "Queue · ")
    zeile(g, kopf, "B")
    satz(g, "Queue · ", "craft.queue_at")
    satz(G(pc, "AshRecipeExtra"), "Time ", "craft.time_at")
    g = G(pc, "AshCQTick")
    infos, pins = _infos(g)
    for ni in infos:   # „Click an order to cancel it“ als Wahl-Literal
        for p in ni.input_pins:
            if not list(p.connected_pins) and str(p.value) == "Click an order to cancel it":
                zeile(g, ni, str(p.name))
                break
    satz(g, " running · Click an order to cancel it", "craft.queue_running")
    erg["Rezept-Name"] = format_name_arg(G(pc, "Update Crafting Information"))
    # Gruppenkopf im Kopf-Widget: Anzeige und Klapp-Vergleich über dieselbe Übersetzung
    g = G(ph, "AshFoldSet")
    infos, pins = _infos(g)
    for ni in infos:
        if str(ni.type_id).endswith("String|Contains"):
            s = _pin(ni, "Substring")
            if not list(s.connected_pins) and str(s.value) == "Building":
                BT.set_pin_value(s.pin_id, "Building parts")
    n_cont = 0
    while True:
        infos, pins = _infos(g)
        ni = next((x for x in infos if str(x.type_id).endswith("String|Contains") and not list(_pin(x, "Substring").connected_pins)
                   and str(_pin(x, "Substring").value) in CRAFT_WOERTER), None)
        if not ni:
            break
        zeile(g, ni, "Substring")
        n_cont += 1
    infos, pins = _infos(g)
    kopf = next((ni for ni in infos if str(ni.type_id).endswith("String|Append") and _optionen_ok(_pin(ni, "B"), pins, CRAFT_WOERTER)), None)
    if kopf:
        zeile(g, kopf, "B")
    erg["Klapp-Vergleiche"], erg["Kopf"] = n_cont, bool(kopf)
    erg["Liste Name"] = wort(G(pl, "EventGraph"), namen=True)
    erg["Zutat Name"] = wort(G(pr, "EventGraph"), namen=True)
    erg["Warteschlange Name"] = format_name_arg(G(pq, "EventGraph"))
    print(TAG, "L2b c", erg)
    for p in (pc, ph, pl, pr, pq):
        meine.append(p)
        print(TAG, p.rsplit("/", 1)[1], kompilieren(p))
    speichern()


# ===================== Tastenleiste ohne Doppel (Leitung 09.11., Bild ring_de_inventar: 4 Zeilen ragen in den Werte-Rahmen) =====================
# Ablegen, Alle ablegen, Zerstören, Sortieren, Alles nehmen stehen schon als Knöpfe mit Taste im Rucksack bzw. In der Nähe.
# Die Leiste zeigt nur noch Benutzen, Menü, Reiter, Zurück. AshLayout: Show-Eingang dieser AshVis-Aufrufe fest auf false.
DOPPEL_HINWEIS = {"drop", "drop all", "destroy", "take all", "sort"}
if U10 == "hinweis_kurz":
    bp = P_INV
    b = unreal.load_asset(bp)
    namen = {n for n, kl, par, _ in baum(bp) if n.startswith("W_InputHelp")
             and str(w_(bp, n).get_editor_property("Info")).strip().lower() in DOPPEL_HINWEIS}
    print(TAG, "doppelt", sorted(namen))
    k = lambda pid: re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(pid))
    for gn in ("AshLayout", "AshHintVis"):
        g = BT.get_graph(b, gn)
        infos = BT.get_node_infos(BT.find_nodes(g, ""))
        quelle = {k(p.pin_id) for n in infos if any(str(n.type_id).endswith("GetW_InputHelp" + s) for s in [x[len("W_InputHelp"):] for x in namen]) for p in n.output_pins}
        z = 0
        for n in infos:
            if not str(n.type_id).endswith("|AshVis"):
                continue
            w = next(p for p in n.input_pins if str(p.name) == "W")
            if not any(k(c) in quelle for c in w.connected_pins):
                continue
            show = next(p for p in n.input_pins if str(p.name) == "Show")
            for c in list(show.connected_pins):
                BT.break_pins(c, show.pin_id)
            BT.set_pin_value(show.pin_id, "false")
            z += 1
        print(TAG, gn, "aus", z)
    meine.append(bp)
    kompilieren(bp)
    speichern()


# ===================== F22 Chat-Hinweis (Leitung 09.11., Konzept 3.5) =====================
# „Press [ENTER] to Chat“ stand dauerhaft unten links (wenig UI). Der Hinweis bleibt aus; Enter öffnet den Chat wie bisher.
# ponytail: ganz aus statt „nur im Koop“; Koop-Bedingung nachrüsten, falls S7even den Hinweis im Koop vermisst.
if U10 == "chat_hinweis":
    bp = pfad("W_Chat")
    b = unreal.load_asset(bp)
    g = BT.get_graph(b, "EventGraph")
    k = lambda pid: re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(pid))
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    hb = {k(p.pin_id) for n in infos if str(n.type_id).endswith("GetHorizontalBox_0") for p in n.output_pins}
    z = 0
    for n in infos:
        if not str(n.type_id).endswith("Widget|SetVisibility"):
            continue
        ziel = next(p for p in n.input_pins if str(p.name) == "self")
        vis = next(p for p in n.input_pins if str(p.name) == "InVisibility")
        if any(k(c) in hb for c in ziel.connected_pins) and not vis.connected_pins and "Collapsed" not in str(vis.value):
            BT.set_pin_value(vis.pin_id, "Collapsed")
            z += 1
    print(TAG, "Chat-Hinweis aus", z)
    w_(bp, "HorizontalBox_0").set_visibility(unreal.SlateVisibility.COLLAPSED)
    meine.append(bp)
    kompilieren(bp)
    speichern()


# ===================== Sprache L2b c2 (Leitung 09.11.): Nachbesserung l2b_c auf dem gespeicherten Stand (UNGEPRÜFT) =====================
# Befund l2b_c: „Gruppenkopf 0, Kopf False“ – die Erkennung über select-Knoten griff im Editor nicht (Typ-Kennung des select anders).
# Die Contains-Wörter in AshFoldSet waren schon übersetzt, die Köpfe nicht: Contains("Tools", "Werkzeuge") = falsch -> Gruppe 6 „Other“.
# Jetzt über das Ziel des SetText (Getter-Name), unabhängig vom select: ToText(String) vor SetText(<Getter>) -> MakeText(ST, „src:“ + x).
# Gegenstandsnamen/-beschreibungen ohne Deutsch (Bone, Oak Wood …) kommen über die Tabelle (u4_uebersetzung.csv, Neubau + „st“ + PO).
def vor_settext(g, getter_ende):
    """ToText(String)-Knoten, die SetText mit einem Ziel aus <getter_ende> speisen."""
    infos, pins = _infos(g)
    out = []
    for ni in infos:
        if not str(ni.type_id).endswith("SetText(Text)"):
            continue
        quellen = [_quelle(p, pins) for p in ni.input_pins]
        if not any(q and str(q[0].type_id).endswith(getter_ende) for q in quellen):
            continue
        out += [q[0] for q in quellen if q and str(q[0].type_id).endswith("ToText(String)")]
    return out


def wort_ziel(g, getter_ende):
    n = 0
    for tt in vor_settext(g, getter_ende):
        p = _pin(tt, "InString")
        c = list(p.connected_pins)
        aus = _st_aus(g, quelle_pin=c[0]) if c else _st_aus(g, literal=str(p.value).strip())
        _umstecken(tt, aus)
        n += 1
    return n


if U10 == "l2b_c2":
    pc, ph = P_CRAFT, pfad("W_AshCraftHeader")
    G = lambda bp, n: BT.get_graph(unreal.load_asset(bp), n)
    erg = {"Gruppenkopf": wort_ziel(G(pc, "AshCRegroupNow"), "GetT")}
    g = G(ph, "AshFoldSet")   # Kopf „+  <Gruppe>“: nur der Gruppenname (Eingang B des Append) über src:
    kopf = 0
    for tt in vor_settext(g, "GetT"):
        infos, pins = _infos(g)
        q = _quelle(_pin(tt, "InString"), pins)
        if q and str(q[0].type_id).endswith("String|Append"):
            b_ = _pin(q[0], "B")
            vq = _quelle(b_, pins)
            if not (vq and str(vq[0].type_id).endswith("ToString(Text)")):   # nicht doppelt
                zeile(g, q[0], "B")
                kopf += 1
    erg["Kopf"] = kopf
    erg["Werte"] = sum(wort_ziel(G(pc, "AshRStatsTick"), x) for x in ("GetAshRS0_L", "GetAshRS1_L", "GetAshRS2_L", "GetAshRS3_L"))
    erg["Essen"] = sum(wort_ziel(G(pc, "AshRFoodSet"), x) for x in ("GetAshRS2_L", "GetAshRS3_L"))
    erg["Art"] = wort_ziel(G(pc, "AshRecipeTick"), "GetAshRType")
    print(TAG, "L2b c2", erg, "(erwartet: Gruppenkopf 1, Kopf 1, Werte 2, Essen 1, Art 1)")
    for p in (pc, ph):
        meine.append(p)
        print(TAG, p.rsplit("/", 1)[1], kompilieren(p))
    speichern()


# ===================== Sprache L2b c3 (Leitung 09.11., Nachtrag zu c2): Kisten-Info und Kistenname (UNGEPRÜFT) =====================
# W_Inventory.AshChestInfo: Zeile 13 „<n> slots“ -> inv.slots_n „{0} slots“; Zeile 14 „<k> of <n> slots used“ -> inv.slots_used.
# W_Inventory.AshChestName: Kistenname = Gegenstandsname (ToText(Name)) -> src:<Name>; der Rahmen übernimmt ihn über AshTitelK.
# Fehlt ein Name in der Tabelle, bleibt der Rahmen beim Standardtitel frame.storage „Storage“ = „Lager“ (schon übersetzt).
def zwei_satz(g, lit1, lit2, key):
    """Append(Append(x, lit1), Append(y, lit2)) -> Replace(Replace(Muster, "{0}", x), "{1}", y)."""
    infos, pins = _infos(g)
    ap_ = [ni for ni in infos if str(ni.type_id).endswith("String|Append")]
    x = next((ni for ni in ap_ if not list(_pin(ni, "B").connected_pins) and str(_pin(ni, "B").value) == lit1), None)
    y = next((ni for ni in ap_ if not list(_pin(ni, "B").connected_pins) and str(_pin(ni, "B").value) == lit2), None)
    if not (x and y):
        print(TAG, "ACHTUNG zwei_satz", repr(lit1), repr(lit2), "nicht gefunden (schon umgestellt?)")
        return 0
    def von(ni, pn):
        q = _quelle(_pin(ni, pn), pins)
        return q[0].node if q else None
    z = next(ni for ni in ap_ if von(ni, "A") == x.node and von(ni, "B") == y.node)
    xq, yq = list(_pin(x, "A").connected_pins)[0], list(_pin(y, "A").connected_pins)[0]
    r1 = _neu(g, "Utilities|String|Replace", {"From": "{0}"})
    BT.connect_pins(_als_string(g, _st_aus(g, key=key)), _pin(r1, "SourceString").pin_id)
    BT.connect_pins(xq, _pin(r1, "To").pin_id)
    r2 = _neu(g, "Utilities|String|Replace", {"From": "{1}"})
    BT.connect_pins(_pin(r1, "ReturnValue", True).pin_id, _pin(r2, "SourceString").pin_id)
    BT.connect_pins(yq, _pin(r2, "To").pin_id)
    _umstecken(z, _pin(r2, "ReturnValue", True).pin_id)
    BT.delete_node(x.node)
    BT.delete_node(y.node)
    return 1


if U10 == "l2b_c3":
    G = lambda bp, n: BT.get_graph(unreal.load_asset(bp), n)
    g = G(P_INV, "AshChestInfo")
    erg = {"slots_used": zwei_satz(g, " of ", " slots used", "inv.slots_used"), "slots": satz(g, " slots", "inv.slots_n")}
    erg["Kistenname"] = wort(G(P_INV, "AshChestName"), namen=True)
    print(TAG, "L2b c3", erg, "(erwartet: slots_used 1, slots 1, Kistenname 2)")
    meine.append(P_INV)
    print(TAG, "W_Inventory", kompilieren(P_INV))
    speichern()


# ===================== Sprache L2b Hilfe (Leitung 09.11.): Ash-Hilfe mit englischer Quelle (UNGEPRÜFT) =====================
# WBP_AshHelpWindow: Titelliste/Textliste (CDO) werden ENGLISCH (Quelle, aus Tools/ash_tables/ash_st_texte_daten.csv), die Anzeige
# läuft über AshTxKHelp („src:<Englisch>“, sonst Text selbst); Seitenzahl „Page {0} of {1}“ (help.page); Bereiche B0–B8 über src:.
# Zeigen wird aus der Konstante H_ZEIGEN_N in u4b_menue.py neu geschrieben (Muster wie l2b_b).
HILFE_BEREICHE_EN = ["Movement", "Combat", "Windows and keys", "Backpack", "Crafting", "Building", "Repairing", "Traders", "Co-op"]
assert len(HILFE_BEREICHE_EN) == len(HILFE_BEREICHE)
_HZ_T = f"""  (Widget|SetText(Text) ({VH}STitel) (Utilities|Text|ToText(String) (Utilities|Array|Get(acopy) (Variables|Default|GetTitelliste) s)))"""
_HZ_X = f"""  (Widget|SetText(Text) ({VH}SText) (Utilities|Text|ToText(String) (Utilities|Array|Get(acopy) (Variables|Default|GetTextliste) s)))"""
_HZ_S = f"""  (Widget|SetText(Text) ({VH}SZaehler) (Utilities|Text|ToText(String) (Utilities|String|Append (Utilities|String|Append (Utilities|String|Append "Seite " (Utilities|String|ToString(Integer) (Variables|Default|GetNr))) " von ") (Utilities|String|ToString(Integer) (Variables|Default|GetAnz)))))"""
L_HZEIGEN = _ersetze(_ersetze(_ersetze(H_ZEIGEN_N, _HZ_T, f"""  (bind ht (CallFunction|AshTxKHelp :S (Utilities|Array|Get(acopy) (Variables|Default|GetTitelliste) s)))
  (Widget|SetText(Text) ({VH}STitel) ht)"""), _HZ_X, f"""  (bind hx (CallFunction|AshTxKHelp :S (Utilities|Array|Get(acopy) (Variables|Default|GetTextliste) s)))
  (Widget|SetText(Text) ({VH}SText) hx)"""), _HZ_S, f"""  (bind hs (CallFunction|AshTxKHelp :S "Page {{0}} of {{1}}"))
  (Widget|SetText(Text) ({VH}SZaehler) (Utilities|Text|ToText(String) {_rp(_rp(_t("hs"), "{0}", "(Utilities|String|ToString(Integer) (Variables|Default|GetNr))"), "{1}", "(Utilities|String|ToString(Integer) (Variables|Default|GetAnz))")}))""")

if U10 == "l2b_hilfe":
    import csv as _c
    d = list(_c.DictReader(open("G:/Game/Tools/ash_tables/ash_st_texte_daten.csv", encoding="utf-8")))
    titel = [z["en"] for z in sorted((z for z in d if z["liste"] == "WBP_AshHelpWindow.Titelliste"), key=lambda z: int(z["nr"]))]
    texte = [z["en"] for z in sorted((z for z in d if z["liste"] == "WBP_AshHelpWindow.Textliste"), key=lambda z: int(z["nr"]))]
    assert len(titel) == len(texte) == len(HILFE_SEITEN), (len(titel), len(texte))
    b = unreal.load_asset(P_HELP)
    txk_fn(P_HELP, "AshTxKHelp")
    neu_schreiben(P_HELP, "Zeigen", L_HZEIGEN)
    cdo = unreal.get_default_object(b.generated_class())
    cdo.set_editor_property("Titelliste", titel)
    cdo.set_editor_property("Textliste", texte)
    for i, en in enumerate(HILFE_BEREICHE_EN):
        if w_(P_HELP, f"B{i}"):
            w_(P_HELP, f"B{i}").set_editor_property("text", st_text("src:" + en))
    meine.append(P_HELP)
    print(TAG, "Hilfe englisch:", titel[0], "|", texte[0][:40], "|", kompilieren(P_HELP))
    speichern()


# ===================== Kiste 20 Plätze (S7even 09.11. über Prüfer, F6) =====================
# BP_BigChest: Inventory Size 14 → 20 (gesetzt per Skript kisten3, Commit H:\ASH). Der Kisten-Bildlauf war auf 272 px begrenzt
# (drei Reihen, darunter leer) → Grenze 600, damit alle Reihen bis zu den Knöpfen sichtbar sind.
if U10 == "kiste_hoehe":
    unreal.load_asset(P_INV)
    w_(P_INV, "SizeBox").set_editor_property("max_desired_height", 600.0)
    meine.append(P_INV)
    kompilieren(P_INV)
    speichern()



# ===================== Prüfer-Fund c (09.11.): Bildlauf-Rest unter „In der Nähe“ =====================
# NearbyLoot zeigte unter „Alles nehmen“ Laufleiste und Griff, obwohl nichts in der Nähe lag (Kasten zu niedrig für den Inhalt).
# Die Leiste ist dort aus; das Mausrad blättert weiter.
if U10 == "nahe_leiste":
    unreal.load_asset(P_INV)
    w_(P_INV, "NearbyLoot").set_editor_property("scroll_bar_visibility", unreal.SlateVisibility.COLLAPSED)
    meine.append(P_INV)
    kompilieren(P_INV)
    speichern()


# ===================== Gift 50 % bei frischem Spieler (Prüfer d, S7even „Gift ist Vergiftung“, 09.11.) =====================
# AshValues setzte AshNumPoison aus dem Ausgang „Max Temperature“ (50) von BPI_PlayerStats_GetPlayerStats. Das HUD liest „Toxicity“.
# Knoten-Eingriff: der Truncate vor AshNumPoison bekommt den Ausgang Toxicity desselben Aufrufs.
if U10 == "gift_wert":
    b = unreal.load_asset(P_INV)
    g = BT.get_graph(b, "AshValues")
    k = lambda pid: re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(pid))
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    stats = [n for n in infos if "GetPlayerStats" in str(n.type_id)]
    assert len(stats) == 1, [str(n.type_id) for n in stats]
    aus = {str(p.name): p for p in stats[0].output_pins}
    print(TAG, "Ausgänge", list(aus))
    maxt = next(p for nm, p in aus.items() if "max" in nm.lower() and "temp" in nm.lower())
    tox = next(p for nm, p in aus.items() if "tox" in nm.lower())
    ziele = [c for c in maxt.connected_pins]
    poison_get = {k(p.pin_id) for n in infos if str(n.type_id).endswith("GetAshNumPoison") for p in n.output_pins}
    z = 0
    for n in infos:   # Truncate, dessen Ergebnis über Append/ToText in SetText(AshNumPoison) läuft: nur Truncates am Max-Temperature-Ausgang
        if not str(n.type_id).endswith("Truncate"):
            continue
        ein = next(p for p in n.input_pins)
        if any(k(c) == k(maxt.pin_id) for c in ein.connected_pins):
            BT.break_pins(maxt.pin_id, ein.pin_id)
            BT.connect_pins(tox.pin_id, ein.pin_id)
            z += 1
    print(TAG, "Gift umgehängt", z, [l.strip() for l in BT.read_graph_dsl(g).splitlines() if "AshNumPoison" in l])
    assert z == 1, z
    meine.append(P_INV)
    kompilieren(P_INV)
    speichern()


# ===================== Sprache L2b d (Leitung 09.11.): Werkbank-Titel, Interaktion, Prüfer-Funde, Rest-Formate (UNGEPRÜFT) =====================
# 1. „LANGE · WERKBANK“: W_Inventory.AshBenchFind nimmt den Titel als RightChop(Warteschlangen-Kopf, 8) – das schnitt „Queue · “ ab;
#    deutsch („Warteschlange · …“) bleibt „lange · …“. Jetzt: Kopf ohne das übersetzte Präfix von craft.queue_at (Replace).
# 2. Interaktion („Open Campfire“): S_InteractionSystem_InteractionData.Interaction String ist ein FString (kein Gather). BP_PlayerController
#    wandelt ihn an einer Stelle (ToText(String) -> UpdateInfo) um. Dort steht jetzt AshTxKPC (src:<Englisch>, sonst der Text selbst).
# 3. Prüfer: „Gift 50 %“ ist ein Fehler – W_Inventory.AshValues zeigte die Höchsttemperatur; jetzt Toxicity des Spielerwerte-Bausteins.
#    Rezeptblatt: Zeile AshRS0 (Haltbarkeit/Schutz) nur, wenn Schutz oder Haltbarkeit > 0. „Wert 0“ beim Holzstock: Tabelle hat Sell Price 0.
#    Tagebuch „XP“: Text-„XP“ ist über die PO schon „EP“; das große grüne „XP“ ist die Textur T_XP (Bild, nicht übersetzbar).
# 4. Rest-Formate über kette(): Append-Ketten werden mit dem deutschen Muster verglichen und durch Replace(ST-Muster, {n}, …) ersetzt.
def _blaetter(ni, pins, out, appends):
    appends.append(ni)
    for pn in ("A", "B"):
        p = _pin(ni, pn)
        q = _quelle(p, pins)
        if q and str(q[0].type_id).endswith("String|Append") and len(list(_pin(q[0], "ReturnValue", True).connected_pins)) == 1:
            _blaetter(q[0], pins, out, appends)   # nur Append, das allein in diese Kette führt (geteilte Zwischenwerte bleiben Argument)
        elif list(p.connected_pins):
            out.append(("arg", list(p.connected_pins)[0]))
        else:
            v = str(p.value)
            if out and out[-1][0] == "lit":
                out[-1] = ("lit", out[-1][1] + v)
            elif v:
                out.append(("lit", v))


def kette(g, de_muster, key, uebersetze=()):
    """Append-Kette, die dem deutschen Muster entspricht ({0}, {1} … = Verbindungen), -> Replace-Kette über ST-Muster key.
    uebersetze: Nummern der Argumente, die zusätzlich über src: laufen (z. B. Kartenart)."""
    teile = [t for t in re.split(r"(\{\d\})", de_muster) if t]
    n = 0
    while True:
        infos, pins = _infos(g)
        aps = [ni for ni in infos if str(ni.type_id).endswith("String|Append")]
        innen = set()
        for ni in aps:
            for pn in ("A", "B"):
                q = _quelle(_pin(ni, pn), pins)
                if q and str(q[0].type_id).endswith("String|Append"):
                    innen.add(q[0].node)
        treffer = None
        for top in [ni for ni in aps if ni.node not in innen]:
            blatt, alle = [], []
            _blaetter(top, pins, blatt, alle)
            if len(blatt) != len(teile):
                continue
            args = {}
            ok = True
            for (art, wert), t in zip(blatt, teile):
                m = re.fullmatch(r"\{(\d)\}", t)
                if m and art == "arg":
                    args[int(m.group(1))] = wert
                elif not m and art == "lit" and wert == t:
                    continue
                else:
                    ok = False
                    break
            if ok:
                treffer = (top, alle, args)
                break
        if not treffer:
            return n
        top, alle, args = treffer
        cur = _als_string(g, _st_aus(g, key=key))
        for i in sorted(args):
            quelle = args[i]
            if i in uebersetze:
                quelle = _als_string(g, _st_aus(g, quelle_pin=quelle))
            rp = _neu(g, "Utilities|String|Replace", {"From": "{%d}" % i})
            BT.connect_pins(cur, _pin(rp, "SourceString").pin_id)
            BT.connect_pins(quelle, _pin(rp, "To").pin_id)
            cur = _pin(rp, "ReturnValue", True).pin_id
        _umstecken(top, cur)
        for ni in alle:
            if ni.node != top.node:
                BT.delete_node(ni.node)
        n += 1


def kette_ueberall(bp, de_muster, key, uebersetze=()):
    b = unreal.load_asset(bp)
    return sum(kette(g, de_muster, key, uebersetze) for g in BT.list_graphs(b))


def name_strings(g):
    """ToString(Name) aus BreakSInventoryItemData -> ToString(MakeText(ST, „src:“ + Name)) (Gegenstandsname als Zeichenkette)."""
    infos, pins = _infos(g)   # einmal sammeln: der Ersatz legt selbst ein ToString(Name) an (sonst Endlosschleife)
    def schon(x):   # eigener Ersatz: ToString(Name) -> Append("src:", …)
        return any(str(_pin(pins[_kp(z)][0], "A").value) == "src:" for z in _pin(x, "ReturnValue", True).connected_pins
                   if _kp(z) in pins and str(pins[_kp(z)][0].type_id).endswith("String|Append"))
    ziele = [x for x in infos if str(x.type_id).endswith("ToString(Name)") and not schon(x) and (lambda q: q and "BreakSInventoryItemData" in str(q[0].type_id))(
        _quelle(_pin(x, "InName"), pins))]
    for ni in ziele:
        q = list(_pin(ni, "InName").connected_pins)[0]
        _umstecken(ni, _als_string(g, _st_aus(g, quelle_pin=q, name=True)))
    return len(ziele)


def typ_von(g, ende):
    t = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, ende)]
    t = [x for x in t if x.endswith(ende)]
    return t[0] if t else None


def txk_vor_aufruf(g, fn, aufruf_teil):
    """ToText(String) vor einem Aufruf (Typ enthält aufruf_teil) -> Aufruf von fn (AshTxK-Kopie, mit Ablauf) davor."""
    infos, pins = _infos(g)
    n = 0
    for tt in [ni for ni in infos if str(ni.type_id).endswith("ToText(String)")]:
        infos, pins = _infos(g)
        tt = next((x for x in infos if x.node == tt.node), None)
        if tt is None:
            continue
        ziele = list(_pin(tt, "ReturnValue", True).connected_pins)
        verbr = [pins[_kp(z)][0] for z in ziele if _kp(z) in pins]
        if not verbr or not any(aufruf_teil in str(v.type_id) for v in verbr):
            continue
        typ = typ_von(g, fn)
        if not typ:
            print(TAG, "ACHTUNG", fn, "im Graphen nicht aufrufbar")
            return n
        call = BT.get_node_infos([BT.create_node(g, typ, unreal.IntPoint(0, 0))])[0]
        ziel = next(v for v in verbr if aufruf_teil in str(v.type_id))
        ex = next(p for p in ziel.input_pins if str(p.name) in ("execute", "exec"))
        for c in list(ex.connected_pins):
            BT.break_pins(c, ex.pin_id)
            BT.connect_pins(c, _pin(call, "execute").pin_id)
        BT.connect_pins(_pin(call, "then", True).pin_id, ex.pin_id)
        s = _pin(tt, "InString")
        if list(s.connected_pins):
            BT.connect_pins(list(s.connected_pins)[0], _pin(call, "S").pin_id)
        else:
            BT.set_pin_value(_pin(call, "S").pin_id, str(s.value))
        t_aus = _pin(call, "T", True).pin_id
        for z in ziele:
            BT.connect_pins(t_aus, z)
        BT.delete_node(tt.node)
        n += 1
    return n


def bank_titel(g):
    """RightChop(Kopf, 8) -> Replace(Kopf, Präfix aus craft.queue_at, "")."""
    infos, pins = _infos(g)
    rc = next((ni for ni in infos if str(ni.type_id).endswith("String|RightChop")), None)
    if not rc:
        return 0
    quelle = list(_pin(rc, "SourceString").connected_pins)[0]
    vorn = _neu(g, "Utilities|String|Replace", {"From": "{0}", "To": ""})
    BT.connect_pins(_als_string(g, _st_aus(g, key="craft.queue_at")), _pin(vorn, "SourceString").pin_id)
    rp = _neu(g, "Utilities|String|Replace", {"To": ""})
    BT.connect_pins(quelle, _pin(rp, "SourceString").pin_id)
    BT.connect_pins(_pin(vorn, "ReturnValue", True).pin_id, _pin(rp, "From").pin_id)
    _umstecken(rc, _pin(rp, "ReturnValue", True).pin_id)
    return 1


def gift_wert(g):
    """AshNumPoison: Truncate(_max_temperature) -> Truncate(Toxicity des Spielerwerte-Bausteins)."""
    infos, pins = _infos(g)
    st = next((ni for ni in infos if str(ni.type_id).endswith("SetText(Text)") and any(
        (lambda q: q and str(q[0].type_id).endswith("GetAshNumPoison"))(_quelle(p, pins)) for p in ni.input_pins)), None)
    komp = next((ni for ni in infos if "GetComponentByClass" in str(ni.type_id)), None)
    typ = typ_von(g, "GetToxicity")
    if not (st and komp and typ):
        print(TAG, "ACHTUNG Gift: SetText", bool(st), "Baustein", bool(komp), "Getter", typ)
        return 0
    # Kette rückwärts: SetText <- ToText <- Append(A) <- ToString(Integer) <- Truncate(<- _max_temperature)
    tt = next(q for q in (_quelle(p, pins) for p in st.input_pins) if q and str(q[0].type_id).endswith("ToText(String)"))[0]
    ap_ = _quelle(_pin(tt, "InString"), pins)[0]
    ts = _quelle(_pin(ap_, "A"), pins)[0]
    tr = _quelle(next(p for p in ts.input_pins if list(p.connected_pins)), pins)[0]
    assert "Truncate" in str(tr.type_id), tr.type_id
    tr_in = next(p for p in tr.input_pins if list(p.connected_pins))
    get = BT.get_node_infos([BT.create_node(g, typ, unreal.IntPoint(0, 0))])[0]
    BT.connect_pins(_pin(komp, "ReturnValue", True).pin_id, _pin(get, "self").pin_id)
    BT.break_pins(list(tr_in.connected_pins)[0], tr_in.pin_id)
    BT.connect_pins(get.output_pins[0].pin_id, tr_in.pin_id)
    return 1


def haltbarkeit_zeile(bp):
    """AshRStatsTick: Zeile AshRS0 nur zeigen, wenn Schutz (Rüstung) oder Haltbarkeit > 0 (Material: keine Haltbarkeit)."""
    b = unreal.load_asset(bp)
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.AshRS0"), bIsVariable=True)
    BT.compile_blueprint(b, True)
    g = BT.get_graph(b, "AshRStatsTick")
    alt = str(BT.read_graph_dsl(g))
    z = next((l for l in alt.splitlines() if "GetAshRS0_V" in l), "")
    m = re.search(r"\(select (\S+) \(Utilities\|String\|Append.*?\(select \(> (\(Utilities\|Struct\|BreakSCraftingRequiement \S+\)) 0\.0\)", z)
    if not m or "GetAshRS0)" in alt:
        print(TAG, "ACHTUNG Haltbarkeit: Muster nicht gefunden oder schon da")
        return 0
    zeile_ = f'  (Widget|SetVisibility (Variables|W_Crafting|GetAshRS0) (select (or {m.group(1)} (> {m.group(2)} 0.0)) "Visible" "Collapsed"))'
    neu = re.sub(r"(\n\s*\(CallFunction\|AshRExtra\)\))\s*$", "\n" + zeile_ + r"\1", alt)
    assert neu != alt
    leeren(g)
    schreiben(g, neu)
    return 1


if U10 == "l2b_d":
    G = lambda bp, n: BT.get_graph(unreal.load_asset(bp), n)
    erg = {}
    erg["Werkbank-Titel"] = bank_titel(G(P_INV, "AshBenchFind"))
    # Gift: von der Leitung schon behoben (H:/ASH 7c90d7d), gift_wert hier nicht mehr aufrufen
    erg["Haltbarkeit"] = "ausgelassen (Neuschreiben scheitert: bIsValid nach S_InventoryItemData, Leitung 09.11.)"
    # Interaktion
    pcp = "/Game/Ash/Core/BP_PlayerController"
    txk_fn(pcp, "AshTxKPC")
    erg["Interaktion"] = sum(txk_vor_aufruf(g, "AshTxKPC", "UpdateInfo") for g in BT.list_graphs(unreal.load_asset(pcp)))
    # Rest-Formate
    erg["Lager Code"] = kette_ueberall(pfad("WBP_AshLager"), "Code {0}", "lobby.code")
    erg["Lager Aufbruch"] = kette_ueberall(pfad("WBP_AshLager"), "Aufbruch in {0}", "lobby.departing")
    erg["Lager Rauswurf"] = kette_ueberall(pfad("WBP_AshLager"), "„{0}“ aus dem Lager entfernen?", "lobby.kick_ask")
    erg["Koop Code"] = kette_ueberall(pfad("WBP_AshCoop"), "Dein Code: {0}", "coop.your_code")
    erg["Weltzeile"] = kette_ueberall(pfad("WBP_AshWorldRow"), "Spieler {0} / {1} · Ping {2} ms", "coop.world_info")
    psi = pfad("W_Shop_Item")
    erg["Posten Name"] = sum(name_strings(g) for g in BT.list_graphs(unreal.load_asset(psi)))
    erg["Posten je"] = kette_ueberall(psi, "{0} (je {1})", "shop.item_each")
    erg["Posten · je"] = kette_ueberall(psi, "{0} · je {1}", "shop.amount_each")
    # Karte: Arten und Kurztexte englisch (Quelle), Anzeige über src:
    import csv as _c
    d = list(_c.DictReader(open("G:/Game/Tools/ash_tables/ash_st_texte_daten.csv", encoding="utf-8")))
    en = lambda liste: "|".join(z["en"] for z in sorted((z for z in d if z["liste"] == liste), key=lambda z: int(z["nr"])))
    de = lambda liste: "|".join(z["de"] for z in sorted((z for z in d if z["liste"] == liste), key=lambda z: int(z["nr"])))
    gk = G(pfad("W_Bigmap"), "SeiteK")
    infos, pins = _infos(gk)
    n_arr = 0
    for ni in infos:
        if str(ni.type_id).endswith("ParseIntoArray"):
            s = _pin(ni, "SourceString")
            for liste in ("W_Bigmap ART_NAMEN", "W_Bigmap ART_TEXTE"):
                if not list(s.connected_pins) and str(s.value) == de(liste):
                    BT.set_pin_value(s.pin_id, en(liste))
                    n_arr += 1
    erg["Karte Listen"] = n_arr
    erg["Karte Art"] = kette(gk, "{0} · {1} m", "map.pin_kind_dist", uebersetze=(0,))
    erg["Karte Text"] = wort_ziel(gk, "GetGewText")
    print(TAG, "L2b d", erg)
    print(TAG, "erwartet: Werkbank-Titel 1, Haltbarkeit 1, Interaktion ≥1, Lager je 1, Koop 1, Weltzeile 1, Posten Name ≥1,",
          "Posten je ≥1, Posten · je 1, Karte Listen 2, Karte Art 1, Karte Text 1")
    for p in (P_INV, P_CRAFT, pcp, pfad("WBP_AshLager"), pfad("WBP_AshCoop"), pfad("WBP_AshWorldRow"), psi, pfad("W_Bigmap")):
        meine.append(p)
        print(TAG, p.rsplit("/", 1)[1], kompilieren(p))
    speichern()


# ===================== L2b d2 (Leitung 09.11.): Haltbarkeit nur als Knoten-Eingriff (UNGEPRÜFT) =====================
# l2b_d brach beim Zurückschreiben von AshRStatsTick ab (Lesefassung nicht verlustfrei). Jetzt: NEUE eigene Funktion AshRS0Sicht (frisch
# per DSL geschrieben, kein Neuschreiben vorhandener Graphen) und ein Aufruf hinter dem vorhandenen SetText(AshRS0_V).
# Regel: Zeile AshRS0 (Haltbarkeit/Schutz) sichtbar, außer der Wert ist „–“ (= keine Rüstung und Haltbarkeit 0, z. B. Material).
RS0_SICHT = """(fn AshRS0Sicht (Wert)
  (if (Utilities|String|EqualExactly(String) Wert "–")
    (Widget|SetVisibility (Variables|W_Crafting|GetAshRS0) "Collapsed")
    (else
      (Widget|SetVisibility (Variables|W_Crafting|GetAshRS0) "Visible"))))"""   # select mit Texten passt nicht in den Sichtbarkeits-Eingang (Leitung)

if U10 == "l2b_d2":
    b = unreal.load_asset(P_CRAFT)
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(P_CRAFT)), widget=ref(f"{bp_pfad(P_CRAFT)}:WidgetTree.AshRS0"), bIsVariable=True)
    BT.compile_blueprint(b, True)
    g_fn = graph_neu(b, "AshRS0Sicht", [("Wert", "string", True)])
    BT.compile_blueprint(b, True)
    schreiben(g_fn, RS0_SICHT)
    BT.compile_blueprint(b, True)
    g = BT.get_graph(b, "AshRStatsTick")
    infos, pins = _infos(g)
    if any(str(ni.type_id).endswith("AshRS0Sicht") for ni in infos):
        print(TAG, "AshRS0Sicht schon eingehängt")
    else:
        st = next(ni for ni in infos if str(ni.type_id).endswith("SetText(Text)") and any(
            (lambda q: q and str(q[0].type_id).endswith("GetAshRS0_V"))(_quelle(p, pins)) for p in ni.input_pins))
        tt = next(q for q in (_quelle(p, pins) for p in st.input_pins) if q and str(q[0].type_id).endswith("ToText(String)"))[0]
        wert = list(_pin(tt, "InString").connected_pins)[0]          # die Zeichenkette, die AshRS0_V zeigt
        call = BT.get_node_infos([BT.create_node(g, typ_von(g, "AshRS0Sicht"), unreal.IntPoint(0, 0))])[0]
        dann = _pin(st, "then", True)
        weiter = list(dann.connected_pins)
        for z in weiter:                                              # SetText -> AshRS0Sicht -> bisheriger Nachfolger
            BT.break_pins(dann.pin_id, z)
            BT.connect_pins(_pin(call, "then", True).pin_id, z)
        BT.connect_pins(dann.pin_id, _pin(call, "execute").pin_id)
        BT.connect_pins(wert, _pin(call, "Wert").pin_id)
        print(TAG, "AshRS0Sicht eingehängt hinter SetText(AshRS0_V), Nachfolger", len(weiter))
    # Nachtrag (Leitung 09.11.): Händlerposten haben seit I_POSTEN5 einen Zeilenumbruch vor „(je“ – l2b_d fand darum 0.
    # „Weltzeile 2“ in l2b_d: dieselbe Kette in zwei Graphen von WBP_AshWorldRow, beide umgestellt (richtig so).
    psi = pfad("W_Shop_Item")
    # name_strings lief schon in l2b_d (Posten Name); kein zweiter Lauf
    nje = kette_ueberall(psi, "{0}\n(je {1})", "shop.item_each_nl") + kette_ueberall(psi, "{0} ×{1}\n(je {2})", "shop.item_times_each_nl")
    print(TAG, "Posten je (mit Umbruch)", nje, "(erwartet ≥1)")
    meine.append(psi)
    print(TAG, "W_Shop_Item", kompilieren(psi))
    meine.append(P_CRAFT)
    print(TAG, "W_Crafting", kompilieren(P_CRAFT))
    speichern()


# ===================== Haltbarkeit bei Material aus (Prüfer e, Leitung 09.11.) =====================
# Der Stock hat in den Rezeptdaten Haltbarkeit 2, darum zeigte AshRS0Sicht die Zeile weiter. Zusätzlich: Art = „Material“ (im
# Text der Art-Zeile AshRType, verglichen mit src:Material in der gewählten Sprache) → Zeile aus.
RS0_SICHT2 = """(fn AshRS0Sicht (Wert)
  (bind typ (Utilities|String|ToString(Text) (Widget|GetText(Text) (Variables|W_Crafting|GetAshRType))))
  (bind mat (Utilities|String|ToString(Text) (Utilities|Text|MakeTextfromStringTable(Advanced) "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI" "src:Material")))
  (if (or (Utilities|String|EqualExactly(String) Wert "\u2013") (Utilities|String|EqualExactly(String) typ mat))
    (Widget|SetVisibility (Variables|W_Crafting|GetAshRS0) "Collapsed")
    (else
      (Widget|SetVisibility (Variables|W_Crafting|GetAshRS0) "Visible"))))"""
if U10 == "l2b_d3":
    b = unreal.load_asset(P_CRAFT)
    g = BT.get_graph(b, "AshRS0Sicht")
    leeren(g)
    schreiben(g, RS0_SICHT2)
    print(TAG, "AshRS0Sicht", [l.strip() for l in BT.read_graph_dsl(g).splitlines()][:3])
    meine.append(P_CRAFT)
    kompilieren(P_CRAFT)
    speichern()


# ===================== Prüfer-Auflagen 09.11. nachmittags (Leitung) =====================
# 1. Rezeptblatt ohne Haltbarkeit rückt nach: Stack (0,0), Weight (0,1), Value (1,0); mit Haltbarkeit wie bisher.
# 2. F32 bis zur richtigen Summe: Zeile „Cold protection“ im Inventar aus (zeigte Schadensminderung).
# 3. Tagebuch-Belohnung: Bild T_XP (Buchstaben im Bild, nicht übersetzbar) → Siegel ohne Buchstaben, Gold statt Grün.
RS0_SICHT3 = """(fn AshRS0Sicht (Wert)
  (if (or (Utilities|String|EqualExactly(String) Wert "\u2013") (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Text) (Widget|GetText(Text) (Variables|W_Crafting|GetAshRType))) (Utilities|String|ToString(Text) (Utilities|Text|MakeTextfromStringTable(Advanced) "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI" "src:Material"))))
    (Widget|SetVisibility (Variables|W_Crafting|GetAshRS0) "Collapsed")
    (Layout|UniformGridSlot|SetRow (Slot|SlotasUniformGridSlot (Variables|W_Crafting|GetAshRS2)) 0)
    (Layout|UniformGridSlot|SetRow (Slot|SlotasUniformGridSlot (Variables|W_Crafting|GetAshRS3)) 1)
    (Layout|UniformGridSlot|SetColumn (Slot|SlotasUniformGridSlot (Variables|W_Crafting|GetAshRS3)) 0)
    (else
      (Widget|SetVisibility (Variables|W_Crafting|GetAshRS0) "Visible")
      (Layout|UniformGridSlot|SetRow (Slot|SlotasUniformGridSlot (Variables|W_Crafting|GetAshRS2)) 1)
      (Layout|UniformGridSlot|SetRow (Slot|SlotasUniformGridSlot (Variables|W_Crafting|GetAshRS3)) 1)
      (Layout|UniformGridSlot|SetColumn (Slot|SlotasUniformGridSlot (Variables|W_Crafting|GetAshRS3)) 1))))"""
SIEGEL = "/Game/Ash/UI/Menus/T_AshMenu_Siegelbild.T_AshMenu_Siegelbild"
if U10 == "pruefer_auflagen":
    b = unreal.load_asset(P_CRAFT)
    for n in ("AshRS2", "AshRS3"):
        reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(P_CRAFT)), widget=ref(f"{bp_pfad(P_CRAFT)}:WidgetTree.{n}"), bIsVariable=True)
    BT.compile_blueprint(b, True)
    g = BT.get_graph(b, "AshRS0Sicht")
    leeren(g)
    schreiben(g, RS0_SICHT3)
    meine.append(P_CRAFT)
    unreal.load_asset(P_INV)
    w_(P_INV, "AshRowCold").set_visibility(unreal.SlateVisibility.COLLAPSED)
    meine.append(P_INV)
    qi = pfad("W_QuestInformation")
    bq = unreal.load_asset(qi)
    gq = BT.get_graph(bq, "Set Reward Widgets")
    z = 0
    for ni in BT.get_node_infos(BT.find_nodes(gq, "")):
        pins = list(ni.input_pins)
        if any("T_XP" in str(p.value) for p in pins):
            for p in pins:
                if "T_XP" in str(p.value):
                    BT.set_pin_value(p.pin_id, SIEGEL)
                    z += 1
                elif "G=0.982251" in str(p.value):
                    BT.set_pin_value(p.pin_id, "(R=0.871367,G=0.623960,B=0.194618,A=1.000000)")
    print(TAG, "XP-Bild ersetzt", z)
    meine.append(qi)
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()


# ===================== F32 (Leitung 09.11.): Kälteschutz im Werte-Kasten (UNGEPRÜFT, nur Knoten-Eingriff) =====================
# W_Inventory.AshValues zeigte bei „Cold protection“ CalculateArmorReduction (Schadensminderung, ohne ×100). Der Kälteschutz aller
# angelegten Kleidung liegt im Paket schon summiert vor: BPC_PlayerStatsComponent „Armor Temperature“ (vom Inventar über
# SerArmorTemperature gesetzt; Summe aus SItemArmorProperties.TemperaturetoAdd). Darum keine neue Summen-Funktion: nur die eine
# Verbindung Truncate(CalculateArmorReduction) -> Truncate(Armor Temperature des Spielerwerte-Bausteins) wird umgehängt.
if U10 == "kaelte":
    g = BT.get_graph(unreal.load_asset(P_INV), "AshValues")
    infos, pins = _infos(g)
    st = next(ni for ni in infos if str(ni.type_id).endswith("SetText(Text)") and any(
        (lambda q: q and str(q[0].type_id).endswith("GetAshNumCold"))(_quelle(p, pins)) for p in ni.input_pins))
    tt = next(q for q in (_quelle(p, pins) for p in st.input_pins) if q and str(q[0].type_id).endswith("ToText(String)"))[0]
    ap_ = _quelle(_pin(tt, "InString"), pins)[0]
    ts = _quelle(_pin(ap_, "A"), pins)[0]
    tr = _quelle(next(p for p in ts.input_pins if list(p.connected_pins)), pins)[0]
    assert "Truncate" in str(tr.type_id), tr.type_id
    tr_in = next(p for p in tr.input_pins if list(p.connected_pins))
    alt = _quelle(tr_in, pins)[0]
    komp = next((ni for ni in infos if "GetComponentByClass" in str(ni.type_id)
                 and "BPC_PlayerStatsComponent" in " ".join(str(p.value) for p in ni.input_pins)), None) \
        or next((ni for ni in infos if "GetComponentByClass" in str(ni.type_id)), None)
    typ = typ_von(g, "GetArmorTemperature")
    if str(alt.type_id).endswith("GetArmorTemperature"):
        print(TAG, "Kälteschutz schon umgehängt")
    elif not (komp and typ):
        kand = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, "Temperature")]
        raise RuntimeError(f"Kälteschutz: Baustein {bool(komp)}, Getter {typ}; Kandidaten {kand[:12]}")
    else:
        get = BT.get_node_infos([BT.create_node(g, typ, unreal.IntPoint(0, 0))])[0]
        BT.connect_pins(_pin(komp, "ReturnValue", True).pin_id, _pin(get, "self").pin_id)
        BT.break_pins(list(tr_in.connected_pins)[0], tr_in.pin_id)
        BT.connect_pins(get.output_pins[0].pin_id, tr_in.pin_id)
        print(TAG, "Kälteschutz: Truncate hängt jetzt an", typ, "(vorher", str(alt.type_id) + ")")
    meine.append(P_INV)
    print(TAG, "W_Inventory", kompilieren(P_INV))
    speichern()


# ===================== EN-Quelle „Surivor Points“ → „Survivor Points“ (Paket-Tippfehler, u4_texte Z.804 „EN-Quelle berichtigen“) =====================
if U10 == "survivor":
    qi = pfad("W_QuestInformation")
    bq = unreal.load_asset(qi)
    z = 0
    for gn in ("Set Reward Widgets",):
        gq = BT.get_graph(bq, gn)
        for ni in BT.get_node_infos(BT.find_nodes(gq, "")):
            for p in ni.input_pins:
                if "Surivor" in str(p.value):
                    BT.set_pin_value(p.pin_id, str(p.value).replace("Surivor", "Survivor"))
                    z += 1
    print(TAG, "Survivor", z)
    meine.append(qi)
    kompilieren(qi)
    speichern()


# ===================== Tagebuch-Belohnung nachgebessert (Prüfer lehnte ab, 09.11.) =====================
# T_AshMenu_Siegelbild ist ein gemaltes Menübild (bräunlich, verwaschen) → klares HUD-Siegel T_AshUI_Siegel.
# Grün kam aus W_RewardItem.AmountText (fest 0.98 G) → Gold A3.
if U10 == "belohnung":
    qi = pfad("W_QuestInformation")
    bq = unreal.load_asset(qi)
    gq = BT.get_graph(bq, "Set Reward Widgets")
    z = 0
    for ni in BT.get_node_infos(BT.find_nodes(gq, "")):
        for p in ni.input_pins:
            if "T_AshMenu_Siegelbild" in str(p.value):
                BT.set_pin_value(p.pin_id, "/Game/Ash/UI/Style/Brushes/T_AshUI_Siegel.T_AshUI_Siegel")
                z += 1
    print(TAG, "Siegel", z)
    ri = pfad("W_RewardItem")
    unreal.load_asset(ri)
    w_(ri, "AmountText").set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=lin("#F0CF7A")))
    for p in (qi, ri):
        meine.append(p)
        kompilieren(p)
    speichern()


# ===================== Posten je (Leitung 09.11.): Händlerposten mit Zeilenumbruch vor „(je“ (UNGEPRÜFT) =====================
# Eigener Abschnitt, weil l2b_d2 nicht erneut laufen darf (würde AshRS0Sicht der Leitung überschreiben). Nur kette() in W_Shop_Item;
# Gegenstandsnamen sind schon über name_strings (l2b_d) übersetzt. Ein zweiter Lauf findet nichts mehr (Zähler 0).
if U10 == "posten_je":
    psi = pfad("W_Shop_Item")
    nje = kette_ueberall(psi, "{0}\n(je {1})", "shop.item_each_nl") + kette_ueberall(psi, "{0} ×{1}\n(je {2})", "shop.item_times_each_nl")
    print(TAG, "Posten je (mit Umbruch)", nje, "(erwartet ≥1)")
    meine.append(psi)
    print(TAG, "W_Shop_Item", kompilieren(psi))
    speichern()


# ===================== F32 Nachbesserung (Leitung 09.11.): kaelte nahm BPCPlayerInventoryComponent.GetArmorTemperature ohne Ziel =====================
# (Kompilierfehler „Target must have a connection“). Richtig: BPCPlayerStatsComponent.GetArmorTemperature mit Ziel = der vorhandene
# GetComponentByClass(BPC_PlayerStatsComponent) in AshValues. Danach Kälteschutz-Zeile wieder sichtbar.
if U10 == "kaelte2":
    b = unreal.load_asset(P_INV)
    g = BT.get_graph(b, "AshValues")
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    alt = [n for n in infos if "GetArmorTemperature" in str(n.type_id)]
    print(TAG, "Typen", [str(n.type_id) for n in alt])
    comp = [n for n in infos if str(n.type_id).endswith("GetComponentByClass")]
    assert len(alt) == 1 and len(comp) == 1, (len(alt), len(comp))
    ziele = [c for p in alt[0].output_pins for c in p.connected_pins]
    BT.delete_node(alt[0].node)
    neu = BT.get_node_infos([BT.create_node(g, "Class|BPCPlayerStatsComponent|GetArmorTemperature", unreal.IntPoint(400, 600))])[0]
    BT.connect_pins(next(p for p in comp[0].output_pins if str(p.name) == "ReturnValue").pin_id, next(p for p in neu.input_pins if str(p.name) == "self").pin_id)
    aus = next(p for p in neu.output_pins)
    for z in ziele:
        BT.connect_pins(aus.pin_id, z)
    print(TAG, "Kälteschutz", [l.strip()[:200] for l in BT.read_graph_dsl(g).splitlines() if "AshNumCold" in l])
    unreal.load_asset(P_INV)
    w_(P_INV, "AshRowCold").set_visibility(unreal.SlateVisibility.SELF_HIT_TEST_INVISIBLE)
    meine.append(P_INV)
    print(TAG, "Kompilieren", kompilieren(P_INV))
    speichern()


# ===================== Fehlerflut W_Ability (S7even 09.11.: „ganz viele Fehlermeldungen im Message Log“) =====================
# W_PlayerStats.W_Ability_Drone (Mapping „Drone“) fragt per Timer jede Sekunde die Taste ab; seit 10j gibt es die Belegung nicht mehr
# → „index 0 from array of length 0“ + „Accessed None CurrentKey“ je Sekunde. Beide Fähigkeits-Anzeigen sind ausgeblendet; leerer
# Mapping Name → PreConstruct nimmt Shortcut Text (X/F) und startet keinen Timer. Zurück: Mapping Name wieder „Drone“/„Sense“.
if U10 == "ability_ruhe":
    p = pfad("W_PlayerStats")
    unreal.load_asset(p)
    for n in ("W_Ability_Drone", "W_Ability_SurvivalSense"):
        w_(p, n).set_editor_property("Mapping Name", unreal.Name(""))
        print(TAG, n, "Mapping leer")
    meine.append(p)
    kompilieren(p)
    speichern()


# ===================== Tastenzeichen Entf/Del sprachabhängig (Leitung 09.11., Bild g22_1280_haendler: „Entf“ im englischen Spiel) =====================
if U10 == "taste_entf":
    z = 0
    for n in ("W_Shop", "WBP_AshSaveWindow", "W_Inventory", "W_Inventory_ItemOptions", "W_Crafting"):
        p = pfad(n)
        unreal.load_asset(p)
        hit = False
        for name, kl, par, _ in baum(p):
            if kl == "TextBlock" and str(w_(p, name).get_editor_property("text")).strip() in ("Entf", "Del"):
                w_(p, name).set_editor_property("text", unreal.TextLibrary.text_from_string_table(ST_ID, "key.delete"))
                z += 1
                hit = True
        if hit:
            meine.append(p)
    print(TAG, "Entf/Del", z)
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()


# ===================== Niedergeschlagen im Ash-Stil (Prüfer lehnte r10_tod ab, 09.11.) =====================
# UpdateKnockedState: Text über ST_AshUI (hud.knocked_out / hud.being_revived), Schrift Messing statt Rosa, Siegel statt Paket-Warndreieck
# (Messing), Linie bleibt rot (Rot nur für die Linie). Nur Pin-Werte, kein leeren/schreiben.
KN_TAUSCH = [
    ('"YOU ARE KNOCKED"', 'LOCTABLE("/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI", "hud.knocked_out")'),
    ('"BEING REVIVED!"', 'LOCTABLE("/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI", "hud.being_revived")'),
    ("(R=1.000000,G=0.505882,B=0.443137,A=1.000000)", "(R=0.871367,G=0.623960,B=0.194618,A=1.000000)"),
    ("(R=0.521173,G=1.000000,B=0.647914,A=1.000000)", "(R=0.693872,G=0.651406,B=0.552011,A=1.000000)"),
    ("/Game/Ash/Shared/BaseAssets/Assets/Art/UI/T_Alert_UI.T_Alert_UI", "/Game/Ash/UI/Style/Brushes/T_AshUI_Siegel.T_AshUI_Siegel"),
    ("(R=1.000000,G=0.176471,B=0.164706,A=1.000000)", "(R=0.871367,G=0.623960,B=0.194618,A=1.000000)"),
]
if U10 == "knocked":
    b = unreal.load_asset(P_STATS)
    z = 0
    for gn in ("Update Knocked State", "EventGraph"):
        g = BT.get_graph(b, gn)
        for ni in BT.get_node_infos(BT.find_nodes(g, "")):
            for p in ni.input_pins:
                v = str(p.value)
                for alt, neu in KN_TAUSCH:
                    if alt.strip('"') and (v == alt.strip('"') or (alt.startswith('"') and alt.strip('"') in v and "NSLOCTEXT" in v) or (not alt.startswith('"') and alt in v)):
                        BT.set_pin_value(p.pin_id, neu if alt.startswith('"') else v.replace(alt, neu))
                        z += 1
                        break
    print(TAG, "Niedergeschlagen Pins", z)
    unreal.load_asset(P_STATS)
    w_(P_STATS, "ImageKnocked").set_editor_property("brush", w_(P_STATS, "ImageKnocked").get_editor_property("brush"))
    meine.append(P_STATS)
    print(TAG, kompilieren(P_STATS))
    speichern()


# ===================== Niedergeschlagen-Linie wie Lebenslinie (Prüfer 09.11.) =====================
# W_Stat (Klasse) ist nur noch beim Niedergeschlagen sichtbar (die alten HUD-Werte darin sind seit A7 ausgeblendet). Spur mit Messingsaum,
# kein „+“-Symbol, kein Paket-Kasten; Höhe 12 wie die Lebenslinie. Füllfarbe kommt weiter aus UpdateKnockedState (rot).
if U10 == "knocked_linie":
    ps = pfad("W_Stat")
    unreal.load_asset(ps)
    spur(w_(ps, "Progress"))
    w_(ps, "Icon").set_visibility(unreal.SlateVisibility.COLLAPSED)
    bd = w_(ps, "Border")
    br = bd.get_editor_property("background")
    br.set_editor_property("tint_color", unreal.SlateColor(specified_color=lin("#000000", 0.0)))
    bd.set_editor_property("background", br)
    w_(ps, "SizeBox_5").set_editor_property("height_override", 12.0)
    meine.append(ps)
    print(TAG, kompilieren(ps))
    speichern()


# ===================== Einstellungen (S7even 09.11., Video): Reiter nur Q/E, Rahmen überlagert, Titel deutsch =====================
# 1. Reiter per Klick (Regel „Menüs nur Klicken“): OnMouseButtonDown prüft, über welchem Reiter die Maus ist; Reiter-Kästen hit-testbar.
# 2. Rahmen hatten feste Pixel-Abstände für 16:9 (links 96…826, rechts ab 1133) – im breiten Fenster schob sich der linke unter den
#    rechten (Werte hinter „Description“). Jetzt liegen beide in einer mittigen 16:9-Fläche (SizeBox 1920) wie die U4a-Fenster.
# 3. Rahmentitel kam aus ReiterNamen (deutsch) per ToText → englische Namen + MakeTextfromStringTable(src:<Name>).
P_SETW = "/Game/Ash/UI/Menus/WBP_AshSettings"
SET_MAUS = """(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (for i (range 7)
    (if (Widget|IsHovered (Widget|Panel|GetChildAt (Variables|WBP_AshSettings|GetReiter) i))
      (CallFunction|ReiterZeigen :Nr i)))
  (return (Widget|EventReply|Handled)))"""
if U10 == "einst_fix":
    b = unreal.load_asset(P_SETW)
    # 3. Titel
    cdo = unreal.get_default_object(b.generated_class())
    cdo.set_editor_property("ReiterNamen", ["Game", "HUD", "Graphics", "Audio", "Controls", "Accessibility", "About"])
    g = BT.get_graph(b, "ReiterZeigen")
    k = lambda pid: re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(pid))
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    get_ = [n for n in infos if "Array|Get" in str(n.type_id)]
    tt = [n for n in infos if str(n.type_id).endswith("ToText(String)")]
    ziel_tt = None
    for n in tt:
        ein = n.input_pins[0]
        if any(k(c) in {k(p.pin_id) for a in get_ for p in a.output_pins} for c in ein.connected_pins):
            ziel_tt = n
    if ziel_tt:
        quelle = list(ziel_tt.input_pins[0].connected_pins)[0]
        ziele = [c for p in ziel_tt.output_pins for c in p.connected_pins]
        BT.delete_node(ziel_tt.node)
        ap = BT.get_node_infos([BT.create_node(g, "Utilities|String|Append", unreal.IntPoint(0, 400))])[0]
        mt = BT.get_node_infos([BT.create_node(g, "Utilities|Text|MakeTextfromStringTable(Advanced)", unreal.IntPoint(300, 400))])[0]
        BT.set_pin_value(next(p for p in ap.input_pins if str(p.name) == "A").pin_id, "src:")
        BT.connect_pins(quelle, next(p for p in ap.input_pins if str(p.name) == "B").pin_id)
        BT.set_pin_value(next(p for p in mt.input_pins if str(p.name) == "TableId").pin_id, "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI")
        BT.connect_pins(next(p for p in ap.output_pins if str(p.name) == "ReturnValue").pin_id, next(p for p in mt.input_pins if str(p.name) == "Key").pin_id)
        for z in ziele:
            BT.connect_pins(next(p for p in mt.output_pins if str(p.name) == "ReturnValue").pin_id, z)
    print(TAG, "Titel", [l.strip()[:160] for l in BT.read_graph_dsl(g).splitlines() if "TitelText" in l])
    # 1. Klick
    funcs = [str(x) for x in BT.list_graphs(b)] if hasattr(BT, "list_graphs") else []
    gm = BT.get_graph(b, "OnMouseButtonDown") if any("OnMouseButtonDown" in f for f in funcs) else graph_neu(b, "OnMouseButtonDown")
    leeren(gm)
    schreiben(gm, SET_MAUS)
    for i in range(7):
        w_(P_SETW, f"Reiter{i}").set_visibility(unreal.SlateVisibility.VISIBLE)
    # 2. 16:9-Fläche
    if w_(P_SETW, "Mitte169"):
        w_(P_SETW, "Mitte169").set_width_override(1920.0)
    if not w_(P_SETW, "Mitte169"):
        sbx = add(P_SETW, C["SizeBox"], "Mitte169", "Wurzel")
        sbx.set_width_override(1920.0)   # setzt auch den Schalter „Override“ (set_editor_property tut das nicht)
        slot(sbx, h="CENTER", v="FILL")
        add(P_SETW, C["Overlay"], "Mitte169O", "Mitte169")
        for n, pad in (("SeiteRahmen", (96, 130, 826, 108)), ("ErklaerRahmen", (1133, 130, 96, 108))):
            reg("MoveWidget", widgetBlueprint=ref(bp_pfad(P_SETW)), widget=ref(f"{bp_pfad(P_SETW)}:WidgetTree.{n}"),
                newParent=ref(f"{bp_pfad(P_SETW)}:WidgetTree.Mitte169O"), childIndex=-1)
            slot(w_(P_SETW, n), pad=pad, h="FILL", v="FILL")
    print(TAG, "Wurzel", [c.get_name() for c in w_(P_SETW, "Wurzel").get_all_children()], [c.get_name() for c in w_(P_SETW, "Mitte169O").get_all_children()])
    meine.append(P_SETW)
    print(TAG, kompilieren(P_SETW))
    speichern()


# ===================== Einstellungszeile: Pfeile ‹ › mit größerer Klickfläche (Leitung 09.11.) =====================
# „‹“ war ~6 px breit; ein Klick knapp daneben traf die Zeile und zählte hoch (R_MAUS: nicht über Links → +1).
if U10 == "pfeil_flaeche":
    pr = "/Game/Ash/UI/Menus/WBP_AshSettingRow"
    unreal.load_asset(pr)
    for n in ("Links", "Rechts"):
        t = w_(pr, n)
        t.set_editor_property("min_desired_width", 28.0)
        t.set_editor_property("justification", unreal.TextJustify.CENTER)
    meine.append(pr)
    print(TAG, kompilieren(pr))
    speichern()


# ===================== Beenden-Rückfrage: Klick auf „Yes“ kam nicht an (S7even 09.11.: „mehrfach Yes drücken“) =====================
# Im Play: Maus über KnopfJa (IsHovered true), Mausdruck setzt den Knopf aber nicht auf „gedrückt“; direkter Aufruf BeendenJa beendet.
# Absicherung: OnMouseButtonDown des Hauptmenüs wertet bei offener Rückfrage Ja/Nein selbst aus (wirkt beim Drücken).
MAIN_MAUS2 = """(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (Widget|IsVisible (Variables|WBP_AshMainMenu|GetRueckfrage))
    (if (Widget|IsHovered (Variables|WBP_AshMainMenu|GetKnopfJa))
      (Class|WLobbyMenu|ExitGame :self (Variables|Default|GetLobby))
      (return (Widget|EventReply|Handled))
      (elif (Widget|IsHovered (Variables|WBP_AshMainMenu|GetKnopfNein))
        (Widget|SetVisibility (Variables|WBP_AshMainMenu|GetRueckfrage) "Collapsed")
        (return (Widget|EventReply|Handled))
        (else
          (return (Widget|EventReply|Unhandled)))))
    (else
      (if (Widget|IsHovered (Widget|Panel|GetChildAt (Variables|WBP_AshMainMenu|GetListe) (Variables|Default|GetAuswahl)))
        (CallFunction|Bestaetigen)
        (return (Widget|EventReply|Handled))
        (else
          (return (Widget|EventReply|Unhandled)))))))"""
# Nach rueck_fokus unnötig (Knopf nimmt den Druck selbst): beenden_klick_zurueck stellt die Fassung aus u4b_menue.py her.
MAIN_MAUS_ALT = """(fn OnMouseButtonDown (MyGeometry MouseEvent)
  (if (Widget|IsVisible (Variables|WBP_AshMainMenu|GetRueckfrage))
    (return (Widget|EventReply|Unhandled))
    (else
      (if (Widget|IsHovered (Widget|Panel|GetChildAt (Variables|WBP_AshMainMenu|GetListe) (Variables|Default|GetAuswahl)))
        (CallFunction|Bestaetigen)
        (return (Widget|EventReply|Handled))
        (else
          (return (Widget|EventReply|Unhandled)))))))"""
if U10 == "beenden_klick_zurueck":
    pm = "/Game/Ash/UI/Menus/WBP_AshMainMenu"
    b = unreal.load_asset(pm)
    g = BT.get_graph(b, "OnMouseButtonDown")
    leeren(g)
    schreiben(g, MAIN_MAUS_ALT)
    meine.append(pm)
    print(TAG, kompilieren(pm))
    speichern()

if U10 == "beenden_klick":
    pm = "/Game/Ash/UI/Menus/WBP_AshMainMenu"
    b = unreal.load_asset(pm)
    g = BT.get_graph(b, "OnMouseButtonDown")
    leeren(g)
    schreiben(g, MAIN_MAUS2)
    meine.append(pm)
    print(TAG, kompilieren(pm))
    speichern()


# ===================== Rückfrage-Knöpfe nicht fokussierbar (Ursache „mehrfach Yes“) =====================
# Der Tick des Hauptmenüs (und der Pause) setzt den Tastatur-Fokus zurück aufs Fenster; ein Knopf, der beim Drücken den Fokus nimmt,
# verliert ihn im nächsten Bild und bricht den Druck ab (OnClicked kommt nie). Ohne Fokus bleibt der Druck stehen. Tastatur: E/Esc.
RUECK_KNOEPFE = {"WBP_AshMainMenu": ("KnopfJa", "KnopfNein"), "WBP_AshPauseMenu": ("RueckJa", "RueckNein"),
                 "WBP_AshSaveWindow": ("FrageJa", "FrageNein"), "WBP_AshLager": ("RausJa", "RausNein")}
if U10 == "rueck_fokus":
    for bpn, knoepfe in RUECK_KNOEPFE.items():
        p = pfad(bpn)
        unreal.load_asset(p)
        for k in knoepfe:
            if w_(p, k):
                w_(p, k).set_editor_property("is_focusable", False)
                print(TAG, bpn, k, "nicht fokussierbar")
        meine.append(p)
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()


# ===================== Alle Ash-Knöpfe nicht fokussierbar (S7even 09.11.: „bei den anklickbaren Dingern mehrfach drücken“) =====================
# Viele Fenster setzen im Tick den Tastatur-Fokus aufs Fenster zurück (Hauptmenü, Pause, Einstellungen, Inventar AshFocusTick …). Ein Knopf,
# der beim Drücken den Fokus nimmt, verliert ihn im nächsten Bild und bricht den Klick ab. Bedienung ist Maus + Tasten am Fenster
# (OnKeyDown), keine Fokus-Navigation – darum alle Buttons unter /Game/Ash/UI is_focusable = False. Zurück: Liste FOKUS_LOG.
if U10 == "knoepfe_fokus":
    import json as _j
    log = {}
    for a in ar.get_assets_by_path("/Game/Ash/UI", recursive=True):
        if str(a.asset_class_path.asset_name) != "WidgetBlueprint":
            continue
        p = str(a.package_name)
        try:
            unreal.load_asset(p)
            tree = baum(p)
        except Exception:
            continue
        geaendert = []
        for n, kl, par, _ in tree:
            w = w_(p, n)
            if isinstance(w, unreal.Button) and w.get_editor_property("is_focusable"):
                w.set_editor_property("is_focusable", False)
                geaendert.append(n)
        if geaendert:
            log[p] = geaendert
            meine.append(p)
    open("G:/Game/Tools/ash_tables/u4_fokus_log.json", "w", encoding="utf-8").write(_j.dumps(log, ensure_ascii=False, indent=1))
    print(TAG, "Knöpfe", sum(len(v) for v in log.values()), "in", len(log), "Fenstern")
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()
