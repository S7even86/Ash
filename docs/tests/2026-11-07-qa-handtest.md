# Handtest QA-Prüfung 07.11.

Seite mit Urteils-Knöpfen: https://claude.ai/artifact/T754u6UYmdt8epmpcLthxJ (Datei `docs/tests/2026-11-07-qa-handtest.html`).
Projekt H:\ASH, Karte `L_AshTests`, Platz 12 „QA“ hinter Platz 11 (Händler, Werkbank, Cloth Bag, Wood, Stone, Plank, Stick, Stone Hatchet am Boden; `Tools/ash_tables/qa_testkarte.py`). Bericht: [2026-11-07-qa-pruefung.md](../analysis/2026-11-07-qa-pruefung.md). Urteile: passt / falsch / später.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | Platz 12 Trader | Einmal „Wooden Plank“ kaufen (fehlen Münzen: erst Punkt 3) | 3 Planken für 11 Münzen, Verkauf zeigt „+$ 1“ |
| 2 | Platz 12 Trader | Eine Planke verkaufen | +1 Münze, kein Gewinn |
| 3 | Platz 12 Trader | Cloth Bag vom Boden verkaufen | 48 Münzen (vorher 5000) |
| 4 | Platz 12 Trader | Wood kaufen, von Hand Stick herstellen, Sticks verkaufen | 0 je Stick, kein Gewinn |
| 5 | überall | Taste I | nichts öffnet sich (vorher „GIVE ITEM“-Fenster) |
| 6 | Platz 12 Workbench | Stone Hatchet abnutzen (Baum in der Welt-Ecke), Tab › Repair | kostet 2 Wood |
| 7 | überall | Tab › Crafting, Liste „By hand“ | kein Bandage aus Fiber, keine Bellows, Quench Trough, Grindstone, kein Wooden Plank, keine Axe; Workbench 7 Wood + 2 Stone |
| 8 | Platz 12 Workbench | E, Rezepte ansehen | kein Leather Shirt, Garage Frame/Doors, Arrow aus Metal Scrap |
| 9 | Platz 6 | Alchemy Station und Cooking Pot öffnen | kein Blue Drink, Stamina Potion, Burned Meat |
| 10 | Platz 7 | Cloth Bag aufheben, Rechtsklick, anlegen | kein „Tear“, Schadensminderung bleibt gleich |
| 11 | Platz 3 | Mallet von Platz 3 (oder von Hand, 3 Wood von Platz 12), Baumenü: Stone Wall, Stone Door Frame | beide zeigen das Steinteil; ohne Cupboard „später“ |
| 12 | Platz 7 | Teile aufheben, Fach anklicken (goldener Rand), Maus über andere Fächer zu Drop/Destroy | Knöpfe treffen das angeklickte Fach; G/Entf das überfahrene |
| 13 | Platz 9 Truhe „Fill me“ | Teile aufheben, G, dann Shift+G | G nichts, Shift+G lagert alles ein, Knopf „Shift G“, Titel = Name der Kiste |
| 14 | Platz 6 und 12 | Alchemy/Mortar und Workbench öffnen | Repair nur an Workbench, Anvil, Tailor's Bench |
| 15 | Platz 12 Workbench | abgenutztes Stone Hatchet anklicken, Repair all | „Repair costs 2 Wood“, Repair all fragt nach |
| 16 | Platz 12 | 3 Wood aufheben, Wooden Stick: All + Craft zweimal | zweites Mal nichts eingereiht |
| 17 | überall | Stone Hatchet, Bandage ansehen | Damage 30, Health +40 |
| 18 | Platz 12 Workbench | Reparatur starten, Teil verschieben | Meldung „Repair cancelled“ |
| 19 | Platz 12 Trader | Angebot ansehen | Stone Hatchet statt Axe |
| 20 | überall | Q/E im Ring; X, N, L im Spiel | kein Social; X/N/L tun nichts |
| 21 | Platz 3 und 12 | Mallet von Platz 3, Baumenü; Zäune an der Workbench von Platz 12 | „Stone Wall“ usw., Zäune I/II/III |
| 22 | Platz 7 | Teile aufheben, Tab, Knöpfe und Hinweiszeile ansehen; G, Shift+G | Drop G, Drop all Shift G, Destroy Del, Sort F; G lässt fallen, Shift+G fragt |
| 23 | Platz 9 Truhe „Fill me“ | H mit gleichem Teil im Backpack | nur Gleiches wandert in die Kiste |
| 24 | Platz 12 Workbench | Shift+R mit abgenutztem Stone Hatchet aus Punkt 6 | Rückfrage „Repair all …“, nicht „Drop all“ |
| 25 | überall | +, -, 0, A, dann im Suchfeld tippen | Menge ±1, 10, All; beim Tippen keine Tasten |
| 26 | überall | Enter, Enter; Enter, Esc; dann Tab, WASD | Chatfeld schließt, Tab und Laufen gehen |
| 27 | überall | M, dann Q/E, Esc | Reiter wechseln, Esc schließt |
| 28 | Platz 11 | Campfire mit E | frei erreichbar, öffnet |
| 29 | überall | Esc in Inventar, Crafting, Truhe Platz 9, Trader Platz 12, Karte; ohne Fenster | schließt jedes Fenster; sonst Pausenmenü |
| 30 | Platz 7 | Teile aufheben, Rechtsklick-Menü: Esc; Del + Esc; Del + Enter | Esc schließt nur das Menü; Del fragt, Enter zerstört dieses Teil |

## Ergebnis S7even (07.11. abends, aus der Seite gesichert)
Passt 16, falsch 3, später 2, offen 9. Getestete Punkte werden nicht noch einmal abgefragt.

- **Passt:** 1, 2, 3, 5, 6, 7, 8, 10, 12, 23, 24, 25, 26, 27, 28, 30. Notiz zu 26: Man sieht keinen Chat. Das Feld schließt zwar, aber geschriebene Nachrichten erscheinen nirgends.
- **Falsch:**
  - 4: „Wood“ lässt sich beim Händler nicht kaufen, vermutlich noch ein alter Paket-Eintrag.
  - 13: In der Kiste wechseln Q/E die Seiten (Reiter). Das soll nicht so sein.
  - 22: Die Tasten und Knöpfe im Rucksack sollen noch einmal komplett mit allen Funktionen besprochen werden.
- **Später:** 11 (Steinwand nur mit Cupboard), 29 (Esc lässt sich im Editor nicht prüfen).
- **Offen, ohne Urteil:** 9, 14, 15, 16, 17, 18, 19, 20, 21.

### Neue Funde und Wünsche aus dem Spielen (S7even, Chat)
1. Die meisten Fenster von Stationen, Kisten usw. lassen sich mit Q/E umblättern. Das ist nicht gut, Q/E soll dort nichts tun (wie 13).
2. Man sieht keinen Textchat (wie 26).
3. Stellt man mehrere Teile her, erscheinen sie erst alle zusammen im Inventar, wenn der ganze Auftrag fertig ist. Gewünscht: Jedes fertige Teil liegt sofort im Inventar.
4. Das Bedienen mit der Maus ist fummelig. Wunsch: eine feste Maustaste für „Klick = übertragen“ und eine für „Klick = ausrüsten“. Welche Taste was macht, wird besprochen (zusammen mit 22).
5. Stapel teilen geht nicht mehr. Gewünscht: Shift + Klick und Ziehen nimmt die Hälfte, Alt + Klick und Ziehen ein einzelnes Teil.
6. Rückfragen (Destroy, Repair all) liegen nicht über dem Fenster, das Werkbank-Fach verdeckt sie ([Bild](bilder/2026-11-07-qa-rueckfrage-verdeckt.png)). Im selben Bild: Über der Werkbank steht „Alpha-79FD10B44A8669 is working here“, also eine Kennung statt eines Spielernamens. Außerdem trägt der Rucksack 51 von 40 kg.

### Behoben am 07.11. spät (H:\ASH 1e7ab05), Nachtest-Punkte 31–35
- **Händler (zu 4):** Im Fenster schlug jeder Kauf still fehl. Das Fenster schickt den Gegenstandsnamen, die Händlertabelle hatte noch Zeilennamen aus dem Paket. Zeilen heißen jetzt wie der Gegenstand.
- **Q/E (zu 13 und Fund 1):** Blättert nur noch im Fenster-Ring, der mit Tab oder M geöffnet wird, nicht an Stationen, Kisten und Feuer.
- **Chat (zu 26 und Fund 2):** Nachrichten wurden nie gesendet. Das war mein eigener Fehler aus der Chat-Korrektur am Nachmittag (db71405), dort hing das Schließen am Sende-Zweig. Jetzt gilt: ohne Text schließen, mit Text senden und schließen.
- **Herstellen (Fund 3):** Jedes fertige Teil kommt sofort in den Rucksack.
- **Rückfrage (Fund 6):** Liegt obenauf, ist deckend und wächst mit dem Text.
- **Prüfskript:** `Tools/ash_fenster_pruefung.py` hat jetzt 31 Prüfungen (dazu Q/E an Kiste, Werkbank und Feuer, Kauf im Händlerfenster, Chat senden), 31/31.
- **Offen:** Stapel teilen (Fund 5) wartet auf die Entscheidung zur Shift-Taste, weil Shift+Klick heute sofort überträgt (gehört zu Fund 4). Händlerfenster und -figur sind noch im Paket-Stil (U4b Schritt 10). Kennung statt Spielername über der Werkbank.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 31 | Platz 12 Trader | Wood und Plank im Fenster kaufen | je 3 Stück im Backpack, Münzen sinken |
| 32 | Platz 9, 11, 12 | Q/E an Truhe, Campfire, Workbench | nichts blättert; mit Tab/M weiter wie bisher |
| 33 | überall | Enter, „Hallo“, Enter | Nachricht unten links, Feld zu |
| 34 | überall | 4 × Wooden Stick herstellen | Stöcke kommen nach und nach, 4 Wood verbraucht |
| 35 | Platz 12 Workbench | Shift+R oder Del | Rückfrage deckend obenauf, Text passt |
