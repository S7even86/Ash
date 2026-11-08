# U4a-Fenster im Stil A3: Rahmen, Knöpfe, Tasten, Fächer und HUD wie die U4b-Fenster vom 08.11. (gleiche Bausteine, gleiche Werte).
# Plan: docs/superpowers/plans/2026-11-08-u4a-fenster-a3.md (Aufgaben 0, 1, 3, 4, 7). Die Graph-Teile (Titel wechseln, Öffnen,
# Reiter, Fach unter der Maus) baut der Bau-Chat nach dem Lesen, sie stehen nur im Plan.
# VORBEREITET OHNE EDITOR, UNGEPRÜFT: zuerst „lesen“, dann die Namen in KAESTEN gegen H:/ASH/Saved/u4a_a3 prüfen.
# Aufruf je Abschnitt (kein Play, Oberfläche Englisch, nur wenn kein anderer Chat im Editor baut):
#   ue_remote.py "G:/Game/Tools/u4a_a3.py <abschnitt>" --project Ash --timeout 300
# Abschnitte: lesen | rahmen | knoepfe | tasten | faecher | deutsch | hud
import os
import re
import sys

A3 = sys.argv[1] if len(sys.argv) > 1 else "lesen"
sys.argv = [sys.argv[0], "-"]   # u4b_menue.py nur als Helfer laden: kein Abschnitt heißt „-“, dort läuft nichts
exec(open("G:/Game/Tools/u4b_menue.py", encoding="utf-8").read())
TAG = "Ash a3:"
UI = "/Game/Ash/UI"
FRAME_C = f"{bp_pfad(P_FRAME)}_C"
P_INV, P_CRAFT, P_SLOT, P_STATS = f"{UI}/W_Inventory", f"{UI}/W_Crafting", f"{UI}/W_ItemSlot", f"{UI}/W_PlayerStats"
P_FEUERFACH = f"{MENUS}/WBP_AshFeuerFach"
NEBEN = lin("#B5AB97")


def pfad(n):
    return f"{MENUS}/{n}" if n.startswith("WBP_") else f"{UI}/{n}"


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


if A3 == "lesen":
    ziel = "H:/ASH/Saved/u4a_a3"
    os.makedirs(ziel, exist_ok=True)
    for n in ZIELE:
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
KAESTEN = [   # (Blueprint, Kasten, Inhalt oder None = einziges Kind, Rahmen, Titel, Titeltext der Kopfzeile)
    (P_INV, "AshBagBox", "AshBagBox_V", "AshBagRahmen", "Rucksack", "AshBagHead_T"),
    (P_INV, "AshNearbyBox", "AshNearbyBox_V", "AshNearbyRahmen", "In der Nähe", "AshNearbyHead_T"),
    (P_INV, "AshFigBox", "W_ArmorPanel", "AshFigRahmen", "Ausrüstung", None),
    (P_INV, "AshValuesBox", "AshValuesBox_V", "AshValuesRahmen", "Werte", None),
    (P_INV, "AshChestBox", "AshChestBox_V", "AshChestRahmen", "Lager", "AshChestHead_T"),        # Titel wechselt (Aufgabe 2)
    (P_INV, "AshBenchBox", "AshBenchV", "AshBenchRahmen", "Werkbank", "AshBenchHead_T"),        # Titel wechselt (Aufgabe 2)
    (P_INV, "AshRefineryBox", "W_Refinery", "AshRefineryRahmen", "Feuer", None),                # Titel aus W_Refinery.TextBlock_8
    (P_INV, "AshConfirmBox", "AshConfirmBox_V", "AshConfirmRahmen", "Zerstören", None),
    (P_CRAFT, "AshCListBox", None, "AshCListRahmen", "Rezepte", None),
    (P_CRAFT, "AshCRecipeBox", None, "AshCRecipeRahmen", "Rezept", None),
    (P_CRAFT, "AshCQueueBox", None, "AshCQueueRahmen", "Warteschlange", "AshCQueueHead_T"),     # Titel wechselt (Aufgabe 2)
]
NEBENTEXTE = [(P_INV, "Text_InventoryWeight"), (P_INV, "AshChestSlots"), (P_INV, "AshBenchWho"), (P_CRAFT, "AshCQueueHead_R")]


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
    w_(bp, rname).set_editor_property("Titel", unreal.Text(titel))
    k = w_(bp, kasten)
    k.set_editor_property("background", brush(draw="NO_DRAW_TYPE"))   # Grund und Linien malt der Rahmen
    k.set_editor_property("padding", unreal.Margin(0, 0, 0, 0))
    if kopf and w_(bp, kopf):
        vis(w_(bp, kopf), "COLLAPSED")                                   # Titel steht jetzt im Rahmen
    reg("ToggleWidgetAsVariable", widgetBlueprint=ref(bp_pfad(bp)), widget=ref(f"{bp_pfad(bp)}:WidgetTree.{rname}"), bIsVariable=True)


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
            if n in HAUPT:   # gesperrt („NOT ENOUGH ITEMS“) wie ein normaler Knopf, nicht gold
                st.set_editor_property("disabled", knopf_stil(False).get_editor_property("normal"))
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
                if k.endswith("_H"):
                    slot(w_(bp, k), pad=(11, 7, 11, 7), h="CENTER", v="CENTER")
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
    unreal.load_asset(P_FEUERFACH)
    w_(P_FEUERFACH, "Rahmen").set_editor_property("background", fach_brush())
    meine += [P_SLOT, P_FEUERFACH]
    for bp in (P_SLOT, P_FEUERFACH):
        kompilieren(bp)
    speichern()


# ===================== Aufgabe 6b: Fenstertexte deutsch (S7even 08.11. „Ja, deutsch“) =====================
# Quelle: Tools/ash_tables/ash_ui_strings.csv (Key, de, en). Baum-Texte werden über die Spalte en gefunden und ersetzt.
# Texte, die ein Graph setzt (Gewicht, Meldungen, „{0} läuft“ …), kommen im Graphen dran; dafür listet „deutsch“
# englische Zeichenketten aus den gelesenen DSL-Dateien (H:/ASH/Saved/u4a_a3). Gegenstandsnamen bleiben englisch.
import csv
DE = {}
with open("G:/Game/Tools/ash_tables/ash_ui_strings.csv", encoding="utf-8") as f:
    for z in csv.DictReader(f):
        DE.setdefault(z["en"].strip().lower(), z["de"])
DE_EXTRA = {"drop all": "Alles fallenlassen", "sort": "Sortieren", "stack same": "Gleiche stapeln", "repair all": "Alles reparieren",
            "yes": "Ja", "no": "Nein", "life": "Leben", "stamina": "Ausdauer", "hunger": "Hunger", "temperature": "Temperatur",
            "poison": "Gift", "damage reduction": "Rüstung", "destroy?": "Zerstören?", "searching inventory": "Durchsuchen …",
            "click an order to cancel it": "Klick auf einen Auftrag bricht ihn ab", "nearby": "In der Nähe", "storage": "Lager",
            "workbench": "Werkbank"}   # nur, wo die Tabelle nichts hat; beim Lauf prüfen und in die Tabelle übernehmen
TASTEN = {"t", "g", "h", "f", "r", "e", "q", "enter", "esc", "shift g", "del", "tab", "10", "+", "−", "-", "0"}

if A3 == "deutsch":
    for n in ZIELE:
        p = pfad(n)
        if not eal.does_asset_exist(p):
            continue
        unreal.load_asset(p)
        neu = 0
        for name, kl, par, _ in baum(p):
            if kl != "TextBlock":
                continue
            w = w_(p, name)
            alt = str(w.get_editor_property("text")).strip()
            k = alt.lower()
            if not k or k in TASTEN or not re.search("[a-z]", k):
                continue
            de = DE_EXTRA.get(k) or DE.get(k)
            if de:
                w.set_editor_property("text", unreal.Text(de))
                neu += 1
                print(TAG, n, name, repr(alt), "->", repr(de))
            else:
                print(TAG, "OHNE ÜBERSETZUNG", n, name, repr(alt))
        if neu:
            meine.append(p)
            kompilieren(p)
    speichern()
    # englische Zeichenketten in Graphen (nur melden, der Bau-Chat ersetzt sie im Graphen)
    ziel = "H:/ASH/Saved/u4a_a3"
    for d in sorted(os.listdir(ziel)) if os.path.isdir(ziel) else []:
        if d.endswith(".dsl"):
            for s in set(re.findall(r'"([A-Za-z][A-Za-z ,.:!?\'/{}0-9-]{2,})"', open(f"{ziel}/{d}", encoding="utf-8").read())):
                if " " in s or s.lower() in DE or s.lower() in DE_EXTRA:
                    print(TAG, "GRAPH-TEXT", d, repr(s), "->", repr(DE_EXTRA.get(s.lower()) or DE.get(s.lower(), "?")))


# ===================== Aufgabe 7: HUD oben links (§1a, §3a) =====================
HUD_TEILE = {"AshSealGlow", "AshSeal", "AshLife", "AshLifeCap", "AshLifeNum", "AshStam", "AshStamCap", "AshDiamonds", "AshHotName",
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
