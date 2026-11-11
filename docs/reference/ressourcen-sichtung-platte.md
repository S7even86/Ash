# Ressourcen-Sichtung: Holz und Stein/Erz (Lager + Platten E:, F:, G:, I:)

Stand 16.10.2026 · nur gelesen, nichts verschoben · Grundlage für zwei Sichtungskarten im Lager (`G:\AshLager\AshLager`).
Methode: Dateinamen-Scan (`.uasset`, `.fbx`, `.uproject`, Archive), keine Volltextsuche. Gezählt sind **Mesh-Namen** (ohne Texturen, Materialien, Foliage-Typen `SMF_/FT_/PFS_`, ohne `_LOD1+`-Kopien); Zahlen sind daher Richtwerte. Lizenz aus `lager-lizenzen.md`, `asset-inventory.md` §7/§9, `mesh-quellen-platte.md`, `hyper-pakete.md`. „UE“ bei Projekten = `EngineAssociation` der `.uproject` (zeigt die zuletzt geöffnete Engine, nicht das Ursprungsformat). Lager selbst = UE 5.8.

Legende Lizenz: ✅ belegt · ❓ ohne Kaufnachweis · ❌ nicht verwenden (Raubkopie-Hinweis bzw. Hyper = nur ansehen) · P = nur Personal.

## A. Holz (Bäume, Stämme, Stümpfe, Äste, Holzstapel, Totholz)

| Pack | Pfad | Herkunft | Bäume | Stämme / Totholz | Stümpfe | Äste / Holzstapel | Leistung (aus Namen/Ordnern) | Größe | Im Lager | Lizenz | UE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **MAE Oak Forest** | Lager `MAEOakForest` (auch Ash `Vendor/`) | Fab, Maelstrom | 6 Eichen `SM_Oak_Tree_a–f`, Downy Oak, 2 Sapling, 3 Seedling | 5 `SM_Oak_Log_b/c/d/d_2`, `SM_Mossy_Log_a` | – | `SM_Oak_Stick_a` | 14 Impostor-Dateien, Wind-BP, Foliage-Spawner | 4,6 GB | ja | ✅ P/Pro/UEM | 5.7-Pack |
| **Megaplants** (9 Baumarten) | Lager `Megaplant_Library` (+ je Art im Vault-Cache `E:\Downloads\Cache\VaultCache\Megaplan*`) | Fab, Quixel | Silberbirke, Stieleiche, Buche, Hainbuche, Schwarzpappel, Zitterpappel, Salweide, Hasel, Holunder – je 4 Formen `SK_*_A–D` | Birke Totholz-Teile `Silver_Birch_Dead_*` (16) | – | Äste nur als Bauteile (`Instances/`, ~300) | Skelett-Meshes (PVE, Wind über Knochen), braucht Plugin „Procedural Vegetation Editor“ (experimentell); Birke 1,1 GB, Hainbuche/Pappel je ~0,6 GB | 4,1 GB | ja | ✅ P (Release-Liste) | 5.7+ |
| **European Beech** | Lager `Vendor/EuropeanBeech` (auch Ash) | Fab, Megascans | 8 Forest, 1 Field, 4 Sapling, 4 Seedling (17 SM, je `_PP` Pivot-Painter-Fassung) | – | – | – | 46 Impostor-Dateien, 8K-Texturen, sehr schwer | 7,0 GB | ja | ✅ P/Pro/UEM | 5.1-Pack |
| **Brushify Fantasy** | Lager `Vendor/Brushify` (+ zweite Kopie `Brushify` 9,9 GB, Neu-Download 06.10.; Ash `Vendor/Brushify`) | Fab, Joe Garth | `S_Pine_01–03`, `S_Spruce_01–03`, `S_Tree_01` | `S_WoodenLog_01–03`, `S_WoodLogsStacked`, `S_VillageWoodRubble_01–04` | `S_WoodenStump_01` | `S_Branches`; Stapel `S_WoodLogsPile_01/02`, `BP_WoodenLogs_01/02` | statisch; Nanite per `Tools/archiv-altes-ash/enable_nanite_brushify.py` | 8,1 GB | ja | ✅ (Kauf 03.10.) | 5.8 |
| **Kite Demo** | Lager `KiteDemo` | Epic | `ScotsPine_01`, `ScotsPineTall_01`, `HillTree_Tall` | – | `Tree_Stump_01` | – | 28 Billboard-Dateien, 8K | 3,8 GB | ja | ✅ Epic | UE4 |
| **[SCANS] Ruined Crypt** | Lager `RuinedCrypt` | Fab, Scans Factory | `sm_Tree_01–03`, `sm_TreeSmall_01` (3) | `sm_FallenTree_01` (+`_low`), `sm_BrokenTree_01` | `sm_TreeStump_01–03` (4) | – | Fotoscan, `_low`-Varianten | 6,3 GB | ja | ✅ Pro | – |
| [VP] Temples of Cambodia | Lager `TemplesOfCambodia` | Fab, Scans Factory | `sm_Tree_01/02`, `TreeSmall` | `sm_FallenTree_01/02`, `sm_TreeDead_01` ×3 | `sm_TreeStump_01–03` | – | Fotoscan; tropisch → Stil prüfen | 7,9 GB | ja | ✅ | – |
| Medieval Village | Lager `MedievalVillage` (auch `G:\UnrealProjects\Fresh\MedievalVillage`) | Fab? | `SM_Pine_01/02` (+`_Far`/`_FarLow`), `SM_Shrub_Pine` ×4 | `SM_FallenBounty_01–05`, `SM_Wood_Debris` ×5 | – | – | eigene Fern-/Low-Stufen | 3,6 GB | ja | Besitz prüfen | 5.7/5.8 |
| Medieval Houses Vol 2 – `Real_Landscape` | Lager `Vendor/Medieval_Environment` | Fab, GameAssetFactory | `SM_White_Oak_01/02`, Sapling 01/02, Seed | – | – | `SM_Dead_Branch_01–09` | 7 Billboard-Dateien | 2,7 GB (Pack) | ja (Ash ohne Real_Landscape) | ✅ (im Fab-Pack) | 5.8 |
| Infinity Blade Ice/Grass/Fire | Lager `InfinityBlade*` | Epic | Ice: Pine ×5, Snowy_Dead_Tree/Tree_Dead ×5; Grass: Plains_Tree01, Cherry | Ice: `SM_EnvAssets_Log`, `Log_Spikes_1–5` | Ice ×5, Fire ×5, Grass ×1 | Plains_Tree_Branch ×2 | 2014-Look, nur Platzhalter | 0,6–1,9 GB | ja | ✅ Epic | UE4 |
| Dragon Cave | Lager `DragonCave` | Fab, Denys Rutkovskyi | – | `SM_DeadTree01–05` (Totholz) | – | `SM_TreeBranch09/10` | 4K, LODs (laut Fab) | 5,1 GB | ja | ✅ Pro | – |
| Ultimate Ship Package – `Rocks` | Lager `Rocks` | Fab, PackDev | – | – | – | `SM_Sticks_Large_00–05` (Feuerholz) | – | 1,7 GB (mit Felsen) | ja | ✅ | – |
| Laketown | Lager `Vendor/LakeTown` (auch Ash) | Fab, Erhan Yilmaz | – | – | – | Stapel `SM_WoodPileA–C` | 4K | 1,5 GB | ja | ✅ Pro | – |
| Nanite Env Bundle 1 | Lager `Nanite_Env_Bundle_1` | Fab, Dazzling Divine | `S_Pine_Type_1_Medium_1` (+`_Distant`) | – | – | – | Nanite, 8K | 12,4 GB | ja | ✅ Pro | – |
| Mediterranean Coast | Lager `Mediterranean_Coast` | Fab, MYTHRA | `SMF_Pine_00/01`, PineParts | `SM_WoodDebris` ×4 | – | – | 3 Billboards; mediterran | 4,1 GB | ja | ✅ | – |
| Kleinkram im Lager | `Modular_MedievalTown_WI` (`SM_Tree_1–3`), `UltimateFarming` (Hasel A/B mit Blüte/Ernte), `ArtisanToolsPack` (`WoodenBranch` = Gegenstand), `SoulCave` (Mobile-Bäume) | Fab/Epic | 3 / 2 / – / 4 | – | – | 1 Ast | – | – | ja | ✅ | – |
| **ProceduralBiomes** | `E:\Projekte Clean Saves\EasySurvivalRPG\RPG_Survival\Content\ProceduralBiomes` (Kopie `I:\Import5_2\Content\ProceduralBiomes`) | Fab | 14: Birke ×2, Nadel ×5, Eiche, Kiefer ×2 + PineGround, Pappel ×2, Palme | – | – | `SM_Branches001–004` | 2 Billboards, teils Nanite (Inventar) | 5,3 GB | **nein** | ✅ | 5.2 |
| **MGE Megascans** (Natur) | `I:\MedievalGameEnvironment\Content\Megascans` (auch Ash `Vendor/MedievalGameEnvironment`) | Fab, Quixel-Sample | `BrokenPineAssembly` | `FallenFirTree`, `FallenPineTree`, `FallenPineAssembly`, `FallenTreeAssembly`, `MossyLog`, `TreeLog` | 8: `BrokenPineStump`, `BrokenTreeStump`, `FirTreeStump`, `LichenStump`, `OldStump`, `TreeStumpA/B`, `WoodStump` | `WoodBranchA–C`, `DeadBranches`, `Branch` | Nanite, 20–80 MB je Asset | 8,3 GB (Megascans-Ordner) | **nein** (in Ash) | ✅ | 5.8 |
| **PN interactive Spruce Forest** | `I:\MedievalGameEnvironment\Content\ThirdParty\PN_interactiveSpruceForest` (auch Ash) | Fab, Project Nature | Fichte full 01–03, half 01–04, small 01–07 (14) | Stamm je Baum getrennt (`*_trunk`, 15) | – | Äste je Baum getrennt (`*_branch`, 13) | 32 Impostor-Dateien, low-Varianten, Pivot Painter (`_PIV/_VEC`) | 0,7 GB | **nein** (in Ash) | ✅ | 5.8 |
| LakeSideCabin | `F:\UnrealAssets\Landscape\Envoirment\LakeSideCabin414` | Marketplace (UE 4.14, Vault-Format) | Roterle, Rotzeder, Fichte je Tall/Short/Rand (9) | `Log_A` | – | – | je Baum Billboard (SpeedTree-Stil) | 0,8 GB | nein | ❓ | 4.14 |
| Hyper Choppable Trees v2 | `F:\UnrealAssets\Templates\Hyper\Hyper Choppable Trees V2 5.1` (+ `.rar` 3,1 GB) | Hyper (Cosmos) | Kite-Bäume HillTree/ScotsPine/Birch als GeometryCollection | Stamm-Teile `*_trunk`, `*_log` (5) | `SM_Tree_Stump`, `_Top`, `_Trunk` | – | Bruchstücke (Chaos) | 3,1 GB | nein | ❌ nur ansehen | 5.8 (zuletzt) |
| Leaf Tree Forest Biome | `F:\UnrealAssets\Landscape\Envoirment\Leaf Tree Forest Biome\…5.3\Content\ProceduralForest2` + `…\WinterForest` (4.27) | game-asset.info-Kopie | `SM_Tree_L/M/S`; Winter: Birch big/medium/small | `SM_Log_L` | – | Branch, Twigs, Scatter | 22 Billboards, 8 Impostor, FBX-Quellen dabei | 4,8 + 1,7 GB | nein | ❌ | 5.3 / 4.27 |
| AS_Studios / Alive_Survive | `G:\UE_Share\AS_Studios_Survival\…\Content\0_Import\Clean` und `…\AAlpha`, `G:\UE_Share\Alive_Survive\…\0_Alpha` | eigene Projekte, Mischimporte | Kite-Bäume, Leaf-Tree-Birken, `FO_Res_Harv_Tree01–06` (Ernte-Foliage) | `S_Old_Wooden_Log` (Megascans), Fallen-Stämme | – | `SM_FireWood`, Desert_Dead_Branches | 74 Billboards, 16 Impostor | 6,4 / 19,7 GB | nein | ❓ gemischt | 5.8 / 5.2 |
| Archive | `F:\UnrealAssets\The Forest V1.5 4.26.zip` (2,8 GB, Mammutbäume), `F:\UnrealAssets\Swamp.rar` (0,6 GB), `I:\UnrealAssets\Landscape\Unreal_PCG_Forest_Pro.rar` (0,1 GB, PCG) | game-asset / unbekannt | ? | ? | ? | ? | nicht entpackt | – | nein | ❌ / ❌ / ❓ | 4.26 / ? / ? |
| Low-Poly (nur Logik) | ESRPG `E:\Unreal Projekte Clean\EasySurvivalRPGV5` (Log, Branch, Palm_Cut), UMSP `UltimateSurvivalPack` (Synty `SM_Tree_*`), SGK V2 (`F:`/`I:\Templates\SGKkit`, Kite/IB-Teile als GeometryCollection) | – | wenige | wenige | wenige | wenige | `_LOD1` (ESRPG) | <1 GB | ESRPG teils | ✅ / ✅ / ❓ | 5.8 / 5.8 / 5.3 |

## B. Stein und Erze (Felsen, Brocken, Steinhaufen, Erz, Kristalle, Steinbruch)

| Pack | Pfad | Herkunft | Felsen / Klippen | Brocken / Geröll | Erz | Kristall | Steinbruch | Leistung | Größe | Im Lager | Lizenz | UE |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **MAE Oak Forest** | Lager `MAEOakForest` (auch Ash) | Fab | `SM_Rock_a–d`, `SM_Large_Rock_a`, `SM_Mossy_Rock_a–e` | `SM_Small_Rock_a–d`, `SM_Mossy_Small_Rock_a–c` | – | – | – | moosig, mittelschwer | (4,6 GB Pack) | ja | ✅ | 5.7-Pack |
| **Brushify Fantasy** | Lager `Vendor/Brushify` (auch Ash) | Fab | `S_FantasyRock_01/02` (+Var, Cluster), `S_FantasyCliff_01–03`, Ferne Berge (`DistanceMeshes`) | `S_Rubble_01–05`, prozedurale Bodenfelsen | – | – | – | Nanite per Tool | (8,1 GB) | ja | ✅ | 5.8 |
| **Nanite Env Bundle 1** | Lager `Nanite_Env_Bundle_1` | Fab, Dazzling Divine | `S_Rock_Type_1–5` (13, mit Moos), `S_Cliff_Type_*` (14) | – | – | – | – | Nanite, 8K, 1 Mio+ Verts je Mesh | 12,4 GB | ja | ✅ Pro | – |
| **Kite Demo** | Lager `KiteDemo` | Epic | `LargeVolcanicRock` ×3, `SM_MountainRock` (+Closed), `SM_Cliff`, `SM_River_Rock` | `Medium_Boulder` (+`_LowPoly`), `SM_Scree*` ×6, `SM_GroundRevealRock` | – | – | – | 8K, LowPoly-Varianten | (3,8 GB) | ja | ✅ Epic | UE4 |
| **Ultimate Ship – `Rocks`** | Lager `Rocks` | Fab, PackDev | `SM_Rocks_Large_00–09` | `SM_Rocks_Medium_00–09`, `SM_Rocks_Small_00–09` | – | – | – | 3 Größen je 10 – gut für Abbaustufen | 1,7 GB | ja | ✅ | – |
| Paragon Agora/Monolith | Lager `Vendor/ParagonProps` (Agora+Monolith in Ash) | Epic | `SM_RockNordic_01–08`, `Rock_Formation_Strip` | `SM_RockNordic_Small` ×4, `JungleRubblePile_A` | (nur Materialebenen „Mineral“) | (nur Materialien „Gem“) | – | Paragon-LODs, 7 Impostor | 10,3 GB (Pack) | ja | ✅ Epic (P) | UE4 |
| Dragon Cave | Lager `DragonCave` | Fab | `SM_LargeRock` ×7, `SM_InfernoRock` ×7, `SM_CaveRock` ×4 | `SM_StoneDebris01` | – | – | – | 4K, LODs | 5,1 GB | ja | ✅ Pro | – |
| Fantasy Bundle | Lager `Vendor/FantasyBundle` (auch Ash) | Fab | `SM_Rock`, `SM_Rock01Cave`, `SM_EntranceRock`, `SM_HexagonRock01/02` (Basaltsäulen), `SM_RockCastle` | `SM_RoundStones`, `SM_Stone` ×15 | – | – | – | – | 4,6 GB | ja | ✅ | – |
| [SCANS] Ruined Crypt | Lager `RuinedCrypt` | Fab | – | `sm_GroundRocks_01` ×2, `sm_GroundStones_01` ×2, `sm_Rubble_01` | – | – | – | Fotoscan | (6,3 GB) | ja | ✅ Pro | – |
| Temples of Cambodia | Lager `TemplesOfCambodia` | Fab | Felsen (Scan) | – | – | – | `sm_StoneBlocks_02_01–05` u. a. (Quader) | Fotoscan | (7,9 GB) | ja | ✅ | – |
| Mediterranean Coast | Lager `Mediterranean_Coast` | Fab | `SM_Rock_A–C`, `SM_Cliff_A–D`, `SM_BigCliff_A/B/D` | `SM_RockDebris` ×4, `SM_GroundDebris` | – | – | – | 3 Billboards; helle Küstenfelsen | 4,1 GB | ja | ✅ | – |
| Watermills | Lager `Vendor/Watermills` (auch Ash) | Fab, Leartes | `SM_Cliff`, `SM_Rock`, `SM_River_Rock` | `SM_Rocks_001–00x` | – | – | – | – | 1,5 GB | ja | ✅ | – |
| Modular Gothic Fantasy | Lager `ModularGothicFantasyEnvironment` | Fab | `SM_Rock-1/2`, `SM_Cliff-1` | `SM_StoneDebris-1/2` | – | – | – | – | 0,8 GB | ja | ✅ | – |
| Medieval Houses Vol 2 – `Real_Landscape` | Lager `Vendor/Medieval_Environment` | Fab | `SM_Mountain_Eroded_01–04` | `SM_Small_Rock_01–05`, `SM_Dead_Debris` | – | – | – | – | (2,7 GB) | ja | ✅ | 5.8 |
| Medieval Village | Lager `MedievalVillage` | Fab? | – | `SM_Decorative_Stone` ×16, `SMF_Pebble*` | – | – | – | – | (3,6 GB) | ja | Besitz prüfen | 5.7/5.8 |
| **Artisan Tools Pack** | Lager `Vendor/ArtisanToolsPack` (auch Ash) | Fab, SvitchMark | – | – | `CopperOre`, `IronOre`, `CopperLump`, `IronLump` (Gegenstände, keine Adern) | – | – | 2K, keine LODs | 0,5 GB | ja | ✅ Pro | 5.6→5.8 |
| Infinity Blade Ice/Grass/Fire | Lager `InfinityBlade*` | Epic | `SM_Plains_LargeRock01–03`, `_CliffEdge`, `Env_Fire_NordRock01/02`, `SM_IceT3_IceRock_01` | `SM_Plains_Floors_Rubble*`, `SM_Forge_Pebbles_1` | `Pickup_Ore_Small/Medium/Large` (Fire), `SM_Forge_Coal_Box` | `SM_IceCrystals`, `SM_Env_Ice_Crystals` | – | 2014-Look | 0,6–1,9 GB | ja | ✅ Epic | UE4 |
| Soul: Cave | Lager `SoulCave` | Epic | `SM_Cave_Rock_Ceiling`, Stalaktiten ×5 | – | – | – | – | Mobile-Look | 1,2 GB | ja | ✅ Epic | UE4 |
| **MGE Megascans** (Felsen) | `I:\MedievalGameEnvironment\Content\Megascans` (auch Ash) | Fab, Quixel | `GraniteRockAssembly`, `IcelandicBoulder`, `IcelandicMossyRock(s)`, `HovsBeachRock`, `MossyEmbankmentA–E`, `IcelandicTerrain` | `MossyRocksB`, `MossyStonesPack` | `CoalA/B` (Kohlebrocken) | – | – | Nanite | (8,3 GB) | **nein** (in Ash) | ✅ | 5.8 |
| The_Island 5.0 Megascans | `F:\UnrealAssets\Templates\The_Island 5.0\Content\Megascans` | Quixel | Volcanic Dolerite Cliff/Rock ×10, `Ice_Cliff` ×2, `Snow_Embankment` ×9, `Huge_Snow_Hill` | `Rocky_Snow_Pile` ×2 | – | – | – | Nanite, 8K, sehr schwer | 24,1 GB | nein | ✅ | 5.3 |
| **ProceduralBiomes** | `E:\…\RPG_Survival\Content\ProceduralBiomes` (+ `I:\Import5_2`) | Fab | `SM_Rock001–009` | `SM_RocksScatter01–04` | – | – | – | – | (5,3 GB) | **nein** | ✅ | 5.2 |
| Modular Lost Ruins Kit | `E:\Downloads\Cache\VaultCache\ModularLcf5a04cc0ab2V6` (auch Ash `Vendor/ModularLostRuinKit`) | Fab | `SM_Medium_Rock` ×9, `SM_Relic_Rock` ×4, `SM_Plate_Rock` ×4 (+`_Fol`) | `SM_Debris_Rocks` ×3, `SM_Rock_Debris_*` ×8 | – | – | `SM_Rock_Block_1X*`, `SM_Rock_Plate_*` | `_Fol`-Varianten mit Bewuchs | 1,3 GB | **nein** (in Ash) | ✅ | 5.8 |
| Hyper Mineable Rocks v2 | `F:\UnrealAssets\Templates\Hyper\Hyper Mineable Rocks v2 5.1` (+ `.rar` 2,4 GB) | Hyper (Cosmos) | `SM_MineableRock_Stone` | `SM_Ore_*` Pickups ×7 | **7 Erzfelsen** `SM_MineableRock_Coal/Copper/Gold/Iron/Silver/Stone/Uranium` + GeometryCollection | – | – | Bruchstücke (Chaos) | 2,5 GB | nein | ❌ nur ansehen | 5.2 |
| LakeSideCabin | `F:\UnrealAssets\Landscape\Envoirment\LakeSideCabin414` | Marketplace 4.14 | `RockLarge_A–C` | `RockMedium_A–C`, `SmallRock_A–C` | – | – | – | alt (4.14) | (0,8 GB) | nein | ❓ | 4.14 |
| Brushify komplett (alle Biome) | `F:\UnrealAssets\Landscape\Landscape\Brushify - Smart Brush System` (63 GB mit Tropical), `G:\UnrealProjects\Brushify` (21 GB), `I:\Templates\Brushify - Smart Brush System` (18,7 GB) | Joe Garth | `S_Cliff_Slab_01–03` (+Desert/Snow), Biom-Felsen | – | – | – | – | – | 21–63 GB | nur Fantasy-Teil | Fantasy ✅, Rest ❓ | 5.2 |
| Leaf Tree Forest Biome | `F:\…\Leaf Tree Forest Biome` | game-asset.info | `SM_Rock` | `SM_Rock_Scatter`, `SM_Stone(_mid/_small)` | – | – | – | – | – | nein | ❌ | 5.3 |
| AS_Studios / Alive_Survive | `G:\UE_Share\…\AAlpha`, `…\0_Import\Clean` | eigene Mischimporte | Desert-Klippen, `SM_SnowRock` | `FO_Res_Harv_Rock01–08` (abbaubare Felsen-Foliage), `FO_Res_Pick_Stone01` | `SM_Coal` | – | – | – | (19,7 GB) | nein | ❓ | 5.8 |
| Low-Poly (nur Logik) | ESRPG `Rock_Mining` (5 Abbaustufen), `Ore_Iron`, Cliffs/Rocks; UMSP Synty-Felsen; SGK V2 `SM_Cave_Rock_Small01`/`SM_Rock` + GeometryCollection | – | wenige | wenige | ESRPG `Ore_Iron` | – | – | `_LOD1` | <1 GB | ESRPG teils | ✅ / ✅ / ❓ | 5.8 |
| Wasser-Plugins (Beiwerk) | `F:\UnrealAssets\Landscape\^Water\Riverology 5.2`, `…\Oceanology*` | Plugin-Hersteller | Ufer-/Küstenfelsen (16–24) | – | – | – | – | Billboards | 4,6–6,1 GB | nein | ❓ | 5.2 |

## Schon im Lager vs. nur auf Platte

**Schon im Lager** (`G:\AshLager\AshLager\Content`): MAE Oak Forest, Megaplants (9 Baumarten), European Beech, Brushify (zweifach: `Vendor/Brushify` + Wurzel `Brushify`), Kite Demo, Ruined Crypt, Temples of Cambodia, Medieval Village, Medieval Houses Vol 2 (`Real_Landscape`), Infinity Blade Ice/Grass/Fire, Dragon Cave, Ultimate Ship `Rocks`, Laketown, Nanite Env Bundle 1, Mediterranean Coast, Paragon Props, Fantasy Bundle, Modular Gothic Fantasy, Watermills, Soul: Cave, Artisan Tools Pack, Modular Medieval Town, Ultimate Farming.
Hinweis: Wurzel-Ordner `Watermills`, `Windmills`, `Medieval_Environment`, `Modular_MedievalTown_WI`, `ParagonProps` sind nur Umleitungs-/Restkopien (0–1 GB) der `Vendor/`-Fassungen.

**Nur auf Platte** (lizenziert ✅, lohnt sich fürs Lager): ProceduralBiomes (E:/I:), MGE Megascans-Natur + PN interactive Spruce Forest (I:, liegen aber schon in Ash), Modular Lost Ruins Kit (Vault-Cache E:, in Ash), The_Island 5.0 Megascans (F:, Schnee/Vulkan).
**Nur auf Platte, nur ansehen / ungeklärt:** Hyper Choppable Trees + Mineable Rocks (❌), Leaf Tree Forest Biome, The Forest, Swamp (❌), LakeSideCabin, Brushify-Restbiome, AS_Studios-Mischimporte, SGK V2, Riverology/Oceanology (❓).

## Top-Kandidaten Holz (max. 8)

1. **MAE Oak Forest** – 6 große Eichen + Jungbäume + 5 Stämme, Impostor und Wind fertig, liegt in Lager und Ash, ✅. Bester Laub-Fällbaum.
2. **PN interactive Spruce Forest** – 14 Fichten, Stamm und Äste je Baum **getrennt** (Fällen = Krone weg, Stamm bleibt), Impostor, nur 0,7 GB. Ins Lager holen (aus I: oder Ash).
3. **MGE Megascans Stümpfe/Stämme/Äste** – 8 Stümpfe, 6 liegende Stämme, 5 Äste, Nanite: der fertige Satz für „nach dem Fällen“ und Totholz.
4. **Megaplants** – 9 heimische Laubarten mit echtem Wind; Haken: experimentelles Plugin, Skelett-Meshes (Fällen = Tausch gegen statischen Stamm), Personal-Lizenz, Leistung im Wald erst messen.
5. **European Beech** – 17 Größen/Altersstufen bis zum Keimling, Impostor; 8K → Texturen für Foliage auf 2–4K senken.
6. **Brushify Kiefer/Fichte + Holz** – schon im Tal und am Landschaftsmaterial, Nanite; dazu `S_WoodenLog_01–03`, `S_WoodenStump_01`, 2 Holzstapel.
7. **Ruined Crypt (Scans)** – fotoreale Bäume, Stümpfe, umgestürzter Stamm mit `_low`; gut für düstere Waldränder.
8. **Kite Demo Scots Pine / HillTree** – fotoreale Kiefer mit Billboards (dieselben Bäume nutzt Hyper Choppable Trees als Vorlage); leichte Alternative: ProceduralBiomes (Birke, Pappel, Kiefer, ✅, nicht im Lager).

**Lücken Holz:** Fäll-Zwischenstufen (Kerbe, fallende Krone, Stamm in Stücke) gibt es nur bei Hyper (❌) – selbst bauen (PN-Fichte hat schon getrennte Teile). Holzstapel nur 5 Meshes (Laketown A–C, Brushify 2). Laub-Totholz (abgestorbene Eiche/Buche) fehlt fast; nur Birken-Teile (Megaplants) und Fantasy-Totholz (Dragon Cave). Keine Tanne/Lärche einzeln.

## Top-Kandidaten Stein und Erz (max. 8)

1. **MGE Megascans Felsen** – isländische/moosige Felsen, Granit-Gruppe, Böschungen, Nanite; dazu Kohlebrocken `CoalA/B`. In Ash, nicht im Lager.
2. **MAE Oak Forest Felsen** – 14 Felsen in drei Größen, moosig, passt zum Eichenwald, leicht.
3. **Ultimate Ship `Rocks`** – je 10 große, mittlere, kleine Felsen aus einer Hand: ideal für Abbau-Stufen (groß → mittel → klein).
4. **Brushify Felsen/Klippen/Geröll** – schon im Tal, Nanite, passend zum Boden.
5. **Kite Demo** – fotoreale Brocken mit `_LowPoly`-Fassung, Geröll (Scree), Bergfelsen.
6. **Nanite Env Bundle 1** – 13 Felsen + 14 Klippen in hoher Qualität; 8K und 1 Mio+ Verts → nur für Klippen/große Felsen, nicht als Abbau-Foliage.
7. **Artisan Tools Pack** – Kupfer-/Eisenerz und Klumpen als Gegenstände (schon in Ash), Basis fürs Erz-Material.
8. **Hyper Mineable Rocks v2** – nur als Vorbild (❌): einzige echte Erzfels-Serie (7 Erzarten + Bruchstücke).

**Lücken Stein/Erz:** Realistische **Erzadern** (Kupfer/Zinn/Eisen/Kohle im Fels) fehlen ganz → eigene Material-Instanz auf vorhandene Felsen (MAE/Ship) oder Fab-Kauf. **Kristalle** nur als IB-Platzhalter. **Steinbruch-Teile** fehlen (Ersatz: Temples-`StoneBlocks`, Lost-Ruins-`Rock_Block/Plate`). Kleine **Steinhaufen** zum Aufsammeln gibt es kaum (Ship `Rocks_Small`, MAE `Small_Rock`, Brushify `Rubble`).
