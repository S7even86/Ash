# Handtest QA-Prüfung 07.11.

Seite mit Urteils-Knöpfen: https://claude.ai/artifact/T754u6UYmdt8epmpcLthxJ (Datei `docs/tests/2026-11-07-qa-handtest.html`).
Projekt H:\ASH, Karte `L_AshTests`, Platz 12 „QA“ hinter Platz 11 (Händler, Werkbank, Cloth Bag, Wood, Stone, Plank, Stick, Stone Hatchet am Boden; `Tools/ash_tables/qa_testkarte.py`). Bericht: [2026-11-07-qa-pruefung.md](../analysis/2026-11-07-qa-pruefung.md). Urteile: passt / falsch / später.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | Platz 12 Trader | Einmal „Wooden Plank“ kaufen | 3 Planken für 4 Münzen, Verkauf zeigt „+$ 0“ |
| 2 | Platz 12 Trader | Eine Planke verkaufen | Münzen bleiben gleich |
| 3 | Platz 12 Trader | Cloth Bag vom Boden verkaufen | 48 Münzen (vorher 5000) |
| 4 | Platz 12 Trader | Wood kaufen, von Hand Stick herstellen, Sticks verkaufen | 0 je Stick, kein Gewinn |
| 5 | überall | Taste I | nichts öffnet sich (vorher „GIVE ITEM“-Fenster) |
| 6 | Platz 12 Workbench | Stone Hatchet abnutzen (Baum in der Welt-Ecke), Tab › Repair | kostet 2 Wood |
| 7 | von Hand | Tab › Crafting, Liste „By hand“ | kein Bandage aus Fiber, keine Bellows, Quench Trough, Grindstone |
| 8 | Platz 12 Workbench | E, Rezepte ansehen | kein Leather Shirt, Garage Frame/Doors, Arrow aus Metal Scrap |
| 9 | Platz 6 | Alchemy Station und Cooking Pot öffnen | kein Blue Drink, Stamina Potion, Burned Meat |
| 10 | Platz 7 | Cloth Bag aufheben, Rechtsklick, anlegen | kein „Tear“, Schadensminderung bleibt gleich |
| 11 | Bauen | Mallet von Hand (3 Wood), Baumenü: Stone Wall, Stone Door Frame | beide zeigen das Steinteil; ohne Cupboard „später“ |
