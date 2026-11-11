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
- Handtest Bauteile 02.11., Urteile von S7even zu den Punkten 2, 3, 5:
  - Punkt 2: Treppe rastet an der Decke nach unten ein (je Seite ein Feld davor, oben bündig, auch am Dreieck) und am unteren Ende jeder Treppe, in allen Treppenformen. Andockpunkte der Treppen folgen dem Hammer. Neu `Tools/archiv-altes-ash/setup_treppe_decke.py`.
  - Punkt 3: Weidezaun Stein, Weidetor Stein, Zaunpfosten Stein standen auf Holz 1 in der Liste der Steinmetzbank, jetzt Holz 2 wie der übrige Steinbau. Zaunpfosten Holz und Stein zeigen den Pfeiler.
  - Punkt 5: Tür öffnet nach innen wie in den Fertighäusern, Mausrad und Hammer (auf Tür oder Rahmen) drehen sie samt Rahmen. Neu `Tools/archiv-altes-ash/setup_tuer_drehen.py`.
- Handtest Bauteile 03.11. (Auftrag über den Koordinator, Commit „Handtest Bauteile 03.11.: …“). Ursache je Punkt:
  - Punkt 2: Treppen hatten oben keinen Andockpunkt, darum rastete keine zweite darauf. Neu oben an jeder Treppe, 3 cm höher als bündig (sonst halten sich zwei Treppen gegenseitig). Am Übergang blieb mit der 41°-Lauframpe ein Absatz von 37 cm, jetzt 44,5° und 2 cm.
  - Punkt 4: Die Dachecke außen hatte keine Punkte für den Überstand, und ESRPG zählt ein Dach (auch die Ecke) nicht als Halter. Neu zwei Punkte unter den Traufen, Halt über `AshUeberstandHalt`. Das Dreiecksdach drehte am Dach nicht mit dem Mausrad (ESRPG dreht dort nicht), jetzt in 90-Grad-Schritten.
  - Punkt 5: Mausrad, Setzen von hinten und Hammer drehten den ganzen Rahmen. Jetzt wechselt nur die Tür die Seite (`AshGedreht` im ESRPG-Rahmen, RepNotify für Gäste).
  - Punkt 7: Die vier Kopfband-Punkte lagen an derselben Stelle, ESRPG nimmt bei Gleichstand immer den ersten. Jetzt je 1 cm in Richtung des Kopfbands versetzt.
  - Punkt 8: Strohbüschel (Entscheidung S7even) aus Rezepten, Kisten, Herstellen-Fenster, Berufe-Bauteil und Plan genommen; Klassen und Symbole liegen noch auf der Platte (Löschliste).
  - Punkt 15: neuer Punkt unter jeder Wand, 3 cm tiefer.
  - Punkt 16: Rampenpunkte an beiden Wandseiten oben, an allen Seiten von Decke und Dreieck-Decke, oben an jeder Rampe. ESRPG-Rampen verlangen Bodenkontakt, darum auch hier `AshUeberstandHalt`.
  - Prüfungen: `klassen`, `tabelle`, `check_build_items`, `check_crafting_lists`, `hausteile_plan.py --pruefen`, Kreis-Rechnung PASSED; Play `tuer Holz`, `andock Holz`, `treppe2 Holz` PASSED.
- Punkt 13 Kisten nach dem Laden (03.11.): Belegt im Play, 0 von 36 Kisten behielten ihre Liste, alle standen nach dem Laden auf `Container_Crate_1`. Ursache und Weg in `docs/reference/esrpg-lehren.md` (BP_Container_Base). Danach `kistenladen` (36 von 36, geöffnete Kiste mit gleichem Inhalt, ungeöffnete füllt sich aus der eigenen Liste), `laden Holz`, `kette Holz` PASSED.
- Zweiter Nachtest 03.11. (S7even: n2, n4, n5, n8, n13 passen). Ursachen:
  - Punkt 7: Nur ein Kopfband je Pfeiler, weil die Prüffelder zweier Kopfbänder im Pfeiler übereinander lagen; jetzt beginnen sie 25 cm außen. Die Lücke zwischen zwei Kopfbändern (Pfeiler 3 m auseinander, Kopfband 1,08 m) schließen neue Balken; Kopfbänder auf ganze Meter verkleinert.
  - Punkt 15: Wand unter Wand war rot, weil ESRPG für alle Teile außer Fundamenten Gelände im Prüffeld sperrt (`CheckBuildStatus`). Neu `AshPlatzGelaende`: Gelände ja, Fundament nein. Wand seitlich hatte keinen Andockpunkt.
  - Punkt 16: Ganze Rampe 311 cm auf 300 cm = 46°, die Figur läuft bis 44,8°. ESRPG-Rampen haben nur Punkte an Fundament-Kanten und dreht sie nicht mit dem Mausrad; die halbe Rampe nutzte die Punkte der ganzen (lag dann zu hoch). Beim Fundament hieß das geerbte Bauteil schon `RampSocket1`, ein neuer Punkt hätte den ESRPG-Kantenpunkt überschrieben.
  - Punkt 4: Dachecken hatten nur Punkte am Dach.
  - Prüfung `nachtest Prim|Holz|Stein` (jedes Teil mit voller Vorschau, FinishBuild, Lage, Lauftest), `formen Holz 1/2, 2/2`, `andock Holz` PASSED.
- Nach dem zweiten Nachtest (03.11. nachmittags, S7even: Kopfband und Balken passen optisch nicht, zu viele Teile): Kopfbänder und Pfeiler Variante 2 gestrichen (`Tools/ash_tables/kopfband_weg.py`, Listen neu eingespielt), Pfeiler bleibt der 3-m-Teil, Balken 1/2/3 m bleiben. Prüfung `pfosten Prim|Holz|Stein` setzt an jedem Andockpunkt jedes Kind (Holz 79 Schritte), dazu klassen, tabelle, check_build_items, check_crafting_lists, check_build_refund, saveids PASSED.
- Nachtest Pfosten (03.11. abends): Wooden Beam 3 m gestrichen (doppelt). Fuge an Stößen: Balken lagen genau 0 bis Länge, die unregelmäßigen Enden des Pfosten-Modells stießen stumpf aneinander; jetzt 5 cm Überstand je Ende. Balken auf Fundament rot: Fundamente boten nur Pfeiler-Punkte an. Neu Punkte unten an Fundamentkante und Pfostenfuß, an Wänden.
- Nachtest weniger Punkte (03.11. spätabends): r7 und m16 falsch. Ursachen: Punkte unten an der Fundamentkante und am Fuß der Pfosten führten nach außen auf den Boden; zu viele Punkte an Balkenenden; gekürzte Listen ließen alte Andockpunkte stehen, weil `setup_hausteile.py` keine entfernte (jetzt behoben). Rampe an Rampe scheiterte über dem Fundament am Prüffeld. Stütze an der Wandfläche fand die Wand nicht (Nachbarsuche ±5 cm). Englische Namen fehlten im Wörterbuch.

## Geprüft
Alle Läufe am 02.11., jeder einzeln, Editor-Play auf `L_AshTests_V2`. Nach dem letzten Umbau liefen `klassen`, `treppe Holz`, `treppe2 Holz`, `decke`, `setzen`, `zielen`, `kette Holz`. Alle übrigen Einträge, auch `treppe` Stein und Stroh, `tuer`, `laden`, `koopbau`, stammen vom Stand davor; die Tür-Klassen hat der letzte Umbau nicht berührt.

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
| Punkt 2 | neu `treppe Holz`, `treppe Stein`, `treppe Prim`: Zielen von oben auf Deckenrand und Deckenmitte, von unten auf eine Treppe, jede Treppenform an Decke und Treppe, auch am Dreieck, oben bündig, Hammer dreht die Treppe und der Fuß folgt, Wand weg: Decke und alle Treppen fallen. Neu `treppe2 Holz`: gerade Treppe über zwei Geschosse und Decke an hängender Treppe, Wand weg und Nachbarfundament weg: alles fällt. `decke` (neu): Fundament weg: stehende Treppe und Decke darauf fallen | PASSED |
| Punkt 3 | neu `steinbank`, `steinbank leer`: auf Holz 1 nicht gelernt und Liste leer, ab Holz 2 gelernt, Kontrollbild des Fensters; `tabelle`, `check_recipe_info`, `check_crafting_lists` | PASSED |
| Punkt 5 | neu `tuer Holz`, `tuer Stein bogen`, `tuer Prim`, `tuer Holz bogen koop`: zu in der Öffnung, offen nach innen, Mausrad-Wert stellt die Vorschau auf die andere Seite, Hammer auf Tür und Rahmen und gedreht setzen drehen den Rahmen, Wand darauf bleibt stehen, offene Tür beim erneuten Anhängen dreht nichts, Gast sieht dieselbe Lage | PASSED |
| Rückwärts | `decke`, `laden` (neu: gedrehte Tür bleibt nach dem Laden), `kette Holz`, `koopbau`, `setzen`, `zielen` | PASSED |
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
- Das echte Mausrad und das echte Hammer-Menü beim Drehen der Tür: Python setzt den Rad-Wert nicht, die Prüfung ruft `GetSnapTransform` mit dem Wert und `TryRotate` direkt auf. Dazu Handtest Punkt 5.
- `check_hud.py` bleibt rot, aus Gründen außerhalb dieses Kapitels: Bogen-Fehler im Protokoll (`AshArrowFate`), einmal Hunger-Ring 0,997 statt 0,2, beim Lauf davor nicht. Taste T und die Kette hinter dem entfernten Aufruf in `SlowTick` gehen.

## Entscheidungen
- S7even: Stufen Stroh, Holz, Stein, alle Teile, nur Bauteile (Flagge, Speichern, Koop-Laden sind ein eigenes Kapitel), Weg A über ESRPG-Bauen. Treppe auch außen, Decke als Balkon mit 2 Feldern geradeaus und 1 schräg, Einsturz gibt zurück wie Zerstören, je Stufe eine Test-Kiste, Steinbau an der Steinmetzbank, Läden einzeln mit E, Dachende Variante 2 gestrichen.
- Von Claude gesetzt, noch nicht bestätigt:
  - Der Griff der Läden blockiert auch die Kamera.
  - Der Überstand ignoriert Decke und Zaun-Typ (dazu zählt das Dachende).
  - Strohbüschel gehen auch auf die Wiese.
  - Am selben Dachrand geht nur Dachende oder Dachecke, das bleibt so (Frage in Handtest Punkt 4).
  - Unsichtbare Box `AshNachbarBox` am Überstand und an den langen Treppen.
  - Treppe auf der Decke: Ab rund 70 cm von der Mitte gilt der Rand (Treppe hängt nach unten), näher an der Mitte steht sie auf der Decke.
  - Die Hängepunkte der ganzen, doppelten und langen Treppe liegen 3 cm tiefer als bündig (bei Holz liegt die Stufenkante dann fast genau auf der Decke), die Fußpunkte 3 cm höher.
  - Gedreht wird die Tür samt Rahmen. Das Rahmen-Modell wechselt dabei die Seite, die Modelle sind bis 7 cm unsymmetrisch.
  - Die Weide-Teile aus Holz haben denselben Symbolfehler, darum auch dort: Zaunpfosten zeigt den Pfeiler.

## Gelernt
- `setup_hausteile.py` nennt Andockpunkte `<Dock><n>`. Gibt es ein geerbtes Bauteil gleichen Namens (Fundament `RampSocket1`–`4`), übernimmt es dieses: geerbte Punkte darum vorn in die `ANDOCK`-Liste schreiben.
- ESRPG-Laden: Karten-Actors ohne eigene negative SaveID (Init-Knopf am `BP_LevelUpdater`) werden zerstört und aus Klasse und Lage neu erzeugt; alles, was nur am Actor eingestellt ist, fällt auf den Klassen-Standard. `GetFormattedVariables_BPI` ist rein, `Array|Add` darin läuft nie; zweiten Eingang am `MakeArray` mit `add_node_pin` bauen.
- Blueprint-Sprache: Eine RepNotify-Variable setzt man mit `Variables|Default|Set<Name>`; zurückgelesen heißt der Knoten `|SetwithNotify<Name>` und ruft OnRep auch beim Server. Ein eigener Aufruf `CallFunction|OnRep_…` lässt sich nicht schreiben.
- `setup_hausteile.py` legt Andockpunkte an, entfernt aber keine. Wird eine Liste in `ANDOCK` kürzer, bleiben die übrigen Bauteile als Andockpunkte stehen.
- ESRPG-Rampen prüfen Bodenkontakt; in der Luft brauchen sie einen eigenen Halt.
- ESRPG sucht beim Abriss Nachbarn nur in einer Box um die Grenzen des Halters. Ob ein Teil mitfällt, hängt damit vom Modell ab, nicht vom Andockpunkt. Darum prüft `formen` je Form `GetSnappedObjects`.
- `CheckBuildStatus` braucht bei Tür und Fenster das Ziel, sonst ist die Vorschau immer gesperrt.
- `setup_crafting.py` gehört zum Streichen einer Form. Ablauf jetzt in Anleitung §58.
- Die Prüfungen liefen fast nur in Holz. Erst die Schleife je Stufe und je Form fand die Stroh- und Treppen-Fehler.
- Der Plan verlangte Prüfungen, die es nie gab (`laden`, `rueckgabe`). Die Unterlagen führten nur „Laden offen“. Vor „fertig“ also den Abschnitt Abschluss des Plans Punkt für Punkt gegen den Code lesen.
- Läuft der Editor seit vor dem Streichen, sind die gestrichenen Pakete noch geladen. Darum `delete_asset` im Editor, `git rm` trägt danach nur noch den Index nach.
- Tür „falsch herum“ war kein Fehler der Tür: Alle Wandsockel an Fundament und Decke setzen die Wandfamilie mit +y nach außen, in den sechs Fertighäusern zeigt die Türseite des Rahmens immer zur Hausmitte. Die Messung kam aus `houseforge_haeuser.json`.
- Eine neue Andockstelle ändert auch die Stütz-Logik, denn ESRPG und die Ash-Decke entscheiden nur über die Lage: Eine Treppe an der Decke und eine Decke auf einer Treppe liegen sonst an denselben Punkten und halten sich gegenseitig. Einzelfälle prüfen reicht nicht: Erst eine Rechnung über alle kleinen Bauten zeigt, ob noch ein Kreis übrig ist. Sie läuft ohne Editor und meldet als Gegenprobe die Kreise des Stands 35882fb0f.
- ESRPG `DestroyBuildComponents` löscht nur Primitive, Andockpunkte bleiben im gebauten Teil. `CreateSocketTransforms` läuft aber nur in BeginPlay, gedrehte Teile behalten alte Punkte. An Treppen darum frisch aus den Bauteilen; das behebt auch Geländer und Decke an einer gedrehten Treppe.

## Fehler
- Ich habe `f72eb9ecf` ohne `setup_crafting.py` committet. Bei Holz 2 lernte der Spieler zwei tote Rezepte an der Steinmetzbank. Die unabhängige Gegenlese fand es, seit `d55ad974a` behoben.
- Ich habe dem Koordinator gemeldet, auf der Seite Bauteile warteten nur die Punkte 6, 19, 20 bis 22. Tatsächlich hatte die ganze Seite kein Urteil. Berichtigt in Reihenfolge und STAND.
- Die Handtest-Seite schickte Stein-Teile an die Werkbank und behauptete, mitfallende Teile gäben nichts zurück. Beides stimmte seit Tagen nicht mehr, S7even hätte ein richtiges Spiel als falsch gewertet.
- Beim Schreiben der Treppenwahl scheiterte die Blueprint-Sprache, die leere Überschreibung landete mit dem nächsten Speichern kurz in `BP_AshBuild_Ceiling`. Vor dem ersten Lauf behoben.
- Meine erste Fassung fing das gegenseitige Halten nur in einer Richtung ab (eigene Funktion an der Decke) und war grün, weil die Prüfung nur diese Richtung testete: Fundament weg hätte stehende Treppe und Decke schweben lassen. Eine unabhängige Gegenlese fand es, ersetzt durch die 3 cm, Prüfung ergänzt. Dieselbe Gegenlese fand: alte Fuß-Punkte nach dem Hammer, Hammer auf den Rahmen versetzte die Decke, eine Prüfbedingung, die immer wahr war, ungetestetes Dreieck. Alle behoben.
- Auch der Commit 35882fb0f hatte noch Kreise (gerade Treppe über zwei Geschosse, Decke an hängender Treppe), und ich hatte `setzen` und `zielen` als „nach dem letzten Umbau“ eingetragen, ohne sie zu wiederholen. Beides fand die zweite Gegenlese, beides behoben. Der Koordinator hatte da schon „Editor frei“ bekommen.
- Der Erzeuger `add_hud.mjs` schreibt die alte Schnellleiste zurück. Das ist nicht behoben, aber jetzt am Skript und in `Tools/archiv-altes-ash/README-ui-skripte.md` vermerkt.
- `check_hud.py` drückte seit dem 19.10. die falsche Licht-Taste (F statt T); berichtigt.

## Offen
- **Handtest** [Bauteile](https://claude.ai/artifact/SnkaqbGNpuwCwb2HYZbRQR) ([Liste](../../../archiv/vor-umps/tests/2026-10-28-bauteile-handtest.md)): Punkte 1 und 6 passen, 2, 3, 5 nach den Fixes neu urteilen, Punkt 4 mit der Notiz „verstehe ich nicht“, Punkte 7 bis 23 offen. [Tiere](https://claude.ai/artifact/Dj2VWvMnN6n1fDRyn7Tezx) Punkt 16. Danach Kapitel 6 in STAND und ROADMAP schließen und „Fertig“ aufräumen.
- Bauvorschau: Schatten, Rückseite, Puppe und Pflanzen sind nur aus Dateien abgeleitet, Urteil in Handtest Punkt 23.
- Englische Hinweise „Open“ und „Close“ wirken nach dem nächsten Editor-Neustart.
- Grenzen, bewusst nicht behoben, Folge nur beim Abriss oder selten:
  - Eine von oben gehängte Treppe liegt 3 cm neben dem Punkt des Fundaments darunter und fällt mit der Decke, auch wenn sie sichtbar unten aufsteht.
  - Eine am Hänge- oder Fußpunkt um 180 Grad gedrehte Treppe findet ESRPG beim Abriss nicht als Nachbarn, sie bleibt stehen. Ebenso eine Treppe zwischen zwei Decken mit einem freien Feld, wenn die obere Decke fällt.
  - Nach dem Laden folgt eine untere Treppe dem Hammer auf die obere nicht, sie fällt erst bei einer späteren Prüfung.
  - Wird eine offene Tür entfernt, bleibt der Rahmen offen: Die Vorschau der neuen Tür zeigt sie zu, gesetzt steht sie offen.
- Nebenfunde außerhalb des Auftrags, nicht angefasst: Hammer auf eine Wand versetzt Decke und Dach um 300 cm (schon vor dieser Änderung). Das Türschloss sitzt 30 cm neben der Angel statt an der Griffseite, seit dem House-Forge-Umbau (`DoorLockSocket`). `Ash_Recipe_Trog` zeigt das Vorrat-Symbol, `ash_items_slice.csv` führt für Trog und Stall ebenfalls den Vorrat.
- Weidetor Holz und Stein haben eigene Symbole (S7even: Ja), `Tools/archiv-altes-ash/render_weidetor_symbole.py`.
- Kapitel 17 Flagge, Speichern, Koop-Laden (Plan 10.10.) ist noch nicht begonnen.
