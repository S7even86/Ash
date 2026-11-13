# Lizenzprüfung AshLager (alle Ordner in `G:\AshLager\AshLager\Content`)

Stand: 2026-10-01, Nachträge 06.10.2026 · nur gelesen, kein Editor geöffnet, nichts im Lager oder in Ash verändert · Bezug: Lager-Spec `docs/archiv/vor-umps/superpowers/specs/2026-09-30-ash-lager-design.md` §5 Schritt 2

## Methode (kurz)

1. **Ordner und Asset-Namen** aller 52 Wurzelordner und der 2 Packs in `Content\Content\` gelistet (18 239 `.uasset`).
2. **`.uasset`-Bytes** durchsucht nach `/Game/…`-Pfaden (welcher Ordner hängt von welchem ab), nach der Engine-Kennung (`++UE4+Release-x.y`) und nach Quell-Importpfaden der Hersteller (FBX/Texturen).
3. **Zeitstempel:** „Zum Projekt hinzufügen“ im Launcher schreibt alle Dateien eines Packs in derselben Minute (hier 30.09. 23:05–23:46 und 01.10. 08:25–08:27). Ordner, die im selben Lauf entstanden sind, gehören zum selben Fab-Pack. Von Hand kopierte Altbestände haben dagegen alte Zeitstempel (2017–2023).
4. **Abgleich** mit `docs/fab-library/fab_library.json` (Export 28.09., 632 Einträge): Titel, Hersteller, Lizenz und Herstellerangaben (Zahl der Meshes, Texturen und Materialien). Dazu kommen `docs/reference/asset-inventory.md` §7/§9 und `docs/reference/mesh-quellen*.md` (Stilregel §4).

**Lizenz:** ✅ = passender Titel in der eigenen Fab-Bibliothek. P = Personal (kommerziell bis 100 k $ Jahresumsatz), Pro = Professional, UEM = UE Marketplace License, UEFN-Ref = nur Referenz in UEFN (für Unreal ohne Bedeutung). ✅ Epic = von Epic veröffentlicht oder Engine-Vorlageninhalt (StarterContent, Third Person). ❓ = Besitz nicht belegt. ❌ = kein passender Titel in der Bibliothek.

## Tabelle

| Ordner im Lager | Produkt (Fab-Titel / Hersteller) | Lizenz | Stil passt zu Ash? | Beleg |
|---|---|---|---|---|
| `AnimalVarietyPack` | ANIMAL VARIETY PACK / PROTOFACTOR | ✅ P, Pro, UEM | ja – realistische Wildtiere, ältere Optik | JSON-Titel; Ordner Crow/Deer/Fox/Pig/Wolf; Inventar §9 ✅ |
| `AnimatedWoodenCrateV1` | Animated Wooden Crate / DavidDecoy | ✅ P | ja – Holzkiste mit Öffnen-Animation | JSON: 3 SM, 1 SK, 8 Texturen, genau wie im Ordner |
| `Barrels` | Ultimate Ship Package / 110+ Assets / PackDev (Teilordner) | ✅ UEFN-Ref, P, Pro, UEM | ja – 13 Fässer (ein Ölfass prüfen) | gleicher Launcher-Lauf wie `Ship` (23:41:56); Ship-Karten verweisen 228× darauf |
| `Bitpart-Medieval` | Bitpart \| Medieval Archetypes / Bitpart.AI | ✅ P | teils – NPC-Abläufe gut, Props nur Platzhalter | JSON: 17 Aktionen, 33 Platzhalter-Props; braucht Bitpart-Plugin (`/Game/Bitpart…` fehlt) |
| `Burlap_Sacks` | Medieval Burlap Sack Pack / Animaster Studio (erworben 29.09.2026) | ✅ CC-BY 4.0 – Namensnennung im Abspann | ja – realistische Jutesäcke | Fab-Export 02.10.2026 (`docs/fab-library/fab_library_2026-10-02.csv`) |
| `EssentialAnimation/BowAndArrow` | Essential Bow and Arrow Animation Pack / space.bar.anim (Fab 0a4e5d50, erworben 19.10.2026) | ✅ Standardlizenz | ja – Bogen: Zielen/Ziehen/Halten/Lösen Begin+Loop in drei Varianten, Nachladen Rücken/Hüfte/Seite, UE4- und UE5-Fassung (je 997 Dateien), Beispiel-Charakter `Blueprint/BP_ThirdPersonCharacter` mit Enhanced Input | Lager 19.10. 12:05; Wahl von S7even für Zielen/Spannen (docs/analysis/2026-10-19-umrechner-probe-arme.md) |
| `CavesAndDungeons` | Caves and Dungeons / Sonus Novum (Musik) | ✅ P | ja – düstere Höhlen-Musik | JSON: 42 WAV + 42 Cues = 84 Dateien im Ordner |
| `CombatMagicAnims` | Combat Magic Animations / SoerGame | ✅ Pro | ja – Zauber-Anims, Epic-Skelett | JSON; Inventar §9 ✅ |
| `Content` (verschachtelt) | kein Pack, nur ein falsch verschachtelter Behälter für die zwei Zeilen darunter | – | – | Ordnerstruktur |
| `Content/Animal_pack_ultra` | Animal Pack Ultra (Hersteller unbekannt), Altkopie aus `F:\UnrealAssets\Mesh\Animal Pack Ultra` | ❌ nicht in Bibliothek | teils – UE 4.18, ältere Qualität | Inventar §9 ❌; Zeitstempel 2020-06-06 (kopiert, kein Launcher); entfernt 06.10.; **15.10. auf Wunsch S7even wieder ins Lager kopiert** nach `Content/Vendor/Animal_pack_ultra` (461 Assets aus der F:-Altkopie; Lizenz vor Release klären, Regel „Lizenz am Schluss“) |
| `Content/DG_medieval_VK` | „Modular medieval asset pack“, Altkopie aus `F:\UnrealAssets\Modular medieval asset pack` (dort Link „Game-asset.info“) | ❌ nicht in Bibliothek | teils – Mittelalter-Baukasten, ungeprüft | F:-Kopie enthält denselben Ordner `DG_medieval_VK`; Inventar §7/§9 ❌; Zeitstempel 2023-12-30; **entfernt – Stand 06.10. nicht mehr im Lager** |
| `DragonCave` | Dragon Cave / Denys Rutkovskyi | ✅ Pro | ja – realistische Höhle, 4K, LODs | JSON: 115 Meshes = 115 SM im Ordner |
| `Dungeon` | Dungeon Environment / 135+ Assets / PackDev | ✅ P | ja – Kerker, Folter, Taverne; keine LODs | JSON: 135 Meshes, 217 Materialien, 446 Texturen; Ordner: 135 SM, 217 M/MI, 445 T |
| `DynamicVolumetricSky` | Dynamic Volumetric Sky / Natural Level | ✅ P, Pro, UEM | ja – Himmel/Wetter | JSON; Inventar §9 ✅ |
| `EuropeanBeech` | European Beech / Quixel Megascans (nicht die Megaplants-Fassung) | ✅ P, Pro, UEM | ja – Fotoscan-Buche; 8K, sehr schwer | JSON; Impostor/PivotPainter-Ordner = Megascans-Fassung |
| `DarkFantasyPack_01` | unbekannt (im Lager seit 03.10.2026, 13:06) | ❓ Herkunft prüfen | – | noch nicht zugeordnet |
| `FantasyBundle` | Fantasy Bundle Environment Kit 3 in 1 / Denys Rutkovskyi | ✅ P, Pro, UEM | ja – PBR-Burg, Höhle, Architektur | JSON: 291 Meshes (Ordner 288 SM); MQ: erste Wahl Kreaturenlager |
| `Fantasy_Pack` | Fantasy Characters (Pack) / Bugrimov Maksim (heruntergeladen 03.10.2026) | ✅ P, Pro, UEM | ja – Banditen (Barbar, Wikinger Ulf, Krieger, Ritter), UE4-Mannequin-Skelett, 92 Anims | mesh-quellen-fab.md; 03.10. nach Ash übernommen (vendor-migrationen.md) |
| `FreeAnimsMixPack` | Free Anims Mix Pack / Jane Gintsar | ✅ P | teils – Schwert/Fechten, aber Disco/Pistole | JSON: 10 Anims = 10 `AS_*` im Ordner |
| `Geometry` | Epic Third-Person-Vorlage (UE4), kam mit Dragon Cave | ✅ Epic | nein – Grau-Blockout | gleicher Lauf wie DragonCave (23:18:35) |
| `GoodSky` | Good SKY / Uneasy Game Dev | ✅ P, Pro, UEM | ja – leichter Himmel | JSON; Inventar §9 ✅ |
| `Gothic_Environment` | Free Sample Dark Fantasy Gothic Environment Kitbash / Oleg Ushenok | ✅ P | ja – düstere Gotik; 1 Mesh 1,2 Mio Polys (nur Nanite) | JSON: 1 Mesh, 6 M, 6 MI, 13 T = Ordner exakt |
| `InfinityBladeFireLands` | Infinity Blade: Fire Lands / Epic | ✅ Epic (P, Pro, UEM) | teils – 2014-Look, nur Platzhalter | JSON; MQ §4 |
| `InfinityBladeGrassLands` | Infinity Blade: Grass Lands / Epic | ✅ Epic (P, Pro, UEM) | teils – 2014-Look, nur Platzhalter | JSON; MQ §4 |
| `InfinityBladeIceLands` | Infinity Blade: Ice Lands / Epic | ✅ Epic (P, Pro, UEM) | teils – 2014-Look, nur Platzhalter | JSON; MQ §4 |
| `KiteDemo` | Kite-Demo-Inhalte von Epic (wie „Open World Demo Collection“), hier als Abhängigkeit von „Paragon: Agora and Monolith“ mitgekommen | ✅ Epic | ja – fotoreale Felsen/Bäume; 8K, schwer | ParagonProps verweist 548× darauf; gleicher Lauf 23:13 |
| `LakeTown` | Laketown / Erhan Yilmaz | ✅ Pro | ja – Holz-Pfahlbausiedlung, 4K (Optik prüfen) | JSON: 45 Meshes = 45 im Ordner |
| `Lighting` | Teil von Paragon: Agora and Monolith (Beispielkarte) | ✅ Epic | – (Licht-Hilfsdaten) | `SampleMap` verweist darauf; Lauf 23:13:07 |
| `MAEOakForest` | MAE Oak Forest / Maelstrom Library | ✅ P, Pro, UEM | ja – realistischer Eichenwald | JSON; liegt schon in `Ash/Content/Vendor/` |
| `MSPresets` | Megascans-Materialvorlagen, gehören zu European Beech | ✅ (wie European Beech) | – (Materialbasis) | EuropeanBeech verweist 44× darauf; Lauf 23:44:50 |
| `Mannequin` | Epic UE4-Mannequin (Third-Person-Vorlage), kam mit Dragon Cave | ✅ Epic | nein – Platzhalter-Figur | Lauf 23:18:35 |
| `Medieval_Campfire` | Medieval Campfire / Zombified Asset Studios | ✅ P | ja – realistisches Lagerfeuer, 2K | JSON: 1 Mesh, 1 Material, 4 Texturen = Ordner exakt |
| `Mediterranean_Coast` | Mediterranean Coast / MYTHRA TECH | ✅ P, Pro, UEM | teils – mediterran, höchstens Felsen | JSON; MQ („mediterran“) |
| `ModularGothicFantasyEnvironment` | Modular Gothic/Fantasy Environment / Stormcrow Studios | ✅ P, Pro, UEM | ja – Gotik-Mauern, Trim-Sheets, Schnee | JSON; MQ |
| `Nanite_Env_Bundle_1` | 2 in 1 Nanite Environment Bundle 1 / Dazzling Divine | ✅ Pro | teils – Naturkulisse + Vulkan; 8K, 1 Mio+ Verts | JSON; Unterordner StunningNaturalPlace + VolcanicEnvironment |
| `OldWest` | Old West VOL.3 - Travel Supplies and Goods / Dekogon | ✅ UEFN-Ref, P, Pro, UEM | nein – Wilder Westen, 19. Jh. | JSON; Ordner `VOL3` + `Shared`; MQ §4 |
| `ParagonProps` | Paragon: Agora and Monolith Environment / Epic | ✅ Epic (Fab: P) | teils – MOBA-Kulisse; Felsen evtl. | JSON; Ordner Agora/Monolith/Turrets |
| `Project` | Ultimate Ship Package (Demo-Karte `Ex`, 2 Materialien) | ✅ wie `Ship` | – (Demo) | Ship verweist 79× darauf; Lauf 23:41:56 |
| `QuadrapedCreatures` | Quadruped Fantasy Creatures / PROTOFACTOR | ✅ P, Pro, UEM | ja – Barghest, Greif, Bergdrache | JSON; Inventar §9 ✅ |
| `RIGIPOFreeAnims` | RIGIPO AI Text to Animation - FREE Animations / RIGIPO | ✅ P | teils – Gehen/Tanz/Zombie, kaum Kampf | JSON: Female/Neutral/Zombie/Other = Ordner |
| `ROG_Modular_Armor` | ROG Modular Medieval Accessories and Robes / Atlant Games | ✅ P, Pro, UEM | ja – Roben, Umhänge, 4 LODs; **Spielerkleidung seit 25.10.** (Tuniken, leichte Hose, leichte Stiefel vom UE5-Manny, Plan `superpowers/plans/2026-10-25-kleidung.md`) | JSON; `Armor_Cloth` enthält nur die Demo-Teile (Stiefel, Brust, Helm, Hose) laut Beschreibung |
| `Rocks` | Ultimate Ship Package (Teilordner) | ✅ wie `Ship` | ja – Felsen + Äste | Lauf 23:41; Ship verweist 753× darauf |
| `RuinedCrypt` | [SCANS] Ruined Crypt / Scans Factory | ✅ Pro | ja – Fotoscan-Krypta, Fackeln, Zäune | JSON; MQ |
| `SampleMap` | Paragon: Agora and Monolith (Beispielkarte) | ✅ Epic | – (Demo) | verweist auf ParagonProps, KiteDemo, Lighting |
| `MedievalVillageProps` (06.10.2026) | Medieval Village Props – Furniture, Containers & Clutter / DuplexG | ✅ P | ja – Tische, Truhe, Karren, Krüge, Brunnen, Laternen (Optik mittel, hell) | Fab-Export 06.10. (`fab_library_2026-10-06.csv`, erworben 01.10.); 320 Assets: Clutter, Container, Furniture, Structures, Vehicles |
| `ORPH_Tools_AssetPack` (06.10.2026) | Orphans of the Great War – Props for characters / (Fab) | ✅ P | teils – Fällaxt, Messer, Spaten zeitlos; Taschenlampe, Granate, Brecheisen nicht | Fab-Export 06.10. (erworben 28.09.); 6 Meshes |
| `SpearAnimationsV2` (06.10.2026) | Mega Spear Animation Pack / (Fab) | ✅ P | ja – Speer-Animationen für Paket 7 (Epic-Skelett, umzielen) | Fab-Export 06.10. (erworben 28.09.); 401 Assets |
| `RamsterZ_FreeAnims_Volume1` (06.10.2026) | RamsterZ Free Anims Volume 1 / (Fab) | ✅ P | prüfen – allgemeine Animationen | Fab-Export 06.10. (erworben 28.09.); 71 Assets; 23.10. im Lager nach `Vendor/` und nach Ash (Schwert-Stehen `1HM_Idle` getestet, zurückgenommen; Paket liegt in Ash ungenutzt) |
| `MCO_Mocap_Basics` (06.10.2026) | vermutlich „MCO Mocap Basics“ (MoCap Online) | ❓ **kein passender Titel in der Fab-Bibliothek** (Export 06.10., 695 Einträge; „Free Animation Library“ vom selben Tag ist von voxel vision) | – | Herkunft bei S7even erfragen; bis zur Klärung nicht migrieren |
| `Fab/Quixel_Bow_Wood_01` (06.10.2026, 23:10) | Historic Medieval Weapon Bow Wood 01 / Quixel Megascans | ✅ P | ja – gescannter Langbogen, 4K (B, N, ORM, H) | Fab-Kauf 06.10. 20:59; per Skript aus `G:\AshLager\Import\2026-10-06` importiert (glTF „ue_high“), nur Static Mesh + MI + 4 Texturen |
| `Fab/Quixel_Quiver_Leather_Full_01` (06.10.2026) | Historic Medieval Weapon Quiver Leather Full 01 / Quixel Megascans | ✅ P | ja – Lederköcher mit Pfeilen | wie oben |
| `Fab/Quixel_Quiver_Leather_01` (06.10.2026) | Historic Medieval Weapon Quiver Leather 01 / Quixel Megascans | ✅ P | ja – leerer Lederköcher | wie oben |
| `Fab/Quixel_Quiver_Leather_02` (06.10.2026) | Historic Medieval Weapon Quiver Leather 02 / Quixel Megascans | ✅ P | ja – leerer Lederköcher, zweite Form | wie oben |
| `Fab/Garden_Potting_Bench` (06.10.2026) | Garden Potting Bench (4K PBR) / Raveldo Studio | ✅ P | Kandidat Werkbank-Grundlage; Holz hell, Material dunkler machen | Fab-Kauf 06.10.; FBX mit eingebetteten Texturen per Skript importiert (`Material_002`, 4 Texturen) |
| `Fab/Survival_Kit_-_Bow` (06.10.2026, S7even) | Survival Kit – Bow / (Fab, FBX) | ✅ CC-BY 4.0 – Namensnennung | Platzhalter-Bogen, Zweitwahl | von S7even über das Fab-Fenster importiert; am 06.10. abends noch ungespeichert |
| `ArtisanToolsPack` (06.10.2026, Launcher 5.6 → 5.8) | Artisan Tools Pack / SvitchMark | ✅ Pro | ja – 38 Werkzeuge Holz/Stein/Kupfer/Eisen + Erze, Klumpen, Barren, Ast; 2K, keine LODs | Fab-Kauf 06.10. 20:59; über den Launcher als 5.6 ins Lager geladen (Ordnername nach Download prüfen) |
| `ScavengersLootPack_CompletePack` | Scavengers Loot Pack – Complete Pack / Michał Orzełek, Altkopie aus `F:\UnrealAssets` | ❌ nicht in Bibliothek | nein – Low-Poly, modernes Gerümpel | Inventar §9 ❌; `Details.txt` auf F:; Zeitstempel 2017–2023; enthält Quelldateien und ein UE4-Projekt; entfernt 06.10.; **27.10. wieder im Lager unter `/Game/ScavengersLootPack` (nur Sichtung, Essen-Karte 721–747)**; **27.10. Ja von S7even: Fleisch (`Meshes/Food`: `SM_Meat`, `SM_Meat_02`, dazu die Eigenbauten 748/752) und Getränke (`Meshes/Health`) dürfen nach Ash** – Herkunft: Altkopie von `F:/UnrealAssets/Scavengers Loot Pack - Complete Pack Low-Poly 3D Model`, Ersteller Michał Orzełek, kein Kaufnachweis (CLAUDE.md: Festplatten-Assets erlaubt, Herkunft eingetragen); Rest des Pakets bleibt im Lager; **27.10. abends** im Lager als ganzes Paket nach `/Game/Vendor/ScavengersLootPack` einsortiert, 57 Dateien (Fleisch, Heilung samt Materialien) in Ash `Vendor/ScavengersLootPack` |
| `Screenshots` | Teil von [SCANS] Ruined Crypt | ✅ wie RuinedCrypt | – | verweist auf `/Game/RuinedCrypt`; Lauf 23:09:28 |
| `Ship` | **Ultimate Ship Package / 110+ Assets / PackDev** | ✅ UEFN-Ref, P, Pro, UEM | teils – Mittelalter-Props ja; Schiff, Kanone, Pistole nein | siehe Befund `Ship` unten; 27.10. im Lager nach `/Game/Vendor/Ship` einsortiert, 12 Dateien (`Food/SM_Food_Fish` samt Material) in Ash |
| `SoulCave` | Soul: Cave / Epic | ✅ Epic (P, Pro, UEM) | teils – Mobile-Look, Platzhalter | JSON; MQ |
| `StarterContent` | Epic Starter Content, kam mit Ultimate Ship Package | ✅ Epic | nein – Engine-Beispielinhalte | Ship-Karten verweisen 36× darauf; Lauf 23:41 |
| `Survival_Items_Pack` | „Survival Items Pack“ (Hersteller unbekannt), Altkopie aus `F:\UnrealAssets\Mesh\Survival Items Pack` | ❌ nicht in Bibliothek | nein – modern (Batterie, Radio, Zigaretten) | kein Fab-Titel; Zeitstempel 2020-09-19; Launcher-Format ist kein Besitznachweis (Inventar §9); **entfernt – Stand 06.10. nicht mehr im Lager** |
| `TemplesOfCambodia` | [VP] Temples of Cambodia / Scans Factory (nicht Epic) | ✅ P, Pro, UEM | nein – Khmer-Tempel | JSON; MQ §4 |
| `ThirdPerson` | Epic Third-Person-Vorlage (UE4), kam mit Dragon Cave | ✅ Epic | nein – Vorlage | Lauf 23:18:35 |
| `ThirdPersonBP` | Epic Third-Person-Vorlage (UE4), kam mit Dragon Cave | ✅ Epic | nein – Vorlage | Lauf 23:18:35; verweist auf Mannequin/ThirdPerson/Geometry |
| `UltimateFarming` | Ultimate Farming / CropCraft Studios | ✅ P, Pro, UEM | teils – Zäune, Körbe, Getreide ja; Kakao/Glashaus nein | JSON; MQ |
| `Wood_Beam` | Ultimate Ship Package (Teilordner) | ✅ wie `Ship` | ja – Holzbalken, Zaun, Schmiedewerkzeug | Lauf 23:41; Importpfad `PACKS/33- wooden beams` |
| `__ExternalActors__` | Demo-Level-Akteure von Animated Wooden Crate (mit Resten „AnimatedStorageBox“ desselben Herstellers) | ✅ wie Crate | – (Demo) | Lauf 23:10:07; verweist auf `/Game/AnimatedWoodenCrateV1` |
| `__ExternalObjects__` | Demo-Level-Daten von Animated Wooden Crate | ✅ wie Crate | – (Demo) | Lauf 23:10:07 |

**Lose Dateien im Wurzelordner:** `MI_rope_00.uasset` und `Rocks_Demo_00.umap` gehören zum Ultimate Ship Package (Lauf 23:41:56, das Material verweist auf `/Game/Ship/Ship/…`). `Main.umap` mit `Main_BuiltData.uasset` (268 MB) enthält keine Pack-Assets, nur eine Engine-Standardkarte aus UE 4.24 (Sky Sphere, Vorlagenboden). Sie wurde zeitgleich mit Temples of Cambodia geschrieben (23:05:35) und wird nicht migriert.

**Zählung (53 Ordner ohne den Behälter `Content`):** 48 ✅ (35 mit Fab-Lizenz + 13 Epic) · 1 ❓ · 4 ❌. Nach Produkten: 32 belegte Fab-Titel plus Epic-Vorlageninhalte (Third Person, Starter Content), 1 unklares Produkt, 4 Produkte nicht in der Bibliothek.

### Befund `Ship`: Fab-Pack, nicht die ❌-Altkopie

Der Lager-Ordner `Ship` ist das Fab-Pack **Ultimate Ship Package / 110+ Assets (PackDev)**, das in der Bibliothek liegt. Er ist **nicht** die Altkopie `0_Import/Ship` aus dem Repo „Fantasy“, die in Inventar §9 mit ❌ geführt wird.
1. **Mengen stimmen:** Ship 114 + Barrels 13 + Wood_Beam 15 + Rocks 37 = **179 Static Meshes**, genau die Herstellerangabe „179 meshes total“. Dazu kommen ≈ 560 Texturen (Fab: 564) und zwei Demo-Karten `Ship_Demo_Day`/`Ship_Demo_Night`, die den Demo-Szenen „Day“ und „Night“ der Beschreibung entsprechen.
2. **Ein Launcher-Lauf:** `Ship`, `Barrels`, `Wood_Beam`, `Rocks`, `Project`, `StarterContent` und die zwei losen Dateien wurden am 30.09. zwischen 23:41:56 und 23:42:07 geschrieben. Es gibt keine alten Zeitstempel wie bei den kopierten Altbeständen.
3. **Herkunft der Altkopie geklärt:** Dieselben Importpfade (`Baskic`, `Agnieszka/…/Milos/Filip`, `D:/3D/Medieval_Weapons`, `PACKS/33- wooden beams`) stehen auch im Fab-Pack `Dungeon Environment` (PackDev, ✅). Laut Fab-Beschreibung bündelt PackDev eigene Einzelpacks (Tavern Props, Swords, Torture Devices, Candles …). Der in Inventar §9 „nicht namentlich belegbare Anbieter“ ist also **PackDev**. Die Fantasy-Altkopie (901 Meshes) bleibt trotzdem ❓, weil sie mehr enthält als die zwei gekauften Bündel (179 + 135). Der Lager-Ordner enthält dagegen nur das gekaufte Bündel.
4. **Folge:** Die Lager-Spec §5 Schritt 2 nennt `Ship` als ❌-Beispiel. Das ist zu korrigieren (in diesem Durchgang nicht geändert). Hinweis: `Ship/Torture_Devices` enthält nur Schlüssel und einen Knochenhaufen; die Folterinstrumente selbst liegen in `Dungeon`.

## Für das Banditenlager interessant (nur ✅ und Stil passt)

1. **Fantasy Bundle Environment Kit 3 in 1** (`FantasyBundle`, P/Pro/UEM): Wagen `SM_Wagon01–03` + `SM_WagonWheel01/02`, Fässer `SM_Barrel01–04`, Holzzäune `SM_WoodFence01/02`, Fackeln `SM_Torch01–03`, Fahnen `SM_Flag01/02` + `SM_FlagPole01/02`, Käfige `SM_MetalCage01/02`, Holzdächer `SM_Canopy01–05`, Bretter `SM_WoodPlank01–08`, `SM_Planks`, `SM_WoodBeam3m`. (`SM_FenceWall01–06` sind Steinmauern, keine Palisade.)
2. **Ultimate Ship Package** (`Barrels`, `Ship`, `Wood_Beam`, `Rocks`; P/Pro/UEM): Fässer `SM_Barrel_00–12`, Karren `SM_Medieval_Cart_02/03`, Waffenständer `SM_Medieval_Weapons_Rack_01` mit `…_Backsword/_Falchion/_Langsax/_Sabre/_Claybeg`, Kisten/Truhen `SM_Pirate_Crate_00`, `SM_Pirate_Chest_00/01` (Piraten-Optik prüfen), Eimer `SM_Bucket_00/01/10`, Laternen `SM_Lantern_04/12`, Seile `SM_Rope_*` inkl. Galgenstrick `SM_Rope_Gallow_00`, `SM_Bench`, `SM_Table`, Balken `SM_WoodBeam_00–09`, Zaun `SM_Fence_07`, Äste/Feuerholz `SM_Sticks_Large_00–05`, Felsen `SM_Rocks_*`. Nicht nehmen: `SM_Pirate_Flag_*`, `SM_Cannon_00`, `SM_Pirate_Pistol_*`, Schiffsteile.
3. **Dungeon Environment** (`Dungeon`, nur Personal): Fackel `SM_Torch`, Feuer `BP_Fire`/`SM_Fire`, Kohlegrube `SM_Charcoal_Pit`, Käfig `SM_Torture_Devices_Cage`/`_Cage_Open`, Ketten `SM_Torture_Devices_Chains`, Fesseln `SM_Dungeon_shackles_00/01/03`, Waffenständer `SM_Medieval_Weapons_Rack_01` mit rund 20 Schwertern (`…_Messer`, `…_Zweihander`, `…_Falchion` …), `SM_Spear`, Truhe `SM_Dungeon_chest`, Essen/Krüge (`SM_Beef`, `SM_Bread`, `SM_Mug_Full`, `SM_Jug`), Deko `SM_Skull_00–02`, `SM_Skeleton_Pile_00–05`.
4. **Laketown** (`LakeTown`, Professional): Holztürme `SM_TowerA–C` (Planken/Balken, Kandidat für einen Wachturm), Holzstapel `SM_WoodPileA–C`, `SM_BarrelA/B`, Kisten `SM_BoxA–D`, `SM_BucketA–C`, `SM_Torch`/`BP_Torch`, `SM_Lamp`. Die Optik vorher im Lager ansehen.
5. **Medieval Campfire** (`Medieval_Campfire`, nur Personal): `Campfire` (1 Mesh, 5,4 k Verts, 2K) als Lagerfeuer.
6. **Animated Wooden Crate** (`AnimatedWoodenCrateV1`, nur Personal): `BP_AnimatedWoodenCrate`/`SK_WoodenCrate` als aufklappbare Beutekiste, dazu `SM_WoodenCrateGoldIngots` und `SM_WoodenCrateCloth`.
7. **[SCANS] Ruined Crypt** (`RuinedCrypt`, Professional): Zäune `sm_Fence_01_01`, `sm_Fence_02_01–03`, Fackel `sm_Torch_01_01` + `BP_Torch_01_01_player`, `sm_Lantern_01_01`, Bretter `sm_WoodPlank_*`, Baumstümpfe `sm_TreeStump_*` (Fotoscan).
8. **MAE Oak Forest** (`MAEOakForest`): Baumstämme `SM_Oak_Log_b/c/d`, `SM_Mossy_Log_a`.
9. Ergänzend **Ultimate Farming** (teils): `SM_Fence`, `SM_WoodenCrate`, `SM_GreenHouse_Barrel`, `SM_GreenHouse_Basket`, `SM_Load_of_Wheat` (als Heu- oder Garbenhaufen prüfen). **ROG Robes** liefert Kleidung für die Banditen, keine Props.

Nur als Platzhalter (Infinity Blade, 2014-Look): Pfahlsperren `SM_Log_Spikes_1–5`, Türmchen `SM_Env_Ice_Weetower001/002`, Heu `SM_Exo_Hay`, Karren `SM_Exo_Cart_Intact`, Käfig `SM_Plains_Castle_Cage_01`, Säcke `SM_Env_Ice_Deco2_LargeSack*`.

**Lücken bleiben:** keine Zelte, keine hölzerne Palisade und kein Heu in Slice-Qualität. Der Kauf `[Nanite] Medieval War Camp Kit` aus `mesh-quellen.md` §3 bleibt also sinnvoll. Säcke: `Burlap_Sacks` ist seit 02.10. geklärt (CC-BY 4.0).

## Offene Fälle

| Ordner | Was fehlt | Was es klärt |
|---|---|---|
| `Burlap_Sacks` | **Geklärt 02.10.2026:** Fab-Export enthält *Medieval Burlap Sack Pack* (Animaster Studio), CC-BY 4.0, erworben 29.09. | migrierbar; im Abspann nennen |

**Weitere Hinweise (kein ❓, aber vor der Migration beachten):**
- **Nur „Personal“-Lizenz** (gilt bis 100 k $ Umsatz und gehört in die Release-Checkliste): Dungeon Environment, Medieval Campfire, Animated Wooden Crate, Gothic Kitbash, Bitpart, Caves and Dungeons, Free Anims Mix Pack, RIGIPO, Paragon: Agora and Monolith.
- **❌-Ordner nie migrieren:** `Content/Animal_pack_ultra`, `Content/DG_medieval_VK`, `ScavengersLootPack_CompletePack`, `Survival_Items_Pack`. Ausnahme 27.10. (S7even): Scavengers Fleisch und Getränke, siehe Zeile `ScavengersLootPack_CompletePack`. Alle vier sind Altkopien von F: und kamen nicht über den Launcher.
 **Stand 06.10.: alle vier sind aus dem Lager entfernt.**
- **Korrekturen in anderen Dokumenten (nicht geändert):** In der Lager-Spec §5 Schritt 2 ist `Ship` kein ❌-Beispiel. In Inventar §9 („Herkunft geklärt“) ist der Anbieter der Fantasy-Prop-Packs PackDev; zwei seiner Bündel sind in der Bibliothek.


## Nachtrag 02.10.2026 (Fab-Export, 685 Einträge)

- Die vier ❌-Ordner (`Content/Animal_pack_ultra`, `Content/DG_medieval_VK`, `ScavengersLootPack_CompletePack`, `Survival_Items_Pack`) stehen auch im neuen Export **nicht** in der Bibliothek → bleibt ❌.
 Stand 06.10.: nicht mehr im Lager.
- Alle übrigen Lager-Ordner sind in dieser Liste erfasst (neu seit 01.10.: nur `Vendor/AnimalVarietyPack` aus dem Wolf-Durchlauf und die Verwaltungsordner `Collections`, `Developers`).
- Die **53 Neuzugänge der Bibliothek** vom 29.09.–01.10. (u. a. Medieval Village Props, Dungeon Kit, Megaplants, Free Torch Fire, Sit/Squat/Kneel) liegen **noch nicht im Lager**. Übersicht: `docs/fab-library/neu_2026-10-02.md`. Bei Bedarf über den Launcher ins Lager laden.

## Nachtrag 04.10.2026 (Brushify)

| Ordner im Lager | Produkt (Fab-Titel / Hersteller) | Lizenz | Stil passt zu Ash? | Beleg |
|---|---|---|---|---|
| `Brushify` | Brushify – Fantasy Pack / Joe Garth (gekauft 03.10.2026, 84,54 €) | ✅ laut Kauf; im Fab-Export vom 02.10. noch nicht enthalten → beim nächsten Export bestätigen | ja – Demo-Karte `Brushify/Maps/Fantasy` lädt in 5.8 ohne Fehler, Optik von S7even als gut bewertet (04.10.) | Launcher-Lauf 03.10. 22:05 (alle Unterordner in derselben Minute); `DesignPacks/Medieval` liegt mit im Pack (geteilte Brushify-Dateien), Inhalt noch prüfen |
| `Medieval_Environment/Medieval_Houses_Vol2` | Medieval Houses Modular Vol 2 / GameAssetFactory | ✅ P, Pro, UEM | ja – ärmliche Dorfhäuser, **Wahl fürs Tal** (04.10.) | Fab-Export 02.10.; Demo lädt in 5.8 |
| `Modular_MedievalTown_WI` | Modular Medieval Town with Interior / Wily Pumpkin | ✅ P, Pro, UEM | ja – Innenräume (Taverne, Laden, Heiler) | Fab-Export 02.10.; Demo lädt in 5.8 ohne Fehler (04.10.); `SM_Tree_3` ist seit 02.11. die Esche `BP_AshTree_Ash` |
| `Windmills` | Countryside: Windmills & Barns / GeorgeShachnev | ✅ P, Pro, UEM | ja – Höfe, Scheunen, Mühle, Zäune | Fab-Export 02.10.; Demo lädt in 5.8 ohne Fehler (04.10.) |
| `Watermills` | Watermills / Nature Environment / Leartes Studios | ✅ P, Pro, UEM | ja – Wassermühle am Fluss, Rad dreht sich | Fab-Export 02.10.; SampleScene lädt in 5.8 ohne Fehler (04.10.) |
| `Megaplant_Library` | Megaplants (English Oak, Beech, Hazel, Hornbeam, Elder, Goat Willow, Black Poplar, Aspen, Silver Birch u. a.) / Quixel | ✅ P (nur Personal, Release-Checkliste) | ja – Laubbäume, Wind geht | **braucht Engine-Plugin „Procedural Vegetation Editor“** (experimentell), sonst kein Material |
| `MedievalVillage` | Medieval Village (Rossi) | Besitz laut Kaufempfehlung 03.10., im Fab-Export 02.10. nicht eindeutig gefunden → beim nächsten Export prüfen | ja – für später (P1), nicht im Slice; `BP_Village_00x` = Fernkulisse | Häuser in 5.8 sauber (04.10.); **16.10.:** Ton `A_Creak_01` (+ `_Cue`) als Knarzen des fallenden Baums nach Ash kopiert (`/Game/Ash/Items/Resources/Baum/`, Bäume fällen Task 2) |
| `DarkFantasyPack_01` | sehr wahrscheinlich **Dark Fantasy Equipment Pack** / fantasycreations (Fab-Export 02.10., erworben 01.10.) – Zuordnung über Inhalt (Schwerter, Helm, Schilde), **bitte bestätigen** | ✅ P (wenn bestätigt) | ja – 4K-Schwerter, dunkel | 04.10. nach Ash übernommen (ohne Demo-Karte) |

## Nachtrag 06.10.2026 (Quaternius Universal Animation Library 1 + 2)

| Ordner im Lager | Produkt (Fab-Titel / Hersteller) | Lizenz | Stil passt zu Ash? | Beleg |
|---|---|---|---|---|
| `Vendor/QuaterniusUAL` | Universal Animation Library 1 + 2, Standard / Quaternius (itch.io, kostenlos) | ✅ **CC0 1.0** (gemeinfrei, kein Hinweis nötig) | teils – handanimiert für stilisierte Figuren; einzelne Animationen am MetaHuman ansehen | `License.txt` in `G:\UnrealAssets\Universal Animation Library[Standard]` und `…Library 2[Standard]` |

**Inhalt nach Import (06.10., `Tools/archiv-altes-ash/lager_import_ual.py`, Prüfung `Tools/archiv-altes-ash/lager_check_ual.py` PASSED):**
- 4 × 43 Animationen. UAL1 und UAL2 liegen je mit Root Motion (`_RM`) und ohne vor.
- Dazu die Figur `UAL1_Standard_RM` und die Frauenfigur `Mannequin_F`.
- **Ein** gemeinsames Skelett: `UAL1_RM/UAL1_Standard_RM_Skeleton`. Alles in 30 Bildern/s.

**Für Ash:** Vor der Nutzung auf den MetaHuman retargeten (Animations-Kapitel). Das Flag „Enable Root Motion“ steht an den Sequenzen noch auf aus; bei den `_RM`-Varianten beim Einsatz anschalten.

## Nachtrag 06.10.2026: Cosmos by Leartes – „Studio License“

Gilt für die Cosmos-Pakete aus `docs/reference/cosmos-leartes-inventar.md` (u. a. Hyper v4, Modular Save, Project Optimization Tool).
Quelle: Cosmos-Seite „Legal“ → „Digital Asset Licensing Contract“ (Stand des Vertrags 02.06.2024), gelesen am 06.10.2026. Zusammenfassung in
eigenen Worten, kein Vertragstext:

- **Wer:** Studios oder Einzelentwickler mit bis zu 2 Mio. US-$ Jahresumsatz oder 1 bis 11 Personen. Wächst das Team später darüber, muss
  nicht nachgekauft werden (außer bei falschen Angaben beim Kauf).
- **Erlaubt:** nicht-exklusive, nicht übertragbare Nutzung in kommerziellen und nicht-kommerziellen Projekten; ändern, anpassen und in
  eigene Spiele einbauen.
- **Verboten:** Assets einzeln weitergeben, verkaufen oder unterlizenzieren; das Spiel so ausliefern, dass Dritte die Assets als einzelne
  Dateien herausziehen können; Assets als Trainings- oder Referenzmaterial für KI/ML verwenden; Leartes-Marken ohne Erlaubnis nutzen.
- **Nennung:** nur wenn Leartes es verlangt (dann wie angegeben).
- **Für Ash:** passt (Einzelentwickler, kommerziell erlaubt). Beim Release darauf achten, dass Pakete normal (cooked/pak) ausgeliefert werden,
  nicht als lose Quelldateien. Recht: Türkei, Gerichtsstand Istanbul.

## Sketchfab-Downloads 07.10.2026 (S7even, `Downloads/assets` → Lager `/Game/Sketchfab/<Name>`)

Quelle laut S7even: Sketchfab und CGTrader. 7-Zip und Blender 5.2 am 07.10. per winget installiert (S7even ja). Lizenz aus der .glb-Datei (asset.extras) bzw. über die Sketchfab-Suche nach dem Download-Ordnernamen. CC-BY = kommerziell erlaubt, Namensnennung im Abspann Pflicht. NC/ND = nicht für ein verkauftes Spiel. Import: `Tools/archiv-altes-ash/lager_import_files.py`, Materialien `Tools/archiv-altes-ash/lager_fix_materials.py`, Schau-Karte `Tools/archiv-altes-ash/lager_build_sichtung.py` → `/Game/Sketchfab/L_Sichtung_2026-10-07`.

| Lager-Ordner | Modell / Autor | Lizenz | Im Lager | Anmerkung |
|---|---|---|---|---|
| `arm_guard` | Arm Guard / Multipainkiller Studio | ✅ CC-BY 4.0 | ja | statisch, verziert |
| `arm_piece_armor` | Arm Piece Armor / eissg | ✅ CC-BY 4.0 | ja | statisch |
| `bed_low` | Bed Low / filthycent | ✅ CC-BY 4.0 | ja | kam 79 m groß an |
| `blacksmith_free` | BlackSmith Free / Red_Ilya (Link von S7even bestätigt) | ✅ CC-BY 4.0 | ja | Kleidung statisch; FBX ohne Material → MI_BlackSmith |
| `bow_and_arrows` | Bow and arrows / alixor22 oder Severi (beide CC-BY, Ordnername gleich) | ✅ CC-BY 4.0 | ja | Autor per Bild klären |
| `cool_bow` | Cool Bow / Incg5764 | ✅ CC-BY 4.0 | ja | |
| `flask` | Flask / Normal Map Enjoyer | ✅ CC-BY 4.0 | ja | 15 Teile |
| `gambeson` | Gambeson / Leon.Steiner | ✅ CC-BY 4.0 | ja | statisch, mit Puppe |
| `leather_armor_mh` | 4 Piece Leather Armor – MetaHuman (rigged) / DevonLux | ✅ CC-BY 4.0 | ja | Skelett-Meshes (MetaHuman); **Spieler: Lederwams, Lederhose, Lederstiefel (25.10.)**, Namensnennung DevonLux im Abspann |
| `medieval_clothing_free` | Medieval clothing Free / Red_Ilya | ✅ CC-BY 4.0 | ja | statisch |
| `medieval_water_bag` | Medieval water Bag / Sizu | ✅ CC-BY 4.0 | ja | Wasserschlauch |
| `necromancer_staff` | Dark Necromancer – Corrupted Staff & Skulls / s8819296 | ✅ CC-BY 4.0 | ja | ⚠ KI-erzeugt (Tripo), 1,9 Mio. Flächen |
| `old_bed` | Old Bed / donnichols oder asin10009 (beide CC-BY) | ✅ CC-BY 4.0 | ja | Autor per Bild klären |
| `palisade` | Palisade / adam127 | ✅ CC-BY 4.0 | ja | 636 Dreiecke |
| `primal_hunter` | Primal hunter / minghau | ✅ CC-BY 4.0 | ja | Steinzeit-Bogen, Speere, Pfeile |
| `simple_helmet` | Simple Medieval Helmet / Marcin.Kwiatkowski | ✅ CC-BY 4.0 | ja | |
| `winter_coat` | Winter Coat / KlyuckySnyuKi (Texturnamen passen) | ✅ CC-BY 4.0 | ja | Maßstab der Teile uneinheitlich |
| – | Archers Simple Hood 1+2 / AQUILA miniatures | ❌ CC-BY-NC-SA | nein | nicht kommerziell |
| – | Nile Crocodile Swimming / Monster | ❌ CC-BY-NC-ND | nein | nicht kommerziell |
| – | Medieval Chain Mail Coifs V1.1 / Inkxo | ❌ CC-BY-NC-ND | nein | nicht kommerziell |
| – | Women's #1 costume / alekseimoskvin1 | ❌ CC-BY-NC-ND | nein | nicht kommerziell |
| – | Witcher Jacket / Blue Spirit; the bear school cloak / DEYMAR | ⚠ CC-BY, aber Nachbau von The-Witcher-Designs (CD Projekt) | nein | Marken-/Design-Risiko bei Verkauf; Umhang 2 Mio. Dreiecke |
| `bow_arrow` | Bow& Arrow / Froggreen (Sketchfab) | ✅ CC-BY 4.0 | ja (nachgeholt, 7-Zip) | |
| `hooded_cloak` | Medieval Hooded Cloak (CGTrader; Bezahlversion 9,99 $ gefunden) | ❓ Royalty Free, falls gekauft/gratis geladen – S7even bestätigt | ja | |
| `medieval_clothes` | „Medieval Clothes free 3D model“ (CGTrader) | ❓ vermutlich Royalty Free (Gratismodell; prüfen, dass nicht „Editorial“) – 27.10. per Suche nicht gefunden, Kaufbeleg/Downloadseite bei S7even | ja | **Spielerkleidung seit 27.10.:** Leinenhemd, Leinenhose, Schuhe (`Ash/Characters/Player/Kleidung/SK_AshLinen_*_MH`, in Blender auf den MetaHuman umgesetzt) |
| `wolf` | black red eyes wolf (CGTrader-Gratismodell, simonoobtopro, Item 183540) | ✅ Royalty Free (no AI) – Link von S7even 07.10.; ⚠ Augen-Bild stammt von DeviantArt | ja (Blender → FBX) | Fell-Textur fehlt in der Datei (grau); Ash hat schon einen Wolf |
**Auswahl S7even 07.10.:** behalten (für Ash) Nr. 3 Bett niedrig, 4 Schmied-Kleidung, 5 Bogen + Pfeile, 6 Cool Bow, 7 Feldflasche, 8 Gambeson, 9 Lederrüstung MetaHuman, 10 Mittelalter-Kleidung (Red_Ilya), 11 Wasserschlauch, 12 Nekromant + Stab (KI – Steam-Angabe), 13 Altes Bett, 14 Palisade, 15 Steinzeit-Bogen/Speere/Pfeile, 19 Mittelalter-Kleidung (CGTrader), 20 Bow & Arrow. Nur im Lager: 1 Armschiene, 2 Armteil, 16 Helm, 17 Wintermantel, 18 Kapuzenumhang. Wolf gelöscht (Lager + Schau-Karte).

| – | „Baked Textures“ (Bogen/Pfeil/Feder) | ❓ CGTrader, kein Mesh dabei | nein | nur Bilder |
| – | Historic Medieval Weapon Bow Wood 01 (Quixel) | ✅ gekauft 06.10. | schon in Ash | doppelt |
| – | Sleepingbag.zip | eigenes Modell S7even | schon in Ash | doppelt |

## Nachtrag 11.10.2026 (Animations-Kapitel, Sichtung)

Fab-Pakete, von S7even über den Launcher ins Lager gelegt, dazu Pakete von den Platten F:/I: (S7even 11.10.: „hinzufügen“).
Einsortiert headless als ganze Pakete nach `Vendor/<Paket>` (`Tools/archiv-altes-ash/lager_sort_many.py` → `lager_sort_pack.py`, danach ResavePackages, `scan_broken_mis`).

| Ordner | Titel / Quelle | Lizenz | Zweck |
|---|---|---|---|
| `Vendor/ArcherySystem` | Third Person Archery (Fab, erworben 22.10.2024) | ✅ Standard/Professional | Bogen-System, Bogen-Animationen, Bogen mit Knochen? |
| `Vendor/ActorCore_Sample_Motions` | ActorCore Sample Motions (Fab, 22.10.2024) | ✅ Standard/Professional | Stehen/Gehen/Sitzen, Tanz |
| `Vendor/CharacterEmotes` | FREE Character Emote Pack (Fab, 28.09.2026) | ✅ P | Gesten |
| `Vendor/DeadBodies_Poses_nikoff` | Dead Bodies Sitting & Lying Poses (Fab, 28.09.2026) | ✅ P | Liegen am Boden (7e) |
| `Vendor/DynamicFalling` | Dynamic Falling & Rolling (Fab, 28.09.2026) | ✅ P | Fallen, Abrollen |
| `Vendor/Free_Crawl_Animation` | Free Crawl Animation (Fab, 28.09.2026) | ✅ P | Kriechen |
| `Vendor/OpenWorldLocomotion` | Open World Locomotion System (Platte F:, Stand 11.09.23) | ❓ **laut S7even vorhanden, kein Eintrag in der Fab-Bibliothek – vor Veröffentlichung Kaufnachweis klären** | Bewegung |
| `Vendor/ArcherAnimsetPro` | Archer Animset Pro / Kubold (Platte F:) | ❓ wie oben | Bogen |
| `Vendor/Bow_MocapAnimPack` | Bow MocapAnimPack (Platte F:) | ✅ **laut S7even 13.10. über Patreon bezogen** – Ersteller und Patreon-Bedingungen noch eintragen, Beleg aufheben | Bogen (gewählt 13.10. für den eigenen Bogen-Satz); 18.10. abgeleitete Oberkörper-Kopien `Bewegung/MH/Bogen/Bow_Melee0*_MH_Oben` (Bogen-Schlag im Laufen, `kampf_setup.py einstieg`) |
| `Vendor/OrcaGamesFullAnimBundle` | Orca Games Full Animations Bundle (Platte F:) | ❓ wie oben | gemischt |
| `Vendor/AdventureAnimset` | Adventure Game Animset (Platte I:) | ❓ wie oben | Abenteuer-Aktionen |
| `Vendor/OpenWorldAnimset` | Open World Animset / Kubold (Platte I:) | ❓ wie oben | Klettern, Kriechen, Türen, Bewegung |

**Release-Checkliste:** Nichts aus den ❓-Zeilen darf ohne Kaufnachweis in eine veröffentlichte Fassung von Ash. Nicht übernommen (ohne Nachweis, S7even nicht genannt): übrige Pakete in `F:/I:\UnrealAssets\Animations`, WeTransfer-Datei auf E: (Raubkopie-Hinweis).
Noch nicht im Lager (S7even 11.10.: „das letzte war nicht gut“ bzw. Launcher hat sie nicht ins Projekt gelegt): Sit Squat & Kneel, FREE Dramatic Death, Zombie Animation Pack, MoCap Online Free, Various Attitudes, 10 Variety, MC Sample, Look Through Window, Zipline/Glide-Set, Free Animation Library/Pack/Set.

### Nachtrag 12.10.2026 – Alive_Survive-Blend-Space und Fab-Abgleich

- Ins Lager kopiert (Datei-Ebene, 32 Dateien, Liste `AshLager/Saved/alive_survive_import.txt`): `BS_AS_Unarmed_Loco` aus S7evens
  altem Projekt Alive_Survive (UE 5.2) mit 9 Animationen (`/Game/0_Alpha/Animations/Human`, `/Game/0_Import/OpenWorldLocomotion`),
  Skelett `SK_AS_Player` (UE4-Mannequin-Knochen) und Modell aus `UltimateSurvivalPack/Demo/Character` (USP V5.5/V6 ✅ in Fab).
- S7even 12.10.: „damals alles gekauft oder selbst gemacht“. **Fab-Abgleich** (`docs/fab-library/fab_library_2026-10-06.csv`): Open World
  Locomotion, Open World Animset, Orca Games Bundle, Ultimate Traversal **nicht** in der Fab-Bibliothek dieses Kontos → weiter ❓
  (Kauf auf anderem Konto/Shop nachweisen, sonst nur zum Testen). Die `A_Unarmed_…`-Animationen: Herkunft unbekannt (❓).
- Lizenziert vorhanden, aber noch nicht im Lager: **Advanced Locomotion System V4** (liegt in Alive_Survive) und **Animation Starter Pack**.
- WeTransfer-Ordner `E:\wetransfer_animations-zip_2024-01-09_2209\Drop` (u. a. Ultimate Traversal, Brutal Axe Shield, Essential Sword &
  Shield, FPP Melee): bleibt draußen (Raubkopie-Hinweis); bei Fab-Kauf sauber aus der Bibliothek holen.
- 12.10.: **ALS V4** (`/Game/AdvancedLocomotionV4`, 346 Dateien, aus Alive_Survive, Fab ✅) ins Lager kopiert; `ALS_Mannequin_Skeleton` mit
  `SK_AS_Player` als kompatibel verknüpft (wie die 12 UE4/UE5-Mannequin-Skelette der Bewegungs-Pakete) → alle in
  `/Game/Sichtung/BS_Test_Bewegung` ziehbar. Animation-Starter-Pack-Kopie aus `E:\Projekte Clean Saves\EasySurvivalRPG\7. v4.0 - Jess`
  ist auf das Jess-Skelett umgehängt → nicht genommen; Original über Fab nachholen.
- 12.10.: **Simple Survival Animation Pack** (CG When Free, Fab ✅ von S7even gekauft) über Fab ins Lager: `/Game/SimpleSurvivalAnimationPack`,
  839 Dateien, 681 Animationen in drei Haltungen (BH = bloße Hände, 1H = einhändig, 2H = zweihändig) + Ausrüsten. Eigenes UE5-Skelett
  `Demo/Characters/Mannequins/Meshes/SK_Mannequin` ↔ `SK_AS_Player` kompatibel verknüpft. Test-Blend-Space
  `/Game/Sichtung/BS_Test_Survival` (Kopie von `BS_BH_Jog_Forward`, Richtung −180…180 / Tempo 0…800, plus schräg hinten).

## Vor Release klären (S7even 13.10.: Fab/Festplatte jetzt nutzen, Lizenzen gesammelt vor dem Release)

| Lager-Ordner | Quelle | Stand | Verwendet für |
|---|---|---|---|
| `Vendor/EssentialSwordShieldAnimationPack` | Essential Sword & Shield Animations v1.05.1, Platte `F:/UnrealAssets/Animations/` (gleiches Paket wie im WeTransfer-Archiv mit Raubkopie-Marke) | ❓ kein Kaufnachweis – vor Release kaufen oder ersetzen | Ziehen/Wegstecken Hüfte + Rücken (`SSH_Sword_Unsheathe_Hip` u. a.) |
| `Vendor/SwordAnimsetPro` | Kubold Sword Animset Pro, Platte `F:/UnrealAssets/Animations/SwordAnimsetPro` | ❓ kein Kaufnachweis | Sichtung Ziehen (`Sword1h_Equip/Holster`); 23.10. neue Grundlage fürs Schwert (S7even), Sichtungsseite 55Kj3y1Wr1KPZeAKpE75r2; 24.10. nach Ash (Schwert ziehen/wegstecken `Sword1h_Equip/Holster`) – vor dem Release kaufen |
| `Vendor/SnSAnimsetPro` | Kubold Sword & Shield Animset Pro, Platte `F:/UnrealAssets/Sword _amp; Shield Animset Pro` | ❓ kein Kaufnachweis | Sichtung Ziehen (`Sword_Equip/Holster`) |
| `BCD_Anims` (Lager-Wurzel, nicht `Vendor`) | BCD All Animations Bundle 5.2 / Bacengdu (Fab-Angebot 63,58–83,72 €), aus dem Download-Ordner (Sichtung 23.10.) | ❓ kein Kaufnachweis | Schwert-Kandidat (S7even 23.10.: „die sind gut“), Sichtungsseite PZqfnKCeSuX5K7yUcTSs8k; Katana, Zwillingsschwert, Speer dabei |
| `Vendor/ModernRPG` (nur Sword-Aktionen + UE5-Skelett) | Modern RPG Bundle v6.1, `F:/UnrealAssets/Templates/` | ❓ kein Kaufnachweis | Sichtung Ziehen (`MM_Sword_Equip/Unequip`, auch additiv) |
| `Vendor/SurvivalGameKitV2` (nur `A_Equip_*` + Skelett) | Survival Game Kit V2, `F:/UnrealAssets/Templates/` | ❓ kein Kaufnachweis | Sichtung Ziehen (Axt, Gegenstand) |
| `Vendor/SmartAI` (nur Equip + Skelett) | SGK-Kit SmartAI, `I:/Templates/SGKkit` | ❓ kein Kaufnachweis | Sichtung Ziehen (`A_Equip_01`, Hammer-Montagen) |
| `MovementAnimsetPro` (Lager-Wurzel, nicht `Vendor`) | Kubold Movement Animset Pro, Platte `I:/UnrealAssets/Animations/MovementAnimsetPro` (385 Animationen + 2 Blend Spaces; Skelett fehlte -> Kopie des UE4-Mannequin-Skeletts, kompatibel mit `SK_AS_Player`) | ❓ kein Kaufnachweis (Fab-Prüfung 12.10.: 69,02 €) | Sichtung Grundbewegung „wie Crimson Desert“ (13.10.) |
| `Vendor/FightAnimations` (Lager + Ash, 14.10. verschoben) | Fight Animations Pack (5.0), Platte `F:/UnrealAssets/Animations/Fight Animations Pack (5.0)` (Projektordner FAP50, eigenes Mannequin) | ❓ kein Kaufnachweis | Sichtung Faustkampf (14.10.) |
| `Hyper/Locomotion/Chars/Mannequin_UE5` (nur Meshes, Fists_Light, HeavyHitReact, Unarmed) | Hyper Combat Framework v2 5.1, Platte `F:/UnrealAssets/Templates/Hyper` | ❓ v2-Kopie ohne Lizenzdatei (v4 laut S7even lizenziert) | Sichtung Faustkampf (14.10.) |
| `MocapCMU-InPlace` (12 Box-Clips: 002_05, 013_17/18, 014_01-03, 015_13, 017_10, 056_03-06) | CMU Graphics Lab Motion Capture Database (InPlace-Paket), Platte `F:/UnrealAssets/Animations/MocapCMU_InPlaceV2-417` | ✅ CMU-Daten frei nutzbar (Quellenangabe „mocap.cs.cmu.edu“ erbeten) | Sichtung Faustkampf (14.10.) |
| `Vendor/n00dFootsteps/Audio/Footsteps` (69 Schritt-Töne: Metall, Beton, Erde, Fels, Kies, Glas, Gras, Schlamm, Wasser, Holz) | GitHub n00dtech/n00dFootsteps (Content/Examples/Audio/Footsteps), heruntergeladen 15.10. | ✅ MIT (Copyright 2022 n00dbeaver Studios – Lizenzhinweis in die Credits) | Schritte je Untergrund, v. a. Metall |
| `Vendor/HumanVocalizations` (7 Stimmen, 1034 Laute: Anstrengung, Schmerz, Tod, Atmen …) | Fab-Bibliothek S7even, Lager 15.10. | ✅ Fab-Standardlizenz (laut S7even in der Bibliothek) | Liste A4 Stimme (15.10.) |
| `Vendor/Wary_NPC_Guards_Male` (45 englische Wachen-Rufe) | Fab (steht im Fab-Export 06.10.), Lager 15.10. | ✅ Fab-Standardlizenz | noch unbenutzt (Banditen-Rufe später) |
| `Vendor/Free100Animations` (UE5-Mannequin + 100 Handlungs-Animationen) | ZIP `Downloads/Free100Animations.zip` (S7even 14.10., UE-5.8-Projekt); Quelle: YouTube-Kanal „Smartphone Poly“, eigene Mocap-Aufnahmen, frei verteilt – Download https://drive.google.com/file/d/1GUjf3mOJFUsqgvegQhdpgup9Axh5Ne3W/view | ✅ laut S7even 15.10. sauber (Download-Seite/Bedingungen als Beleg aufheben) | Überlebens-/Alltags-Handlungen, Zauber |
| `ROG_Medieval_Beds` (Lager 23.10., danach `Vendor/ROG_Medieval_Beds`; 25 Bauteile, 3 Material-Instanzen, 4K-Texturen, UE 4.27) | ROG Modular Medieval Beds / Atlant Games (Fab-Seite https://www.fab.com/listings/564fdc17-d707-4e1a-9bcd-bfde88fa0bb5, 10,55 €), ZIP `Downloads/ROG Modular Medieval Beds 4.27.zip` (22.10.) | ❓ nicht im Fab-Export vom 02.10. (nur die Roben desselben Herstellers) – Kaufnachweis von S7even nennen oder vor Release kaufen | altes Bett (`BP_AshBed`), Sichtung [2026-10-23-downloads-sichtung.md](../archiv/vor-umps/analysis/2026-10-23-downloads-sichtung.md) |
| `ModularRogue` (Lager 25.10., 559 Dateien, 1,7 GB; 63 Skelettmodelle: Brust, Hosen, Stiefel, Handschuhe, Armschienen, Umhang mit Kapuze, Haare, Köpfe; weiblich **und** männlich, MetaHuman-Körpertyp groß/normal `tal_nrw`, Skelette `metahuman_base_skel` + UE5-Manny; Schau-Karte `Modular_Rogue_Overview`) | Modular Rogue – Metahuman 5.5, Fab-Kauf S7even 25.10. (ZIP `Downloads/Modular Rogue - Metahuman 5.5.zip`; Hersteller nicht im Paket genannt, Aufbau Base/CharacterParts wie Polyphoria) | ✅ Fab-Standardlizenz (Kauf) | Kleidungs-Kapitel: Kandidaten für Spieler (männliche Teile) und weibliche Figur; noch nicht gesichtet **In Ash seit 28.10.:** Schurken-Set (Wams 267, Hose 277, Stiefel 278, Handschuhe 275 + Armschienen 272, Kapuze 265) als Originale mit Originalmaterial in `Vendor/ModularRogue` (60 Dateien, Abhängigkeits-Hülle). Dazu Assassinen-Kapuze 262, Maske 263, Wams 268, kurze Stiefel 280. |
| `Cultist` (Lager 25.10., 604 Dateien, 1,5 GB; 129 Skelettmodelle: Kutten, Kapuzen/Masken, Skelett-Helme, Hosen, Körperteile; männlich, `tal_nrw`; Schau-Karte `Cultist_Overview`, Animationen) | Cultist 5.4, Fab-Kauf S7even 25.10. (ZIP `Downloads/Cultist 5.4.zip`; Hersteller nicht im Paket genannt, Aufbau wie Polyphoria) | ✅ Fab-Standardlizenz (Kauf) | Gegner/Kult (Nekromant, Verderbnis) und Kapuzen für den Spieler; noch nicht gesichtet |
| `Asian_Armour` (Lager 25.10., 861 Dateien, 2,2 GB; 89 Skelettmodelle: Brustpanzer mit Röcken, Roben, Helme, Waffen-Skelette Speer/Scheide; männlich, `tal_nrw`; Schau-Karte `Asian_Armour_overview`) | Asian Armour 5.3, Fab-Kauf S7even 25.10. (ZIP `Downloads/Asian Armour 5.3.zip`; Hersteller nicht im Paket genannt, Aufbau wie Polyphoria) | ✅ Fab-Standardlizenz (Kauf) | Stil fremd (ostasiatisch); allenfalls Einzelteile; noch nicht gesichtet |
| `ROG_Modular_Armor/Armor_Cloth` (Lager 25.10. **voll**, vorher nur vier Demo-Teile: 2 031 Dateien; Rüstungs- und Stoffteile Brust/Hose/Stiefel/Helm in Fassungen für UE4-Mannequin (`Mannequin_version`), ROG-Skelett, CC, UCCS; für UE5-Manny weiter nur die Demo-Teile; Schau-Karte `ROG_Armor_Overview`) | ROG Modular Medieval Armor and Cloth 5.0 / Atlant Games, Fab-Kauf S7even 25.10. (ZIP `Downloads/ROG Modular Medieval Armor and Cloth 5.0.zip`, 6,6 GB, per 7-Zip in den vorhandenen Ordner eingefügt, nichts überschrieben) | ✅ Fab-Standardlizenz (Kauf) | Kleidungs-/Rüstungs-Kapitel: Teile vom UE4-Mannequin tragen MetaHuman-Knochennamen → Leader Pose möglich; noch nicht gesichtet **Spielerkleidung seit 27.10.:** Wollwams = SK_Chest1_Heavy_T1, Wollhose = SK_Pants_Heavy_T1_Dark, Test-Leinenhaube = SK_Helm0_Medium_T1 (ROG_Male, in Blender auf den MetaHuman umgesetzt; Texturen nach `Ash/Characters/Player/Kleidung/Texturen`) **In Ash seit 28.10.:** Ledermütze = `SK_Helm0_Medium_T2` (`SK_AshLeather_Helm_MH`). |
| `ROG_Modular_Armor/Accessories_Robes` (Fassung 5.3 dazugelegt 25.10.: 661 neue Dateien, vorhandene behalten; Projektkopie unter `G:/AshLager/Import/2026-10-25/ROG_Accessories_53`) | ROG Modular Medieval Accessories and Robes 5.3 / Atlant Games, Fab-Kauf S7even 25.10. (ZIP `Downloads/ROG Modular Medieval Accessories and Robes 5.3.zip`, 4,8 GB) | ✅ Fab-Standardlizenz (Kauf) | gleiche Ware wie schon im Lager, neuere Fassung; Unterschiede nicht geprüft |
| `ArmorPack` (Lager 25.10., 136 Dateien, 1,6 GB; 5 komplette Rüstungen `SK_Armor01–05`, je eigenes Skelett `Armor0N_Skeleton`, Schau-Karte `Overview`) | Armor Pack 2 – Fantasy RPG 4.27 (Hersteller nicht im Paket genannt), Fab-Kauf S7even 25.10. (ZIP `Downloads/Armor Pack 2 - Fantasy RPG 4.27.zip`) | ✅ Fab-Standardlizenz (Kauf) | Ganzkörper-Rüstungen mit eigenem Skelett → eher Gegner/Ständer als Spielerteile; noch nicht gesichtet |
| `Medieval_Armory` (Lager 25.10., 457 Dateien, 1,1 GB; starre Waffen: 22 Schwerter mit Scheiden, 9 Stangenwaffen, 5 Schilde, 3 Streitkolben, 2 Äxte, 11 Grundteile, 80 Requisiten; Karten `Medieval_Armory`, `Overview`) | Medieval Armory 4.27 (Hersteller nicht im Paket genannt), Fab-Kauf S7even 25.10. (ZIP `Downloads/Medieval Armory 4.27.zip`) | ✅ Fab-Standardlizenz (Kauf) | Waffen-Kandidaten (Schwert-Stufen, Schild später), Waffenständer-Requisiten; noch nicht gesichtet |
| `BlacksmithCollection` (Lager 25.10., 98 Dateien, 2,0 GB; 21 starre Requisiten: Amboss, Esse, Lavaesse, Wassereimer, Gerbgestell, Schleifstein, Werkbank, Blasebalg-Korb, Laterne, Kohle, Waage, Badezuber; Schau-Karte `BlackSmith_Collection`) | Blacksmith Props – Blacksmith Forge – Medieval Props 5.0 (Hersteller nicht im Paket genannt), Fab-Kauf S7even 25.10. (ZIP `Downloads/Blacksmith Props - Blacksmith Forge- Medieval Props 5.0.zip`) | ✅ Fab-Standardlizenz (Kauf) | Schmiede-Stationen (Amboss, Esse, Schleifstein, Gerbgestell) als Modell-Kandidaten für die Kupfer-/Eisenstufe; noch nicht gesichtet |
| `HouseForge_01` (Lager 26.10., 723 Dateien, 4,9 GB; modulare Häuser in 4 Materialstufen Primitiv/Holz/Stein/Metall: 177 Bauteil-Modelle, 13 fertige Häuser als Prefabs `P_*House_*`, dazu `Viking_Village_Props` mit 242 Requisiten und Effekten; Schau-Karte `Levels/Showcase`) | House Forge – Modular House Building Kit 5.8 (Hersteller nicht im Paket genannt), ZIP von S7even (`Downloads/Neuer Ordner/House Forge Modular House Building Kit 5.8.zip`, Herkunft nicht geprüft) | ❓ Kaufnachweis nicht geprüft, Nutzung erlaubt (Lizenzen vor Release klären) | Bauteile für Dorf und Spieler-Bauen (Stufen Holz → Stein passen zu den Bauteil-Gegenständen); noch nicht gesichtet; 27.10. im Lager nach `/Game/Vendor/HouseForge_01` einsortiert, 18 Dateien (Viking-Fische, Saatsack-Materialien) in Ash; **28.10. Bauteile Primitiv/Holz/Stein nach Ash** (188 Dateien, `Content/Vendor/HouseForge_01`, Kapitel Bauen) |
| `Polyphoria/Polyphoria/Paladin` (Lager 27.10., Fab-Download in das Lager; 11 Kleidungs-/Rüstungsteile: schwere Brust, Hose, Eisenschuhe, Armschienen, Paladin-Helm, Komplett-Sätze; MetaHuman `tal_nrw`, UE5-Manny/Quinn) | Paladin RPG Set / Polyphoria (Fab-Bibliothek, im Fab-Export vom 02.10.) | ✅ Fab (Professional) | Platte, Kleidungs-Sichtung 27.10. **Seit 28.10. abends in Ash `Vendor/Polyphoria`:** Helm, Brust, Hose, Stiefel, Armschienen (schwere Rüstung). |
| `Primitive_Characters_Pack` (Lager 27.10., Fab-Download; 5 Steinzeit-Figuren, Teile Leder/Wolle/Fell/Knochen/Hosen/Schuhe/Beutel/Hörner, UE4- und UE5-Fassung) | Primitive Characters (Pack) / Bugrimov Maksim (Fab-Bibliothek) | ✅ Fab (Personal/Professional/UEM) | Fell- und Lederkleidung für den Spielstart, Kleidungs-Sichtung 27.10. |
| `ROG_Modular_Assets` (Lager 27.10., Fab-Download; Accessories & Robes neu: Roben, 26 Umhänge, Handschuhe, Armschienen, Schultern in Fassungen ROG/CC/UE5-Manny/Quinn; Armor nur Demo-Teile) | ROG Modular Medieval Accessories and Robes / Atlant Games (Fab-Bibliothek) | ✅ Fab-Standardlizenz | Kleidungs-Sichtung 27.10. (Fassung ROG_Male), für Ash später die Manny-Fassung **In Ash seit 28.10.:** Handschuhe `SK_Gloves_08_Type3_Medium_T2` als Modell (`SK_AshLeather_Gloves_MH`, noch ohne Platz Hände). |
| `SKnight_modular` (Lager 27.10., Fab-Download; Skelettritter 7 Sätze modular: Helme, Brust, Hosen, Schuhe, Handschuhe, Schultern, Mantel; Schilde und Waffen) | Skeleton Knight Modular / buxoided (Fab-Bibliothek) | ✅ Fab (Personal/Professional/UEM) | Gegner (Untote), Kleidungs-Sichtung 27.10. |
| `MRPGT/SkeletalMeshes/Humans/Male_D` + Verweise (Lager 27.10., 706 Pakete, 3,4 GB, nur männliche Kleidung und was sie braucht, kopiert mit `Tools/archiv-altes-ash/lager_platte_holen.py`; Kette, Platte, Bürgerkleidung, Umhänge, Bruche; viele Teile schon als MetaHuman-Fassung `_MH` mit eigenem `metahuman_base_skel`) | Moore's RPG Template / Moore Game Dev – Projekt von der Platte `C:/Users/s7eve/Downloads/Neuer Ordner/Ok/tamplet/Moore's RPG Template v2.15 5.8` (Fab-Bibliothek: ja, im Fab-Export) | ✅ Fab (Personal/Professional/UEM) | Kette/Platte/Bürger, Kleidungs-Sichtung 27.10. **In Ash seit 28.10.:** Lederschuhe = `SKM_Civilian_Shoes_A_MH` (`SK_AshLeather_Shoes_MH`, Farbe entsättigt). **Seit 28.10. abends Originale in Ash `Vendor/MRPGT`:** Kettenset, Bürgerjacke/-hose/-hut, Bürgerschuhe (= Lederschuhe). |
| `CombatGameSample/Demo/Meshes/Armor` + Verweise (Lager 27.10., 136 Pakete, 0,8 GB; 6 Rüstungsteile Helm/Brust/Schultern/Handschuhe/Hose/Stiefel auf UEFN-Mannequin) | Combat Game Sample – Melee System 5.5 – Projekt von der Platte `Downloads/Neuer Ordner/Ok/tamplet/` | ❓ nicht im Fab-Export gefunden – Herkunft klären (laut CLAUDE.md ohne Kaufnachweis nutzbar, Herkunft hier vermerkt) | Kleidungs-Sichtung 27.10. |
| `RPG_InventorySystem/Meshes/Skeletal/Armor` + Verweise (Lager 27.10., 55 Pakete, 0,04 GB; Brustplatten, Beinzeug, Handschuhe, Stiefel, Helm auf UE4-Mannequin) | RPG Inventory and Interaction System 4.26 v1.6 – Projekt von der Platte `F:/UnrealAssets/Templates/` | ❓ nicht im Fab-Export gefunden – Herkunft klären | Kleidungs-Sichtung 27.10. |
| `Vendor/Critters/VOL2_Birds` (Lager 27.10., 59 Dateien, 0,18 GB; 9 Krähen, 3+ Möwen als starre Modelle mit Vertex-Animation (VAT), Material `MM_VAT_01a`, Schau-Karten `Demonstration`, `Overview`; UE 5.3) | Critters Vol. 2 – Crows & Seagulls (Hersteller nicht im Paket genannt, Aufbau wie Dekogon), ZIP `Downloads/Neuer Ordner/Critters VOL.2 - Crows & Seagulls 5.3.zip` (26.10.) | ❓ kein Kaufnachweis – Herkunft von S7even nennen oder vor Release kaufen | Krähen über Grab, Leichen, Ruine (Sichtung 27.10.) |
| `Vendor/MedievalVOL6` (Lager 27.10., 143 Dateien, 0,56 GB; Essen und Geschirr: Käselaibe, Brot, Obstkörbe, Schüsseln, Krüge, Humpen, Teller, Kochstelle, Topf-Gestell, Fässer, Kisten; Karten `Demonstration`, `Overview`; UE 4.27) | Medieval – Vol. 6 – Food and Feast (Hersteller nicht im Paket genannt, Aufbau wie Dekogon), ZIP `Downloads/Neuer Ordner/Medieval - VOL 6 - Food and Feast 4.27/` (26.10.) | ❓ kein Kaufnachweis – Herkunft von S7even nennen oder vor Release kaufen | Wirt, Dorf, Kochen (Sichtung 27.10.) |
| `Vendor/WOODEN_FORT` (Lager 28.10., 671 Dateien, 4,9 GB; Palisaden a–c mit Treppe, Spitzpfähle, Tor, Wachturm, Turmwände, Leiter, Feuerstelle, Feuerkorb, Schlafrolle, Gefangenenkäfig, Flechtzaun, Holzstapel, Karren, Barrikade, Fahnen als Skelettmodelle; UE 4.26) | Medieval Wooden Fort – Military War Camp – Palisade Wall Fence – Bandit camp (Hersteller nicht im Paket genannt), ZIP `Downloads/` (28.10.) | ❓ kein Kaufnachweis – Herkunft nennen oder vor Release kaufen | Banditenlager, Palisade als Bauteil (Sichtung 28.10. Rang 1) |
| `Vendor/YI_BanditCamp` (Lager 28.10., 309 Dateien, 1,2 GB; Vol. 3 Waffenständer + Trainingspuppe und Vol. 4 Holztruhen mit Blueprints in einem Ordner; Demo-Figuren nur teilweise) | Medieval Props Vol. 3 – Weapon Rack und Vol. 4 – Wooden Chests (UE 5.4, Hersteller-Kürzel „YI“), ZIPs `Downloads/` (28.10.) | ❓ kein Kaufnachweis | Trainingsraum, Truhen für Lager und Beute; **29.10. Trainingspuppe `SM_BC_Training_Dummy` samt Materialien (42 Dateien, 101 MB) in Ash `Vendor/YI_BanditCamp`** (S7even: „den Dummy in Ash hinzufügen“), Herkunft wie links |
| `Vendor/MV_MedievalVillage` (Lager 28.10., 523 Dateien, 4,5 GB; Zelte, Sonnensegel, Trockengestell, Kochstelle, Tontöpfe, Säcke, Körbe, Fässer, Amboss, Fahnen, Ulme, Felsen, Häuser-Bauteile; UE 4.27) | Medieval Village Pack, ZIP `Downloads/` (28.10.) | ❓ kein Kaufnachweis | Dorf im Slice, Zelte |
| `Vendor/ROG_Creatures` (Lager 28.10., 89 Dateien, 0,25 GB; Wolf mit 38 Animationen: Angriffe mit Wurzelbewegung, Sprung, Treffer aus vier Richtungen, Tod, Ruhen; UE 4.27) | ROG Creatures Wolf / Atlant Games, ZIP `Downloads/` (28.10.) | ❓ nicht in der Bibliothek (dort nur „ROG Creatures: Stickman“) | Kapitel 10 Gegner-KI |
| `Medieval_Environment/Asset` (Lager 28.10., **nicht nach Vendor sortiert**, weil `/Game/Medieval_Environment` schon das ältere Paket gleichen Namens trägt; 516 Dateien, 5,5 GB; Burg-Karte, 134 Modelle, 55 Töne) | Medieval Castle / Dexsoft Games, ZIP `Downloads/Medieval Castle (Castle, Medieval Village, Town) 5.0.zip` (28.10.; ein schon geöffnetes Projekt, Absturzberichte und Autosaves nicht übernommen) | ✅ Fab-Bibliothek seit 29.01.2026 (Standard Personal) | Tal am Schluss; vor Verwendung besser frisch über den Launcher holen |
| `Vendor/Viking_Village` (Lager 28.10., 696 Dateien, 1,8 GB; Wikinger-Dorf, Gebäude- und Requisiten-Blueprints, Hauptkarte; UE 5.1) | Modular Viking Village – Medieval Town (Fab-Download-Format), ZIP `Downloads/` (28.10.) | ❓ vielleicht „Viking Village“ von Dmitriy2604 aus der Bibliothek, nicht bestätigt | Tal am Schluss |
| `Vendor/Medieval_Street` (Lager 28.10., 364 Dateien, 5,3 GB; Straße: 121 Modelle, 13 Prefabs, Landschaft, 10 Karten) | Medieval Street Pack, RAR `Downloads/Medieval Street Pack.rar` (28.10.) | ❓ kein Kaufnachweis | Stadt, nach dem Slice |
| `Vendor/WallsTowers` (Lager 28.10., 278 Dateien, 0,64 GB; Mauern, Türme, Landschaft; UE 4.27) | Walls and Towers, ZIP `Downloads/` (28.10.) | ❓ kein Kaufnachweis | Stadtmauer, nach dem Slice |
| `Vendor/MedievalPropsS01` (Lager 28.10., 201 Dateien, 0,58 GB; Fässer, Körbe, Kisten, Truhen, Äste 1–4, Feuerholz 1–6, Zelt, Lampen; UE 4.17) | Medieval Storage Props v.01, ZIP `Downloads/` (22.10.) | ❓ kein Kaufnachweis | Äste und Feuerholz prüfen (Qualität ungeprüft) |
| `Vendor/Survival_RPG_Anim_Set` (276 Clips auf UE5 Manny/Quinn + Demo) | Survival RPG Anim Set / MotionCapify (Fab 25979ab0-10d6-492c-a654-74346e4f5b06, 42,48–84,96 €), ZIP `Downloads/Survival RPG Anim Set 5.1.zip` (22.10.) | ❓ nicht im Fab-Export vom 02.10. – Kaufnachweis nennen oder vor Release kaufen | Angeln 5, Lagerfeuer 6, Leiter/Kante/Hängen, Schwert 8, Bogen 21, Pferd 14 (Sichtung 23.10.) |
| `Vendor/BossyEnemy` (37 Clips, UE4-Mannequin mit Waffe) | Bossy Enemy Animation Pack (Hersteller unbekannt, UE 4.27), ZIP `Downloads/Bossy Enemy Animation Pack 4.27.zip` (22.10.) | ❓ kein Kaufnachweis | Boss-Angriffe (Kapitel Gegner-KI), über `RTG_AshAuto_Fight_To_MH` |
| `Vendor/EnemyWarriorAnimPack` (36 Clips, UE4-Mannequin mit Waffe) | Enemy Warrior – Anim Pack (Hersteller unbekannt, UE 4.27), ZIP `Downloads/Enemy Warrior - Anim Pack 4.27.zip` (22.10.) | ❓ kein Kaufnachweis | Banditen-Angriffe (Kapitel Gegner-KI) |
| `Vendor/FishingSystem` (2 Ruten, 2 Fische, See, Demo; Doku-PDF unter `Ash/Saved/`) | Fishing System 5.2 (Hersteller unbekannt, Blueprint, teils repliziert), ZIP `Downloads/Fishing System 5.2.zip` (22.10.) | ❓ kein Kaufnachweis | Kapitel Werkzeuge Teil 2: Angel (nur Lager, nicht in Ash) |
| `Warriors_Pack` (Lager 28.10., 500 Dateien, 1,6 GB; Fantasy-Krieger als Skelettmodelle: Demonic Warrior, Dark Knight 02, Fantasy Witch, Fantasy Hero 02 u. a., 196 Rüstungs-/Kleidungsteile; noch an der Paket-Wurzel, nicht unter `Vendor/`) | Fantasy Warriors (Pack) 5.6, ZIP `Downloads/Fantasy Warriors (Pack) 5.6.zip` vom 27.10. (laut Chat „Kleidung“ Fab; nicht im Fab-Export vom 06.10.) | ❓ Kaufnachweis nicht geprüft, Nutzung erlaubt (Lizenzen vor Release klären) | Sichtungskarte 12 Kleidung (Rüstungsauswahl, Chat „Kleidung“) **In Ash seit 28.10.:** Wollstiefel = `SK_UE5_Fantasy_Hero_Shoes` (umgebunden, `SK_AshWool_Boots_MH`, Texturen in `Kleidung/Texturen`). Material `M_Fantasy_Hero_01` jetzt in Ash `Vendor/Warriors_Pack` (Wollstiefel). |
| `Fantasy_Enemies_Pack` (Lager 28.10., 432 Dateien, 2,8 GB; Gegner-Figuren Befouler, Demon, Troll, Executioner u. a., 122 Rüstungsteile) | Fantasy Enemies (Pack) 5.6, ZIP `Downloads/Fantasy Enemies (Pack) 5.6.zip` vom 27.10. (laut Chat „Kleidung“ Fab; nicht im Fab-Export vom 06.10.) | ❓ Kaufnachweis nicht geprüft, Nutzung erlaubt | Sichtungskarte 12 Kleidung; Gegner später |
| `Medieval_Warzone` (Lager 28.10., nur der Inhaltsordner, 566 Dateien, 2,0 GB; Kriegslager-Umgebung: Zelte, Kisten, Holz- und Steinteile, Waffen) | Medieval Warzone Environment 5.2, ZIP `Downloads/Medieval Warzone Environment 5.2.zip` vom 27.10. (laut Chat „Kleidung“ Fab; nicht im Fab-Export vom 06.10.) | ❓ Kaufnachweis nicht geprüft, Nutzung erlaubt | Sichtungskarten 7 Holz, 8 Stein, Waffen auf der neuen Karte 15 Waffen; Banditenlager-Kandidat; **29.10.: Lagerfeuer `SM_CampFire` und Dreibein `SM_CauldronCookingPot` samt Materialien (32 Dateien, 67 MB) in Ash `Vendor/Medieval_Warzone`** (Kapitel 16, S7even Paar A) |
| `MMW_V1` (Lager 28.10., 160 Dateien, 0,74 GB; Medieval Magic Weapons: Äxte A–D u. a., starre Modelle) | Medieval Weapons – Magic 4.27, ZIP `Downloads/Medieval Weapons - Magic 4.27.zip` vom 27.10. (laut Chat „Kleidung“ Fab; nicht im Fab-Export vom 06.10.) | ❓ Kaufnachweis nicht geprüft, Nutzung erlaubt | neue Sichtungskarte 15 Waffen |
| – | `Downloads/Modular Rogue - Metahuman 5.5 (1).zip` vom 27.10. ist ein Doppel von `Modular Rogue - Metahuman 5.5.zip` (gleiche Größe 1 411 287 810 Byte, Paket `ModularRogue` seit 25.10. im Lager) | – | nicht erneut importiert |

## Nachtrag 17.10.2026 (Holzteile: Holz am Boden, Totholz)

| Ordner in Ash | Titel / Quelle | Lizenz | Zweck |
|---|---|---|---|
| `Vendor/B3D/Models/FirewoodBCP01` + `Vendor/B3D/_Shared_Assets/Material` (4 Scheite, 1 Material-Instanz, 3 Texturen 4K; Grundmaterial `M_B3D_Base`) | „Black Cherry Firewood Pieces 01“ (Hersteller-Ordner B3D), aus dem Lager `/Game/B3D/…` am 17.10. kopiert, im Editor nach `Vendor/` verschoben | Fab-Bibliothek S7even – Lizenz vor Release klären | Holz am Boden: `SM_AshHolz_Weich/Hart/Esche` (Kopien der Scheite 01–03 mit eigener Farbe) |
| `Vendor/BlackCherryBrokenTrunks01/2_Low` (2 Stammstücke LOW, 1 Material, 3 Texturen) | „Black Cherry Broken Trunks 01“, aus dem Lager am 17.10. kopiert, nach `Vendor/` verschoben | Fab-Bibliothek S7even – Lizenz vor Release klären | Totholz `BP_AshDeadwood_CherryTrunk01/02` |

## Nachtrag 17.10.2026 (Bogen-Kapitel Task 12: Köcher)

| Ordner in Ash | Titel / Quelle | Lizenz | Zweck |
|---|---|---|---|
| ~~`Ash/Items/Quiver` (`SM_AshKoecher`, `MI_AshKoecher`, `M_AshKoecher`; im Original `SM_Quiver`)~~ – am 17.10. wieder gelöscht, ersetzt durch den Quixel-Lederköcher 01 (`Fab/Quixel_Quiver_Leather_01`, siehe oben) | Third Person Archery (Fab, erworben 22.10.2024) | ✅ Standard/Professional | – |

## Nachtrag 17.10.2026 (Pflanzen-Rohstoffe, Chat „Ressourcen bearbeiten“)

| Ordner in Ash | Titel / Quelle | Lizenz | Zweck |
|---|---|---|---|
| `Vendor/PN_MeadowFlowers` | PN Meadow Flowers (Fab, von S7even am 17.10. in das Lager geladen) | Fab-Bibliothek; Kaufnachweis vor Release prüfen (S7even: Lizenzen am Schluss klären) | Eisenhut (Blüten `flower_02_01`, `flower_04_01`, violett eingefärbt) |
| `Vendor/Mushrooms` | Mushrooms / DzenGame (Fab, 17.10. ins Lager) | wie oben | Steinpilz, Hallimasch, Fliegenpilz (verkleinerte Kopien in `Ash/Items/Resources`) |
| `Vendor/PN_giantReed` | PN Mediterranean Giant Reed (Fab, 17.10. ins Lager) | wie oben | Schilf D/E |
| `Vendor/Medieval_Environment/Real_Landscape` (nur 10 Dateien: `SM_Plant_05`, `_Var01` mit Material und Texturen) | Medieval Environment / Real Landscape (Fab, liegt seit 04.10. im Lager) | wie oben | Brennnessel |

## Nachtrag 19.10.2026 (Bogen-Sichtung, Lager-Karte `/Game/Sichtung/L_Sichtung_10_Bogen`)

Bericht: `docs/archiv/vor-umps/analysis/2026-10-19-sichtung-boegen-pfeile-halter.md`. Neu ins Lager gekommen, damit alle Bögen, Pfeile und Halter auf einer Karte stehen:

| Ordner im Lager | Produkt (Fab-Titel / Hersteller) | Lizenz | Stil passt zu Ash? | Beleg |
|---|---|---|---|---|
| `GanzSe_Weapons_Pack` | GanzSe FREE Weapons – Fantasy Low Poly Pack / GanzSe | ✅ Fab-Bibliothek (Export 06.10., 704 Einträge) | nein – Low Poly, 128er-Texturen; nur der Vollständigkeit halber auf der Karte | aus dem Launcher-Zwischenspeicher `E:\Downloads\Cache\VaultCache\GanzSeFR…` (Build 5.8) kopiert, 5,5 MB |
| `UltimateSurvivalPack/Demo/Mesh` (+ `Demo/Material/M_Base`, `MI_Base_Normal`, `Demo/Texture/T_ColorPalette`) | Ultimate Multiplayer Survival Pack V6 / Dreamrise Studios (UMSP) | ✅ von S7even gekauft (bestätigt 30.09.2026, `docs/reference/asset-inventory.md`) | teils – sechs Pfeilköcher `SM_ArrowHolster_01–06`, Holzbogen `SM_/SK_WoodenBow`, Pfeile; einfache Palettentextur | 16 Dateien aus `E:\Unreal Projekte Clean\UMSP\Content` kopiert (nur die Modelle mit ihrem einen Material) |
| `Vendor/Sketchfab/bow_arrow` (schon seit 07.10. im Lager, fehlte in der Tabelle oben) | „Bow Arrow“ / Autor unbekannt (Sketchfab-Download 07.10., Ordner `Downloads/assets/bow-arrow`) | ❓ Autor und Lizenz per Bild bei Sketchfab klären, bis dahin nicht nach Ash | sechs Einzelteile (`Object001`, `Line017/018/021`, `Cylinder003`) | Karte 10, Nummern siehe Bericht |

**Auf der Platte gefunden, aber nicht ins Lager kopiert** (kein Kaufnachweis, Regel „Platten-Pakete nur auf S7evens Wunsch“):

| Ort | Inhalt | Lizenz |
|---|---|---|
| `F:\UnrealAssets\Mesh\Weapons\LongBow Pack 5.0` (1,3 GB) | 5 Skelett-Langbögen `SK_Longbow1–5` mit Animationen, 5 Köcher `SM_Quiver1–5` | ❌ nicht in der Fab-Bibliothek |
| `F:\UnrealAssets\Templates\Hyper\Hyper Combat Framework v2` | Bögen `BasicBow`, `Bow_Legend`, Pfeile, Köcher, Armbrust | ❌ v2-Kopie ohne Nachweis; Hyper v4 ist über Cosmos lizenziert, liegt aber nicht auf der Platte |
| `G:\UE_Share\AS_Studios_Survival` (altes eigenes Projekt), `Alive_Survive` | `SM_Weapon_SimpleBow`, `SK_SimpleBow`, `SM_Crossbow`, Pfeile `SM_Arrow_01a–c`, Köcher `SM_ArrowSac_01a`, `SM_Wooden_Quiver`, `0_Import/SM_Quiver` | ❓ Herkunft der Modelle unbekannt (aus Paketen des alten Projekts) |
| `E:\…\EasySurvivalRPG` (V4/V5), `F:\…\Easy Survival RPG` | ESRPG-Bögen, Armbrüste, Pfeile, Bolzen – dieselben Modelle wie heute in Ash | ✅ ESRPG, aber S7even will sie ersetzen |

## Nachtrag 21.10.2026 (Schwert-Kapitel, direkt nach Ash, nicht über das Lager)

Lose FBX-Downloads, kein Unreal-Paket. S7even: beide von Fab, Ablage beim Gegenstand (Plan `docs/superpowers/plans/2026-10-21-schwert.md`, Aufgabe 2).

| Ash-Ordner | Herkunft | Lizenz | Verwendung |
|---|---|---|---|
| `Ash/Items/WoodSword` (`SM_AshWoodSword`, `T_AshWoodSword_D/N/PBR`, `MI_AshWoodSword`) | Fab-Download `wooden-sword.zip` (21.10., `source/SwordCollection.fbx`, Texturen BaseColor/Roughness/Normal_DirectX) – Titel und Autor auf Fab noch nachtragen | ✅ laut S7even Fab (Lizenzart beim nächsten Fab-Export bestätigen) | Holzschwert (neue unterste Schwert-Stufe) |
| `Ash/Items/SteelSword` (`SM_AshSteelSword`, `T_AshSteelSword_D/N/PBR`, `MI_AshSteelSword`) | Fab-Download `sword_08.zip` (21.10., `Sword_08.fbx`, Texturen `T_SWORD_08_4k_D/M/N`) – Titel und Autor auf Fab noch nachtragen | ✅ laut S7even Fab (Lizenzart beim nächsten Fab-Export bestätigen) | Stahlschwert |
| `Vendor/Longsword` (Ash; Lager `/Game/Longsword`) | Dark Knight Longsword \| Game Ready Weapon (Fab, Bibliothek seit 28.09.2026) | ✅ Personal (Release-Checkliste: bis 100 k $) | Endstufen-Schwert „Ahnenklinge“ (Kopie `Ash/Items/LegendSword`) |

## Nachtrag 22.10.2026 (Schwert-Animationen)

| Lager-Ordner | Herkunft | Lizenz | Verwendung |
|---|---|---|---|
| `Sword_Animations` (`/Game/Sword_Animations`, 1253 Dateien, 595 Clips je Skelett: `Sequence1` = UE4-Mannequin, `Sequence2` = UE5-Manny) | Sword Animation Pack / 9CG (Fab, von S7even am 22.10.2026 gekauft) | ✅ Fab-Standardlizenz (Stufe beim Kauf gewählt, im Fab-Konto nachsehen) | Schwert-Kapitel Teil 2: Kombo, schwerer Schlag, Block, Parade, Hinrichtung, Bewegung → `reference/9cg-schwert-animationen.md` |
| `Vendor/EssentialSwordShieldAnimationPack` (seit 23.10. auch in Ash) | Essential Sword & Shield, Platte F: | ❓ kein Kaufnachweis – vor Release kaufen (ab 34,99 $) oder ersetzen | Schwert ziehen/wegstecken an der Hüfte (`A_Ash_Sword_Hip_Draw/Sheathe`) |

## Nachtrag 24.10.2026 (Test-Figur für Schwert-Animationssätze, S7even: alle Pakete mit Schwert-Clips nach Ash)

Nach Ash kopiert (robocopy ohne Karten): `Vendor/SnSAnimsetPro`, `Vendor/QuaterniusUAL`, `Vendor/OpenWorldLocomotion`, `Vendor/FlexibleCombatSystem`
(jetzt ganz, vorher nur `Roll`) und `FreeAnimsMixPack` (in Ash unter `Vendor/FreeAnimsMixPack`). Lizenzstand unverändert wie in den Zeilen oben:
SnS ❓ und Open World Locomotion ❓ ohne Kaufnachweis (vor Release kaufen oder aus dem Spiel nehmen), Quaternius CC0, Flexible Combat und
Free Anims Mix wie eingetragen. Genutzt nur von der Test-Figur (`/Game/Ash/Dev/AnimTest`, Anleitung §51), nicht vom Spiel.

## Nachtrag 25.10.2026 (Combat Master Combat Anims Bundle, S7even: „schieb das ins Lager“)

| Lager-Ordner | Herkunft | Lizenz | Verwendung |
|---|---|---|---|
| `CombatMasterAnimBundle` (`/Game/CombatMasterAnimBundle`, 578 Assets: 502 Animationen, 12 UE4-Mannequins mit eigenen Skeletten, 9 Waffen, 12 Schau-Karten; Engine 5.1) | Download `Downloads/Combat Master Combat Anims Bundle 5.1`, offenbar derselbe Hersteller wie BCD (gleiche Namensmuster) | ❓ kein Kaufnachweis – vor Verwendung im Spiel klären | Sichtung; Unterpakete Handsome Sword (V1, V2), Powerful Sword, Dynamic Sword & Shield (V1–V3), Katana (V1–V3), Twin Sword, Hand-to-Hand. 25.10. headless als ganzes Paket nach `Vendor/CombatMasterAnimBundle` sortiert (Lager; Ash ohne Demo-Karten, 559 Dateien) – im Spiel: Hand-to-Hand = Faustkampf (Chat „Kampfsteuerung Nahkampf“), Powerful Sword = Schwert-Steuerung (geplant); keine Verweise nach außerhalb, alle Modelle/Skelette laden |

## Nachtrag 26.10.2026 (Himmel und Wetter, S7even: „ab jetzt nutzen wir“ Ultra Dynamic Sky)

| Ordner | Herkunft | Lizenz | Verwendung |
|---|---|---|---|
| `UltraDynamicSky` (Ash `/Game/UltraDynamicSky`, 848 Dateien, 543 MB, gebaut für UE 5.5; Pfad wie vom Hersteller vorgesehen, nicht unter `Vendor/`) | Ultra Dynamic Sky v9.7 / Everett Gunther, ZIP `Downloads/Neuer Ordner/Ok/Ultra Dynamic Sky v9.7 5.5.zip`, direkt nach Ash entpackt (nicht über das Lager) | ❓ nicht im Fab-Export vom 02.10. – Kaufnachweis nennen oder vor Release kaufen | Himmel, Wolken, Nebel und Wetter; ersetzt `Vendor/DynamicVolumetricSky` und `BP_AshWeatherManager` |

## Nachtrag 28.10.2026 (Essen-Umzug, Abgleich mit dem Fab-Export vom 06.10.)

Geprüft gegen `docs/fab-library/fab_library_2026-10-06.csv` und `owned-items_2026-09-28.csv`. Alle Essens-Pakete, aus denen Ash Modelle nutzt:

| Ordner in Ash | Titel / Hersteller | Lizenz | Genutzt für |
|---|---|---|---|
| `Vendor/Food_Pack_01` | Food Pack 01 / Patchs (Bibliothek seit 22.10.2024) | ✅ UE-Marketplace-Lizenz | Brot, Beeren, Krüge (Paket 5) |
| `Vendor/UltimateFarming` | Ultimate Farming / CropCraft Studios (Bibliothek seit 22.10.2024) | ✅ Personal, Professional, UEM | Feldpflanzen, Mais, Rübe, Kürbis, Paprika, Kohl, Beete (Pflanzkasten D_02, Erde), Tonkanne als Gießkanne am Boden |
| `Vendor/Dungeon` (`Medieval_Tavern_Props`) | Dungeon Environment / PackDev | ✅ Personal (Release-Checkliste, Zeile `Dungeon` oben) | gekochtes Ei, rohes Ei (Netz aus `SM_Eggs`, Material `MI_Egg_Shell`) |
| `Vendor/Ship` | Ultimate Ship Package / PackDev | ✅ UEFN-Ref, P, Pro, UEM | gebratene Forelle (701) |
| `Vendor/HouseForge_01/Viking_Village_Props` | House Forge 5.8 (ZIP, Hersteller nicht genannt) | ❓ wie Zeile `HouseForge_01` oben | rohe Forelle (556), roher Barsch (558), gebratener Barsch (754: Netz aus `SM_Fish_01c`, Viking-Material und -Texturen, Atlas umgefärbt), Saatsäcke, Maisschrot-Sack |
| `Vendor/MedievalAlchemist` (Lager 480 Dateien, Ash 59: Trankflaschen `BP_Bottle_001–003`, `BP_Vial_001` mit Glas, Flüssigkeit, Korken, Etikett; 28.10.; dazu seit 02.11. 148 Pakete des gedeckten Demo-Tischs für die Alchemiestation, `Tools/archiv-altes-ash/lager_deps_offline.py`) | „Medieval Alchemist“ für UE 4.27, ZIP `Downloads/Medieval Alchemist 4.27.zip` (intern `/Game/OldAlchemist`); im Fab-Export nur das andere Paket „Lowpoly Alchemist's House“ | ❓ | alle Tränke, Essenz und leere Glasflasche (`Ash/Items/Potions`, `Tools/archiv-altes-ash/traenke_bauen.py`); im Paket auch ein Mörser `SM_Mortar_001` (Kandidat Kapitel 16) |
| `Vendor/Ship/Pirate` (Ash 02.11., 14 von 655 Paket-Dateien, 68 MB, davon rund 42 MB Fass-Texturen aus den Vorgaben von `M_Base`) | Ultimate Ship Package / PackDev | ✅ UEFN-Ref, P, Pro, UEM (Zeile `Ship` oben) | Glasflasche `Usable_WaterJar`: `SM_Pirate_Bottle_00` und Korken `SM_Pirate_Cork_00` (Wahl S7even 02.11., eingebaut als `SM_AshWaterJar_002`) |
| `Vendor/ScavengersLootPack` | Scavengers Loot Pack / Michał Orzełek (Platte F:) | ❌ nicht in der Bibliothek, Nutzung erlaubt (S7even 27.10.) | Fleisch, verbranntes und verdorbenes Fleisch |
| `Vendor/MedievalGameEnvironment` (Megascans `OldWoodenTrough`) | Quixel Medieval Game Environment | ✅ laut `docs/reference/mesh-quellen-platte.md` §1 | Futtertröge für Schwein und Huhn (Nachtrag 28.10.) |
| `Vendor/Modular_MedievalTown_WI` | Modular Medieval Town with Interior / Wily Pumpkin | ✅ P, Pro, UEM (Zeile `Modular_MedievalTown_WI` oben) | Dünger-Jutesack, Körner im Futtertrog (Nachtrag 28.10.) |

**Medieval – Vol. 6 – Food and Feast** steht in keinem Fab-Export (letzter Export 06.10., die ZIP kam am 26.10.). Es liegt nur im Lager (`Vendor/MedievalVOL6`), Ash nutzt nichts daraus. Es bleibt ❓: Beim nächsten Fab-Export erneut prüfen.

## Nachtrag 28.10.2026 (Lager ausgemistet, S7even: Urteile auf der Seite https://claude.ai/artifact/3QpAJsa9wotc6eXxNEa9Pa)

Aus dem Lager nach `G:\AshLager\_Papierkorb` verschoben (leert S7even selbst): die drei Quell-Zips `Megascans_IcelandV1–V3_Source.zip`, `Megascans_4k`, die Wurzel-Kopien `Brushify` (nur .blend-Dateien und Umleitungen) und `EuropeanBeech` (volle Kopie, Lager-`DefaultEngine.ini` leitet `/Game/EuropeanBeech/` jetzt auf `Vendor` um), `ParagonProps` (Wurzel und `Vendor`) samt `SampleMap` und `KiteDemo`. Paragon liegt weiter in Ash. Die Sichtungskarten 5, 7 und 8 verlieren dadurch einzelne Paragon- und KiteDemo-Teile.

29.10.2026: `Bitpart-Medieval` (304 Dateien) nach `G:\AshLager\_Papierkorb\Content` verschoben, S7even: „Wegräumen“. Grund: Alle Modelle verweisen auf Materialien des fehlenden Plugins BitpartAI und sind nur graue Platzhalter. Ein neuer Download des Pakets bringt die Materialien nicht mit. Keine Umleitung. Die Sichtungskarten 5, 13, 16, Alle und `Spike/L_Showroom` zeigen an diesen Stellen fehlende Verweise.

## Nachtrag 29.10.2026 (Wasser-Plugins, Chat „Wasser-Plugins“, S7even: „wir benutzen das ab jetzt“)

Zwei Code-Plugins, nicht über das Lager: entpackt nach `G:/Unreal Engine/UE_5.8/Engine/Plugins/Marketplace/` und in `Ash.uproject` eingeschaltet. Nicht im Repo.

| Plugin-Ordner | Quelle | Stand | Verwendet für |
|---|---|---|---|
| `Riverolo81465b9d4659V11` (Riverology v2.3.0, Galidar) | `Downloads/Neuer Ordner/River ology v2.3.0 5.7-5.8/River ology 5.8.zip` | ❓ kein Kaufnachweis, vor Release klären | Flüsse (Bild und Unterwasser) |
| `Oceanoloaa8f47f50db8V11` (Oceanology Legacy v5.9.0, Galidar) | `Downloads/Neuer Ordner/Ocean ology Legacy v5.9.0 5.7-5.8/Ocean ology Legacy 5.8.zip` | ❓ kein Kaufnachweis, vor Release klären | Seen und Meer (Bild, Wellen, Unterwasser) |

## Nachtrag 29.10.2026 (Kapitel 16 Stationen: Köhlermeiler, Bienenkorb, Steinmetzbank, Vorrat)

Neu genutzte Teile. Bis auf zwei Pakete stehen alle schon in dieser Liste; neu sind `FantasyInterior01` = Fantasy Interior Environment / Leartes Studios und `ModularLostRuinKit` = Modular Lost Ruins Kit / KK Design (beide ✅ Fab-Bibliothek, erworben 22.10.2024, Personal/Professional/UE-Marketplace-Lizenz, `docs/fab-library/fab_library_2026-10-02.csv`):

| Paket | Teile | Verwendet für |
|---|---|---|
| `Vendor/MAEOakForest` | Kleinsteine aus `Meshes/Environments/Rocks` | Steinkranz am Köhlermeiler |
| `Vendor/MedievalGameEnvironment` (Megascans) | `OldStump`, `WornWoodenBeamA`, `CoalA`, `CoalB` (Kohlehaufen am Rennofen), `BarrelOnStand` (Pressfass); Effekte `NS_Smoke`, `NS_Fire`, `NS_Embers` | Ständer Bienenkorb; Balkenbank Steinmetzbank; Rauch, Feuer, Glut am Köhlermeiler |
| `Vendor/Brushify` | Materialien `MI_Clay`, `MI_Rope2`, `MI_Wood_Brown`, `MI_Black`, `MI_Stone_02`, `MI_Stone1`, `MI_Leather_02`, `MI_WoodenBucket_Water`; Stamm `S_WoodenLog_01` | Lehm Köhlermeiler; Stroh und Bänder Bienenkorb; Granit und Splitter Steinmetzbank |
| `Vendor/UltimateFarming` | `NS_BeeSwarm`, `SM_Beehive_Frame_Full`, `SM_GreenHouse_Barrel` | Bienenschwarm; Modell Bienenwachs; offenes Fass am Wasserspeicher |
| `Vendor/ArtisanToolsPack` | `IronChisel_Mesh`, `IronChiselHammer_Mesh` | Meißel und Fäustel auf der Steinmetzbank |
| `Vendor/FantasyInterior01`, `Vendor/Modular_MedievalTown_WI`, `Vendor/ModularLostRuinKit`, `Vendor/Dungeon` (Tavern Props), Megascans `JuteJug`, `WoodenBowls`, `WoodenBarrelA` | Zwiebel- und Knoblauchzöpfe, Korb, Sack; Getreidesäcke; Tonkrüge; Käselaib; Krug, Schalen, Fass | Vorratsregal |

## Nachtrag 30.10.2026 (Wasser, Chat „Wasser-Plugins“)

| Ordner | Produkt | Lizenz | Verwendung |
|---|---|---|---|
| `Vendor/EasySwim/WaterVisuals/EpicContent` | Easy Swim Component Legacy / Alid0n (Fab, gekauft 22.10.2024; Ordner mit Epic-Beispieleffekten) | ✅ Standard/Professional | Spritzer `P_BigSplash` (Sprung ins Wasser), `P_SmallSplash` (Schwimmzüge) in `AC_AshWater`; aus dem Lager an denselben Pfad kopiert, S7even 30.10. „Ja mach das alles“ |

**Tier-Pakete (Lager 30.10.2026, Chat „Tier-Packs“, S7even: alle auf die Sichtung; Quelle `Downloads/Neuer Ordner/Animals`, alle ❓ ohne Kaufnachweis, nur Lager):** `Vendor/ForestAnimalsPack` (Forest Animals Pack 5.4), `Vendor/AnimX` (AnimX Forest Animals 5.4), `Vendor/Animalia` (Animalia Gray Wolf jung 4.27), `Vendor/FarmAnimalsPack` (Farm Animals Pack 4.27), `Vendor/SmallAnimalBehaviorSet` (5.3), `Vendor/AnimalBehaviorKit` + `Vendor/AdvancedTaming` (Animal Behavior Kit Pro v1.3; ⚠ Zip enthält einen „UnrealAll“-Link). Von F: `Vendor/AfricanAnimalsPack` (✅ Fab, Protofactor) und `Vendor/RipperDog` (❌ nicht in der Bibliothek).

**Tiere in Ash (30.10.2026, S7even: „bau die Tiere ein“):** nach `Ash/Content/Vendor` kopiert: ForestAnimalsPack, FarmAnimalsPack, ROG_Creatures, RipperDog, Critters (❓), Animal_pack_ultra und RipperDog (nicht in der Bibliothek, vor dem Release klären), AnimX nur Wolves und _Common/Realistic (❓), AnimalVarietyPack/Crow (✅).

**Modular Town (Lager 31.10.2026, S7even: Stall und Zäune sichten):** `Town` (1045 Dateien, 7 GB, UE 5.4; Scheunen `BP_Barn_01–03`, Außenbauten `BP_Barn_Out`, `BP_Barn_Out_02`, Zäune `SM_Fence_01–03`, Heu), ZIP `Downloads/Modular Town (…Rural Village, Farm) 5.4.zip`. ❓ kein Kaufnachweis, nur Lager.

**Truhen (31.10.2026, Kapitel 16, S7even: drei Truhen):** `Vendor/Medieval_Warzone` (Medieval Warzone, siehe oben): `SM_Chest02` unverändert als große Truhe, `SM_Chest01` ohne Metallabschnitte als `/Game/Ash/Items/Chest/SM_AshChest_Medium`, Holzmaterial `MI_WoodProps` auch für die kleine Truhe. Die kleine Truhe `SM_AshChest_Small` ist ein eigenes Blender-Modell (`Tools/blender/make_truhe_klein.py`), Stroh `MI_AshSkep_Stroh` vom Bienenkorb.

**Kleiderpuppe und Symbole (31.10.2026, Kapitel 16):** Körper `MetaHumans/MH_Ash_M` (eigener MetaHuman), Holztextur `Vendor/FantasyInterior01` `T_WoodPlanks_01` (siehe Nachtrag 29.10.), Scheibe Warzone `MI_WoodProps`, Standpose GASP `M_Neutral_Stand_Idle_Loop_MH`. Symbol-Bühnenmodelle aus Megascans `WoodenBowls` und Brushify `S_HoneyJar`, Fläche aus Engine `BasicShapes`.

## Nachtrag 01.11.2026 (Musik, S7even: „Hol die fünf passendsten Fab-Pakete ins Lager“)

Über den Epic Launcher ins Lager geholt, noch nicht einsortiert und nicht in Ash; Einzelheiten in `musik-quellen.md`. `Demons_Realm` = Dark Fantasy Music (MaxStack Music, Personal); `Fantasy_Music_Ambience` = Fantasy Music and Ambience (juanjo_sound, Personal); `Dark_Dungeon_Music_1` = Dark Dungeon Ambient Music (juanjo_sound, Personal); `Shimmering_Expanse` = The Shimmering Expanse (juanjo_sound, Personal); `FantasyOrchestral` = Sound Phenomenon Fantasy Orchestra (Taylor Brook Music, Personal/Professional/UE-Marktplatz); `ARPGMusicPack` = Free Action RPG Music Pack (Chimera Forge Productions, CC-BY, Nennung in den Credits); `EchoFragments` = Echo Fragments (Armazi Sounds, Personal); `Ambient_Music` = Ambient Music Pack (juanjo_sound, Personal); `FreeAtmosGameMusic` = Atmospheric Worlds (MarikaSchanz, Personal); `RPG_Lite_Edition` = RPG Music Pack: Starter Pack I (Owl Theory Music, Personal); `FantasyPackFREE` = Fantasy Music Collection FREE (Wiktoria Zac, CC-BY, Nennung in den Credits). Geräusche, nicht Musik: `FreeGameSoundsVol1` = Free Game Sound Effects Starter Pack (Tiny Bat Products, Personal), `UltimateUIMenusSFX` = Ultimate UI & Menus SFX Pack (Traumatic Pixel, Personal).

## Nachtrag 03.11.2026 (Koop über Steam)

Plugin `Ash/Plugins/AdvancedSessions` = Advanced Sessions von mordentral (GitHub `mordentral/AdvancedSessionsPlugin`, Zweig master, Stand 30e88a9 vom 20.09.2026, Version 5.8), MIT-Lizenz (`LICENSE.txt` im Plugin-Ordner). Nur der Teil AdvancedSessions, ohne AdvancedSteamSessions. S7even 03.11.: „ja klar lad das addon“.

## Nachtrag 05.11.2026 (Projekt H:\ASH, Git s7games/Ash, Stand nach U2 und laufendem U3a)

Nur gelesen, nichts geändert. Grundregel: Nutzen ist erlaubt, auch ohne Kaufnachweis (CLAUDE.md). Mit ❓ markierte Herkunft wird vor dem Release geklärt. Bei Paketen, die schon oben eingetragen sind, verweist die Zeile darauf.

| Ort in H:\ASH | Produkt / Hersteller | Herkunft | Lizenz | Hinweis |
|---|---|---|---|---|
| `Content/Ash/Core`, `Systems`, `Characters`, `Items/Holdable`, `Buildings/Blueprints`, `World`, `UI` (Blueprints, Fenster, Tabellen) | Ultimate Multiplayer Survival Engine 5.8 (UMSE, im Projekt „UMPS“) / Dreamrise Studios | Download-ZIP `Downloads/Neuer Ordner/Ok/tamplet/Ultimate Multiplayer Survival Engine 5.8/` (Inhalt `Dreamrise_UMSE`, 8,2 GB), laut S7even gekauft (04.11.) | ❓ keine Lizenzdatei im Paket, Fab-Standardlizenz vermutet, Kaufnachweis nicht geprüft | Grundlage seit Entscheidung 0011. In U2 umgezogen und umbenannt. Sichtbare Dreamrise-Hinweise sind entfernt, keine Pflicht zur Namensnennung gefunden |
| `Content/Ash/Shared/BaseAssets` (Modelle, Materialien, Texturen, Animationen, Ton, Demo-Umwelt; 7,5 GB, nicht im Git, Sicherung `H:/ASH_Sicherung/Ash/Shared/BaseAssets`) | Teil von UMSE / Dreamrise Studios | wie oben | ❓ wie oben | Drittinhalte innerhalb der UMSE-Demo (zum Beispiel `Demo/Environment` Throne- und Stadtmauer-Teile, Musik `CUE_Soundtrack_*`) sind nicht einzeln geprüft. Vor dem Release ansehen, was davon im Spiel bleibt |
| `Content/Dreamrise_UMSE` (Rest, 26 MB: Vorführ-Karten `L_Demo` und `L_Showcase`, Dialoge, Fahrzeug-Klassen, Aufsätze) | Teil von UMSE | wie oben | ❓ wie oben | wird bis zum Gleichstand abgebaut |
| `Content/Dreamrise_UMSE/Fonts` (ChristopherDone, Eightgon, Gemah) | Schriften aus UMSE | wie oben | ❌ keine Lizenz gefunden | raus in U4 (Urteil l_schrift), dafür die Ash-Schriften Oswald, Source Sans 3 und Cormorant Garamond (OFL) |
| `Content/MetaHumans` (`Common`, `Oskar`; 1,8 GB, nicht im Git, Sicherung `H:/ASH_Sicherung/MetaHumans`) | MetaHuman „Oskar“ mit Grundteilen, mit UMSE ausgeliefert | UMSE-ZIP | ✅ MetaHuman-Lizenz von Epic, nur für Unreal Engine | Der eigene MetaHuman `MH_Ash_M` zieht in U5 um |
| `Plugins/UltimateLoadingScreen` | Ultimate Loading Screen / Dreamrise Studios | UMSE-ZIP | eigene Lizenz (`README.txt`): persönlich, nicht übertragbar. Copyright-Hinweise im Quellcode nicht entfernen, ein sichtbarer Vermerk ist keine Pflicht | Wird ersetzt (S7even 04.11.: „alles ersetzen, was nicht unseren Namen trägt“), U4b |
| `Plugins/UMSEDialogueEditor` | UMSE Dialogue Editor / Dreamrise Studios | UMSE-ZIP | ❓ keine Lizenzdatei. Läuft nur im Editor, wird nicht ausgeliefert | Ersatz oder Neubau in U4/U5 |
| `Plugins/AdvancedSessions` | Advanced Sessions / Joshua Statzer (mordentral), Version 5.8 | UMSE-ZIP | ✅ MIT (`LICENSE.txt` beilegen) | seit 05.11. für Koop über Steam genutzt (Einladung, Sitzung). Die doppelte `.rar` ist in U2 gelöscht |
| `Plugins/AdvancedSteamSessions` | Advanced Steam Sessions / Joshua Statzer (mordentral), Version 5.8 | `AdvancedSessions.rar` im UMSE-ZIP | ✅ MIT wie AdvancedSessions (Lizenztext aus dem AdvancedSessions-Ordner beilegen) | seit 05.11. eingebaut (S7even: „erst mit AdvancedSteamSessions und AdvancedSessions testen“) |
| `Content/Vendor/HouseForge_01` (4,9 GB, nicht im Git, Sicherung `H:/ASH_Sicherung/Vendor`) | House Forge – Modular House Building Kit 5.8 | ZIP `Downloads/Neuer Ordner/House Forge Modular House Building Kit 5.8.zip` | ❓ wie Zeile `HouseForge_01` oben | Timber Wall (U1), Hausteile (U3b) |
| `Content/MetaHumans/MH_Ash_M`, `Content/Ash/Characters/MetaHumans` (Köpfe K1–K4, F1, Grooms; 1,6 GB, nicht im Git, Sicherung `H:/ASH_Sicherung`), Ergänzungen in `Content/MetaHumans/Common` | Ash-MetaHuman aus dem MetaHuman Creator (G:\Game), U5 u2 09.11. | `G:/Game/Ash/Content` (pfadgleich, `Tools/u5_deps_offline.py`) | ✅ MetaHuman-Lizenz von Epic (nur in Unreal nutzbar) | Creator-Quellassets (`MH_Ash_M`, `MH_Ash_F`, `*_K1`–`K4`) bleiben in G:\Game |
| `Content/MetaHumans/Common/Optional/Grooms`, `Common/Body/IdentityTemplate`, `Common/Textures`, `Common/Materials/M_GrayTexture_Body` (40 Pakete, 50 MB) | Inhalte des Engine-Plugins `MetaHumanCharacter` (UE 5.8), gespiegelt, weil H:\ASH das Plugin nicht lädt | `G:/Unreal Engine/UE_5.8/Engine/Plugins/MetaHuman/MetaHumanCharacter/Content` (`Tools/u5_plugin_common.py`, Liste `H:/ASH/Saved/u5_u2/plugin_kopiert.txt`) | ✅ Epic Content License / MetaHuman-Lizenz, nur in Unreal nutzbar | Umleitung `/MetaHumanCharacter/...` → `/Game/MetaHumans/Common/` in `Config/DefaultEngine.ini` |
| `Content/Ash/Characters/Player/Kleidung`, `Figur` (im Git, 0,33 GB) und Fremd-Kleidung der 36 Stücke unter `Content/Vendor/` (nicht im Git, Sicherung): `MRPGT` (85 Pakete), `ModularRogue` (67), `Polyphoria` (47), `Cultist` (14), `ROG_Modular_Armor` (9), `Sketchfab/leather_armor_mh` (7), `CGTrader/medieval_clothes` (5), `Warriors_Pack` (5) | Ash-Kleidung mit Masken und Materialien (Kleidung-Kapitel 27.10.) samt den 23 benutzten Fremd-Meshes mit Materialien und Texturen; 20 Stücke ohne MetaHuman-Modell (U5-Plan, Frage 2) | `G:/Game/Ash/Content` (U5 u2 09.11.) | Lizenzen je Paket siehe Lager-Zeilen oben (ModularRogue, Cultist, ROG, CGTrader ❓, Warriors) | nur die Dateien, die die 36 Stücke brauchen |
| `Content/Vendor/ArtisanToolsPack` | Artisan Tools Pack / SvitchMark | Fab (Kauf 06.10.) | ✅ Pro | Werkzeuge, Erze, Barren (U3a) |
| `Content/Vendor/B3D` | Black Cherry Firewood Pieces 01 / B3D | Fab-Bibliothek | ✅ laut Bibliothek, vor Release bestätigen | Holz am Boden |
| `Content/Vendor/Brushify` | Brushify – Fantasy Pack / Joe Garth | Fab (Kauf 03.10.) | ✅ laut Kauf | |
| `Content/Vendor/Dungeon` | Dungeon Environment / PackDev | Fab | ✅ P | |
| `Content/Vendor/DynamicVolumetricSky` | Dynamic Volumetric Sky / Natural Level | Fab | ✅ P, Pro, UEM | Himmel aus dem alten Ash, bis UMPS-Wetter mit Ultra Dynamic Sky steht |
| `Content/Vendor/Longsword` | Dark Knight Longsword / Fab | Fab-Bibliothek seit 28.09. | ✅ Personal (bis 100 k $ Umsatz) | Ahnenklinge |
| `Content/Vendor/MAEOakForest` | MAE Oak Forest / Maelstrom Library | Fab | ✅ P, Pro, UEM | |
| `Content/Vendor/MedievalAlchemist` | Medieval Alchemist (UE 4.27) | ZIP `Downloads/Medieval Alchemist 4.27.zip` | ❓ nicht in der Fab-Bibliothek gefunden | Tränke, Flaschen, Alchemie-Tisch |
| `Content/Vendor/MedievalGameEnvironment` | Quixel Medieval Game Environment (Megascans) | Festplatte `I:\MedievalGameEnvironment` | ✅ laut `mesh-quellen-platte.md` §1 | Futtertröge |
| `Content/Vendor/Modular_MedievalTown_WI` | Modular Medieval Town with Interior / Wily Pumpkin | Fab | ✅ P, Pro, UEM | Esche `SM_Tree_3` |
| `Content/Vendor/Quixel_Bow_Wood_01` | Historic Medieval Weapon Bow Wood 01 / Quixel Megascans | Fab (Kauf 06.10.) | ✅ P | Langbogen |
| `Content/Vendor/ScavengersLootPack` | Scavengers Loot Pack – Complete Pack / Michał Orzełek | Festplatte, Altkopie `F:/UnrealAssets` | ❌ nicht in der Bibliothek, Nutzung erlaubt (Festplatte), vor Release klären | nur Fleisch und Getränke (Ja S7even 27.10.) |
| `Content/Vendor/Ship` | Ultimate Ship Package / PackDev (Fässer) | Fab | ✅ UEFN-Ref, P, Pro, UEM | |
| `Content/Vendor/Sketchfab` (`bow_arrow`, `cool_bow`, `medieval_water_bag`, `primal_hunter`) | Sketchfab-Modelle (Froggreen, Incg5764, Sizu, minghau) | Sketchfab-Download 07.10. | ✅ CC-BY 4.0, **Namensnennung im Abspann** | Bei `bow_arrow` widersprechen sich die Zeilen oben (CC-BY Froggreen gegenüber „Autor unbekannt ❓“). Vor dem Release klären |
| `Content/Vendor/UltimateFarming` | Ultimate Farming / CropCraft Studios | Fab | ✅ P, Pro, UEM | |
| `Content/Vendor/Weapon_Pack` | Free Fantasy Weapon Sample Pack | Fab | ✅ P, Pro, UEM (laut `asset-inventory.md`) | |
| `Content/Ash/UI/Icons`, `Content/Ash/UI/Menus` (Ladebilder, Siegel, seit 05.11.), `Content/Splash` | eigene Ash-Bilder: Symbole aus den Modellen gerendert, Concept-Art `docs/concept-art` | eigen | ✅ eigen | Die Symbole leiten sich von den Modellen der Zeilen oben ab, für sie gilt deren Lizenz |
| `Content/Ash/UI/Menus/T_AshLoad_Dorf`, `T_AshLoad_Moor`, `T_AshLoad_Winter` (seit 08.11., U4b; Vorlagen `docs/concept-art/ash-ladebild-dorf-v1.png`, `-moor-v1`, `-winter-v1`) | Ladebilder, erzeugt mit ElevenLabs gpt-image-2.5 | eigene Erzeugung | ✅ eigen | Ladebildschirm, `DefaultGame.ini` +Images |
| `Content/Ash/UI/Style` (seit 06.11., U4a: Schriften `F_AshOswald`, `F_AshSourceSans`, `F_AshCormorant` mit `FF_*`, Pinsel `Brushes/T_AshUI_*`, `M_AshBar`, `M_AshRing`) und `Content/Ash/UI/Icons/T_AshIcon_UI_*` | Oswald (Vernon Adams), Source Sans 3 (Adobe), Cormorant Garamond (Christian Thalmann); Pinsel und Symbole eigen | Kopie aus G:/Game/Ash/Content/Ash/UI (dort seit Oktober), Schriften von Google Fonts | ✅ SIL Open Font License 1.1 (Schriften, Lizenztext beilegen); ✅ eigen (Pinsel, Symbole) | Ersatz für die UMSE-Schriften (Zeile oben) |
| `Content/Ash/UI/Style` (seit 08.11., U4b: Titelschrift `F_AshCinzel` mit `FF_AshCinzel_400`, `_500`, `_600`) | Cinzel (Natanael Gama, The Cinzel Project Authors) | google/fonts `ofl/cinzel` (Cinzel[wght].ttf), mit fontTools in feste Schnitte 400/500/600 gewandelt; Quelle und `OFL.txt` in `G:/AshLager/Fonts/Cinzel` | ✅ SIL Open Font License 1.1 (Lizenztext beilegen) | Titelschrift nach HUD-Vorgabe §3b (S7even 08.11.) |
| `Content/Ash/Audio/UI` (seit 09.11., U4b: `SFX_AshUI_Open` ← ESRPG `SFX_Bag_Open`, `_Close` ← ESRPG `SFX_Inventory_Close`, `_Hover` ← ESRPG `SFX_Click_1_001`, `_Buy` ← ESRPG `SFX_Take_Coins_1`, `_Tab` ← ESRPG `SFX_Scroll_4`, `_Click` ← UMPS-Grundpaket `WAV_UI_Click_01`, `_Error` ← UMPS-Grundpaket `WAV_BlockedHit`, gleich wie Ultimate Survival Pack `WAV_BlockedHit`) | Easy Survival RPG (altes Ash, G:/Game/Ash/Content/EasySurvivalRPG/Audio); UMPS `Ash/Shared/BaseAssets/Audio/Sounds/Effects`; Ultimate Survival Pack (Fab) | verlustfrei aus den Assets exportiert, Spitze auf −6 dBFS (Überfahren −12), neu eingelesen | ✅ ESRPG; ✅ UMPS bzw. Fab (wie die Zeilen dazu) | Menü-Klänge, von S7even gewählt (Hörprobe 08.11.) |
| Engine-Plugins (Water, ChaosVehicles, LiveLink, AppleARKitFaceSupport, Python, MCP, AllToolsets) | Epic Games | Engine 5.8 | ✅ Unreal-Engine-Lizenz | ChaosVehicles fällt mit den Fahrzeugen weg |
| `Content/Ash/World/Landscape` (seit 05.11., Landschafts-Automaterial `M_Landscape`/`MI_Landscape`, 8 LayerInfos, 11 Grasarten, Gras-Modelle, 5 Felstexturen; 158 Dateien, 1,2 GB) | Brushify Mega Pack 5.0 / Joe Garth | gekauft, `E:/Assets/Landscape/Brushify Mega Pack 5.0` (Zip vom 02.11.), Ordner ohne Paketnamen umbenannt | ✅ gekauft | mit UE 4.20 gespeichert; ohne DesignPacks, DistanceMeshes, Maps |
| `Content/UltraDynamicSky` (seit 05.11., ohne `Maps/`) | Ultra Dynamic Sky v9.7 / Everett Gunther | Kopie aus G:/Game/Ash/Content/UltraDynamicSky | ❓ wie dort: Kaufnachweis vor Release | Himmel und Wetter der leeren Testkarte |
| Marketplace-Plugins Oceanology Legacy 5.9.0, Riverology 2.3.0 (seit 05.11. in `Ash.uproject`) | Galidar | Engine-Marketplace-Ordner, wie G:\Game | ❓ wie dort: Kaufnachweis vor Release | Meer und Fluss der leeren Testkarte |

**Vor dem Release offen:**
- Kaufnachweis UMSE (Fab-Konto prüfen) und Drittinhalte in der UMSE-Demo
- House Forge, Medieval Alchemist, Scavengers Loot Pack
- `bow_arrow`
- Namensnennungen im Abspann: Paket-Abspann `W_Credits` am 05.11. gelöscht, vor dem Release braucht Ash einen eigenen Abspann (Sketchfab CC-BY, dazu die CC-BY-Pakete im alten Ash, sobald sie umziehen)


## Nachtrag 09.11.2026 (Bewegungs-Sichtung für den MetaHuman, nur Testprojekte, nichts in Ash oder im Lager)

Bericht: `docs/analysis/2026-11-09-bewegung-metahuman-vergleich.md`. Keines dieser Pakete liegt im Lager oder in H:\ASH; die Zeilen halten Herkunft und Nachweis-Stand fest, bevor etwas übernommen wird.

| Paket (Testprojekt) | Produkt / Hersteller | Lizenz | Beleg |
|---|---|---|---|
| Epic Game Animation Sample 5.8 (`G:\UnrealProjects\GameAnimationSample`) | Game Animation Sample / Epic Games (Fab 880e319a-a59e-4ed2-b268-b32dac7fa016) | ✅ kostenlos, Standardlizenz, Kennzeichen „Verwendung mit KI zulässig: Nein“ (nicht als KI-Trainingsmaterial) | Fab-Export 28.09.2026 (`fab_library.json`), im Besitz seit 28.09. |
| GASP_MP 5.7 mit Mutable (`E:\Testprojekte\GASP_MP57_MUTABLE`) | Epics GASP 5.7 plus fremde Mehrspieler-/Mutable-Schicht, Autor unbekannt (keine Hinweise in Widgets oder Menüs) | ❓ Herkunft und Lizenz der Zusatzschicht klären (Fab, Patreon, GitHub?) | nur das Projekt selbst |
| ACF Ultimate 4.5 + FullSample (`G:\ACFTest`) | Ascent Combat Framework Ultimate / Dark Tower Interactive (Fab) | ❓ nicht im Fab-Export vom 28.09.; Kaufnachweis bei S7even | Projekt angelegt 09.11. aus Download |
| Combat Master Combat Anims Bundle (in `G:\ACFTest`) | siehe Nachtrag 25.10. | ❓ wie dort, kein Kaufnachweis | – |
| AGLS v2.0.0 (`Downloads\AGLS v2 5.8`) | Advanced Game Locomotion System v2 / Jakub W. (Patreon) | ❓ Patreon-Bedingungen je Stufe; Nachweis bei S7even | Download-Ordner |
| Action-Adventure Movement System 2.0.17 (`E:\Testprojekte\ActionAdventureMovement`) | Travisty Games (Fab, Doku travistygames.com) | ❓ nicht im Fab-Export vom 28.09.; Kaufnachweis bei S7even | Projekt in `E:\Testprojekte` |
| Claude-Code-Game-Studios (22 Skills, 12 Agenten, 27 Rollen im Lager, Hilfsdateien in `.claude/`, Unreal-5.8-Referenz in `docs/reference/unreal-5.8/`) | Donchitos (GitHub), ZIP vom 04.11. | ✅ MIT, Lizenztext `.claude/docs/LICENSE-game-studios.txt`; geändert: Skills nur per Befehl, bei Agenten `memory` und `skills` entfernt | 11.11., ohne Hooks, Regeln, settings.json |

## Nachtrag 13.11.2026 (Lagerordnung: `J:\Lager\AshLager_Environment`, Quelle `J:\Assets`)

Altes Lager `G:\AshLager` am 13.11. von S7even gelöscht; eigene Teile in `J:\Lager\_Sicherung\AshLager_alt`. Lizenzstand der Pakete wie in den Abschnitten oben, wo sie schon vorkommen; sonst ❓ (Regel „Lizenz am Schluss“, vor Release gegen Fab-Bibliothek prüfen). Zuordnung Quelle → Lager-Ordner: `J:\Lager\einraeumen_environment.log`, Werkzeug `Tools/lager_einraeumen.py`.

| Lager-Ordner `/Game/…` | Quelle in `J:\Assets` | Lizenz |
|---|---|---|
| HouseForge_01 | Umgebungen\Gebäude\House Forge Modular House Building Kit 5.8.zip | ✅ (Kapitel 6) |
| MV_MedievalVillage | Umgebungen\Gebäude\Medieval Village Pack 4.27.zip | ❓ |
| MedievalWatchtowersPlatforms | Umgebungen\Gebäude\Medieval Watchtowers and Platforms - v1 5.0.zip | ❓ |
| Medieval_Env | Umgebungen\Gebäude\Modular Medieval Environment 5.1.zip | ❓ |
| BanditCamp | Umgebungen\Gebäude\Modular Medieval Village (… Bandit village, Town) 5.3.zip | ❓ |
| MedievalFantasyVillage | Umgebungen\Gebäude\Modular Medieval Village (… Town, Villa) 5.4.zip | ❓ |
| Town | Umgebungen\Gebäude\Modular Town (…) 5.4.zip | ❓ |
| Viking_Village | Umgebungen\Gebäude\Modular Viking Village (…) 5.1.zip | ❓ |
| DG_medieval_VK | Umgebungen\Gebäude\Modular medieval asset pack | ❌ (siehe Tabelle oben) |
| Village_houses_modular_pack | Umgebungen\Gebäude\Village Houses Modular Pack (Update 1) | ❌ Link „Game-asset.info“ im Ordner |
| City_Buildings | Umgebungen\Gebäude\City buildings 4.26.rar | ❓ |
| Lordenfel | Umgebungen\Szenen\Lordenfel Castles Dungeons RPG pack 4.26.zip | ❓ |
| OldAlchemist | Umgebungen\Szenen\Medieval Alchemist 4.27 | ❓ |
| Medieval_Warzone | Umgebungen\Szenen\Medieval Warzone Environment 5.2.zip | ❓ |
| Foliage_Sets | Umgebungen\Vegetation\Foliage VOL.7 - Ash Trees 5.1.zip | ❓ |
| MWCommon, MWMeadowForest | Umgebungen\Vegetation\MW Meadow Forest Trees Biome 5.2.zip | ❓ |
| Nettle1, NaniteReedVol1, Nanite_Trees | Umgebungen\Vegetation\NANITE NETTLE / NANITE REED 5.3, Nanite Trees 5.4 | ❓ |
| BlacksmithCollection | Requisiten\Handwerk\Blacksmith Props … 5.0.zip | ❓ |
| YI_BanditCamp, MedievalPropsS01 | Requisiten\Lagerung\Medieval Props Vol. 2 - Tents 5.4, Medieval Storage Props v.01 4.17 | ❓ |
| ROG_Medieval_Beds | Requisiten\Möbel\ROG Modular Medieval Beds 4.27.zip | ❓ |
| MedievalVOL6 | Requisiten\Nahrung\Medieval - VOL 6 - Food and Feast 4.27 | ❓ |
| Military_Weapon_Pack, First_Aid_Health_Kit | Requisiten\Sonstiges\PickUp | ❓ |
| ScavengersLootPack | Requisiten\Sonstiges\Scavengers Loot Pack … | ❌ (siehe Tabelle oben) |
| Torches | Requisiten\Sonstiges\Ultimate Torches package 4.27.zip | ❓ |
| Bags_Backpack_Survival_Kit | Requisiten\Überleben\Bags Backpack & Survival Kit 4.27 | ❓ |
| CraftingStations | Requisiten\Überleben\Survival Crafting Stations 4.27.zip | ❓ |
| SurvivalGear | Requisiten\Überleben\Survival Gear | ❓ |
| Survival_Items_Pack | Requisiten\Überleben\Survival Items Pack | ❌ (siehe Tabelle oben) |
| SenseiTerrain, Examples | Landschaft\Gelände\…_SenseiTerrainEA.zip | ❓ |
| Brushify | Landschaft\Gelände\Brushify Mega Pack 5.0 | ✅ (Nachtrag 04.10.) |
| EasyFog, EasyRain, EasySnow, InfinityWeather | Landschaft\Wetter\… | ❓ |
| UltraDynamicSky | Landschaft\Wetter\Ultra Dynamic Sky v9.7 5.5.zip | siehe Nachtrag 26.10. |
| Plugins: VoxelPro, DynamicRealWater, Riverology_Plugin, Oceanology_Plugin, ForestTools | Landschaft\Gelände, Wasser, Werkzeuge (je Fassung 5.8) | Wasser siehe Nachtrag 29.10.; Rest ❓ |
| Einzelteile/<Name> (BlackSmith, OldBed, BedLow, Sleepingbag, WaterBag, Flask, FirstAidMedKit, Palisade) | Requisiten\…, Umgebungen\Gebäude\palisade.glb (FBX/GLB) | ❓ (Sketchfab o. ä., Namensnennung prüfen) |

### Anims-Lager `J:\Lager\AshLager_Anims` (13.11.)

Kopiert mit `Tools/lager_einraeumen.py`, FBX/GLB-Pakete importiert mit `Tools/lager_import_anim_dateien.py`.

| Lager-Ordner `/Game/…` | Quelle in `J:\Assets\Animationen` | Lizenz |
|---|---|---|
| BCD_Anims | Allgemein\BCD All Animations Bundle 5.2 | ❓ |
| Characters, ThirdPerson, Input, LevelPrototyping | Allgemein\Free100Animations.zip | ❓ |
| QuaterniusUAL (UAL1, UAL2, Mannequin_F) | Allgemein\Universal Animation Library [2][Standard].zip | ✅ CC0 (Quaternius) |
| GASP_Animations (1879, auf SK_Mannequin) | Allgemein\animations.zip | ❓ (Epic Game Animation Sample, nur UE) |
| Zombie_Pack, BossyEnemy, Demon_Anims, EnemyWarriorAnimPack, RPGCharacterAnims, Survival_RPG_Anim_Set | Figuren\… | ❓; RPGCharacterAnims enthält 22 unlesbare Dateien mit „bilibili“/„nanami“ im Namen (Weitergabe-Kennung, Herkunft prüfen) |
| UTA, Motifect_Locomotion | Fortbewegung\Ultimate Traversal Anims, motifect_locomotion_complete | ❓ |
| CarInteractAnimations_VOL1 | Interaktion\Car Interact Animations VOL. 1 | ❓ |
| Bow_MocapAnimPack, Brutal_axe_shield_Set, CombatMasterAnimBundle, EssentialSwordShieldAnimationPack, FPPMeleeAnimset, Motifect_Magic | Kampf\… | ❓ |
| ResourceGatheringAnimationPack | Sammeln\Resource Gathering Animation Pack.7z | ❓ |
