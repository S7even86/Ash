# Interface-Vorgabe Fenster und Menüs (Stand 07.10.2026, 11:30, nach zwei Prüfdurchgängen)

Teil 1: Inventar, Tagebuch, Karte, Werkbank (06.10.). Teil 2: Fertigkeiten, Dialog und Abstimmung, Handel, Bauen, Kiste und Beute, Tod, Zauberbuch (07.10.). Teil 3: Hauptmenü, Pause, Einstellungen, Koop beitreten, Slice-Ende (07.10.). Damit sind alle Bildschirme des Slices festgelegt; die HUD-Vorgabe liegt daneben in `2026-10-06-interface-vorgabe-hud.md`.

Ergebnis der Fenster-Runde vom 06.10.2026 (Seite „Ash Interface Fenster“, https://claude.ai/artifact/SJYvvvErxzafDwsczdh5jy;
Urteile in `docs/archiv/vor-umps/analysis/2026-10-06-brainstorm-interface.md` §10, Vorbilder in `docs/reference/hud-vorbilder.md`).
Gehört zur HUD-Vorgabe `docs/proposals/2026-10-06-interface-vorgabe-hud.md`; Optik (Schriften, Farben, Leisten) gilt
von dort und wird hier nur ergänzt.

**Entschieden (S7even, 06.10. 23:18 und 23:40):** Inventar = Vorschlag 17 (Synthese Witcher 3 + Palworld), Karte = 19
(Witcher 3 + ARK), Werkbank = 20 (Witcher 3 + Enshrouded + Conan), Tagebuch = 18 (Witcher 3 + Enshrouded) **ohne den
Kartenausschnitt**, sonst unverändert.

Maße in % der Bildschirmbreite (bei 1920 px: 1 % = 19,2 px). Schriftgrößen in em; 1 em = Grundschrift = 1 % der
Bildschirmbreite (19,2 px bei 1920, 25,6 px bei 2560); Sperrung in em bezieht sich auf die jeweilige Schriftgröße.
Startwerte für den Feinschliff im Spiel.

> **Fassung 2 (08.10.2026):** Nach Sichtung der gebauten Fenster hat S7even am 08.10. einen gemeinsamen Aufbau für alle Fenster festgelegt (Fenster-Ring in der Kopfzeile, Filterzeile + Suche, dunkle Kästen) und jedes Fenster neu abgenommen. Die verbindlichen Vorgaben je Fenster stehen in `docs/proposals/2026-10-08-interface-fassung2/` und gehen dieser Datei vor, wo sie abweichen.

## 1. Gemeinsame Regeln für alle Fenster

- **Rahmen:** Fenster füllen den Bildschirm, Rand 2,2 % oben/unten und 3 % seitlich. Dahinter die Spielwelt abgedunkelt
  (Helligkeit ~40 %) und unscharf, keine Vollfläche.
- **Kopfzeile = Fenster-Ring** (alle Vollbild-Fenster; Fassung 2, S7even 08.10. – ersetzt „kein Nachbar-Ring“ vom 07.10.):
  Reiter **Inventar · Herstellen · Berufe · Fertigkeiten · Tagebuch · Karte · Zauberbuch**, das aktive Fenster groß (Oswald,
  Gold, Goldlinie darunter), die anderen klein grau, links das Tastenkästchen Q, rechts E. Q/E wechseln zum Nachbarn (nur bei
  offenem Fenster, Zauberbuch ↔ Inventar läuft rund); Klick auf einen Reiter springt. Sonst nichts in der Kopfzeile (kein Gewicht,
  keine Münzen, kein Beruf, kein Schließkreuz). Tasten: Tab Inventar (I bleibt zusätzlich), K Fertigkeiten, J Tagebuch, M Karte,
  Esc schließt; Herstellen öffnet an der Station mit E. Berufe und Zauberbuch sind eigene Seiten im Rahmen (kein Unterreiter im
  Inventar mehr); an Stationen bleiben Q/E bei den Stations-Reitern (Herstellen ↔ Reparieren/Lager).
- **Reiter:** Reiter innerhalb eines Fensters wechseln mit E (vor) und Q (zurück) oder per Klick (S7even 07.10.: nur bei offenem
  Fenster oder Menü; in der Welt bleiben Q/E frei für Spielmechaniken); Tab ist die Inventar-Taste (ESRPG `ToggleHUD`) und schließt jedes andere Fenster; bei
  offenem Fenster fängt das Ash-Kind-Widget Q/E ab (siehe Fußzeile), damit kein Emote-Menü aufgeht.
- **Flächen:** Kasten `rgba(10,10,12,.74)` über abgedunkelter Welt, `rgba(10,10,12,.88)` über heller Szene (Titelbild, Koop; Rückmeldung 07.10.: zu durchsichtig liest sich nicht), Linie `rgba(255,255,255,.14)`; gewählte Zeile/Zelle Goldrahmen `#D9A84A`;
  Hauptkästen mit Gold-Eckmarken (1,2 %); Kopfbalken in Kästen 1 px Linie unten, Titel Oswald 1,15 em Versalien.
- **Raster:** Zellen quadratisch, 5 bis 6 breit, Lücke 0,35 %; Zahl unten rechts, Haltbarkeit als dünner Strich im
  Platz; Qualität als Rahmenfarbe (einfach grau, gut grün `#8FC27A`, meisterhaft gold), Quest-Gegenstände gestrichelt gold;
  Bauteile (Gegenstandstyp `Building`) mit getöntem Platz-Hintergrund (Holz ocker `#4A3A22`, Stein schiefer `#3A3F46`, 60 %),
  damit sie sich in Inventar, Schnellleiste und Rezeptliste abheben (S7even 07.10.: „farblich abgesetzt“).
- **Tooltip:** dunkler Kasten `rgba(6,6,8,.92)` mit Goldlinie, mindestens 16 % breit: Name (Oswald 1,25 em), Typ und
  Qualität klein, dann Zeilen Wert links, Zahl rechts.
- **Fußzeile:** Tastenhinweise rechts (Taste als Kästchen, Oswald), Esc schließt immer. Tasten der Figur (Action-Mappings
  am Pawn/Controller) kommen bei offenem ESRPG-Fenster nicht an; die Tasten aus den Fußzeilen fängt deshalb das Ash-Kind-Widget
  selbst ab (OnKeyDown/OnPreviewKeyDown), nie die Figur. Jede Aktion einer Fußzeile ist zusätzlich als Knopf oder Mausklick
  erreichbar (auch Benutzen, Kaufen, Verkaufen, Wählen); reine Navigation (Esc, Tab, Q/E, 1–6 im Dialog) bleibt Taste.
- **Texte:** Deutsch über String Tables, Felder mit Umbruch (Englisch ~30 % länger); Zahlen tabellarisch.
- **Figur:** vorerst Silhouette als dünne helle Umrisslinie ohne Füllung (Fassung 2), mittig im Fenster; Ziel ist die
  3D-Vorschau der eigenen Spielfigur (ESRPG-Charaktervorschau prüfen).

## 2. Inventar (Vorschlag 17)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
Fassung 2 (S7even 08.10., Vorschau `docs/archiv/vor-umps/tests/seiten/ash-inventar-vorschau.html`, Bild `docs/tests/bilder/interface/vorgabe/inventar-v2-vorschau.png`):

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | volle Breite, 4,5 % hoch | Fenster-Ring wie §1 |
| Linke Spalte | 30 % breit | Filterzeile: Symbole mit Tooltip-Namen (Alle, Werkzeuge, Waffen, Kleidung, Nahrung, Material, Bauteile, Quest) + Suchfeld (Teilstring des Namens); nicht passende Fächer auf 25 % abgedunkelt; Raster 5 breit (Zellen ~5,6 %, Symbole ~25 % kleiner), darunter Knöpfe Fallenlassen · Zerstören (rot, Rückfrage „Wirklich zerstören? …“, Enter ja / Esc nein) · Sortieren (Kategorie, dann Name; Stapel bleiben), dann Gewichtsleiste mit „23 / 300“ und Münzen in einer Zeile |
| Mitte | 1fr | Figur mittig im Fenster (Umriss); Plätze links: Kopf, Brust, Hände, Beine, Füße; rechts: Halskette, Ring 1, Ring 2, Rucksack; Zellen 3,6 %, Beschriftung darunter in Versalien; Halskette/Ringe vorerst gedimmte Platzhalter mit Tooltip „Kommt mit der Siegelkette.“ (ESRPG kennt nur sechs Ausrüstungsarten); Trinkschlauch zählt als Verbrauch, kein eigener Platz |
| Rechte Spalte | 22 % breit | Spielername (Oswald, Personensymbol davor), Leben- und Ausdauer-Leiste mit Zahl, „Werte“ mit Symbol vor jedem Namen: Hunger, Durst, Temperatur, Nässe, Müdigkeit, Kälteschutz, Rüstung (Begriffe wie die Statuskreise in HUD §1); kein Gewicht, keine Münzen |
| Tooltip | neben der Zelle, überlappt das Raster | Steinaxt · Werkzeug · gut · Schaden, Fällen, Haltbarkeit, Gewicht |
| Fußzeile | rechts | Enter Benutzen · R Fallenlassen · Entf Zerstören · F Sortieren · Q/E Reiter · Esc Zurück |

Abbildung auf ESRPG: `UI_Inventory` + `UI_Character` als Kind-Widgets (gleiche Logik, neue Anordnung), `UI_ItemSlot`
und `UI_ItemToolTip` als Kinder mit neuer Optik; Filter eigene Logik (`WBP_AshInvFilter`, Kategorie `BFL_AshUI.ItemCategory`), Sortieren
über ESRPG `TryMoveItemToContainerSlot`, Zerstören über `AC_AshInventory` (Server-Befehle); Werteliste aus `BPI_Player`-Gettern und
`AC_AshTemperature`/`AC_AshWater`/`AC_AshFatigue`; Berufe als eigene Ring-Seite aus `AC_AshProfessions`.

## 3. Tagebuch (Vorschlag 18 ohne Kartenausschnitt)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | | „Tagebuch“ (Taste J); rechts vor dem Berufsfeld klein „Tag 3 · 19:40“ (einzige Tagesanzeige im Spiel, HUD §1 „Tag nur im Tagebuch“; Ergänzung 07.10.) |
| Linke Spalte | 30 % breit | Questliste in Gruppen (Hauptquest, Siedlung, Nebenquests, Erledigt mit Zähler; später auch Orden, Erkundung, Hinweise, Notizen): Gruppenkopf gold in Versalien, Zeile mit Wappen-Symbol 2,2 %, Name, Ort klein, rechts die Rautenkette der Schritte (gefüllt = erledigt); gewählte Quest Goldrahmen; erledigte gedimmt mit Haken |
| Mittlere Spalte | 28 % breit | Kennzeile mit Siegel-Abzeichen (Ring 2,6 %) „Hauptquest · Kapitel 1 · Aktiv“; „Ziele“ mit Haken (erledigt, durchgestrichen) und offenem Goldring (aktuell fett); „Belohnung“ als eine Zeile mit Symbolen (Münzen, Gegenstände; im Slice laut Plan Teil 2 Task 5 nur Münzen bei Quest 1; keine Berufs-Erfahrung, Berufe steigen nur durch Herstellen, Plan Teil 2 Task 1); Knöpfe Verfolgen (gold gefüllt) · M Auf der Karte. **Kein Kartenausschnitt** (Beschluss 06.10.) |
| Rechte Spalte | Rest (~32 %) | Erzähltext: Titel gold in Versalien, Erzähltext Cormorant Garamond 1,25 em, zwei bis drei Absätze, in der Stimme der Gruppe; Hinweise (Zettel, Aussagen) werden hier als Fundstücke ergänzt |
| Hintergrund | | drei bis vier blasse Zettel schräg verteilt (Zierde, 5 % Deckkraft) |
| Fußzeile | rechts | F Verfolgen · M Auf der Karte · Esc Zurück |

Fest: Questziel auf der Karte „ungefähr“ (Kreis, kein Pfeil), Texte aus String Tables; Story-Flags gelten gruppenweit
(Weltzustand, Spec §4.2). Offen: ob Questliste und Tagebuch je Spieler (ESRPG-Standard: `ActiveQuests`/`JournalNotes` im
`BP_PlayerManagerComponent` und im Spieler-Spielstand) oder für die Gruppe gleich geführt werden, entscheidet Plan Teil 2
Task 5 (§20 Punkt 13). ESRPG: `UI_Journal`, `UI_ActiveQuest`, `UI_JournalNote` als Kinder; Rautenkette aus den Quest-Tasks
(`BP_QuestTaskComponent_*` der laufenden `BP_AshQuest_*`); Titel und Erzähltext aus `DT_JournalNotes` (NoteID = QuestID).
ESRPG hat keine Quest-Tabelle (`STR_Quest` ist nur das Laufzeit-Struct, Belohnungen sitzen in `CompleteQuestStage` der
Questklasse): Abzeichen, Gruppe (Haupt/Siedlung/Neben) und Belohnungszeile kommen aus einer neuen Ash-Tabelle
`DT_AshQuestInfo` (eine Zeile je QuestID, auch für erledigte Quests lesbar). Plan Teil 2 Task 5 nennt seit 07.10.
`DT_AshQuestInfo`.

## 4. Karte (Vorschlag 19)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | oben, über der Karte | wie §1 (Taste M) |
| Karte | Vollbild | Pergament in Grün-Sepia: Papier `#8F8A6E`, Wasser `#6E8783`, Wald `#6D7452`, Berge `#7C7562`, Wege hell gestrichelt `#D8CBA0`, Tinte `#2F2A20`; unerkundete Ränder als dunkle Vignette (12 % weich) |
| Marker | auf der Karte | Orte als Schild 2,6 × 3 % mit Goldsymbol und Name darunter; unbekannte Orte gedimmt mit „?“; Lager-Schild; Grab (= letzter Tod); Mitspieler grün mit Name; du als Pfeil; Questziel als gestrichelter Goldkreis 4 % („hier ungefähr“); eigene Marker als Pin |
| Infokasten | unten Mitte, min. 22 % breit | Ortsname Versalien + eine Zeile (Dienste, Hinweis) |
| Legende | unten links, 12 % breit | „Anzeigen“ mit Häkchen: Orte, Lager, Grab · letzter Tod, Mitspieler, Questziel, Eigene Marker |
| Unten rechts | | Maßstab „500 Schritt“ + Zoom, Tasten Leer Marker setzen · M Schließen |

Abbildung auf ESRPG: `UI_Map` + `BP_MapRenderActor` bleiben, Kartenbild wird durch ein handgezeichnetes Pergament
ersetzt (Textur), Marker über `UI_MapMark`-Kind; **Aufdecken durch Erkunden ist neu** (Maske speichern, Koop-Abgleich;
Aufwand mittel bis groß, Paket 13 oder P1); Minikarte bleibt aus (Beschluss 06.10.), Kompass im HUD.

## 5. Werkbank und Stationen (Vorschlag 20)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | | „Herstellen“; Reiter Herstellen · Reparieren · Lager (Q/E) |
| Linke Spalte | 30 % | Rezepte in Gruppen (Werkzeug, Überleben, Waffen, Bau …) mit Gruppenkopf (Symbol + Versalien); Zeile: Symbolkasten 2,6 %, Name, Statuszeile grün „Alle Teile da“ oder rot „Leder fehlt 1“ / „Bauplan fehlt“, rechts Qualität; gewählt Goldrahmen |
| Mitte | 1fr | Bild 8 %, Name Versalien 1,3 em, Ressourcenzeilen (Symbolkasten, Name, „8 / 2“ grün oder rot), Dauer-Zeile, Knöpfe Enter Herstellen (gold gefüllt) · F Anheften (angeheftetes Rezept erscheint als HUD-Zeile), „Im Rucksack: 0“ |
| Rechte Spalte oben | 26 % | Wertekasten: Schaden, Fällen, Haltbarkeit, Gewicht; Berufsleiste „Holz und Bauhandwerk · Stufe 2 · 40 %“ |
| Rechte Spalte unten | 26 % | Stationskasten: Name + wer gerade dort arbeitet („Mara arbeitet hier“), Brennstoffleiste (nur Feuerstellen: Lagerfeuer, Ofen; Brennstoff und Brenndauer), Warteschlange 6 Plätze mit Fortschrittsstrich, Knöpfe Alle · 10 · Leeren |
| Fußzeile | rechts | Enter Herstellen · Q/E Reiter · Esc Zurück |

Gilt für alle Stationen gleich; Lagerfeuer und Ofen zeigen zusätzlich die Brennstoffleiste und ihr eigenes Inventar als
Reiter „Lager“. Reparieren ist der zweite Reiter (bestehender Knopf aus `WBP_AshWorkbenchContainer`).

Abbildung auf ESRPG: `UI_CraftingList`, `UI_Blueprint`, `UI_RequiredItem`, `UI_SelectedBlueprintInfo`,
`UI_CraftingQueue` als Kinder; Gruppen aus `DT_Items`-Kategorien; Brennstoff aus `BP_FuelGeneratorComponent`; „wer
arbeitet hier“ aus `AC_AshCraftTracker`; Anheften = neue kleine HUD-Zeile unter der Quest.

## Teil 2: Spiel-Fenster (Entscheidung 07.10.2026, 09:05)

Ergebnis der zweiten Fenster-Runde (Seite „Ash Interface Fenster 2“, https://claude.ai/artifact/CsfVu2fJ2qLgwzExnBXCu1).
**Entschieden:** Fertigkeiten und Berufe = 1 (Valheim-Liste), Dialog und Abstimmung = 4 (Witcher 3 mit Abstimmungskasten),
Handel = 7 (Witcher-3-Shop), Bauen = 10 (Conan-Raster), Kiste und Beute = 13 (zwei Kästen), Tod = 16 mit dem Knopf aus 17,
Zauberbuch = 19 (Skyrim-Liste). Die gemeinsamen Regeln aus §1 gelten; Fenster, die über der laufenden Welt liegen
(Dialog, Bauen, Beute, Tod), dunkeln die Welt nur leicht ab (Helligkeit ~60 %, keine Unschärfe).

## 7. Fertigkeiten und Berufe (Vorschlag 1)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | | „Fertigkeiten“ (Taste K) |
| Reiter | unter der Kopfzeile | „Fertigkeiten“ und „Berufe“ (Tab); beide Listen können auch untereinander auf einer Seite stehen, wenn der Platz reicht (Slice: 3 + 3 Zeilen, also eine Seite) |
| Liste | links, 1,3 Anteile | Zeile je Fertigkeit: Symbolkasten 2,6 %, Name, darunter klein der nächste Vorteil („Stufe 4: +10 % Nahkampfschaden“), Erfahrungsleiste 12 % × 0,6 % zur nächsten Stufe (Fertigkeiten Ausdauer-Gelb `#D9B24A`, Berufe Erfahrung-Grün `#8FB36A`, Farben aus HUD §3), Stufe groß rechts (Oswald 1,4 em); gewählte Zeile Goldrahmen; Gruppenkopf „Berufe“ klein in Versalien |
| Karte | rechts, 1 Anteil, Gold-Eckmarken | Name (1,5 em), Zeile „Stufe 3 von 10 · 45 / 70 Erfahrung · wächst durch Treffer mit Nahkampfwaffen (+4), Paraden (+6), Kills (+10)“, darunter alle Vorteile als Kästen: erreicht mit Haken, kommende mit Schloss und halb gedimmt; Text je Vorteil eine Zeile |
| Fußzeile | rechts | Esc Zurück (Tab Berufe erst, wenn beide Listen nicht mehr auf eine Seite passen) |

Alle Zahlen sind Beispielwerte aus Plan Teil 2 Task 1 (Nahkampf: Stufe 2 Ausdauerkosten −10 %, Stufe 4 Nahkampfschaden
+10 %, Stufe 6 Parry-Fenster; XPPerLevel 20/40/70/110 …); verbindlich bleiben `DT_AshSkills` und `DT_Skills`.
Nichts ist klickbar außer Zeilen und Reitern: Fertigkeiten und Berufe wachsen durch Tun (Entscheidung 0002 und Crafting
Nr. 20/22). Werte: Fertigkeiten Stufen 1–10 (Nahkampf, Fernkampf, Überleben), Berufe Stufen 1–5 (Holz und Bauhandwerk,
Leder und Schneidern, Schmieden). Öffnen über das Pausemenü („Fertigkeiten“) und Taste K (S7even 07.10.).
Aufstiegs-Meldung bleibt die HUD-Zeile aus der HUD-Vorgabe.

ESRPG: eigenes `WBP_AshSkillsWindow` mit `WBP_AshSkillRow` (Plan Teil 2 Task 1 Schritt 4), Berufe-Zeilen aus
`AC_AshProfessions`, Vorteile aus `DT_AshSkillPerks`; ESRPG `UI_SkillTree` bleibt ungenutzt.

## 8. Dialog und Abstimmung (Vorschlag 4)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Balken | oben und unten je 8 % | schwarz; die Kamera auf den Gesprächspartner ist neu, ESRPG hat keine Dialogkamera, nur Sprech-Animation (`DialogueAnim`) und Stimme (`GetDialogueVoice_BPI`): das Kind von `UI_Dialogue` ruft beim Öffnen lokal `SetViewTargetWithBlend` (0,6 s) auf eine `CameraComponent` am `BP_AshNpc_Base` (vor dem NPC auf Schulterhöhe, Blick aufs Gesicht) und beim Schließen zurück auf die eigene Figur; der Kameramodus bleibt unverändert, `AC_AshCameraMode` hält ihn |
| Untertitel | unten Mitte, bis 60 % breit, über dem unteren Balken | Sprechername in Gold fett, dann der Satz; weiß mit Schatten, ohne Kasten |
| Antworten | unten rechts, 6 % vom Rand | bis 6 Zeilen, nummeriert 1–6 (Tasten wie ESRPG `Hotbar1–6`), die gewählte in Gold mit Pfeil, die anderen gedämpft; Antworten, die eine Abstimmung auslösen, tragen das Etikett „Abstimmung“; Antworten mit Bedingung (Fertigkeit, Gegenstand) tragen die Bedingung klein in Versalien |
| Zeitbalken | links neben den Antworten | „Zeit zu entscheiden“ nur bei Antworten mit Zeitlimit; im Slice nur die Abstimmung selbst (60 s) |
| Abstimmungskasten | oben rechts, 3 % vom Rand, min. 20 % breit, Gold-Eckmarken | Titel „Abstimmung“ + „einstimmig“, die Frage, Zeile je verbundenem Spieler mit Symbol, Name und Status (dafür grün, dagegen rot, wartet grau), Sanduhr mit Leiste und „noch 42 s“, Hinweis „Ohne Einigung bleibt die Frage offen, der Dialog lässt sich wiederholen.“ |

Regeln aus Spec §Quests: einer schlägt vor, alle verbundenen Spieler müssen zustimmen, Ablehnung oder Zeitablauf = offen,
Dialog wiederholbar; ein Spieler, der während der Abstimmung beitritt, sieht den Kasten mit Restzeit (Plan Teil 2,
Review-Fokus 5). Mitspieler stimmen im Kasten per Knopf ab (Mauszeiger frei, solange der Kasten offen ist; Plan Teil 2
Task 5: zwei Knöpfe); die Tasten 1–6 bleiben bei ihnen die Schnellleiste, weil ESRPG `Hotbar1–6` und `Answer1–6` auf
dieselben Tasten legt (`DefaultInput.ini`). Eine eigene Abstimm-Taste wird mit der Gesamt-Tastenbelegung festgelegt
(§20 Punkt 4; J ist durch das Tagebuch belegt). Wer den Dialog führt, hat bereits mit seiner Antwort gestimmt. Verlässt ein Spieler während der Abstimmung die Welt, fällt seine
Zeile weg und die Abstimmung wird mit den verbliebenen Stimmen entschieden (Plan Teil 2, Review-Fokus 5).

ESRPG: `UI_Dialogue` und `UI_DialogueReply` als Kinder (Balken, Schrift, Goldpfeil), `WBP_AshVote` neu (Plan Teil 2
Task 5 Schritt 3), Bedingungs-Etiketten aus `BP_AshDialogue_Base.CheckConditions`.

## 9. Handel (Vorschlag 7)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | | „Handel“ |
| Links | 1 Anteil, ab 4 % Rand | deine Kategorie-Symbole und dein Raster 5 breit (wie Inventar) |
| Rechts | 1 Anteil, Kasten mit Gold-Eckmarken | Kopf: Münzen des Händlers links, Name und Rolle rechts („Albrecht · Händler“); Raster 5 breit mit seinen Waren |
| Tooltip | an der Zelle | Name, Typ und Qualität, „Verkauf 13 (182)“ (du bekommst 13, Wert 182) bzw. „Preis 18“, Gewicht, Haltbarkeit |
| Fußzeile | rechts | Leer Verkaufen · Enter Kaufen · F Sortieren · Esc Zurück; Stapel über „Wie viele?“-Schieber in der Mitte (aus Vorschlag 9) |

Kein Feilschen im Slice, kein Händler-Ruf; beides bekommt später Platz in der Kopfzeile des Händlerkastens.

ESRPG: `UI_TradeList`, `UI_TradingItem`, `UI_SelectedTradingItemInfo` als Kinder; Preise aus `BP_TradeComponent`.

## 10. Bauen (Vorschlag 10)

> **Geändert 07.10. (S7even): alle Hausteile werden Gegenstände.** Fundament, Wand, Dach, Tür, Fenster, Stationen und
> Einrichtung stellt man an der Werkbank her (ESRPG-Gegenstandstyp `Building`, Handle „Building“); sie liegen im Inventar
> und werden aus Inventar/Schnellleiste gesetzt, Abreißen gibt das Teil zurück. Rohstoffe werden beim Herstellen verbraucht,
> nicht beim Setzen. Das Raster unten zeigt deshalb nur noch getragene Teile, der Zähler = Anzahl im Inventar statt „wie oft
> baubar“; ob das Fenster überhaupt bleibt oder nur die Schnellleiste genutzt wird, wird beim Bauplan festgelegt.

**Entschieden 07.10. (S7even: „setzen wie in ARK“):** kein eigenes Bau-Fenster, Setzen aus der Schnellleiste; Bauteile
sind farblich abgesetzt (§1 Raster). Das Interface zeigt stattdessen:

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Herstellen (§5) | Gruppe „Bauteile“ | Fundamente, Wände, Dächer, Türen und Fenster, Stationen, Einrichtung als Gruppen in der Rezeptliste; Steinteile ab Holz Stufe 2, davor gedimmt mit Grund |
| Setz-Hinweis | Mitte unten, über der Schnellleiste, Kasten | nur während der Platzierung: Name des Teils, „noch 5 im Stapel“, Tasten Leer Setzen · R Drehen · Esc Abbrechen; außerhalb einer eigenen Flagge darunter in Rot „Ohne Flagge nur Bettrolle und Lagerfeuer“, Setzen gesperrt |
| Werkzeugkasten (HUD §1) | wie HUD | zeigt das gehaltene Bauteil mit Stapelzahl |
| Hammer-Menü | am Zielpunkt, kleiner Kasten | Aufheben · Zerstören · Aufwerten · Reparieren als Knöpfe mit Tastenhinweis; Vorschau „gibt zurück: 8 Holz“ aus dem Rezept des Teils |

Die Flaggen-Regel aus der Land-Claim-Entscheidung bleibt: Bauen
nur im Umkreis einer eigenen Flagge, Bettrolle und Lagerfeuer ausgenommen.

ESRPG: `UI_MalletMenu` als Kind (Hammer); Setz-Hinweis neu (`WBP_AshPlaceHint`, liest den Platzierungszustand von
`BP_BuildingComponent`); Rückgabe-Liste aus dem Umbau des Chats „Tests“ (07.10., `Tools/archiv-altes-ash/check_build_refund.py`);
`UI_BuildingMenu` und `UI_BuildingMenuSegment` bleiben ungenutzt.

## 11. Kiste und Beute (Vorschlag 13)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Links | 1 Anteil, Gold-Eckmarken | „Rucksack“ mit Gewicht, Raster 5 breit, unten „Alles einlagern“, „Sortieren“ |
| Mitte | 3 % | Tauschknopf (Sechseck mit Pfeil): Stapel zwischen beiden Seiten |
| Rechts | 1 Anteil, Gold-Eckmarken | Name des Behälters („Truhe“, „Bandit“, „Dein Grab · am Fluss“), Raster 5 breit, unten „Alles nehmen“ (gold) |
| Grab | rechter Kasten | Zellen des Inventars, dann die Schnellleistenplätze mit ihrer Nummer oben links, damit die Leiste nach dem Aufheben wieder stimmt; Kopfzeile „Inventar + Schnellleiste“ und, falls es eine gibt, die Restzeit des Grabs |

Alle Behälter (Truhe, Fass, Leiche, Grab, Stationslager) nutzen dasselbe Fenster. Schnellplündern neben dem Zielpunkt
(Vorschlag 14, „geht so“) bleibt eine spätere Ergänzung für Büsche und kleine Beute.

ESRPG: `UI_LootContainer` + `UI_Inventory` als Kinder (`BtnTakeAll` → `TakeAllFromContainer_BPI` vorhanden). Grab = ESRPG
`BP_LootContainer`, den `BP_Character_Player.MakeDeathLoot` bei `ClearItemsOnRespawn` anlegt; ESRPG packt dort Inventar,
Ausrüstung und Schnellleiste hinein. Damit die angelegte Ausrüstung am Spieler bleibt (Spec §Tod), überschreibt
`BP_AshPlayerCharacter` `MakeDeathLoot` als Kopie des ESRPG-Originals ohne den Ausrüstungsteil (`GetEquipmentItems` /
`EquipmentContainer`); bei ESRPG-Updates abgleichen (wie `ItemUsed_Server`, esrpg-intern.md) und im Koop testen
(V5-Fall „Rucksack-Plätze nach dem Tod“, esrpg-community-wissen.md §1.7). Die Restzeit des Grabs wird nur angezeigt, wenn
sie aus `BP_LootContainer.DestroyTime` gelesen wird.

## 12. Tod (Vorschlag 16 mit Knopf aus 17)

| Zeitpunkt | Element | Inhalt |
|---|---|---|
| Koop, davor | Am Boden | bis 30 s liegend (`AC_AshDowned`, Plan Teil 1 Task 7e, `DownedSeconds 30`): eigene Sicht bleibt frei, kein Band; Zähler „noch 24 s“ und Hinweis „Ein Mitspieler kann dich aufhelfen (Taste halten)“ als eigenes Widget `WBP_AshDowned`; allein geht es sofort weiter bei 0 s |
| 0 s | Band | dunkles Band über die volle Breite, 14 % hoch, Oberkante bei 34 %; Eingabe gesperrt, Kamera steht, Bild entsättigt; die Welt läuft weiter (im Koop immer, allein nach §16 und §20.7) |
| 0,5 s | Titel | „GEFALLEN“ in Oswald, 5 em, Sperrung 0,3 em, Rot `#B8322A` mit weichem Schein; keine Lore-Zeile |
| 1,5 s | Zeile | „Dein Grab liegt am Fluss nördlich von Eichenrain.“ fett, darunter „Du wachst an deiner Bettrolle auf“ (oder „im Dorf Eichenrain“) |
| 3 s | Knopf | unter der Zeile der Knopf „Aufwachen · Bettrolle am Fluss“ (gold gefüllt) mit Zähler „in 10 s“; läuft der Zähler ab, geht es von selbst weiter; darunter klein „sonst: Dorf Eichenrain“ |
| unten links | Hinweis | „Fertigkeiten unverändert · Grab auf Karte und Kompass“ |

Regeln aus Spec §Tod: Aufwachen am zuletzt benutzten eigenen Bett oder der Bettrolle, sonst im Dorf; Inventar und
Schnellleiste liegen im Grab, angelegte Ausrüstung bleibt; keine Strafe auf Fertigkeiten. Keine Auswahl mehrerer
Aufwachpunkte im Slice (Vorschlag 18 nur „geht so“); wenn später mehrere Lager möglich sind, kommt die Karte aus 18 dazu.

ESRPG: `UI_DeathMenu` als Kind (Band, Titel, Zeile, Knopf, Zähler), Aufwachpunkt über `BPI_RespawnPoint`.

## 13. Zauberbuch (Vorschlag 19)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | | „Zauberbuch“ als zweiter Reiter des Inventar-Fensters (S7even 07.10.: Tab öffnet das Inventar, dort umschalten: Rucksack · Zauberbuch) |
| Liste | links, 40 % | Spalten Zauber · Stufe · Welt-Mana · Dauer; Gruppen „Heilen und Schützen“, „Elementar“, „Natur“ in Gold; gefundene Zauber mit Siegel-Symbol, nicht gefundene als gedimmte Zeile mit Schloss und „unbekannt“ (Zahl der Plätze zeigt, dass es mehr gibt) |
| Karte | rechts, mittig, Gold-Eckmarken, min. 24 % breit | Siegelzeichen im Ring (7 %), Name, Text zwei Sätze (Welt-Mana aus der Umgebung, in mana-armen Gegenden schwächer), Tabelle Stufe · Welt-Mana · Wirkung · Gefunden, Knopf „Auf Platz 6 legen“ |
| Fußzeile | rechts | Esc Zurück (Q/E wechseln die Reiter; die Mana-Sicht liegt im HUD auf Q und ist bei offenem Fenster gesperrt) |

Slice: nur Heilung, gelernt beim Erwachen am Siegel (Spec §4.9 Schritt 5, Plan Teil 2 Task 3: alle Spieler der Sitzung,
kein Fund-Gegenstand); Kosten und Wirkung kommen unverändert vom ESRPG-Heilzauber (laut Prüfung 07.10.:
`Ability_Healing` 10 aufgenommenes Welt-Mana, `Effect_Healing` 25 % Leben über 5 s; im Spiel nachmessen), dazu je Wirkung
0,3 Regions-Mana und +1 Aufmerksamkeit (Spec §4.2); die Tabelle der Karte bekommt darum die Zeile „Zieht aus der Gegend:
0,3“, und unter „Gefunden“ steht bei Heilung der Siegel-Ort. Weitere Zauber wachsen durch Funde (Spec: nur aus
Artefakten und Ruinen). Die Buchform (Vorschlag 20) bleibt als Idee für das Tagebuch-Kapitel „Orden“.

ESRPG: `UI_SpellBook`, `UI_AbilityItemSlot`, `UI_AbilityItemToolTip` als Kinder; Mana-Werte aus der umgedeuteten
ESRPG-Manaleiste (Welt-Mana, Plan Teil 2 Task 3).

## 14. Schlafen und Nacht überspringen

| Zeitpunkt | Element | Inhalt |
|---|---|---|
| Abend bis Morgen, am Bett oder an der Bettrolle | Tastenliste (HUD) | „E Schlafen · überspringt die Nacht“; am Tag kein Sprung, dann nur „E Ausruhen“ ohne Zeitsprung |
| ein Spieler legt sich hin | HUD-Meldung bei allen | „Mara schläft · 1 von 3“; der Schläfer bekommt in der Gruppenzeile ein Mond-Symbol |
| Schläfer | Hinweis-Kasten | „Du schläfst · 1 von 3 · WASD Aufstehen“ mit live mitlaufendem Zähler; die Uhr läuft normal weiter, solange nicht alle liegen |
| alle liegen | Blende | bestehende `WBP_AshSleepFade` synchron über `SleepFadeStart`: 1 s schwarz werden, 2,5 s halten mit „Die Nacht vergeht …“ (Cormorant Garamond 1,5 em) und mitlaufender Uhr bis 6:00, 1,5 s aufblenden |
| danach | HUD-Meldung | Uhrzeit und neu bestimmtes Wetter („6:00 · Nebel“) |

Umsetzung: Zähler und Schläferliste aus `BP_AshGameState` (Schläfer, `SkipNight`), Texte über String Tables, Meldung,
Hinweis und Tastenliste aus der HUD-Vorgabe §1; keine ESRPG-Änderung.

## Teil 3: Menüs außerhalb des Spiels (Entscheidung 07.10.2026, 10:25)

Ergebnis der Menü-Runde (Seite „Ash Interface Menüs“, https://claude.ai/artifact/QPhCeP5t75L5TZGhqSK3wY).
**Entschieden:** Hauptmenü = 1 (Witcher-3-Band), Pause = 4 (dasselbe Band mit Gruppe), Einstellungen = 8 (Reiter mit
Erklärkasten, Enshrouded/Horizon), Koop beitreten = 12 (Steam-Freunde zuerst), Slice-Ende = 13 (Siegel-Bildschirm).
Nicht gewählt, aber als spätere Ergänzung notiert: 14 Abspann (hinter „Credits“ im Hauptmenü, mit der Lizenzliste aus
der Release-Checkliste), 11 Kasten „Welt eröffnen“ (wird der zweite Schritt hinter „Eigene Welt eröffnen“).

**Regel aus der Runde (Notiz zu Vorschlag 10, „zu transparent, man kann nichts lesen“):** Über der hellen Titelszene
sind Kästen mindestens 85 % deckend (`rgba(10,10,12,.88)`); halbdurchsichtige Flächen nur über abgedunkelter Welt.

## 15. Hauptmenü (Vorschlag 1)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Band | links, 27 % breit, volle Höhe | Verlauf `rgba(6,6,8,.94)` → `.78`, Linie rechts; Innenabstand 2,6 % oben, 2,4 % seitlich |
| Titel | oben im Band | Siegel-Ring 5,6 %, darunter „ASH“ in Oswald 2,6 em gesperrt (Arbeitstitel, kein Logo-Entwurf), Zeile „Arbeitstitel · Slice 0.1“ klein |
| Liste | im Band, Oswald 1,3 em Versalien | Weiterspielen (darunter klein der letzte Stand „Tag 3 · 19:40 · Aschtal“), Neues Spiel, Laden, Koop beitreten, Einstellungen, Beenden; gewählt gold mit Goldbalken links 0,2 %; Maus und Tastatur (↑↓ Enter), Esc = Beenden-Abfrage |
| Szene | rechts, 73 % | Standbild = Siegel-Konzeptbild `docs/concept-art/ash-startmenue-siegel-A-v1.png` (S7even 07.10., 23:45; ersetzt das Tal-Abendbild; linke 35–40 % dunkel für das Band) mit langsamer Drift, Kamerafahrt später (P1); leicht abgedunkelt (Helligkeit ~60 %), Vignette oben/unten |
| Unten links | | Version „Slice 0.1 · Unreal Engine 5.8“ |
| Unten rechts | | Steam-Avatar (2 %), Steam-Name, Taste „E Wählen“ |

Verhalten: Weiterspielen lädt den zuletzt gespielten Spielstand (Einzelspiel oder als Host); fehlt einer, ist die Zeile
gedimmt. Neues Spiel → Figur wählen → `L_AshValley`.

**Figur wählen** (zweiter Schritt nach Neues Spiel, im Einzelspiel und beim Welt-Eröffnen gleich): Kasten mittig 46 %
breit, 88 % deckend, Gold-Eckmarken, Titel „Deine Figur“, rechts Steam-Avatar und Steam-Name nur als Anzeige (ESRPG
nimmt `GetNetworkedPlayerName`, kein Namensfeld); zwei Kacheln „Mann“ / „Frau“ mit der MetaHuman-Figur in der
ESRPG-Vorschau (`CreatePreviewCharacter`, Silhouette als Rückfall), gewählt Goldrahmen; Knöpfe Zurück · Ins Tal (gold);
keine Attribute, keine Regler, keine Völkerwahl (Slice: nur Menschen). ESRPG: die Figurwahl ist kein eigenes Fenster,
sondern der Bereich `CustomizeCharacterBorder` in `UI_MainMenu` (Attribute, Kosmetik, Klasse); `WBP_AshMainMenu` blendet
Attribute und Jess-Kosmetik aus und zeigt nur die Klassenwahl als zwei Kacheln. Presets entweder als zwei Einträge in
`BP_GameInstance.PlayerCharacterClasses` (Kind `BP_AshPlayerCharacter_F` mit `MH_Ash_F`) oder als Mesh-Index per RepNotify;
Entscheidung im Bauplan Paket 13, Eintrag in reference/esrpg-lehren.md. Laden und Speichern nutzen die ESRPG-Fenster als Kinder im
Band-Stil (Liste der Stände mit Datum, Tag, Welt; kein eigener Entwurf nötig). Beenden fragt einmal nach (Kasten mittig,
zwei Knöpfe).

ESRPG: `UI_MainMenu` als Kind `WBP_AshMainMenu` (Plan Teil 2, Paket 13, Task 6), `UI_LoadGameMenu`/`UI_SaveGameMenu`
als Kinder, `UI_MessageBox` als Kind für Abfragen; `BP_GameInstance.Singleplayer/MultiplayerStartLevel` →
`L_AshValley`; die Lumen-Option (`WBP_AshLumenOption`) zieht in die Einstellungen (§17) um.

## 16. Pause (Vorschlag 4)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Band | wie §15, ohne Siegel-Ring | Titel klein oben |
| Liste | Oswald 1,3 em Versalien | Weiter, Tagebuch, Karte, Fertigkeiten und Berufe, Einstellungen, Speichern (nur Host; gedimmt für Gäste und ohne eigenes Bett, eigene Bettrolle oder Dorf in der Nähe, Grund klein darunter: „nur im Bett, an der Bettrolle oder im Dorf“ bzw. „nur der Host“; Speicher-Sperre `CanSaveHere` aus Plan Teil 1 Task 8; aktiv zeigt es den letzten Stand „zuletzt 19:40“), Laden (nur Host, für Gäste gedimmt), Lücke, Hauptmenü, Beenden |
| Gruppe | unten im Band | Kopf „Gruppe · 3 von 4“ gold; Zeile je Platz: Symbol, Name (Host-Zeichen gold), darunter Zustand klein („im Lager“, „unterwegs“, „Platz frei“); Knopf „Einladen über Steam“ |
| Oben rechts | Chip | „Spiel läuft weiter“ mit grünem Punkt (auch im Einzelspiel keine Pause, damit sich Koop und allein gleich anfühlen; Entscheidung offen, siehe §20) |
| Tasten | unten rechts | E Wählen · Esc Weiter |

Verhalten: Tagebuch, Karte, Fertigkeiten öffnen die Fenster aus Teil 1 und 2 direkt (Esc führt zurück ins Spiel, nicht
ins Pausemenü). Hauptmenü und Beenden fragen nach; der Host bekommt den Hinweis, dass die Welt für alle endet.
Laden aus der Pause nur als Host; im Koop lädt der Host, die Gäste bleiben verbunden (Paket 8, Plan Teil 1 Task 8;
ESRPG kann das heute nur im Einzelspiel, Befund Woche 1). Trennt ESRPG die Gäste trotzdem, gilt der Rückfall aus Spec §7
(Gäste treten neu bei), und das Lade-Fenster sagt das vorher in einer Zeile.

ESRPG: `UI_PauseMenu` als Kind `WBP_AshPauseMenu` (schon für den Knopf „Fertigkeiten“ in Plan Teil 2 Task 1 vorgesehen);
Spielerliste aus `GameState.PlayerArray` und den Ash-Zuständen; Einladen über das Steam-Overlay (`ShowInviteUI` der
Online-Subsystem-Session), Rückfall: Hinweis „über die Steam-Freundesliste einladen“.

## 17. Einstellungen (Vorschlag 8)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Reiter | oben, Oswald Versalien | Spiel · Anzeige · Grafik · Ton · Steuerung · Barrierefreiheit; Wechsel mit Q/E, gewählt mit Goldlinie unten |
| Zeilen | links, 1 Anteil | Gruppenkopf gold Versalien; Zeile 2 Spalten: Name links, Wert rechts 15 % breit mit ‹ ›; Schieber als Linie mit Goldraute und Zahl; HUD-Dichte als drei Felder Voll · Schlank · Aus; gewählte Zeile Goldrahmen |
| Erklärkasten | rechts, 24 %, Gold-Eckmarken | Titel der Zeile, zwei bis drei Sätze Erklärung, „Standard: …“ |
| Fußzeile | | Esc Zurück · F Standardwerte (nur diese Seite) |

Seite **Spiel** (Ash-eigene Seite, Reihenfolge fest):
- Anzeige im Spiel: HUD-Dichte (Voll · Schlank · Aus, Standard Voll; Definition HUD-Vorgabe §2), Kompass (An), Zahlen an den Leisten (An), Schadenszahlen (Aus · An, Standard Aus; Kampf-Fragerunde E1, schreibt das ESRPG-Feld `ShowFloatingText`), Textgröße (Klein · Mittel · Groß).
- Kamera: Sichtfeld Ich-Sicht 70–110 (Standard 90, Entscheidung 02.10.), Sichtfeld Dritte Person 70–110 (Standard 90), Kameramodus merken (An; speichert `AshFirstPerson`).
- Spiel: Untertitel (An), Hinweise für Einsteiger (An), Autospeichern (Aus · 5 · 10 · 20 min, Standard 10; nur Host), Sprache (Deutsch · English; Neustart-Hinweis).
- Grafik (Kurzwahl): Lumen-Beleuchtung (An; Vollversion in Grafik).

Weitere Seiten: Anzeige = Fenstermodus, Auflösung, VSync, Bildrate (aus den ESRPG-Grafikeinstellungen herausgelöst);
Grafik = ESRPG-Qualitätsstufen + Lumen + Wetter-Effekte (Niedrig · Hoch) + Bildschirmtropfen (An · Aus; Wetter-Fragerunde D5/E4, Umsetzung nach Paket 7); Ton = ESRPG-Lautstärken (Gesamt, Musik, Effekte, Stimmen, Oberfläche);
Steuerung = Mausempfindlichkeit, Achsen umkehren, Tastenbelegung (ESRPG `UI_InputSettings`, `UI_InputSelector` als
Kinder); Barrierefreiheit = Textgröße (gleiche Einstellung wie oben), Untertitelgröße, Kameraschwanken, Farbenblind-Modus
(später).

Verhalten: jede Änderung wirkt sofort über Setter in `BFL_AshSettings` (Ash-eigen, wie heute die Lumen-Option: merken +
anwenden) und wird dabei in `BP_AshSettingsSave` (Slot „AshSettings“) geschrieben (neue Felder `AshHudDensity`,
`AshFovFP`, `AshFovTP`, `AshCompass`, `AshNumbers`, `AshTextSize`, `AshSubtitles`, `AshHints`, `AshAutosaveMin`,
`AshLanguage`, `AshDamageNumbers`, `AshWeatherFx`, `AshScreenDrops`); `BP_AshGameState.ApplyLocalSettings` (heute beim Start
nur Lumen) wendet beim Start alle Felder an. ESRPG-Werte (Grafik, Ton, Steuerung) bleiben in `BP_GameSave_Settings`;
`AshFirstPerson` bleibt dort (Paket 3, reference/esrpg-lehren.md), ein Umzug in den Ash-Slot ist optional in Paket 13. Dieselbe
Seite läuft im Hauptmenü und in der Pause.

ESRPG: `UI_GameSettings` als Rahmen (Kind), `UI_GraphicSettings`, `UI_AudioSettings`, `UI_InputSettings` als Kinder mit
der neuen Zeilen-Optik; die Ash-Seite ist ein neues `WBP_AshSettingsGame`.

## 18. Koop beitreten (Vorschlag 12, zweiter Schritt aus 11)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kasten | mittig, 50 % breit, ab 6 % von oben, 88 % deckend, Gold-Eckmarken | Titel „Koop · Freunde“, rechts „Steam · 4 Freunde“ |
| Freundesliste | Zeilen | Steam-Avatar (2,4 %), Name, Zustand klein („spielt Ash · Welt Aschtal · 2 / 4 · Tag 3“, „spielt Ash · Welt Nordwald · 1 / 4“, „online · spielt etwas anderes“, „offline“ gedimmt); rechts Knopf Beitreten (gold, wenn Welt offen und Platz frei), Einladen (online, nicht in Ash) oder „–“; sortiert: in Ash spielend, online, offline |
| Einladungscode | unter der Liste, Linie darüber | Beschriftung „Mit Einladungscode beitreten“, Feld „ASH-____-____“ in Oswald gesperrt, Knopf Beitreten |
| Knöpfe | unten | Zurück · Eigene Welt eröffnen (gold) |

Zweiter Schritt „Eigene Welt eröffnen“ (Kasten 46 % breit, Form aus Vorschlag 11): Weltname, Spielstand (Liste),
Spieler 2–4, Nur Freunde (An/Aus), Passwort (optional), dazu die Welt-Werte Wetter-Häufigkeit (Selten · Normal · Oft), Sturm (An/Aus) und
Tageslänge (30 · 60 · 90 min, Standard 60; Wetter-Fragerunde E5), die am `BP_AshWeatherManager` liegen und nicht im Einstellungs-Spielstand; Knöpfe Zurück · Start. Startet die Steam-Sitzung (Listen Server)
und lädt `L_AshValley`; danach erscheint der Host in den Freundeslisten der anderen als „spielt Ash · Welt …“.

Verhalten: Beitreten bei einem Freund = Join der Steam-Sitzung des Freundes; vorher zeigt der Gast dieselbe Figurwahl aus
§15 (ESRPG springt heute aus `UI_SessionsMenu` ohne Figurwahl in die Welt; wie die Klasse des Gastes zum Host kommt,
`MakeStartingPlayerData_BPI`/`TransferPlayerData`, prüft der Koop-Spike); läuft eine Welt voll, wird der Knopf gedimmt
mit „voll“. Fehler (Passwort falsch, Version anders, Welt beendet) als Kasten mittig mit einer Zeile. Keine öffentliche
Serverliste im Slice (Vorschlag 10 nur „geht so“); sie kann später als zweiter Reiter dazukommen.

Verhalten im Spiel: Beendet der Host die Welt oder reißt die Verbindung, kehrt der Gast ins Hauptmenü zurück und sieht
dort den Fehlerkasten mit einer Zeile („Der Host hat die Welt beendet“ bzw. „Verbindung zum Host verloren“) und dem
Knopf Zurück. Verlässt ein Gast, bekommt der Host die HUD-Meldung „Mara hat die Welt verlassen“, ihre Gruppenzeile im
HUD verschwindet, in der Pause steht der Platz auf „Platz frei“ (§16). ESRPG: `BP_GameInstance` hat heute keinen
`NetworkError`/`TravelError`-Handler (DefaultEngine.ini zeigt direkt auf die ESRPG-Klasse); ein Kind `BP_AshGameInstance`
überschreibt beide Ereignisse, merkt sich den Grund und lässt `WBP_AshMainMenu` den Kasten beim Öffnen zeigen
(Eintrag in reference/esrpg-lehren.md).

ESRPG: `UI_SessionsMenu` und `UI_Session` als Kinder für Sitzungssuche und Beitritt; **offen (siehe §20):** die
Steam-Freundesliste mit Spielstatus braucht Blueprint-Knoten, die das Standard-Online-Subsystem nicht liefert (Lösung:
das kostenlose Plugin „Advanced Sessions“ oder ein kleiner C++-Teil); der Einladungscode braucht eine Abbildung auf die
Steam-Lobby (Code = kurze Form der Lobby-ID) oder entfällt zugunsten „Spiel beitreten“ im Steam-Overlay. Beides ist
Teil des Koop-Spikes (c) bzw. Paket 8/13.

## 18a. Vision (letzter Schritt der Questkette)

Verhalten nach Plan Teil 2 Task 3: `LS_AshVision_Valley` (35 s), Start repliziert über `BP_AshGameState.VisionStart`
(Muster `SleepFadeStart`), bei allen verbundenen Spielern zeitgleich, auch weit entfernt; Eingabe lokal gesperrt
(`DisableInput`), kein Überspringen im Slice, nach dem Ende alle wieder frei (Review-Fokus 3). Bild: HUD vollständig aus
(auch Zielpunkt, HUD-Vorgabe §1), Balken oben/unten je 8 % schwarz wie im Dialog (§8), Einblenden 1 s schwarz, Ausblenden
1,5 s aufhellen wie die Schlafblende (§14); die drei Fragmente aus `ST_Ash_Vision` erscheinen nacheinander unten Mitte
über dem unteren Balken in Cormorant Garamond 1,5 em, weiß mit Schatten, ohne Kasten, je 1 s ein- und ausgeblendet.
Danach HUD-Meldung (HUD-Vorgabe §1) „Neuer Eintrag im Tagebuch“. ESRPG: `WBP_AshVisionText` neu (Create-Liste Plan Teil 2
Task 3), keine ESRPG-Änderung.

## 19. Slice-Ende (Vorschlag 13)

| Zeitpunkt | Element | Inhalt |
|---|---|---|
| nach der Vision-Sequenz (Quest 8) | Welt | abgeblendet auf ~20 % Helligkeit, Unschärfe 3 px, Vignette; Musik bleibt |
| 0,5 s | Titel | „Ende des Slices“ gold, Oswald 2,4 em, gesperrt 0,3 em |
| 1 s | Siegel | Ring 9 % mit Siegel-Zeichen, Goldschein |
| 2 s | Text | drei Zeilen Cormorant Garamond 1,5 em, Schlüsselwörter gold: was die Gruppe getan hat (mit dem Ergebnis der Abstimmung: „laufen lassen“ oder „getötet“), was offen bleibt („Was dahinter liegt, kommt später. Das Tal bleibt euch offen.“), „Danke fürs Testen.“ |
| 3 s | Knöpfe | Rückmeldung geben (gold) · Weiterspielen · Hauptmenü; darunter klein „Rückmeldung öffnet die Testseite im Browser · Code ASH-07“ |

Verhalten: erscheint bei jedem Spieler lokal, sobald der Host die letzte Quest abschließt; Weiterspielen schließt den
Bildschirm, die Welt bleibt offen (Freies Spiel); Rückmeldung öffnet die Testseite (Artifact „Ash Testlauf Questkette“,
Plan Teil 2 Task 5 Schritt 8) im Browser und zeigt den Testlauf-Code für die Zuordnung; Hauptmenü wie in der Pause.
Der Abspann (Vorschlag 14) liegt später hinter „Credits“ im Hauptmenü und nennt Rollen und die Lizenzliste.

ESRPG: neues `WBP_AshSliceEnd` (bereits in der Create-Liste von Plan Teil 2, Paket 13, Task 6); Auslöser aus dem letzten
Quest-Task; Browser über `Launch URL`.

## 20. Offen (Stand 07.10., 12:30; Umsetzung: Plan Paket 13 `docs/archiv/vor-umps/superpowers/plans/2026-10-07-ash-interface-paket13.md`)

1. 3D-Vorschau der Spielfigur im Inventar (ESRPG-Charaktervorschau prüfen) oder Silhouette. → entschieden 08.10. (Paket 13): Silhouette im Inventar (`WBP_AshFigure`, Task 4) und Silhouette-Kacheln in der Figurwahl (Task 6); eine sichtbare 3D-Figur-Vorschau folgt (P1).
2. Karten-Aufdecken: Slice oder P1. → Plan Paket 13 (07.10.): P1.
3. Gamepad-Bedienung der Fenster (P2, aber Reiter und Listen jetzt schon steuerkreuz-tauglich planen).
4. Taste für das Fertigkeiten-Fenster (Vorschlag K) und Reihenfolge der Nachbar-Fenster in der Kopfzeile (Inventar · Fertigkeiten · Tagebuch · Zauberbuch · Karte) festlegen, sobald die Tastenbelegung insgesamt steht. → entschieden 07.10. (Fragen-Seite): kein Ring, keine Q/E-Fensterwechsel; Tab Inventar, K Fertigkeiten, J Tagebuch, M Karte; Zauberbuch als Inventar-Reiter; Reiter mit Q/E nur bei offenem Fenster (bestätigt 07.10.).
5. Grab-Restzeit nur anzeigen, wenn der ESRPG-Loot-Bag eine Lebensdauer hat.
6. Koop: Steam-Freundesliste mit Spielstatus (Advanced Sessions oder C++) und Einladungscode (Lobby-ID oder Steam-Overlay) im Koop-Spike klären.
7. Pause im Einzelspiel: Welt wirklich weiterlaufen lassen (wie Koop) oder anhalten? Vorschlag: weiterlaufen, damit beide Modi gleich wirken. → Plan Paket 13 Task 6: weiterlaufen.
8. Kamerafahrt fürs Hauptmenü (Level Sequence) oder Standbild. → Plan Paket 13 Task 6: Standbild im Slice (4K-Bild mit langsamer Drift), Kamerafahrt P1; Stelle: ~~Hang über dem Dorf, 19:30~~ → 23:45: Siegel-Konzeptbild statt Talbild (docs/concept-art).
9. Figurwahl (§15): Klassenliste oder Mesh-Index und die Klassenübergabe des Gastes (§18) im Bauplan Paket 13 bzw. im Koop-Spike festlegen. → Plan Paket 13 Task 6: zwei Klassen (`BP_AshPlayerCharacter`, `BP_AshPlayerCharacter_F`); die Übergabe des Gastes wird dort gemessen.
10. Ladebildschirm (ESRPG `UI_LoadingScreen`) und Chat (`UI_Chat`): nur Stil-Pass, kein eigener Entwurf. → erledigt 08.10. (Task 6): `WBP_AshLoadingScreen` (Kind `UI_LoadingScreen`) zeigt je Ladevorgang eines der drei Ladebilder (Wald, Archiv, Gebirge) und einen Tipp aus `ST_Ash_UI`, Stil-Pass per `BFL_AshUI.RestyleUserWidget`; angebunden über `BP_AshGameInstance.AddLoadingScreen`. `UI_Chat`: kein Umbau.
11. ~~Plan Teil 2 Task 5 nachziehen: `DT_Quests` gibt es in ESRPG nicht, dort `DT_AshQuestInfo` eintragen (§3).~~ erledigt 07.10.
12. `BP_AshGameInstance` als Kind der ESRPG-GameInstance für Verbindungsfehler (§18) in reference/esrpg-lehren.md aufnehmen. → Plan Paket 13 Task 6 Schritt 2 und 7. erledigt 08.10.: `BP_AshGameInstance` (Kind `BP_GameInstance`) mit `NetworkError`/`TravelError` → `LastNetError` → Kasten im Hauptmenü; Eintrag (DefaultEngine.ini) in `docs/reference/esrpg-lehren.md`.
13. Koop: Questliste und Tagebuch je Spieler oder gruppenweit synchron (Plan Teil 2 Task 5, §3).
14. Abstimm-Taste für Mitspieler (§8) mit der Gesamt-Tastenbelegung festlegen; bis dahin nur Knöpfe.
15. ~~Bauen (§10): Bau-Fenster ganz weg oder schlank?~~ entschieden 07.10.: kein Bau-Fenster, Setzen wie in ARK, Bauteile farblich abgesetzt.
