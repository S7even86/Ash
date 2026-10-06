# Interface-Vorgabe Fenster: Inventar, Tagebuch, Karte, Werkbank (Stand 06.10.2026, 23:30)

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

## 6. Offen

1. 3D-Vorschau der Spielfigur im Inventar (ESRPG-Charaktervorschau prüfen) oder Silhouette.
2. Karten-Aufdecken: Slice oder P1.
3. Gamepad-Bedienung der Fenster (P2, aber Reiter und Listen jetzt schon steuerkreuz-tauglich planen).
4. Berufe- und Fertigkeiten-Fenster (Crafting Task 11/12, Paket 9) nach §1 und dem Werkbank-Muster bauen.
