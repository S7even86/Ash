# Plan: Essen und Feld aus dem Lager nach Ash (27.10.2026)

Auftrag S7even 27.10.: „Schreib den Plan für den Umzug: wo welche Dateien hinkommen, wie es eingebaut wird und welche Quellen und Stationen es nutzt.“
Grundlage: Auswahl auf der Lager-Karte `/Game/Sichtung/L_Sichtung_13_Essen` (Nummern = Karten-Nummern, Werte in `AshLager/Saved/ressourcen_essen.json`),
Entscheidungen in `docs/STAND.md` (Handtests, Eintrag „Essen und Landwirtschaft Lager-Sichtung“). Umfang laut S7even: **nur was ESRPG schon hat
und was Ash schon dazugebaut hat**, keine neuen Pflanzen, kein Inselkram.

## Ziel

Jedes Essen, jede Feldpflanze und jede Koch-Station zeigt in Ash das ausgesuchte Modell statt des ESRPG-Low-Poly-Modells. Rezepte, Verderben,
Beute und Futter laufen weiter über die ESRPG-Tabellen, nur mit den Ash-Entscheidungen (zwei Fischsorten, Ei roh/gekocht, Rübe statt Rote Bete).

## Voraussetzungen

1. **Fragen an S7even (je eine Runde):**
   - a) ✅ **Beantwortet 27.10.: Ja, Fleisch und Getränke dürfen nach Ash, Herkunft steht in der Lizenzliste.** Frage war: **Lizenz Scavengers Loot Pack.** `docs/reference/lager-lizenzen.md` sagt „❌-Ordner nie migrieren“. CLAUDE.md erlaubt Festplatten-Assets ohne
     Kaufnachweis, wenn die Herkunft eingetragen ist. Betroffen: Fleisch 729/730/748/752 und die Getränke 735–747. Ohne Ja bleibt das Fleisch beim ESRPG-Modell.
   - b) ✅ **Beantwortet 27.10.: gesammelt unter `Content/Ash/Items/Food/<Gegenstand>/`** (englischer Name). Frage war: **Ordner.** Vorschlag nach der Regel vom 07.10. („Ordner pro Gegenstand, englischer Name“): eigene Bauten nach `Content/Ash/Items/<Gegenstand>/`,
     fremde Modelle bleiben in `Content/Vendor/<Paket>/`. Alternative: alle Essensordner gesammelt unter `Content/Ash/Items/Food/<Gegenstand>/`.
   - c) ✅ **Beantwortet 27.10.: Fisch 1/2 (roh und gebraten) verdirbt zu verdorbenem Fleisch 752.** Frage war: **Verderben von Fisch.** ESRPG lässt Fisch nach 300 s ersatzlos verschwinden. Vorschlag: Fisch verdirbt zu verdorbenem Fleisch 752.
2. Lager und Ash laufen nicht gleichzeitig mit offenen, ungespeicherten Karten. Für die Migration ist Ash zu (Ablauf `ash-lager`), andere Chats vorher fragen.
3. Kein Play während der Tabellen-Skripte; Tabellen-Quelle ist `Tools/ash_tables/`.

## Was wohin kommt

Legende Lager-Paket: **in Ash** = Paket liegt schon unter `Ash/Content/Vendor/`, nur prüfen; **migrieren** = per `Tools/archiv-altes-ash/lager_migrate.py` holen;
**Eigenbau** = in diesem Chat in Blender gebaut, liegt im Lager unter `/Game/Eigenbau/Essen`, Quellen in `G:/AshLager/Quellen/`, Skripte in `Tools/`.

### Essen (ESRPG-Tabelle `DT_Items`, Spalte StaticMeshes „Drop“)

| ESRPG-Zeile | Anzeige | Nr. | Modell | Lager-Paket | Ziel in Ash |
|---|---|---|---|---|---|
| `Usable_RawMeat` | rohes Fleisch | 729 | `SM_Meat` | Scavengers (❌, Frage a) | `Vendor/ScavengersLootPack` (nur Food) |
| `Usable_CookedMeat` | gebratenes Fleisch | 730 | `SM_Meat_02` | Scavengers (❌, Frage a) | wie oben |
| `Usable_BurnedMeat` | verbranntes Fleisch | 748 | `SM_AshBurnedMeat_001` + `MI_AshBurnedMeat`, `T_AshBurnedMeat_BaseColor` | Eigenbau (aus 730) | `Ash/Items/Food/BurnedMeat/` |
| `Usable_SpoiledMeat` | verdorbenes Fleisch | 752 | `SM_AshSpoiledMeat_001` + `MI_AshSpoiledMeat`, `T_AshSpoiledMeat_BaseColor` | Eigenbau (aus 729) | `Ash/Items/Food/SpoiledMeat/` |
| `Usable_Fish_1` | Fisch | 556 | `SM_Fish_01a` | Viking Village Props, migrieren (nur FishnMeat) | `Vendor/HouseForge_01` |
| `Usable_CookedFish_1` | gebratener Fisch | 701 | `SM_Food_Fish` | Ultimate Ship Package, migrieren (nur Food) | `Vendor/Ship` |
| `Usable_Fish_2` | Fisch (zweite Sorte) | 558 | `SM_Fish_01c` | Viking, migrieren | `Vendor/HouseForge_01` |
| `Usable_CookedFish_2` | gebratener Fisch | 754 | `SM_AshCookedFish_001` + `MI_AshCookedFish`, `T_AshCookedFish_BaseColor` | Eigenbau (aus 558) | `Ash/Items/Food/CookedFish/` |
| `Usable_Fish_3/4`, `Usable_CookedFish_3/4` | – | – | fallen weg | – | in `Tools/disabled_items.csv` |
| `Usable_Egg` | Ei | 749 | `SM_AshEgg_001` (nutzt `MI_Egg_Shell`) | Eigenbau (aus 173) | `Ash/Items/Food/Egg/`; Material aus `Vendor/Dungeon` (in Ash) |
| **neu** `Ash_Egg_Cooked` | gekochtes Ei / Omelett | 172 | `SM_Egg` | Dungeon (in Ash) | – |
| `Component_Corn` | Mais | 199 | `SM_Corn` | Ultimate Farming (in Ash) | – |
| `Component_ShreddedCorn` | Maisschrot | 759 | `SM_AshShreddedCorn_001` + `MI_AshShreddedCorn`, `T_AshShreddedCorn_BaseColor` (Sack aus Viking 565) | Eigenbau + Viking (FoodBag_01a migrieren) | `Ash/Items/Food/ShreddedCorn/` |
| `Component_Beet` | **Rübe** | 217 | `SM_Turnip` | Ultimate Farming (in Ash) | – (Zeilenname bleibt, nur Anzeige „Rübe“) |
| `Component_Pumpkin` | Kürbis | 214 | `SM_Pumpkin` | Ultimate Farming (in Ash) | – |
| `Usable_Pepper` | Paprika | 212 | `SM_Pepper` | Ultimate Farming (in Ash) | – |
| `Component_Cabbage` | Kohl | 753 | `SM_AshCabbage_001` (nutzt `MI_Cabbage_Leafs`) | Eigenbau (aus 294) | `Ash/Items/Food/Cabbage/` |
| `Usable_RedDrink`, `Usable_BlueDrink`, `Usable_HerbalDrink`, `Usable_FortifiedHerbalDrink`, `Usable_DistilledEssence` | Tränke | 735–747 (je Trank eine Nummer, Auswahl in Aufgabe 3) – **Stand 28.10.:** 735–747 sind Sanitätsbedarf, die Getränke bleiben ESRPG, bis S7even aus den neuen Reihen 760–777 wählt | Scavengers Heilung | Scavengers (❌, Frage a) | `Vendor/ScavengersLootPack` (nur Health) |
| Ash-Zusätze: Beeren, Pilze, Kräuter, Flachs, Hanf, Tonkrug, Wasserschlauch | – | – | bleiben wie gebaut (Pflanzen-Kapitel 17.10.) | – | – |
| Inselkram: Kokosnuss (ganz, halb, verdorben), Banane (auch verdorben), Zucker, Meerwasser, Krabbe (4), Seestern | – | – | fallen weg | – | in `Tools/disabled_items.csv` |

**Hinweis Kohl:** Ultimate Farming hat auch einen fertigen Kohl-Gegenstand `SM_Cabbage` (52 cm, müsste auf 20 cm). Er fehlte auf der Karte, weil der
Filter der Reihe „Ernte und Lasten“ alle Namen auf a–f ohne Groß-/Kleinschreibung aussortiert hat (`ohne`-Muster in
`Tools/archiv-altes-ash/ressourcen_sichtung_packs.json`). Betroffen sind auch `SM_Garlic`, `SM_Lettuce`, `SM_Grape`, `SM_Rice`, `SM_Tea`, `SM_Sugarcane`. Abgenommen ist 753.
Die anderen werden erst gebraucht, wenn neue Pflanzen dazukommen.

### Feldpflanzen (ESRPG `BP_Building_Plant_*`: drei Wachstumsstufen + bei Paprika „gepflückt“)

| ESRPG-Pflanze | Stufe 1 (Setzling) | Stufe 2 | Stufe 3 (reif, erntbar) | nach der Ernte | Quelle |
|---|---|---|---|---|---|
| Mais `BP_Building_Plant_Corn` | 330 `SM_Corn_Starter` | 328 `SM_Corn_C` (kleiner) | **326 `SM_Corn_B`** | 327 `SM_Corn_B_Harvested` | Ultimate Farming (in Ash) |
| Rübe `BP_Building_Plant_Beet` | 524 `SM_Turnip_Starter` | 523 `SM_Turnip_C` | **521 `SM_Turnip_A`** | – verschwindet | Ultimate Farming |
| Kürbis `BP_Building_Plant_Pumpkin` | 460 verkleinert (kein Setzling im Paket) | 460 halb groß | **460 `SM_Pumpkin_A`** | 461 `SM_Pumpkin_A_Harvested` | Ultimate Farming |
| Paprika `BP_Building_Plant_Pepper` | 446 `SM_Pepper_Starter` | 438 `SM_Pepper_A_Flower` (Blüte) | **437 `SM_Pepper_A`** | 439 `SM_Pepper_A_Harvested` (= ESRPG „Collected“, wächst nach) | Ultimate Farming |
| Kohl `BP_Building_Plant_Cabbage` | 297 `SM_Cabbage_Starter` | 296 `SM_Cabbage_C` | **294 `SM_Cabbage_A`** | – verschwindet | Ultimate Farming |

Fett = von S7even entschieden; die Stufen 1 und 2 sind Vorschläge für den Handtest. „Nach der Ernte“ gibt es in ESRPG nur bei Paprika. Für Mais und
Kürbis braucht es dafür einen Umbau im Pflanzen-BP (Stufe „geerntet“ statt Abbau); Frage an S7even beim Handtest, sonst verschwinden sie wie bisher.
**Stand 28.10.:** Mais und Kürbis wachsen seit 27.10. wie die Paprika nach (S7even); alle Stufen und die Größe im Handtest abgenommen (D3, D6).

### Stationen und Geräte

| ESRPG | Zweck beim Essen | Modell in Ash | Stand |
|---|---|---|---|
| Lagerfeuer (`BP_AshCampfire`) | Braten, Verbrennen, Tonkrug, Leder | schon Ash-BP | bleibt; Kochstelle 143 / Topf-Gestell 156–157 (Food and Feast) als spätere Ausbaustufe |
| Mörser (`Mortar`) | Kräutertrank, Nesseltrank, Moos-Verband, Maisschrot | ESRPG | Modell später |
| Mühlstein (`MillStone`) | Maisschrot | ESRPG | Vorbild Windmills 681–690 (Paket in Ash), Auswahl offen |
| Alchemie-Kessel (`AlchemicalCauldron`) | Rot-/Blau-Trank, Essenz, Kräutertränke | ESRPG | Kessel 646–653 (Medieval Village, migrieren), Auswahl offen |
| Pressfass (`PressBarrel`) | Kräuter-Grundstoff | ESRPG | Fässer 150–155 (Food and Feast), Auswahl offen |
| Kühlschrank (`Fridge`, Vorrat) | hält Essen frisch | ESRPG | Vorratskiste 634/635 (Viking), Auswahl offen |
| Brunnen / Wasserspeicher | Wasserkrug füllen | ESRPG | Krüge 142–157 (Food and Feast), Auswahl offen |
| Beet (`CropPlot` S/M/L), Futterstellen, Hühner- und Schweinestall | Anbau, Eier, Fleisch | ESRPG | **Stand 28.10.:** Beete und Futtertröge doch gebaut (Fortsetzung A3/A4, Ordner `Ash/Items/Farming`); Ställe bleiben ESRPG; eigene Kapitel 14 Farming und 15 Tiere (ROADMAP) |

Die Stationen sind nur aufgelistet. Ihr Modelltausch folgt dem Muster „Gegenstands-BPs“ (`Tools/setup_item_bps.py --stations`) und kommt erst nach dem Essen.

## Quellen und Rezepte (was woraus entsteht)

| Gegenstand | Quelle im Spiel (ESRPG-Tabelle) | Rezept / Station | Verdirbt zu |
|---|---|---|---|
| rohes Fleisch | Wolf-Kadaver, Hühner, Schweine (`Ash_Wolf_Carcass`, `Chickens_Loot_*`, `Pigs_Loot_*`) | – | verdorbenes Fleisch (300 s) |
| gebratenes Fleisch | Lagerfeuer aus rohem Fleisch (`Campfire_CookedMeat`); Beute bei Banditen | Lagerfeuer | verdorbenes Fleisch (300 s) |
| verbranntes Fleisch | Lagerfeuer aus gebratenem Fleisch (`Campfire_BurnedMeat`) | Lagerfeuer | – |
| verdorbenes Fleisch | Verderben; Brennstoff im Kessel (`AlchemicalCauldron_Fuel_2`) | – | – |
| Fisch 1 / 2 | Angeln (`Fishing_Common`, `Fishing_Place`) – **Fisch 3/4 aus beiden Listen streichen** | – | verdorbenes Fleisch (300 s) |
| gebratener Fisch 1 / 2 | `Usable_CookedFish_1/2` | Lagerfeuer | verdorbenes Fleisch (300 s) |
| Ei | Hühnerstall (`Chickens_SpawnEgg`) | – | – |
| gekochtes Ei (neu) | **neues Rezept** `Campfire_CookedEgg`: 1 Ei → 1 gekochtes Ei | Lagerfeuer | – |
| Mais | Feld; wilder Mais (`Collectable_Corn`) | – | – |
| Maisschrot | 1 Mais → Maisschrot (`Component_ShreddedCorn`) | Mörser oder Mühlstein | – ; Hühnerfutter |
| Rübe, Kürbis, Paprika, Kohl | Feld (`Farming_*`); Samen aus Blumen-Sammelobjekten und Menschen-Beute | – | – ; Rübe = Schweinefutter |
| Tränke | Kessel und Mörser wie bisher | Kessel, Mörser, Pressfass | – |

**Stand 28.10.:** Die 300 s in der Spalte „Verdirbt zu“ sind der ESRPG-Stand; auch verbranntes Fleisch verdarb in ESRPG nach 300 s zu verdorbenem Fleisch (die Tabelle zeigt fälschlich „–“), und beim Fisch ist „verdorbenes Fleisch“ die Entscheidung vom 27.10. Seit B6 verderben rohes Fleisch und roher Fisch nach 20 min, gebratenes und verbranntes Fleisch und gebratener Fisch nach 40 min (von S7even bestätigt, `docs/reference/essen-werte.md`).

## Aufgaben

### Aufgabe 1 – Lager vorbereiten (ohne Ash) – ✅ erledigt 27.10. abends
**Stand:** Scavengers, Ship und Viking im Lager als ganze Pakete nach `/Game/Vendor/` einsortiert (nicht nur Teilordner – Regel vom 04.10.), Eigenbauten mit `Tools/archiv-altes-ash/lager_essen_umziehen.py` nach `/Game/Ash/Items/Food/<Gegenstand>/` mit Ash-Namen, Abhängigkeiten mit `Tools/archiv-altes-ash/lager_essen_deps.py`. Einzelheiten in `docs/reference/vendor-migrationen.md` (Eintrag Essen-Umzug).
Schritte: Eigenbau-Assets im Lager auf die Zielpfade aus Frage b verschieben (Editor-Move, damit die Migration die Pfade mitnimmt); `Tools/archiv-altes-ash/lager_deps.py`
für `HouseForge_01` (FishnMeat, FoodBag_01a), `Ship` (Food), bei Ja zu Frage a auch `ScavengersLootPack` (Food, Health), dazu die Eigenbau-Ordner.
Prüfung: Abhängigkeitslisten zeigen nur Pakete, die in Ash schon liegen oder mitwandern. Commit: nur Unterlagen.

### Aufgabe 2 – Migration nach Ash – ✅ erledigt 27.10. abends
**Stand:** Anders als geplant per Datei-Kopie (`Tools/archiv-altes-ash/lager_essen_kopie.py`, 101 Dateien, nichts überschrieben); Ash blieb offen. `check_vendor_migration`: alles lädt, keine fehlenden Verweise.
Schritte: `Tools/archiv-altes-ash/lager_migrate.py` je Teilordner; danach mit offenem Ash `Tools/archiv-altes-ash/check_vendor_migration.py`; Zeilen in `docs/reference/vendor-migrationen.md`
und Herkunft in `docs/reference/lager-lizenzen.md`.
Prüfung: PASSED je Paket; die Modelle öffnen sich in Ash mit Material. Commit: die migrierten Assets + Unterlagen.

### Aufgabe 3 – Tabellen: Modelle, Namen, Verderben – ✅ eingespielt 27.10. nachts, Handtest 28.10. abgenommen
**Stand 28.10.:** Das Offene unten ist erledigt (Forelle/Barsch, deutsche Texte, echte Größen). Nur die Getränke warten auf die Auswahl aus 760–777, das Verderben (C1) wird später im Spiel geprüft.
**Stand:** 15 Bodenmodelle (`apply_meshes.py --check` PASSED), `Ash_Egg_Cooked` neu, Fisch 1/2 verderben zu verdorbenem Fleisch, 17 Zeilen in `Tools/disabled_items.csv` (Fisch 3/4, Inselkram). Namen: „Rübe“, „Kohl“ usw. sind in der deutschen Übersetzung schon da. **Offen:** Fischnamen „Blauer/Orangefarbener Fisch“ passen nicht mehr; deutsch fehlen „Spoiled Meat“ und die Kohl-Beschreibung (Übersetzungsdatei `Content/Localization/Game/de/Game.po`); Tränke: 735–747 sind Sanitätsbedarf, keine Flaschen – Getränke bleiben vorerst ESRPG; Größen auffällig: Mais 52 cm, Kürbis 59 cm, Rübe 32 cm, gekochtes Ei 30 cm, Maissack 59 cm (Tabelle kann das Bodenmodell nicht skalieren); `check_disabled.mjs` wird erst nach Aufgabe 4 grün.
Schritte: Drop-Modelle der Essenszeilen in `Tools/ash_tables/ash_meshes.csv` (Spalte `drop`) und mit `Tools/ash_tables/apply_meshes.py` einspielen; neue Zeile
`Ash_Egg_Cooked`; Anzeige „Rübe“ für `Component_Beet`; Verderben von Fisch 1/2 roh und gebraten auf `Usable_SpoiledMeat`; Fisch 3/4 und Inselkram in `Tools/disabled_items.csv`; Trank-Nummern aus 735–747 festlegen.
Prüfung: Tabellen-Diff gegenlesen; im Spiel jedes Essen fallen lassen und ansehen (beide Spieler). Commit: Tabellen + Skripte.

### Aufgabe 4 – Rezepte und Beute – ✅ eingespielt 27.10. nachts, Koch-Punkte im Handtest 28.10. abgenommen
**Stand 28.10.:** Dünger-Rezept und Zauber hat S7even bestätigt; im Spiel noch nicht ausprobiert (kein Alchemie-Kessel auf `L_AshTests`, er liegt in der Kiste „Stationen“). Angeln später (F1).
**Stand:** Rezept `Ash_Recipe_CookedEgg` am Lagerfeuer, Fisch 3/4 aus Feuer-Liste und Angeln, Inselkram aus Beute, Händler und Dünger-Rezept (Dünger jetzt aus 3 verdorbenem Fleisch + 5 Fasern, Zauber „Nahrung erschaffen“ gibt Brombeeren – beides meine Wahl, S7even kann es ändern). `check_disabled.mjs` PASSED. Aufträge in `Tools/ash_tables/ash_essen_streichen.csv`.
Schritte: `Campfire_CookedEgg` in `DT_Blueprints` und der Campfire-Liste in `DT_CraftingLists`; `Usable_CookedFish_3/4` aus der Campfire-Liste,
`Usable_Fish_3/4` aus `Fishing_Common` und `Fishing_Place` streichen.
Prüfung: Am Lagerfeuer Fleisch, Fisch 1/2 und Ei braten; angeln gibt nur Fisch 1/2. Commit.

### Aufgabe 5 – Feldpflanzen – ✅ eingespielt 27.10. nachts (ohne Spiel-Ansicht)
**Stand:** `Tools/archiv-altes-ash/essen_pflanzen.py` setzt Stage1/2/3/CollectedMesh in den fünf Pflanzen-BPs und die Vorschau in DT_BuildingObjects (Tabelle oben). ESRPG-Ablauf (gelesen in BP_Building_Plant_Base): Ernte setzt IsCollected, dann CheckRespawn – mit CanRespawn wächst die Pflanze nach RespawnTime neu (nur Paprika, 150 s), sonst verschwindet sie nach 1 s. Das Geerntet-Modell bleibt also nur bei nachwachsenden Pflanzen stehen. Mais und Kürbis wachsen seit 27.10. wie die Paprika nach 150 s nach (S7even). **Stand 28.10.:** Größe passt (Handtest D6), Koop später (E1).
Schritte: Stufen-Modelle in `BP_Building_Plant_Corn/Beet/Pumpkin/Pepper/Cabbage` laut Tabelle oben (Skript, keine Handarbeit; vorher Stand der BPs per `git show` sichern);
Kürbis-Stufen 1/2 über Skalierung.
Prüfung: je Pflanze säen, wachsen lassen (Testzeit verkürzen), ernten; Koop: zweiter Spieler sieht dieselbe Stufe. Commit.

### Aufgabe 6 – Handtest – ✅ ausgelesen 28.10.: 17 passt, G2 falsch (Gießkanne → Kapitel 4), C1/E1/F1/G4 später
**Stand:** Seite https://claude.ai/artifact/5YtwT3BhUmBP11xbhdcnGa, Liste `docs/archiv/vor-umps/tests/2026-10-27-essen-umzug-handtest.md`; Kiste „Zutaten aller Stationen“ (`Ash_Debug_Werkbereich`) um Ei, fünf Samen und Dünger ergänzt.
Schritte: Handtest-Seite (Artifact mit Urteils-Knöpfen) mit je einem Punkt pro Gegenstand, Rezept und Pflanze; Ergebnis in `docs/tests/`.
Commit: Handtest-Liste.

## Abschluss

STAND.md: Eintrag „Essen-Umzug“ unter Handtests; ROADMAP-Kapitel nachziehen; Landkarte `docs/README.md`. Stationen-Modelle (Mörser, Mühlstein, Kessel,
Pressfass, Vorrat) und das Kapitel Landwirtschaft (Beete, Ställe, Futter) als eigene nächste Schritte eintragen.
**Stand 28.10.:** erledigt – Bericht `docs/archiv/vor-umps/analysis/2026-10-28-essen-umzug-bericht.md`, Kapitel 14 Farming und 15 Tiere in der ROADMAP, Stationen-Modelle als vorgemerkter Einzelpunkt in STAND.md.

## Fortsetzung ohne S7even (Auftrag 28.10.: „das klingt gut“)

Stand vorher: Aufgaben 1–5 eingespielt, Handtest-Seite https://claude.ai/artifact/5YtwT3BhUmBP11xbhdcnGa (Urteile in `bewertung` lesen),
Bereich „Essen und Feld“ auf `L_AshTests` (Anleitung §57), wilde Feldfrüchte `BP_AshCollectable_Crop_*`. Alles unten ohne S7even;
jede eigene Entscheidung (Größen, Zeiten, Werte, Namen) in STAND.md als „Vorschlag, S7even kann ändern“ notieren.

**Regeln dafür:** Ash nur, wenn kein anderer Chat dort baut (ListAgents/STAND prüfen); vor jedem Skript Play und ungespeicherte Pakete
prüfen (`get_dirty_content_packages`), fremde Pakete nie speichern. Nach jedem Tabellen-Skript prüfen, ob die `.uasset` wirklich
geschrieben wurde (Änderungszeit) – `apply_loot.py` meldete am 27.10. einmal „gespeichert“ ohne zu schreiben. Tabellen-`.uasset` mit
committen; in CSV/JSON-Exporten nur eigene Zeilen (HEAD + eigene Zeilen, fremde stehen oft nur nicht im alten Export). Keine Play-Prüfketten
(Bluescreen-Gefahr bei ausgeschaltetem Bildschirm), höchstens einzelne kurze Proben. `L_AshTests` ist eine Datei für alle Objekte:
vor dem Speichern prüfen, ob dort fremde ungespeicherte Änderungen liegen (dann nicht speichern, in STAND notieren).
Lager-Karte Essen: neue Reihen nur hinten anhängen (Nummern bleiben). Vendor-Änderungen (git-ignoriert) in reference/esrpg-lehren.md und im Skript festhalten.

**A · Modelle und Symbole**
1. Zu große Bodenmodelle auf echte Größe: Mais 52 cm (→ etwa 22), Kürbis 59 (→ etwa 35), Maisschrot-Sack 59 (→ etwa 40), gekochtes Ei 30 (→ etwa 13),
   Rübe 32 (→ etwa 18). Verkleinerte Kopien in `Ash/Items/Food/<Gegenstand>/` (Eckpunkte verkleinern wie bei den Pilzen, Kollision neu),
   `ash_meshes.csv` + `apply_meshes.py --nur … --nur-drop`, Symbole neu (`render_icons.py`), Bereich neu setzen (`place_essen_bereich.py`).
2. Samen (`Building_Farming_Seeds_*`, 5 Sorten): Bodenmodell kleines Saatsäckchen aus Viking `SM_FoodBagSeed_*` (verkleinert, Korn je Sorte eingefärbt), eigene Symbole.
3. Beete `BP_Building_CropPlot_Small/Medium/Large`: Ultimate-Farming-Beet statt ESRPG-Kasten (Muster Gegenstands-BPs/Stationen, `setup_item_bps.py --stations`
   bzw. Bau-Modell in DT_BuildingObjects), Größe zu den Pflanzen-Sockeln passend; Bau-Symbole.
4. Dünger, Gießkanne, Hühner- und Schweine-Futterstelle: Modelle aus vorhandenen Paketen (in Ash: Ultimate Farming, Dungeon, Food Pack 01), Symbole.
5. Bau-Symbole der Pflanzen (Saat-Symbole in DT_BuildingObjects `Building_Farming_Plant_*`) aus den neuen Pflanzenmodellen.

**B · Werte und Texte (Vorschläge, einspielen, in STAND als Vorschlag markieren)**
6. Verderben je Sorte (heute Fleisch/Fisch 5 min, Gemüse nie): Vorschlag Fleisch/Fisch roh 20 min, gebraten 40 min, Ei 60 min, Gemüse 1–2 h, Kürbis/Kohl 3 h;
   Gemüse verdirbt zu einem passenden Gegenstand (prüfen, ob es einen verdorbenen gibt, sonst verdorbenes Fleisch nicht verwenden – dann ohne Verderben lassen).
7. Nährwert-Tabelle (Hunger/Durst/Leben je Essen, ESRPG `UseAbilityClass` bzw. DT_Abilities/DT_UsableItems): roh ungesund, gebraten am besten, verbrannt nicht
   essbar, verdorben macht krank; Tabelle als Nachschlagewerk in `docs/reference/` (Skill unterlagen-ablage), dann einspielen.
8. Deutsch: „Spoiled Meat“ → „Verdorbenes Fleisch“, Kohl-Beschreibung (Übersetzungsdatei `Content/Localization/Game/de/Game.po`, Übersetzung neu bauen wie in der
   Sprach-Arbeit); zwei Fischnamen vorschlagen (z. B. Forelle, Barsch) und eintragen; alle Bau-/Pflanzennamen auf Deutsch prüfen.

**C · Testbereich „Essen und Feld“**
9. Lagerfeuer und Kiste mit allen Zutaten und Samen in den Bereich (Platz: Westhälfte Raum Bauen, Durchgang vor der Südtür frei lassen).
10. Echtes Beet mit allen fünf Pflanzen, die nach Play-Start schnell reifen (z. B. MaxGrowthTime je Instanz kürzen, falls einstellbar; sonst eigene Test-Kinder der Pflanzen-BPs).

**D · Prüfen und aufräumen**
11. Prüfskript `Tools/archiv-altes-ash/check_essen.py`: je Essenszeile eigenes Bodenmodell + Symbol, Rezepte, Beute, Sperrliste (`check_disabled.mjs`), Pflanzen-Kollision „Complex as Simple“,
    wilde Feldfrüchte (`pflanzen_setup.py pruefen`).
12. Leistung der Pflanzen fürs Tal: Dreiecke, Nanite, Ausblend-Abstände der `FT_AshCollectable_Crop_*`; Ergebnis in die Anleitung §57.
13. Lizenzen Food Pack 01 und Food and Feast gegen den Fab-Export (`docs/fab-library/`) prüfen, `lager-lizenzen.md` nachtragen.
14. Kapitel-Bericht `docs/archiv/vor-umps/analysis/2026-10-28-essen-umzug-bericht.md` (Gebaut mit Commits, Entscheidungen, Gelernt, Fehler, Offen), STAND und ROADMAP aufräumen.

**E · Zur Auswahl vorbereiten (S7even wählt nur)**
15. Neue Reihen hinten an die Lager-Karte Essen: Getränke (Flaschen, Krüge, Fläschchen), Stationen (Mörser, Mühlstein, Alchemie-Kessel, Pressfass, Vorrat),
    Kochstelle als Lagerfeuer-Ausbau. Danach Nummern in STAND unter „Wartet auf S7even“.

Bleibt bei S7even: Handtest im Spiel, wilde Feldfrüchte ins Tal malen (Tal am Schluss).

**Erledigt 28.10.:** A1–A5, B6–B8, C9 (C10 nur leere Beete, siehe Bericht), D11–D14, E15 – Bericht `docs/archiv/vor-umps/analysis/2026-10-28-essen-umzug-bericht.md`.
