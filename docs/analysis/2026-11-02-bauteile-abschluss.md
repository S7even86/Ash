# Bericht: Bauteile House Forge (Kapitel 6, Stand 02.11.)

Der Teil Bauteile ist gebaut, alle Prüfungen sind grün. Offen ist der Handtest der [Seite Bauteile](https://claude.ai/artifact/SnkaqbGNpuwCwb2HYZbRQR). Erst danach gilt der Teil laut Plan als fertig.

## Gebaut
- Entwurf, Bildbogen, Plan: 261012a0c, 498661dfa, cd146b7e3.
- Modelle nach Ash, Symbole, Klassen, Tabellen: f45101320, 0f07e1edc, 1129da1db, 7982f5cae, 443286434, fbf4ec1fb. Heute 125 Teile in 61 Klassen (Stroh 47, Holz 39, Stein 39).
- Erste Play-Prüfungen: 44894305c (aufwerten, koop), dc386d7d4 (Rückgabe), f1b2ebcc0 (setzen).
- Handtest-Funde 28.10.: d192cc5de (Wand über Eck), a2609ffac, 4c2944a9c, edd57a190, ef3310c1e, 4a0b1f9fd (Treppen), 29141c266 (Decke als Balkon), 70a1b7f5e (Einsturz gibt zurück).
- Fehlerliste 01.11.: fc225870e (Säule, Dach die Schräge entlang, Bauvorschau als Farbschicht), 2d14a0f5b, 89392f441.
- Läden und Stall-Türen mit E: Entwurf eee5eb266, Bau 49a3b78fd.
- Handtest Einrasten 02.11.: f72eb9ecf (Dachende Variante 2 gestrichen, Haare vor der Vorschau, Namen der Schnellleiste).
- Gegenlese 02.11.: d55ad974a (siehe unten).
- Löschen 02.11. nach Ja von S7even: `BP_AshBuild_RoofEnd_L2`, `_R2` und sechs Symbole von der Platte; danach `klassen`, `tabelle`, `check_build_items`, `hausteile_plan.py --pruefen` PASSED, 61 Klassen wie im Plan.

## Geprüft
Alle Läufe am 02.11. nach der letzten Änderung, jeder einzeln, Editor-Play auf `L_AshTests_V2`.

| Plan | Prüfung | Ergebnis |
|---|---|---|
| Aufgabe 4 | `check_hausteile.py klassen` (je betroffene Form) | PASSED |
| Aufgabe 6 | `tabelle` (neu: Berufe-Bauteil), `check_build_items`, `check_recipe_info`, `check_disabled`, `check_windows` | PASSED |
| Aufgabe 7 | `check_build_refund` | PASSED |
| Aufgabe 8 | `setzen`, `decke`, `zielen`, `einrasten`, `leiste`, `kisten` | PASSED |
| Aufgabe 8 | neu `kette Prim`, `kette Holz`, `kette Stein`: Fundament, Wand, Decke, Dach, je Andockart ein Teil, Abriss, alle Zutaten zurück | PASSED |
| Aufgabe 8 | neu `formen <Stufe> 1/2` und `2/2`: alle 125 Teile setzbar, richtiges Modell, der Halter findet sie als Nachbarn | PASSED |
| Aufgabe 8 | `aufwerten` (neu: Haltbarkeit, Kosten verbraucht), neu `rueckgabe` (Aufheben und Zerstören aufgewerteter Stein-Wände, Aufheben mit Einsturz) | PASSED |
| Aufgabe 8 | `koop`, neu `koopbau` (Wirt baut im Play, Gast zeigt Modell und Korrektur) | PASSED |
| Aufgabe 8 | neu `laden`: Speichern und Laden mitten im Spiel, abgerissene Decke kommt zurück, aufgewertete Wand bleibt Stein, Weiterbauen und Abriss gehen, Läden stehen zu und gehen mit E auf | PASSED |
| Läden | `check_laden.py` `bau` (neu: Rücken zum Laden), `karte 0` (neu: Winkel beim Gast nach dem Aufwerten), `karte 4`, neu `weg stein`, `stall tuer` (neu: Hinweis) | PASSED |

**Leistung (Plan Aufgabe 9):** `leistung Holz` und `leistung Stein`, Haus aus 3 × 3 Fundamenten mit zwei Geschossen (51 Teile), aus 10 m gemessen wie `check_fps.py`.

| Stufe | ohne Haus | mit Haus | langsamste 5 % mit Haus |
|---|---|---|---|
| Holz | 47 Bilder/s | 45 | 39 |
| Stein | 48 Bilder/s | 46 | 39 |

Ein volles Haus kostet also rund 1 ms je Bild. Die Zielmarke 60 verfehlt schon die Testkarte im Editor-Play ohne Haus. Über das gepackte Spiel sagt die Messung nichts.

**Nicht geprüft:**
- Die Fenster-Gruppen (`WBP_AshHUD.GroupOf`) prüft nur Handtest Punkt 17. Der Plan wollte sie in `tabelle`, `GroupOf` braucht aber das Rezept als Struktur aus dem Spiel.
- Haltbarkeit nach dem Laden nur am vollen Wert. ESRPG-Schaden geht über eine Schnittstelle mit Blueprint-Enum, die Python nicht übergibt, und `Durability` lässt sich an Instanzen nicht setzen.
- Speichern und Laden über das Hauptmenü: Handtest Punkt 13.
- Ein Gast, der später beitritt: nur über denselben Weg wie das Zurückkommen aus 150 m, dazu Handtest Punkt 19.
- `check_hud.py` bleibt rot, aus Gründen außerhalb dieses Kapitels: Bogen-Fehler im Protokoll (`AshArrowFate`), einmal Hunger-Ring 0,997 statt 0,2, beim Lauf davor nicht. Taste T und die Kette hinter dem entfernten Aufruf in `SlowTick` gehen.

## Entscheidungen
- S7even: Stufen Stroh, Holz, Stein, alle Teile, nur Bauteile (Flagge, Speichern, Koop-Laden sind ein eigenes Kapitel), Weg A über ESRPG-Bauen. Treppe auch außen, Decke als Balkon mit 2 Feldern geradeaus und 1 schräg, Einsturz gibt zurück wie Zerstören, je Stufe eine Test-Kiste, Steinbau an der Steinmetzbank, Läden einzeln mit E, Dachende Variante 2 gestrichen.
- Von Claude gesetzt, noch nicht bestätigt:
  - Der Griff der Läden blockiert auch die Kamera.
  - Der Überstand ignoriert Decke und Zaun-Typ (dazu zählt das Dachende).
  - Strohbüschel gehen auch auf die Wiese.
  - Am selben Dachrand geht nur Dachende oder Dachecke, das bleibt so (Frage in Handtest Punkt 4).
  - Unsichtbare Box `AshNachbarBox` am Überstand und an den langen Treppen.

## Gelernt
- ESRPG sucht beim Abriss Nachbarn nur in einer Box um die Grenzen des Halters. Ob ein Teil mitfällt, hängt damit vom Modell ab, nicht vom Andockpunkt. Darum prüft `formen` je Form `GetSnappedObjects`.
- `CheckBuildStatus` braucht bei Tür und Fenster das Ziel, sonst ist die Vorschau immer gesperrt.
- `setup_crafting.py` gehört zum Streichen einer Form. Ablauf jetzt in Anleitung §58.
- Die Prüfungen liefen fast nur in Holz. Erst die Schleife je Stufe und je Form fand die Stroh- und Treppen-Fehler.
- Der Plan verlangte Prüfungen, die es nie gab (`laden`, `rueckgabe`). Die Unterlagen führten nur „Laden offen“. Vor „fertig“ also den Abschnitt Abschluss des Plans Punkt für Punkt gegen den Code lesen.
- Läuft der Editor seit vor dem Streichen, sind die gestrichenen Pakete noch geladen. Darum `delete_asset` im Editor, `git rm` trägt danach nur noch den Index nach.

## Fehler
- Ich habe `f72eb9ecf` ohne `setup_crafting.py` committet. Bei Holz 2 lernte der Spieler zwei tote Rezepte an der Steinmetzbank. Die unabhängige Gegenlese fand es, seit `d55ad974a` behoben.
- Ich habe dem Koordinator gemeldet, auf der Seite Bauteile warteten nur die Punkte 6, 19, 20 bis 22. Tatsächlich hatte die ganze Seite kein Urteil. Berichtigt in Reihenfolge und STAND.
- Die Handtest-Seite schickte Stein-Teile an die Werkbank und behauptete, mitfallende Teile gäben nichts zurück. Beides stimmte seit Tagen nicht mehr, S7even hätte ein richtiges Spiel als falsch gewertet.
- Der Erzeuger `add_hud.mjs` schreibt die alte Schnellleiste zurück. Das ist nicht behoben, aber jetzt am Skript und in `Tools/README-ui-skripte.md` vermerkt.
- `check_hud.py` drückte seit dem 19.10. die falsche Licht-Taste (F statt T); berichtigt.

## Offen
- **Handtest** [Bauteile](https://claude.ai/artifact/SnkaqbGNpuwCwb2HYZbRQR), alle 23 Punkte ([Liste](../tests/2026-10-28-bauteile-handtest.md)), [Tiere](https://claude.ai/artifact/Dj2VWvMnN6n1fDRyn7Tezx) Punkt 16. Danach Kapitel 6 in STAND und ROADMAP schließen und „Fertig“ aufräumen.
- Bauvorschau: Schatten, Rückseite, Puppe und Pflanzen sind nur aus Dateien abgeleitet, Urteil in Handtest Punkt 23.
- Englische Hinweise „Open“ und „Close“ wirken nach dem nächsten Editor-Neustart.
- Kapitel 17 Flagge, Speichern, Koop-Laden (Plan 10.10.) ist noch nicht begonnen.
