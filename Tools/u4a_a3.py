# U4a-Fenster im Stil A3: Rahmen, Knöpfe, Tasten, Fächer und HUD wie die U4b-Fenster vom 08.11. (gleiche Bausteine, gleiche Werte).
# Plan: docs/superpowers/plans/2026-11-08-u4a-fenster-a3.md (Aufgaben 0, 1, 3, 4, 7). Die Graph-Teile (Titel wechseln, Öffnen,
# Reiter, Fach unter der Maus) baut der Bau-Chat nach dem Lesen, sie stehen nur im Plan.
# VORBEREITET OHNE EDITOR, UNGEPRÜFT: zuerst „lesen“, dann die Namen in KAESTEN gegen H:/ASH/Saved/u4a_a3 prüfen.
# Aufruf je Abschnitt (kein Play, Oberfläche Englisch, nur wenn kein anderer Chat im Editor baut):
#   ue_remote.py "G:/Game/Tools/u4a_a3.py <abschnitt>" --project Ash --timeout 300
# Abschnitte: lesen | rahmen | knoepfe | tasten | faecher | quelle_en (L2) | hud | lesen_rest | rest (Aufgabe 10) | tasten_raus, tasten_zurueck (10j) | codeschloss_raus, codeschloss_zurueck (10l, je Karte)
import os
import re
import sys

A3 = sys.argv[1] if len(sys.argv) > 1 else "lesen"
RE_NAME = sys.argv[2] if len(sys.argv) > 2 else ""
sys.argv = [sys.argv[0], "-"]   # u4b_menue.py nur als Helfer laden: kein Abschnitt heißt „-“, dort läuft nichts
exec(open("G:/Game/Tools/u4b_menue.py", encoding="utf-8").read())
TAG = "Ash a3:"
UI = "/Game/Ash/UI"
FRAME_C = f"{bp_pfad(P_FRAME)}_C"
P_INV, P_CRAFT, P_SLOT, P_STATS = f"{UI}/W_Inventory", f"{UI}/W_Crafting", f"{UI}/W_ItemSlot", f"{UI}/W_PlayerStats"
P_FEUERFACH = f"{MENUS}/WBP_AshFeuerFach"
NEBEN = lin("#B5AB97")


_PFADE = {}


def pfad(n):
    """Paketpfad eines Widgets unter /Game/Ash/UI (auch in Unterordnern wie Chat/, Lobby/, Mission/)."""
    if not _PFADE:
        for a in ar.get_assets_by_path("/Game/Ash/UI", recursive=True):
            if str(a.asset_class_path.asset_name) == "WidgetBlueprint":
                _PFADE.setdefault(str(a.asset_name), str(a.package_name))
    return _PFADE.get(n, f"{MENUS}/{n}" if n.startswith("WBP_") else f"{UI}/{n}")


def eltern(bp, name):
    return next(e[2] for e in baum(bp) if e[0] == name)


def kinder(bp, name):
    return [e[0] for e in baum(bp) if e[2] == name]


def stil(w, fi, col, upper=True, shadow=None):
    """Nur Schrift und Farbe setzen, der Text bleibt (wird oft vom Graphen gesetzt)."""
    w.set_editor_property("font", fi)
    w.set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=col))
    if upper:
        w.set_editor_property("text_transform_policy", unreal.TextTransformPolicy.TO_UPPER)
    if shadow:
        w.set_editor_property("shadow_offset", unreal.Vector2D(0, 1))
        w.set_editor_property("shadow_color_and_opacity", shadow)


# ===================== Aufgabe 0: lesen (speichert nichts; beim Beenden „Don't Save“) =====================
ZIELE = ["W_InventoryHUD", "W_Inventory", "W_Crafting", "W_ItemSlot", "W_Hotbar", "W_PlayerStats", "W_Refinery", "W_ArmorPanel",
         "W_NearbyLoot", "W_CraftingListing", "W_CraftingQueue", "W_CraftingRecipe", "W_AshCraftHeader", "W_Inventory_ItemOptions",
         "W_Inventory_ItemOptions_ActionButton", "W_InputHelp", "W_MenuSwitchButton", "W_DragItem", "WBP_AshFeuerFach"]
# Aufgabe 10: alle sichtbaren Widgets, die weder U4b noch dieser Plan schon abdecken (Spalte neu = ja)
with open("G:/Game/Tools/ash_tables/u4_alle_fenster.csv", encoding="utf-8") as _f:
    REST = [z["widget"] for z in __import__("csv").DictReader(_f) if z["neu"] == "ja"]
PROPS = {"TextBlock": ("text", "font", "color_and_opacity", "text_transform_policy"),
         "Border": ("background", "padding"),
         "Image": ("brush", "color_and_opacity"),
         "Button": ("widget_style",),
         "ProgressBar": ("widget_style", "fill_color_and_opacity"),
         "SizeBox": ("width_override", "height_override"),
         "EditableTextBox": ("widget_style",)}


def kurz(v, n=300):
    try:
        s = v.export_text()
    except Exception:
        s = str(v)
    return s.replace("\n", " ")[:n]


if A3 in ("lesen", "lesen_rest"):
    ziel = "H:/ASH/Saved/u4a_a3"
    os.makedirs(ziel, exist_ok=True)
    for n in (ZIELE if A3 == "lesen" else REST):
        p = pfad(n)
        if not eal.does_asset_exist(p):
            print(TAG, "fehlt", p)
            continue
        bp = unreal.load_asset(p)
        zeilen = []
        for name, kl, par, sicht in baum(p):
            w = w_(p, name)
            teile = [f"{name} <{kl}> in {par} {sicht}"]
            for pr in PROPS.get(kl, ()):
                try:
                    teile.append(f"{pr}={kurz(w.get_editor_property(pr))}")
                except Exception as e:
                    teile.append(f"{pr}=?{e}")
            s = w.get_editor_property("slot")
            if isinstance(s, unreal.CanvasPanelSlot):
                teile.append(f"canvas={kurz(s.get_editor_property('layout_data'))} z={s.get_editor_property('z_order')}")
            zeilen.append(" | ".join(teile))
        with open(f"{ziel}/{n}__baum.txt", "w", encoding="utf-8") as f:
            f.write("\n".join(zeilen))
        ok = fehl = 0
        for g in BT.list_graphs(bp):
            try:
                t = str(BT.read_graph_dsl(g))
                ok += 1
            except Exception as e:
                t = f";; NICHT LESBAR: {e}"
                fehl += 1
            with open(f"{ziel}/{n}__{g.get_name()}.dsl", "w", encoding="utf-8") as f:
                f.write(t)
        print(TAG, n, len(zeilen), "Widgets,", ok, "Graphen gelesen,", fehl, "nicht lesbar")


# ===================== Aufgabe 1: Rahmen um die Kästen (Muster Händler s10n_raster) =====================
KAESTEN = [   # (Blueprint, Kasten, Inhalt oder None = einziges Kind, Rahmen, Titel EN = Quelle, Titeltext der Kopfzeile); DE über die Übersetzung
    (P_INV, "AshBagBox", "AshBagBox_V", "AshBagRahmen", "Backpack", "AshBagHead_T"),
    (P_INV, "AshNearbyBox", "AshNearbyBox_V", "AshNearbyRahmen", "Nearby", "AshNearbyHead_T"),
    (P_INV, "AshFigBox", "W_ArmorPanel", "AshFigRahmen", "Equipment", None),
    (P_INV, "AshValuesBox", "AshValuesBox_V", "AshValuesRahmen", "Stats", None),
    (P_INV, "AshChestBox", "AshChestBox_V", "AshChestRahmen", "Storage", "AshChestHead_T"),        # Titel wechselt (Aufgabe 2)
    (P_INV, "AshBenchBox", "AshBenchV", "AshBenchRahmen", "Workbench", "AshBenchHead_T"),        # Titel wechselt (Aufgabe 2)
    (P_INV, "AshRefineryBox", "W_Refinery", "AshRefineryRahmen", "Fire", None),                # Titel aus W_Refinery.TextBlock_8
    (P_INV, "AshConfirmBox", "AshConfirmBox_V", "AshConfirmRahmen", "Destroy", None),
    (P_CRAFT, "AshCListBox", None, "AshCListRahmen", "Recipes", None),
    (P_CRAFT, "AshCRecipeBox", None, "AshCRecipeRahmen", "Recipe", None),
    (P_CRAFT, "AshCQueueBox", None, "AshCQueueRahmen", "Queue", "AshCQueueHead_T"),     # Titel wechselt (Aufgabe 2)
]
NEBENTEXTE = [(P_INV, "Text_InventoryWeight"), (P_INV, "AshChestSlots"), (P_INV, "AshBenchWho"), (P_CRAFT, "AshCQueueHead_R")]


# Sprache (L0, 09.11.): Texte nur über die String-Tabelle ST_AshUI (Quelle Tools/ash_tables/st_ash_ui.csv, Englisch;
# Deutsch über die Übersetzung). unreal.Text(...) und DSL-Literale haben keinen Schlüssel und landen nicht im Gather.
ST_PATH = "/Game/Ash/UI/Localization/ST_AshUI"
ST_ID = ST_PATH + ".ST_AshUI"
ST_CSV = "G:/Game/Tools/ash_tables/ash_st_texte.csv"   # nicht st_ash_ui.csv: unter Windows dieselbe Datei wie die alte ST_Ash_UI.csv


def st_text(key):
    if not unreal.StringTableLibrary.is_registered_table_entry(ST_ID, key):
        raise RuntimeError(f"ST_AshUI ohne Eintrag {key} (erst Abschnitt st laufen lassen)")
    return unreal.TextLibrary.text_from_string_table(ST_ID, key)


def titel_key(titel):
    return "frame." + titel.lower()


def fig_kasten(bp):
    """W_ArmorPanel liegt ohne Kasten im Canvas: Border mit derselben Lage davor, Panel hinein (Name und Variable bleiben)."""
    if w_(bp, "AshFigBox"):
        return
    alt = w_(bp, "W_ArmorPanel").get_editor_property("slot")
    ld, z = alt.get_editor_property("layout_data"), alt.get_editor_property("z_order")
    cv = eltern(bp, "W_ArmorPanel")
    add(bp, C["Border"], "AshFigBox", cv, kinder(bp, cv).index("W_ArmorPanel"))
    s = w_(bp, "AshFigBox").get_editor_property("slot")
    s.set_editor_property("layout_data", ld)
    s.set_editor_property("z_order", z)
    reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.W_ArmorPanel"),
        newParent=ref(f"{bp_pfad(bp)}:WidgetTree.AshFigBox"), childIndex=0)


def rahmen_um(bp, kasten, inhalt, rname, titel, kopf):
    """Rahmen im Canvas parken, Inhalt in seinen Platz ziehen, Rahmen in den leeren Kasten ziehen (idempotent)."""
    if not w_(bp, rname):
        inhalt = inhalt or kinder(bp, kasten)[0]
        add(bp, FRAME_C, rname, eltern(bp, kasten))
        reg("SetNamedSlotContent", widgetBlueprint=ref(bp_pfad(bp)), hostWidget=ref(f"{bp_pfad(bp)}:WidgetTree.{rname}"),
            slotName="Inhalt", widgetClass=ref(C["Overlay"]), widgetName=rname + "Inhalt")
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{inhalt}"),
            newParent=ref(f"{bp_pfad(bp)}:WidgetTree.{rname}Inhalt"), childIndex=0)
        reg("MoveWidget", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{rname}"),
            newParent=ref(f"{bp_pfad(bp)}:WidgetTree.{kasten}"), childIndex=0)
        slot(w_(bp, inhalt), h="FILL", v="FILL")
    slot(w_(bp, rname), pad=(0, 0, 0, 0), h="FILL", v="FILL")
    w_(bp, rname).set_editor_property("Titel", st_text(titel_key(titel)))
    k = w_(bp, kasten)
    k.set_editor_property("background", brush(draw="NO_DRAW_TYPE"))   # Grund und Linien malt der Rahmen
    k.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
    if kopf and w_(bp, kopf):
        vis(w_(bp, kopf), "COLLAPSED")                                   # Titel steht jetzt im Rahmen
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{rname}"), bIsVariable=True)


if A3 == "st":
    import csv as _csv, io as _io
    if not eal.does_asset_exist(ST_PATH):
        unreal.AssetToolsHelpers.get_asset_tools().create_asset("ST_AshUI", ST_PATH.rsplit("/", 1)[0], unreal.StringTable, unreal.StringTableFactory())
    st = unreal.load_asset(ST_PATH)
    zeilen = list(_csv.DictReader(open(ST_CSV, encoding="utf-8")))
    assert len({z["Key"] for z in zeilen}) == len(zeilen), "doppelte Keys"
    out = _io.StringIO(); w = _csv.writer(out, lineterminator="\n"); w.writerow(["Key", "SourceString"])
    for z in zeilen:
        w.writerow([z["Key"], z["SourceString"]])
    have = {k: unreal.StringTableLibrary.get_table_entry_source_string(ST_ID, k) for k in unreal.StringTableLibrary.get_keys_from_string_table(ST_ID)}
    if have != {z["Key"]: z["SourceString"] for z in zeilen}:
        st.modify()
        assert unreal.StringTableLibrary.import_table_from_csv_string(ST_ID, out.getvalue()), "ST nicht eingelesen"
        meine.append(ST_PATH)
    print(TAG, "ST_AshUI", len(zeilen), "Einträge, Namespace", unreal.StringTableLibrary.get_table_namespace(ST_ID))
    speichern()

if A3 == "rahmen":
    for bp in (P_INV, P_CRAFT):
        unreal.load_asset(bp)
    fehlt = [(b, k) for b, k, *_ in KAESTEN if k != "AshFigBox" and not w_(b, k)]
    if fehlt:
        raise RuntimeError(f"Kästen fehlen, erst KAESTEN nach dem Lesen berichtigen: {fehlt}")
    fig_kasten(P_INV)
    for bp, kasten, inhalt, rname, titel, kopf in KAESTEN:
        rahmen_um(bp, kasten, inhalt, rname, titel, kopf)
        print(TAG, bp.rsplit("/", 1)[1], kasten, "->", rname, titel)
    for bp, n in NEBENTEXTE:
        if w_(bp, n):
            stil(w_(bp, n), font("F_AshSourceSans", "Regular", 12), NEBEN, upper=False)
    meine += [P_INV, P_CRAFT]
    for bp in (P_INV, P_CRAFT):
        kompilieren(bp)
    speichern()


# ===================== Aufgabe 3: Knöpfe und Tasten-Kästchen =====================
KNOPF_ZIELE = [P_INV, P_CRAFT, f"{UI}/W_Refinery", f"{UI}/W_Inventory_ItemOptions_ActionButton"]
HAUPT = {"ButtonCraftItem"}            # Hauptknopf (Gold, Cinzel): nur Herstellen
KOMPAKT = {"Button_56", "AddAmount", "AshR10", "AshRAll"}


def vorfahren(b, name):
    par = {e[0]: e[2] for e in b}
    kette = []
    while par.get(name, "-") != "-":
        name = par[name]
        kette.append(name)
    return kette


def tasten_namen(b):
    """Tasten-Kästchen aus U4a: Border, deren einziges Kind TextBlock <Name>_T heißt (AshCTake_K, AshBenchTakeK, AshKeyQ …)."""
    kl = {e[0]: e[1] for e in b}
    return [n for n, k, *_ in b if k == "Border" and kl.get(n + "_T") == "TextBlock"
            and [e[0] for e in b if e[2] == n] == [n + "_T"] and re.search(r"(_K|K|Key[QE])$", n)]


if A3 == "knoepfe":
    for bp in KNOPF_ZIELE:
        if not eal.does_asset_exist(bp):
            continue
        unreal.load_asset(bp)
        knoepfe = [e[0] for e in baum(bp) if e[1] == "Button"]
        for n in knoepfe:
            st = knopf_stil(n in HAUPT)
            if n in HAUPT:   # gesperrt („NOT ENOUGH ITEMS“): gedämpftes Gold (40 %), die dunkle Cinzel-Schrift bleibt lesbar
                gb = knopf_stil(True).get_editor_property("normal")   # (dunkler Grund wie normale Knöpfe ließ die Schrift verschwinden, Bild a3 09.11.)
                gb.set_editor_property("tint_color", unreal.SlateColor(lin("#FFFFFF", 0.7)))
                st.set_editor_property("disabled", gb)
            w_(bp, n).set_editor_property("widget_style", st)
            knopf_schein(bp, n)
        b = baum(bp)
        tasten = set(tasten_namen(b))
        for n, kl, par, _ in b:
            if kl != "TextBlock":
                continue
            kette = vorfahren(b, n)
            knopf = next((k for k in kette if k in knoepfe), None)
            if not knopf or any(k in tasten for k in kette):
                continue
            if knopf in HAUPT:
                stil(w_(bp, n), font("F_AshCinzel", "SemiBold", 13, 60), lin("#1A130A"))
            else:
                stil(w_(bp, n), font("F_AshOswald", "Regular", 13, 60), HELL)
        for n in knoepfe:   # Innenabstand 7 / 11 für Text-Knöpfe (U4a-Hülle „_H“); Filter-Knöpfe (_S) bleiben 0
            for k in kinder(bp, n + "Huelle"):
                if k.endswith("_H"):   # Mengenzeile (−, +, 10, All) ist schmal: kompakter, sonst wird „−“ gestaucht (Bild a3 09.11.)
                    slot(w_(bp, k), pad=(6, 3, 6, 3) if n in KOMPAKT else (11, 7, 11, 7), h="CENTER", v="CENTER")
        print(TAG, bp.rsplit("/", 1)[1], len(knoepfe), "Knöpfe")
        meine.append(bp)
        kompilieren(bp)
    speichern()

if A3 == "tasten":
    for bp in KNOPF_ZIELE + [f"{UI}/W_InventoryHUD", f"{UI}/W_InputHelp"]:
        if not eal.does_asset_exist(bp):
            continue
        unreal.load_asset(bp)
        namen = tasten_namen(baum(bp))
        for n in namen:
            k = w_(bp, n)
            k.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=KNOPF_GRUND, outline=(1, KNOPF_RAND)))
            k.set_editor_property("padding", unreal.Margin(6, 2, 6, 2))
            stil(w_(bp, n + "_T"), font("F_AshOswald", "Regular", 13), HELL, upper=False)
        print(TAG, bp.rsplit("/", 1)[1], "Tasten", namen)
        if namen:
            meine.append(bp)
            kompilieren(bp)
    speichern()


# ===================== Aufgabe 4: Fächer (Baum; Maus/gewählt kommt im Graphen) =====================
def fach_brush():   # §3b Fach: Grund #0A0908 (45 %), Rand 1 px #C9963E (32 %)
    return brush(draw="ROUNDED_BOX", tint=lin("#0A0908", 0.45), outline=(1, lin("#C9963E", 0.32)))


if A3 == "faecher":
    unreal.load_asset(P_SLOT)
    image(w_(P_SLOT, "AshSlotBg"), fach_brush())
    stil(w_(P_SLOT, "AmountText"), font("F_AshSourceSans", "SemiBold", 12), lin("#ECE4D2"), upper=False, shadow=SCHATTEN)  # wie FachMenge im Händler
    w_(P_SLOT, "SlotNumber").set_editor_property("color_and_opacity", unreal.SlateColor(specified_color=NEBEN))
    # Maus: Rand 2 px + Schein wie die Knöpfe (WBP_AshButtonHover prüft IsHovered von SizeBox_34 = ganzes Fach), über dem Grund
    hv = add(P_SLOT, f"{bp_pfad(P_HOVER)}_C", "AshSlotHover", "Overlay_125", 1)
    vis(hv, "HIT_TEST_INVISIBLE")
    slot(hv, h="FILL", v="FILL")
    # gewählt (AshPick, C1): Rand 2 px #F0CF7A statt Paket-Rand
    image(w_(P_SLOT, "AshPick"), brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.0), outline=(2, HELL)))
    unreal.load_asset(P_FEUERFACH)
    w_(P_FEUERFACH, "Rahmen").set_editor_property("background", fach_brush())
    meine += [P_SLOT, P_FEUERFACH]
    for bp in (P_SLOT, P_FEUERFACH):
        kompilieren(bp)
    speichern()


# ===================== Aufgabe L2: Quelltexte englisch (S7even 09.11.: erst Englisch, Deutsch über die Einstellung) =====================
# Ersetzt das feste Eindeutschen vom 08.11. Deutsche Baum-Texte bekommen den EN-Text aus Tools/ash_tables/u4_texte.csv;
# Deutsch kommt danach als Übersetzung über Localization Dashboard, PO und .locres (Plan Aufgaben L1–L5).
# Graph-Literale (FString + ToText(String) sind nie übersetzbar) meldet der Abschnitt nur, umgebaut wird im Graphen.
import csv
EN = {}
with open("G:/Game/Tools/ash_tables/u4_texte.csv", encoding="utf-8") as f:
    for z in csv.DictReader(f):
        if z["heute"] == "de" and z["en"]:
            EN[z["de"].strip().lower()] = z["en"].strip()
with open("G:/Game/Tools/ash_tables/ash_ui_strings.csv", encoding="utf-8") as f:
    for z in csv.DictReader(f):
        EN.setdefault(z["de"].strip().lower(), z["en"].strip())
TASTEN = {"t", "g", "h", "f", "r", "e", "q", "enter", "esc", "shift g", "del", "tab", "10", "+", "−", "-", "0"}
with open("G:/Game/Tools/ash_tables/u4_alle_fenster.csv", encoding="utf-8") as _f:
    SICHTBAR = [z["widget"] for z in csv.DictReader(_f) if z["sichtbar"] == "ja"]


def setze_text(w, s):
    """Weg aus Aufgabe L0 eintragen (nur einer mit Schlüssel landet im Gather). Vorläufig unreal.Text."""
    w.set_editor_property("text", unreal.Text(s))


def quelle_en_baum(n, p):
    """Deutsche Baum-Texte auf den englischen Quelltext setzen; gibt die Zahl der geänderten Texte zurück."""
    neu = 0
    for name, kl, par, _ in baum(p):
        if kl != "TextBlock":
            continue
        w = w_(p, name)
        alt = str(w.get_editor_property("text")).strip()
        k = alt.lower()
        if not k or k in TASTEN or not re.search("[a-zäöü]", k):
            continue
        en = EN.get(k)
        if en and en != alt:
            setze_text(w, en)
            neu += 1
            print(TAG, n, name, repr(alt), "->", repr(en))
        elif re.search(r"[äöüÄÖÜß]", alt):
            print(TAG, "OHNE EN", n, name, repr(alt), "(erst in u4_texte.csv ergänzen)")
    return neu


if A3 == "quelle_en":
    for n in SICHTBAR:
        p = pfad(n)
        if not eal.does_asset_exist(p):
            continue
        unreal.load_asset(p)
        if quelle_en_baum(n, p):
            meine.append(p)
            kompilieren(p)
    speichern()
    ziel = "H:/ASH/Saved/u4a_a3"   # Graph-Texte aus lesen/lesen_rest: deutsche brauchen EN, ToText(String) muss Text-Pin werden
    for d in sorted(os.listdir(ziel)) if os.path.isdir(ziel) else []:
        if d.endswith(".dsl"):
            g = open(f"{ziel}/{d}", encoding="utf-8").read()
            for s in sorted(set(re.findall(r'"([^"\n]{3,200})"', g))):
                if " " in s and re.search(r"[A-Za-zÄÖÜäöü]{3}", s) and "|" not in s:
                    print(TAG, "GRAPH-TEXT", d, repr(s), "EN:", repr(EN.get(s.lower(), s if not re.search(r"[äöüß]", s) else "?")))
            if "ToText(String)" in g:
                print(TAG, "TOTEXT-STRING", d, g.count("ToText(String)"), "Stellen (nicht übersetzbar, auf Text umbauen)")


# ===================== Aufgabe 7: HUD oben links (§1a, §3a) =====================
HUD_TEILE = {"AshPinBox", "AshSealGlow", "AshSeal", "AshLife", "AshLifeCap", "AshLifeNum", "AshStam", "AshStamCap", "AshDiamonds", "AshHotName",
             "AshLifeSaum", "AshStamSaum"}


def lage(w, l, t, wd, ht):
    ld = unreal.AnchorData()
    ld.anchors = unreal.Anchors(minimum=unreal.Vector2D(0, 0), maximum=unreal.Vector2D(0, 0))
    ld.offsets = unreal.Margin(l, t, wd, ht)
    ld.alignment = unreal.Vector2D(0, 0)
    w.get_editor_property("slot").set_editor_property("layout_data", ld)


if A3 == "hud":
    bp = P_STATS
    unreal.load_asset(bp)
    fremd = [e[0] for e in baum(bp) if e[2] == "AshHudCanvas" and e[0] not in HUD_TEILE]
    if fremd:   # z. B. eine Trefferspur, die mitwandern müsste
        raise RuntimeError(f"unbekannte HUD-Teile, erst Plan Aufgabe 7 ergänzen: {fremd}")
    X, Y, S = 38, 43, 123                  # Siegel links 2 %, oben 4 %, Ø 6,4 % (vorher 84)
    LX = X + S + 17                        # 0,9 % rechts vom Siegel
    LW, LH, LT = 384, 12, Y + 40           # Lebenslinie 20 % × 0,62 %
    SW, SH, ST = 300, 8, Y + 66            # Ausdauerlinie 15,6 % × 0,42 %
    lage(w_(bp, "AshSealGlow"), X - 26, Y - 26, S + 52, S + 52)
    lage(w_(bp, "AshSeal"), X, Y, S, S)
    lage(w_(bp, "AshLife"), LX, LT, LW, LH)
    lage(w_(bp, "AshStam"), LX, ST, SW, SH)
    lage(w_(bp, "AshLifeNum"), LX + LW + 12, LT + LH // 2 - 12, 40, 24)
    lage(w_(bp, "AshDiamonds"), LX - 4, Y + 97, 400, 70)
    for kap, x, mitte in (("AshLifeCap", LX + LW, LT + LH // 2), ("AshStamCap", LX + SW, ST + SH // 2)):   # Endkappe als Raute
        w = w_(bp, kap)
        image(w, brush(draw="BOX", tint=HELL))
        lage(w, x - 3, mitte - 3, 6, 6)
        drehen(w, 45.0)
    for saum, x, t, wd, ht in (("AshLifeSaum", LX, LT, LW, LH), ("AshStamSaum", LX, ST, SW, SH)):         # Messingsaum 1 px außen
        w = add(bp, C["Image"], saum, "AshHudCanvas")
        image(w, brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.0), outline=(1, lin("#C9963E", 0.45))))
        lage(w, x - 1, t - 1, wd + 2, ht + 2)
        vis(w, "HIT_TEST_INVISIBLE")
    for k in ("Hunger", "Thirst", "Cold", "Heat", "Poison", "Air"):    # Rauten 2 % statt 31 px
        sb = w_(bp, f"AshD{k}_S")
        if sb:
            sb.set_width_override(38)
            sb.set_height_override(38)
    meine.append(bp)
    kompilieren(bp)
    speichern()


# ===================== Aufgabe 10: Rest-Fenster in A3 (nur Aussehen; UNGEPRÜFT, vorbereitet 09.11. ohne Editor) =====================
# Liste REST = Tools/ash_tables/u4_alle_fenster.csv, Spalte neu = ja. Funktion, Anordnung und Größen bleiben;
# U3b (Bauen) und U5 (Dialog, Tod, Figur) bauen später um. Vorher „lesen_rest“ und FENSTER-Kästen eintragen.
TEXT_A3 = lin("#ECE4D2")
TITEL_A3 = lin("#E6C784")
OHNE_KNOPF = {"W_RadialMenu", "W_RadialPart", "W_RadialPart_Building", "W_Skill", "W_SkillLine", "W_SkillTreeBuilder",
              "W_SkillTree_Agility", "W_SkillTree_Power", "W_SkillTree_Survivor"}   # Buttons sind dort Grafik (Rad, Fertigkeits-Knoten)
HUD_REST = {"W_Notification", "W_ShortNotification", "W_QuestLogUpdated", "W_EliminationNotification", "W_RestrictedAreaWarning",
            "W_LevelUp", "W_MissionFinished", "W_Subtitle", "W_InGameQuestPanel", "W_Ingame_Objective", "W_PlayerInteraction",
            "W_Damage", "W_Edible", "W_CharacterEffect", "W_Ammo", "W_3DAmmo", "W_Crosshair", "W_Marker", "W_Minimap",
            "W_Health_Bar", "W_NPC_Nametag", "W_Playerlevel", "W_BuildingInfo", "W_InputInfo", "W_InputActionInfo", "W_Defeated", "W_Stat"}
HUD_KASTEN = {"W_PlayerInteraction", "W_InGameQuestPanel", "W_Ingame_Objective", "W_BuildingInfo"}   # §3: Kästen nur Quest, Hinweis, Bauen
FENSTER = {   # Widget: (Kasten = Border um den ganzen Inhalt, Titel). Kasten None = nach „lesen_rest“ eintragen
    "W_Menu": (None, "Journal"), "W_SkillMenu": (None, "Skills"),
    "W_InviteMenu": ("Border_0", "Invite"), "W_Dialogue": (None, "Conversation"), "W_Tutorial": ("Border_52", "Help"),
    "W_BuildingMenu": (None, "Build"), "W_Chat": (None, "Chat"), "W_Customization": (None, "Character")}   # Titel englisch (Quelle), deutsch über die Übersetzung; Gespräch: NPC-Name über TitelSetzen (Aufgabe 2)
ZAHL = re.compile(r"[\d\s.,:/%+\-−×]+")


def neutral(c):
    return max(c.r, c.g, c.b) - min(c.r, c.g, c.b) < 0.08


def dunkel(c):
    return 0.2126 * c.r + 0.7152 * c.g + 0.0722 * c.b < 0.06 and c.a >= 0.3


def a3_text(w, hud, im_knopf):
    gr = w.get_editor_property("font").get_editor_property("size")
    t = str(w.get_editor_property("text")).strip()
    alt = w.get_editor_property("color_and_opacity").get_editor_property("specified_color")
    if im_knopf:
        stil(w, font("F_AshOswald", "Regular", 13, 60), HELL)
        return
    if t and ZAHL.fullmatch(t):
        fi, col = font("F_AshOswald", "Regular", gr), None
    elif gr >= 18:
        fi, col = font("F_AshCinzel", "SemiBold", gr, 120), TITEL_A3
    else:
        fi, col = font("F_AshSourceSans", "Regular", gr), None
    if col is None:   # Signalfarben (rot, grün, Seltenheit) bleiben, nur Weiß/Grau wird Ash-Text bzw. Nebentext
        col = (TEXT_A3 if alt.r > 0.5 else NEBEN) if neutral(alt) else alt
    stil(w, fi, col, upper=False, shadow=SCHATTEN if hud else None)


def a3_widget(n, p):
    hud = n in HUD_REST
    b = baum(p)
    knoepfe = [] if n in OHNE_KNOPF else [e[0] for e in b if e[1] == "Button"]
    rich, bilder = [], 0
    for name, kl, par, _ in b:
        w = w_(p, name)
        if kl == "TextBlock":
            a3_text(w, hud, any(k in knoepfe for k in vorfahren(b, name)))
        elif kl == "RichTextBlock":
            rich.append(name)
        elif kl == "Border":
            bg = w.get_editor_property("background")
            if str(bg.get_editor_property("draw_as")).endswith("NO_DRAW_TYPE"):
                continue
            if dunkel(bg.get_editor_property("tint_color").get_editor_property("specified_color")):
                if not hud:
                    w.set_editor_property("background", kasten_brush())
                elif n in HUD_KASTEN:   # §3 Kasten rgba(8,8,10,.6), Saum wie Fach
                    w.set_editor_property("background", brush(draw="ROUNDED_BOX", tint=lin("#08080A", 0.6), outline=(1, lin("#C9963E", 0.32))))
                else:                   # §3: HUD-Text ohne Kasten, nur Schatten
                    w.set_editor_property("background", brush(draw="NO_DRAW_TYPE"))
        elif kl == "ProgressBar":       # Grund wie Schieber-Spur (§3b), Füllfarbe bleibt
            st = w.get_editor_property("widget_style")
            st.set_editor_property("background_image", brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.45), outline=(1, lin("#C9963E", 0.45))))
            w.set_editor_property("widget_style", st)
        elif kl == "Image":
            bilder += 1
    for k in knoepfe:
        w_(p, k).set_editor_property("widget_style", knopf_stil(False))
        knopf_schein(p, k)
    kasten, titel = FENSTER.get(n, (None, None))
    if kasten:
        rahmen_um(p, kasten, None, kasten + "Rahmen", titel, None)
    elif n in FENSTER:
        print(TAG, "KASTEN OFFEN", n, "(FENSTER nach lesen_rest eintragen, sonst ohne Rahmen)")
    de = 0   # Texte nicht hier umschreiben (unreal.Text löscht Schlüssel); das macht „sprache_baum“ über ST_AshUI (Leitung 09.11.)
    for name, kl, *_ in baum(p):   # Paket-Reste melden (Plan 10i)
        w = w_(p, name)
        if kl == "TextBlock" and re.search(r"\$|UMPS|UMSE|Dreamrise", str(w.get_editor_property("text"))):
            print(TAG, "PAKET-REST", n, name, repr(str(w.get_editor_property("text"))))
        if kl == "Image":
            res = w.get_editor_property("brush").get_editor_property("resource_object")
            if res and re.search(r"Logo|UMSE|Dreamrise|UMPS", res.get_path_name(), re.I):
                print(TAG, "PAKET-REST", n, name, res.get_path_name())
    print(TAG, n, f"{'HUD' if hud else 'Fenster/Teil'}: {len(knoepfe)} Knöpfe, {de} Texte auf EN-Quelle, Bilder {bilder} unverändert",
          f"RichText (Stil-Tabelle prüfen): {rich}" if rich else "")


REST_AUS = set()   # W_Dialogue: Rahmen um Border_2 brach den Graphen („No input structure to break“), jetzt ohne Rahmen   # kompiliert nach dem Umbau mit „No input structure to break for S Dialogue Branch“ (09.11.) -> 10e prüft

if A3 == "rest":
    for n in [x for x in REST if x not in REST_AUS]:
        p = pfad(n)
        if not eal.does_asset_exist(p):
            print(TAG, "fehlt", p)
            continue
        unreal.load_asset(p)
        a3_widget(n, p)
        meine.append(p)
        kompilieren(p)
    speichern()


# ===================== Aufgabe 10j: Paket-Tasten ohne Ash-Funktion umkehrbar raus (UNGEPRÜFT) =====================
# Drohne (IA_DeployDrone, X) und Emotes (IA_Emote, jede noch belegte Taste; U4b nahm schon O) haben in Ash keine Funktion.
# Muster U4b „qa_tasten“, aber eigene Datei, damit u4b_tasten_entfernt.json nicht überschrieben wird. Zurück: „tasten_zurueck“.
AKTIONEN_RAUS = {"IA_DeployDrone", "IA_Emote"}
TASTEN_DATEI_A3 = "G:/Game/Tools/ash_tables/u4a_tasten_entfernt.json"

if A3 in ("tasten_raus", "tasten_zurueck"):
    import json as _json
    ar_ = unreal.AssetRegistryHelpers.get_asset_registry()
    imc_pfad = [str(a.package_name) for a in ar_.get_assets_by_path("/Game/Ash", recursive=True)
                if str(a.asset_class_path.asset_name) == "InputMappingContext" and str(a.asset_name) == "IMC_Default"][0]
    imc = unreal.load_asset(imc_pfad)
    km = imc.get_editor_property("default_key_mappings")
    liste = list(km.get_editor_property("mappings"))
    if A3 == "tasten_raus":
        raus = [m for m in liste if m.get_editor_property("action") and m.get_editor_property("action").get_name() in AKTIONEN_RAUS]
        if raus and not os.path.exists(TASTEN_DATEI_A3):   # nie eine vorhandene Sicherung überschreiben
            _json.dump([{"key": str(m.get_editor_property("key").get_editor_property("key_name")), "action": m.get_editor_property("action").get_path_name(),
                         "text": m.export_text()} for m in raus], open(TASTEN_DATEI_A3, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        km.set_editor_property("mappings", [m for m in liste if m not in raus])
        print(TAG, "Tasten entfernt", [(str(m.get_editor_property("key").get_editor_property("key_name")), m.get_editor_property("action").get_name()) for m in raus])
    else:
        for e in _json.load(open(TASTEN_DATEI_A3, encoding="utf-8")):
            m = unreal.EnhancedActionKeyMapping()
            assert m.import_text(e["text"])
            liste.append(m)
        km.set_editor_property("mappings", liste)
        print(TAG, "Tasten zurück")
    imc.set_editor_property("default_key_mappings", km)
    unreal.EditorAssetLibrary.save_loaded_asset(imc, False)
    print(TAG, "gespeichert", imc_pfad)


# ===================== Aufgabe 10l: Codeschloss umkehrbar raus (UNGEPRÜFT) =====================
# S7even 09.11.: Codeschloss raus, auch an Kisten und Türen. Ohne Rezept und ohne Fundstelle gibt es keinen Codeschloss-Gegenstand,
# also kann niemand eins an Kiste oder Tür setzen. Darum: Rezeptzeilen raus (DT_Crafting_Player/Workbench), in der offenen Karte
# Spawner mit „Codelock“ und das Zier-Modell SM_Codelock entfernen, Codeschlösser aus Behältern nehmen. Alles in
# u4a_codeschloss_entfernt.json; „codeschloss_zurueck“ setzt es wieder ein. Kartenteil je Karte einzeln: Karte öffnen, Abschnitt laufen.
# BP_Codelock_C-Actors werden nur gemeldet: dieselbe Klasse dient auch dem einfachen Türschloss (u3b_bauteile.csv), das bleibt.
CODE_ID = "Codelock"
CODE_DATEI = "G:/Game/Tools/ash_tables/u4a_codeschloss_entfernt.json"
CODE_TABELLEN = ("DT_Crafting_Player", "DT_Crafting_Workbench")

if A3 in ("codeschloss_raus", "codeschloss_zurueck"):
    import csv as _csv, io as _io, json as _json
    if unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor():
        raise RuntimeError(TAG + " Play läuft")
    LIB = unreal.DataTableFunctionLibrary
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    karte = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0]
    sich = _json.load(open(CODE_DATEI, encoding="utf-8")) if os.path.exists(CODE_DATEI) else {"tabellen": {}, "karten": {}}
    ar_ = unreal.AssetRegistryHelpers.get_asset_registry()
    tab_pfade = {str(a.asset_name): str(a.package_name) for a in ar_.get_assets_by_path("/Game/Ash", recursive=True)
                 if str(a.asset_name) in CODE_TABELLEN and str(a.asset_class_path.asset_name) == "DataTable"}
    ID_RE = re.compile(r'ID(?:_\d+_[0-9A-F]+)?="' + CODE_ID + '"')

    def code_im(text):
        return bool(ID_RE.search(text))

    if A3 == "codeschloss_raus":
        for name, pfad in tab_pfade.items():   # Rezepte
            dt = unreal.load_asset(pfad)
            zeilen = list(_csv.reader(_io.StringIO(LIB.export_data_table_to_csv_string(dt))))
            kopf, rest = zeilen[0], zeilen[1:]
            sp = kopf.index("Crafted Item ID")
            raus = [z for z in rest if z[sp] == CODE_ID]
            if not raus:
                continue
            sich["tabellen"].setdefault(name, {"kopf": kopf, "zeilen": []})["zeilen"] += raus   # Vorhandenes bleibt in der Sicherung
            out = _io.StringIO()
            _csv.writer(out, lineterminator="\n").writerows([kopf] + [z for z in rest if z[sp] != CODE_ID])
            assert LIB.fill_data_table_from_csv_string(dt, out.getvalue()), name
            unreal.EditorAssetLibrary.save_loaded_asset(dt, False)
            print(TAG, "Rezepte raus", name, [z[0] for z in raus])
        k = sich["karten"].setdefault(karte, {"actors": [], "behaelter": []})
        for a in eas.get_all_level_actors():   # Karte
            kl = a.get_class().get_name()
            e = None
            if kl == "BP_ItemSpawner_C" and code_im(a.get_editor_property("Override Item").export_text()):
                e = {"art": "spawner", "override": a.get_editor_property("Override Item").export_text()}
            elif kl == "StaticMeshActor" and a.static_mesh_component.static_mesh and a.static_mesh_component.static_mesh.get_name() == "SM_Codelock":
                e = {"art": "modell", "mesh": a.static_mesh_component.static_mesh.get_path_name()}
            elif kl == "BP_Codelock_C":
                print(TAG, "MELDUNG BP_Codelock auf der Karte, von Hand prüfen (Codeschloss oder Türschloss):", a.get_actor_label())
            for c in a.get_components_by_class(unreal.ActorComponent):   # Behälter-Inhalt
                if "InventoryComponent" not in c.get_class().get_name():
                    continue
                try:
                    items = list(c.get_editor_property("Items"))
                except Exception:
                    continue
                weg = [(i, x.export_text()) for i, x in enumerate(items) if code_im(x.export_text())]
                if weg:
                    k["behaelter"].append({"actor": a.get_actor_label(), "komponente": c.get_name(), "eintraege": weg})
                    c.set_editor_property("Items", [x for i, x in enumerate(items) if i not in {j for j, _ in weg}])
                    print(TAG, "aus Behälter", a.get_actor_label(), len(weg))
            if e:
                t = a.get_actor_transform()
                r = t.rotation.rotator()
                e.update({"klasse": a.get_class().get_path_name(), "label": a.get_actor_label(), "ordner": str(a.get_folder_path()),
                          "ort": [t.translation.x, t.translation.y, t.translation.z], "dreh": [r.roll, r.pitch, r.yaw],
                          "groesse": [t.scale3d.x, t.scale3d.y, t.scale3d.z]})
                k["actors"].append(e)
                eas.destroy_actor(a)
                print(TAG, "Actor raus", e["art"], e["label"])
        _json.dump(sich, open(CODE_DATEI, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        unreal.EditorLevelLibrary.save_current_level()
        print(TAG, "Codeschloss raus, Sicherung", CODE_DATEI)
    else:
        for name, s in sich["tabellen"].items():   # Rezepte zurück
            dt = unreal.load_asset(tab_pfade[name])
            zeilen = list(_csv.reader(_io.StringIO(LIB.export_data_table_to_csv_string(dt))))
            da = {z[0] for z in zeilen[1:]}
            out = _io.StringIO()
            _csv.writer(out, lineterminator="\n").writerows(zeilen + [z for z in s["zeilen"] if z[0] not in da])
            assert LIB.fill_data_table_from_csv_string(dt, out.getvalue()), name
            unreal.EditorAssetLibrary.save_loaded_asset(dt, False)
            print(TAG, "Rezepte zurück", name)
        sich["tabellen"] = {}
        k = sich["karten"].pop(karte, {"actors": [], "behaelter": []})
        for e in k["actors"]:   # Actors dieser Karte neu setzen
            a = eas.spawn_actor_from_class(unreal.load_class(None, e["klasse"]), unreal.Vector(*e["ort"]), unreal.Rotator(*e["dreh"]))
            a.set_actor_scale3d(unreal.Vector(*e["groesse"]))
            a.set_actor_label(e["label"])
            a.set_folder_path(e["ordner"])
            if e["art"] == "modell":
                a.static_mesh_component.set_static_mesh(unreal.load_asset(e["mesh"]))
            else:
                v = a.get_editor_property("Override Item")
                assert v.import_text(e["override"]), e["label"]
                a.set_editor_property("Override Item", v)
            print(TAG, "Actor zurück", e["label"])
        alle = {a.get_actor_label(): a for a in eas.get_all_level_actors()}
        for b in k["behaelter"]:   # Behälter-Inhalt zurück an alte Stelle
            c = next(c for c in alle[b["actor"]].get_components_by_class(unreal.ActorComponent) if c.get_name() == b["komponente"])
            items = list(c.get_editor_property("Items"))
            assert items, "leerer Behälter: Struktur-Vorlage fehlt, von Hand einsetzen"
            for i, text in b["eintraege"]:
                x = type(items[0])()
                assert x.import_text(text)
                items.insert(min(i, len(items)), x)
            c.set_editor_property("Items", items)
            print(TAG, "Behälter zurück", b["actor"])
        _json.dump(sich, open(CODE_DATEI, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        unreal.EditorLevelLibrary.save_current_level()
        print(TAG, "Codeschloss zurück für", karte)


# ===================== Nacharbeit Aufgabe 1 (Leitung 09.11.): Ausrüstungs-Kasten mit ausblenden, Rucksack höher =====================
# AshLayout blendete nur W_ArmorPanel aus; der neue Kasten AshFigBox (mit Rahmen) blieb bei Kiste, Werkbank und Feuer stehen.
# Jetzt schaltet AshLayout den Kasten. Rucksack im Inventar-Zustand bis 0,70 (vorher 0,589, zwei Reihen sichtbar), In der Nähe darunter.
if A3 == "fig_sicht":
    bp = P_INV
    b = unreal.load_asset(bp)
    g = BT.get_graph(b, "AshLayout")
    # ToggleWidgetAsVariable legt hier keinen Getter an (geprüft 09.11.) -> Kasten über W_ArmorPanel.GetParent schalten
    _d = BT.read_graph_dsl(g)
    if "(Widget|GetParent (Variables|W_Inventory|GetW_ArmorPanel))" not in _d and "GetChildAt (Variables|W_Inventory|GetAshCanvas)" not in _d:   # fig_name ersetzt GetParent
        k = lambda pid: re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(pid))
        infos = BT.get_node_infos(BT.find_nodes(g, ""))
        vis_ws = {k(p.pin_id): p for n in infos if str(n.type_id).endswith("|AshVis") for p in n.input_pins if str(p.name) == "W"}
        alt = [n for n in infos if str(n.type_id).endswith("GetW_ArmorPanel")
               and any(k(c) in vis_ws for p in n.output_pins for c in p.connected_pins)]
        assert len(alt) == 1, len(alt)
        ziel = vis_ws[[k(c) for p in alt[0].output_pins for c in p.connected_pins if k(c) in vis_ws][0]]
        BT.break_pins(alt[0].output_pins[0].pin_id, ziel.pin_id)
        gp = [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, "GetParent")]
        par = BT.get_node_infos([BT.create_node(g, [i for i in gp if i.endswith("Widget|GetParent")][0], unreal.IntPoint(200, 0))])[0]
        BT.connect_pins(alt[0].output_pins[0].pin_id, next(p for p in par.input_pins if str(p.name) == "self").pin_id)
        BT.connect_pins(next(p for p in par.output_pins if str(p.name) == "ReturnValue").pin_id, ziel.pin_id)
        print(TAG, "AshLayout schaltet AshFigBox (über GetParent)")
    n_anker = 0
    for n in BT.get_node_infos(BT.find_nodes(g, "")):
        for p in n.input_pins:
            if "Y=0.589400" in str(p.value):
                BT.set_pin_value(p.pin_id, str(p.value).replace("Y=0.589400", "Y=0.700000"))
                n_anker += 1
    print(TAG, "Rucksack-Anker", n_anker)
    s = w_(bp, "AshNearbyBox").get_editor_property("slot")
    ld = s.get_editor_property("layout_data")
    an = ld.get_editor_property("anchors")
    an.set_editor_property("minimum", unreal.Vector2D(0.05, 0.725))
    ld.set_editor_property("anchors", an)
    s.set_editor_property("layout_data", ld)
    meine.append(bp)
    kompilieren(bp)
    speichern()


# ===================== Nacharbeit Aufgabe 1b (Leitung 09.11.): Ausrüstungs-Kasten über seinen Platz in AshCanvas =====================
# W_ArmorPanel liegt im Rahmen-Platz (NamedSlot): GetParent erreicht AshFigBox nicht, und ToggleWidgetAsVariable legt in
# W_Inventory keinen Getter an (geprüft 09.11.). AshLayout schaltet darum GetChildAt(AshCanvas, Index von AshFigBox).
# ponytail: fester Index; nach jedem Umbau der AshCanvas-Kinder diesen Abschnitt erneut laufen lassen (prüft und setzt den Index neu).
if A3 == "fig_name":
    bp = P_INV
    b = unreal.load_asset(bp)
    idx = [c.get_name() for c in w_(bp, "AshCanvas").get_all_children()].index("AshFigBox")   # echte Reihenfolge im Panel
    g = BT.get_graph(b, "AshLayout")
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    par = [n for n in infos if str(n.type_id).endswith("Widget|GetParent")]
    gca = [n for n in infos if str(n.type_id).endswith("Panel|GetChildAt")]
    if par:
        assert len(par) == 1, len(par)
        ziel = [c for p in par[0].output_pins for c in p.connected_pins][0]
        quelle = [c for p in par[0].input_pins if str(p.name) == "self" for c in p.connected_pins]
        for n in infos:   # GetW_ArmorPanel-Getter vor GetParent mit entfernen
            if quelle and any(re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(p.pin_id)) == re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(quelle[0])) for p in n.output_pins):
                BT.delete_node(n.node)
        BT.delete_node(par[0].node)
        cv = BT.get_node_infos([BT.create_node(g, "Variables|W_Inventory|GetAshCanvas", unreal.IntPoint(0, 0))])[0]
        ga = BT.get_node_infos([BT.create_node(g, [str(getattr(x, "type_id", x)) for x in BT.find_node_types(g, "GetChildAt") if str(getattr(x, "type_id", x)).endswith("Panel|GetChildAt")][0], unreal.IntPoint(200, 0))])[0]
        BT.connect_pins(cv.output_pins[0].pin_id, next(p for p in ga.input_pins if str(p.name) == "self").pin_id)
        BT.connect_pins(next(p for p in ga.output_pins if str(p.name) == "ReturnValue").pin_id, ziel)
        gca = [ga]
    assert len(gca) == 1, len(gca)
    BT.set_pin_value(next(p for p in gca[0].input_pins if str(p.name) == "Index").pin_id, str(idx))
    BT.compile_blueprint(b, True)
    print(TAG, "AshFigBox Index", idx, [z.strip() for z in BT.read_graph_dsl(g).splitlines() if "GetChildAt" in z])
    meine.append(bp)
    kompilieren(bp)
    speichern()


# ===================== Aufgabe 2: Wechselnde Titel im Rahmen und Öffnen 0,6 s (Leitung 09.11.) =====================
# Rahmen: TitelSetzen(Neu) setzt Titel nur bei Änderung. SelbstOeffnen (je Instanz): Takt-Lücke > 0,25 s (unsichtbar, dann wieder
# sichtbar) startet Oeffnen. Inventar/Herstellen kopieren je Takt den Text der ausgeblendeten Kopfzeile in den Rahmen (Kiste, Werkbank,
# Warteschlange). Doppelte Überschriften weg: AshChestTitle (großer Kistenkopf) und W_Refinery.TextBlock_8 („Feuer“).
P_FRAME_ = "/Game/Ash/UI/Menus/WBP_AshWindowFrame"
TITEL_SETZEN = """(fn TitelSetzen (Neu)
  (if (not (Utilities|String|EqualExactly(String) (Utilities|String|ToString(Text) Neu) (Utilities|String|ToString(Text) (Variables|Default|GetTitel))))
    (Variables|Default|SetTitel Neu)
    (Widget|SetText(Text) (Variables|WBP_AshWindowFrame|GetTitelText) Neu)))"""
FRAME_EG2 = """(event UserInterface|EventPreConstruct (IsDesignTime)
  (Widget|SetText(Text) (Variables|WBP_AshWindowFrame|GetTitelText) (Variables|Default|GetTitel))
  (Variables|Default|SetZeit -1.0))

(event UserInterface|EventTick (MyGeometry InDeltaTime)
  (bind jetzt (Utilities|Time|GetRealTimeSeconds))
  (if (and (Variables|Default|GetSelbstOeffnen) (> (- jetzt (Variables|Default|GetLetzterTakt)) 0.25))
    (CallFunction|Oeffnen))
  (Variables|Default|SetLetzterTakt jetzt)
  (if (>= (Variables|Default|GetZeit) 0.0)
    (Variables|Default|SetZeit (+ (Variables|Default|GetZeit) InDeltaTime))
    (bind z (Variables|Default|GetZeit))
    (bind k (CallFunction|Kurve :T z))
    (Widget|SetRenderOpacity self k)
    (Widget|Transform|SetRenderScale (Variables|WBP_AshWindowFrame|GetRahmen) (Math|Vector2D|MakeVector2D (+ 0.04 (* 0.96 k)) 1.0))
    (CallFunction|Kinder :Z z)
    (if (> z 1.2)
      (Variables|Default|SetZeit -1.0))))"""


def titel_kopie(n, kasten_getter, kopf_getter):
    return f"""  (bind {n} (Utilities|Casting|CastToWBP_AshWindowFrame :Object (Widget|Panel|GetContent {kasten_getter}))
    (:then
      (Class|WBPAshWindowFrame|TitelSetzen :self {n} :Neu (Widget|GetText(Text) {kopf_getter})))
    (:CastFailed))"""


if A3 == "titel_oeffnen":
    fb = unreal.load_asset(P_FRAME_)
    variable(P_FRAME_, "SelbstOeffnen", "bool", editierbar=True)
    variable(P_FRAME_, "LetzterTakt", "float")
    if "TitelSetzen" not in [x.get_name() for x in BT.list_graphs(fb)]:
        BT.add_function_graph(fb, "TitelSetzen")
        BT.add_function_param(BT.get_graph(fb, "TitelSetzen"), "Neu", "text", True)
    BT.compile_blueprint(fb, True)
    leeren(BT.get_graph(fb, "TitelSetzen"))
    schreiben(BT.get_graph(fb, "TitelSetzen"), TITEL_SETZEN)
    eg = BT.get_graph(fb, "EventGraph")
    leeren(eg)
    schreiben(eg, FRAME_EG2)
    meine.append(P_FRAME_)
    kompilieren(P_FRAME_)
    # Inventar: Kiste und Werkbank
    b = unreal.load_asset(P_INV)
    # eine Cast-Verzweigung beendet den Ablauf (DSL) -> Werkbank in eigener Funktion, aus beiden Zweigen gerufen
    code2 = "(fn AshTitel2K ()\n" + titel_kopie("fb", "(Variables|W_Inventory|GetAshBenchBox)", "(Variables|W_Inventory|GetAshBenchHead_T)") + ")"
    code = ("(fn AshTitelK ()\n" + titel_kopie("fk", "(Variables|W_Inventory|GetAshChestBox)", "(Variables|W_Inventory|GetAshChestHead_T)") + ")") \
        .replace("(Variables|W_Inventory|GetAshChestHead_T))))", "(Variables|W_Inventory|GetAshChestHead_T)))\n      (CallFunction|AshTitel2K))") \
        .replace("(:CastFailed))", "(:CastFailed\n      (CallFunction|AshTitel2K)))")
    assert code.count("AshTitel2K") == 2, code
    for gn in ("AshTitel2K", "AshTitelK"):
        if gn not in [x.get_name() for x in BT.list_graphs(b)]:
            BT.add_function_graph(b, gn)
    BT.compile_blueprint(b, True)
    for gn, c in (("AshTitel2K", code2), ("AshTitelK", code)):
        leeren(BT.get_graph(b, gn))
        BT.compile_blueprint(b, True)
        schreiben(BT.get_graph(b, gn), c)
    BT.compile_blueprint(b, True)
    print(TAG, "AshTick", ton_einhaengen(BT.get_graph(b, "AshTick"), eintrag("AshTick"), "AshTitelK"))
    # großer Kistenkopf aus: AshLayout zeigt ihn nicht mehr (Show fest auf false)
    g = BT.get_graph(b, "AshLayout")
    k = lambda pid: re.sub(r"\(0x[0-9A-Fa-f]+\)", "", str(pid))
    infos = BT.get_node_infos(BT.find_nodes(g, ""))
    von = {k(p.pin_id): n for n in infos for p in n.output_pins}
    for n in infos:
        if not str(n.type_id).endswith("|AshVis"):
            continue
        w = next(p for p in n.input_pins if str(p.name) == "W")
        if any(str(von[k(c)].type_id).endswith("GetAshChestTitle") for c in w.connected_pins if k(c) in von):
            s = next(p for p in n.input_pins if str(p.name) == "Show")
            for c in list(s.connected_pins):
                BT.break_pins(c, s.pin_id)
            BT.set_pin_value(s.pin_id, "false")
            print(TAG, "AshChestTitle aus")
    vis(w_(P_INV, "AshChestTitle"), "COLLAPSED")
    # Rahmen der U4a-Fenster öffnen sich selbst
    for bp, kasten, inhalt, rname, titel, kopf in KAESTEN:
        unreal.load_asset(bp)
        w_(bp, rname).set_editor_property("SelbstOeffnen", True)
    meine.append(P_INV)
    # Feuer: Überschrift „Feuer“ im Inhalt aus (steht im Rahmen)
    pr = f"{UI}/W_Refinery"
    unreal.load_asset(pr)
    vis(w_(pr, "TextBlock_8"), "COLLAPSED")
    meine.append(pr)
    # Herstellen: Warteschlange (Kasten ohne Getter -> Platz in AshCCanvas)
    cb = unreal.load_asset(P_CRAFT)
    idx = "-"   # Rahmen ist hier Variable (Getter da)
    code = """(fn AshTitelK ()
  (Class|WBPAshWindowFrame|TitelSetzen :self (Variables|W_Crafting|GetAshCQueueRahmen) :Neu (Widget|GetText(Text) (Variables|W_Crafting|GetAshCQueueHead_T))))"""
    if "AshTitelK" not in [x.get_name() for x in BT.list_graphs(cb)]:
        BT.add_function_graph(cb, "AshTitelK")
    BT.compile_blueprint(cb, True)
    leeren(BT.get_graph(cb, "AshTitelK"))
    schreiben(BT.get_graph(cb, "AshTitelK"), code)
    BT.compile_blueprint(cb, True)
    print(TAG, "AshRecipeTick", ton_einhaengen(BT.get_graph(cb, "AshRecipeTick"), eintrag("AshRecipeTick"), "AshTitelK"), "Index", idx)
    meine.append(P_CRAFT)
    for p in (P_INV, P_CRAFT, pr):
        kompilieren(p)
    speichern()


# ===================== Aufgabe 5: Reiter im Fenster-Ring (Leitung 09.11.) =====================
# W_MenuSwitchButton wie die Reiter der Einstellungen (§3a „Reiter“): Cinzel SemiBold 16, Sperrung 120, Großbuchstaben, sonst #8D887E,
# Maus #D8CFBE, aktiv #F0CF7A; kein Größensprung mehr (vorher 20/12). Statt des Goldstrichs Image_84 eine Raute 8 × 8 px (45°) unter dem
# aktiven Reiter. Paket-Klänge (WAV_UI_Click_02 beim Überfahren und Wechsel, Click_01 beim Klick) durch Ash-Klänge ersetzt; der Wechsel
# klingt über AshTabStep/Klick; beim Wechsel kommt zusätzlich der leise Überfahren-Klang (ponytail: Wechsel-Zweig nicht getrennt).
P_TAB = f"{UI}/W_MenuSwitchButton"
TAB_AKTIV = """(fn AshActive (On)
  (bind t (Variables|W_MenuSwitchButton|GetTextBlock_26))
  (bind r (Variables|W_MenuSwitchButton|GetImage_84))
  (Appearance|SetFontSize t 16.0)
  (if On
    (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "(SpecifiedColor=(R=0.871367,G=0.623960,B=0.194618,A=1.000000),ColorUseRule=UseColor_Specified)")
    (Widget|SetRenderOpacity r 1.0)
    (else
      (if (Widget|IsHovered self)
        (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "(SpecifiedColor=(R=0.686685,G=0.623960,B=0.508881,A=1.000000),ColorUseRule=UseColor_Specified)")
        (else
          (Class|Text|SetColorandOpacity :self t :ColorAndOpacity "(SpecifiedColor=(R=0.266356,G=0.246201,B=0.208637,A=1.000000),ColorUseRule=UseColor_Specified)")))
      (Widget|SetRenderOpacity r 0.0))))"""

if A3 == "reiter":
    b = unreal.load_asset(P_TAB)
    stil(w_(P_TAB, "TextBlock_26"), font("F_AshCinzel", "SemiBold", 16, 120), lin("#8D887E"))
    r = w_(P_TAB, "Image_84")
    image(r, brush(size=(8, 8), draw="IMAGE", tint=HELL))
    r.set_editor_property("color_and_opacity", lin("#FFFFFF"))   # alte Strichfarbe (Messing) färbte die Raute orange
    sl = r.get_editor_property("slot")
    sl.set_editor_property("horizontal_alignment", unreal.HorizontalAlignment.H_ALIGN_CENTER)
    sl.set_editor_property("padding", unreal.Margin(0, 4, 0, 0))
    drehen(r, 45.0)
    leeren(BT.get_graph(b, "AshActive"))
    schreiben(BT.get_graph(b, "AshActive"), TAB_AKTIV)
    neu = {"/Game/Ash/Shared/BaseAssets/Audio/Sounds/UI/WAV_UI_Click_02.WAV_UI_Click_02": None,
           "/Game/Ash/Shared/BaseAssets/Audio/Sounds/Effects/WAV_UI_Click_01.WAV_UI_Click_01": TON["Tab"]}
    n = 0
    for gn in ("EventGraph", "OnMouseButtonDown"):
        for ni in BT.get_node_infos(BT.find_nodes(BT.get_graph(b, gn), "")):
            if not str(ni.type_id).endswith("Audio|PlaySound2D"):
                continue
            s = next(p for p in ni.input_pins if str(p.name) == "Sound")
            if str(s.value) in neu:
                ziel = neu[str(s.value)] or TON["Hover"]   # Click_02 (Überfahren und Wechsel) -> leiser Überfahren-Klang
                BT.set_pin_value(s.pin_id, ziel)
                for x in ni.input_pins:
                    if str(x.name) in ("VolumeMultiplier", "PitchMultiplier"):
                        BT.set_pin_value(x.pin_id, "1.0")
                n += 1
    print(TAG, "Klänge ersetzt", n)
    meine.append(P_TAB)
    kompilieren(P_TAB)
    speichern()


# ===================== Aufgabe 6: Inhalte und Kleinteile (Leitung 09.11.) =====================
# Werte-Kasten (Name Cinzel 24, Zeilen Source Sans 15, Zahlen Oswald 15), Kasten endet über der Tastenzeile (lag darüber),
# „Im Feuer“/„Fertig“ ohne Umbruch, Suchfelder wie Fächer, Brennstoff-Leiste wie Schieber-Spur. Kleinteile (Rezeptzeile, Gruppenkopf,
# Rechtsklick-Menü, Tastenhilfe, Warteschlange, Zutaten, In der Nähe, Ziehbild) über a3_widget, aber OHNE Textumschreibung: Texte
# kommen über die String-Tabelle (L2), unreal.Text würde den Übersetzungsschlüssel der Paket-Texte löschen.
KLEINTEILE = ["W_CraftingListing", "W_AshCraftHeader", "W_Inventory_ItemOptions", "W_Inventory_ItemOptions_ActionButton",
              "W_CraftingQueue", "W_CraftingRecipe", "W_NearbyLoot", "W_DragItem"]

if A3 == "inhalte":
    unreal.load_asset(P_INV)
    stil(w_(P_INV, "AshValName"), font("F_AshCinzel", "SemiBold", 24, 60), lin("#E6C784"), upper=False)
    for name, kl, par, _ in baum(P_INV):
        if kl != "TextBlock" or not (par.startswith("AshRow")):
            continue
        if name.startswith("AshNum"):
            stil(w_(P_INV, name), font("F_AshOswald", "Regular", 15), lin("#ECE4D2"), upper=False)
        elif name.endswith("_L"):
            stil(w_(P_INV, name), font("F_AshSourceSans", "Regular", 15), lin("#ECE4D2"), upper=False)
    s = w_(P_INV, "AshValuesBox").get_editor_property("slot")
    ld = s.get_editor_property("layout_data"); an = ld.get_editor_property("anchors")
    an.set_editor_property("maximum", unreal.Vector2D(0.95, 0.86))
    ld.set_editor_property("anchors", an); s.set_editor_property("layout_data", ld)
    for bp, n in ((P_INV, "AshSearch"), (P_CRAFT, "AshCSearch")):
        unreal.load_asset(bp)
        w = w_(bp, n)
        st = w.get_editor_property("widget_style")
        for f in ("background_image_normal", "background_image_hovered", "background_image_focused", "background_image_read_only"):
            st.set_editor_property(f, fach_brush())
        w.set_editor_property("widget_style", st)
    pr = f"{UI}/W_Refinery"
    unreal.load_asset(pr)
    for n in ("Text_Fuel_1", "Text_Fuel_4"):
        w_(pr, n).set_editor_property("auto_wrap_text", False)
    pf = w_(pr, "Progress_Fuel")
    st = pf.get_editor_property("widget_style")
    st.set_editor_property("background_image", brush(draw="ROUNDED_BOX", tint=lin("#000000", 0.45), outline=(1, lin("#C9963E", 0.45))))
    pf.set_editor_property("widget_style", st)
    meine += [P_INV, P_CRAFT, pr]
    _alt_quelle = quelle_en_baum
    quelle_en_baum = lambda n, p: 0   # Texte erst mit L2 (String-Tabelle)
    for n in KLEINTEILE:
        p = pfad(n)
        if not eal.does_asset_exist(p):
            print(TAG, "fehlt", p)
            continue
        unreal.load_asset(p)
        a3_widget(n, p)
        meine.append(p)
    quelle_en_baum = _alt_quelle
    ih = pfad("W_InputHelp")   # Tastenhilfe: kein Kasten je Hinweis, nur Schrift (Taste Oswald 13 hell, Text Source Sans 12 Nebentext)
    unreal.load_asset(ih)
    stil(w_(ih, "InputKey"), font("F_AshOswald", "Regular", 13), HELL, upper=False)
    stil(w_(ih, "TextInput"), font("F_AshSourceSans", "Regular", 12), NEBEN, upper=False)
    meine.append(ih)
    unreal.load_asset(pfad("W_AshCraftHeader"))
    stil(w_(pfad("W_AshCraftHeader"), "T"), font("F_AshOswald", "Regular", 13, 140), NEBEN)   # Gruppenkopf nach Plan
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()


# ===================== Sprache L2a: Designer-Texte ohne Schlüssel auf ST_AshUI (Leitung 09.11.) =====================
# Texte, die per Python (unreal.Text) oder als kulturfreie Texte im Baum stehen, haben keinen Schlüssel und fehlen im Gather.
# Der Lauf setzt sie auf text_from_string_table: zuerst Ersatzliste (Widget + heutiger Text), sonst „src:<Englisch>“ (deutscher Text
# über u4_texte.csv auf Englisch abgebildet). Texte mit Schlüssel (NSLOCTEXT, Paket) bleiben; die laufen über die PO.
# „sprache_baum_probe“ zählt nur, „sprache_baum“ schreibt und speichert.
TEXT_EIGENSCHAFTEN = ("text", "Label", "Titel", "Zusatz", "TasteZeichen", "hint_text", "Info")   # Info: Tastenleiste W_InputHelp (09.11.)


def de_nach_en():
    import csv as _c
    m = {}
    for z in _c.DictReader(open("G:/Game/Tools/ash_tables/u4_texte.csv", encoding="utf-8")):
        if z["de"].strip() and z["en"].strip():
            m.setdefault(z["de"].strip(), z["en"].strip())
    return m


def ersatz_je_widget():
    import csv as _c
    m = {}
    for z in _c.DictReader(open("G:/Game/Tools/ash_tables/ash_st_texte_ersatz.csv", encoding="utf-8")):
        m.setdefault((z["widget"], z["heute"].strip()), z["key"])
        m.setdefault(("*", z["heute"].strip()), z["key"])          # gleicher Text in einem anderen Widget
    return m


def _tabellen_maps():
    import csv as _c
    de, en = {}, {}
    for z in _c.DictReader(open(ST_CSV, encoding="utf-8")):
        if z["Key"].startswith("src:"):
            continue
        de.setdefault(z["de"].strip(), z["Key"])
        en.setdefault(z["SourceString"].strip(), z["Key"])
    return de, en


DE_KEY, EN_KEY = _tabellen_maps()   # deutscher bzw. englischer Text -> erster sprechender Schlüssel


def aus_tabelle(tx):
    for f in ("text_is_from_string_table", "is_text_from_string_table"):
        if hasattr(unreal.TextLibrary, f):
            return getattr(unreal.TextLibrary, f)(tx)
    return False


def schluessel_fuer(widget, roh, ersatz, d2e):
    t = roh.strip()
    if not t or ZAHL.fullmatch(t):
        return None
    for k in (ersatz.get((widget, t)), ersatz.get(("?", t)), ersatz.get(("*", t)), DE_KEY.get(t), EN_KEY.get(t)):
        if k and unreal.StringTableLibrary.is_registered_table_entry(ST_ID, k):
            return k
    en = d2e.get(t, t)
    k = "src:" + en
    return k if unreal.StringTableLibrary.is_registered_table_entry(ST_ID, k) else None


if A3 in ("sprache_baum_probe", "sprache_baum"):
    import collections as _col
    ersatz, d2e = ersatz_je_widget(), de_nach_en()
    zahl, fehlt = _col.Counter(), _col.defaultdict(list)
    wbps = [str(a.package_name) for a in ar.get_assets_by_path("/Game/Ash/UI", recursive=True) if str(a.asset_class_path.asset_name) == "WidgetBlueprint"]
    for p in wbps:
        n = p.rsplit("/", 1)[1]
        if n in ("W_Testing_ItemInfo",):
            continue
        unreal.load_asset(p)
        geaendert = False
        for name, kl, par, _ in baum(p):
            w = w_(p, name)
            for ei in TEXT_EIGENSCHAFTEN:
                try:
                    tx = w.get_editor_property(ei)
                except Exception:
                    continue
                if not isinstance(tx, unreal.Text):
                    continue
                roh = str(tx)
                if not roh.strip() or aus_tabelle(tx):
                    continue
                if not unreal.TextLibrary.text_is_culture_invariant(tx) and ei != "Info":   # Info-Schlüssel des Pakets fehlen im Gather (09.11.)
                    zahl["mit Schlüssel"] += 1
                    continue
                k = schluessel_fuer(n, roh, ersatz, d2e)
                if not k:
                    if roh.strip() and not ZAHL.fullmatch(roh.strip()):
                        fehlt[n].append(roh.strip()[:40])
                    continue
                zahl["umgestellt"] += 1
                if A3 == "sprache_baum":
                    w.set_editor_property(ei, unreal.TextLibrary.text_from_string_table(ST_ID, k))
                    geaendert = True
        if geaendert:
            meine.append(p)
    print(TAG, "Baum-Texte", dict(zahl), "ohne Eintrag", sum(len(v) for v in fehlt.values()))
    import json as _j, os as _o
    _o.makedirs("H:/ASH/Saved/qa/loc", exist_ok=True)
    _j.dump({n: sorted(set(v)) for n, v in fehlt.items()}, open("H:/ASH/Saved/qa/loc/baum_ohne_eintrag.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for n, v in sorted(fehlt.items()):
        print(TAG, "FEHLT", n, ascii(v[:14]))
    if A3 == "sprache_baum":
        for p in dict.fromkeys(meine):
            kompilieren(p)
        speichern()


if A3 == "rest_einzeln":   # ein Widget des Rest-Durchgangs, z. B. „rest_einzeln W_Dialogue“ (Name als 2. Argument über RE_NAME)
    n = RE_NAME
    p = pfad(n)
    unreal.load_asset(p)
    a3_widget(n, p)
    st = kompilieren(p)
    if "UP_TO_DATE" in st:
        meine.append(p)
        speichern()
    else:
        print(TAG, "NICHT gespeichert, Status", st)


# ===================== F23: Ash-Menüs „Settings“ statt Paket-„Configuration“ (Leitung 09.11.) =====================
UMLEITEN = {"Configuration": "me.settings"}   # englischer Text in Ash-Fenstern -> eigener Schlüssel

if A3 == "st_umleiten":
    n_um = 0
    for a in ar.get_assets_by_path("/Game/Ash/UI/Menus", recursive=True):
        if str(a.asset_class_path.asset_name) != "WidgetBlueprint":
            continue
        p = str(a.package_name)
        unreal.load_asset(p)
        for name, kl, par, _ in baum(p):
            w = w_(p, name)
            for ei in TEXT_EIGENSCHAFTEN:
                try:
                    tx = w.get_editor_property(ei)
                except Exception:
                    continue
                if isinstance(tx, unreal.Text) and str(tx).strip() in UMLEITEN:
                    w.set_editor_property(ei, st_text(UMLEITEN[str(tx).strip()]))
                    meine.append(p)
                    n_um += 1
    print(TAG, "umgeleitet", n_um)
    for p in dict.fromkeys(meine):
        kompilieren(p)
    speichern()
