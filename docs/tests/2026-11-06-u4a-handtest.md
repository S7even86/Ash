# Handtest U4a „Spiel-Fenster“ (H:\ASH, L_AshTests)

Stand 06.11.2026. Zwei Spieler: Editor → Play → Number of Players 2, Net Mode „Play As Listen Server“, Network Emulation „Average“. Spieltexte englisch. Die Plätze 7–11 liegen in der Reihe hinter Platz 6 (Crafting Stations), je mit blauem Schild. Urteile: passt / falsch / später.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | überall | Tab drücken, dann Q und E mehrmals, Esc | Fenster-Ring oben: Inventory · Crafting · Skills · Journal · Map · Social; Q/E wechseln, aktiver Reiter groß mit Goldstrich; Esc schließt |
| 2 | Platz 7 „7 Inventory“ | Alle Gegenstände am Boden aufheben, Tab | Links Backpack (5 Spalten) und Nearby, Mitte die eigene Figur mit Plätzen Head, Chest, Hands, Legs, Feet, Backpack, Shield, rechts Name und Werte |
| 3 | Platz 7 | Filterknöpfe über dem Rucksack nacheinander anklicken, dann „Linen“ ins Suchfeld tippen | Nicht passende Plätze werden dunkel, der aktive Filter ist golden; Suche lässt nur Linen-Teile hell |
| 4 | Platz 7 | Linen Shirt (Ash_Cloth_Linen_Body) und Linen Trousers anziehen (Doppelklick oder Rechtsklick → Use), wieder ausziehen | Figur trägt die Teile; rechts ändern sich Damage reduction und Cold protection |
| 5 | Platz 7 | Maus über Stone, G drücken; dann T | Stone liegt am Boden und steht unter Nearby; T nimmt alles aus Nearby wieder auf |
| 6 | Platz 7 | Maus über Apple, Entf, dann Enter | Rückfrage „Destroy …?“; nach Enter ist der Apfel weg und liegt nicht am Boden |
| 7 | Platz 7 | Shift+G, dann Esc; noch einmal Shift+G, Enter | Erst Rückfrage abgebrochen, nichts passiert; dann liegt alles aus dem Rucksack am Boden, die Schnellleiste (1–9 und F) bleibt |
| 8 | Platz 7 | Rucksack bunt füllen, F | Ab Platz 11 nach Art (Werkzeug, Waffe, Kleidung, Essen, Material, Bauteil) und Name sortiert; Plätze 1–9 und F bleiben |
| 9 | Platz 7 | Rechtsklick auf einen Gegenstand | Schmales dunkles Menü mit den Aktionen und rotem Destroy |
| 10 | Platz 8 „8 Crafting“ | Gegenstände aufheben, Tab, E (Crafting) | Rezeptliste links, Backpack Mitte, Queue darunter, rechts Rezept mit Bild, Art, Beschreibung, Zutaten |
| 11 | Platz 8 | Ein Rezept mit allen Zutaten wählen, Menge mit + auf 2, Craft | Zwei Aufträge in der Queue, danach die Gegenstände im Rucksack, Zutaten abgezogen |
| 12 | Platz 8 | An der Werkbank (Workbench) und an der Tailor's Bench interagieren, je ein Rezept herstellen | Gleiches Fenster, Rezepte der Station |
| 13 | Platz 8, beide Spieler | Beide stellen gleichzeitig an der Werkbank her | Jeder bekommt seinen Auftrag, nichts geht verloren |
| 14 | Platz 9 „9 Chest“ | Gegenstände aufheben, Truhe „Fill me“ öffnen, G, dann T | Titel oben „Storage“ mit „n of m slots used“, Rucksack links, Truhe rechts, Knöpfe unten in der Truhe; G lagert alles ab Platz 11 ein, T nimmt alles zurück |
| 15 | Platz 9 | Ein Teil in die Truhe ziehen, gleiches Teil im Rucksack lassen, H; dann F | H legt nur Gleiches dazu; F sortiert die Truhe |
| 16 | Platz 9, beide Spieler | Gast öffnet die Truhe und drückt G und T, Gastgeber schaut zu | Alles landet in DIESER Truhe, nichts verdoppelt sich; nach Speichern und Laden gleich |
| 17 | Platz 10 „10 HUD“ | Ohne Fenster: oben links | Siegel, rote Lebenslinie mit Zahl, gelbe Ausdauerlinie; Sprinten senkt Ausdauer |
| 18 | Platz 10 | In die Cold zone gehen, warten | Kälte-Raute erscheint; bei Gefahr glimmt das Siegel in Kältefarbe |
| 19 | Platz 10 | Treppe hoch, von der Kante (6 m) springen | Lebenslinie sinkt, weiße Spur |
| 20 | Platz 10 | Torch aufheben, Tasten 1–9 und F drücken | Schnellleiste unten Mitte mit 9 Plätzen + F, echte Bilder, Name des Gehaltenen darunter; die Figur hält den gewählten Gegenstand; beim Gast ebenso |
| 21 | Platz 11 „11 Fire“ | Holz und Rohfleisch aufheben, am Lagerfeuer (Campfire) und am Ofen (Furnace) interagieren | Brennstoff und Garen funktionieren wie bisher, Fenster im Ash-Aussehen |
| 22 | überall | Tab in jedem Fenster | Dieselbe Schnellleiste steht unten in der Mitte |

## Nachtest 06.11. (nach den ersten Urteilen)

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 23 | Platz 7 | Alles aufheben, Tab | Alles im Backpack, Schnellleiste leer, Torch auf F; Backpack zeigt nur eigene Plätze |
| 24 | Platz 7 | Gegenstand aus dem Backpack auf die Schnellleiste ziehen, Zahl-Taste, zurückziehen | Ziehen in beide Richtungen, Rechtsklick dort geht, Figur hält ihn |
| 25 | überall | Spiel neu starten (Play oder Hauptmenü) | Inventar beim Start zu |
| 26 | Platz 7 | „lin“ suchen, Maus auf Bread, Entf, Enter | Brot weg (zu Punkt 7) |
| 27 | Platz 7 | Teile auf die Schnellleiste, Shift+G, Enter | Backpack am Boden, Schnellleiste und F bleiben (zu 8) |
| 28 | Platz 7 | Backpack durcheinander füllen, F | Nach Art, dann Name sortiert, Schnellleiste bleibt (zu 9) |
| 29 | Platz 7 | Rechtsklick | Menü deckend mit Goldrand, gut lesbar (zu 10) |
| 30 | Platz 8 | Mehrere Aufträge an der Workbench | Queue bleibt im Feld, scrollt (zu 12) |
| 31 | Platz 8 | Alles voll, herstellen; dann Platz frei, noch einmal | Voll: „Crafting Failed“, Zutaten bleiben; sonst im Backpack (zu 13) |
| 32 | Platz 7 | Tab, Figur ansehen, Stone auf Ring/Neck ziehen | Ring, Ring, Neck rechts; Stone wird abgewiesen; bleiben auch bei vollem Backpack leer (zu 2) |
| 33 | Platz 7, beide Spieler | Gast: Tab, Q/E | Reiter wechseln auch beim Gast (zu 1) |

## Herstellen Fassung 4 (Bildrunde 06.11., alle 8 Abweichungen „wie Vorgabe“)

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 34 | Platz 8 | Tab, E, Filter, Suche | Gruppen mit Überschrift, keine doppelten, Statuszeile „All parts“ / „X missing n“ |
| 35 | Platz 8 | Rezept mit vorhandenen Zutaten wählen | Zutaten im Backpack grün umrandet, Münzen neben dem Gewicht |
| 36 | Platz 8 | Rezept ansehen, auch Kleidung | Werte Durability, Weight, Stack, Value; Kleidung Protection, Cold protection |
| 37 | Platz 8 | All, Enter; F, Fenster zu | größte Menge, Time m:ss, Enter stellt her, angeheftetes Rezept im HUD |
| 38 | Platz 8 | mehrere Aufträge, Klick, Clear | Kacheln mit Bild/Restzeit/Strich, „n running“, Abbruch einzeln und alle |
| 39 | Platz 8 Workbench | Sachen in die Werkbank ziehen, T | Kasten „Workbench“ 4 × 4, Inhalt bleibt, T holt alles |
| 40 | Platz 8 Workbench | R / Repair all | Reparaturauftrag; Kosten für 38 Ash-Werkzeuge/-Waffen |
| 41 | überall | Schnellleiste im Fenster | Nummern 1–9/F, Name des Gehaltenen darüber |
| 42 | überall | Crafting: Klick auf Gruppen-Überschrift, noch einmal, Fenster zu/auf | Gruppe klappt zu („+“) und auf („–“), Zustand bleibt beim Wieder-Öffnen |
| 43 | Platz 9 Truhe | Truhe mit Inhalt mit E öffnen | Inhalt sofort sichtbar, keine 2-Sekunden-Suche |
| 44 | Platz 7 | zweimal Stone aufheben, Tab | ein Stapel im Backpack, Schnellleiste frei, Gewicht als ganze Zahl |
| 45 | Platz 6 Stationen | Mortar öffnen, Teil ins Fach daneben, T; dann Alchemy Station, Anvil | jede Station hat ihr Fach mit Stationsname, Take all/Repair/Repair all, T holt alles |
| 46 | Platz 7 | Rechtsklick → Destroy, Maus über andere Fächer zu Yes; ebenso Entf | genau das gewählte Teil verschwindet |
| 47 | Platz 7 | Knife/Apple mit der Maus auf Leiste 3 und 5 ziehen, eins zurück; Fenster zu, 3, 5, F | Ziehen in beide Richtungen; Tasten nehmen das Teil in die Hand |
| 48 | Platz 7, Platz 8, Platz 9 | Knife nacheinander auf 6, 7, 8, 9 legen, je F und dann die Zahl; an Truhe und Werkbank Sachen einlagern, T | jede Zahl nimmt nur ihr Teil, F immer die Fackel; T legt in den Backpack, Leiste bleibt frei |
