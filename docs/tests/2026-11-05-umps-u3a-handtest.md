# Handtest U3a „Gegenstände“

Projekt `H:\ASH`, Editor-Startkarte `L_AshTests`. Plan: [U3](../superpowers/plans/2026-11-05-u3-umrechnung.md). Seite mit Urteils-Knöpfen: siehe STAND. Urteile: passt / falsch / später.

Vorweg: Der alte Spielstand aus dem U2-Handtest liegt als `Saved/SaveGames/DefaultServerSave.sav.u2_beiseite` daneben, damit die Startausrüstung neu greift. Beim Play fragt Unreal wie in U2 nach (Fehler in `BP_AIBase` aus dem Original-UMPS): **„Play in Editor“** klicken. Die Plätze 2 bis 6 liegen vom Schild „1 Timber Wall“ aus in einer Reihe nach rechts, je 9 m. Die Gegenstände liegen in Reihen auf dem Boden, weil gesetzte UMPS-Kisten beim Start leer werden.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | Start | Play, Inventar öffnen. | Nur eine **Torch** ist da, keine UMPS-Sachen (Sturmgewehr, Bandage, Rucksack). |
| 2 | Platz 2 Resources | Auf dem Boden **Oak Wood**, **Stick** und **Fiber** ansehen und mit E aufheben. | Englischer Name, Ash-Symbol im Inventar, gleiche Sachen stapeln sich. |
| 3 | Welt | Einen liegenden Baumstamm (Wood Log), einen Beerenstrauch und einen Stein am Boden aufheben. | Es kommen **Wood**, **Wild Berries** und **Stone** mit Ash-Symbol, keine UMPS-Rohstoffe. |
| 4 | Platz 3 Tools and Weapons | **Stone Hatchet** und **Stone Pickaxe** aufheben, in die Schnellleiste legen, einen Baum und einen Felsen schlagen. | Beil und Hacke liegen in der Hand und arbeiten. Aus dem Baum kommt Wood, aus dem Felsen Stone. |
| 5 | Platz 3 | **Bow** und **Wooden Arrow** aufheben, Bogen in die Hand, zielen und schießen. | Der Bogen schießt die Wooden Arrows. |
| 6 | Platz 4 Clothing | **Linen Shirt** aufheben, im Inventar anklicken. | Ash-Symbol und Name stimmen. Es gibt nur Teilen und Wegwerfen, kein Anlegen (das kommt in U5). |
| 7 | Platz 5 Food and Potions | Je eins essen bzw. trinken: **Cooked Meat**, **Raw Meat**, **Healing Potion**. | Cooked Meat füllt Hunger, Raw Meat kostet etwas Leben, Healing Potion füllt Leben. |
| 8 | Platz 1 Werkbank | Mit Wood, Sharp Stone und Linen von Platz 2 an der Werkbank E drücken und **Stone Hatchet** herstellen. | Die Liste zeigt die Ash-Rezepte mit Ash-Zutaten. Das Beil entsteht, die Zutaten sind weg. |
| 9 | Platz 6 Crafting Stations | **Anvil**, **Cooking Pot**, **Mason's Bench**, **Alchemy Station** und **Tailor's Bench** je mit E öffnen. | Jede zeigt ihre eigenen Rezepte (Amboss Barren und Werkzeuge, Topf Eintopf und Suppen, Steinmetz Steinteile, Alchemie Tränke, Schneider Kleidung). Alle sehen noch wie die Werkbank aus, eigene Modelle kommen in U3b. |
| 10 | Koop | Play mit 2 Spielern, Net Mode „Play As Listen Server“. Der zweite Spieler hebt auf Platz 2 etwas auf und stellt an der Werkbank etwas her. | Beim ersten Spieler ist der Gegenstand vom Boden weg. Das Herstellen klappt auch beim zweiten Spieler. |
| 11 | Speichern | Etwas aufheben, Play beenden, wieder Play. | Der aufgehobene Gegenstand ist noch im Inventar. |
