# Interface-Vorgabe Fenster (Stand 07.10.2026, 09:05)

Teil 1: Inventar, Tagebuch, Karte, Werkbank (06.10.). Teil 2: Fertigkeiten, Dialog und Abstimmung, Handel, Bauen, Kiste und Beute, Tod, Zauberbuch (07.10.).

Ergebnis der Fenster-Runde vom 06.10.2026 (Seite „Ash Interface Fenster“, https://claude.ai/artifact/SJYvvvErxzafDwsczdh5jy;
Urteile in `docs/analysis/2026-10-06-brainstorm-interface.md` §10, Vorbilder in `docs/reference/hud-vorbilder.md`).
Gehört zur HUD-Vorgabe `docs/proposals/2026-10-06-interface-vorgabe-hud.md`; Optik (Schriften, Farben, Leisten) gilt
von dort und wird hier nur ergänzt.

**Entschieden (S7even, 06.10. 23:18 und 23:40):** Inventar = Vorschlag 17 (Synthese Witcher 3 + Palworld), Karte = 19
(Witcher 3 + ARK), Werkbank = 20 (Witcher 3 + Enshrouded + Conan), Tagebuch = 18 (Witcher 3 + Enshrouded) **ohne den
Kartenausschnitt**, sonst unverändert.

Maße in % der Bildschirmbreite (bei 1920 px: 1 % = 19,2 px). Startwerte für den Feinschliff im Spiel.

## 1. Gemeinsame Regeln für alle Fenster

- **Rahmen:** Fenster füllen den Bildschirm, Rand 2,2 % oben/unten und 3 % seitlich. Dahinter die Spielwelt abgedunkelt
  (Helligkeit ~40 %) und unscharf, keine Vollfläche.
- **Kopfzeile** (Inventar, Tagebuch, Karte, Herstellen): links Gewicht „23 / 60“ und Münzen mit Symbol; Mitte der
  Fenstername in Oswald-Versalien (1,6 em) mit den Nachbar-Fenstern klein daneben („‹ Tagebuch · Inventar · Karte ›“);
  rechts Berufsname klein, Stufe groß, XP-Leiste 7 %, Schließkreuz. Reihenfolge der Nachbarn: Tagebuch ‹ Inventar › Karte,
  Wechsel mit Q/E; direkte Tasten I Inventar, J Tagebuch, M Karte; Herstellen öffnet an der Station mit E.
- **Flächen:** Kasten `rgba(10,10,12,.74)`, Linie `rgba(255,255,255,.14)`; gewählte Zeile/Zelle Goldrahmen `#D9A84A`;
  Hauptkästen mit Gold-Eckmarken (1,2 %); Kopfbalken in Kästen 1 px Linie unten, Titel Oswald 1,15 em Versalien.
- **Raster:** Zellen quadratisch, 5 bis 6 breit, Lücke 0,35 %; Zahl unten rechts, Haltbarkeit als dünner Strich im
  Platz; Qualität als Rahmenfarbe (einfach grau, gut grün `#8FC27A`, meisterhaft gold), Quest-Gegenstände gestrichelt gold.
- **Tooltip:** dunkler Kasten `rgba(6,6,8,.92)` mit Goldlinie, mindestens 16 % breit: Name (Oswald 1,25 em), Typ und
  Qualität klein, dann Zeilen Wert links, Zahl rechts.
- **Fußzeile:** Tastenhinweise rechts (Taste als Kästchen, Oswald), Esc schließt immer; in Fenstern nur Knöpfe, keine
  Tasten für Aktionen (ESRPG-Fenster schlucken Eingaben).
- **Texte:** Deutsch über String Tables, Felder mit Umbruch (Englisch ~30 % länger); Zahlen tabellarisch.
- **Figur:** vorerst Silhouette, Ziel ist die 3D-Vorschau der eigenen Spielfigur (ESRPG-Charaktervorschau prüfen).

## 2. Inventar (Vorschlag 17)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | volle Breite, 4,5 % hoch | wie §1 |
| Linke Spalte | 30 % breit | Kategorie-Symbole (Alles, Waffen, Rüstung, Nahrung, Material, Quest; Kästchen 2,6 %), Raster 5 breit × 4 Zeilen (Zellen ~5,6 %), darunter Knöpfe Fallenlassen · Wegwerfen · Sortieren, dann Gewichtsleiste mit „23 / 60“ |
| Mitte | 1fr (~36 %) | Figur mittig; Plätze links: Waffe, Werkzeug, Fernwaffe, Köcher; rechts: Kopf, Brust, Hände, Beine, Füße, Rucksack; Zellen 3,6 %, Beschriftung darunter in Versalien 0,6 em; Trinkschlauch zählt als Verbrauch, kein eigener Platz |
| Rechte Spalte | 22 % breit | Berufsabzeichen (Ring 3,6 % mit Stufe, Name, „nächste Stufe 40 %“), Leben- und Ausdauer-Leiste mit Zahl, Werteliste: Hunger, Durst, Wärme, Kälteschutz, Rüstung, Gewicht; Münzen unten rechts |
| Tooltip | neben der Zelle, überlappt das Raster | Steinaxt · Werkzeug · gut · Schaden, Fällen, Haltbarkeit, Gewicht |
| Fußzeile | rechts | E Benutzen · R Fallenlassen · F Sortieren · C Werte · Esc Zurück |

Abbildung auf ESRPG: `UI_Inventory` + `UI_Character` als Kind-Widgets (gleiche Logik, neue Anordnung), `UI_ItemSlot`
und `UI_ItemToolTip` als Kinder mit neuer Optik, Kategorien über `UI_CategorySelector`; Werteliste aus
`BPI_Player`-Gettern und `AC_AshTemperature`/`AC_AshWater`; Berufsabzeichen aus `AC_AshProfessions`.

## 3. Tagebuch (Vorschlag 18 ohne Kartenausschnitt)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | | „Tagebuch“, Nachbarn ‹ Karte · Tagebuch · Inventar › |
| Linke Spalte | 30 % breit | Questliste in Gruppen (Hauptquest, Siedlung, Nebenquests, Erledigt mit Zähler; später auch Orden, Erkundung, Hinweise, Notizen): Gruppenkopf gold in Versalien, Zeile mit Wappen-Symbol 2,2 %, Name, Ort klein, rechts die Rautenkette der Schritte (gefüllt = erledigt); gewählte Quest Goldrahmen; erledigte gedimmt mit Haken |
| Mittlere Spalte | 28 % breit | Kennzeile mit Siegel-Abzeichen (Ring 2,6 %) „Hauptquest · Kapitel 1 · Aktiv“; „Ziele“ mit Haken (erledigt, durchgestrichen) und offenem Goldring (aktuell fett); „Belohnung“ als eine Zeile mit Symbolen (Berufs-Erfahrung, Münzen); Knöpfe Verfolgen (gold gefüllt) · M Auf der Karte. **Kein Kartenausschnitt** (Beschluss 06.10.) |
| Rechte Spalte | Rest (~32 %) | Erzähltext: Titel gold in Versalien, Fließtext Cormorant Garamond 1,25 em, zwei bis drei Absätze, in der Stimme der Gruppe; Hinweise (Zettel, Aussagen) werden hier als Fundstücke ergänzt |
| Hintergrund | | drei bis vier blasse Zettel schräg verteilt (Zierde, 5 % Deckkraft) |
| Fußzeile | rechts | F Verfolgen · M Auf der Karte · Esc Zurück |

Fest: Questziel auf der Karte „ungefähr“ (Kreis, kein Pfeil), geteilter Fortschritt der Gruppe (Koop), Texte aus String
Tables. ESRPG: `UI_Journal`, `UI_ActiveQuest`, `UI_JournalNote` als Kinder; Rautenkette aus den Quest-Tasks; Abzeichen
und Belohnung aus `DT_Quests`.

## 4. Karte (Vorschlag 19)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | oben, über der Karte | wie §1, Nachbarn ‹ Inventar · Karte · Tagebuch › |
| Karte | Vollbild | Pergament in Grün-Sepia: Papier `#8F8A6E`, Wasser `#6E8783`, Wald `#6D7452`, Berge `#7C7562`, Wege hell gestrichelt `#D8CBA0`, Tinte `#2F2A20`; unerkundete Ränder als dunkle Vignette (12 % weich) |
| Marker | auf der Karte | Orte als Schild 2,6 × 3 % mit Goldsymbol und Name darunter; unbekannte Orte gedimmt mit „?“; Lager-Schild; Grab (= letzter Tod); Mitspieler grün mit Name; du als Pfeil; Questziel als gestrichelter Goldkreis 4 % („hier ungefähr“); eigene Marker als Pin |
| Infokasten | unten Mitte, min. 22 % breit | Ortsname Versalien + eine Zeile (Dienste, Hinweis) |
| Legende | unten links, 12 % breit | „Anzeigen“ mit Häkchen: Orte, Lager, Grab · letzter Tod, Mitspieler, Questziel, Eigene Marker |
| Unten rechts | | Maßstab „500 Schritt“ + Zoom, Tasten E Marker setzen · M Schließen |

Abbildung auf ESRPG: `UI_Map` + `BP_MapRenderActor` bleiben, Kartenbild wird durch ein handgezeichnetes Pergament
ersetzt (Textur), Marker über `UI_MapMark`-Kind; **Aufdecken durch Erkunden ist neu** (Maske speichern, Koop-Abgleich;
Aufwand mittel bis groß, Paket 13 oder P1); Minikarte bleibt aus (Beschluss 06.10.), Kompass im HUD.

## 5. Werkbank und Stationen (Vorschlag 20)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | | „Herstellen“, Nachbarn ‹ Reparieren · Lager › |
| Linke Spalte | 30 % | Rezepte in Gruppen (Werkzeug, Überleben, Waffen, Bau …) mit Gruppenkopf (Symbol + Versalien); Zeile: Symbolkasten 2,6 %, Name, Statuszeile grün „Alle Teile da“ oder rot „Leder fehlt 1“ / „Bauplan fehlt“, rechts Qualität; gewählt Goldrahmen |
| Mitte | 1fr | Bild 8 %, Name Versalien 1,3 em, Ressourcenzeilen (Symbolkasten, Name, „8 / 2“ grün oder rot), Dauer-Zeile, Knöpfe Enter Herstellen (gold gefüllt) · F Anheften (angeheftetes Rezept erscheint als HUD-Zeile), „Im Rucksack: 0“ |
| Rechte Spalte oben | 26 % | Wertekasten: Schaden, Fällen, Haltbarkeit, Gewicht; Berufsleiste „Holz und Bauhandwerk · Stufe 2 · 40 %“ |
| Rechte Spalte unten | 26 % | Stationskasten: Name + wer gerade dort arbeitet („Mara arbeitet hier“), Brennstoffleiste (nur Feuerstellen: Lagerfeuer, Ofen; Brennstoff und Brenndauer), Warteschlange 6 Plätze mit Fortschrittsstrich, Knöpfe Alle · 10 · Leeren |
| Fußzeile | rechts | Enter Herstellen · Tab Reparieren · Esc Zurück |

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
| Kopfzeile | | „Fertigkeiten“, Nachbarn ‹ Inventar · Fertigkeiten · Tagebuch › |
| Reiter | unter der Kopfzeile | „Fertigkeiten“ und „Berufe“ (Tab); beide Listen können auch untereinander auf einer Seite stehen, wenn der Platz reicht (Slice: 3 + 3 Zeilen, also eine Seite) |
| Liste | links, 1,3 Anteile | Zeile je Fertigkeit: Symbolkasten 2,6 %, Name, darunter klein der nächste Vorteil („Stufe 4: −10 % Ausdauerkosten“), Erfahrungsleiste 12 % × 0,6 % zur nächsten Stufe (Fertigkeiten gelb, Berufe grün), Stufe groß rechts (Oswald 1,4 em); gewählte Zeile Goldrahmen; Gruppenkopf „Berufe“ klein in Versalien |
| Karte | rechts, 1 Anteil, Gold-Eckmarken | Name (1,5 em), Zeile „Stufe 3 von 10 · 240 / 400 Erfahrung · wächst durch Treffer mit Nahkampfwaffen“, darunter alle Vorteile als Kästen: erreicht mit Haken, kommende mit Schloss und halb gedimmt; Text je Vorteil eine Zeile |
| Fußzeile | rechts | Tab Berufe · Esc Zurück |

Nichts ist klickbar außer Zeilen und Reitern: Fertigkeiten und Berufe wachsen durch Tun (Entscheidung 0002 und Crafting
Nr. 20/22). Werte: Fertigkeiten Stufen 1–10 (Nahkampf, Fernkampf, Überleben), Berufe Stufen 1–5 (Holz und Bauhandwerk,
Leder und Schneidern, Schmieden). Öffnen über das Pausemenü („Fertigkeiten“) und eine eigene Taste (Vorschlag K, offen).
Aufstiegs-Meldung bleibt die HUD-Zeile aus der HUD-Vorgabe.

ESRPG: eigenes `WBP_AshSkillsWindow` mit `WBP_AshSkillRow` (Plan Teil 2 Task 1 Schritt 4), Berufe-Zeilen aus
`AC_AshProfessions`, Vorteile aus `DT_AshSkillPerks`; ESRPG `UI_SkillTree` bleibt ungenutzt.

## 8. Dialog und Abstimmung (Vorschlag 4)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Balken | oben und unten je 8 % | schwarz, Kamera auf Gesprächspartner (ESRPG-Dialogkamera) |
| Untertitel | unten Mitte, bis 60 % breit, über dem unteren Balken | Sprechername in Gold fett, dann der Satz; weiß mit Schatten, ohne Kasten |
| Antworten | unten rechts, 6 % vom Rand | bis 6 Zeilen, nummeriert 1–6 (Tasten wie ESRPG `Hotbar1–6`), die gewählte in Gold mit Pfeil, die anderen gedämpft; Antworten, die eine Abstimmung auslösen, tragen das Etikett „Abstimmung“; Antworten mit Bedingung (Fertigkeit, Gegenstand) tragen die Bedingung klein in Versalien |
| Zeitbalken | links neben den Antworten | „Zeit zu entscheiden“ nur bei Antworten mit Zeitlimit; im Slice nur die Abstimmung selbst (60 s) |
| Abstimmungskasten | oben rechts, 3 % vom Rand, min. 20 % breit, Gold-Eckmarken | Titel „Abstimmung“ + „einstimmig“, die Frage, Zeile je verbundenem Spieler mit Symbol, Name und Status (dafür grün, dagegen rot, wartet grau), Sanduhr mit Leiste und „noch 42 s“, Hinweis „Ohne Einigung bleibt die Frage offen, der Dialog lässt sich wiederholen.“ |

Regeln aus Spec §Quests: einer schlägt vor, alle verbundenen Spieler müssen zustimmen, Ablehnung oder Zeitablauf = offen,
Dialog wiederholbar; ein Spieler, der während der Abstimmung beitritt, sieht den Kasten mit Restzeit (Plan Teil 2,
Review-Fokus 5). Die Spieler stimmen im Kasten mit den Tasten 1 (dafür) und 2 (dagegen) oder per Knopf ab; wer den
Dialog führt, hat bereits mit seiner Antwort gestimmt.

ESRPG: `UI_Dialogue` und `UI_DialogueReply` als Kinder (Balken, Schrift, Goldpfeil), `WBP_AshVote` neu (Plan Teil 2
Task 5 Schritt 3), Bedingungs-Etiketten aus `BP_AshDialogue_Base.CheckConditions`.

## 9. Handel (Vorschlag 7)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Kopfzeile | | „Handel“, Nachbarn ‹ Inventar · Handel · Tagebuch › |
| Links | 1 Anteil, ab 4 % Rand | deine Kategorie-Symbole und dein Raster 5 breit (wie Inventar) |
| Rechts | 1 Anteil, Kasten mit Gold-Eckmarken | Kopf: Münzen des Händlers links, Name und Rolle rechts („Albrecht · Händler“); Raster 5 breit mit seinen Waren |
| Tooltip | an der Zelle | Name, Typ und Qualität, „Verkauf 13 (182)“ (du bekommst 13, Wert 182) bzw. „Preis 18“, Gewicht, Haltbarkeit |
| Fußzeile | rechts | Leer Verkaufen · Enter Kaufen · F Sortieren · Esc Zurück; Stapel über „Wie viele?“-Schieber in der Mitte (aus Vorschlag 9) |

Kein Feilschen im Slice, kein Händler-Ruf; beides bekommt später Platz in der Kopfzeile des Händlerkastens.

ESRPG: `UI_TradeList`, `UI_TradingItem`, `UI_SelectedTradingItemInfo` als Kinder; Preise aus `BP_TradeComponent`.

## 10. Bauen (Vorschlag 10)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Fenster | über der Welt, Rand 8 % seitlich, 2,6 % oben/unten, Welt leicht abgedunkelt | das Geisterteil bleibt hinter dem Fenster sichtbar |
| Reiter | oben | Bauteile (Q) · Stationen · Einrichtung (E); Wechsel mit Q/E |
| Werkstoffe | links, 14 % | Textliste mit Symbol: Holz, Stein, Lehm, Flagge; gewählt Goldbalken links |
| Raster | Mitte | Zellen 4 breit, Symbol des Teils, Zähler unten rechts „wie oft baubar“; nicht baubare gedimmt; gewählt Goldrahmen |
| Detail | rechts, 20 % | Name, „Benötigt“ als Zeilen (Symbolkasten, Name, „12 / 4“ grün oder rot), Beschreibung zwei Sätze, „Baubar: 3 ×“ |
| Fußzeile | | links Flaggen-Hinweis mit Symbol („Ohne Flagge nur Bettrolle und Lagerfeuer“), rechts Leer Wählen · R Drehen · F Schließen |

Nach dem Wählen schließt das Fenster, das Teil hängt am Zielpunkt (ESRPG-Platzierung mit Einrasten); Drehen und Setzen
wie heute. Die Flaggen-Regel aus der Land-Claim-Entscheidung: Bauen überall nur im Umkreis einer eigenen Flagge,
Bettrolle und Lagerfeuer ausgenommen; außerhalb zeigt das Fenster nur diese zwei Teile aktiv.

ESRPG: `UI_BuildingMenu` und `UI_BuildingMenuSegment` als Kinder (Reiter = Segmente, Werkstoffe = neue Filterliste),
Zähler aus `BP_BuildingComponent`/Inventar, Flaggen-Prüfung aus dem umgebauten Totem.

## 11. Kiste und Beute (Vorschlag 13)

| Bereich | Position / Größe | Inhalt |
|---|---|---|
| Links | 1 Anteil, Gold-Eckmarken | „Rucksack“ mit Gewicht, Raster 5 breit, unten „Alles einlagern“, „Sortieren“ |
| Mitte | 3 % | Tauschknopf (Sechseck mit Pfeil): Stapel zwischen beiden Seiten |
| Rechts | 1 Anteil, Gold-Eckmarken | Name des Behälters („Truhe“, „Bandit“, „Dein Grab · am Fluss“), Raster 5 breit, unten „Alles nehmen“ (gold) |
| Grab | rechter Kasten | Zellen des Inventars, dann die Schnellleistenplätze mit ihrer Nummer oben links, damit die Leiste nach dem Aufheben wieder stimmt; Kopfzeile „Inventar + Schnellleiste“ und, falls es eine gibt, die Restzeit des Grabs |

Alle Behälter (Truhe, Fass, Leiche, Grab, Stationslager) nutzen dasselbe Fenster. Schnellplündern neben dem Zielpunkt
(Vorschlag 14, „geht so“) bleibt eine spätere Ergänzung für Büsche und kleine Beute.

ESRPG: `UI_LootContainer` + `UI_Inventory` als Kinder („Take All“ vorhanden), Grab = ESRPG Loot-Bag mit Inventar und
Schnellleiste (Spec: angelegte Ausrüstung bleibt am Spieler); Loot-Bag-Lebensdauer prüfen, bevor eine Restzeit angezeigt wird.

## 12. Tod (Vorschlag 16 mit Knopf aus 17)

| Zeitpunkt | Element | Inhalt |
|---|---|---|
| 0 s | Band | dunkles Band über die volle Breite, 14 % hoch, Oberkante bei 34 %; Welt steht still und wird entsättigt |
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
| Kopfzeile | | „Zauberbuch“, Nachbarn ‹ Tagebuch · Zauberbuch · Karte › |
| Liste | links, 40 % | Spalten Zauber · Stufe · Welt-Mana · Dauer; Gruppen „Heilen und Schützen“, „Elementar“, „Natur“ in Gold; gefundene Zauber mit Siegel-Symbol, nicht gefundene als gedimmte Zeile mit Schloss und „unbekannt“ (Zahl der Plätze zeigt, dass es mehr gibt) |
| Karte | rechts, mittig, Gold-Eckmarken, min. 24 % breit | Siegelzeichen im Ring (7 %), Name, Text zwei Sätze (Welt-Mana aus der Umgebung, in mana-armen Gegenden schwächer), Tabelle Stufe · Welt-Mana · Wirkung · Gefunden, Knopf „Auf Platz 6 legen“ |
| Fußzeile | rechts | Q Mana-Sicht · Esc Zurück |

Slice: nur Heilung (Welt-Mana 20, +30 Leben über 3 s, Fund in der Ruine); die Liste wächst durch Funde (Spec: Zauber
nur aus Artefakten und Ruinen). Die Buchform (Vorschlag 20) bleibt als Idee für das Tagebuch-Kapitel „Orden“.

ESRPG: `UI_SpellBook`, `UI_AbilityItemSlot`, `UI_AbilityItemToolTip` als Kinder; Mana-Werte aus der umgedeuteten
ESRPG-Manaleiste (Welt-Mana, Plan Teil 2 Task 3).

## 14. Offen

1. 3D-Vorschau der Spielfigur im Inventar (ESRPG-Charaktervorschau prüfen) oder Silhouette.
2. Karten-Aufdecken: Slice oder P1.
3. Gamepad-Bedienung der Fenster (P2, aber Reiter und Listen jetzt schon steuerkreuz-tauglich planen).
4. Taste für das Fertigkeiten-Fenster (Vorschlag K) und Reihenfolge der Nachbar-Fenster in der Kopfzeile (Inventar · Fertigkeiten · Tagebuch · Zauberbuch · Karte) festlegen, sobald die Tastenbelegung insgesamt steht.
5. Grab-Restzeit nur anzeigen, wenn der ESRPG-Loot-Bag eine Lebensdauer hat.
6. Noch ohne Vorgabe: Hauptmenü, Pause, Einstellungen (mit HUD-Dichte und Sichtfeld), Koop beitreten, Slice-Ende-Bildschirm (eigene Runde).
