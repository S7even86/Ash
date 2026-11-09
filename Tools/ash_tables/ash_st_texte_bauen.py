"""String-Tabelle ST_AshUI (Namespace „ST_AshUI“) für alle Ash-eigenen Texte, ohne Editor (Plan U4a in A3, L2 nach Probe L0).
L0 (Leitung 09.11.): Texte aus Python (unreal.Text) und DSL-Literalen haben keinen Schlüssel und fehlen im Gather. Sie kommen
Dateiname ash_st_texte*, nicht st_ash_ui*: Windows unterscheidet keine Großschreibung, Tools/ash_tables/ST_Ash_UI.csv gehört zum alten Ash.
Zeilen anderer Chats (Keys ohne Eintrag in ash_st_texte_ersatz.csv, z. B. frame.* der Leitung) bleiben unverändert erhalten.
in die Tabelle; Designer per TextLibrary.text_from_string_table, Graph per MakeTextfromStringTable(Advanced), Daten per LOCTABLE.

Schreibt nach Tools/ash_tables:
  ash_st_texte.csv          Key,SourceString,de        (Import in /Game/Ash/UI/Localization/ST_AshUI; SourceString = EN)
  ash_st_texte_formate.csv  Key,SourceString,de,argumente,widget,fundstellen   (FText-Format, Argumente {0} …)
  ash_st_texte_ersatz.csv   key,heute,widget,ort,fundstelle   (jede Stelle, die der Umstell-Lauf ersetzt)
Quellen: u4_texte.csv, u4_uebersetzung.csv, ash_ui_strings.csv, u4_graph_texte.csv, sinn_pruefung.csv, Tools/u4b_menue.py
(EINST, EINST_N, GRAFIK, STEUER_TASTEN, CCBY), DT_ItemData-Beschreibungen aus dem Gather (H:/ASH/Content/Localization/Game/de/Game.po,
nur gelesen; sonst Export H:/ASH/Saved/m0/ist). Schlüssel bleiben beim Neubau gleich (alte ash_st_texte.csv wird gelesen).
Aufruf: python -I Tools/ash_tables/ash_st_texte_bauen.py   (Selbstprüfung läuft immer mit)"""
import ast, csv, os, re

HIER = os.path.dirname(os.path.abspath(__file__))
U4B = os.path.join(os.path.dirname(HIER), "u4b_menue.py")
PO = "H:/ASH/Content/Localization/Game/de/Game.po"
EXPORT = "H:/ASH/Saved/m0/ist/DT_ItemData.csv"
ST_ID = "/Game/Ash/UI/Localization/ST_AshUI.ST_AshUI"

BEREICHE = [("WBP_AshMainMenu", "menu"), ("WBP_AshPauseMenu", "pause"), ("WBP_AshSetting", "settings"), ("WBP_AshCoop", "coop"),
            ("WBP_AshWorldRow", "coop"), ("WBP_AshFriendRow", "coop"), ("WBP_AshLager", "lobby"), ("WBP_AshSave", "save"),
            ("WBP_AshHelpWindow", "help"), ("WBP_AshKartenPin", "map"), ("WBP_AshBetrag", "shop"), ("WBP_AshFeuerFach", "fire"),
            ("WBP_Ash", "ui"), ("W_Shop", "shop"), ("W_Refinery", "fire"), ("W_Bigmap", "map"), ("W_Minimap", "map"),
            ("W_Crafting", "craft"), ("W_Inventory", "inv"), ("W_ItemSlot", "inv"), ("W_ArmorPanel", "inv"), ("W_NearbyLoot", "inv"),
            ("W_Quest", "quest"), ("W_Menu", "quest"), ("W_Ingame", "quest"), ("W_InGame", "quest"), ("W_Mission", "quest"),
            ("W_Skill", "skill"), ("W_Dialogue", "talk"), ("W_Subtitle", "talk"), ("W_Building", "build"), ("W_Radial", "build"),
            ("W_Lobby", "lobby"), ("W_Customization", "lobby"), ("W_Chat", "chat"), ("W_PauseMenu", "pause"), ("DefaultGame", "tip"),
            ("W_", "hud"), ("BPC_", "game"), ("BP_", "game"), ("ThirdPerson", "game")]

# DE -> EN für Texte, die nur in den Einstellungs-, Tasten- und Mitwirkenden-Listen stehen (fehlten in u4_texte)
ZUSATZ_EN = {
 "HUD-Dichte": "HUD density", "Lebensanzeige": "Health display", "Rauten bei Bedarf": "Diamonds when needed", "Immer": "Always",
 "Kompass": "Compass", "Zahlen an den Leisten": "Numbers on bars", "Schadenszahlen": "Damage numbers", "Textgröße": "Text size",
 "Klein": "Small", "Mittel": "Medium", "Groß": "Large", "Kamera": "Camera", "Sichtfeld Ich-Sicht": "First-person field of view",
 "Sichtfeld Dritte Person": "Third-person field of view", "Spiel": "Game", "Untertitel": "Subtitles",
 "Hinweise für Einsteiger": "Beginner hints", "Kurze Hinweise beim ersten Mal, z. B. an Stationen.": "Short hints the first time, e.g. at stations.",
 "Sprache": "Language", "Sprache der Oberfläche.": "Interface language.", "Deutsch": "Deutsch", "English": "English", "Bildschirm": "Display", "Fenstermodus": "Window mode",
 "Vollbild": "Fullscreen", "Fenster": "Window", "Randloses Fenster": "Borderless window", "Auflösung": "Resolution",
 "Bildpunkte des Spiels. Wirkt sofort.": "Game resolution in pixels. Takes effect immediately.", "VSync": "VSync",
 "Bildrate": "Frame rate", "Unbegrenzt": "Unlimited", "Lesbarkeit": "Readability", "Untertitelgröße": "Subtitle size",
 "Bewegung": "Motion", "Kameraschwanken": "Camera sway", "Reduziert": "Reduced", "Farbenblind-Modus": "Colour-blind mode",
 "Kamerawackeln": "Camera shake", "Ash": "Ash", "Engine": "Engine", "Schriften": "Fonts", "Weitere Inhalte": "More content",
 "Namensnennungen (CC BY 4.0)": "Attributions (CC BY 4.0)", "S7 Games": "S7 Games", "Unreal Engine 5.8, Epic Games": "Unreal Engine 5.8, Epic Games",
 "Cinzel": "Cinzel", "Oswald": "Oswald", "Source Sans 3": "Source Sans 3",
 "Natanael Gama, SIL Open Font License 1.1": "Natanael Gama, SIL Open Font License 1.1",
 "Natanael Gama · SIL Open Font License 1.1": "Natanael Gama · SIL Open Font License 1.1",
 "Vernon Adams u. a., SIL Open Font License 1.1": "Vernon Adams et al., SIL Open Font License 1.1",
 "Vernon Adams u. a. · SIL Open Font License 1.1": "Vernon Adams et al. · SIL Open Font License 1.1",
 "Paul D. Hunt, Adobe, SIL Open Font License 1.1": "Paul D. Hunt, Adobe, SIL Open Font License 1.1",
 "Paul D. Hunt, Adobe · SIL Open Font License 1.1": "Paul D. Hunt, Adobe · SIL Open Font License 1.1",
 "Beleuchtung": "Lighting", "Globale Beleuchtung (Lumen)": "Global illumination (Lumen)", "Lautstärke": "Volume", "Gesamt": "Master",
 "Musik": "Music", "Welt": "World", "Effekte": "Effects", "Stimmen": "Voices", "Gesprochene Texte.": "Spoken lines.",
 "Nahbereichs-Chat": "Proximity chat", "Maus": "Mouse", "Mausempfindlichkeit": "Mouse sensitivity",
 "Empfindlichkeit beim Zielen": "Aim sensitivity", "Tasten": "Keys", "Oberfläche": "Interface", "Minikarte": "Minimap",
 "Kleine Karte am Bildschirmrand.": "Small map at the edge of the screen.", "Chat": "Chat", "Bildrate anzeigen": "Show frame rate",
 "Qualität": "Quality", "Niedrig": "Low", "Hoch": "High", "Episch": "Epic", "Sichtweite": "View distance", "Nachbearbeitung": "Post-processing",
 "Schatten": "Shadows", "Texturen": "Textures", "Vegetation": "Vegetation", "Schattierung": "Shading", "Anzeige im Spiel": "HUD",
 "Wirkt sofort.": "Takes effect immediately.", "Laufen": "Move", "Springen": "Jump", "Sprinten": "Sprint", "Ducken": "Crouch",
 "Benutzen": "Use", "Rucksack": "Backpack", "Karte": "Map", "Tagebuch": "Journal", "Fertigkeiten": "Skills", "Pause": "Pause",
 "Leertaste": "Space", "Strg oder C": "Ctrl or C", "W A S D": "W A S D", "Shift": "Shift", "An": "On", "Aus": "Off",
 "Voll": "Full", "Schlank": "Slim", "5 min": "5 min", "10 min": "10 min", "20 min": "20 min",
}
# Designer-Texte (Baum), die im Editor ohne Eintrag gefunden wurden (Leitung 09.11., H:/ASH/Saved/qa/loc/baum_ohne_eintrag.json).
# (EN, DE) je Widget; Tasten, Symbole, Platzhalter, Markennamen und Ortsnamen brauchen keine Zeile. „heute“ ist DE, außer in BAUM_EN.
BAUM_EN = {"W_Inventory", "W_ArmorPanel", "W_Crafting", "W_AshCraftHeader", "W_PlayerStats"}
BAUM = {
 "WBP_AshPauseMenu": [("Cancel", "Abbrechen"), ("Invite friends", "Freunde einladen"), ("Yes", "Ja"), ("Leave", "Verlassen")],
 "WBP_AshHelpWindow": [("Crafting", "Herstellen"), ("Combat", "Kampf"), ("Co-op", "Koop"), ("Repairing", "Reparieren"), ("Close", "Schliessen")],
 "W_LobbyInfo": [("Waiting", "Wartet")],
 "WBP_AshLager": [("Set out", "Aufbrechen"), ("Ready", "Bereit"), ("Remove", "Entfernen"), ("Invite friends", "Freunde einladen"),
                  ("Camp before setting out", "Lager vor dem Aufbruch"), ("Remove player", "Spieler entfernen")],
 "WBP_AshCoop": [("Refresh", "Aktualisieren"), ("Code", "Code"), ("Invitations for you", "Einladungen an dich"), ("Friends", "Freunde"),
                 ("Invite friends", "Freunde einladen"), ("Join with invite code", "Mit Einladungscode beitreten"), ("Open worlds", "Offene Welten"),
                 ("Password (empty = none)", "Passwort (leer = ohne)"), ("Start", "Start")],
 "WBP_AshMainMenu": [("Cancel", "Abbrechen"), ("Yes", "Ja"), ("Join co-op", "Koop beitreten"), ("Continue", "Weiterspielen")],
 "WBP_AshSaveWindow": [("Cancel", "Abbrechen"), ("Saved", "Gespeichert"), ("Group", "Gruppe"), ("Playtime", "Spielzeit"), ("Version", "Version")],
 "WBP_AshSaveRow": [("Autosave", "Autospeichern")],
 "WBP_AshSettings": [("HUD", "Anzeige"), ("Accessibility", "Barrierefreiheit"), ("Graphics", "Grafik"), ("Defaults", "Standardwerte"),
                     ("Controls", "Steuerung"), ("Audio", "Ton")],
 "W_Inventory": [("Cold protection", "Kälteschutz"), ("Damage reduction", "Rüstung"), ("Destroy?", "Zerstören?"), ("Drop", "Fallenlassen"),
                 ("Drop all", "Alles fallenlassen"), ("Hunger", "Hunger"), ("Life", "Leben"), ("No", "Nein"), ("Player", "Spieler"),
                 ("Poison", "Gift"), ("Repair", "Reparieren"), ("Repair all", "Alles reparieren"), ("Sort", "Sortieren"),
                 ("Stack same", "Gleiche stapeln"), ("Stamina", "Ausdauer"), ("Store all", "Alles einlagern"), ("Take all", "Alles nehmen"),
                 ("Temperature", "Temperatur"), ("Thirst", "Durst"), ("Yes", "Ja")],
 "W_InventoryHUD": [("Group", "Gruppe"), ("Crafting", "Herstellen"), ("Inventory", "Inventar")],
 "W_Bigmap": [("Double-click", "Doppelklick"), ("My markers", "Eigene Marker"), ("Grave", "Grab"), ("Pan map", "Karte verschieben"),
              ("Legend", "Legende"), ("Place marker", "Marker setzen"), ("Teammates", "Mitspieler"), ("Places", "Orte"),
              ("Quest objective", "Questziel"), ("Wheel", "Rad"), ("Drag", "Ziehen"), ("Set waypoint", "Ziel setzen"), ("Zoom", "Zoomen")],
 "W_PlayerStats": [("Pinned", "Angeheftet")],
 "W_Shop": [("Cancel", "Abbrechen"), ("Your coins after:", "Deine Münzen danach:"), ("Add to basket", "In den Korb"), ("Buy", "Kaufen"),
            ("Basket", "Korb"), ("Clear", "Leeren"), ("Total:", "Summe:"), ("Sell", "Verkaufen"), ("How many?", "Wie viele?")],
 "W_ArmorPanel": [("Feet", "Füße"), ("Hands", "Hände"), ("Head", "Kopf"), ("Legs", "Beine"), ("Neck", "Hals"), ("Ring", "Ring"), ("Shield", "Schild")],
 "W_Crafting": [("All", "Alle"), ("Amount", "Menge"), ("Clear", "Leeren"), ("Click an order to cancel it", "Klick auf einen Auftrag bricht ihn ab"),
                ("Craft", "Herstellen"), ("Ingredients", "Zutaten"), ("Pin", "Anheften"), ("Time 0:00", "Zeit 0:00")],
 "W_AshCraftHeader": [("Tools", "Werkzeug")],
 "W_Refinery": [("Fuel", "Brennstoff"), ("Done", "Fertig"), ("In the fire", "Im Feuer"), ("Cook", "Kochen")],
 "WBP_AshWorldRow": [("full", "voll")],
}
# Format-Texte (FText-Format) für die Stellen „ToText(String) mit festem Text“ in u4_graph_texte.csv
FORMATE = [  # Key, EN, DE, Argumente, Widget, Zeilen in u4b_menue.py
 ("pause.group_count", "Group · {0} of 4", "Gruppe · {0} von 4", "{0} Spielerzahl", "WBP_AshPauseMenu", [1703, 3876]),
 ("pause.saved_at", "saved · {0}", "gespeichert · {0}", "{0} Uhrzeit (AsTime)", "WBP_AshPauseMenu", [1746, 3908]),
 ("pause.row_host", "Host · {0}", "Host · {0}", "{0} Zustand des Mitspielers", "WBP_AshPauseMenu", [3847]),
 ("lobby.code", "Code {0}", "Code {0}", "{0} Einladungscode", "WBP_AshLager", [4553]),
 ("lobby.departing", "Departing in {0}", "Aufbruch in {0}", "{0} Countdown", "WBP_AshLager", [4572]),
 ("lobby.kick_ask", "Remove “{0}” from the camp?", "„{0}“ aus dem Lager entfernen?", "{0} Spielername", "WBP_AshLager", [5457]),
 ("help.page", "Page {0} of {1}", "Seite {0} von {1}", "{0} Seite, {1} Seitenzahl", "WBP_AshHelpWindow", [2028]),
 ("settings.default", "Default: {0}", "Standard: {0}", "{0} Standardwert (Text der Wahl)", "WBP_AshSettings", [2526]),
 ("coop.world_info", "Players {0} / {1} · Ping {2} ms", "Spieler {0} / {1} · Ping {2} ms", "{0} Spieler, {1} Höchstzahl, {2} Ping",
  "WBP_AshWorldRow", [2824]),
 ("coop.your_code", "Your code: {0}", "Dein Code: {0}", "{0} Einladungscode", "WBP_AshCoop", [4866]),
 ("fire.fuel_left", "Fuel · burns for {0}:{1}", "Brennstoff · brennt noch {0}:{1}", "{0} Minuten, {1} Sekunden zweistellig",
  "W_Refinery", [7394]),
 ("shop.total", "Total: {0} coins", "Summe: {0} Münzen", "{0} Betrag mit Vorzeichen", "W_Shop", [6147, 6717]),
 ("shop.coins_after", "Your coins after: {0}", "Deine Münzen danach: {0}", "{0} Münzen nach dem Handel", "W_Shop", [6148, 6718]),
 ("shop.trader_place", "{0} · buys and sells", "{0} · kauft und verkauft", "{0} Ort des Händlers", "W_Shop", [6197]),
 ("shop.weight", "Weight {0} / {1} kg", "Gewicht {0} / {1} kg", "{0} Last, {1} Traglast", "W_Shop", [6486, 6720, 7187]),
 ("shop.amount_each", "{0} · each {1}", "{0} · je {1}", "{0} Anzahl, {1} Stückzahl je Posten", "W_Shop_Item", [7819]),
]


def slug(t, n=5):
    w = re.findall(r"[a-z0-9]+", t.lower().replace("'", "").replace("’", ""))
    return "_".join(w[:n]) or "x"


def bereich(quelle):
    for q in quelle.split():
        for vor, b in BEREICHE:
            if q.startswith(vor):
                return b
    return "ui"


def lesen(p, **kw):
    return list(csv.DictReader(open(p, encoding=kw.get("enc", "utf-8"), newline="")))


def einst_listen():
    """EINST, EINST_N und Hilfslisten aus u4b_menue.py (nur reine Zuweisungen ausführen)."""
    src = open(U4B, encoding="utf-8").read()
    ns, namen = {}, {"FOLGT", "SOFORT", "FOV", "PROZENT", "QUALI", "EMPF", "GRAFIK", "STEUER_TASTEN", "CCBY", "EINST", "EINST_N"}
    for n in ast.parse(src).body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and getattr(n.targets[0], "id", "") in namen:
            exec(compile(ast.Module([n], []), U4B, "exec"), ns)
            ns.setdefault("_zeile", {})[n.targets[0].id] = n.lineno
    return ns


def po_beschreibungen():
    """DT_ItemData-Beschreibungen je ID aus dem Gather (aktuell), sonst aus dem Export."""
    out = {}
    if os.path.exists(PO):
        for b in open(PO, encoding="utf-8-sig").read().split("\n\n"):
            m = re.search(r"SourceLocation:\s*\S*/DT_ItemData\.DT_ItemData\.([^.]+)\.Description", b)
            s = re.search(r'^msgid "((?:[^"\\]|\\.)*)"', b, re.M)
            if m and s:
                out[m.group(1)] = re.sub(r'\\(.)', lambda x: {"n": "\n", "r": "\r"}.get(x.group(1), x.group(1)), s.group(1))
    elif os.path.exists(EXPORT):
        csv.field_size_limit(10 ** 8)
        for z in lesen(EXPORT, enc="utf-8-sig"):
            m = re.match(r'NSLOCTEXT\(".*?", ".*?", "(.*)"\)$', z["Description"], re.S)
            if m:
                out[z["---"]] = m.group(1).replace("\\'", "'")
    return out


_ZEILEN = []
WIDGET_RE = re.compile(r"\b((?:WBP|W)_[A-Za-z0-9_]+?)(?:\||\.|'|\"|\b)")


def skript_stellen(text):
    """[(Widget, Zeile)] aller Zeilen in u4b_menue.py mit dem Text als Literal; Widget aus der Zeile oder davor."""
    if not _ZEILEN:
        src = open(U4B, encoding="utf-8").read()
        listen = {}   # Datenlisten: Zeilenbereich -> Widget, das sie anzeigt
        ziel = {"TX": "WBP_AshMainMenu", "EINST": "WBP_AshSettings", "EINST_N": "WBP_AshSettings", "GRAFIK": "WBP_AshSettings",
                "STEUER_TASTEN": "WBP_AshSettings", "CCBY": "WBP_AshSettings", "UEBER_TEXT": "WBP_AshSettings", "FOLGT": "WBP_AshSettings"}
        for n in ast.parse(src).body:
            if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in ziel:
                for nr in range(n.lineno, n.end_lineno + 1):
                    listen[nr] = ziel[n.targets[0].id]
        kuerzel, letztes, seit = {}, "", 0
        for nr, z in enumerate(src.split("\n"), 1):
            m = re.match(r'\s*(V[A-Z0-9]*) = "Variables\|(\w+)\|Get"', z)
            if m:
                kuerzel[m.group(1)] = m.group(2)
            ws = [w for w in WIDGET_RE.findall(z) if not w.endswith("_C") and not re.fullmatch(r"W_[A-Z0-9_]+", w)]
            ws += [kuerzel[k] for k in re.findall(r"\{(V[A-Z0-9]*)\}", z) if k in kuerzel]
            if ws:
                letztes, seit = ws[0], nr
            _ZEILEN.append((nr, z, listen.get(nr) or (letztes if nr - seit <= 25 else "")))   # ponytail: Rückschau 25 Zeilen, sonst „?“
    return [(w or "?", nr) for nr, z, w in _ZEILEN if f'"{text}"' in z or f"'{text}'" in z][:6]


def po_msgids():
    if not os.path.exists(PO):
        return set()
    return {m for m in re.findall(r'^msgid "((?:[^"\\]|\\.)*)"', open(PO, encoding="utf-8-sig").read(), re.M) if m}


def main():
    texte = lesen(f"{HIER}/u4_texte.csv")
    ueb = lesen(f"{HIER}/u4_uebersetzung.csv")
    de_en = {}
    for z in texte + ueb + lesen(f"{HIER}/ash_ui_strings.csv"):
        if z["de"] and z["en"] and z.get("bereich", "") in ("", None):
            de_en.setdefault(z["de"].strip(), z["en"].strip())
    de_en.update(ZUSATZ_EN)
    item_de = {z["en"]: z["de"] for z in texte if z["quelle"] == "DT_ItemData" and z["de"]}   # u4_texte: Namen auch aus ash_ui_strings
    item_de.update({z["en"]: z["de"] for z in ueb if z["bereich"] == "DT_ItemData"})
    ash_key = {(z["en"].strip(), z["de"].strip()): z["Key"].replace("_", ".", 1).lower() for z in lesen(f"{HIER}/ash_ui_strings.csv")}
    vorher = lesen(f"{HIER}/ash_st_texte.csv") if os.path.exists(f"{HIER}/ash_st_texte.csv") else []
    ersatz_vorher = lesen(f"{HIER}/ash_st_texte_ersatz.csv") if os.path.exists(f"{HIER}/ash_st_texte_ersatz.csv") else []
    meine = {z["key"] for z in ersatz_vorher}
    fremd = [z for z in vorher if z["Key"] not in meine]   # Zeilen anderer Chats (frame.* der Leitung …): bleiben, wie sie sind
    alt = {(z["SourceString"], z["de"]): z["Key"] for z in vorher if z["Key"] in meine and not z["Key"].startswith("src:")}
    alt_item = {z["Key"]: z for z in vorher if z["Key"] in meine}
    fremd_keys = {z["Key"] for z in fremd}

    tab, nach_paar, ersatz, fehlt = {}, {}, [], []

    def schluessel(ber, en, de):
        if (en, de) in nach_paar:
            return nach_paar[(en, de)]
        k = alt.get((en, de)) or ash_key.get((en, de)) or f"{ber}.{slug(en)}"
        if k in fremd_keys or k in tab and (tab[k]["SourceString"], tab[k]["de"]) != (en, de):
            i = 2
            while f"{k}_{i}" in tab or f"{k}_{i}" in fremd_keys:
                i += 1
            k = f"{k}_{i}"
        tab[k] = {"Key": k, "SourceString": en, "de": de}
        nach_paar[(en, de)] = k
        return k

    def mit_de(de, ber, widget, ort, fund):
        if not de or not re.search(r"[A-Za-zÄÖÜäöü]", de):
            return
        en = de_en.get(de.strip()) or (de.strip() if re.fullmatch(r"[A-Z]|Tab|Esc", de.strip()) else None)   # Tasten bleiben
        if en is None:
            fehlt.append(de)
            return
        k = schluessel(ber, en, de.strip())
        ersatz.append({"key": k, "heute": de, "widget": widget, "ort": ort, "fundstelle": fund})

    # 1. Einstellungen, Tasten, Mitwirkende (Daten-Arrays DLabel/DWerte/DText in WBP_AshSettings)
    ns = einst_listen()
    for t, a in ns.get("CCBY", []):   # Werktitel und Namen bleiben in beiden Sprachen
        de_en.setdefault(t, t)
        de_en.setdefault(f"{a} · CC BY 4.0", f"{a} · CC BY 4.0")
    for liste in ("EINST", "EINST_N"):
        for tab_nr, sch, label, werte, _, text in ns.get(liste, []):
            fund = f"u4b_menue.py {liste} (Zeile {ns['_zeile'][liste]})"
            if sch == "#":
                mit_de(label, "settings", "WBP_AshSettings", "Daten DLabel (Gruppenkopf)", fund)
                continue
            mit_de(label, "about" if tab_nr == 6 else ("keys" if tab_nr == 4 and sch == "@" else "settings"), "WBP_AshSettings", "Daten DLabel", fund)
            for w in werte.split("|") if werte else []:
                if re.search(r"[A-Za-zÄÖÜäöü]{2}", w) and not re.fullmatch(r"\d+ ?(min|%)?|\d+x\d+", w):
                    mit_de(w, "settings", "WBP_AshSettings", "Daten DWerte", fund)
            anhang = next((a for a in (ns["FOLGT"], ns["SOFORT"]) if text.endswith(a) and text not in de_en), "")
            for teil in [text[:-len(anhang)].strip() if anhang else text]:
                mit_de(teil, "about" if tab_nr == 6 else ("keys" if tab_nr == 4 and sch == "@" else "settings"), "WBP_AshSettings", "Daten DText", fund)
            if anhang:
                mit_de(anhang.strip(), "settings", "WBP_AshSettings", "Daten DText (Anhang)", fund)

    # 2. Graph-Stellen: ganze Texte aus u4_graph_texte.csv (Bruchstücke → Formate unten)
    format_zeilen = {z for f in FORMATE for z in f[5]}
    bruch = set()   # Bruchstücke der Append-Ketten (Leerzeichen am Rand, Anführungszeichen): gehen in die Formate
    for g in lesen(f"{HIER}/u4_graph_texte.csv"):
        for t in filter(None, g["text"].split(" | ")):
            if int(g["zeile"]) in format_zeilen and (t != t.strip() or t.strip() in ("„",) or t.startswith("“")):
                bruch.add(t.strip())
                continue
            mit_de(t.strip(), bereich(g["widget"]), g["widget"], f"Graph {g['funktion']}", f"{g['datei']}:{g['zeile']}")

    # 3. Übrige Texte aus u4_texte.csv, die nicht über die PO gehen
    gather = po_msgids()
    for z in texte:
        if "DT_ItemData" == z["quelle"] or "Graph-Bruchstück" in z["hinweis"] or z["de"] in bruch or z["en"] in bruch:
            continue
        quellen = z["quelle"].split()
        tipp = re.search(r"DefaultGame\.ini (AshTip\d+)", z["quelle"])
        eigen = tipp or any(q.startswith(("WBP_Ash", "u4b_menue.py")) for q in quellen)
        im_gather = z["en"] in gather or z["de"] in gather
        if not eigen and z["uebersetzbar"] == "ja" and im_gather:
            continue   # Paket-Text mit Schlüssel im Gather: läuft über die PO
        heute = z["de"] if z["heute"] == "de" else z["en"]
        if tipp:
            k = schluessel("tip", z["en"], z["de"])
            ersatz.append({"key": k, "heute": heute, "widget": "DefaultGame.ini", "ort": "Ladetipp NSLOCTEXT → LOCTABLE", "fundstelle": tipp.group(1)})
            continue
        stellen = skript_stellen(heute) if "u4b_menue.py" in quellen else []
        k = schluessel(bereich(" ".join(w for w, _ in stellen) or z["quelle"]), z["en"], z["de"])
        for q in quellen:
            if q == "u4b_menue.py":
                for w, nr in stellen or [("?", 0)]:
                    ersatz.append({"key": k, "heute": heute, "widget": w, "ort": "Skript-Text", "fundstelle": f"Tools/u4b_menue.py:{nr}" if nr else "Tools/u4b_menue.py"})
            elif q.startswith("WBP_Ash") or z["uebersetzbar"] != "ja" or not im_gather:
                ersatz.append({"key": k, "heute": heute, "widget": q, "ort": "Baum oder Standardwert", "fundstelle": ""})

    # 4. Gegenstände mit Sinn „ok“: Name und Beschreibung je ID
    beschr = po_beschreibungen()
    for z in lesen(f"{HIER}/sinn_pruefung.csv", enc="utf-8-sig"):
        if z["urteil"] != "ok":
            continue
        i = z["id"].lower()
        for art, en in (("name", z["name"].strip()), ("desc", beschr.get(z["id"], "").strip())):
            if not en:
                continue
            k = f"item.{i}.{art}"
            de = item_de.get(en) or (alt_item.get(k, {}).get("de") if alt_item.get(k, {}).get("SourceString") == en else "")
            if not de:
                fehlt.append(f"{k}: {en}")
                continue
            tab[k] = {"Key": k, "SourceString": en, "de": de}
            ersatz.append({"key": k, "heute": en, "widget": "DT_ItemData", "ort": f"Zeile {z['id']} Spalte {'Name' if art == 'name' else 'Description'}",
                           "fundstelle": f'LOCTABLE("{ST_ID}", "{k}")'})

    # 5. Laufzeit-Suche AshT(Name) (Leitung 09.11.): src:<Name> für ALLE Namen aus DT_ItemData, auch ohne Sinn „ok“,
    #    damit die Suche nie „MISSING“ liefert; DE = Übersetzung, sonst EN. Vorhandene src:-Zeilen (Leitung) bleiben.
    csv.field_size_limit(10 ** 8)
    schon = fremd_keys | set(tab)
    for z in lesen(EXPORT, enc="utf-8-sig"):
        m = re.match(r'NSLOCTEXT\(".*?", ".*?", "(.*)"\)$', z["Name"], re.S)
        en = (m.group(1).replace("\\'", "'") if m else z["Name"]).strip()
        k = "src:" + en
        if en and k not in schon:
            schon.add(k)
            tab[k] = {"Key": k, "SourceString": en, "de": item_de.get(en) or en}
            ersatz.append({"key": k, "heute": en, "widget": "DT_ItemData", "ort": f"Laufzeit-Suche AshT, Zeile {z['---']} Spalte Name",
                           "fundstelle": f'MakeTextfromStringTable("{ST_ID}", "{k}")'})

    # 6. Formate
    for k, en, de, arg, w, zeilen in FORMATE:
        tab[k] = {"Key": k, "SourceString": en, "de": de}
        for nr in zeilen:
            ersatz.append({"key": k, "heute": "Bruchstücke + ToText(String)", "widget": w, "ort": "Graph: Append-Kette → Format Text",
                           "fundstelle": f"Tools/u4b_menue.py:{nr}"})

    # 7. Designer-Texte (Baum) ohne Eintrag, aus dem Editor gelesen (Leitung 09.11.); nach den Formaten, damit kein Key überschrieben wird
    for w, paare in BAUM.items():
        for en, de in paare:
            k = schluessel(bereich(w), en, de)
            ersatz.append({"key": k, "heute": en if w in BAUM_EN else de, "widget": w, "ort": "Baum (Designer)",
                           "fundstelle": "H:/ASH/Saved/qa/loc/baum_ohne_eintrag.json"})

    # Eigene Keys des letzten Laufs, die nicht mehr entstehen (z. B. Text läuft jetzt über die PO), bleiben: sie können schon verdrahtet sein
    for k, z in alt_item.items():
        if k not in tab:
            tab[k] = {"Key": k, "SourceString": z["SourceString"], "de": z["de"]}
            ersatz += [e for e in ersatz_vorher if e["key"] == k]

    assert not fehlt, "ohne Übersetzung: " + " | ".join(sorted(set(fehlt))[:40])
    zeilen = sorted(tab.values(), key=lambda r: r["Key"])
    with open(f"{HIER}/ash_st_texte.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["Key", "SourceString", "de"], lineterminator="\n")
        w.writeheader()
        w.writerows([{k: z[k] for k in ("Key", "SourceString", "de")} for z in fremd] + zeilen)   # fremde Zeilen zuerst, unverändert
    fm = [{"Key": r["Key"], "SourceString": r["SourceString"], "de": r["de"],
           "argumente": next((f[3] for f in FORMATE if f[0] == r["Key"]), "wie im Text"),
           "widget": ", ".join(sorted({e["widget"] for e in ersatz if e["key"] == r["Key"]})),
           "fundstellen": "; ".join(e["fundstelle"] for e in ersatz if e["key"] == r["Key"] and e["fundstelle"])}
          for r in zeilen if re.search(r"\{[^}]*\}", r["SourceString"])]
    with open(f"{HIER}/ash_st_texte_formate.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(fm[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(fm)
    ersatz.sort(key=lambda e: (e["widget"], e["ort"], e["key"]))
    with open(f"{HIER}/ash_st_texte_ersatz.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key", "heute", "widget", "ort", "fundstelle"], lineterminator="\n")
        w.writeheader()
        w.writerows(ersatz)
    from collections import Counter
    print(f"ST_AshUI {len(zeilen)} eigene + {len(fremd)} fremde Keys ({dict(Counter('src' if k['Key'].startswith('src:') else k['Key'].split('.')[0] for k in zeilen))}); Formate {len(fm)}; "
          f"Ersatz-Stellen {len(ersatz)} in {len({e['widget'] for e in ersatz})} Widgets/Quellen; Gather-Quelle {'PO' if os.path.exists(PO) else 'Export'}")
    return zeilen + [{**z, "fremd": 1} for z in fremd]


def pruefen(zeilen):
    keys = [z["Key"] for z in zeilen]
    assert len(keys) == len(set(keys)), "doppelte Keys"
    sprechend = [k for k in keys if not k.startswith("src:")]   # src:<Englisch> = Quell-Schlüssel für die Laufzeit-Suche
    assert all(re.fullmatch(r"[a-z0-9_]+(\.[a-z0-9_]+)+", k) for k in sprechend), [k for k in sprechend if not re.fullmatch(r"[a-z0-9_]+(\.[a-z0-9_]+)+", k)][:5]
    assert all(z["Key"] == "src:" + z["SourceString"] for z in zeilen if z["Key"].startswith("src:")), "src:-Key ungleich Quelltext"
    assert all(z["SourceString"] and z["de"] for z in zeilen), "leere Felder"
    paare = {}
    for z in zeilen:   # gleiches EN mit anderem DE hat eigenen Key; gleiches Paar nur einmal (außer Gegenstände je ID und src:)
        if not z["Key"].startswith(("item.", "src:")) and not z.get("fremd"):
            assert (z["SourceString"], z["de"]) not in paare, z
            paare[(z["SourceString"], z["de"])] = z["Key"]
    for z in zeilen:   # Format-Argumente in EN und DE gleich
        assert sorted(re.findall(r"\{[^}]*\}", z["SourceString"])) == sorted(re.findall(r"\{[^}]*\}", z["de"])), z
    assert not re.search(r"[äöüÄÖÜß]", " ".join(z["SourceString"] for z in zeilen if z["Key"] != "settings.deutsch")), \
        [z for z in zeilen if re.search(r"[äöüÄÖÜß]", z["SourceString"])][:5]
    print("Selbstprüfung ok")


if __name__ == "__main__":
    pruefen(main())
