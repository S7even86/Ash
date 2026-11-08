# Mesh-Katalog: was auf Platte, im Projekt und in den Repos schon liegt

Stand 2026-09-29, nur gelesen (kein Editor, kein MCP). Nur Pakete mit belegter Lizenz (`docs/reference/asset-inventory.md` §9 „Lizenzabgleich“). Nanite/LOD-Angaben aus Dateinamen und Herkunft (Quixel = Nanite), nicht gemessen.

**Drei Korrekturen zu früheren Annahmen:** MGE `Megascans\3D_Assets` hat 129 Ordner / 152 Meshes (nicht ~1.100); SoulCave enthält **keine** Höhlen-Meshes (nur Material + Leiter); Elite_Landscapes enthält **keine** Meshes (Heightmaps, Materialien) und ist in §9 nicht als ✅ belegt.

## 1. Quixel Medieval Game Environment im Projekt (`Ash/Content/Vendor/MedievalGameEnvironment`, ✅, ≈ 15 GB)

### 1a. `Meshes\` (207 SM/SK, 4,8 GB, Nanite unbekannt, keine `_LOD`-Dateien)
| Kategorie | Anzahl | Beispiele |
|---|---|---|
| Houses (modularer Fachwerk-/Strohdach-Baukasten + 7 fertige Dächer) | 143 SM | FacadeLarge, GableFront, HBeam, MidConst, Outcrop(Door), PorchBase, RoofConst, Shingles, Thatch Dense/Light/Scraggly, Window(Open), Shutter, HouseFence, LanternPost, **Forge**, BoardedWindow |
| Fences | 7 | Fence01_Dmg, Fence_Rough_01/02, Fence_H_Branch |
| Well, Furnace, WindmillWings, Scarecrow (SK), Flag/Cloth (SK) | ~12 | MainWell, Furnace_Low + Chimney, SK_Scarecrow, SK_FlagA/B |
| Lantern, Candles, Townsign, Poster, **Talismans ×3**, Chain ×5, Rope, Carrot, Potato, Arrow, Splinters | ~25 | ManMade_Lantern_01/02, Talisman_01–03 (Ritual-Props), Poster (Steckbrief) |

### 1b. `Megascans\3D_Assets` (152 SM, 5,8 GB, **Nanite ja**, 20–80 MB pro Asset)
| Thema | Anzahl | Beispiele |
|---|---|---|
| Burg / modulares Mauerwerk | 22 | CastleWall, DamagedCastleStairs, MossyStoneWallA–C, MedievalModularWall ×9, MedievalModularDoor ×5, MedievalModularGable ×2 |
| Schrein-Boden, Gräber | 5 | JapaneseShrineStoneFloorA–C, GraveA/B |
| Felsen / Terrain | 14 | GraniteRockAssembly, IcelandicBoulder, IcelandicMossyRock(s), IcelandicTerrain (255 MB), MossyRocks, MossyEmbankmentA–E |
| Bäume / Holz natürlich | 20 | FallenFir/Pine/TreeAssembly, BrokenPine, TreeStumpA/B, TreeLog, MossyLog, ForestRootsA/B, WoodBranchA–C |
| Bauholz / Palisade | 14 | WoodenBeam, WornWoodenBeamA/B, SupportBeamA–E, WoodenPlank, WoodenPost, PalisadeSpike, PalisadeStrutA/B, Shingles, Ladder |
| Schmiede / Werkzeug | 14 | BlacksmithAnvilA/C/E, BlacksmithHammer, Tongs, OldBellows, OldHammer, RustyHammer, OldShovel, OldScythe, **Axe**, Pulley, WellCrank |
| Waffen | 2 | **Sword**, Axe (+ WoodenAmmoCrate) |
| Behälter / Hausrat | 17 | WoodenBarrelA–C, BarrelOnStand, WoodenBox, OldWoodenChest, OldWoodenBucketA/B, Trough, Carafe, OldMetalPotA/B, WoodenBowls, JuteJug, ButterChurn, PileOfChains |
| Möbel | 4 | OldWoodenTable, OldWoodenBench, OldWoodenDoor, WallMountedMetalHook |
| Stall / Karren | 6 | HorseHitchingPost, OldSaddle, WoodenWheelA/B, WoodenWheelbarrow |
| Sonstiges | 3 | CoalA/B, Wanted (Plakat) |

### 1c. Weitere MGE-Ordner
| Ordner | Inhalt | Bemerkung |
|---|---|---|
| `Megascans\3D_Plants` (19 Arten, 125 SM, Nanite) | CreeperIvy, EnglishIvy, Crownbeard, DeadBranches, DeadBroomBush, DeadHerbWeed, DryPlant, FernA/B, GroundCoverA, KidneyWeed, LeafyDandelions, MattedPratia, ThatchingGrass, WheatGrassA/B, WhiteEverlasting | Kräuter-Kandidaten: Crownbeard, WhiteEverlasting, LeafyDandelions, KidneyWeed |
| `Megascans\Surfaces` (8) | Bark, Cobblestone, ForestGround, HeavyMud, PineBark, MossyCreekStones, MossyGround, NordicMoss | Texturen |
| `Megascans\Atlases` (12 Decals) | Ash, Bane, BloodStain, Blood Spatter, HandSmear, Leakage, Rust | Verderbnis-Decals |
| `ThirdParty\PN_interactiveSpruceForest` (✅ Project Nature, 634 MB) | Fichte full 01–03, half 01–04, small 01–07, je high/low + Imposter, Pivot Painter | LOD über low/Imposter |
| `ThirdParty\AnimalVarietyPack` | **nur Krähe** (SK_Crow, 4 Anim, BP, AI) | |
| `ThirdParty\M5VFXVOL2` | Feuer, Kerze, Rauch | VFX |

## 2. `F:\UnrealAssets\Templates\The_Island\Content` und `The_Island 5.0\Content` (alle ✅)
| Paket | Meshes | Inhalt | Bemerkung |
|---|---|---|---|
| **AnimalVarietyPack** (495 MB) | 6 SK | Krähe (17 Anim), **Hirsch + Hirschkuh** (46), **Fuchs** (28), **Schwein** (26), **Wolf** (29: Bite, JumpBite, Howl, Death, GetHit, Run/Walk, Root-Motion) | alle animiert, keine `_LOD`-Dateien; Version auf F: enthält den Wolf (5.0-Kopie nicht) |
| AfricanAnimalsPack | 7 SK | Krokodil, Elefant, Nilpferd, Löwe/Löwin, Nashorn, Zebra | stilfremd |
| SoulCave | **0** | Material, Texturen, WoodLadder | keine Höhlen-Meshes |
| **InfinityBladeIceLands** (1,9 GB) | 530 SM + 3 SK | Ice_Fortress/Castle (Pfeiler, Treppen, Mauern, Zinnen), **Friedhof** (Sarcophagus, Graveyard_Stone 01–03), **RockyRuins** mit Statue, Ex_Ruin_Pillar, CraggyArch, **Rune_Tiles**, CliffWall ×12, JaggedCliff, Skull ×5, Brazier, OrbLight, Holzbrücken, Snowy_Farm, Snowy_Pine | UE4-Stil, Nanite unbekannt |
| **InfinityBladeGrassLands** (651 MB) | 226 SM | **Burgruinen** (CastleWall_Ruin, CastleArch, CastleTower_Ruin, Fountain, Buttress, Column_Broken, Ruin_Building), Angel_Statue, Man_Statue, Fern, Flowers, Vine, LeavePiles, Exo-Archway/Door/Pillar | ✅ |
| InfinityBladeFireLands (1,4 GB) | 359 SM | FlameDungeon, **GrimStatue ×13**, **Forge** (Boiler, Table, Tools, Weapon_Rack, Swords), Minecart, **Skeleton ×3**, Treasure | teils Sci-Fi |
| **InfinityBladeWeapons** (150 MB) | **71 Waffen-SK** | Äxte (Anthracite, Crude, Executioner, Heavy, Hatchet, Randor, Thorn …), Schwerter (BlackKnight, Fencer, GreatBlade, HeroSword ×5, Snarl …), Hämmer/Keulen (Bludgeoner, CrudeHammer, JudgeHammer, SpikedClub, StoneHammer …), Dual-Äxte; ~40 realistisch nutzbar, Rest Spaßwaffen | **keine Schilde** |
| InfinityBladeEffects | 250 FX-Meshes | Kampf-, Eis-, Blitz-FX | kein Kreatur-Mesh |
| GoodSky | 3 SM | Himmelskuppel | |
| **MedievalDungeon** (5.0, 2,1 GB) | **151 SM** | Architektur (56): Crypt Ceiling/Floor/Wall/Pillar, **Mausoleum**, Dungeon_Wall, Cell_Door, Arches, Stairs, Fire_Pit; Props (59): **Altar**, **Coffin**, **Stone_Coffin**, **Gargoyle_Statue**, **Statue_Hooded**, Chandelier, Candles, Gibbet_Cage, Stocks, Torture_Chair, Lock/Key, Pots, Bed, Table, Torch, Dirt_Mound; Skelette (36): 7 liegende + 29 Knochen | Nanite unbekannt, texturlastig |
| Megascans (5.0, **24 GB**) | 33 SM | Volcanic_Dolerite Cliff/Rock ×10, Ice_Cliff, Snow_Embankment ×9, Huge_Snow_Hill, Rocky_Forest_Path, Wooden/Worn_Wooden_Beam | Nanite, 8K, sehr schwer → für Schnee-Region |

## 3. `I:\Import5_2\Content`
Elite_Landscapes (❓, 24 GB, 0 Meshes: Heightmaps + Materialien), ProceduralBiomes (✅ Kopie), Epic-Templates (✅), HighQualityZombie01 / ModularMaleZombie / PlayerMeshes (❓, nicht verwenden), Animal_pack_ultra / Devourer (❌).

## 4. ProceduralBiomes (`E:\Projekte Clean Saves\EasySurvivalRPG\RPG_Survival\Content\ProceduralBiomes`, ✅, 84 SM, Nanite unbekannt)
Bäume 12 (BirchTree01/02, ConiferTree01–05, **Oak01**, PineTree01/02, PoplarTree01/02, PalmTree), Büsche 10, Bodenpflanzen 33 (Veg001–033), Felsen 13 (Rock001–009, RocksScatter01–04), Wurzeln/Äste/Laub 12; Grasarten Mediterranean/Northern/NorthernSummer; Procedural-Foliage-Setup.

## 5. ESRPG-Meshes (`E:\Unreal Projekte Clean\EasySurvivalRPGV5\Content\EasySurvivalRPG\Meshes`, ✅, 51 MB, Low-Poly/tropisch)
| Kategorie | Anzahl | Beispiele | Bemerkung |
|---|---|---|---|
| Props/Weapons | 27 | Axe, Hatchet, Pickaxe, Shovel, Hammer, Mallet, Club, Spear, Polearm, Sword 1–3, TH_Sword, TH_Club | ersetzen |
| Props/Ranged, Throwing | 18 + 14 | Bow, Arrow, Crossbow, Bolt; Schusswaffen, Bomben (streichen) | |
| Props/Items | 145 | Log, Planks, Flint, Fiber, Ore_Iron, Ingots, Meat, Egg, Jar, Scroll, Book, Key, RepairKit, Seeds, Bones, 27 Baupläne | Pickups, ersetzen |
| Props/Farming, Fishing | 23 + 11 | 5 Feldfrüchte ×3 Stufen, CropPlot, WateringCan, FishingRod, Fish 1–4 | |
| Props/Equip, Backpacks | 29 + 4 | Boots, Gloves, Hat, Jacket, Pants (modern/tropisch), 2 Rucksäcke | keine Rüstung |
| Props/Common | 58 | Barrel, Crate, Sack, Bucket, Ladder, Bridge 1–7, Boat_001, BrokenShip, Tent, Tower, Well, TradeShop, Spikes, Target, Undead_001/002, Portal, Pedestal | |
| Structures/Wood, Stone | 34 + 32 | Foundation, Tri-Foundation, Wall, Tri-Wall, Doorframe/Door, Windowframe, Ceiling, Roof/Half_Roof, Ramp, Stairs, Fence (mit `_LOD1`) | Bausystem, umtexturieren oder ersetzen |
| Structures/Placeable | 72 | Bed, Campfire, Chest 1–3, StorageChest, Tables, Stool, Shelf, WorkingBench, Furnace, Millstone, Mortar, AlchemicalCauldron, ResearchTable, PressBarrel, CompostBin, Coops, Torches, Spike_Wall/Gate, Totem | Funktionsvorlagen |
| SKMeshes | 18 SK | animierte Truhen, Ofen, Mühlstein, Mörser, Kessel, Werkbank | |
| Organic, Foliage, Interactable | 19 + 33 + 11 | Cave_001, Cliffs, Rocks, Stalactite; Palmen, tropische Pflanzen; Palm_Cut, Rock_Mining (5 Abbaustufen) | Foliage verwerfen; Rock_Mining als Logikvorlage |
| Characters | 10 Typen | Jess (modular), Undead (modular: Head 1–4, Chest 1/2, Pants 1–4), Huhn/Hahn/Küken, Schwein/Ferkel, Krabbe, Ratte, Hai | Low-Poly, animiert |

## 6. GitHub (nur Tree)
- `S7even86/ASS_Survival` → `AS_Survival/Content/Tamplates/Medieval_Environment/Medieval_Houses_Vol2` (✅): **20 fertige Häuser** (MH_02_House_01–04c, **Viking_House_01–08**, Shelter_01, Bridge_01/02, Wood_Pathway_01) + **~180 modulare Teile** (Slate-/Thatch-Roof, Stone Wall/Foundation/Stairs/Pillar/Buttress, Wood Wall/Floor/Pillar/Beam/Plank ×15, Door, Window, GuardRail, Stairs, Bridge_Floor, Rope). Sauberer: frisch aus Fab (5.8 ✅).
- `Real_Landscape` (❓): White_Oak (+Sapling/Young), Mountain_Eroded 01–04, Small_Rock 01–05, Fern, Grass, Plant 01–07, Water_Plane/River.
- `Animations/CloseCombatAnimSet` (✅): 119 Dateien, waffenloser Nahkampf (wie auf F:).

## Bedarf → vorhandene Quelle(n) (nur ✅)
- **Waffen:** IB Weapons (71 SK, ~40 realistisch), Megascans Sword/Axe (Nanite), ESRPG Sword/Spear/Polearm/Bow/Crossbow (Low-Poly), MGE Arrow. **Schilde: nichts.**
- **Werkzeuge:** Megascans Hammer/Tongs/Anvil/Bellows/Shovel/Scythe/Axe/Pulley; ESRPG Pickaxe/Hatchet/Mallet/FishingRod/WateringCan (Low-Poly). **Realistische Spitzhacke: nichts.**
- **Rüstung/Kleidung:** ESRPG Kleidung (modern/tropisch). **Mittelalterliche Rüstung/Kleidung: nichts** (→ Fab: Paladin RPG Set ✅ besessen, ROG Robes ✅).
- **Bauteile:** MGE Houses-Baukasten (143), Megascans MedievalModularWall/Door/Gable (16), Palisade (3), Balken (8); Medieval Houses Vol 2 modular (~180); ESRPG Wood/Stone (66, `_LOD1`).
- **Möbel/Requisiten:** Megascans Tisch/Bank/Truhe/Tür/Fässer/Eimer/Töpfe/Schubkarre/Sattel/Kerzen/Laternen/Ketten; MedievalDungeon Bett/Tisch/Kronleuchter/Fackel; ESRPG Placeables (Funktion).
- **Ressourcen:** Bäume: MGE Fichten (13), ProceduralBiomes (Birke, Nadel, Eiche, Kiefer, Pappel), Megascans Stümpfe/Stämme (20); Felsen: Megascans (14 + 10 Dolerit), ProceduralBiomes (13); Erz: **nur Low-Poly-Pickups** (ESRPG Ore_Iron, MGE CoalA/B) → **Erzadern-Mesh: nichts**; Kräuter: MGE 3D_Plants (Crownbeard, WhiteEverlasting, LeafyDandelions, KidneyWeed); **Beeren: nichts.**
- **Vegetation:** MGE 3D_Plants (19 Arten), ProceduralBiomes (Büsche, Bodenpflanzen, Gras), IB GrassLands Fern/Flowers/Vine.
- **Dorf/Gebäude:** MGE (Häuser, 7 Dächer, Brunnen, Windmühle, Schmiede/Forge/Furnace, Zäune), Medieval Houses Vol 2 (8 Wikingerhäuser, 6 Häuser, Unterstand, Brücken), IB Snowy_Farm/Holzbrücken.
- **Ruinen/Dungeon/Höhle:** MedievalDungeon (Krypta, Mausoleum, Zellen), IB GrassLands-Burgruinen, IB IceLands-Festung/RockyRuins, Megascans CastleWall/Stairs. **Realistische Höhlenmodule: nichts** (SoulCave leer).
- **Siegel-/Ritual-Props:** MGE Talismans ×3, JapaneseShrineStoneFloor A–C; MedievalDungeon Altar, Statue_Hooded, Gargoyle, Coffin, Stone_Coffin, Kerzen; IB Rune_Tiles, Brazier, OrbLight, Statuen (Angel, Man, Grim ×13); ESRPG Totem; Megascans Decals (Bane, Blut, Asche). **Eigener Siegel-/Runenstein: nichts.**
- **Kreaturen mit Rig:** **nichts** auf Platte (→ Fab: Skeleton Knight ✅, Quadruped ✅, Werewolf ✅ – nur Fab-Download).
- **Tiere:** AnimalVarietyPack (F:): Wolf, Hirsch, Hirschkuh, Fuchs, Schwein, Krähe (alle animiert); ESRPG Huhn/Hahn/Küken/Schwein/Ferkel/Ratte (Low-Poly).
- **Untote:** ESRPG SK_Undead (modular, Low-Poly), MedievalDungeon Skelette (statisch), IB Skeleton ×3, Skull ×5, Sarkophag, Gräber. **Rigged Untoter in Mittelalter-Qualität: nichts** (→ Fab Skeleton Knight).
- **NPCs:** nur ESRPG Jess + Mannequins → **MetaHuman + Fab-Kleidung**.
- **Boote/Wasser:** ESRPG Boat_001/BrokenShip/Bridge (Low-Poly), Medieval Houses Vol 2 Bridge/Pathway, IB Holzbrücken. **Boot in hoher Qualität: nichts.**
