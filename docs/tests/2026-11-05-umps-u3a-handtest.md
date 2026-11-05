# Handtest U3a „Gegenstände“

Projekt `H:\ASH`, Karte `L_AshWorld` (alte `L_AshTests`, umbenannt 05.11.). Plan: [U3](../superpowers/plans/2026-11-05-u3-umrechnung.md). Seite mit Urteils-Knöpfen: siehe STAND. Urteile: passt / falsch / später.

Vorweg: Die alten Spielstände liegen als `Saved/SaveGames/DefaultServerSave.sav.u2_beiseite` und `.u3a_vorher_beiseite` (Stand 05.11. 10:46) daneben, damit die Startausrüstung neu greift und Gebautes nicht auf der falschen Karte erscheint. Beim Play fragt Unreal wie in U2 nach (Fehler in `BP_AIBase` aus dem Original-UMPS): **„Play in Editor“** klicken. Die Plätze 2 bis 6 liegen vom Schild „1 Timber Wall“ aus in einer Reihe nach rechts, je 9 m. Die Gegenstände liegen in Reihen auf dem Boden, weil gesetzte UMPS-Kisten beim Start leer werden.

**Seit 05.11. nachmittags auf `L_AshTests`** (neue Testinsel, H:\ASH 832dadf): Platz 1 liegt 8 m vor dem PlayerStart, die Plätze 2 bis 6 folgen nach rechts, die Welt-Ecke „Gather, Fire, Animals“ (Bäume, Fels, Steine, Beerenstrauch, Baumstamm, Lagerfeuer, Wildschwein, Huhn) liegt 15 m links von Platz 1. Es gilt die Seite mit den Urteils-Knöpfen.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| T0 | Test Kit am Start | Kiste mit blauem Schild „Test Kit“ direkt neben dem PlayerStart mit E öffnen, im Koop auch der zweite Spieler. | Bow, 2× 25 Wooden Arrow, Stone Hatchet, Stone Pickaxe, Sword, Linen Shirt, 10 Cooked Meat, 10 Raw Meat, 5 Healing Potion, 100 Wood, Sharp Stone, 20 Linen, 20 Leather. Die Bodenreihen bleiben zusätzlich. |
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

Dazu Ladebilder, Menü-Siegel und Funk ([Schrittliste](../superpowers/plans/2026-11-05-ash-ladebilder-funk.md)):

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| L1 | Standalone, Ladebildschirm | Play-Menü › „Standalone Game“ | Ladebild Wald, Archiv oder Gebirge, kein UMPS-Demo-Bild, kein „DID YOU KNOW?“ |
| L2 | Lobby | Nach dem Laden ins Lobby-Menü | Ash-Siegel statt Logo, dunkler Ash-Hintergrund statt Beton, kein Funk des Kommandanten |
| L3 | Spielstand wählen | Lobby › Spiel starten oder laden | Bild in Spielstand und Kartenwahl ist Ash-Key-Art |
| L4 | Beitritt | Ins Spiel starten | Kein „Commander, I am back online!“, kein Funk-Ton |
| L5 | Pause | In der Welt Esc (nur im Standalone) | Pause-Menü mit Siegel und Ash-Hintergrund |
| L6 | Koop | Play mit 2 Spielern, Listen Server | Auch der Gast hört beim Beitritt keinen Funk |
| K1 | Standalone, neue Welt | Lobby › Start › im Spielstand-Fenster „Ash Test World“ wählen | `L_AshTests` lädt (neue Demo-Kopie, ohne Plätze 1–6). „Testing Hub“ ist noch die UMPS-Demo |
| K2 | Lobby, Tutorial | Tutorial-Knopf drücken, falls sichtbar | Öffnet `L_AshTests` statt der UMPS-Demo |
| K3 | Pause, Link | In der Welt Esc, Knöpfe ansehen | Kein Knopf öffnet eine Dreamrise-Seite |
| L7 | Fallschirm | Beitritt in der Testwelt, danach von einem Hang springen | Kein Absprung, kein Fallschirm. Der Schirm geht nur mit dem Gegenstand „Parachute“ auf, den die Startausrüstung nicht mehr gibt |
