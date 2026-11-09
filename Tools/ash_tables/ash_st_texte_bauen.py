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
FORMATE = [  # Key, EN, DE, Argumente, Widget, Bruchstück der Append-Kette in u4_graph_texte.csv bzw. „fn:<Hilfsfunktion>“
 ("pause.group_count", "Group · {0} of 4", "Gruppe · {0} von 4", "{0} Spielerzahl", "WBP_AshPauseMenu", "Gruppe · "),
 ("pause.saved_at", "saved · {0}", "gespeichert · {0}", "{0} Uhrzeit (AsTime)", "WBP_AshPauseMenu", "gespeichert · "),
 ("pause.row_host", "Host · {0}", "Host · {0}", "{0} Zustand des Mitspielers", "WBP_AshPauseMenu", "Host · "),
 ("lobby.code", "Code {0}", "Code {0}", "{0} Einladungscode", "WBP_AshLager", "Code "),
 ("lobby.departing", "Departing in {0}", "Aufbruch in {0}", "{0} Countdown", "WBP_AshLager", "Aufbruch in "),
 ("lobby.kick_ask", "Remove “{0}” from the camp?", "„{0}“ aus dem Lager entfernen?", "{0} Spielername", "WBP_AshLager", "“ aus dem Lager entfernen?"),
 ("help.page", "Page {0} of {1}", "Seite {0} von {1}", "{0} Seite, {1} Seitenzahl", "WBP_AshHelpWindow", "Seite "),
 ("settings.default", "Default: {0}", "Standard: {0}", "{0} Standardwert (Text der Wahl)", "WBP_AshSettings", "Standard: "),
 ("coop.world_info", "Players {0} / {1} · Ping {2} ms", "Spieler {0} / {1} · Ping {2} ms", "{0} Spieler, {1} Höchstzahl, {2} Ping",
  "WBP_AshWorldRow", "Spieler "),
 ("coop.your_code", "Your code: {0}", "Dein Code: {0}", "{0} Einladungscode", "WBP_AshCoop", "Dein Code: "),
 ("fire.fuel_left", "Fuel · burns for {0}:{1}", "Brennstoff · brennt noch {0}:{1}", "{0} Minuten, {1} Sekunden zweistellig",
  "W_Refinery", "Brennstoff · brennt noch "),
 ("shop.total", "Total: {0} coins", "Summe: {0} Münzen", "{0} Betrag mit Vorzeichen", "W_Shop", "Summe: "),
 ("shop.coins_after", "Your coins after: {0}", "Deine Münzen danach: {0}", "{0} Münzen nach dem Handel", "W_Shop", "Deine Münzen danach: "),
 ("shop.trader_place", "{0} · buys and sells", "{0} · kauft und verkauft", "{0} Ort des Händlers", "W_Shop", " · kauft und verkauft"),
 ("shop.weight", "Weight {0} / {1} kg", "Gewicht {0} / {1} kg", "{0} Last, {1} Traglast", "W_Shop", "Gewicht "),
 ("shop.amount_each", "{0} · each {1}", "{0} · je {1}", "{0} Anzahl, {1} Stückzahl je Posten", "W_Shop_Item", " · je "),
 # L2b (Leitung 09.11.): Laufzeit-Texte der Spielstand-, Pausen-, Karten- und Händler-Helfer
 ("save.row", "{0} · {1}", "{0} · {1}", "{0} Weltname oder Tag/Uhrzeit, {1} Ort oder Tag/Uhrzeit (alle als Text)", "Spielstand-Helfer", "fn:StandZeile"),
 ("save.day", "Day {0}", "Tag {0}", "{0} Tag", "Spielstand-Helfer", "fn:TagUhr"),
 ("save.day_time", "Day {0} · {1}", "Tag {0} · {1}", "{0} Tag, {1} Uhrzeit (UhrText)", "Spielstand-Helfer", "fn:TagUhr"),
 ("save.day_time_comma", "Day {0}, {1}", "Tag {0}, {1}", "{0} Tag, {1} Uhrzeit (UhrText); Komma = true", "Spielstand-Helfer", "fn:TagUhr"),
 ("save.today", "today {0}", "heute {0}", "{0} Uhrzeit h:mm", "Spielstand-Helfer", "fn:Datum"),
 ("save.yesterday", "yesterday {0}", "gestern {0}", "{0} Uhrzeit h:mm", "Spielstand-Helfer", "fn:Datum"),
 ("save.date", "{0}.{1}.{2} {3}", "{0}.{1}.{2} {3}", "{0} Tag, {1} Monat, {2} Jahr, {3} Uhrzeit", "Spielstand-Helfer", "fn:Datum"),
 ("save.duration_hm", "{0} h {1} min", "{0} h {1} min", "{0} Stunden, {1} Minuten", "Spielstand-Helfer", "fn:Dauer"),
 ("save.duration_m", "{0} min", "{0} min", "{0} Minuten", "Spielstand-Helfer", "fn:Dauer"),
 ("pause.last_at", "last {0}", "zuletzt {0}", "{0} Datum ohne „heute“ (DatumP)", "WBP_AshPauseMenu", "fn:ZuletztP"),
 ("shop.item_each", "{0} (each {1})", "{0} (je {1})", "{0} Gegenstandsname (über src:), {1} Stückzahl", "W_Shop_Item", "fn:PostenAnzeigeK"),
 ("map.pin_kind_dist", "{0} · {1} m", "{0} · {1} m", "{0} Art des Markers (über src:), {1} Abstand", "W_Bigmap", "fn:SeiteK"),
 ("craft.works", "{0} is working here", "{0} arbeitet hier", "{0} Spielername (AshEigenerName)", "W_Inventory", "fn:AshBenchTick"),
 # L2b c (Leitung 09.11.): Werkbank/Herstellen
 ("craft.missing", "{0} missing {1}", "{0} fehlt {1}", "{0} Gegenstandsname (über src:), {1} fehlende Anzahl", "W_Crafting", "fn:AshCStatus"),
 ("craft.time_at", "Time {0}", "Zeit {0}", "{0} Minuten (danach :ss)", "W_Crafting", "fn:AshRecipeExtra"),
 ("craft.queue_at", "Queue · {0}", "Warteschlange · {0}", "{0} Station (über src:) oder „by hand“", "W_Crafting", "fn:AshRecipeTick"),
 ("craft.queue_running", "{0} running · Click an order to cancel it", "{0} laufen · Klick auf einen Auftrag bricht ihn ab",
  "{0} Zahl der Aufträge", "W_Crafting", "fn:AshCQTick"),
 ("shop.item_each_nl", "{0}\n(each {1})", "{0}\n(je {1})", "{0} Name ×Anzahl, {1} Stückzahl (zweite Zeile)", "W_Shop_Item", "fn:PostenAnzeigeK"),
 ("shop.item_times_each_nl", "{0} ×{1}\n(each {2})", "{0} ×{1}\n(je {2})", "{0} Name, {1} Anzahl, {2} Stückzahl", "W_Shop_Item", "fn:PostenAnzeigeK"),
 ("inv.slots_n", "{0} slots", "{0} Fächer", "{0} Zahl der Fächer der Kiste", "W_Inventory", "fn:AshChestInfo"),
 ("inv.slots_used", "{0} of {1} slots used", "{0} von {1} Fächern belegt", "{0} belegte, {1} alle Fächer", "W_Inventory", "fn:AshChestInfo"),
]
# Wörter der Werkbank, die Graphen als Zeichenkette setzen (Anzeige über MakeTextfromStringTable(ST, „src:“ + Wort)), EN -> DE
CRAFT_WORTE = [
 ("Tools", "Werkzeuge"), ("Weapons", "Waffen"), ("Clothing", "Kleidung"), ("Survival", "Überleben"), ("Material", "Material"),
 ("Building parts", "Bauteile"), ("Other", "Sonstiges"),
 ("Food", "Nahrung"), ("Tool", "Werkzeug"), ("Weapon", "Waffe"), ("Building part", "Bauteil"), ("Attachment", "Aufsatz"),
 ("Protection", "Schutz"), ("Durability", "Haltbarkeit"), ("Weight", "Gewicht"), ("Cold protection", "Kälteschutz"), ("Stack", "Stapel"),
 ("Value", "Wert"), ("Damage", "Schaden"), ("Health", "Leben"), ("Water", "Wasser"), ("All parts", "Alle Teile da"),
 ("by hand", "aus der Hand"), ("Click an order to cancel it", "Klick auf einen Auftrag bricht ihn ab"),
 ("Alchemy Station", "Alchemiestation"), ("Anvil", "Amboss"), ("Bee Skep", "Bienenkorb"), ("Building", "Bauen"),
 ("Charcoal Kiln", "Köhlermeiler"), ("Cooking Pot", "Kochtopf"), ("Furnace", "Ofen"), ("Mason's Bench", "Steinmetzbank"),
 ("Mortar", "Mörser"), ("Press Barrel", "Pressfass"), ("Tailor's Bench", "Schneiderbank"), ("Tanning Rack", "Gerbgestell"),
 ("Water Storage", "Wasserfass"), ("Well", "Brunnen"), ("Workbench", "Werkbank"),
 # Bereiche der Ash-Hilfe (WBP_AshHelpWindow B0–B8, l2b_hilfe)
 ("Movement", "Bewegung"), ("Traders", "Händler"),
 # Interaktions-Hinweise in der Welt (S_InteractionSystem_InteractionData.Interaction String, aus den Blueprints gelesen; l2b_d)
 ("Activate Camp", "Lager aktivieren"), ("Close Door", "Tür schließen"), ("Close Gate", "Tor schließen"), ("Drink Water", "Wasser trinken"),
 ("Interact window", "Fenster bedienen"), ("Interact Doors", "Tür bedienen"), ("Interact Garage Doors", "Tor bedienen"),
 ("Loot Dead Body", "Leiche durchsuchen"), ("Loot toolbox", "Werkzeugkiste durchsuchen"), ("Open Campfire", "Lagerfeuer öffnen"),
 ("Open Container", "Behälter öffnen"), ("Open Door", "Tür öffnen"), ("Open Furnace", "Ofen öffnen"), ("Open Gate", "Tor öffnen"),
 ("Open Shop", "Handeln"), ("Open Stash", "Versteck öffnen"), ("Open Storage", "Kiste öffnen"), ("Open storage", "Lager öffnen"),
 ("Open Stuck Hood", "Klemmende Klappe öffnen"), ("Open Trunk", "Truhe öffnen"), ("Open Turret Storage", "Geschützlager öffnen"),
 ("Pickup Arrow", "Pfeil aufheben"), ("Pickup Spear", "Speer aufheben"), ("Search Airdrop", "Abwurf durchsuchen"),
 ("Search trash bin", "Mülltonne durchsuchen"), ("Revive", "Aufhelfen"), ("Activate", "Aktivieren"), ("Deactivate", "Deaktivieren"),
 ("Interact", "Benutzen"),
]
# Korrekturen der Leitung (09.11.), damit der nächste Bau sie nicht überschreibt
DE_KORREKTUR = {"eq.feet": "FÜSSE", "src:Shield": "Schild", "key.drop": "Ablegen", "u4a.drop_all": "Alle ablegen",
                "grp.tools": "Werkzeuge", "src:Tools": "Werkzeuge"}   # Gruppenkopf „Tools“ ist Mehrzahl (src:Tools für W_Crafting)
# Feste Schlüssel für Rückgaben der Spielstand-Helfer (Art a), Key, EN, DE, Fundstelle
HELFER_KEYS = [
 ("save.place_aschtal", "Aschtal", "Aschtal", "fn OrtName: Ortsname, Englisch noch offen (S7even)"),
 ("save.place_unknown", "unknown place", "unbekannter Ort", "fn OrtName"),
 ("pause.on_the_way", "on the way", "unterwegs", "fn ZeileP (Pausemenü, Mitspieler außerhalb des Lagers)"),
]

# Rahmentitel der Aufgaben 10c/10d (u4a_a3_u10.py, rahmen_um liest frame.<titel klein>)
RAHMEN_KEYS = [
 ("frame.quest", "Quest", "Quest", "W_Menu"),
 ("frame.survivor", "Survivor", "Überleben", "W_SkillCategoryMenu"),
 ("frame.agility", "Agility", "Gewandtheit", "W_SkillCategoryMenu"),
 ("frame.power", "Power", "Kraft", "W_SkillCategoryMenu"),
]

# Ash-Menüs vor Paket-Schlüsseln (Leitung 09.11.: „Einstellungen“ wurde über chat.configuration zu „Configuration“).
# Widget -> Schlüssel aus ash_ui_strings.csv (Unterstrich → Punkt) bzw. vorhandene Ash-Schlüssel; stehen in der Ersatzliste ganz oben.
VORRANG = {
 "WBP_AshMainMenu": ["me.continue", "me.new", "me.load", "me.coop", "me.settings", "me.quit"],
 "WBP_AshPauseMenu": ["me.resume", "me.journal", "me.map", "win.skills", "me.settings", "me.save", "me.load", "frame.help", "me.mainmenu", "me.quit"],
 "WBP_AshCoop": ["host.players"],
}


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
    ns, namen = {}, {"FOLGT", "SOFORT", "FOV", "PROZENT", "QUALI", "EMPF", "GRAFIK", "STEUER_TASTEN", "CCBY", "EINST", "EINST_N",
                     "REITER", "HILFE_SEITEN", "KARTE_ARTEN"}
    for n in ast.parse(src).body:
        name = getattr(n.targets[0], "id", "") if isinstance(n, ast.Assign) and len(n.targets) == 1 else ""
        if name in namen and name not in ns:   # erste Zuweisung gilt (REITER gibt es zweimal: Einstellungen, später Ring-Fenster)
            exec(compile(ast.Module([n], []), U4B, "exec"), ns)
            ns.setdefault("_zeile", {})[name] = n.lineno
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


# L2b-Umsetzung je Graph-Stelle (Leitung 09.11.): a = MakeTextfromStringTable(Advanced) mit festem Key, b = Format Text (Key + Argumente),
# c = Daten englisch, Anzeige MakeTextfromStringTable(ST, Concat("src:", x)), – = bleibt (Zahl, Zeichen, Name, leer)
C_HINWEIS = 'MakeTextfromStringTable(ST_AshUI, Concat("src:", x)); Liste englisch laut ash_st_texte_daten.csv'
MANUELL = [  # „ToText(String) aus Variable“: (Widget, Funktion, Suchmuster in der Zeile, Art, Key, Argumente, Hinweis)
 ("WBP_AshBetrag", "SetzeK", "", "–", "", "", "Vorzeichen und Münzzahlen"),
 ("WBP_AshCoop", "ZeilenAnlegen", "Weltname", "–", "", "", "Eingabe des Spielers"),
 ("WBP_AshFeuerFach", "ZaehlenK", "", "–", "", "", "Anzahl"),
 ("WBP_AshHelpWindow", "Zeigen", "GetTitelliste", "c", "src:<Titel>", "", C_HINWEIS + " (Titelliste)"),
 ("WBP_AshHelpWindow", "Zeigen", "GetTextliste", "c", "src:<Text>", "", C_HINWEIS + " (Textliste)"),
 ("WBP_AshMainMenu", "Weiterspielen", "StandDaten", "b", "save.row", "{0} Weltname (Text; „New Save Game“ → save.test_world), {1} TagUhr mit Komma",
  "StandZeile gibt Text zurück (siehe Hilfsfunktionen); ToText entfällt"),
 ("WBP_AshPauseMenu", "Speichern", "ToText(String) zl", "b", "pause.last_at", "{0} DatumP ohne „heute“", "ZuletztP gibt Text zurück; String-Replace „heute “ entfällt"),
 ("WBP_AshSaveRow", "Setzen", "GetHerkunft", "c", "src:<Herkunft>", "", C_HINWEIS + " (gespeicherter Ort, siehe SpeicherOrtP)"),
 ("WBP_AshSaveRow", "Setzen", "NeuDaten", "b", "save.row", "{0} TagUhr ohne Komma oder „–“, {1} OrtName", "StandZeile gibt Text zurück"),
 ("WBP_AshSaveWindow", "Detail", "WKarte", "a", "save.place_aschtal | ui.proving_grounds | save.place_unknown", "", "OrtName gibt Text zurück"),
 ("WBP_AshSaveWindow", "Detail", "WGespeichert", "b", "save.row", "{0} Datum (save.today / save.yesterday / save.date), {1} HerkunftText (src:)", ""),
 ("WBP_AshSaveWindow", "Detail", "WSpielzeit", "b", "save.duration_hm | save.duration_m", "{0} Stunden, {1} Minuten", "Dauer gibt Text zurück; „–“ bleibt"),
 ("WBP_AshSaveWindow", "Detail", "WGruppe", "–", "", "", "Spielernamen"),
 ("WBP_AshSaveWindow", "Detail", "WFigur", "–", "", "", "Figurname"),
 ("WBP_AshSaveWindow", "Detail", "Daten d", "b", "save.row", "wie WBP_AshSaveRow", "StandZeile gibt Text zurück"),
 ("WBP_AshSettingRow", "Anzeigen", "WertText", "c", "src:<Wert>", "", C_HINWEIS + " (DWerte / NeuWerte)"),
 ("WBP_AshSettingRow", "Setzen", "Kopf", "c", "src:<Label>", "", C_HINWEIS + " (DLabel / NeuLabel)"),
 ("WBP_AshSettingRow", "Setzen", "Info", "c", "src:<Text>", "", C_HINWEIS + " (DText / NeuText)"),
 ("WBP_AshSettings", "ReiterZeigen", "GetReiterNamen", "c", "src:<Reiter>", "", C_HINWEIS + " (ReiterNamen)"),
 ("WBP_AshSettings", "Zeigen", "GetLabel", "c", "src:<Label>", "", C_HINWEIS + " (Label der Zeile)"),
 ("WBP_AshSettings", "Zeigen", "GetErklaerung", "c", "src:<Text>", "", C_HINWEIS + " (Erklärung der Zeile)"),
 ("W_Bigmap", "SeiteK", "GetGewName", "–", "", "", "Name des Markers (Ort oder Spieler)"),
 ("W_Bigmap", "SeiteK", "GewText", "c", "src:<Kurztext>", "", C_HINWEIS + " (ART_TEXTE)"),   # vor GewArt: die Zeile enthält GetGewArtNr
 ("W_Bigmap", "SeiteK", "GewArt", "b", "map.pin_kind_dist", "{0} ART_NAMEN englisch über src:, {1} Abstand gerundet", ""),
 ("W_Bigmap", "TickK", "", "–", "", "", "Maßstab in m"),
 ("W_ItemSlot", "", "", "–", "", "", "leer bzw. Hilfsausdruck im Skript"),
 ("W_Shop", "", "", "–", "", "", "Zahlen, Vorzeichen, leerer Grund"),
 ("W_Shop_Item", "PostenAnzeigeK", '" (je "', "b", "shop.item_each", "{0} Gegenstandsname über src:, {1} Stückzahl", ""),
 ("W_Shop_Item", "PostenAnzeigeK", "ItemName", "c", "src:<Name>", "", C_HINWEIS + " (Gegenstandsname, alle 538 Namen vorhanden)"),
 ("W_Shop_Item", "", "", "–", "", "", "Preis, Menge, leer"),
]
HELFER_UMSETZUNG = [  # Hilfsfunktionen, die heute Zeichenketten bauen: (Funktion, Suchmuster, Art, Key, Argumente, Hinweis)
 ("StandZeile", 'Append " · "', "b", "save.row", "{0}/{1} wie oben", "Rückgabe Text statt String; „Testwelt“ → save.test_world"),
 ("TagUhr", '"Tag "', "b", "save.day | save.day_time | save.day_time_comma", "{0} Tag, {1} UhrText", "Komma wählt den Key"),
 ("Datum / DatumP", '"heute " / "gestern "', "b", "save.today | save.yesterday | save.date", "{0} Uhrzeit bzw. {0}.{1}.{2} {3}", ""),
 ("Dauer", '" h " / " min"', "b", "save.duration_hm | save.duration_m", "{0} Stunden, {1} Minuten", "„–“ bleibt"),
 ("OrtName", 'return "Aschtal"', "a", "save.place_aschtal | ui.proving_grounds | save.place_unknown", "", "Englisch für Aschtal offen (S7even)"),
 ("HerkunftText", 'return "Autospeichern"', "c", "src:Autosave", "", "gespeicherter Ort über src:; alte Stände (Bett/Dorf/Autospeichern) haben eigene src:-Zeilen"),
 ("SpeicherOrtP", 'SetOrtText "Bett" / "Dorf"', "c", "src:Bed | src:Village", "", "künftig englisch speichern: Bed, Village"),
 ("ZuletztP", 'Append "zuletzt "', "b", "pause.last_at", "{0} DatumP-Text", ""),
 ("BetragK", '" Münzen"', "–", "", "", "nur noch mit Kurz = true aufrufen; die Münzen stehen im Format shop.total"),
]


def umsetzung(graph, ersatz, format_zeilen):
    """ash_st_texte_umsetzung.csv: je Graph-Stelle die Ziel-Umsetzung (a/b/c/–) mit Key und Argumenten."""
    zeilen_text = open(U4B, encoding="utf-8").read().split("\n")
    je_zeile = {}
    for e in ersatz:
        if e["fundstelle"].startswith("Tools/u4b_menue.py:"):
            je_zeile.setdefault(int(e["fundstelle"].split(":")[1]), {})[e["heute"].strip()] = e["key"]
    fmt_je_zeile = {z: k for k, zs in format_zeilen.items() for z in zs}
    fmt = {f[0]: f for f in FORMATE}
    out = []
    for g in graph:
        nr, z = int(g["zeile"]), zeilen_text[int(g["zeile"]) - 1]
        m = re.search(r"SetText\(Text(?:Box)?\) \((?:\{\w+\}|Variables\|\w+\|Get|Class\|\w+\|Get)(\w+)", z)
        ziel = f"SetText auf {m.group(1)}" if m else ("ZusatzSetzen" if "ZusatzSetzen" in z else "Ausdruck")
        r = {"widget": g["widget"], "funktion": g["funktion"], "zeile": nr}
        teile = [t for t in g["text"].split(" | ") if t]
        if g["art"] == "ToText(String) aus Name":
            r.update(knoten=f"{ziel} · ToText(String)", art="–", key="", argumente="", hinweis="Eigenname, bleibt")
        elif g["art"] == "ToText(String) aus Variable":
            treffer = [x for x in MANUELL if x[0] == g["widget"] and x[1] in ("", g["funktion"]) and x[2] in z]
            assert treffer, (g["widget"], g["funktion"], nr)
            _, _, muster, art, key, arg, hinw = treffer[0]
            r.update(knoten=f"{ziel} · ToText(String)" + (f" · {muster}" if muster else ""), art=art, key=key, argumente=arg, hinweis=hinw)
        else:
            arten, keys, args = [], [], []
            if nr in fmt_je_zeile:
                k = fmt_je_zeile[nr]
                arten.append("b"), keys.append(k), args.append(fmt[k][3])
            for t in teile:
                k = je_zeile.get(nr, {}).get(t.strip())
                if k and k not in keys:
                    arten.append("a"), keys.append(k)
            assert keys, (g["widget"], nr, teile)
            r.update(knoten=f"{ziel} · " + " / ".join(f'„{t}“' for t in teile), art="+".join(dict.fromkeys(arten)), key=" | ".join(keys),
                     argumente="; ".join(args), hinweis="Append-Kette → Format Text" if "b" in arten else "Text-Pin → MakeTextfromStringTable(Advanced)")
        out.append(r)
    for fn, muster, art, key, arg, hinw in HELFER_UMSETZUNG:
        out.append({"widget": "Spielstand-, Pause- und Händler-Helfer", "funktion": fn, "zeile": "", "knoten": muster, "art": art, "key": key,
                    "argumente": arg, "hinweis": hinw})
    with open(f"{HIER}/ash_st_texte_umsetzung.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["widget", "funktion", "knoten", "art", "key", "argumente", "zeile", "hinweis"], lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print(f"Umsetzung: {len(out)} Stellen {dict(Counter(r['art'] for r in out))}")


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
    graph = lesen(f"{HIER}/u4_graph_texte.csv")
    format_zeilen = {}   # Key -> Zeilen in u4b_menue.py, über das Bruchstück gefunden (Zeilennummern wandern mit dem Skript)
    for k, en, de, arg, w, frag in FORMATE:
        format_zeilen[k] = [int(g["zeile"]) for g in graph if g["widget"] == w and frag in g["text"].split(" | ")]
        assert format_zeilen[k] or frag.startswith("fn:"), f"Format {k}: Bruchstück „{frag}“ nicht in u4_graph_texte.csv"
    alle_format_zeilen = {z for v in format_zeilen.values() for z in v}
    bruch = set()   # Bruchstücke der Append-Ketten (Leerzeichen am Rand, Anführungszeichen): gehen in die Formate
    for g in graph:
        for t in filter(None, g["text"].split(" | ")):
            if int(g["zeile"]) in alle_format_zeilen and (t != t.strip() or t.strip() in ("„",) or t.startswith("“")):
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

    # 6. Formate und feste Schlüssel der Helfer
    for k, en, de, arg, w, frag in FORMATE:
        tab[k] = {"Key": k, "SourceString": en, "de": de}
        for nr in format_zeilen[k]:
            ersatz.append({"key": k, "heute": "Bruchstücke + ToText(String)", "widget": w, "ort": "Graph: Append-Kette → Format Text",
                           "fundstelle": f"Tools/u4b_menue.py:{nr}"})
        if frag.startswith("fn:"):
            ersatz.append({"key": k, "heute": "Bruchstücke + ToText(String)", "widget": w, "ort": f"Hilfsfunktion {frag[3:]} → Format Text",
                           "fundstelle": f"Tools/u4b_menue.py fn {frag[3:]}"})
    for k, en, de, fund in HELFER_KEYS:
        tab[k] = {"Key": k, "SourceString": en, "de": de}
        ersatz.append({"key": k, "heute": de, "widget": "Spielstand-Helfer", "ort": "Rückgabe der Hilfsfunktion", "fundstelle": fund})
    for k, en, de, w in RAHMEN_KEYS:
        assert k not in fremd_keys, k
        tab[k] = {"Key": k, "SourceString": en, "de": de}
        ersatz.append({"key": k, "heute": en, "widget": w, "ort": "Rahmentitel (u4a_a3_u10.py)", "fundstelle": "Tools/u4a_a3_u10.py"})

    # 7. Designer-Texte (Baum) ohne Eintrag, aus dem Editor gelesen (Leitung 09.11.); nach den Formaten, damit kein Key überschrieben wird
    for w, paare in BAUM.items():
        for en, de in paare:
            k = schluessel(bereich(w), en, de)
            ersatz.append({"key": k, "heute": en if w in BAUM_EN else de, "widget": w, "ort": "Baum (Designer)",
                           "fundstelle": "H:/ASH/Saved/qa/loc/baum_ohne_eintrag.json"})

    # 8. Vorrang: Ash-Menüs vor Paket-Schlüsseln (stehen in der Ersatzliste ganz oben)
    ash_rows = {z["Key"].replace("_", ".", 1).lower(): (z["en"].strip(), z["de"].strip()) for z in lesen(f"{HIER}/ash_ui_strings.csv")}
    ash_rows["frame.help"] = ("Help", "Hilfe")   # Pausemenü „Hilfe“; frame.help gehört der Leitung, hier nur gleicher Text
    vorrang = []
    for w, keys in VORRANG.items():
        for k in keys:
            en, de = ash_rows[k]
            if k == "frame.help":
                k = "me.help"
            assert k not in tab or (tab[k]["SourceString"], tab[k]["de"]) == (en, de), (k, tab.get(k), en, de)
            fz = next((z for z in fremd if z["Key"] == k), None)
            if fz:   # z. B. me.settings, von der Leitung schon angelegt: gleicher Text, Zeile bleibt fremd
                assert (fz["SourceString"], fz["de"]) == (en, de), (k, fz, en, de)
            else:
                tab[k] = {"Key": k, "SourceString": en, "de": de}
            nach_paar.setdefault((en, de), k)
            vorrang.append({"key": k, "heute": de, "widget": w, "ort": "Vorrang: Ash-Menü vor Paket-Schlüssel",
                            "fundstelle": "Tools/u4b_menue.py TX/PAUSE_EINTRAEGE/coop_spieler"})

    # 9. Daten-Arrays werden englisch, Anzeige über MakeTextfromStringTable(ST, Concat("src:", x)) (Art c, Leitung 09.11.):
    #    jedes Label, jeder Wert und jeder Text braucht eine Zeile src:<EN>; Zahlen bleiben, bekommen aber auch eine Zeile (nie MISSING)
    EN_DATEN = {"Ort": "Place", "Lager": "Camp", "Mitspieler": "Teammate", "Grab": "Grave", "Questziel": "Quest objective",
                "Eigener Marker": "My marker", "Bett": "Bed", "Dorf": "Village", "Autospeichern": "Autosave",
                "Über": "About", "Nur Freunde": "Friends only", "Tageslänge": "Day length",
                "Wie viele Spieler die Welt höchstens hat.": "The most players the world can have.",
                "An: nur Steam-Freunde sehen und betreten die Welt.": "On: only Steam friends can see and join the world.",
                "Wie lange ein Tag in der Welt dauert.": "How long a day lasts in the world.", "Tab": "Tab",
                "Anzeige im Spiel": "In-game display",   # nicht „HUD“: src:HUD ist schon der Reiter „Anzeige“
                "Das Ziel deiner aktuellen Aufgabe.": "The goal of your current task.",
                # Hilfeseiten (HILFE_SEITEN), Titel und Texte ohne Übersetzung in u4_texte
                "Ducken, Liegen, Ausweichen": "Crouch, prone, dodge", "Angreifen": "Attacking", "In den Fenstern": "In the windows",
                "Handeln": "Trading", "Zusammen spielen": "Playing together",
                "W A S D laufen, Maus umsehen.\nShift halten: sprinten.\nLeertaste: springen.":
                    "W A S D to move, mouse to look around.\nHold Shift: sprint.\nSpace: jump.",
                "Strg oder C: ducken.\nY: hinlegen.\nAlt: ausweichen (Rolle).\nV: Ansicht wechseln.":
                    "Ctrl or C: crouch.\nY: go prone.\nAlt: dodge (roll).\nV: switch view.",
                "Linke Maustaste: angreifen oder benutzen.\nRechte Maustaste: zielen.\nR: nachladen.":
                    "Left mouse button: attack or use.\nRight mouse button: aim.\nR: reload.",
                "1 bis 9: Platz der Schnellleiste nehmen.\nF: Licht.": "1 to 9: take a hotbar slot.\nF: light.",
                "Tab: Rucksack.\nM: Karte.\nP: Pause.\nE: mit Dingen und Stationen umgehen.":
                    "Tab: backpack.\nM: map.\nP: pause.\nE: interact with things and stations.",
                "Q und E: Reiter wechseln.\nEsc: schließen.\nEnter: bestätigen.": "Q and E: switch tabs.\nEsc: close.\nEnter: confirm.",
                "Q und E: Reiter wechseln.\nDoppelklick oder Enter: benutzen.\nRechtsklick: Menü am Gegenstand.\nShift+Klick: in das andere Fenster übertragen.":
                    "Q and E: switch tabs.\nDouble-click or Enter: use.\nRight-click: item menu.\nShift+click: move to the other window.",
                "Shift- oder Alt-Ziehen: Stapel teilen.\nG: ein Teil fallen lassen.\nEntf: zerstören (mit Rückfrage).\nF: sortieren.":
                    "Shift or Alt drag: split a stack.\nG: drop one item.\nDel: destroy (asks first).\nF: sort.",
                "T: alles nehmen.\nShift+G: alles einlagern.\nEsc: Kiste schließen.": "T: take all.\nShift+G: store all.\nEsc: close the chest.",
                "E an einer Station öffnet ihr Herstellen.\nRezept wählen, Enter: herstellen.\nF: Rezept anheften.\nAufträge laufen in der Reihe nacheinander.":
                    "E at a station opens its crafting.\nChoose a recipe, Enter: craft.\nF: pin the recipe.\nOrders run one after another in the queue.",
                "Bauen geht im Bereich einer eigenen Fahne.\nSchlafrolle und Lagerfeuer gehen überall.\nBauteile stellst du an der Werkbank her.":
                    "You can build within the area of your own flag.\nBedroll and campfire work anywhere.\nYou craft building parts at the workbench.",
                "Reparieren geht an Werkbank, Amboss und Schneiderbank.\nIm Rucksack das Teil wählen, dann Reparieren.":
                    "Repair at the workbench, anvil and tailor bench.\nChoose the item in the backpack, then Repair.",
                "E gedrückt halten spricht den Händler an.\nIm Händlerfenster kaufen und verkaufen.":
                    "Hold E to talk to the trader.\nBuy and sell in the trader window.",
                "In der Pause „Freunde einladen“ (Tab) öffnet die Steam-Einladung.\nNur der Gastgeber speichert und lädt.":
                    "In the pause menu, “Invite friends” (Tab) opens the Steam invite.\nOnly the host saves and loads."}
    daten = []

    def en_von(de):
        de = de.strip()
        if de in EN_DATEN:
            return EN_DATEN[de]
        if not re.search(r"[A-Za-zÄÖÜäöü]{2}", de) or re.fullmatch(r"\d+ ?(min|%)?|\d+x\d+", de):
            return de
        en = de_en.get(de)
        if en is None:
            fehlt.append(de)
        return en

    def datum(liste, nr, de, en=None):
        en = en if en is not None else en_von(de)
        if en:
            daten.append({"liste": liste, "nr": nr, "de": de.strip(), "en": en, "key": "src:" + en})

    for i, (tab_nr, sch, label, werte, std, text) in enumerate(ns["EINST_N"]):
        datum("EINST_N.DLabel", i, label)
        for w in werte.split("|") if werte else []:
            datum("EINST_N.DWerte", i, w)
        if text:
            anhang = next((a for a in (ns["FOLGT"], ns["SOFORT"]) if text.endswith(a) and text not in de_en), "")
            haupt = text[:-len(anhang)] if anhang else text
            teile = [en_von(t) for t in (haupt, anhang) if t.strip()]
            if all(teile):
                datum("EINST_N.DText", i, text, " ".join(teile))
    for m in re.finditer(r':NeuLabel "([^"]*)" :NeuWerte "([^"]*)" :NeuStd \d+ :NeuText "([^"]*)"', open(U4B, encoding="utf-8").read()):
        datum("Setzen-Aufruf NeuLabel", 0, m.group(1))
        for w in m.group(2).split("|"):
            datum("Setzen-Aufruf NeuWerte", 0, w)
        datum("Setzen-Aufruf NeuText", 0, m.group(3))
    for i, r in enumerate(ns["REITER"]):
        datum("WBP_AshSettings.ReiterNamen", i, r)
    for i, (_, titel, text) in enumerate(ns["HILFE_SEITEN"]):
        datum("WBP_AshHelpWindow.Titelliste", i, titel)
        datum("WBP_AshHelpWindow.Textliste", i, text)
    art_namen = re.search(r'^ART_NAMEN = .*?ParseIntoArray "([^"]*)"', open(U4B, encoding="utf-8").read(), re.M).group(1)
    for i, n in enumerate(art_namen.split("|")):
        datum("W_Bigmap ART_NAMEN", i, n)
    for i, k in enumerate(ns["KARTE_ARTEN"]):
        datum("W_Bigmap ART_TEXTE", i, k[3])
    for i, (en, de) in enumerate(CRAFT_WORTE):
        datum("W_Crafting Wörter", i, de, en)
    for i, h in enumerate(("Bett", "Dorf", "Autospeichern")):
        datum("SpeicherOrtP/HerkunftText (gespeicherter Ort)", i, h)
        datum("alte Spielstände (deutsch gespeichert)", i, h, h)
    konflikt = []
    vorher_src = {z["Key"]: z["de"] for z in fremd if z["Key"].startswith("src:")}
    for d in daten:
        k, de = d["key"], d["de"]
        alt_de = vorher_src.get(k) or (tab[k]["de"] if k in tab else None)
        if k in tab and tab[k]["de"] == tab[k]["SourceString"] != de:   # unübersetzter Gegenstandsname (DE = EN): das Wort gewinnt
            tab[k]["de"] = alt_de = de
        if alt_de is not None and alt_de != de:
            konflikt.append(f"{k}: {alt_de} / {de}")
            continue
        if k not in tab and k not in vorher_src:
            tab[k] = {"Key": k, "SourceString": d["en"], "de": de}
            ersatz.append({"key": k, "heute": de, "widget": d["liste"].split(".")[0].split(" ")[0], "ort": f"Daten {d['liste']} (src:-Suche)",
                           "fundstelle": f"Tools/u4b_menue.py {d['liste']}[{d['nr']}]"})

    # Eigene Keys des letzten Laufs, die nicht mehr entstehen (z. B. Text läuft jetzt über die PO), bleiben: sie können schon verdrahtet sein
    for k, z in alt_item.items():
        if k not in tab:
            tab[k] = {"Key": k, "SourceString": z["SourceString"], "de": z["de"]}
            ersatz += [e for e in ersatz_vorher if e["key"] == k]

    for k, de in DE_KORREKTUR.items():   # auch fremde Zeilen (src:-Zeilen, die ash_st_quelle_als_key.py stehen lässt)
        for z in [tab[k]] if k in tab else [z for z in fremd if z["Key"] == k]:
            z["de"] = de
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
    ersatz = vorrang + ersatz   # Vorrang zuerst: der Umstell-Lauf nimmt den ersten Treffer DE -> Key
    with open(f"{HIER}/ash_st_texte_daten.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["liste", "nr", "de", "en", "key"], lineterminator="\n")
        w.writeheader()
        w.writerows(daten)
    umsetzung(graph, ersatz, format_zeilen)
    with open(f"{HIER}/ash_st_texte_ersatz.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["key", "heute", "widget", "ort", "fundstelle"], lineterminator="\n")
        w.writeheader()
        w.writerows(ersatz)
    from collections import Counter
    print(f"ST_AshUI {len(zeilen)} eigene + {len(fremd)} fremde Keys ({dict(Counter('src' if k['Key'].startswith('src:') else k['Key'].split('.')[0] for k in zeilen))}); Formate {len(fm)}; "
          f"Ersatz-Stellen {len(ersatz)} in {len({e['widget'] for e in ersatz})} Widgets/Quellen; Gather-Quelle {'PO' if os.path.exists(PO) else 'Export'}")
    print(f"Daten englisch (Art c): {len(daten)} Einträge, {len({d['key'] for d in daten})} src:-Schlüssel; Konflikte {len(konflikt)}: {konflikt[:12]}")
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
