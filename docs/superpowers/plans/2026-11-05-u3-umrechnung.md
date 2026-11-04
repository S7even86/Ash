# Plan: Kapitel U3 „Gegenstände, Rezepte, Stationen, Hausteile“ (UMPS-Umzug)

Datum: 2026-11-05 (vorbereitet 04.11. abends, ohne Editor) · Bezug: [Entscheidung 0011](../../decisions/0011-umps-als-grundlage.md), [Entwurf Umzug](../specs/2026-11-04-umps-umzug-design.md) (Zeile U3), [UMPS-Doku](../../reference/umps-doku.md), [Bericht U1](../../analysis/2026-11-04-umps-u1-bericht.md), [Übergabe U2](../../analysis/2026-11-04-umps-u2-uebergabe.md), [Stationen und Rezepte](../../reference/crafting-stationen-rezepte.md)

## Ziel
Alle Ash-Gegenstände stehen in `DT_ItemData` des neuen Projekts (`H:\ASH`), alle Rezepte in einer Tabelle je Station, die Stationen sind setzbar, die Hausteile von House Forge sind Gegenstände mit UMPS-Vorschau und Einrasten. Beim Abriss kommt das Teil zurück, ohne Tag je Teil. Die Fahne ersetzt den UMPS-Cupboard. Alles läuft per Skript aus den Ash-Tabellen, nichts wird von Hand eingetippt. Ende: Plätze auf der neuen Testkarte, Handtest mit zwei Fenstern bestanden.

## Voraussetzungen
- U2 ist fertig und im Handtest abgenommen (Regel aus Entscheidung 0010). Die Ordner liegen dann wie heute schon gelesen: Strukturen unter `/Game/Ash/Core/Structs/`, Tabellen unter `/Game/Ash/Core/Data/Inventory/`, Stationen unter `/Game/Ash/Buildings/Blueprints/Final/`.
- Editor auf Englisch (Blueprint-DSL), MCP auf Port 8000.
- S7even hat die Fragen unten beantwortet.

### Bestand Ash (gezählt 04.11. aus `G:/Game/Tools/ash_tables/`)
| Tabelle | Zeilen | Inhalt |
|---|---|---|
| `DT_Items.csv` | 682 | 237 Bauteile und Platzierbares, 83 Kleidung und Rüstung, 80 Baupläne und Quest, 71 Waffen, 70 Werkzeuge, 68 Rohstoffe, 56 Essen und Trinken, 11 Munition, 6 sonstige. **Im Spiel erreichbar** (über Start-Rezepte, Beute, Startausrüstung): **465**, darunter 145 `Ash_Build_*`, 65 `Ash_Plan_*`, 36 `Ash_Cloth_*`. Nicht erreichbar: 217, fast nur ESRPG-Reste und Qualitätsstufen (`_Gut`, `_Meister`). |
| `DT_Blueprints.csv` (Rezepte) | 627 | 273 `Ash_Recipe_*`, 64 `Ash_Upgrade_*`, Rest ESRPG. Jedes Rezept hat genau ein Ergebnis. 94 haben keins (Aufwertungen). Erfahrung überall 0. 5 Rezepte geben eine eigene Haltbarkeit mit. |
| `DT_CraftingLists.csv` | 22 Listen | 193 Start-Rezepte: Character 77, Workbench 91, Campfire2 11, AlchemyTable 11, Anvil 6/7/7 (Stufe 1–3), Campfire 6, Mortar 4, Furnace 4, BeeSkep 2, je 1 MillStone, PressBarrel, Well, WaterStorage, TanningRack, CharcoalKiln; leer: AlchemicalCauldron, ResearchTable, Furnace2, TailorBench, MasonBench. 434 Rezepte stehen in keiner Liste und werden über Baupläne gelernt. |
| `ash_recipes_slice.csv` | 239 | Ash-Rezepte mit Station: Workbench 130, MasonBench 45, Anvil 23, AlchemyTable 10, TailorBench 8, Campfire 7, Character 5, Mortar 3, Furnace 3, BeeSkep 2, je 1 TanningRack, CharcoalKiln, PressBarrel |
| `DT_BuildingObjects.csv` | 241 | 210 ESRPG-Bauteile, 25 Ash-Platzierbare (Schlafrolle, Zaun, Stall …) |
| `Tools/hausteile_plan.py` | 122 Teile | 57 Formen in drei Stufen (Stroh, Holz, Stein), Klasse je Form, Andockpunkte `ANDOCK`. Der Entwurf nennt 125, seit 03.11. gestrichen: Strohbüschel und gesperrte Dachteile. |
| `DT_LootLists.csv` | 162 | Beute von Bäumen, Felsen, Tieren, Truhen. Gehört zu U6 (Fällen, Sammeln), in U3 nur als Nachweis, dass die Gegenstände gebraucht werden. |

Weitere Zahlen: 25 Gegenstände verderben, 218 haben Haltbarkeit, 147 haben eine Benutzen-Fähigkeit (Essen, Tränke, Baupläne, Werkzeug-Wurf).

### Bestand UMPS (gelesen aus den .uasset-Namenslisten, nichts geändert)
- `S_InventoryItemData` (Zeile in `DT_ItemData`) hat **14 Felder**: `Name`, `Description`, `MaximumStack`, `ItemType`, `ItemIcon`, `Actions`, `HoldableClass`, `ArmorProperties`, `BuildingData`, `SellPrice`, `Weight`, `Rarity`, `DecraftItems`, `Mesh`.
- **Kein Feld für Haltbarkeit, Verderben, Tags oder Essen-Werte.** Haltbarkeit steht im Gegenstand im Inventar (`S_InventoryItem.Durability`) und wird beim Herstellen aus dem Rezept gesetzt (`S_CraftingRequiement.Durability`). Die Essen-Werte (`S_Item_SurvivalProperties`: `HealthtoAdd`, `HungertoAdd`, `ThirsttoAdd`, `ToxictoAdd`, `EffectID`, `EffectstoNull`) stehen in der Halte-Klasse, eine Klasse je Essen (`BP_Holdable_Edible_Food_Apple` usw.).
- `S_Item_ArmorProperties`: `ArmortoAdd` (eine Aufzählung, vermutlich der Platz am Körper `E_ArmorType`, **im Editor prüfen**), `ArmorProtectionPercent`, `TemperaturetoAdd`, `WeighttoAdd`, `SlotstoAdd`, `ArmorMesh`, `HideMesh`, `PostprocessMaterialEffect`, `ShieldSettings`.
- `S_Building`: `BuildType`, `GhostMesh`, `CollisionTransform`, `FinalBuildingClass`, `Health`, `RepairAddHealth`, `SupportSnapping`, `UpgradeBuildingID`.
- Rezept-Zeile `S_CraftingRequiement`: `CraftedItemID`, `CraftedItemBaseAmount`, `CraftingTime`, `Durability`, `RecipeItems` (Liste aus `ItemID` und `Amount`).
- Aufzählungen: `E_ItemType` Food, Armor, Range Weapon, Other, Range Weapon Attachment, Melee Weapon · `E_ItemRarity` Common, Uncommon, Rare, Epic, Legendary · `E_ArmorType` Head, Chest, Legs, Feet, Backpack, Vest, Mask, Shield · `E_BuildingType` Building, Prop, Lock · `E_BuildingPart` Floor, Wall, Ground, Special, Roof, Foundation, AngledFoundation, AngledFloor.
- **Station findet ihre Tabelle:** `BP_Crafting_Master` hat die Variable „Crafting Data Table“ (Vorgabe `DT_Crafting_Player`), `BP_Workbench` ist ein Kind davon mit `DT_Crafting_Workbench`. Eine neue Station ist also ein Kind von `BP_Crafting_Master` mit eigener Tabelle.
- Der gespeicherte Bau (`S_BuildSave`) enthält `BuildData` mit `FinalBuildingClass`, aber keine Gegenstands-ID.

### Umrechnungs-Tabelle Gegenstände (`DT_Items` → `DT_ItemData`)
| UMPS-Feld | Ash-Quelle | Regel |
|---|---|---|
| Zeilenname | `---` (Zeilenname) | Ash-ID, siehe Frage 2 (ESRPG-Namen umbenennen) |
| `Name` | `Tools/sprache/texte.csv`, Spalte `en` (sonst `de`) | reiner Text, **kein `NSLOCTEXT(...)`** (Fehler Handtest U1 Runde 1). Sprache: Frage 3 |
| `Description` | wie `Name`, Zeile `Description` | wie `Name` |
| `MaximumStack` | `MaxStack` | 1:1 |
| `ItemType` | aus `ItemTags` | `Stance.Food`/`Stance.Drink` → Food · `Items.Equipment.*` → Armor · `Items.Weapon.Bow` → Range Weapon · übrige Waffen → Melee Weapon · Werkzeuge: **im Editor prüfen** an der UMPS-Axt (`Axe`) · Rest (Rohstoffe, Bauteile, Baupläne, Munition) → Other. Wert als interner Name (`NewEnumeratorN`), Zuordnung einmal im Editor auslesen |
| `ItemIcon` | `Icon` | Pfad nach dem Umzug (Aufgabe 2) |
| `Actions` | – | Vorgabe `("Split","Drop")`. Welche Werte es sonst gibt (Benutzen, Anlegen), **im Editor prüfen** an den UMPS-Zeilen `Apple` und `BlackJacket` |
| `HoldableClass` | Art des Gegenstands | Bauteil und Station → `BP_Holdable_Building` · Essen → Essen-Klasse (Frage 12) · Werkzeug und Waffe → Kind der passenden UMPS-Halte-Klasse (Axt, Messer, Speer, Bogen, Schwert) · Rohstoff, Bauplan → was UMPS bei `Wood` einträgt, **im Editor prüfen** |
| `ArmorProperties` | `EquipmentAttributes`, `ItemTags`, `ash_kleidung.csv` | `ArmortoAdd` ← Tag `Equipment.Head/Body/Legs/Feet/…` · `ArmorProtectionPercent` ← `Base.Armor` über die Staffel 10–55 % aus dem [Schaden-Entwurf](../specs/2026-11-02-schaden-eine-stelle-design.md) · `TemperaturetoAdd` ← `Ash.Attributes.Insulation` · `WeighttoAdd` ← `Base.MaxWeight` · `SlotstoAdd` ← 0 (Taschen später) · `ArmorMesh`, `HideMesh` leer bis U5. `HideMesh` auch leer **angeführt** schreiben (Falle U1) |
| `BuildingData` | `hausteile_plan.py`, `DT_BuildingObjects.csv`, `ash_building_slice.csv` | `BuildType`: Hausteil → Building, Station und Möbel → Prop, Schloss → Lock · `GhostMesh` ← Modell je Stufe (`MESH`) · `FinalBuildingClass` ← Ash-Klasse je Form **und Stufe** (siehe Aufgabe 8) · `CollisionTransform` ← vom UMPS-Gegenstück derselben Form · `Health` ← `HALTBAR` bzw. `MaxDurability` · `RepairAddHealth` ← 5 % von `Health` (UMPS-Wand: 25 von 500) · `SupportSnapping` ← True bei Hausteilen · `UpgradeBuildingID` ← nächste Stufe (Frage 9) |
| `SellPrice` | `CostValue`, Wert `Coins` | gerundet |
| `Weight` | `Weight` | 1:1 |
| `Rarity` | Qualitätsstufe aus dem Namen | ohne Zusatz → Common, `_Gut` → Uncommon, `_Meister` → Rare (Frage 11) |
| `DecraftItems` | – | leer, außer Frage 10 entscheidet anders |
| `Mesh` | `StaticMeshes`, Eintrag `Drop` | Pfad nach dem Umzug |

**Fällt weg** (UMPS hat keine Stelle dafür): `ItemHandle` (der Zeilenname reicht), `ItemClass`, `MaxCharges`, `SkeletalMeshes` (Jess-Figur, Kleidung kommt in U5), `Sounds` (UMPS-Geräusche je Halte-Klasse), `Handles` (gehen in `HoldableClass` und `BuildingData` auf), `UseAbilityClass` (geht in die Halte-Klasse auf).

**Geht anderswohin:**
- `MaxDurability` → `Durability` in jeder Rezept-Zeile, die den Gegenstand herstellt, und in der Startausrüstung.
- `ItemTags` → Brennstoff (`Fuel.Wood`) in die Brennstoff-Liste der Station (`S_ItemFuel`) · `Repairable` → Zeile in `DT_Crafting_Repair` · `Stance.*` → Halte-Klasse.
- Waffen- und Werkzeugwerte (`Damage`, `WoodcuttingDamage`, `MiningDamage`, `AttackRange`) → Standardwerte der Halte-Klasse. Welche Felder es dort gibt: **im Editor prüfen** an `BP_Holdable_MeleeWeapon` und `BP_Holdable_MeeleWeapon_Harvestable_Axe`. Quelle der Zahlen ist `ash_schaden.csv` aus Kapitel 8, sobald es sie gibt, bis dahin `DT_Items.csv`.

**Fehlt in UMPS** (bleibt vorerst weg oder wird später gebaut): Verderben (25 Gegenstände, Frage 5), Rezepte lernen über Baupläne (65 Baupläne, 434 Rezepte, Frage 6), Werte von Kleidung für Höchst-Energie und Höchst-Leben (`MaxEnergy`, `MaxHealth`).

### Umrechnungs-Tabelle Rezepte (`DT_Blueprints` → `DT_Crafting_<Station>`)
| UMPS-Feld | Ash-Quelle | Regel |
|---|---|---|
| Zeilenname | `ID` | Rezept-ID (`Ash_Recipe_*`). Welchen Zeilennamen U1 für die Timber Wall gewählt hat: **im Editor prüfen** und gleich halten |
| `CraftedItemID` | `ResultItems`, `RowName` | genau ein Ergebnis je Rezept (geprüft) |
| `CraftedItemBaseAmount` | `ResultItems`, `Amount` | 1:1 |
| `CraftingTime` | `RequiredTime` | 1:1, Sekunden |
| `Durability` | `ResultItems`, `Durability` | −1 → `MaxDurability` des Ergebnisses aus `DT_Items`, sonst der Wert (5 Rezepte) |
| `RecipeItems` | `RequiredItems` | je Zutat `ItemID` und `Amount`. `Charges`, `Durability`, `Decay` der Zutaten fallen weg |

Fällt weg: `Name`, `Description`, `Icon` des Rezepts (UMPS zeigt den Gegenstand), `Experience` (überall 0), `Tags`.
Nicht in die Rezept-Tabellen: die 94 Rezepte ohne Ergebnis (Aufwertungen). Sie werden Kosten der nächsten Hausteil-Stufe (Frage 9).

### Stationen
| Ash-Station | UMPS-Ziel | Art |
|---|---|---|
| Character (aus der Hand) | `DT_Crafting_Player` | Rezept-Tabelle, vorhanden |
| Workbench | `DT_Crafting_Workbench`, `BP_Workbench` | vorhanden |
| Anvil 1–3, Campfire 1–2, Furnace 1–2 | je Stufe eine Tabelle oder eine gemeinsame | Frage 7 |
| MasonBench, AlchemyTable, AlchemicalCauldron, TailorBench, Mortar, MillStone, PressBarrel, BeeSkep, Well, WaterStorage | `DT_Crafting_<Station>` + Kind von `BP_Crafting_Master` | Rezept-Tabelle |
| Furnace, CharcoalKiln, TanningRack | Veredeln (`BPC_ItemRefinery`, Vorlage `BP_Rafinery_Furnace`) mit Brennstoff und Zeit | Frage 8 |
| Kochtopf am Lagerfeuer | Rezept-Tabelle am Feuer, Feuer selbst über `BP_Rafinery_Campfire` | Frage 8 |
| ResearchTable | – | leer, entfällt |

Modelle der Stationen: die Ash-Modelle aus `Buildings/CraftingStations/<Station>/` (Ordner-Regel S7even), Klassen dort ablegen.

### Fragen an S7even (eine je Runde, Vorschlag zuerst)
1. **Umfang:** nur die 465 im Spiel erreichbaren Gegenstände umziehen (Vorschlag) oder alle 682?
2. **Zeilennamen:** ESRPG-Namen wie `Component_Wood`, `Tool_SharpStone`, `Weapon_Sword` jetzt auf `Ash_…` umstellen (Vorschlag, das neue Projekt hat keine alten Spielstände) oder behalten?
3. **Sprache der Namen:** Englisch aus `texte.csv` (Vorschlag, Deutsch später über die Übersetzung) oder Deutsch?
4. **Fremde Modelle und Symbole:** 177 Symbole und 216 Modelle kommen aus ESRPG und dürfen nicht mit. Vorerst UMPS-Modelle oder ein Platzhalter (Vorschlag), Ersatz in einem eigenen Durchgang?
5. **Verderben** (25 Gegenstände): bis nach dem Gleichstand weglassen (Vorschlag) oder in U3 nachbauen?
6. **Baupläne:** alle Rezepte von Anfang an frei (Vorschlag für U3, Lernen kommt später zurück) oder Lernen gleich nachbauen?
7. **Stationen mit Stufen** (Amboss 1–3, Ofen 1–2, Feuer 1–2): je Stufe eine Tabelle (Vorschlag) oder eine Tabelle für alle Stufen?
8. **Veredeln:** Schmelzofen, Köhlerei und Gerbgestell über das UMPS-Veredeln mit Brennstoff und Zeit (Vorschlag), Kochtopf als Rezept-Tabelle am Feuer?
9. **Hausteil-Stufen:** Aufwerten Stroh → Holz → Stein über `UpgradeBuildingID` behalten, wenn UMPS es kann (Vorschlag, im Editor prüfen), sonst jede Stufe als eigenes Teil ohne Aufwerten?
10. **Abriss:** das ganze Teil kommt zurück wie in U1 (Vorschlag) oder nur ein Teil der Rohstoffe (`DecraftItems`)?
11. **Qualität:** Gut → Uncommon, Meister → Rare (Vorschlag), Farbe und Name so lassen?
12. **Essen-Werte:** eine Ash-Essen-Klasse, die ihre Werte aus einer kleinen Tabelle je Gegenstands-ID liest (Vorschlag, 56 Klassen gespart), oder eine Klasse je Essen wie bei UMPS?

## Aufgaben

### Aufgabe 1: Im Editor nachlesen (rund 1 h, nichts ändern)
- Schritte: interne Namen (`NewEnumeratorN`) aller fünf Aufzählungen oben auslesen. `Actions`, `ItemType`, `HoldableClass` an den UMPS-Zeilen `Apple`, `BlackJacket`, `Axe`, `Wood` ansehen. Zeilenname der U1-Zeile in `DT_Crafting_Workbench`. Wie UMPS aufwertet (`UpgradeBuildingID`, `DT_Crafting_Building`). Schadensfelder der Nahkampf-Klassen.
- Prüfung: Ergebnisse stehen in diesem Plan unter „Umrechnungs-Tabelle“, alle „im Editor prüfen“ sind ersetzt.
- Commit: Plan in G:\Game.

### Aufgabe 2: Modelle und Symbole umziehen
- Schritte: aus `G:/Game` per Editor-Migrate nach `H:/ASH`: 393 Ash-Symbole (`/Game/Ash/UI/Icons`), 65 Ash-Modelle (`/Game/Ash/Items`), Modelle aus den Paketen unter `/Game/Vendor/` (ArtisanToolsPack 23, UltimateFarming 3, Weapon_Pack 2, ScavengersLootPack 2, Brushify 2, je 1 Sketchfab, Quixel_Bow_Wood_01, MedievalGameEnvironment, Ship, Dungeon). Nur ganze Pakete oder genau die Dateien, keine ESRPG-Abhängigkeiten mitziehen. ESRPG-Ersatz nach Frage 4. Herkunft in `docs/reference/lager-lizenzen.md`.
- Prüfung: Zählskript meldet 0 fehlende Pfade außer den ESRPG-Pfaden; Asset-Registry ohne Verweis auf `/Game/EasySurvivalRPG`.
- Commit: `s7games/Ash`, getrennt nach Symbolen und Modellen (große Dateien: Git-Regeln aus `H:\ASH\WIEDERHERSTELLEN.md` beachten).

### Aufgabe 3: Zuordnungstabelle (ohne Editor)
- Schritte: `H:/ASH/Tools/u3/zuordnung.csv` mit einer Zeile je Gegenstand: alte ID, neue ID, Art, `ItemType`, `HoldableClass`, `Rarity`, Station. Quelle sind Kopien der Ash-Tabellen in `H:/ASH/Tools/u3/quelle/`, damit H:\ASH nicht von G:\Game abhängt.
- Prüfung: jede Zutat und jedes Ergebnis aller übernommenen Rezepte findet seine neue ID, keine ID doppelt.
- Commit: `s7games/Ash`.

### Aufgabe 4: Umrechnungs-Skript (ohne Editor)
- Schritte: `H:/ASH/Tools/u3/umrechnen.py` liest Quelle und Zuordnung und schreibt `DT_ItemData.csv` und eine `DT_Crafting_<Station>.csv` je Station. Grundlage ist der exportierte Plattenstand (Aufgabe 5, Schritt 1): alle alten UMPS-Zeilen bleiben Zeichen für Zeichen gleich, die Ash-Zeilen kommen dazu. Alle Aufzählungen und Listen angeführt (`("Skin Color")`). Eingebaute Selbstprüfung mit `assert` (Spaltenzahl, Anführung, Verweise).
- Prüfung: `python -I umrechnen.py --pruefen` grün.
- Commit: `s7games/Ash`.

### Aufgabe 5: Gegenstände einspielen
- Schritte: (1) `export.py` im Editor schreibt `DT_ItemData` und die Rezept-Tabellen als CSV nach `Tools/u3/vorher/`. (2) Umrechnen. (3) `einspielen.py`: `fill_from_csv_string`, danach sofort neu exportieren und Feld für Feld gegen das Soll vergleichen, alte Zeilen eingeschlossen. Erst bei Gleichheit speichern. **Nicht über JSON** (verliert `Name`).
- Prüfung: Vergleich ohne Abweichung; im Spiel ein Rohstoff, ein Werkzeug, ein Kleidungsstück und ein Essen ins Inventar, Name und Symbol richtig.
- Commit: `s7games/Ash`.

### Aufgabe 6: Halte-Klassen
- Schritte: Essen nach Frage 12. Werkzeuge und Waffen als Kinder der UMPS-Halte-Klassen, Werte als Standardwerte, Modell im Aufbau-Skript (Komponenten an Kindklassen gehen über MCP nicht, Lehre U1). Sockel-Namen englisch.
- Prüfung: jedes Essen ändert Hunger, Durst, Leben wie in Ash; Axt fällt, Hacke baut ab, Messer zerlegt; zwei Fenster.
- Commit: `s7games/Ash`.

### Aufgabe 7: Stationen und Rezepte
- Schritte: je Station Klasse (Kind von `BP_Crafting_Master` bzw. Veredeln nach Frage 8) unter `/Game/Ash/Buildings/CraftingStations/<Station>/`, Rezept-Tabelle, Gegenstand mit `BuildingData` (Prop), Geist. Stufen nach Frage 7.
- Prüfung: an jeder Station ein Rezept herstellen, beim Veredeln Brennstoff und Zeit; zwei Fenster.
- Commit: `s7games/Ash`.

### Aufgabe 8: Hausteile
- Schritte: je Form eine Klasse als Kind des UMPS-Teils mit demselben Teiltyp (`E_BuildingPart`: Fundament → Foundation, Dreieck-Fundament → AngledFoundation, Decke → Floor, Dreieck-Decke → AngledFloor, Wände und Rahmen → Wall, Dach und Dachteile → Roof, Tür und Fenster und Läden → Special, Treppen und Rampen: **im Editor prüfen**, UMPS hat `BP_StairsPart`). **Je Stufe eine eigene Kindklasse** (Modell je Stufe), sonst ist die Rückgabe beim Abriss mehrdeutig. Geist je Form als Kind des passenden `BP_Ghost_*`. Modell über die Kind-Komponente `AshMesh` mit Versatz, Kollision 1:1 vom UMPS-Teil (Lehren U1). Ash-Andockpunkte aus `ANDOCK` als „Get … Locations“, wo die Form vom UMPS-Raster abweicht. Sonderregeln (Dach braucht zwei Halter, Decke als Balkon, Nachbarbox) einzeln danach.
- Prüfung: je Gruppe (Boden, Wände, Dach, Treppen, Kleinteile, Türen) setzen und einrasten, Server und Client; Speichern und Laden.
- Commit: `s7games/Ash`, eine Gruppe je Commit.

### Aufgabe 9: Rückgabe allgemein und Fahne
- Schritte: `AshRefund` in `BP_Holdable_BuildingPlan` umbauen: statt Tag sucht es in `DT_ItemData` die Zeile, deren `BuildingData.FinalBuildingClass` die Klasse des abgerissenen Teils ist (einmal beim Start als Zuordnung Klasse → ID merken). Geht auch nach dem Laden, weil der Spielstand die Klasse speichert. Tag an der Timber Wall danach entfernen. Cupboard zur Fahne umbauen (U2-Urteil „umbauen“): Fahne nötig zum Bauen und Abreißen, Schlafrolle und Feuer ausgenommen.
- Prüfung: drei verschiedene Teile abreißen, jedes kommt zurück; nach Laden ebenso; ohne Fahne kein Bauen.
- Commit: `s7games/Ash`.

### Aufgabe 10: Testkarte und Handtest
- Schritte: auf der neuen Testkarte aus U2 je ein Platz für Rohstoffe, Werkzeuge und Waffen, Kleidung, Essen, Stationen, Hausteile, mit Kisten, blauen Schildern und Prüfpunkten. Handtest-Seite als Artifact mit Urteils-Knöpfen, englische Spielnamen, genau sagen, was aus welcher Kiste wohin.
- Prüfung: Handtest mit zwei Spielern (Listen Server) bestanden.
- Commit: `s7games/Ash`, dazu Handtest-Liste in G:\Game.

## Abschluss
- Bericht nach `docs/analysis/` (Gebaut, Entscheidungen, Gelernt, Fehler, Offen), Zeile in `docs/STAND.md`, Kapitel-Stand in `docs/ROADMAP.md`, Push `s7games/Ash`.
- Schätzung bleibt 4–5 Tage. Der Umzug der Modelle und Symbole (Aufgabe 2) kann einen Tag dazugeben.
- Danach U4 (Fenster im Ash-Aussehen).
