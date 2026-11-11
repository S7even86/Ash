# Plan: Kapitel U3a „Gegenstände“ und U3b „Bauen“ (UMPS-Umzug)

Datum: 2026-11-05 (vorbereitet 04.11. abends ohne Editor, überarbeitet nach Gegenprüfung durch einen Senior-Agenten und Besprechung mit S7even) · Bezug: [Entscheidung 0011](../../decisions/0011-umps-als-grundlage.md), [Entwurf Umzug](../specs/2026-11-04-umps-umzug-design.md), [UMPS-Doku](../../reference/umps-doku.md), [Bericht U1](../../analysis/2026-11-04-umps-u1-bericht.md), [Übergabe U2](../../analysis/2026-11-04-umps-u2-uebergabe.md), **[Liste: was nicht umzieht](../../analysis/2026-11-05-u3-nicht-umgezogen.md)**

## Ziel
Das alte Kapitel U3 wird zu zwei Kapiteln mit je eigenem Handtest. Beide laufen per Skript aus den Ash-Tabellen, nichts wird von Hand eingetippt.
- **U3a Gegenstände (2–3 Tage):** Rohstoffe von Ash und UMPS zusammenlegen. Rohstoffe, Werkzeuge, Waffen, Essen und Kleidung (nur im Inventar) stehen in `DT_ItemData`. Dazu die Startausrüstung und alle Stationen mit ihren Rezepten.
- **U3b Bauen (3–4 Tage):** 123 Hausteile mit UMPS-Vorschau und Einrasten, Aufwerten, Rückgabe beim Abriss, Fahne statt Cupboard, Schlafrolle, Kisten, Zäune, Fackeln. Die Ash-Sonderformen kommen zuletzt.

Ende jedes Kapitels: Plätze auf der neuen Testkarte, Handtest mit zwei Fenstern bestanden.

## Voraussetzungen
- U2 ist fertig und im Handtest abgenommen (Entscheidung 0010). U3b startet erst nach dem U3a-Handtest.
- Ordner nach U2: Strukturen `/Game/Ash/Core/Structs/`, Tabellen `/Game/Ash/Core/Data/Inventory/`, Stationen `/Game/Ash/Buildings/Blueprints/Final/`.
- Editor auf Englisch (Blueprint-DSL), MCP auf Port 8000.

### Antworten von S7even (Besprechung 04.11. abends)
1. **Gleiche Rohstoffe in Ash und UMPS: Ash-Namen gelten.** Jeder UMPS-Rohstoff (`Wood`, `WoodenStick`, `Stone`, `Cloth`, `Leather`, `Nails`, `MetalScrap`, `Arrow`, `PurpleBerries`, `WaterBottle`, Samen) wird einem Ash-Rohstoff zugeordnet. Ein Skript stellt danach alle UMPS-Verweise um. Begründung: Ash bleibt fein unterteilt (Holzgruppen) und wird unabhängig. Die genaue Zuordnung legt Claude als Liste vor, S7even nickt sie ab (Aufgabe a1).
2. **Umfang: nur, was im Spiel erreichbar ist.** Das sind **431 Gegenstände und 430 Rezepte**, darunter 94 Aufwertungen. Quelle der Freischaltung ist `ash_recipe_info.csv` (Start, Beruf, Fund, Fest; „Raus“ bleibt draußen). Was nicht umzieht, steht mit Grund in der [Liste](../../analysis/2026-11-05-u3-nicht-umgezogen.md) (neu erzeugen mit `Tools/ash_tables/u3_umfang.py`).
3. **Sprache: Englisch.** Quellen sind `Tools/sprache/texte.csv` (Spalte `en`) und für die Hausteile `hausteile_plan.py` (`FORMEN[..]["en"]`, `PREFIX["en"]`). Die übrigen rund 65 fehlenden Namen übersetzt Claude einmal, S7even sieht die Liste durch. Deutsch als zweite Sprache wird in U4 geklärt, weil das UMPS-Namensfeld vermutlich nicht übersetzbar ist.
4. **ESRPG-Modelle und -Symbole:** UMPS-Modell, wo es passt, sonst ein sichtbarer Platzhalter. Symbole werden wie bisher aus dem Modell erzeugt. Der richtige Ersatz kommt in einem eigenen Durchgang mit Bildsichtung.
5. **Verderben, Rezepte lernen über Baupläne, Stationsstufen: in U3 weglassen, in U6 zurück**, weil sie zum Gleichstand gehören. In U3 sind alle Rezepte frei, es gibt eine Tabelle je Station, nichts verdirbt, die Baupläne ziehen nicht um. **Qualität** (Gut, Meister) kommt erst nach dem Gleichstand.
6. **Zuschnitt:** U3a und U3b wie oben.

### Festlegungen ohne Frage (S7even „ok“ 04.11.)
- **Essen:** nach UMPS-Muster eine Klasse je Essen, als Kind von `BP_Holdable_Edible`. Die Werte (`S_Item_SurvivalProperties`) stehen als Standardwerte darin, das Skript legt die Klassen an (Vorlage `Tools/setup_item_bps.py`).
- **Kochtopf:** eigene Station neben dem Feuer, als Kind von `BP_Crafting_Master`. `DT_Crafting_Campfire` gibt es nicht, das Feuer bleibt UMPS-Veredeln (`BP_Campfire`).
- **Pfeile:** eine Pfeilart am UMPS-Bogen. Weitere Arten kommen in U6.
- **Kleidung:** in U3a nur im Inventar, anlegen kommt in U5. Ohne `ArmorMesh` tauscht UMPS beim Anlegen vermutlich das Körpermodell gegen nichts.
- **Rückgabe beim Abriss:** In U3b wird zuerst im Editor geprüft, ob UMPS die `DecraftItems` von selbst zurückgibt. Wenn ja: `DecraftItems = (eigene ID, 1)` und kein Umbau.
- **Fahne:** Die Ausnahmen (Schlafrolle, Feuer) stehen als Liste an der Fahne.
- **Gruppen im Herstellen-Fenster:** gehören zu U4. Die Gruppe steht schon in `ash_recipe_info.csv` (Spalte `Group`).

### Bestand UMPS (aus den .uasset-Namenslisten, nichts geändert)
- `S_InventoryItemData` (Zeile in `DT_ItemData`, 14 Felder): `Name`, `Description`, `MaximumStack`, `ItemType`, `ItemIcon`, `Actions`, `HoldableClass`, `ArmorProperties`, `BuildingData`, `SellPrice`, `Weight`, `Rarity`, `DecraftItems`, `Mesh`. Kein Feld für Haltbarkeit, Verderben, Tags oder Essen-Werte.
- `S_Building`: `BuildType`, **`GhostMesh` = Klasse des Geists (`BP_Ghost_*`), kein Modell**, `CollisionTransform`, `FinalBuildingClass` (Klasse), `Health`, `RepairAddHealth`, `SupportSnapping`, `UpgradeBuildingID` (Vorgabe ist die Zeichenkette `"False"`, Vermutung).
- Rezept-Zeile `S_CraftingRequiement`: `CraftedItemID`, `CraftedItemBaseAmount`, `CraftingTime`, `Durability` und **`RecipeItems` als Liste aus `S_InventoryItem`** (`ID`, `Amount`, `Durability`, `DataKeys`, `DataValues`, `CachedIndex`, `InventoryReference`). `S_Crafting_Recipe` (`ItemID`, `Amount`) gehört nur zu `DecraftItems`.
- **Zeilenname einer Rezept-Zeile ist die Gegenstands-ID** (U1: `Ash_Build_Wall`, UMPS: `WallTorch`, `Knife`).
- Station: Kind von `BP_Crafting_Master` mit der Variable „Crafting Data Table“ (`BP_Workbench` → `DT_Crafting_Workbench`). Vorhandene Tabellen: `DT_Crafting_Player`, `_Workbench`, `_Building`, `_Repair`.
- Aufwerten: `BP_Holdable_BuildingPlan` hat „SERVER Upgrade Building“, Kosten in `DT_Crafting_Building`, Ziel über `UpgradeBuildingID`.
- Sammel-Objekte geben feste UMPS-IDs aus (Stamm und Rinde `Wood`, Kraut `Cloth`).
- `H:/ASH/.gitignore` schließt `/Content/Vendor/` aus. Umgezogene Fremd-Modelle brauchen deshalb eine neue Sicherung (`H:/ASH_Sicherung`, siehe `H:/ASH/WIEDERHERSTELLEN.md`).

### Umrechnung Gegenstände: Vorlage-Zeile statt Regeln
Jeder Ash-Gegenstand kopiert die UMPS-Zeile seiner Art und überschreibt nur, was Ash anders hat. So übernimmt er `ItemType`, `Actions` und die Aufzählungswerte unverändert, und es gibt keine Zuordnung `NewEnumeratorN`. Das Muster ist `item_row()` in `Tools/ash_tables/apply_slice.py` (Spalte `template`).

| Art | Vorlage-Zeile (UMPS) | Überschrieben |
|---|---|---|
| Rohstoff und Sonstiges | `Wood` | Name, Beschreibung, Symbol, Stapel, Gewicht, Modell, Preis |
| Essen und Trinken | `Apple` | dazu `HoldableClass` (eigene Essen-Klasse) |
| Werkzeug | `Axe` | dazu `HoldableClass` (Kind der UMPS-Axt bzw. -Hacke) |
| Nahkampf-Waffe | `Knife` bzw. die passende UMPS-Waffe | dazu `HoldableClass` |
| Bogen | `Bow` | dazu `HoldableClass` |
| Kleidung | `BlackJacket` | dazu `ArmorProperties` (Platz am Körper, Schutz, Wärme, Traglast), `ArmorMesh` und `HideMesh` leer bis U5, `HideMesh` angeführt |
| Hausteil, Station, Platzierbares (U3b) | `Ash_Build_Wall` | dazu `BuildingData` |

| UMPS-Feld | Ash-Quelle | Regel |
|---|---|---|
| Zeilenname | Ash-ID | Umbenennungsliste `Tools/ash_tables/u3_umbenennen.csv` (201 Zeilen: 193 ESRPG-Namen wie `Component_Wood` → `Ash_Wood`, `Tool_StoneHatchet` → `Ash_Hatchet_Stone`, dazu 8 UMPS-Zeilen, die bleiben). Von S7even abgenickt 04.11. Erzeugt von `u3_umbenennen.py` mit Prüfung (eindeutig, kein Zusammenstoß, keine Paketnamen). `umrechnen.py` wendet sie überall an, auch auf die Kosten in `hausteile_plan.py` und `ash_farming.csv`. Die UMPS-Rohstoffe aus Aufgabe a1 zeigen auf die neuen Namen |
| `Name`, `Description` | `texte.csv` `en`, Hausteile `hausteile_plan.py` | reiner Text, kein `NSLOCTEXT(...)` (Fehler U1) |
| `MaximumStack`, `Weight` | `MaxStack`, `Weight` | 1:1 |
| `ItemIcon`, `Mesh` | `Icon`, `StaticMeshes` (`Drop`) | Pfad nach dem Umzug, ESRPG nach Antwort 4 |
| `SellPrice` | `CostValue` (`Coins`) | gerundet |
| `Rarity` | – | aus der Vorlage (Common) |
| `ArmorProperties` | `EquipmentAttributes`, Tags `Equipment.*` | `ArmortoAdd` (vermutlich der Platz am Körper) ← Tag · `ArmorProtectionPercent` ← `Base.Armor` über die Staffel 10–55 % (Schaden-Entwurf) · `TemperaturetoAdd` ← `Ash.Attributes.Insulation` · `WeighttoAdd` ← `Base.MaxWeight` |
| `BuildingData` (U3b) | `hausteile_plan.py`, `DT_BuildingObjects.csv` | `BuildType` Building (Hausteil) / Prop (Station, Möbel) / Lock · `GhostMesh` ← Geist-Klasse je Form und Stufe · `FinalBuildingClass` ← Ash-Klasse je Form und Stufe · `CollisionTransform` vom UMPS-Gegenstück · `Health` ← `HALTBAR` · `RepairAddHealth` ← 5 % von `Health` · `SupportSnapping` True · `UpgradeBuildingID` ← nächste Stufe, sonst `"False"` |

**Geht anderswohin:** `MaxDurability` → `Durability` jeder Rezept-Zeile und der Startausrüstung · `Fuel.Wood` → Brennstoff-Liste der Feuer und Öfen · `Repairable` → Zeile in `DT_Crafting_Repair` · Waffen- und Werkzeugwerte (`Damage`, `WoodcuttingDamage`, `MiningDamage`, `AttackRange`) aus `DT_Items.csv` → Standardwerte der Halte-Klasse (Felder im Editor ablesen, Aufgabe a4). Kapitel 8 Schaden ist wegen des Baustopps angehalten, `ash_schaden.csv` gibt es also nicht.

**Fällt weg:** siehe [Liste](../../analysis/2026-11-05-u3-nicht-umgezogen.md), Abschnitt 5.

### Umrechnung Rezepte
| UMPS-Feld | Ash-Quelle | Regel |
|---|---|---|
| Zeilenname | Ergebnis-ID | wie UMPS und U1. Je Tabelle eindeutig, sonst bricht die Prüfung ab |
| `CraftedItemID`, `CraftedItemBaseAmount` | `ResultItems` | genau ein Ergebnis je Rezept (geprüft) |
| `CraftingTime` | `RequiredTime` | Sekunden |
| `Durability` | `ResultItems.Durability` | −1 → `MaxDurability` des Ergebnisses |
| `RecipeItems` | `RequiredItems` | je Zutat ein `S_InventoryItem`: `ID`, `Amount`, `Durability` −1 bzw. 0 wie die UMPS-Zeilen, Rest leer |

**Station:** Es gilt die Spalte `List` in `ash_recipe_info.csv`. Mehrere Stationen (`Character/Workbench`) bedeuten eine Zeile in jeder Tabelle. Stufen (`Anvil2`, `Anvil3`, `Campfire2`) gehen in der Grundstation auf. `Mortar/MillStone` kommt nur an den Mörser, damit entfällt `MillStone`. Aufwertungen (64 `Ash_Upgrade_*`, 30 `Modular_*`) gehen nach `DT_Crafting_Building` (U3b).

Gezählt nach der ersten Station in `List`. Die 46 Rezepte mit `Character/Workbench` stehen bei Character und zusätzlich an der Werkbank.

| Station (Ash) | Rezepte | UMPS-Ziel |
|---|---|---|
| Workbench | 140 | `DT_Crafting_Workbench`, `BP_Workbench` |
| Character (aus der Hand) | 88 | `DT_Crafting_Player` |
| MasonBench | 43 | neu |
| Anvil (mit Stufen 2, 3) | 23 | neu |
| Campfire (mit Stufe 2) | 11 | Kochtopf, neue Station neben dem Feuer |
| AlchemyTable | 10 | neu |
| TailorBench | 8 | neu |
| Furnace, Mortar | je 4 | neu |
| BeeSkep | 2 | neu |
| CharcoalKiln, TanningRack, PressBarrel, Well, WaterStorage | je 1 | neu |

Neue Stationen sind Kinder von `BP_Crafting_Master` mit eigener Tabelle `DT_Crafting_<Station>`. Sie liegen unter `/Game/Ash/Buildings/CraftingStations/<Station>/` und tragen Ash-Modelle. Alle laufen in einer Schleife über denselben Weg, ohne eigenes Veredeln.

### Vorhandene Skripte (wiederverwenden, nicht neu schreiben)
| Zweck | Skript | Anpassung |
|---|---|---|
| Tabelle exportieren, Zeilen einfügen, füllen, neu exportieren, alte Zeilen vergleichen, geprüft speichern | `Tools/ash_tables/apply_slice.py` (Klasse `Table`, `save_checked`) | `revert()` nutzt `reload_packages`, das ist verboten: stattdessen abbrechen, ohne zu speichern. Anführung `("Skin Color")` auch beim Vergleich der alten Zeilen |
| Gegenstands-Klassen mit `AshMesh` an Kindklassen | `Tools/setup_item_bps.py` (`SubobjectDataSubsystem.add_new_subobject`) | Eltern auf UMPS-Klassen |
| Hausteil-Klassen, Modell, Kollision, Andockpunkte | `Tools/setup_hausteile.py`, Prüfung `Tools/check_hausteile.py` | `ELTERN`, `KLASSEN` in `hausteile_plan.py` auf UMPS-Teile |
| Hausteil-Gegenstände, Rezepte, Rückgabe-Daten | `Tools/gen_build_items.py` | Ausgabe auf UMPS-Felder |
| Abhängigkeiten ohne Editor, Umzug, Prüfung | `Tools/archiv-altes-ash/lager_deps_offline.py`, `Tools/archiv-altes-ash/lager_migrate.py`, `Tools/archiv-altes-ash/check_vendor_migration.py` | Ziel `H:/ASH` |
| Umfang und Liste | `Tools/ash_tables/u3_umfang.py` | – |

Neu ist nur `umrechnen.py`. Es liest die Ash-Tabellen und schreibt die Ash-Zeilen für `DT_ItemData` und die Rezept-Tabellen. Die Umbenennung alt → neu steht als Liste darin, die Selbstprüfung arbeitet mit `assert` (`--pruefen`).

### Fragen für den Morgen (U3a-Nacht 05.11., umkehrbar, Standard genommen)
1. **Essen ohne Ash-Wert** (Vorschlag eingebaut, Leben/Hunger/Durst): Fleischeintopf 15/50/0, Fischsuppe 10/40/10, Gemüsesuppe 5/30/10, Kräutertee 5/0/30, abgekochtes Wasser 0/0/40, Honig 5/15/0, Trinkschlauch und Tonkrug 0/0/30, Glasflasche 0/0/25. Passt das?
2. **Ausdauertränke** wirken nicht: UMPS-Essen kennt keine Ausdauer. Später über einen Effekt (`EffectID`) nachbauen?
3. **Werkzeuge und Waffen** nutzen in U3a die UMPS-Klassen mit UMPS-Schaden. Hacke, Schaufel, Holzhammer und scharfer Stein laufen über die Messer-Klasse, die Ash-Hämmer über den UMPS-Bauplan. Ash-Schadenswerte mit U6 (Feinschliff Waffen) oder schon vorher?
4. **Testkarte:** Gegenstände liegen in Reihen auf dem Boden, weil gesetzte Kisten beim Start leer werden. Reicht das, oder sollen Kisten über eine eigene Kisten-Klasse befüllt werden?
5. **Stationen** sehen bis U3b wie die UMPS-Werkbank aus (eigene Modelle mit dem Setzen in U3b).
6. **Startausrüstung** wie `Ash_Start`: nur eine Fackel. Die UMPS-Startsachen (Gewehr, Bandage, Rucksack …) sind raus.
7. **Spielstand:** Der Stand aus dem U2-Handtest liegt als `Saved/SaveGames/DefaultServerSave.sav.u2_beiseite` daneben.
8. **Karte:** `L_AshTests` hatte eine nicht committete Änderung aus dem U2-Handtest (23:51). Sie ist mit dem U3a-Testkarten-Commit ins Git gegangen.
9. **Zweite Rezepte** für denselben Gegenstand (Jägerbogen mit Pflanzenschnur, Leinen und Pflanzenschnur aus Flachs, Kräutertrank aus Brennnessel) heißen `<ID>_2`. Ob das UMPS-Fenster sie richtig zeigt, klärt der Handtest.
10. **Haltbarkeit:** UMPS rechnet 0 bis 1, jeder hergestellte Gegenstand startet bei 1. Ash-Haltbarkeiten wie 50 oder 115 sind nicht übernommen, der Verschleiß hängt an der Halte-Klasse (U6).

### Löschwünsche (U3a-Nacht, nur mit Ja von S7even)
- `/Game/Ash/Dev/U3a/BP_AshTestKiste_*` (9 Klassen, nicht im Git, ungenutzt).
- In `DT_ItemData` die UMPS-Zeilen, die Ash ersetzt: die 21 Rohstoffe aus Aufgabe a1 und die 8 Zeilen mit Ash-Kopie (`Carrot`, `CarrotSeeds`, `Wheat`, `WheatSeeds`, `HerbSeeds`, `Apple`, `Bread`, `BuildingPlan`). Vorher Tiere, Zombies und Missionen umstellen (geben noch `RawPork` usw.).
- Die UMPS-Rezepte in `DT_Crafting_Player` und `DT_Crafting_Workbench` (Stuhl, Tisch, Kerze …).

## Aufgaben U3a „Gegenstände“

### Aufgabe a1: Rohstoffe zusammenlegen (ohne Editor, dann Editor)
Zuordnung, von S7even abgenickt am 04.11. (Pfeil auf seinen Wunsch Holzpfeil). Quelle: Namenslisten von `DT_ItemData` und `BP_Harvestable_*` in H:\ASH.

| UMPS | Wo die Welt es ausgibt | wird zu (Ash) |
|---|---|---|
| `Wood` | Baumstamm, Rinde | Holz `Component_Wood` |
| `WoodenStick` | Spawner | Stock `Ash_Stick` |
| `WoodenPlank` | Spawner, Händler | Brett `Component_Plank` |
| `Stone` | Steine, Schneesteine | Stein `Component_Stone` |
| `Cloth` | Kraut, Äste | Faser `Component_Fiber` |
| `Leather` | Rezepte | Leder `Ash_Leather` |
| `PurpleBerries` | Beerenstrauch | Waldbeeren `Ash_Berries` |
| `BrownMushroom` | brauner Pilz | Steinpilz `Ash_Mushroom_Porcini` |
| `RedMushroom` | roter Pilz | Fliegenpilz `Ash_Mushroom_FlyAgaric` |
| `WaterBottle` | Spawner | Glasflasche `Usable_WaterJar` |
| `Fish` | Angeln | Blauer Fisch `Usable_Fish_1` |
| `RawPork`, `RawChickenMeat` | Tiere | Rohes Fleisch `Usable_RawMeat` |
| `CookedPork`, `CookedChickenMeat` | Feuer | Gebratenes Fleisch `Usable_CookedMeat` |
| `BurntPork`, `BurntChickenMeat` | Feuer | Verbranntes Fleisch `Usable_BurnedMeat` |
| `CookedFish` | Feuer | Gebratener blauer Fisch `Usable_CookedFish_1` |
| `Arrow` | Spawner, Rezepte | Holzpfeil `Ammo_Arrow_Wood` (die eine Pfeilart in U3a) |
| `Bandage` | Spawner, Start | Bandage `Ash_Bandage` |
| `Potion` | Spawner | Kräutertrank `Usable_HerbalDrink` (die kleinste Ash-Heilung; `Ash_HealthPotion_2/3` sind mittel und groß) |
| `Carrot`, `CarrotSeeds`, `Wheat`, `WheatSeeds`, `HerbSeeds` | UMPS-Beete | bleiben, bekommen Ash-Namen nach `ash_farming.csv` (`Ash_Carrot`, `Ash_Wheat` …), weil Ash sie noch nicht hat |
| `Apple`, `Bread` | Spawner | bleiben mit Ash-Namen |
| `Nails`, `MetalScrap`, `Soda`, `ChocolateBar`, `MRE`, `Pills` | Spawner, UMPS-Bau | fallen weg |

Im Editor prüfen: Laut Namensliste geben die UMPS-Äste (`Sticks`) Faser und Kraut-Samen aus, keinen Stock.

- Schritte: Im Editor alle UMPS-Verweise umstellen: Sammel-Objekte (`BP_Harvestable_Environment_*`), Spawner (`DT_ItemSpawner_*`), Händler (`DT_ShopList`), vorhandene UMPS-Rezepte, Timber Wall. Danach die UMPS-Rohstoff-Zeilen löschen, nur mit Ja von S7even.
- Prüfung: Asset-Suche nach den alten IDs findet nichts mehr. Ein Baumstamm gibt das Ash-Holz.
- Commit: `s7games/Ash`.

### Aufgabe a2: Modelle und Symbole umziehen
- Schritte: `lager_deps_offline.py` und `lager_migrate.py` für die Ash-Symbole, Ash-Modelle und Vendor-Pakete der 431 Gegenstände. ESRPG-Ersatz nach Antwort 4. Herkunft in `docs/reference/lager-lizenzen.md`. Sicherung `H:/ASH_Sicherung` erneuern, weil `Vendor` nicht im Git liegt.
- Prüfung: `check_vendor_migration.py` grün, kein Verweis auf `/Game/EasySurvivalRPG`.
- Commit: `s7games/Ash` (Symbole, Ash-Modelle).

### Aufgabe a3: Gegenstände einspielen
- Schritte: `umrechnen.py` schreibt die Ash-Zeilen nach dem Vorlage-Muster. `apply_slice.py` (angepasst) spielt sie in `DT_ItemData` ein, vergleicht und speichert. Nicht über JSON (verliert `Name`). Englische Namen: `texte.csv`, Hausteile über `hausteile_plan.name(form, stufe, "en")` (97 Stück), die übrigen 73 aus `Tools/sprache/u3_namen_en.csv` (von S7even abgenickt 04.11.). Die 12 ESRPG-Gemälde behalten ihren englischen Namen. Beschreibungen ohne Englisch (172) übersetzt Claude beim Einspielen in dieselbe Datei.
- Prüfung: Vergleich ohne Abweichung. Im Spiel liegen ein Rohstoff, ein Werkzeug, ein Kleidungsstück und ein Essen mit richtigem Namen und Symbol im Inventar.
- Commit: `s7games/Ash`.

### Aufgabe a4: Halte-Klassen
- Schritte: Essen-Klassen (Kind von `BP_Holdable_Edible`), Werkzeuge und Waffen als Kinder der UMPS-Halte-Klassen, alles per Skript nach `setup_item_bps.py`. Vorher die Schadensfelder an `BP_Holdable_MeleeWeapon` und `BP_Holdable_MeeleWeapon_Harvestable_Axe` ablesen (etwa 10 Minuten). Sockel-Namen englisch.
- Prüfung: Jedes Essen ändert Hunger, Durst und Leben wie in Ash. Axt fällt, Hacke baut ab, Messer zerlegt. Zwei Fenster.
- Commit: `s7games/Ash`.

### Aufgabe a5: Stationen, Rezepte, Startausrüstung
- Schritte: Rezept-Tabellen je Station aus `umrechnen.py`. Stationen per Schleife als Kinder von `BP_Crafting_Master`, dazu Kochtopf. Startausrüstung aus `DT_StartingEquipment.csv` (8 Zeilen) nach „Starting Items“ in `BP_PlayerInventoryComponent`. Feuer und Öfen bekommen die Ash-Brennstoffe. In U3a werden Stationen per Skript gestellt, Setzen kommt in U3b.
- Prüfung: An jeder Station ein Rezept herstellen, Haltbarkeit stimmt. Neuer Spieler hat die Startausrüstung. Zwei Fenster.
- Commit: `s7games/Ash`.

### Aufgabe a6: Testkarte und Handtest U3a
- Schritte: Plätze für Rohstoffe, Werkzeuge und Waffen, Kleidung, Essen und Stationen auf der neuen Testkarte, mit Kisten, blauen Schildern und Prüfpunkten. Handtest-Seite als Artifact mit Urteils-Knöpfen, englischen Spielnamen und genauer Angabe, was aus welcher Kiste wohin kommt.
- Prüfung: Handtest mit zwei Spielern (Listen Server) bestanden.
- Commit: `s7games/Ash`, Handtest-Liste in G:\Game.

## Aufgaben U3b „Bauen“

### Aufgabe b1: Hausteile auf UMPS-Raster
- Schritte: `hausteile_plan.py` mit `ELTERN` und `KLASSEN` auf UMPS-Teile umstellen (Teiltyp `E_BuildingPart`: Fundament → Foundation, Dreieck-Fundament → AngledFoundation, Decke → Floor, Dreieck-Decke → AngledFloor, Wände und Rahmen → Wall, Dach → Roof, Tür, Fenster und Läden → Special, Treppe und Rampe an `BP_StairsPart`, Teiltyp im Editor ablesen). **Je Form und Stufe eine eigene Klasse und ein eigener Geist**, denn `GhostMesh` ist eine Klasse und die Rückgabe braucht eine eindeutige Klasse. `setup_hausteile.py` und `gen_build_items.py` legen Klassen, Geister, Gegenstände und Rezepte an. Kollision 1:1 vom UMPS-Teil, Modell als `AshMesh`. Zuerst die Formen auf dem UMPS-Raster, ohne Ash-Andockpunkte.
- Prüfung: `check_hausteile.py` grün. Je Gruppe (Boden, Wände, Dach, Treppen, Türen) setzen und einrasten, Server und Client, Speichern und Laden.
- Commit: `s7games/Ash`, eine Gruppe je Commit.

### Aufgabe b2: Aufwerten
- Schritte: Die 94 Aufwertungen als Zeilen in `DT_Crafting_Building`, `UpgradeBuildingID` an Stroh und Holz.
- Prüfung: Stroh-Wand → Holz → Stein, Kosten werden abgezogen.
- Commit: `s7games/Ash`.

### Aufgabe b3: Rückgabe, Fahne, Platzierbares
- Schritte: In `SERVERDestroyBuilding` ablesen, ob `DecraftItems` zurückkommen. Wenn ja: `DecraftItems = (eigene ID, 1)` je Zeile, `AshRefund` und Tag an der Timber Wall entfernen. Wenn nein: `AshRefund` sucht die Zeile über `FinalBuildingClass`. Cupboard zur Fahne umbauen (Urteil U2), mit Ausnahmeliste Schlafrolle und Feuer. Schlafrolle (UMPS `Bed`), Kisten (20 Plätze), Zäune, Fackeln, die Stationen aus U3a setzbar machen.
- Prüfung: Drei verschiedene Teile abreißen, jedes kommt zurück, auch nach dem Laden. Ohne Fahne kein Bauen.
- Commit: `s7games/Ash`.

### Aufgabe b4: Ash-Sonderformen
- Schritte: Die 27 Formen mit eigenen Andockpunkten (`ANDOCK`, 15 eigene Andockarten): Balken, Pfeiler, Randleisten, Dachecken, Dachüberstand, Dachenden, Läden, Geländer, halbe und lange Treppen. Andockpunkte als „Get … Locations“ in den Ash-Klassen, Sonderregeln einzeln (Dach braucht zwei Halter, Decke als Balkon, Nachbarbox).
- Prüfung: `check_hausteile.py` grün, die Punkte aus den Handtests vom 02. und 03.11. wiederholen.
- Commit: `s7games/Ash`, eine Gruppe je Commit.

### Aufgabe b5: Testkarte und Handtest U3b
- Schritte: Platz Hausteile mit Kisten je Gruppe, Platzierbares, Fahne. Handtest-Seite wie bei a6.
- Prüfung: Handtest mit zwei Spielern bestanden.
- Commit: `s7games/Ash`, Handtest-Liste in G:\Game.

## Abschluss
- Je Kapitel ein Bericht nach `docs/analysis/` (Gebaut, Entscheidungen, Gelernt, Fehler, Offen), Zeile in `docs/STAND.md`, Kapitel-Stand in `docs/ROADMAP.md`, Push `s7games/Ash`.
- Schätzung: U3a 2–3 Tage, U3b 3–4 Tage, zusammen etwa ein bis zwei Tage mehr als die 4–5 Tage im Entwurf, wegen Zusammenlegen der Rohstoffe und Umzug der Modelle.
- U6 bekommt zurück: Verderben, Baupläne lernen, Stationsstufen, weitere Pfeilarten.
- Danach U4 (Fenster im Ash-Aussehen).
