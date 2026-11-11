# Crafting: Ist-Stand und Lücken (05.10.2026)

Zweck: Faktenbasis für den „roten Faden“ beim Herstellen. Was kann man heute herstellen, wo, woraus, wie wird es freigeschaltet – und was verlangt das Konzept. Dieses Dokument bewertet nicht und empfiehlt nichts. Es ist die Grundlage für die Entscheidung über Stufen und für den Vergleich mit ARK.

Nur gelesen, nichts geändert. Der Editor wurde nicht benutzt.

## 0. Quellen und Stand der Daten

| Quelle | Stand | Hinweis |
|---|---|---|
| `Tools/ash_tables/DT_Blueprints.json` (Rezepte) | Datei 04.10. 11:44, Inhalt seit 29.09. unverändert | 250 Zeilen: 236 ESRPG + 14 eigene (`Ash_Recipe_*`) |
| `Tools/ash_tables/DT_CraftingLists.json` (Rezeptlisten) | wie oben | 11 Listen, 222 Einträge, 198 verschiedene Rezepte |
| `Tools/ash_tables/DT_Items.json` | wie oben | 278 Zeilen: 257 ESRPG + 21 eigene |
| `Tools/ash_tables/DT_LootLists.json` | Export 04.10. 11:52 | 71 Zeilen, davon 17 eigene |
| `DT_BuildingObjects.json`, `DT_BuildingLists.json` | 04.10. | 120 Bauobjekte (1 eigenes: `Ash_Bedroll`), 3 Baulisten |
| `DT_Skills.json`, `DT_Attributes.json`, `DT_TradeLists.json`, `DT_StartingEquipment.json` | 04.10. | 13 Fertigkeiten, 2 Händlerlisten |
| `ash_items_slice.csv` | 04.10. 13:08 | **neuer als der Export:** enthält `Ash_Stick`, der Export nicht |
| `ash_loot_slice.csv` | 05.10. 10:55 | **neuer als der Export:** `Ash_Bush`, `Ash_GrassTuft`, `Ash_Reed`, `Ash_Debug_Wasser` fehlen im Export |
| `ash_recipes_slice.csv`, `ash_building_slice.csv` | 29.09. | deckungsgleich mit dem Export |
| `docs/reference/crafting-stationen-rezepte.md` (29.09.) | geprüft | Alle 11 Listen stimmten am 05.10. noch Zeile für Zeile. **Nachtrag 06.10.:** nach Crafting Task 3/10 neu gebaut (`Tools/build_crafting_list.py`, Commit 19172319b) |
| `docs/archiv/esrpg/esrpg-intern.md` | 30.09. | enthält **nichts** zum Crafting-Bauteil selbst (nur Lagerfeuer-Brennstoff) |
| `docs/archiv/esrpg/esrpg-community-wissen.md` §7 | 03.10. | Tutorial-Wissen zu Tabellen und Fähigkeiten |
| `docs/decisions/0002-fertigkeiten.md` | 29.09. | Wie Erfahrung, Level und Fertigkeiten in ESRPG zusammenhängen (aus Graphen gelesen) |
| `docs/archiv/vor-umps/analysis/2026-10-04-weltobjekte-inventar.md` | 04.10. | Was im Tal steht |
| Konzept V1, Spec v2 §4.8, Fragerunde Kampf D1, Roadmap 02.10. | – | Soll-Seite |

Folge: Die Tabellen-Exporte für Items und Beute sind **einen Schritt älter** als die Slice-Dateien. Für Rezepte macht das keinen Unterschied. Vor der nächsten Auswertung einmal neu exportieren.

Alle Dateien waren lesbar. Es fehlte keine.

---

## 1. So funktioniert Herstellen heute

### 1.1 Bewiesen durch die Tabellen

**Ein Rezept hat genau diese Felder** (`DT_Blueprints`): `ID`, Name, Beschreibung, Symbol, `ResultItems` (Ergebnis), `RequiredItems` (Zutaten), `RequiredTime` (Sekunden), `Experience` (Erfahrung), `Tags`.

Es gibt **kein Feld** für: Stufe/Level, Fertigkeit, Station, benötigtes Werkzeug, Brennstoff, Qualität oder Freischaltung.

| Thema | Was die Tabellen zeigen |
|---|---|
| Wo wird ein Rezept angeboten? | Nur über `DT_CraftingLists`. Eine Liste = ein Ort. 11 Listen: `Character`, `Workbench`, `Mortar`, `Furnace`, `Campfire`, `MillStone`, `AlchemicalCauldron`, `PressBarrel`, `ResearchTable`, `Well`, `WaterStorage` |
| Figur oder Station? | Die Liste `Character` (39 Rezepte) gehört zur Figur. 23 davon stehen zusätzlich in `Workbench`. 16 gibt es nur an der Figur |
| Freischaltung über Fertigkeiten | `DT_Skills` hat pro Stufe ein Feld `BonusBlueprints` (freigeschaltete Rezepte). Es ist bei **allen 13 Fertigkeiten leer**. Auch im ersten Export vom 27.09. (15 Fertigkeiten) war es leer |
| Freischaltung über Level | Kein Feld im Rezept. Kein Rezept hängt heute am Level |
| Rezepte lernen | Es gibt 3 Gegenstände, die ein Rezept beibringen: `Quest_BoneDust_Blueprint`, `Quest_BoneMechanism_Blueprint`, `Quest_StarfishNecklace_Blueprint` (Fähigkeit `BP_Ability_AddBlueprint_*`). Die dazu passenden Rezepte `Quest_BoneDust`, `Quest_BoneMechanism`, `Quest_StarfishNecklace` stehen in keiner Liste |
| Forschungstisch | Liste `ResearchTable` hat 2 Rezepte. Sie machen aus `Component_Ancientknowledge` eine `Usable_Scrollofknowledge` oder ein `Usable_Bookofknowledge`. Diese beiden Gegenstände geben **Erfahrung** (`BP_Ability_AddExperience_Scroll/_Book`), kein Rezept |
| Zeit | 1 bis 120 Sekunden bei den angebotenen Rezepten. Meist 5 bis 30 s |
| Erfahrung | 0 bis 60 pro Rezept. Kochen und Material geben 0 bis 2, Kleidung 5 bis 60, Eisenwaffen 10 bis 40 |
| Werkzeug als Zutat | Werkzeuge kommen nur als **verbrauchte Zutat** vor: `Tool_SharpStone` in 4 Rezepten (Steinbeil, Steinhacke, Steinschaufel, `Ash_Recipe_Knife`), `Tool_Shovel` in 3 |
| Brennstoff | 6 Gegenstände tragen ein Brennstoff-Kennzeichen: `Component_Wood`, `Component_Plank`, `Ash_Wood_Oak` (Holz), `Component_PalmLeaf` (Laub), `Component_Coal` (Kohle), `Component_Fuel` (Flüssigbrennstoff). Der Text des Schmelzofens sagt: braucht Holz oder Laub, um zu laufen |
| Haltbarkeit | 75 Gegenstände haben `MaxDurability` (Werkzeuge 50–350, Waffen 70–260, Kleidung 50–480). 67 tragen das Kennzeichen `Repairable` |
| Reparatur | 2 Gegenstände: `RepairKit_Light` (1 Ladung) und `RepairKitAdvanced` (3 Ladungen). Text: auf den kaputten Gegenstand ziehen. Beide haben den Wert 0,5 und das Kennzeichen `RepairKit.Ratio` |
| Verderben | 18 Lebensmittel verderben (`CanDecay`, 240–600 s, teils mit Folge-Gegenstand, z. B. `Usable_SpoiledMeat`) |
| Bauteile | Bauteile sind **keine** hergestellten Gegenstände. Man stellt `Building_BuildingPlan` her (15 Fasern) und baut damit. Die Kosten stehen als 30 Rezepte `Modular_*` in `DT_Blueprints` (Zeit 0, XP 2–8) und hängen über `BuildingBlueprint` an den Bauobjekten |
| Ausbau von Bauteilen | 15 Holzbauteile haben `UpgradeObject` → Stein-Variante mit eigenem Kosten-Rezept (`Modular_Stone_*`) |
| Reparatur von Bauteilen | Feld `RepairBlueprint` ist bei **allen 120** Bauobjekten leer, `RepairFactor` überall 1. Der Text von `Tool_Mallet` sagt: Hammer zum Reparieren und Verbessern von Gebäuden |
| Start | `Ash_Start`: nur `Weapon_Torch`. Keine Rezepte, keine Materialien |

### 1.2 Bewiesen durch frühere Arbeit (Graphen gelesen oder im Spiel getestet)

| Aussage | Beleg |
|---|---|
| Erfahrung aus Rezepten geht in die Charakter-Erfahrung. Level-Aufstieg gibt 2 Fertigkeitspunkte | Entscheidung 0002 (Graphen gelesen) |
| Das Crafting hängt als Bauteil an der Figur, mit einem Verweis auf eine Rezeptliste (`CraftingListHandle`) | Tutorial „Blueprints“ (`IodqydzOqH4`), Community-Wissen §7 |
| Unsere 14 Rezepte erscheinen an Figur, Werkbank, Lagerfeuer und Mörser und lassen sich herstellen | Handtest Paket 5, abgenommen (Tag `week-05`) |
| Lagerfeuer: Holz brennt 20 s, Laub 5 s je Zyklus. Anzünden über Knopf „Ignite“ | `esrpg-intern.md` |
| Hammer-Symbol am Gegenstand = Haltbarkeit aufgebraucht | Community-Wissen (Bug-Thread) |
| Krug am Fluss füllen und trinken funktioniert außerhalb der Rezeptlisten (`AC_AshWater`) | Wasser-Plan 04.10., `archiv/esrpg/esrpg-changes.md` |

### 1.3 Nur angenommen (nicht belegt)

- Alles, was in einer Liste steht, ist **sofort und für jeden** herstellbar. Dafür spricht alles, gemessen wurde es nur für unsere 14 Rezepte.
- Es gibt eine Warteschlange (steht so in der Ist-Soll-Analyse vom 28.09., Quelle dort nicht genannt).
- Ein Reparatur-Kit stellt 50 % der Haltbarkeit wieder her (Deutung des Werts 0,5).
- Kaputte Gegenstände bleiben im Inventar und sind nur unbenutzbar.
- Ofen und Lagerfeuer stellen nur her, solange sie brennen.
- `Ash_Stick` ist Brennstoff (Vorlage war `Component_Wood`).
- Die Ist-Soll-Analyse nennt den Forschungstisch als Ort zum „Rezepte lernen“. Die Tabellen stützen das **nicht** (siehe 1.1).

### 1.4 Offene Fragen, die nur der Editor beantwortet (ESRPG-Graphen lesen)

1. `BP_CraftingComponent`: Gibt es eine Warteschlange? Wie viele Plätze? Läuft sie weiter, wenn man das Fenster schließt oder weggeht?
2. Wie zeigt die Oberfläche gelernte Rezepte (`BP_Ability_AddBlueprint`)? Erscheinen sie an der Figur, an einer Station oder überall? Wo werden sie gespeichert, und kommen sie im Koop beim Mitspieler an?
3. Kann eine Station Rezepte **verstecken**, bis sie gelernt sind? Oder zeigt eine Liste immer alles?
4. Brennstoff: Stellen `Furnace` und `Campfire` nur her, wenn sie brennen? Verbraucht jedes Rezept Brennstoff oder nur die Zeit?
5. Welche Rolle spielen die `Tags` im Rezept (Filter im Fenster, Reiter, sonst etwas)?
6. Reparatur-Kit: Was bedeutet 0,5 genau? Was bedeutet `RepairKit.Ratio`? Kostet Reparatur maximale Haltbarkeit?
7. Was passiert bei Haltbarkeit 0: unbenutzbar oder weg? Sinkt der Schaden vorher?
8. Bau-Reparatur und -Ausbau mit `Tool_Mallet`: Welche Kosten gelten, wenn `RepairBlueprint` leer ist?
9. Wie kamen die Schusswaffen-Rezepte (`Ranged_Pistol` usw.) früher zum Spieler? Sie stehen in keiner Liste und in keiner Fertigkeit.
10. Wer liest die Liste einer Station – steht der Listenname in der Station (`BP_Building_Workbench` usw.) als Standardwert?
11. Kann ein Rezept mehrere Ergebnisse haben (z. B. leerer Krug zurück)? Das Feld ist eine Liste, heute hat jedes Rezept genau 1 Ergebnis.
12. Welche Beute geben `BP_AshMine_Iron` und `BP_AshCollectable_Clay`? (In den Dateien war kein eigener Listenname zu finden – vermutlich erben sie den ESRPG-Standard.)
13. Welche Beute geben Buche, Kiefer und Brushify-Fichte? Es gibt nur Listen für Fichte und Eiche.

---

## 2. Stationen

| Station (Liste) | So bekommt man sie | Rezepte | Was sie herstellt | Steht im Tal? |
|---|---|---|---|---|
| Figur (`Character`) | immer dabei | 39 (3 eigene) | Steinwerkzeug, Fackel, Bauplan, einfache Waffen, Seil-Kleidung, Stationen, Truhe, Tür, Messer, Verband, Schlafrolle | – |
| Werkbank (`Workbench`) | `Character_Workbench`: 30 Holz | 139 (7 eigene) | fast alles: Bretter, Stoff, Leinen, Eisenwerkzeug, Eisenwaffen, Kleidung, Möbel, Deko, Farm-Bauten, weitere Stationen | ja, 1 am Start |
| Lagerfeuer (`Campfire`) | `Character_Campfire`: 4 Holz, 9 Stein | 9 (1 eigenes) | Fleisch und Fisch braten, Leder gerben (`Ash_Recipe_Leather`) | ja, Start + Banditenlager |
| Mörser (`Mortar`) | `Character_Mortar`: 7 Stein, 5 Fasern, 10 Holz | 10 (3 eigene) | Kräutertrank, Moos-Verband, zerriebene Blüten, Schwefel, Pulver | nur Testkarte |
| Schmelzofen (`Furnace`) | `Character_Furnace` (Figur + Werkbank): 10 Stein, 5 Feuerstein, 20 Holz, 30 Lehm | 3 | Eisenbarren, Glas, Goldbarren | nein (Deko-Ofen im Dorf ohne Funktion) |
| Mühlstein (`MillStone`) | `Workbench_Millstone`: 25 Stein, 25 Fasern, 30 Holz | 7 | dasselbe wie die 7 ESRPG-Rezepte des Mörsers, nur schneller | nein |
| Kessel (`AlchemicalCauldron`) | `Workbench_AlchemicalCauldron`: 1 Lagerfeuer, 7 Eisenbarren, 10 Wasserkrüge | 10 | Tränke, Essenz, Dünger, Flüssigbrennstoff | nein |
| Pressfass (`PressBarrel`) | `Workbench_PressBarrel`: 10 Bretter, 5 Eisenbarren, 1 Kolben | 1 | `Component_HerbalBase` (Kräuterbasis) | nein |
| Forschungstisch (`ResearchTable`) | `Workbench_ResearchTable`: 10 Bretter, 5 Eisenbarren, 15 Glas, 5 Fasern | 2 | Schriftrolle und Buch des Wissens (geben Erfahrung) | nein |
| Brunnen (`Well`) | **nicht herstellbar**, nur als Weltobjekt `BP_Well` | 1 | Krug füllen (1 s) | nur Testkarte; Dorfbrunnen ist Deko |
| Wasserspeicher (`WaterStorage`) | `Building_WaterStorage` an der Werkbank: 8 Holz, 12 Stein, 4 Eisenbarren, 18 Stoff | 1 | Krug füllen (10 s) | nein |

Summe: 222 Einträge, 198 verschiedene Rezepte.

Weitere baubare Objekte **ohne** Rezeptliste (Funktion steht nicht in den Tabellen): Kühlschrank `Building_Fridge`, Kompost `Building_CompostBin`, Beete, Hühner- und Schweinestall, Futtertröge, Übungspuppe, Rüstungsständer `Building_Mannequin`, Bärenfalle `Building_Trap`.

---

## 3. Was man heute herstellen kann

198 angebotene Rezepte ergeben 186 verschiedene Gegenstände. **Fett** = eigene Rezepte. Die vollständigen Listen stehen im Anhang A.

| Gruppe | Anzahl | davon eigene | Auffällige Einträge |
|---|---|---|---|
| Werkzeuge und Hilfsmittel | 17 | 1 | Scharfer Stein, Steinbeil, Steinhacke, Steinschaufel, Hammer `Tool_Mallet`, Bauplan, Fackel, **Messer**, Eisenbeil, Eisenhacke, Eisenschaufel, Angel, Gießkanne, Schlüssel, Dietrich, 2 Reparatur-Kits |
| Waffen und Munition | 21 | 0 | Holzkeule, Holzspeer, große Keule, Bogen, Pfeile, 2 Armbrüste, Bolzen, Schwert `Weapon_Sword`, Eisenspeer, Rapier, Zweihänder `Equipment_RoughIronSword`, Entermesser `Equipment_ElegantCutlass`, Eisenaxt, Eisenhammer, Stangenwaffe, Wurfklinge, 2 Knochenwaffen, Seestern-Axt |
| Kleidung, Rüstung, Taschen | 33 | 6 | Seil-Satz (3), Holzhut, Stoff-Satz, „Leicht-Leder“-Satz mit Eisen (5), Gold-Satz (5), 2 Zauberhüte, Beutel, Rucksack, **Leinenhemd/-hose, Wollwams/-hose, Lederwams/-hose** |
| Bauen, Möbel, Deko, Verteidigung | 51 | 1 | Bett, **Schlafrolle**, Totem, 2 Truhen, 2 Türen, Fenster, 2 Schlösser, 35 Deko-Teile (12 Bilder, 7 Teppiche, 4 Tische, 3 Hocker, 3 Töpfe, 2 Regale, 2 Fackeln, Aquarium, Schaufelständer), 3 Palisaden-Teile, Bärenfalle, Übungspuppe, Rüstungsständer |
| Stationen | 11 | 0 | siehe Abschnitt 2, dazu Kompost und Kühlschrank |
| Landwirtschaft und Tierhaltung | 15 | 0 | 3 Beete, Hühnerstall, Schweinestall, 2 Futtertröge, Schlammhaufen, 7 Zaun-Teile |
| Essen und Trinken | 10 | 0 | Fleisch braten, Krabbe braten, 4 Fische braten, 2× „verbrannt“, 2× Krug füllen. **Kein einziges zusammengesetztes Gericht** |
| Medizin und Tränke | 10 | 4 | **Verband** (2 Wege), **Kräutertrank** (2 Wege), Essenz, roter/blauer Trank, Kräutertrank über Essenz, verstärkter Kräutertrank, See-Trank |
| Materialien und Zwischenprodukte | 28 | 2 | Bretter, Stoff, **Leinen**, **Leder**, Eisenbarren, Glas, Goldbarren, Krug, Schloss-Teil, Kolben, Kräuterbasis, zerriebene Blüten, Schwefel, Pulver, Salz, Dünger, Flüssigbrennstoff, Maisschrot |
| Sonstiges | 2 | 0 | Schriftrolle und Buch des Wissens |
| **Summe** | **198** | **14** | |

### Rezepte, die es gibt, die aber niemand angeboten bekommt (52)

| Gruppe | Anzahl | Bemerkung |
|---|---|---|
| Baukosten Holz (`Modular_*`) | 15 | werden über den Bauplan benutzt, kein Fehler |
| Baukosten Stein (`Modular_Stone_*`) | 15 | Ausbau-Kosten, kein Fehler |
| Quest-Rezepte (`Quest_*`) | 5 | 3 davon lernbar über Rezept-Gegenstand |
| Schusswaffen, Munition, Sprengstoff | 17 | am 27.09. bewusst aus dem Spiel genommen (`Tools/disabled_items.csv`) |

### Gegenstände ohne Rezept (Auswahl)

`Weapon_Sword_003`, `Weapon_BoneWeapon_001/002`, `Equipment_TShirt`, `Equipment_BluePants`, 2 Kopftücher, `Usable_Sugar`, `Usable_Egg`, alle rohen Lebensmittel, alle Rohstoffe. Dazu unsere eigenen Rohstoffe (Abschnitt 4).

---

## 4. Materialkette

„Quelle im Tal“ stützt sich auf das Weltobjekte-Inventar vom 04.10. und die Beutelisten. Die Zahlen bei „Gebraucht für“ zählen über alle 250 Rezepte, also auch die nicht angebotenen.

### 4.1 Rohstoffe

| Material | Quelle | Quelle im Tal? | Gebraucht für |
|---|---|---|---|
| `Component_Wood` (Holz) | Fichte, Eichenkrone; ESRPG-Bäume | ja | 71 Rezepte: Werkzeug, Waffen, Stationen, Bauteile, Bretter |
| `Ash_Wood_Oak` (Eichenholz) | Eiche | ja | nur `Ash_Recipe_Leather` (Gerben) |
| `Ash_Stick` (Stock) | Büsche (`Ash_Bush`) | ja (~9.350 Büsche) | **nichts – kein Rezept nutzt ihn** |
| `Component_Fiber` (Fasern) | Büsche, Gras, Schilf, Kräuter, Bäume | ja | 16 Rezepte: Stoff, Leinen, Bauplan, Seil-Kleidung, Mörser |
| `Component_Stone` (Stein) | Stein- und Kupferfelsen | ja | 23 Rezepte: scharfer Stein, Lagerfeuer, Ofen, Stein-Bauteile |
| `Component_Flint` (Feuerstein) | Stein- und Kupferfelsen (40–50 %) | ja | Pfeile, Ofen, Schwefel |
| `Component_Clay` (Lehm) | Lehm-Sammelstellen (19) | ja, Beuteliste ungeprüft | Ofen (30), Beete, Töpfe |
| `Component_IronOre` (Eisenerz) | `BP_AshMine_Iron` (10) | wahrscheinlich, Beuteliste ungeprüft | Eisenbarren, leichtes Reparatur-Kit |
| `Ash_Ore_Copper` (Kupfererz) | `BP_AshMine_Copper` (14) | ja | **nichts – kein Rezept, kein Barren** |
| `Ash_Herb_Yarrow`, `Ash_Herb_Nettle`, `Ash_Herb_Moss` | Kräuter-Sammelstellen | ja | Verband, Kräutertrank |
| `Ash_Berries` | Beerensträucher | ja | Brennnessel-Trank; Essen |
| `Usable_RawMeat`, `Ash_Fur`, `Ash_Sinew`, `Ash_Bone` | Kadaver (`Ash_Carcass_Test`) | **nein** (0 Kadaver im Tal, Wolf noch ohne KI) | Fleisch braten; Fell → Leder, Schlafrolle; Sehne → Lederkleidung; **Knochen: nichts** |
| `Ash_Wool` (Wolle) | **keine Quelle** (nur Test-Kiste) | nein | Wollwams, Wollhose |
| `Component_Sand` | ESRPG-Grabstelle, Fass | nein | Glas |
| `Component_PalmLeaf` (Palmblatt) | nur ESRPG-Palmen | nein | **Holzdach** (`Modular_Roof`, `Modular_Half_Roof`), Ställe, Kompost, Puppe, Kräuterbasis |
| `Component_Coal` (Kohle) | nur Sack-Beute und Händler | nein | Pulver, Flüssigbrennstoff |
| `Component_GoldPlate` | Sand graben (5 %), Untote, Sack | nein | Goldbarren |
| `Component_RedFlowers`, `Component_BlueFlowers` | ESRPG-Blumen | nein | die ganze ESRPG-Trank-Kette |
| `Component_Starfish`, `Quest_Bones` | Strand, Untote | nein | Seestern-Axt, Knochenwaffen, zweite Armbrust, See-Trank |
| `Component_CrudeSalt` (Rohsalz) | **nirgends** in allen Tabellen | nein | Pökelsalz |
| `Usable_RawCrabMeat` | **nirgends** | nein | Krabbe braten |
| `Usable_Fish_1–4` | Angeln (zurückgestellt) | nein | Fisch braten |
| `Component_Ancientknowledge` | Kisten, Untote, Händler | nein | Schriftrolle, Buch |
| Feldfrüchte (`Component_Corn`, `_Beet`, `_Pumpkin`, `_Cabbage`, `Usable_Pepper`) | ESRPG-Beete, Saat aus ESRPG-Blumen | nein | Futter; sonst kein Rezept |

### 4.2 Zwischenprodukte

| Zwischenprodukt | Entsteht aus | Station | Gebraucht für |
|---|---|---|---|
| `Tool_SharpStone` | 3 Stein | Figur | Steinbeil, -hacke, -schaufel, **Messer** |
| `Component_Cloth` (Stoff) | 3 Fasern | Figur, Werkbank | 88 Rezepte |
| `Component_Plank` (Brett) | 2 Holz | Werkbank | 64 Rezepte |
| **`Ash_Linen`** (Leinen) | 4 Fasern | Werkbank | 7 eigene Rezepte |
| **`Ash_Leather`** (Leder) | 1 Fell + 1 Eichenholz | Lagerfeuer | Lederwams, Lederhose |
| `Component_IronIngot` (Eisenbarren) | 2 Eisenerz | Schmelzofen | 59 Rezepte (44 angebotene) |
| `Component_GoldIngot` | 1 Goldplatte | Schmelzofen | 7 angebotene Rezepte |
| `Component_Glass` | 3 Sand | Schmelzofen | Krug, Forschungstisch, Aquarium, Regal, Hühnertrog |
| `Component_Jar` (Krug) | 2 Glas | Werkbank | Wasserkrug, Flüssigbrennstoff |
| `Usable_WaterJar` | 1 Krug | Brunnen, Wasserspeicher (und am Fluss) | Kessel bauen, Tränke, Gießkanne |
| `Component_Metallock`, `Component_Piston` | je 5 Eisenbarren | Werkbank | Lagertruhe; Pressfass |
| zerriebene Blüten, `Component_Sulfur`, `Component_Powder` | Blüten; Feuerstein + Stein; Schwefel + Kohle | Mörser, Mühlstein | Tränke; **Pulver nur für die entfernten Schusswaffen** |
| `Component_HerbalBase` | 2 Palmblatt + 4 Fasern | Pressfass | Essenz |
| `Usable_DistilledEssence` | 4 + 4 zerriebene Blüten + 1 Kräuterbasis | Kessel | Kräutertrank, verstärkter Trank, See-Trank |
| `Component_CanningSalt` | Rohsalz + Schwefel | Mörser, Mühlstein | **kein Rezept nutzt es** |

### 4.3 Auffälligkeiten (Fakten)

**Materialien, die es gibt, die aber ins Leere laufen:**

- `Ash_Ore_Copper` – 14 Vorkommen im Tal, kein Rezept.
- `Ash_Bone` – fällt vom Kadaver, kein Rezept.
- `Ash_Stick` – häufigstes Sammelgut im Tal, kein Rezept.
- `Component_Powder`, `Component_Sulfur` – herstellbar, aber alle Abnehmer sind entfernt.
- `Component_CanningSalt` – herstellbar (in der Theorie), kein Abnehmer.

**Eigene Rezepte, die im Tal heute nicht herstellbar sind:**

| Rezept | Fehlende Zutat |
|---|---|
| `Ash_Recipe_Wool_Body`, `Ash_Recipe_Wool_Legs` | `Ash_Wool` hat gar keine Quelle |
| `Ash_Recipe_Leather`, `Ash_Recipe_Leather_Body`, `Ash_Recipe_Leather_Legs` | `Ash_Fur`, `Ash_Sinew` nur vom Kadaver, im Tal steht keiner |
| `Ash_Recipe_Bedroll` | braucht 2 `Ash_Fur` |
| `Ash_Recipe_HerbalDrink`, `Ash_Recipe_NettleDrink`, `Ash_Recipe_MossBandage` | Zutaten da, aber der Mörser steht nur auf der Testkarte (er ist an der Figur baubar) |

**ESRPG-Rezepte, die im Tal nicht herstellbar sind (fehlender Rohstoff):**

- Holzdach: braucht Palmblätter. **Im Tal kann man kein Holzdach bauen.** (Stein-Dach geht: nur Bretter.)
- Alles mit Glas (Krug, Forschungstisch): kein Sand. Ein Krug ist heute nur aus der Test-Kiste `Ash_Debug_Wasser` zu bekommen.
- Kessel: braucht 10 Wasserkrüge → braucht Krüge → braucht Glas.
- Pressfass-Kette, alle ESRPG-Tränke: keine Palmblätter, keine ESRPG-Blumen.
- Gold-Satz, Rapier: kein Gold.
- Krabbe, Pökelsalz: Zutat existiert nirgends.

**Im Tal herstellbar (wenn die zwei „ungeprüft“-Punkte stimmen):** Steinwerkzeug, Fackel, Bauplan, Holzwaffen, Bogen und Pfeile, Stoff- und Seil-Kleidung, Leinenkleidung, Verband, Messer, Lagerfeuer, Werkbank, Mörser, Truhe, Tür, Bett, Bretter, Möbel, Palisade, Schmelzofen, Eisenbarren und damit alle 44 Eisen-Rezepte.

---

## 5. Stufen heute

ESRPG kennt **keine Stufen als Feld**. Die Stufen unten ergeben sich nur aus Zutaten und Stationen.

| Stufe (abgeleitet) | Erkennbar an | Rezepte (ungefähr) | Beispiele |
|---|---|---|---|
| 0 – Hand, ohne Station | Liste `Character`; Holz, Stein, Fasern, Feuerstein | 39 | scharfer Stein, Steinbeil, Fackel, Hammer, Bauplan, Keule, Holzspeer, Bogen, Pfeile, Seil-Kleidung, Lagerfeuer, Werkbank, Mörser, Truhe |
| 1 – Werkbank ohne Metall | Bretter, Stoff, Leinen, Lehm | etwa 70 | Bretter, Stoff-Kleidung, eigene Kleidung, 35 Deko-Teile, Palisade, Zäune, Beete, Mühlstein |
| 2 – Eisen | Schmelzofen + `Component_IronIngot` | 44 | Eisenbeil, Eisenhacke, Schaufel, Schwert, Eisenspeer, Axt, Hammer, Stangenwaffe, Armbrust, Bolzen, Eisenhut, Eisenjacke, „Leicht-Leder“-Satz, Lagertruhe, verstärkte Tür, Schlösser, Bärenfalle, Kessel, Pressfass, Wasserspeicher |
| 3 – Gold | `Component_GoldIngot` | 7 | Rapier (`Weapon_Sword_002`), Gold-Hut, Gold-Jacke, „Dunkel-Leder“-Satz, seltener Hut |
| Seitenzweig Alchemie | Mörser → Pressfass → Kessel | 10 + 7 + 1 | Tränke; braucht Eisen für den Kessel |
| Bau | Holz → Stein (Ausbau) | 15 + 15 | Fundament, Wand, Dach, Treppe |

Ehrliche Einordnung:

- Der Weg ist heute sehr kurz: **Stein → Eisen → Gold**. Zwischen Stein und Eisen liegt nur der Ofen (Lehm).
- **Kupfer** gibt es als Erz, aber ohne Barren und ohne Rezept. **Zinn, Bronze, Stahl, Holzkohle als Brennstoff-Stufe, Leder als Rüstungsstufe** gibt es nicht.
- „Leder“-Rüstung von ESRPG besteht aus Stoff + Eisen. Der Name passt nicht zum Material.
- Eisen-Werkzeug ist in ESRPG kaum besser als Stein: Haltbarkeit 100 statt 50, Abbau-Schaden 25 statt 15.
- Gold ist in ESRPG die beste Rüstung. Das ist Piraten-Logik, keine Mittelalter-Logik.

### ESRPG-Inhalte, die nicht in ein Mittelalter-Überlebensspiel passen

| Bereich | Inhalte | Stand |
|---|---|---|
| Schusswaffen, Sprengstoff | Pistole, Donnerbüchse, Gewehr, Sturmgewehr, Granatwerfer, Bomben, Zünder, Mine, Munition (18 Gegenstände, 17 Rezepte) | schon aus Listen entfernt; Zeilen bestehen weiter |
| Reste davon | `Component_Powder` (Text: „für Schusswaffen und Sprengstoff“), `Component_Sulfur`, 4 Rezepte dazu | **noch angeboten** an Mörser und Mühlstein |
| Modern/technisch | `Building_Fridge` (Kühlschrank), `Component_Piston` (Kolben), `Component_Fuel` (Flüssigbrennstoff, 3 Rezepte), `Building_Decoration_Aqua_001` (Aquarium), `Equipment_TShirt`, `Equipment_Slippers`, Zahlenschloss-Klasse hinter `Building_Metaldoorlock` | noch angeboten |
| Tropen/Piraten | Palmblatt, Kokosnuss, Banane, Paprika, Seestern, Krabbe, Rapier, Entermesser, Kopftücher, Seestern-Axt, See-Trank | noch angeboten |
| Fantasy/Magie | 2 Zauberhüte, 10 Zauber in `DT_Items_Abilities`, 3 Magie-Fertigkeiten, Knochenwaffen, Knochenmechanismus | Teleportation entfernt; Rest vorhanden. Das Konzept will Magie selten |
| Erfahrung/Level | Schriftrolle und Buch des Wissens, Forschungstisch, Erfahrung pro Rezept | widerspricht „kein Gesamtlevel“; Umleitung auf Fertigkeiten ist für Paket 9 geplant |
| Strom | **nichts gefunden** | – |

---

## 6. Was das Konzept verlangt

### 6.1 Zusammenfassung mit Kapitel

| Kapitel | Verlangt |
|---|---|
| 7 Survival | Nahrung verdirbt, Vorratshaltung, Ausrüstungsverschleiß. **Feste Kochrezepte**, Ernährung beeinflusst Werte. Keine freie Rezeptsimulation |
| 8 Heilung | Verbände, Kräuter, Salben, Schienen. Heilkunde-Fertigkeit beeinflusst Erfolg, Dauer und Qualität |
| 9 Ausrüstung | Rüstung mit Material, Zustand, Gewicht, Schutz; Teile einzeln beschädigt; beschädigt schützt schlechter. Kleidung: Kälte- und Hitzeschutz. Mehrere Schichten. Behälter: Rucksack, Tasche, Köcher, Satteltasche |
| 10 Kampf | Waffen: Schwert, Axt, Streitkolben, Speer, Stangenwaffe, Bogen, Armbrust, Schild, Dolch, Zweihänder, improvisierte Waffen |
| 11 Progression | Keine Klassen, **kein Gesamtlevel**. Fortschritt über Fähigkeiten, Nutzung, Training, Bücher, Lehrer. Genannt: Schmieden, Heilkunde, Handwerk, Überleben |
| 12 Loot | Wichtig sind **Material, Zustand, Qualität, Handwerkskunst**. Kreaturen liefern Körperteile und Zutaten |
| 13 Verschleiß und Herstellung | Waffen verlieren Haltbarkeit, abhängig von **Material und Einsatz**; können **zerbrechen**. Reparatur braucht **Werkzeug + Material**. Kein nachträgliches Hochleveln. Qualität aus **Material + Können des Schmieds**. Schmieden per **Menü, kein Minispiel**. Rüstung: **je nach Rüstung unterschiedliche Werkbänke** |
| 14 Crafting und Berufe | „Tief, aber keine Hardcore-Simulation“. 11 Bereiche: Schmieden, Holzverarbeitung, Lederverarbeitung, Kochen, Alchemie, Bogenbau, Schneidern, Bauhandwerk, Landwirtschaft, Fallenbau, Heilkunde. Alchemie: feste Rezepte, **neue Rezepte über Bücher, Quests, Funde, Entdeckungen**. 10 Produktarten (Heiltrank, Gegengift, Stärkung, Waffengift, Salbe, Öl, gegen Kälte, gegen Hitze, gegen Krankheit, magische Elixiere) |
| 15 Sammeln | Zerlegen mit Werkzeug. Verschiedene Erze nach Region und Tiefe, seltene Erze in gefährlichen Gebieten, Werkzeugverschleiß. **Baumarten liefern verschiedene Hölzer** mit Eignung für Bau, Bögen, Möbel, Werkzeug. Angeln mit Ködern |
| 16–18 Landwirtschaft, Bau, Möbel | Felder, Ställe; freie Bauteile + Vorlagen; Mauern, Tore, Türme, Fallen; Möbel herstellbar; Flagge statt Totem |
| 19 Reisen | Karren und Boote selbst baubar, verbesserbar, reparierbar |
| 34 Story | Frühe Quests führen schrittweise ins Crafting ein |
| 38 Orden | Depots enthalten **seltene Materialien und Baupläne** |
| 44, 49 | Wirtschaft einfach, **keine tiefen Produktionsketten**; Glaubwürdigkeit vor System-Überladung |
| 48 Offen | „genaue Liste früherer Berufe“ ist bewusst offen |

Ergänzende Festlegungen außerhalb des Konzepts:

- Spec v2 §4.8 (Slice): Stationen **Werkbank, Lagerfeuer, Mörser**; etwa 25 Rezepte (Steinaxt, Steinhacke, Messer, Speer, Holzbogen, Pfeile, Eisenschwert, Eisenaxt, Fackel, Verband, Kräutertrank, Schlafrolle, Kleidung aus Leinen/Wolle/Leder, Lagerfeuer, Bauteile). Ressourcen: 2 Holzarten, Stein, **2 Erze**, 3 Kräuter, Beeren.
- Fragerunde 2.4 und Entscheidung 0002: 7 Fertigkeiten (Nahkampf, Fernkampf, Überleben, **Handwerk**, **Schmieden**, **Heilkunde**, Schleichen), Stufe 1–10 durch Nutzung. Rezept-Erfahrung soll in „Handwerk“ fließen. Rezepte können über `BonusBlueprints` an Fertigkeitsstufen hängen. Noch nicht gebaut (Paket 9).
- Fragerunde Kampf D1 (04.10.): Waffen nutzen sich ab; **Reparatur an der Werkbank, kostet Material**. Noch nicht gebaut.
- Ist-Soll-Analyse und Roadmap: **Qualitätsstufen** erst P1, gedacht als drei Item-Zeilen (grob/gut/meisterhaft). Neue Stationen als Tabellenzeilen (Amboss, Gerbgestell, Webstuhl) – nur als Idee notiert.

### 6.2 Lückentabelle

| Konzept-Anforderung | Heute vorhanden? | Lücke |
|---|---|---|
| Herstellen per Menü, kein Minispiel (13) | ja | – |
| Feste Rezepte (7, 14) | ja | – |
| Haltbarkeit bei Waffen, Werkzeug, Kleidung (13) | ja, 75 Gegenstände | hängt nur am Gegenstand, nicht an Material oder Einsatz-Art |
| Waffen können zerbrechen (13) | unklar | Verhalten bei 0 nicht belegt (Frage 7) |
| Reparatur braucht Werkzeug + Material (13, D1) | teilweise: 2 Reparatur-Kits | keine Reparatur an der Werkbank, kein Werkzeug nötig, Kosten nicht je Gegenstand |
| Qualität aus Material + Können (12, 13) | **nein** | kein Qualitätsfeld, keine Varianten |
| Kein Hochleveln von Waffen (13) | ja (es gibt kein Aufwerten) | – |
| Unterschiedliche Werkbänke je Rüstung (13) | **nein** | alle Kleidung und Rüstung an der einen Werkbank; kein Amboss, kein Gerbgestell, kein Webstuhl |
| 11 Berufsbereiche (14) | nur als Rezepte verteilt | kein Beruf als System; keine Fertigkeit „Handwerk“/„Schmieden“/„Heilkunde“ gebaut |
| Schmieden (14) | Eisenbarren + 44 Rezepte an der Werkbank | keine Schmiede, nur ein Metall, kein Können |
| Holzverarbeitung (14, 15) | Bretter | Eichenholz und Stock ohne Nutzen für Bau, Bogen, Werkzeug |
| Lederverarbeitung (14) | 1 Gerb-Rezept am Lagerfeuer | keine Station; Fell-Quelle fehlt im Tal |
| Kochen mit festen Gerichten (7, 14) | nur „braten“ (8 Rezepte) | kein Gericht aus mehreren Zutaten, keine Wirkung auf Werte |
| Alchemie mit 10 Produktarten (14) | Heiltrank-artige Tränke | kein Gegengift, Gift, Salbe, Öl, Kälte-/Hitze-/Krankheitsmittel; ESRPG-Kette im Tal ohne Rohstoffe |
| Neue Rezepte über Bücher, Quests, Funde (14, 38) | Technik da (`BP_Ability_AddBlueprint`, 3 Quest-Beispiele) | kein eigenes lernbares Rezept; alles Angebotene ist sofort bekannt |
| Bogenbau (14) | Bogen, 2 Armbrüste, Pfeile, Bolzen | Bogen aus Holz + Stoff, keine Sehne, kein besonderes Holz |
| Schneidern (14) | Stoff, Leinen, 33 Kleidungs-Rezepte | Wolle ohne Quelle; keine Station |
| Bauhandwerk (14, 17) | Bauplan, Holz → Stein, Möbel | Holzdach braucht Palmblätter; Flagge fehlt; keine Vorlagen |
| Landwirtschaft (14, 16) | 15 ESRPG-Bauten | nichts davon im Tal nutzbar (Saat, Palmblatt) |
| Fallenbau (14, 17) | 1 Bärenfalle (Eisen) | sonst nichts |
| Heilkunde (8, 14) | Verband (2 Wege), Kräutertrank | keine Salbe, Schiene; keine Fertigkeit |
| Verschiedene Erze (15) | Eisen; Kupfer nur als Erz | Kupfer ohne Verwendung; Spec nennt „2 Erze“ |
| Hölzer mit Eignung (15) | 2 Holz-Gegenstände | Eignung nicht abgebildet; Buche/Kiefer ohne eigenes Holz |
| Kreaturen liefern Zutaten (12) | Fell, Sehne, Knochen definiert | Knochen ohne Verwendung; „Essenz“ aus der Spec fehlt |
| Waffenarten (10) | Schwert, Axt, Hammer, Speer, Stangenwaffe, Bogen, Armbrust, Zweihänder, Keule | kein Dolch (Messer ist Werkzeug), kein Schild (bewusst P1), kein Streitkolben |
| Behälter (9) | Beutel, Rucksack | kein Köcher, keine Satteltasche |
| Kein Gesamtlevel (11) | ESRPG vergibt Erfahrung pro Rezept → Level | Umleitung geplant (Paket 9), nicht gebaut |
| Crafting-Einführung über Quests (34) | Quest-Baustein „Crafting“ existiert in ESRPG | keine Quest gebaut |
| Karren, Boote baubar (19) | nein | P1/P2 |
| Slice: ~25 Rezepte an 3 Stationen (Spec 4.8) | alle genannten Rezepte existieren | Mörser nicht im Tal; Fell/Wolle ohne Quelle im Tal; „Axt (Eisen)“ gibt es als Werkzeug und als Waffe – welche gemeint ist, ist nicht festgelegt |

---

## 7. Offene Entscheidungen für den roten Faden

Neutral, ohne Empfehlung.

| # | Entscheidung | Möglichkeiten |
|---|---|---|
| 1 | **Wie viele Stufen, und aus welchem Material?** | a) kurz wie heute: Stein → Eisen · b) Stein → Kupfer → Eisen (Kupfer bekommt Barren und Rezepte) · c) Stein → Kupfer → Bronze → Eisen → Stahl (mehr Erze, mehr Öfen) |
| 2 | **Was trennt die Stufen?** | a) nur Material (wer Erz hat, kann es) · b) Material + Station (Amboss, Schmiede) · c) Material + Station + Fertigkeitsstufe |
| 3 | **Wie werden Rezepte freigeschaltet?** | a) alles sofort bekannt (heute) · b) über Fertigkeitsstufen (`BonusBlueprints`, wie ARKs Engramme, nur ohne Punkte) · c) über gefundene oder gekaufte Rezept-Gegenstände (`BP_Ability_AddBlueprint`) · d) Mischung: Grundrezepte sofort, bessere gelernt |
| 4 | **Berufe: wie viele Fertigkeiten fürs Herstellen?** | a) eine („Handwerk“) · b) drei wie beschlossen (Handwerk, Schmieden, Heilkunde) · c) eine je Konzept-Bereich (bis 11) |
| 5 | **Was tut eine Handwerks-Fertigkeit?** | a) schaltet Rezepte frei · b) verbessert Qualität · c) spart Zeit oder Material · Kombinationen möglich |
| 6 | **Stationen-Liste** | a) bei 3 bleiben (Werkbank, Lagerfeuer, Mörser) + Ofen · b) eigene Stationen je Beruf (Amboss, Gerbgestell, Webstuhl, Kochstelle, Alchemie-Tisch) · c) Werkbank in Ausbaustufen statt vieler Stationen |
| 7 | **Was passiert mit den 139 Werkbank-Rezepten?** | a) Liste lassen · b) auf neue Stationen verteilen · c) stark kürzen |
| 8 | **Welche ESRPG-Inhalte verschwinden?** (Abschnitt 5) | a) nur aus den Listen nehmen (Zeilen bleiben, wie bei den Schusswaffen) · b) Zeilen behalten und umbenennen/umdeuten (Kühlschrank → Vorratsgrube) · c) nichts tun, bis Ersatz da ist. Je Bereich einzeln: Pulver/Schwefel, Kühlschrank, Kolben, Flüssigbrennstoff, Aquarium, Tropen-Kram, Gold-Rüstung, Zauberhüte, Forschungstisch |
| 9 | **Rohstoffe ohne Zweck** (Kupfer, Knochen, Stock) | a) Rezepte dafür schaffen · b) vorerst nicht mehr ausgeben · c) lassen (Vorrat für später) |
| 10 | **Rohstoffe ohne Quelle** (Wolle, Fell im Tal, Sand, Krug, Dach-Material) | a) Quelle ins Tal bringen (Schaf, Wolf-Kadaver, Sand am Ufer, Schilf/Stroh fürs Dach) · b) Rezepte auf vorhandene Rohstoffe umstellen · c) über Händler lösen |
| 11 | **Qualitätsstufen** | a) keine (nur Material zählt) · b) 3 Stufen als eigene Item-Zeilen (grob/gut/meisterhaft; Idee aus der Ist-Soll-Analyse) · c) Qualität als Wert am Gegenstand (braucht neue Technik). Dazu: schon im Slice oder erst P1? |
| 12 | **Reparatur** | a) Reparatur-Kits wie ESRPG · b) an der Werkbank gegen Material (beschlossen in Fragerunde Kampf D1) · c) beides. Dazu: kostet Reparatur maximale Haltbarkeit? Braucht sie ein Werkzeug (Konzept 13)? |
| 13 | **Haltbarkeit bei 0** | a) Gegenstand zerbricht und ist weg · b) bleibt kaputt und reparierbar · c) je nach Qualität |
| 14 | **Brennstoff** | a) Holz reicht für alles · b) Holzkohle als eigene Stufe für Metall · c) Brennstoff nur als Zeit, ohne Verbrauch |
| 15 | **Holzarten** | a) ein Holz für alles · b) 2 Hölzer mit Zweck (heute: Eiche nur zum Gerben) · c) Holz je Baumart mit Eignung (Konzept 15) |
| 16 | **Kochen** | a) nur braten (heute) · b) wenige feste Gerichte mit Wirkung · c) eigene Kochstelle mit Rezept-Stufen |
| 17 | **Alchemie/Heilkunde** | a) bei Verband + Kräutertrank am Mörser bleiben · b) ESRPG-Kette (Mörser → Pressfass → Kessel) auf unsere Kräuter umbauen · c) neue, kürzere Kette |
| 18 | **Erfahrung pro Rezept** | a) geht in „Handwerk“ (Plan Paket 9) · b) geht in die Fertigkeit des jeweiligen Berufs · c) Herstellen gibt keine Erfahrung |
| 19 | **Warteschlange und Zeiten** | a) ESRPG-Zeiten lassen (Sekunden) · b) Zeiten je Stufe deutlich länger · c) Stationen arbeiten weiter, während man weg ist (erst nach Editor-Prüfung klar) |
| 20 | **Wie viel davon gehört in den Slice?** | a) Slice bleibt bei Spec 4.8 (3 Stationen, ~25 Rezepte), Faden nur als Plan · b) eine zusätzliche Stufe (Kupfer oder Eisen) schon im Slice spielbar · c) Slice-Liste neu schneiden |

---

## Anhang A – Alle 198 angebotenen Rezepte

Zeiten in Sekunden. **Fett** = eigenes Rezept. „Angeboten bei“ nennt alle Listen, in denen das Rezept steht.

### A.1 Werkzeuge/Hilfsmittel (17)

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP | Angeboten bei |
|---|---|---|---|---|---|
| `Character_SharpStone` | 1 Tool_SharpStone | 3 Component_Stone | 5 | 1 | Figur |
| `Character_StoneHatchet` | 1 Tool_StoneHatchet | 5 Component_Wood, 1 Tool_SharpStone, 1 Component_Cloth | 5 | 3 | Figur, Werkbank |
| `Character_StonePickaxe` | 1 Tool_StonePickaxe | 5 Component_Wood, 1 Tool_SharpStone, 1 Component_Cloth | 5 | 3 | Figur, Werkbank |
| `Character_StoneShovel` | 1 Tool_StoneShovel | 5 Component_Wood, 1 Tool_SharpStone, 1 Component_Cloth | 5 | 3 | Figur, Werkbank |
| `Weapon_Torch` | 1 Weapon_Torch | 3 Component_Wood, 1 Component_Cloth | 8 | 0.1 | Figur, Werkbank |
| `Character_Mallet` | 1 Tool_Mallet | 3 Component_Wood | 4 | 3 | Figur, Werkbank |
| `Character_BuildingPlan` | 1 Building_BuildingPlan | 15 Component_Fiber | 5 | 1 | Figur, Werkbank |
| `Character_Key` | 1 Component_Key | 1 Component_IronIngot | 5 | 3 | Figur, Werkbank |
| `RepairKit_Light` | 1 RepairKit_Light | 6 Component_Wood, 4 Component_Cloth, 5 Component_IronOre | 24 | 0.5 | Figur |
| **Ash_Recipe_Knife** (eigen) | 1 Ash_Knife | 1 Tool_SharpStone, 2 Component_Wood, 3 Component_Fiber | 5 | 5 | Figur |
| `Workbench_MetalHatchet` | 1 Tool_MetalHatchet | 5 Component_Wood, 3 Component_IronIngot | 6 | 10 | Werkbank |
| `Workbench_MetalPickaxe` | 1 Tool_MetalPickaxe | 5 Component_Wood, 3 Component_IronIngot | 6 | 10 | Werkbank |
| `Usable_WateringCan` | 1 Usable_WateringCan | 4 Component_IronIngot, 12 Component_Cloth, 6 Usable_WaterJar | 30 | 5 | Werkbank |
| `Usable_FishingRod` | 1 Usable_FishingRod | 1 Component_Wood, 6 Component_Cloth, 1 Component_IronIngot | 12 | 1 | Werkbank |
| `Workbench_Shovel` | 1 Tool_Shovel | 5 Component_Wood, 5 Component_IronIngot | 5 | 10 | Werkbank |
| `Workbench_LockPick` | 1 Component_LockPick | 1 Component_IronIngot | 3 | 3 | Werkbank |
| `RepairKitAdvanced` | 1 RepairKitAdvanced | 18 Component_IronIngot, 12 Component_Cloth | 60 | 1.5 | Werkbank |

### A.2 Waffen/Munition (21)

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP | Angeboten bei |
|---|---|---|---|---|---|
| `Character_WoodenClub` | 1 Weapon_Club_001 | 8 Component_Wood | 5 | 5 | Figur, Werkbank |
| `Character_WoodenSpear` | 1 Weapon_WoodenSpear | 8 Component_Wood | 10 | 5 | Figur, Werkbank |
| `Character_BrokenShovel` | 1 Weapon_BrokenShovel | 1 Tool_Shovel | 5 | 5 | Figur, Werkbank |
| `Equipment_BigClub` | 1 Equipment_BigClub | 16 Component_Wood | 18 | 5 | Figur |
| `Weapon_Starfish_Axe` | 1 Weapon_Starfish_Axe | 6 Component_Plank, 1 Component_Starfish | 12 | 6 | Figur |
| `Weapon_Bone_Hammer` | 1 Weapon_Bone_Hammer | 6 Component_Wood, 4 Quest_Bones, 1 Component_Cloth | 13 | 6 | Figur |
| `Weapon_Bone_Polearm` | 1 Weapon_Bone_Polearm | 7 Component_Wood, 5 Quest_Bones | 14 | 6 | Figur |
| `Weapon_Bow` | 1 Weapon_Bow | 6 Component_Wood, 12 Component_Cloth | 30 | 1 | Figur, Werkbank |
| `Weapon_Crossbow_002` | 1 Weapon_Crossbow_002 | 8 Quest_Bones, 3 Component_Wood, 4 Component_Cloth | 45 | 2 | Figur, Werkbank |
| `Ammo_Arrow` | 5 Ammo_Arrow | 1 Component_Wood, 5 Component_Flint | 10 | 0.01 | Figur, Werkbank |
| `Workbench_Sword` | 1 Weapon_Sword | 3 Component_Wood, 5 Component_IronIngot | 6 | 10 | Werkbank |
| `Workbench_MetalSpear` | 1 Weapon_MetalSpear | 7 Component_Wood, 10 Component_IronIngot, 3 Component_Cloth | 15 | 12 | Werkbank |
| `Equipment_Rapier` | 1 Weapon_Sword_002 | 1 Component_Wood, 4 Component_IronIngot, 3 Component_GoldIngot | 30 | 30 | Werkbank |
| `Equipment_RoughIronSword` | 1 Equipment_RoughIronSword | 8 Component_Cloth, 1 Component_Wood, 15 Component_IronIngot | 30 | 30 | Werkbank |
| `Equipment_ElegantCutlass` | 1 Equipment_ElegantCutlass | 12 Component_Cloth, 1 Component_Wood, 20 Component_IronIngot | 55 | 40 | Werkbank |
| `Weapon_Metal_Axe` | 1 Weapon_Metal_Axe | 5 Component_Wood, 12 Component_IronIngot, 4 Component_Cloth | 12 | 15 | Werkbank |
| `Weapon_Metal_Hammer` | 1 Weapon_Metal_Hammer | 6 Component_Wood, 14 Component_IronIngot, 3 Component_Cloth | 14 | 18 | Werkbank |
| `Weapon_Metal_Polearm` | 1 Weapon_Metal_Polearm | 5 Component_Wood, 15 Component_IronIngot, 4 Component_Cloth | 12 | 14 | Werkbank |
| `Weapon_Crossbow` | 1 Weapon_Crossbow | 6 Component_Plank, 3 Component_IronIngot, 12 Component_Cloth | 60 | 4 | Werkbank |
| `Ammo_Bolt` | 5 Ammo_Bolt | 3 Component_Wood, 1 Component_IronIngot | 5 | 0.15 | Werkbank |
| `Weapon_ThrowingBlade` | 1 Weapon_ThrowingBlade | 1 Component_IronIngot, 2 Component_Cloth | 16 | 1 | Werkbank |

### A.3 Kleidung/Rüstung/Taschen (33)

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP | Angeboten bei |
|---|---|---|---|---|---|
| `Equipment_WoodenHat` | 1 Equipment_WoodenHat | 5 Component_Wood | 15 | 15 | Figur, Werkbank |
| `Equipment_RopePants` | 1 Equipment_RopePants | 12 Component_Fiber, 3 Component_Cloth | 8 | 8 | Figur |
| `Equipment_RopeGloves` | 1 Equipment_RopeGloves | 8 Component_Fiber | 5 | 5 | Figur |
| `Equipment_RopeShoes` | 1 Equipment_RopeShoes | 10 Component_Fiber | 5 | 5 | Figur |
| `Equipment_Backpack_Bag` | 1 Equipment_Backpack_Bag | 30 Component_Cloth, 8 Component_Fiber | 18 | 1 | Figur, Werkbank |
| `Equipment_Backpack_Backpack` | 1 Equipment_Backpack_Backpack | 36 Component_Plank, 42 Component_Cloth, 14 Component_IronIngot | 80 | 2 | Figur, Werkbank |
| `Equipment_Head` | 1 Equipment_Head | 6 Component_Cloth | 12 | 12 | Werkbank |
| `Equipment_BlueHat` | 1 Equipment_BlueHat | 6 Component_Cloth | 12 | 12 | Werkbank |
| `Equipment_RareHat` | 1 Equipment_RareHat | 15 Component_Cloth, 5 Component_GoldIngot | 60 | 60 | Werkbank |
| `Equipment_MagicHat_1` | 1 Equipment_MagicHat_1 | 12 Component_Cloth | 24 | 2 | Werkbank |
| `Equipment_MagicHat_2` | 1 Equipment_MagicHat_2 | 12 Component_Cloth | 24 | 2 | Werkbank |
| `Equipment_Body` | 1 Equipment_Body | 25 Component_Cloth | 20 | 20 | Werkbank |
| `Equipment_Hands` | 1 Equipment_Hands | 5 Component_Cloth | 10 | 10 | Werkbank |
| `Equipment_Pants` | 1 Equipment_Pants | 8 Component_Cloth | 10 | 10 | Werkbank |
| `Equipment_Slippers` | 1 Equipment_Slippers | 3 Component_Cloth | 10 | 8 | Werkbank |
| `Equipment_LeatherShoes` | 1 Equipment_LeatherShoes | 5 Component_Cloth | 10 | 10 | Werkbank |
| `Equipment_Feet` | 1 Equipment_Feet | 10 Component_Cloth, 2 Component_IronIngot | 15 | 15 | Werkbank |
| `Equipment_MetalHat` | 1 Equipment_MetalHat | 1 Component_Cloth, 6 Component_IronIngot | 20 | 20 | Werkbank |
| `Equipment_MetalJacket` | 1 Equipment_MetalJacket | 25 Component_Cloth, 10 Component_IronIngot | 35 | 35 | Werkbank |
| `Equipment_LightLeatherGloves` | 1 Equipment_LightLeatherGloves | 7 Component_Cloth, 3 Component_IronIngot | 15 | 15 | Werkbank |
| `Equipment_LightLeatherPants` | 1 Equipment_LightLeatherPants | 10 Component_Cloth, 3 Component_IronIngot | 20 | 20 | Werkbank |
| `Equipment_LightLeatherBoots` | 1 Equipment_LightLeatherBoots | 15 Component_Cloth, 5 Component_IronIngot | 25 | 25 | Werkbank |
| `Equipment_GoldHat` | 1 Equipment_GoldHat | 1 Component_Cloth, 6 Component_GoldIngot | 25 | 25 | Werkbank |
| `Equipment_GoldJacket` | 1 Equipment_GoldJacket | 35 Component_Cloth, 5 Component_IronIngot, 15 Component_GoldIngot | 60 | 60 | Werkbank |
| `Equipment_DarkLeatherGloves` | 1 Equipment_DarkLeatherGloves | 7 Component_Cloth, 3 Component_IronIngot, 1 Component_GoldIngot | 25 | 25 | Werkbank |
| `Equipment_DarkLeatherPants` | 1 Equipment_DarkLeatherPants | 10 Component_Cloth, 3 Component_IronIngot, 1 Component_GoldIngot | 30 | 30 | Werkbank |
| `Equipment_DarkLeatherBoots` | 1 Equipment_DarkLeatherBoots | 15 Component_Cloth, 5 Component_IronIngot, 1 Component_GoldIngot | 35 | 35 | Werkbank |
| **Ash_Recipe_Linen_Body** (eigen) | 1 Ash_Cloth_Linen_Body | 6 Ash_Linen | 10 | 8 | Werkbank |
| **Ash_Recipe_Linen_Legs** (eigen) | 1 Ash_Cloth_Linen_Legs | 5 Ash_Linen | 10 | 8 | Werkbank |
| **Ash_Recipe_Wool_Body** (eigen) | 1 Ash_Cloth_Wool_Body | 6 Ash_Wool, 2 Ash_Linen | 15 | 12 | Werkbank |
| **Ash_Recipe_Wool_Legs** (eigen) | 1 Ash_Cloth_Wool_Legs | 5 Ash_Wool, 2 Ash_Linen | 15 | 12 | Werkbank |
| **Ash_Recipe_Leather_Body** (eigen) | 1 Ash_Cloth_Leather_Body | 6 Ash_Leather, 2 Ash_Sinew | 20 | 15 | Werkbank |
| **Ash_Recipe_Leather_Legs** (eigen) | 1 Ash_Cloth_Leather_Legs | 5 Ash_Leather, 2 Ash_Sinew | 20 | 15 | Werkbank |

### A.4 Bauen/Möbel/Deko/Verteidigung (51)

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP | Angeboten bei |
|---|---|---|---|---|---|
| `Workbench_Bed` | 1 Building_Bed | 12 Component_Wood, 5 Component_Cloth | 7 | 5 | Figur, Werkbank |
| `Character_Totem` | 1 Building_Totem | 10 Component_Wood | 6 | 5 | Figur, Werkbank |
| `Character_Chest` | 1 Building_Chest | 15 Component_Wood | 7 | 4 | Figur, Werkbank |
| `Character_Door` | 1 Building_Door | 10 Component_Wood | 6 | 5 | Figur, Werkbank |
| `Character_SimpleDoorLock` | 1 Building_Simpledoorlock | 5 Component_Wood, 10 Component_Fiber | 3 | 5 | Figur, Werkbank |
| `Character_Window` | 1 Building_Window | 4 Component_Plank | 4 | 3 | Figur |
| **Ash_Recipe_Bedroll** (eigen) | 1 Ash_Bedroll | 2 Ash_Fur, 4 Ash_Linen | 10 | 10 | Figur |
| `Workbench_Dummy` | 1 Building_Dummy | 10 Component_Wood, 1 Component_IronIngot, 10 Component_Cloth, 8 Component_PalmLeaf | 13 | 4 | Werkbank |
| `Workbench_StorageChest` | 1 Building_StorageChest | 15 Component_Plank, 5 Component_IronIngot, 1 Component_Metallock | 14 | 9 | Werkbank |
| `Workbench_Reinforced_Door` | 1 Building_Reinforced_Door | 5 Component_Plank, 4 Component_IronIngot | 9 | 7 | Werkbank |
| `Building_Mannequin` | 1 Building_Mannequin | 18 Component_Wood, 4 Component_IronIngot | 60 | 1 | Werkbank |
| `Workbench_MetalDoorLock` | 1 Building_Metaldoorlock | 5 Component_Wood, 3 Component_IronIngot | 6 | 10 | Werkbank |
| `Building_Trap` | 1 Building_Trap | 6 Component_IronIngot | 28 | 1 | Werkbank |
| `Building_Decoration_Aqua_001` | 1 Building_Decoration_Aqua_001 | 12 Component_Plank, 8 Usable_WaterJar, 24 Component_Glass, 2 Component_Stone | 120 | 2 | Werkbank |
| `Building_Decoration_Picture_001` | 1 Building_Decoration_Picture_001 | 4 Component_Plank, 12 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_002` | 1 Building_Decoration_Picture_002 | 4 Component_Plank, 12 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_003` | 1 Building_Decoration_Picture_003 | 4 Component_Plank, 16 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_004` | 1 Building_Decoration_Picture_004 | 4 Component_Plank, 16 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_005` | 1 Building_Decoration_Picture_005 | 4 Component_Plank, 16 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_006` | 1 Building_Decoration_Picture_006 | 4 Component_Plank, 16 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_007` | 1 Building_Decoration_Picture_007 | 4 Component_Plank, 8 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_008` | 1 Building_Decoration_Picture_008 | 4 Component_Plank, 8 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_009` | 1 Building_Decoration_Picture_009 | 4 Component_Plank, 8 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_010` | 1 Building_Decoration_Picture_010 | 4 Component_Plank, 18 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_011` | 1 Building_Decoration_Picture_011 | 4 Component_Plank, 18 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Picture_012` | 1 Building_Decoration_Picture_012 | 4 Component_Plank, 18 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Wall_Torch` | 1 Building_Decoration_Wall_Torch | 6 Component_Wood, 1 Component_Cloth | 38 | 1 | Werkbank |
| `Building_Decoration_Standing_Torch` | 1 Building_Decoration_Standing_Torch | 8 Component_Wood, 1 Component_Cloth | 40 | 1 | Werkbank |
| `Building_Decoration_Table_001` | 1 Building_Decoration_Table_001 | 8 Component_Plank | 35 | 1 | Werkbank |
| `Building_Decoration_Table_002` | 1 Building_Decoration_Table_002 | 6 Component_Plank | 28 | 1 | Werkbank |
| `Building_Decoration_Table_003` | 1 Building_Decoration_Table_003 | 8 Component_Plank, 6 Component_Cloth | 35 | 1 | Werkbank |
| `Building_Decoration_Table_004` | 1 Building_Decoration_Table_004 | 12 Component_Plank, 8 Component_Cloth, 2 Ammo_Bolt | 40 | 1.5 | Werkbank |
| `Building_Decoration_Stool_001` | 1 Building_Decoration_Stool_001 | 4 Component_Plank | 20 | 1 | Werkbank |
| `Building_Decoration_Stool_002` | 1 Building_Decoration_Stool_002 | 4 Component_Plank, 5 Component_Cloth | 23 | 1 | Werkbank |
| `Building_Decoration_Stool_003` | 1 Building_Decoration_Stool_003 | 4 Component_Plank | 25 | 1 | Werkbank |
| `Building_Decoration_Carpet_001` | 1 Building_Decoration_Carpet_001 | 12 Component_Cloth | 35 | 1 | Werkbank |
| `Building_Decoration_Carpet_002` | 1 Building_Decoration_Carpet_002 | 12 Component_Cloth | 35 | 1 | Werkbank |
| `Building_Decoration_Carpet_003` | 1 Building_Decoration_Carpet_003 | 12 Component_Cloth | 35 | 1 | Werkbank |
| `Building_Decoration_Carpet_004` | 1 Building_Decoration_Carpet_004 | 12 Component_Cloth | 35 | 1 | Werkbank |
| `Building_Decoration_Carpet_005` | 1 Building_Decoration_Carpet_005 | 10 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Carpet_006` | 1 Building_Decoration_Carpet_006 | 10 Component_Cloth | 30 | 1 | Werkbank |
| `Building_Decoration_Carpet_007` | 1 Building_Decoration_Carpet_007 | 5 Component_Cloth | 15 | 0.5 | Werkbank |
| `Building_Decoration_Pot_001` | 1 Building_Decoration_Pot_001 | 4 Component_Clay, 18 Component_Fiber | 26 | 0.5 | Werkbank |
| `Building_Decoration_Pot_002` | 1 Building_Decoration_Pot_002 | 4 Component_Clay, 8 Component_RedFlowers, 2 Component_Plank | 22 | 0.35 | Werkbank |
| `Building_Decoration_Pot_003` | 1 Building_Decoration_Pot_003 | 4 Component_Clay, 8 Component_BlueFlowers, 2 Component_Plank | 22 | 0.35 | Werkbank |
| `Building_Decoration_Shelf_001` | 1 Building_Decoration_Shelf_001 | 2 Component_Plank, 6 Component_Glass | 18 | 1 | Werkbank |
| `Building_Decoration_Shelf_002` | 1 Building_Decoration_Shelf_002 | 2 Component_Plank, 16 Component_Cloth | 18 | 1 | Werkbank |
| `Building_Decoration_ShovelStand` | 1 Building_Decoration_ShovelStand | 1 Tool_Shovel, 8 Quest_Bones, 4 Component_Cloth | 12 | 1 | Werkbank |
| `Building_SpikedWall` | 1 Building_SpikedWall | 6 Component_Wood | 20 | 1 | Werkbank |
| `Building_SpikedWall_Fortified` | 1 Building_SpikedWall_Fortified | 10 Component_Wood | 20 | 1 | Werkbank |
| `Building_SpikedWall_Gate` | 1 Building_SpikedWall_Gate | 12 Component_Wood, 18 Component_Cloth | 20 | 1 | Werkbank |

### A.5 Stationen (11)

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP | Angeboten bei |
|---|---|---|---|---|---|
| `Character_Campfire` | 1 Building_Campfire | 4 Component_Wood, 9 Component_Stone | 8 | 4 | Figur |
| `Character_Workbench` | 1 Building_Workbench | 30 Component_Wood | 12 | 10 | Figur |
| `Character_Furnace` | 1 Building_Furnace | 10 Component_Stone, 5 Component_Flint, 20 Component_Wood, 30 Component_Clay | 12 | 18 | Figur, Werkbank |
| `Character_Mortar` | 1 Building_Mortar | 7 Component_Stone, 5 Component_Fiber, 10 Component_Wood | 10 | 7 | Figur |
| `Workbench_Millstone` | 1 Building_MillStone | 25 Component_Stone, 25 Component_Fiber, 30 Component_Wood | 25 | 25 | Werkbank |
| `Workbench_ResearchTable` | 1 Building_ResearchTable | 10 Component_Plank, 5 Component_IronIngot, 15 Component_Glass, 5 Component_Fiber | 45 | 14 | Werkbank |
| `Workbench_CompostBin` | 1 Building_CompostBin | 10 Component_Plank, 15 Component_Fiber, 5 Component_PalmLeaf | 9 | 5 | Werkbank |
| `Workbench_Fridge` | 1 Building_Fridge | 10 Component_Plank, 10 Component_Cloth, 3 Component_IronIngot, 1 Component_Stone | 17 | 6 | Werkbank |
| `Workbench_PressBarrel` | 1 Building_PressBarrel | 10 Component_Plank, 5 Component_IronIngot, 1 Component_Piston | 18 | 12 | Werkbank |
| `Workbench_AlchemicalCauldron` | 1 Building_AlchemicalCauldron | 1 Building_Campfire, 7 Component_IronIngot, 10 Usable_WaterJar | 25 | 12 | Werkbank |
| `Building_WaterStorage` | 1 Building_WaterStorage | 8 Component_Wood, 12 Component_Stone, 4 Component_IronIngot, 18 Component_Cloth | 90 | 5 | Werkbank |

### A.6 Landwirtschaft/Tierhaltung (15)

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP | Angeboten bei |
|---|---|---|---|---|---|
| `Building_Farming_CropPlot_Small` | 1 Building_Farming_CropPlot_Small | 4 Component_Plank, 12 Component_Cloth, 24 Component_Clay | 18 | 1 | Werkbank |
| `Building_Farming_CropPlot_Medium` | 1 Building_Farming_CropPlot_Medium | 8 Component_Plank, 24 Component_Cloth, 48 Component_Clay | 28 | 2 | Werkbank |
| `Building_Farming_CropPlot_Large` | 1 Building_Farming_CropPlot_Large | 12 Component_Plank, 32 Component_Cloth, 60 Component_Clay | 38 | 3 | Werkbank |
| `Building_Farming_ChickenCoop` | 1 Building_Farming_ChickenCoop | 14 Component_Plank, 18 Component_PalmLeaf | 30 | 3 | Werkbank |
| `Building_Farming_ChickenFeeder` | 1 Building_Farming_ChickenFeeder | 1 Tool_Shovel, 8 Component_Glass, 100 Component_ShreddedCorn | 10 | 1 | Werkbank |
| `Building_Farming_PigCoop` | 1 Building_Farming_PigCoop | 6 Component_Wood, 16 Component_Plank, 9 Component_Cloth, 18 Component_PalmLeaf | 35 | 3 | Werkbank |
| `Building_Farming_PigFeeder` | 1 Building_Farming_PigFeeder | 4 Component_Wood, 8 Component_Cloth, 3 Component_Beet | 12 | 1 | Werkbank |
| `Building_Farming_MudPile` | 1 Building_Farming_MudPile | 8 Component_Clay | 8 | 1 | Werkbank |
| `Building_Farming_Fence_Large_001` | 1 Building_Farming_Fence_Large_001 | 2 Component_Wood, 2 Component_Plank | 8 | 1 | Werkbank |
| `Building_Farming_Fence_Large_002` | 1 Building_Farming_Fence_Large_002 | 2 Component_Wood, 2 Component_Plank | 8 | 1 | Werkbank |
| `Building_Farming_Fence_Large_003` | 1 Building_Farming_Fence_Large_003 | 2 Component_Wood, 1 Component_Plank | 8 | 1 | Werkbank |
| `Building_Farming_Fence_Short_001` | 1 Building_Farming_Fence_Short_001 | 2 Component_Wood, 2 Component_Plank | 6 | 1 | Werkbank |
| `Building_Farming_Fence_Short_002` | 1 Building_Farming_Fence_Short_002 | 2 Component_Wood, 1 Component_Plank | 6 | 1 | Werkbank |
| `Building_Farming_Fence_Gate_001` | 1 Building_Farming_Fence_Gate_001 | 2 Component_Plank, 1 Component_IronIngot | 6 | 1 | Werkbank |
| `Building_Farming_Fence_Gate_002` | 1 Building_Farming_Fence_Gate_002 | 5 Component_Plank, 9 Component_Cloth, 4 Component_Starfish | 6 | 1 | Werkbank |

### A.7 Essen/Trinken (10)

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP | Angeboten bei |
|---|---|---|---|---|---|
| `Campfire_CookedMeat` | 1 Usable_CookedMeat | 1 Usable_RawMeat | 10 | 1 | Lagerfeuer |
| `Campfire_CookedCrabMeat` | 1 Usable_CookedCrabMeat | 1 Usable_RawCrabMeat | 10 | 1 | Lagerfeuer |
| `Campfire_BurnedMeat` | 1 Usable_BurnedMeat | 1 Usable_CookedMeat | 15 | 0 | Lagerfeuer |
| `Campfire_BurnedCrabMeat` | 1 Usable_BurnedCrabMeat | 1 Usable_CookedCrabMeat | 15 | 0 | Lagerfeuer |
| `Usable_CookedFish_1` | 1 Usable_CookedFish_1 | 1 Usable_Fish_1 | 10 | 1 | Lagerfeuer |
| `Usable_CookedFish_2` | 1 Usable_CookedFish_2 | 1 Usable_Fish_2 | 10 | 1 | Lagerfeuer |
| `Usable_CookedFish_3` | 1 Usable_CookedFish_3 | 1 Usable_Fish_3 | 10 | 1 | Lagerfeuer |
| `Usable_CookedFish_4` | 1 Usable_CookedFish_4 | 1 Usable_Fish_4 | 10 | 1 | Lagerfeuer |
| `Well_WaterJar` | 1 Usable_WaterJar | 1 Component_Jar | 1 | 0 | Brunnen |
| `WaterStorage_WaterJar` | 1 Usable_WaterJar | 1 Component_Jar | 10 | 0.1 | Wasserspeicher |

### A.8 Medizin/Tränke (10)

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP | Angeboten bei |
|---|---|---|---|---|---|
| **Ash_Recipe_Bandage** (eigen) | 2 Ash_Bandage | 2 Ash_Linen, 1 Ash_Herb_Yarrow | 4 | 5 | Figur |
| **Ash_Recipe_HerbalDrink** (eigen) | 1 Usable_HerbalDrink | 2 Ash_Herb_Yarrow, 1 Ash_Herb_Nettle | 6 | 6 | Mörser |
| **Ash_Recipe_NettleDrink** (eigen) | 1 Usable_HerbalDrink | 3 Ash_Herb_Nettle, 1 Ash_Berries | 6 | 4 | Mörser |
| **Ash_Recipe_MossBandage** (eigen) | 1 Ash_Bandage | 3 Ash_Herb_Moss, 1 Ash_Linen | 4 | 4 | Mörser |
| `AlchemicalCauldron_DistilledEssence` | 1 Usable_DistilledEssence | 4 Component_ShreddedBlueFlowers, 4 Component_ShreddedRedFlowers, 1 Component_HerbalBase | 3 | 2 | Kessel |
| `AlchemicalCauldron_RedDrink` | 1 Usable_RedDrink | 10 Component_ShreddedRedFlowers, 1 Usable_WaterJar | 5 | 1 | Kessel |
| `AlchemicalCauldron_BlueDrink` | 1 Usable_BlueDrink | 10 Component_ShreddedBlueFlowers, 1 Usable_WaterJar | 5 | 1 | Kessel |
| `AlchemicalCauldron_HerbalDrink` | 1 Usable_HerbalDrink | 2 Usable_DistilledEssence | 4 | 3 | Kessel |
| `AlchemicalCauldron_FHerbalDrink` | 1 Usable_FortifiedHerbalDrink | 5 Usable_DistilledEssence | 6 | 5 | Kessel |
| `AlchemicalCauldron_SeaDrink` | 1 Usable_Seadrink | 1 Component_Starfishfractions, 5 Usable_DistilledEssence | 5 | 3 | Kessel |

### A.9 Materialien/Zwischenprodukte (28)

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP | Angeboten bei |
|---|---|---|---|---|---|
| `Workbench_Cloth` | 1 Component_Cloth | 3 Component_Fiber | 2 | 1 | Figur, Werkbank |
| `Workbench_Jar` | 1 Component_Jar | 2 Component_Glass | 1 | 1 | Werkbank |
| `Workbench_MetalLock` | 1 Component_Metallock | 5 Component_IronIngot | 4 | 5 | Werkbank |
| `Workbench_Piston` | 1 Component_Piston | 5 Component_IronIngot | 10 | 3 | Werkbank |
| `Workbench_Planks` | 1 Component_Plank | 2 Component_Wood | 3 | 2 | Werkbank |
| **Ash_Recipe_Linen** (eigen) | 1 Ash_Linen | 4 Component_Fiber | 3 | 2 | Werkbank |
| `Mortar_CanningSalt` | 1 Component_CanningSalt | 2 Component_CrudeSalt, 1 Component_Sulfur | 4 | 1 | Mörser |
| `Mortar_ShreddedBlueFlowers` | 1 Component_ShreddedBlueFlowers | 2 Component_BlueFlowers | 2 | 1 | Mörser |
| `Mortar_ShreddedRedFlowers` | 1 Component_ShreddedRedFlowers | 2 Component_RedFlowers | 2 | 1 | Mörser |
| `Mortar_Sulfur` | 1 Component_Sulfur | 2 Component_Flint, 1 Component_Stone | 2 | 1 | Mörser |
| `Mortal_Powder` | 1 Component_Powder | 1 Component_Sulfur, 1 Component_Coal | 2 | 1 | Mörser |
| `Mortar_StarfishFractions` | 1 Component_Starfishfractions | 1 Component_Starfish | 4 | 1 | Mörser |
| `Component_ShreddedCorn` | 10 Component_ShreddedCorn | 1 Component_Corn | 16 | 0.1 | Mörser, Mühlstein |
| `Furnace_IronIngot` | 1 Component_IronIngot | 2 Component_IronOre | 5 | 2 | Schmelzofen |
| `Furnace_Glass` | 1 Component_Glass | 3 Component_Sand | 3 | 1 | Schmelzofen |
| `Furnace_GoldPlateIngot` | 1 Component_GoldIngot | 1 Component_GoldPlate | 10 | 10 | Schmelzofen |
| **Ash_Recipe_Leather** (eigen) | 1 Ash_Leather | 1 Ash_Fur, 1 Ash_Wood_Oak | 8 | 5 | Lagerfeuer |
| `Millstone_CanningSalt` | 1 Component_CanningSalt | 2 Component_CrudeSalt, 1 Component_Sulfur | 2 | 1 | Mühlstein |
| `Millstone_Powder` | 1 Component_Powder | 1 Component_Sulfur, 1 Component_Coal | 1 | 1 | Mühlstein |
| `Millstone_ShreddedBlueFlowers` | 1 Component_ShreddedBlueFlowers | 2 Component_BlueFlowers | 1 | 1 | Mühlstein |
| `Millstone_ShreddedRedFlowers` | 1 Component_ShreddedRedFlowers | 2 Component_RedFlowers | 1 | 1 | Mühlstein |
| `Millstone_Sulfur` | 1 Component_Sulfur | 2 Component_Flint, 1 Component_Stone | 1 | 1 | Mühlstein |
| `Millstone_StarfishFractions` | 1 Component_Starfishfractions | 1 Component_Starfish | 2 | 1 | Mühlstein |
| `AlchemicalCauldron_Fertilizer` | 1 Component_Fertilizer | 3 Usable_Spoiledcoconut, 5 Component_Fiber | 3 | 1 | Kessel |
| `AlchemicalCauldron_Fuel_1` | 1 Component_Fuel | 2 Usable_Spoiledbanana, 5 Component_Coal, 1 Component_Jar | 5 | 1 | Kessel |
| `AlchemicalCauldron_Fuel_2` | 1 Component_Fuel | 2 Usable_SpoiledMeat, 5 Component_Coal, 1 Component_Jar | 5 | 1 | Kessel |
| `AlchemicalCauldron_Fuel_3` | 1 Component_Fuel | 2 Usable_Spoiledcoconut, 5 Component_Coal, 1 Component_Jar | 5 | 1 | Kessel |
| `PressBarrel_HerbalBase` | 1 Component_HerbalBase | 2 Component_PalmLeaf, 4 Component_Fiber | 3 | 1 | Pressfass |

### A.10 Sonstiges (2)

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP | Angeboten bei |
|---|---|---|---|---|---|
| `ResearchTable_Scrollofknowledge` | 1 Usable_Scrollofknowledge | 1 Component_Ancientknowledge | 15 | 5 | Forschungstisch |
| `ResearchTable_Bookofknowledge` | 1 Usable_Bookofknowledge | 3 Component_Ancientknowledge | 25 | 10 | Forschungstisch |

## Anhang B – Die 52 Rezepte ohne Liste

| Rezept | Ergebnis | Zutaten | Zeit (s) | XP |
|---|---|---|---|---|
| `Modular_Foundation` | – | 8 Component_Wood | 0 | 8 |
| `Modular_Triangle_Foundation` | – | 4 Component_Wood | 0 | 6 |
| `Modular_Ramp` | – | 4 Component_Wood | 0 | 4 |
| `Modular_Ceiling` | – | 4 Component_Wood | 0 | 3 |
| `Modular_Triangle_Ceiling` | – | 3 Component_Wood | 0 | 3 |
| `Modular_Wall` | – | 4 Component_Wood | 0 | 4 |
| `Modular_Doorframe` | – | 4 Component_Wood | 0 | 4 |
| `Modular_Windowframe` | – | 4 Component_Wood | 0 | 4 |
| `Modular_Fence` | – | 2 Component_Wood | 0 | 2 |
| `Modular_Stairs` | – | 6 Component_Wood | 0 | 6 |
| `Modular_Sloped_Wall_Left` | – | 4 Component_Wood | 0 | 4 |
| `Modular_Sloped_Wall_Right` | – | 4 Component_Wood | 0 | 4 |
| `Modular_Top_Triangle_Wall` | – | 3 Component_Wood | 0 | 3 |
| `Modular_Roof` | – | 5 Component_Wood, 6 Component_PalmLeaf | 0 | 8 |
| `Modular_Half_Roof` | – | 3 Component_Wood, 4 Component_PalmLeaf | 0 | 6 |
| `Modular_Stone_Foundation` | – | 8 Component_Stone | 0 | 8 |
| `Modular_Stone_Triangle_Foundation` | – | 4 Component_Stone | 0 | 6 |
| `Modular_Stone_Ramp` | – | 4 Component_Stone, 8 Component_Plank | 0 | 4 |
| `Modular_Stone_Ceiling` | – | 3 Component_Stone | 0 | 3 |
| `Modular_Stone_Triangle_Ceiling` | – | 3 Component_Stone | 0 | 3 |
| `Modular_Stone_Wall` | – | 4 Component_Stone, 4 Component_Plank | 0 | 4 |
| `Modular_Stone_Doorframe` | – | 4 Component_Stone, 4 Component_Plank | 0 | 4 |
| `Modular_Stone_Windowframe` | – | 4 Component_Stone, 4 Component_Plank | 0 | 4 |
| `Modular_Stone_Fence` | – | 2 Component_Stone, 2 Component_Plank | 0 | 2 |
| `Modular_Stone_Stairs` | – | 6 Component_Stone, 9 Component_Plank | 0 | 6 |
| `Modular_Stone_Sloped_Wall_Left` | – | 4 Component_Stone, 2 Component_Plank | 0 | 4 |
| `Modular_Stone_Sloped_Wall_Right` | – | 4 Component_Stone, 2 Component_Plank | 0 | 4 |
| `Modular_Stone_Top_Triangle_Wall` | – | 3 Component_Stone, 2 Component_Plank | 0 | 3 |
| `Modular_Stone_Roof` | – | 8 Component_Plank | 0 | 8 |
| `Modular_Stone_Half_Roof` | – | 6 Component_Plank | 0 | 6 |
| `Quest_BoneDust` | 1 Quest_BoneDust | 3 Quest_Bones | 3 | 1 |
| `Quest_BoneMechanism` | 1 Quest_BoneMechanism | 10 Quest_BoneDust, 4 Component_GoldIngot, 6 Component_IronIngot | 120 | 120 |
| `Quest_StarfishNecklace` | 1 Quest_StarfishNecklace | 12 Component_Starfish, 2 Component_Cloth | 60 | 60 |
| `Quest_BoneMechanism_Blueprint` | 1 Quest_BoneMechanism_Blueprint | 1 Quest_StonePlate | 60 | 10 |
| `Quest_StarfishNecklace_Blueprint` | 1 Quest_StarfishNecklace_Blueprint | 1 Quest_WoodenPlate | 60 | 10 |
| `Ranged_Pistol` | 1 Weapon_Pistol | 5 Component_Plank, 8 Component_IronIngot | 12 | 5 |
| `Ranged_Pistol_Gold` | 1 Weapon_Pistol_Gold | 5 Component_Plank, 3 Component_IronIngot, 6 Component_GoldIngot | 24 | 10 |
| `Ranged_Blunderbuss` | 1 Weapon_Blunderbuss | 8 Component_Plank, 16 Component_IronIngot, 8 Component_Cloth | 60 | 8 |
| `Ranged_Rifle` | 1 Weapon_Rifle | 14 Component_Plank, 18 Component_IronIngot, 8 Component_Cloth, 12 Component_Glass | 60 | 15 |
| `Ammo_Pistol` | 5 Ammo_Pistol | 2 Component_IronIngot | 6 | 0.25 |
| `Ammo_Blunderbuss` | 6 Ammo_Blunderbuss | 3 Component_IronIngot | 6 | 0.25 |
| `Ammo_Rifle` | 1 Ammo_Rifle | 1 Component_IronIngot | 6 | 0.25 |
| `Ammo_AssaultRifle` | 50 Ammo_AssaultRifle | 24 Component_Powder, 50 Ammo_Rifle, 1 Component_GoldIngot | 60 | 5 |
| `Weapon_AssaultRifle` | 1 Weapon_AssaultRifle | 1 Weapon_Sword_002, 6 Component_GoldIngot, 28 Component_IronIngot, 12 Component_Plank | 300 | 12 |
| `Weapon_GoldBlunderbuss` | 1 Weapon_GoldBlunderbuss | 8 Component_Plank, 12 Component_GoldIngot, 8 Component_Cloth | 180 | 10 |
| `Weapon_GrenadeLauncher` | 1 Weapon_GrenadeLauncher | 16 Component_Plank, 38 Component_IronIngot, 14 Component_Cloth | 180 | 10 |
| `Ammo_GrenadeLauncher` | 1 Ammo_GrenadeLauncher | 12 Component_Powder, 1 Component_GoldIngot, 3 Component_IronIngot | 60 | 1 |
| `Weapon_Bomb` | 1 Weapon_Bomb | 4 Component_IronIngot, 12 Component_Powder | 20 | 1 |
| `Weapon_Bomb_Contact` | 1 Weapon_Bomb_Contact | 4 Component_IronIngot, 24 Component_Powder, 4 Component_Cloth | 30 | 1 |
| `Weapon_Bomb_Remote` | 1 Weapon_Bomb_Remote | 2 Usable_WaterJar, 4 Component_Cloth, 24 Component_Powder | 60 | 2 |
| `Tool_Detonator` | 1 Tool_Detonator | 1 Usable_Banana, 4 Component_Cloth, 2 Component_IronIngot | 60 | 1 |
| `Building_Trap_Mine` | 1 Building_Trap_Mine | 6 Component_IronIngot, 24 Component_Powder | 32 | 1 |
