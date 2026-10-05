# Brainstorm Crafting – Entscheidungen (05.10.2026)

Anlass: S7even möchte das Crafting-Gefühl aus ARK (nur als Spieler bekannt) und einen roten Faden: Was kann man herstellen,
was soll es alles geben. Kein fremder Code, kein Entpacken – Nachbau der Regeln aus öffentlichen Quellen.

Grundlagen (alle unter `docs/analysis/`):
- `2026-10-05-ark-crafting-recherche.md` – Regeln in ARK (einige Zahlen ungeprüft, im Dokument markiert)
- `2026-10-05-crafting-ist-stand-und-luecken.md` – was Ash heute hat, Sackgassen, 20 offene Entscheidungen
- `2026-10-05-esrpg-crafting-intern.md` – wie ESRPG intern herstellt, Aufwand je Vorhaben (aus Graphen gelesen, nicht im Spiel getestet)
- Skizze: `docs/proposals/ash-crafting-leiter.html` (Seite „Ash Crafting-Leiter“)

## Entschieden

| Nr. | Frage | Entscheidung | Aufwand (geprüft) |
|---|---|---|---|
| 1 | Was vom ARK-Gefühl? | Alle vier: Stationen mit eigenem Inventar und Warteschlange, Rezepte freischalten, Baupläne mit Qualität, klare Stufen | siehe unten |
| 2 | Wie weit reicht die Leiter? | Stein/Holz → Kupfer/Bronze → Eisen → Stahl → besondere Endstufe (zur Welt von Ash, Name und Material offen) | Inhalt je Stufe: mittel bis groß |
| 3 | Rezepte freischalten | Funde zuerst (Start-Rezepte, Bücher, Quests, Funde), Berufe als zweite Schicht (steigen durch Herstellen, geben Rezepte frei) | klein, dann mittel |
| 4 | Qualität | Feste Qualitätsstufen als eigene Gegenstände (z. B. einfach / gut / meisterhaft), kein Wert je Einzelstück | klein bis mittel, Datenarbeit |
| 5 | Woher die Qualität | Einfach kann jeder, „gut“ schaltet die Berufsstufe frei, „meisterhaft“ nur mit gefundenem Bauplan | klein |
| 6 | Berufe der ersten Ausbaustufe | Holz und Bauhandwerk; Leder und Schneidern; **Schmieden** (nachträglich dazu: mit den 44 vorhandenen Eisen-Rezepten, geordnet und ans Freischalten gehängt). Kochen/Alchemie später | Technik einmal, Inhalt mittel; Schmieden klein bis mittel |
| 7 | Umfang erste Ausbaustufe | Ganze Leiter als Plan auf Papier (alle fünf Stufen: Stationen, Materialien, Gegenstände); gebaut wird zuerst Stufe 1, dazu werden die vorhandenen Eisen-Rezepte dem Schmieden zugeordnet. Kupfer/Bronze und Stahl sind spätere Stufen | Planung + mittel |
| 8 | Unpassende ESRPG-Inhalte | Aus den Rezeptlisten nehmen, Gegenstände bleiben in den Tabellen | klein |
| 9 | Reparatur | An der Werkbank gegen einen Teil der Herstell-Materialien, gleich in der ersten Ausbaustufe | mittel |
| 10 | Berufs-Erfahrung an Stationen | Bekommt, wer den Auftrag gestartet hat – auch wenn er weg ist | mittel |
| 11 | ESRPG-Erfahrung fürs Herstellen | Herstellen gibt nur noch Berufs-Erfahrung; das Charakter-Level bleibt vorerst für anderes bestehen | klein |
| 12 | Schmuck (Teppiche, Bilder) | Nicht mehr in der Werkbank-Liste, nur als Schmuck-Baupläne zum Finden | klein |
| 13 | Knochenwaffen | Auf unsere Knochen (`Ash_Bone`) umstellen, Stufe 1 | klein |
| 14 | Dach | Strohdach (Stroh aus Faser oder Schilf) statt Palmblättern | klein; Modell des Dachs prüfen |
| 15 | Wasserbehälter | Drei nacheinander: Leder-Trinkschlauch (Stufe 1) → Tonkrug aus Lehm → Glas (Stufe 3). Trinkschlauch und Tonkrug sind neue Gegenstände | mittel: zwei neue Gegenstände mit Modell, Füllen/Trinken auf alle drei erweitern (`AC_AshWater` kennt heute nur `Component_Jar` → `Usable_WaterJar`) |
| 16 | Wasserbehälter, Fassungsvermögen | Alle drei fassen unterschiedlich viel; der Leder-Trinkschlauch verliert ganz langsam Wasser | klein bis mittel: Schlucke = ESRPG-Ladungen (gibt es, Beispiel Gießkanne mit 300); der langsame Verlust braucht eine eigene Server-Uhr (ESRPG-Verfall wandelt nur ganze Gegenstände um) |
| 17 | Rezeptliste durchgegangen (05.10.) | 28 von 30 Gruppen „passt“. Anmerkungen: Steinbau bekommt eine eigene Steinmetzbank (g06); großer Rucksack braucht besseres Leder statt Eisen (g12); bei der Eisenrüstung fehlt der Rest (g16: Hose, Handschuhe, Stiefel) | Steinmetzbank mittel (neue Station + Steinquader, Stufe 2); Rucksack klein; Rüstungsteile groß wegen Modellen für die MetaHuman-Figur |
| 18 | Fassungsvermögen, Wasserverlust | Trinkschlauch 3, Tonkrug 5, Glasflasche 8 Schlucke; Trinkschlauch nach 2 Stunden leer (Annahme: echte Spielzeit) | klein bis mittel |
| 19 | Baupläne | Einmal gelernt, immer herstellbar | klein |
| 20 | Berufsstufen | 5 Stufen, mittleres Tempo | klein |
| 21 | Qualität, Werte | Deutlicher Unterschied: gut +50 % Haltbarkeit / +20 % Wirkung, meisterhaft doppelte Haltbarkeit / +40 % Wirkung | klein |
| 22 | Berufs-Anzeige | Meldung beim Aufstieg + eigene kleine Übersicht per Taste | mittel |
| 23 | Endstufe | Name und Material bleiben offen (Lore) | – |

## Belegte Fakten zu ESRPG, auf denen das aufbaut

- Jede Station hat ein eigenes Inventar und eine eigene Warteschlange; Zutaten kommen zuerst aus der Station, das Ergebnis landet dort.
  Die Warteschlange läuft auf dem Server weiter, wenn das Fenster zu ist, und wird mit Restzeit gespeichert.
- Es gibt keinen Rezept-Filter. Freischalten geht aber ohne Eingriff: Rezept aus der Stationsliste nehmen und dem Spieler gezielt
  beibringen (`AddBlueprintToList_BPI`, je Spieler, repliziert, gespeichert, gilt auch für Stationen).
- Ein Gegenstand kennt nur Menge, Ladungen, Haltbarkeit, Verfall – darum Qualität als eigene Gegenstände.
- Berufe gibt es nicht; `DT_Skills` (13 ESRPG-Fertigkeiten über Punkte) ist dafür ungeeignet.
- Reparatur an Stationen gibt es nicht; die Server-Bausteine dafür sind vorhanden.

## Noch offen (für Beschreibung und Plan)

- Name, Material und Station der Endstufe (hängt an der Lore – Brainstorm-Rückstand).
- Genaue Stationsliste je Stufe und welche Rezepte Start-Rezepte sind.
- Reparatur-Kits: bleiben als Fundstücke oder fallen weg?
- Berufsstufen: wie viele, wie schnell, Anzeige.
- Rohstoff-Sackgassen im Tal (Wolle, Fell, Sehnen, Sand, Kupfer ohne Zweck) – gehören zur Stufe-1/2-Liste.
- Kochen, Alchemie und die übrigen Berufe des Konzepts: spätere Ausbaustufen. Neue Metall-Stufen (Kupfer/Bronze, Stahl) ebenfalls.
- Nicht im Spiel geprüft: Station in entladener Kartenzelle, Warteschlange der Figur beim Speichern, gelernte Rezepte nach dem Tod.
