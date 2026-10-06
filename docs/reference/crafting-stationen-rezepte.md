# Crafting-Stationen und Rezepte (Ist-Stand)

Quelle: `Tools/ash_tables/DT_CraftingLists.json` + `DT_Blueprints.json` (Export aus dem Live-Editor vom 06.10.2026). `Ash_*` = eigene Rezepte, alles andere ESRPG-Original. Die Listen enthalten nur die Start-Rezepte; alle weiteren Rezepte werden über Baupläne oder Berufsstufen gelernt (siehe `docs/analysis/2026-10-05-crafting-leiter.md`).

## Character (30 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|
| Character_SharpStone | 1x Tool_SharpStone | 3 Component_Stone | 5 s | 0 |
| Character_StoneHatchet | 1x Tool_StoneHatchet | 5 Component_Wood, 1 Tool_SharpStone, 1 Component_Cloth | 5 s | 0 |
| Character_StonePickaxe | 1x Tool_StonePickaxe | 5 Component_Wood, 1 Tool_SharpStone, 1 Component_Cloth | 5 s | 0 |
| Character_StoneShovel | 1x Tool_StoneShovel | 5 Component_Wood, 1 Tool_SharpStone, 1 Component_Cloth | 5 s | 0 |
| Weapon_Torch | 1x Weapon_Torch | 3 Component_Wood, 1 Component_Cloth | 8 s | 0 |
| Character_Mallet | 1x Tool_Mallet | 3 Component_Wood | 4 s | 0 |
| Character_BuildingPlan | 1x Building_BuildingPlan | 15 Component_Fiber | 5 s | 0 |
| Workbench_Cloth | 1x Component_Cloth | 3 Component_Fiber | 2 s | 0 |
| Character_Campfire | 1x Building_Campfire | 4 Component_Wood, 9 Component_Stone | 8 s | 0 |
| Character_Workbench | 1x Building_Workbench | 30 Component_Wood | 12 s | 0 |
| Workbench_Bed | 1x Building_Bed | 12 Component_Wood, 5 Component_Cloth | 7 s | 0 |
| Character_Mortar | 1x Building_Mortar | 7 Component_Stone, 5 Component_Fiber, 10 Component_Wood | 10 s | 0 |
| Character_Totem | 1x Building_Totem | 10 Component_Wood | 6 s | 0 |
| Character_Chest | 1x Building_Chest | 15 Component_Wood | 7 s | 0 |
| Character_Door | 1x Building_Door | 10 Component_Wood | 6 s | 0 |
| Character_SimpleDoorLock | 1x Building_Simpledoorlock | 5 Component_Wood, 10 Component_Fiber | 3 s | 0 |
| Character_Window | 1x Building_Window | 4 Component_Plank | 4 s | 0 |
| Character_WoodenClub | 1x Weapon_Club_001 | 8 Component_Wood | 5 s | 0 |
| Character_WoodenSpear | 1x Weapon_WoodenSpear | 8 Component_Wood | 10 s | 0 |
| Equipment_BigClub | 1x Equipment_BigClub | 16 Component_Wood | 18 s | 0 |
| Weapon_Bone_Hammer | 1x Weapon_Bone_Hammer | 6 Component_Wood, 4 Quest_Bones, 1 Component_Cloth | 13 s | 0 |
| Weapon_Bone_Polearm | 1x Weapon_Bone_Polearm | 7 Component_Wood, 5 Quest_Bones | 14 s | 0 |
| Ammo_Arrow | 5x Ammo_Arrow | 1 Component_Wood, 5 Component_Flint | 10 s | 0 |
| Equipment_WoodenHat | 1x Equipment_WoodenHat | 5 Component_Wood | 15 s | 0 |
| Equipment_RopePants | 1x Equipment_RopePants | 12 Component_Fiber, 3 Component_Cloth | 8 s | 0 |
| Equipment_RopeGloves | 1x Equipment_RopeGloves | 8 Component_Fiber | 5 s | 0 |
| Equipment_RopeShoes | 1x Equipment_RopeShoes | 10 Component_Fiber | 5 s | 0 |
| Ash_Recipe_Knife | 1x Ash_Knife | 1 Tool_SharpStone, 2 Component_Wood, 3 Component_Fiber | 5 s | 0 |
| Ash_Recipe_Bandage | 2x Ash_Bandage | 2 Ash_Linen, 1 Ash_Herb_Yarrow | 4 s | 0 |
| Ash_Recipe_Bedroll | 1x Ash_Bedroll | 2 Ash_Fur, 4 Ash_Linen | 10 s | 0 |

## Workbench (36 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|
| Workbench_CompostBin | 1x Building_CompostBin | 10 Component_Plank, 15 Component_Fiber, 5 Component_PalmLeaf | 9 s | 0 |
| Character_Totem | 1x Building_Totem | 10 Component_Wood | 6 s | 0 |
| Workbench_Bed | 1x Building_Bed | 12 Component_Wood, 5 Component_Cloth | 7 s | 0 |
| Character_Chest | 1x Building_Chest | 15 Component_Wood | 7 s | 0 |
| Character_Door | 1x Building_Door | 10 Component_Wood | 6 s | 0 |
| Building_Farming_CropPlot_Small | 1x Building_Farming_CropPlot_Small | 4 Component_Plank, 12 Component_Cloth, 24 Component_Clay | 18 s | 0 |
| Building_Farming_CropPlot_Medium | 1x Building_Farming_CropPlot_Medium | 8 Component_Plank, 24 Component_Cloth, 48 Component_Clay | 28 s | 0 |
| Building_Farming_CropPlot_Large | 1x Building_Farming_CropPlot_Large | 12 Component_Plank, 32 Component_Cloth, 60 Component_Clay | 38 s | 0 |
| Building_Farming_ChickenCoop | 1x Building_Farming_ChickenCoop | 14 Component_Plank, 18 Component_PalmLeaf | 30 s | 0 |
| Building_Farming_ChickenFeeder | 1x Building_Farming_ChickenFeeder | 1 Tool_Shovel, 8 Component_Glass, 100 Component_ShreddedCorn | 10 s | 0 |
| Building_Farming_PigCoop | 1x Building_Farming_PigCoop | 6 Component_Wood, 16 Component_Plank, 9 Component_Cloth, 18 Component_PalmLeaf | 35 s | 0 |
| Building_Farming_PigFeeder | 1x Building_Farming_PigFeeder | 4 Component_Wood, 8 Component_Cloth, 3 Component_Beet | 12 s | 0 |
| Building_Farming_MudPile | 1x Building_Farming_MudPile | 8 Component_Clay | 8 s | 0 |
| Workbench_Cloth | 1x Component_Cloth | 3 Component_Fiber | 2 s | 0 |
| Character_SimpleDoorLock | 1x Building_Simpledoorlock | 5 Component_Wood, 10 Component_Fiber | 3 s | 0 |
| Weapon_Torch | 1x Weapon_Torch | 3 Component_Wood, 1 Component_Cloth | 8 s | 0 |
| Character_Mallet | 1x Tool_Mallet | 3 Component_Wood | 4 s | 0 |
| Character_BuildingPlan | 1x Building_BuildingPlan | 15 Component_Fiber | 5 s | 0 |
| Character_StoneHatchet | 1x Tool_StoneHatchet | 5 Component_Wood, 1 Tool_SharpStone, 1 Component_Cloth | 5 s | 0 |
| Character_StonePickaxe | 1x Tool_StonePickaxe | 5 Component_Wood, 1 Tool_SharpStone, 1 Component_Cloth | 5 s | 0 |
| Workbench_Planks | 1x Component_Plank | 2 Component_Wood | 3 s | 0 |
| Character_StoneShovel | 1x Tool_StoneShovel | 5 Component_Wood, 1 Tool_SharpStone, 1 Component_Cloth | 5 s | 0 |
| Character_WoodenClub | 1x Weapon_Club_001 | 8 Component_Wood | 5 s | 0 |
| Character_WoodenSpear | 1x Weapon_WoodenSpear | 8 Component_Wood | 10 s | 0 |
| Ammo_Arrow | 5x Ammo_Arrow | 1 Component_Wood, 5 Component_Flint | 10 s | 0 |
| Equipment_WoodenHat | 1x Equipment_WoodenHat | 5 Component_Wood | 15 s | 0 |
| Building_Decoration_Wall_Torch | 1x Building_Decoration_Wall_Torch | 6 Component_Wood, 1 Component_Cloth | 38 s | 0 |
| Building_Decoration_Standing_Torch | 1x Building_Decoration_Standing_Torch | 8 Component_Wood, 1 Component_Cloth | 40 s | 0 |
| Building_Decoration_Table_002 | 1x Building_Decoration_Table_002 | 6 Component_Plank | 28 s | 0 |
| Building_Decoration_Stool_001 | 1x Building_Decoration_Stool_001 | 4 Component_Plank | 20 s | 0 |
| Building_Farming_Fence_Large_001 | 1x Building_Farming_Fence_Large_001 | 2 Component_Wood, 2 Component_Plank | 8 s | 0 |
| Building_Farming_Fence_Large_002 | 1x Building_Farming_Fence_Large_002 | 2 Component_Wood, 2 Component_Plank | 8 s | 0 |
| Building_Farming_Fence_Large_003 | 1x Building_Farming_Fence_Large_003 | 2 Component_Wood, 1 Component_Plank | 8 s | 0 |
| Building_Farming_Fence_Short_001 | 1x Building_Farming_Fence_Short_001 | 2 Component_Wood, 2 Component_Plank | 6 s | 0 |
| Building_Farming_Fence_Short_002 | 1x Building_Farming_Fence_Short_002 | 2 Component_Wood, 1 Component_Plank | 6 s | 0 |
| Ash_Recipe_Linen | 1x Ash_Linen | 4 Component_Fiber | 3 s | 0 |

## Mortar (4 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|
| Component_ShreddedCorn | 10x Component_ShreddedCorn | 1 Component_Corn | 16 s | 0 |
| Ash_Recipe_HerbalDrink | 1x Usable_HerbalDrink | 2 Ash_Herb_Yarrow, 1 Ash_Herb_Nettle | 6 s | 0 |
| Ash_Recipe_NettleDrink | 1x Usable_HerbalDrink | 3 Ash_Herb_Nettle, 1 Ash_Berries | 6 s | 0 |
| Ash_Recipe_MossBandage | 1x Ash_Bandage | 3 Ash_Herb_Moss, 1 Ash_Linen | 4 s | 0 |

## Furnace (2 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|
| Furnace_IronIngot | 1x Component_IronIngot | 2 Component_IronOre | 5 s | 0 |
| Furnace_Glass | 1x Component_Glass | 3 Component_Sand | 3 s | 0 |

## Campfire (7 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|
| Campfire_CookedMeat | 1x Usable_CookedMeat | 1 Usable_RawMeat | 10 s | 0 |
| Campfire_BurnedMeat | 1x Usable_BurnedMeat | 1 Usable_CookedMeat | 15 s | 0 |
| Usable_CookedFish_1 | 1x Usable_CookedFish_1 | 1 Usable_Fish_1 | 10 s | 0 |
| Usable_CookedFish_2 | 1x Usable_CookedFish_2 | 1 Usable_Fish_2 | 10 s | 0 |
| Usable_CookedFish_3 | 1x Usable_CookedFish_3 | 1 Usable_Fish_3 | 10 s | 0 |
| Usable_CookedFish_4 | 1x Usable_CookedFish_4 | 1 Usable_Fish_4 | 10 s | 0 |
| Ash_Recipe_Leather | 1x Ash_Leather | 1 Ash_Fur, 1 Ash_Wood_Oak | 8 s | 0 |

## MillStone (1 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|
| Component_ShreddedCorn | 10x Component_ShreddedCorn | 1 Component_Corn | 16 s | 0 |

## AlchemicalCauldron (1 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|
| AlchemicalCauldron_Fertilizer | 1x Component_Fertilizer | 3 Usable_Spoiledcoconut, 5 Component_Fiber | 3 s | 0 |

## PressBarrel (0 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|

## ResearchTable (2 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|
| ResearchTable_Scrollofknowledge | 1x Usable_Scrollofknowledge | 1 Component_Ancientknowledge | 15 s | 0 |
| ResearchTable_Bookofknowledge | 1x Usable_Bookofknowledge | 3 Component_Ancientknowledge | 25 s | 0 |

## Well (1 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|
| Well_WaterJar | 1x Usable_WaterJar | 1 Component_Jar | 1 s | 0 |

## WaterStorage (1 Start-Rezepte)

| Rezept | Ergebnis | Zutaten | Zeit | XP |
|---|---|---|---|---|
| WaterStorage_WaterJar | 1x Usable_WaterJar | 1 Component_Jar | 10 s | 0 |

## Rezepte, die gelernt werden müssen (242, in keiner Start-Liste)

| Rezept | Ergebnis | Zutaten | Zeit |
|---|---|---|---|
| AlchemicalCauldron_BlueDrink | 1x Usable_BlueDrink | 10 Component_ShreddedBlueFlowers, 1 Usable_WaterJar | 5 s |
| AlchemicalCauldron_DistilledEssence | 1x Usable_DistilledEssence | 4 Component_ShreddedBlueFlowers, 4 Component_ShreddedRedFlowers, 1 Component_HerbalBase | 3 s |
| AlchemicalCauldron_FHerbalDrink | 1x Usable_FortifiedHerbalDrink | 5 Usable_DistilledEssence | 6 s |
| AlchemicalCauldron_Fuel_1 | 1x Component_Fuel | 2 Usable_Spoiledbanana, 5 Component_Coal, 1 Component_Jar | 5 s |
| AlchemicalCauldron_Fuel_2 | 1x Component_Fuel | 2 Usable_SpoiledMeat, 5 Component_Coal, 1 Component_Jar | 5 s |
| AlchemicalCauldron_Fuel_3 | 1x Component_Fuel | 2 Usable_Spoiledcoconut, 5 Component_Coal, 1 Component_Jar | 5 s |
| AlchemicalCauldron_HerbalDrink | 1x Usable_HerbalDrink | 2 Usable_DistilledEssence | 4 s |
| AlchemicalCauldron_RedDrink | 1x Usable_RedDrink | 10 Component_ShreddedRedFlowers, 1 Usable_WaterJar | 5 s |
| AlchemicalCauldron_SeaDrink | 1x Usable_Seadrink | 1 Component_Starfishfractions, 5 Usable_DistilledEssence | 5 s |
| Ammo_AssaultRifle | 50x Ammo_AssaultRifle | 24 Component_Powder, 50 Ammo_Rifle, 1 Component_GoldIngot | 60 s |
| Ammo_Blunderbuss | 6x Ammo_Blunderbuss | 3 Component_IronIngot | 6 s |
| Ammo_Bolt | 5x Ammo_Bolt | 3 Component_Wood, 1 Component_IronIngot | 5 s |
| Ammo_GrenadeLauncher | 1x Ammo_GrenadeLauncher | 12 Component_Powder, 1 Component_GoldIngot, 3 Component_IronIngot | 60 s |
| Ammo_Pistol | 5x Ammo_Pistol | 2 Component_IronIngot | 6 s |
| Ammo_Rifle | 1x Ammo_Rifle | 1 Component_IronIngot | 6 s |
| Ash_Recipe_Knife_Gut | 1x Ash_Knife_Gut | 2 Tool_SharpStone, 3 Component_Wood, 5 Component_Fiber | 5 s |
| Ash_Recipe_Knife_Meister | 1x Ash_Knife_Meister | 2 Tool_SharpStone, 4 Component_Wood, 6 Component_Fiber | 5 s |
| Ash_Recipe_Leather_Body | 1x Ash_Cloth_Leather_Body | 6 Ash_Leather, 2 Ash_Sinew | 20 s |
| Ash_Recipe_Leather_Legs | 1x Ash_Cloth_Leather_Legs | 5 Ash_Leather, 2 Ash_Sinew | 20 s |
| Ash_Recipe_Linen_Body | 1x Ash_Cloth_Linen_Body | 6 Ash_Linen | 10 s |
| Ash_Recipe_Linen_Body_Gut | 1x Ash_Cloth_Linen_Body_Gut | 9 Ash_Linen | 10 s |
| Ash_Recipe_Linen_Body_Meister | 1x Ash_Cloth_Linen_Body_Meister | 12 Ash_Linen | 10 s |
| Ash_Recipe_Linen_Legs | 1x Ash_Cloth_Linen_Legs | 5 Ash_Linen | 10 s |
| Ash_Recipe_Linen_Legs_Gut | 1x Ash_Cloth_Linen_Legs_Gut | 8 Ash_Linen | 10 s |
| Ash_Recipe_Linen_Legs_Meister | 1x Ash_Cloth_Linen_Legs_Meister | 10 Ash_Linen | 10 s |
| Ash_Recipe_Wool_Body | 1x Ash_Cloth_Wool_Body | 6 Ash_Wool, 2 Ash_Linen | 15 s |
| Ash_Recipe_Wool_Legs | 1x Ash_Cloth_Wool_Legs | 5 Ash_Wool, 2 Ash_Linen | 15 s |
| Building_Decoration_Aqua_001 | 1x Building_Decoration_Aqua_001 | 12 Component_Plank, 8 Usable_WaterJar, 24 Component_Glass, 2 Component_Stone | 120 s |
| Building_Decoration_Carpet_001 | 1x Building_Decoration_Carpet_001 | 12 Component_Cloth | 35 s |
| Building_Decoration_Carpet_002 | 1x Building_Decoration_Carpet_002 | 12 Component_Cloth | 35 s |
| Building_Decoration_Carpet_003 | 1x Building_Decoration_Carpet_003 | 12 Component_Cloth | 35 s |
| Building_Decoration_Carpet_004 | 1x Building_Decoration_Carpet_004 | 12 Component_Cloth | 35 s |
| Building_Decoration_Carpet_005 | 1x Building_Decoration_Carpet_005 | 10 Component_Cloth | 30 s |
| Building_Decoration_Carpet_006 | 1x Building_Decoration_Carpet_006 | 10 Component_Cloth | 30 s |
| Building_Decoration_Carpet_007 | 1x Building_Decoration_Carpet_007 | 5 Component_Cloth | 15 s |
| Building_Decoration_Picture_001 | 1x Building_Decoration_Picture_001 | 4 Component_Plank, 12 Component_Cloth | 30 s |
| Building_Decoration_Picture_002 | 1x Building_Decoration_Picture_002 | 4 Component_Plank, 12 Component_Cloth | 30 s |
| Building_Decoration_Picture_003 | 1x Building_Decoration_Picture_003 | 4 Component_Plank, 16 Component_Cloth | 30 s |
| Building_Decoration_Picture_004 | 1x Building_Decoration_Picture_004 | 4 Component_Plank, 16 Component_Cloth | 30 s |
| Building_Decoration_Picture_005 | 1x Building_Decoration_Picture_005 | 4 Component_Plank, 16 Component_Cloth | 30 s |
| Building_Decoration_Picture_006 | 1x Building_Decoration_Picture_006 | 4 Component_Plank, 16 Component_Cloth | 30 s |
| Building_Decoration_Picture_007 | 1x Building_Decoration_Picture_007 | 4 Component_Plank, 8 Component_Cloth | 30 s |
| Building_Decoration_Picture_008 | 1x Building_Decoration_Picture_008 | 4 Component_Plank, 8 Component_Cloth | 30 s |
| Building_Decoration_Picture_009 | 1x Building_Decoration_Picture_009 | 4 Component_Plank, 8 Component_Cloth | 30 s |
| Building_Decoration_Picture_010 | 1x Building_Decoration_Picture_010 | 4 Component_Plank, 18 Component_Cloth | 30 s |
| Building_Decoration_Picture_011 | 1x Building_Decoration_Picture_011 | 4 Component_Plank, 18 Component_Cloth | 30 s |
| Building_Decoration_Picture_012 | 1x Building_Decoration_Picture_012 | 4 Component_Plank, 18 Component_Cloth | 30 s |
| Building_Decoration_Pot_001 | 1x Building_Decoration_Pot_001 | 4 Component_Clay, 18 Component_Fiber | 26 s |
| Building_Decoration_Pot_002 | 1x Building_Decoration_Pot_002 | 4 Component_Clay, 8 Component_RedFlowers, 2 Component_Plank | 22 s |
| Building_Decoration_Pot_003 | 1x Building_Decoration_Pot_003 | 4 Component_Clay, 8 Component_BlueFlowers, 2 Component_Plank | 22 s |
| Building_Decoration_Shelf_001 | 1x Building_Decoration_Shelf_001 | 2 Component_Plank, 6 Component_Glass | 18 s |
| Building_Decoration_Shelf_002 | 1x Building_Decoration_Shelf_002 | 2 Component_Plank, 16 Component_Cloth | 18 s |
| Building_Decoration_ShovelStand | 1x Building_Decoration_ShovelStand | 1 Tool_Shovel, 8 Quest_Bones, 4 Component_Cloth | 12 s |
| Building_Decoration_Stool_002 | 1x Building_Decoration_Stool_002 | 4 Component_Plank, 5 Component_Cloth | 23 s |
| Building_Decoration_Stool_003 | 1x Building_Decoration_Stool_003 | 4 Component_Plank | 25 s |
| Building_Decoration_Table_001 | 1x Building_Decoration_Table_001 | 8 Component_Plank | 35 s |
| Building_Decoration_Table_003 | 1x Building_Decoration_Table_003 | 8 Component_Plank, 6 Component_Cloth | 35 s |
| Building_Decoration_Table_004 | 1x Building_Decoration_Table_004 | 12 Component_Plank, 8 Component_Cloth, 2 Ammo_Bolt | 40 s |
| Building_Farming_Fence_Gate_001 | 1x Building_Farming_Fence_Gate_001 | 2 Component_Plank, 1 Component_IronIngot | 6 s |
| Building_Farming_Fence_Gate_002 | 1x Building_Farming_Fence_Gate_002 | 5 Component_Plank, 9 Component_Cloth, 4 Component_Starfish | 6 s |
| Building_Mannequin | 1x Building_Mannequin | 18 Component_Wood, 4 Component_IronIngot | 60 s |
| Building_SpikedWall | 1x Building_SpikedWall | 6 Component_Wood | 20 s |
| Building_SpikedWall_Fortified | 1x Building_SpikedWall_Fortified | 10 Component_Wood | 20 s |
| Building_SpikedWall_Gate | 1x Building_SpikedWall_Gate | 12 Component_Wood, 18 Component_Cloth | 20 s |
| Building_Trap | 1x Building_Trap | 6 Component_IronIngot | 28 s |
| Building_Trap_Mine | 1x Building_Trap_Mine | 6 Component_IronIngot, 24 Component_Powder | 32 s |
| Building_WaterStorage | 1x Building_WaterStorage | 8 Component_Wood, 12 Component_Stone, 4 Component_IronIngot, 18 Component_Cloth | 90 s |
| Campfire_BurnedCrabMeat | 1x Usable_BurnedCrabMeat | 1 Usable_CookedCrabMeat | 15 s |
| Campfire_CookedCrabMeat | 1x Usable_CookedCrabMeat | 1 Usable_RawCrabMeat | 10 s |
| Character_BrokenShovel | 1x Weapon_BrokenShovel | 1 Tool_Shovel | 5 s |
| Character_Furnace | 1x Building_Furnace | 10 Component_Stone, 5 Component_Flint, 20 Component_Wood, 30 Component_Clay | 12 s |
| Character_Key | 1x Component_Key | 1 Component_IronIngot | 5 s |
| Character_Mallet_Gut | 1x Tool_Mallet_Gut | 5 Component_Wood | 4 s |
| Character_Mallet_Meister | 1x Tool_Mallet_Meister | 6 Component_Wood | 4 s |
| Character_StoneHatchet_Gut | 1x Tool_StoneHatchet_Gut | 8 Component_Wood, 2 Tool_SharpStone, 2 Component_Cloth | 5 s |
| Character_StoneHatchet_Meister | 1x Tool_StoneHatchet_Meister | 10 Component_Wood, 2 Tool_SharpStone, 2 Component_Cloth | 5 s |
| Character_StonePickaxe_Gut | 1x Tool_StonePickaxe_Gut | 8 Component_Wood, 2 Tool_SharpStone, 2 Component_Cloth | 5 s |
| Character_StonePickaxe_Meister | 1x Tool_StonePickaxe_Meister | 10 Component_Wood, 2 Tool_SharpStone, 2 Component_Cloth | 5 s |
| Character_StoneShovel_Gut | 1x Tool_StoneShovel_Gut | 8 Component_Wood, 2 Tool_SharpStone, 2 Component_Cloth | 5 s |
| Character_StoneShovel_Meister | 1x Tool_StoneShovel_Meister | 10 Component_Wood, 2 Tool_SharpStone, 2 Component_Cloth | 5 s |
| Character_WoodenClub_Gut | 1x Weapon_Club_001_Gut | 12 Component_Wood | 5 s |
| Character_WoodenClub_Meister | 1x Weapon_Club_001_Meister | 16 Component_Wood | 5 s |
| Character_WoodenSpear_Gut | 1x Weapon_WoodenSpear_Gut | 12 Component_Wood | 10 s |
| Character_WoodenSpear_Meister | 1x Weapon_WoodenSpear_Meister | 16 Component_Wood | 10 s |
| Equipment_Backpack_Backpack | 1x Equipment_Backpack_Backpack | 36 Component_Plank, 42 Component_Cloth, 14 Component_IronIngot | 80 s |
| Equipment_Backpack_Bag | 1x Equipment_Backpack_Bag | 30 Component_Cloth, 8 Component_Fiber | 18 s |
| Equipment_BigClub_Gut | 1x Equipment_BigClub_Gut | 24 Component_Wood | 18 s |
| Equipment_BigClub_Meister | 1x Equipment_BigClub_Meister | 32 Component_Wood | 18 s |
| Equipment_BlueHat | 1x Equipment_BlueHat | 6 Component_Cloth | 12 s |
| Equipment_Body | 1x Equipment_Body | 25 Component_Cloth | 20 s |
| Equipment_DarkLeatherBoots | 1x Equipment_DarkLeatherBoots | 15 Component_Cloth, 5 Component_IronIngot, 1 Component_GoldIngot | 35 s |
| Equipment_DarkLeatherGloves | 1x Equipment_DarkLeatherGloves | 7 Component_Cloth, 3 Component_IronIngot, 1 Component_GoldIngot | 25 s |
| Equipment_DarkLeatherPants | 1x Equipment_DarkLeatherPants | 10 Component_Cloth, 3 Component_IronIngot, 1 Component_GoldIngot | 30 s |
| Equipment_ElegantCutlass | 1x Equipment_ElegantCutlass | 12 Component_Cloth, 1 Component_Wood, 20 Component_IronIngot | 55 s |
| Equipment_ElegantCutlass_Gut | 1x Equipment_ElegantCutlass_Gut | 18 Component_Cloth, 2 Component_Wood, 30 Component_IronIngot | 55 s |
| Equipment_ElegantCutlass_Meister | 1x Equipment_ElegantCutlass_Meister | 24 Component_Cloth, 2 Component_Wood, 40 Component_IronIngot | 55 s |
| Equipment_Feet | 1x Equipment_Feet | 10 Component_Cloth, 2 Component_IronIngot | 15 s |
| Equipment_GoldHat | 1x Equipment_GoldHat | 1 Component_Cloth, 6 Component_GoldIngot | 25 s |
| Equipment_GoldJacket | 1x Equipment_GoldJacket | 35 Component_Cloth, 5 Component_IronIngot, 15 Component_GoldIngot | 60 s |
| Equipment_Hands | 1x Equipment_Hands | 5 Component_Cloth | 10 s |
| Equipment_Head | 1x Equipment_Head | 6 Component_Cloth | 12 s |
| Equipment_LeatherShoes | 1x Equipment_LeatherShoes | 5 Component_Cloth | 10 s |
| Equipment_LightLeatherBoots | 1x Equipment_LightLeatherBoots | 15 Component_Cloth, 5 Component_IronIngot | 25 s |
| Equipment_LightLeatherGloves | 1x Equipment_LightLeatherGloves | 7 Component_Cloth, 3 Component_IronIngot | 15 s |
| Equipment_LightLeatherPants | 1x Equipment_LightLeatherPants | 10 Component_Cloth, 3 Component_IronIngot | 20 s |
| Equipment_MagicHat_1 | 1x Equipment_MagicHat_1 | 12 Component_Cloth | 24 s |
| Equipment_MagicHat_2 | 1x Equipment_MagicHat_2 | 12 Component_Cloth | 24 s |
| Equipment_MetalHat | 1x Equipment_MetalHat | 1 Component_Cloth, 6 Component_IronIngot | 20 s |
| Equipment_MetalHat_Gut | 1x Equipment_MetalHat_Gut | 2 Component_Cloth, 9 Component_IronIngot | 20 s |
| Equipment_MetalHat_Meister | 1x Equipment_MetalHat_Meister | 2 Component_Cloth, 12 Component_IronIngot | 20 s |
| Equipment_MetalJacket | 1x Equipment_MetalJacket | 25 Component_Cloth, 10 Component_IronIngot | 35 s |
| Equipment_MetalJacket_Gut | 1x Equipment_MetalJacket_Gut | 38 Component_Cloth, 15 Component_IronIngot | 35 s |
| Equipment_MetalJacket_Meister | 1x Equipment_MetalJacket_Meister | 50 Component_Cloth, 20 Component_IronIngot | 35 s |
| Equipment_Pants | 1x Equipment_Pants | 8 Component_Cloth | 10 s |
| Equipment_Rapier | 1x Weapon_Sword_002 | 1 Component_Wood, 4 Component_IronIngot, 3 Component_GoldIngot | 30 s |
| Equipment_RareHat | 1x Equipment_RareHat | 15 Component_Cloth, 5 Component_GoldIngot | 60 s |
| Equipment_RopeGloves_Gut | 1x Equipment_RopeGloves_Gut | 12 Component_Fiber | 5 s |
| Equipment_RopeGloves_Meister | 1x Equipment_RopeGloves_Meister | 16 Component_Fiber | 5 s |
| Equipment_RopePants_Gut | 1x Equipment_RopePants_Gut | 18 Component_Fiber, 5 Component_Cloth | 8 s |
| Equipment_RopePants_Meister | 1x Equipment_RopePants_Meister | 24 Component_Fiber, 6 Component_Cloth | 8 s |
| Equipment_RopeShoes_Gut | 1x Equipment_RopeShoes_Gut | 15 Component_Fiber | 5 s |
| Equipment_RopeShoes_Meister | 1x Equipment_RopeShoes_Meister | 20 Component_Fiber | 5 s |
| Equipment_RoughIronSword | 1x Equipment_RoughIronSword | 8 Component_Cloth, 1 Component_Wood, 15 Component_IronIngot | 30 s |
| Equipment_RoughIronSword_Gut | 1x Equipment_RoughIronSword_Gut | 12 Component_Cloth, 2 Component_Wood, 23 Component_IronIngot | 30 s |
| Equipment_RoughIronSword_Meister | 1x Equipment_RoughIronSword_Meister | 16 Component_Cloth, 2 Component_Wood, 30 Component_IronIngot | 30 s |
| Equipment_Slippers | 1x Equipment_Slippers | 3 Component_Cloth | 10 s |
| Equipment_WoodenHat_Gut | 1x Equipment_WoodenHat_Gut | 8 Component_Wood | 15 s |
| Equipment_WoodenHat_Meister | 1x Equipment_WoodenHat_Meister | 10 Component_Wood | 15 s |
| Furnace_GoldPlateIngot | 1x Component_GoldIngot | 1 Component_GoldPlate | 10 s |
| Millstone_CanningSalt | 1x Component_CanningSalt | 2 Component_CrudeSalt, 1 Component_Sulfur | 2 s |
| Millstone_Powder | 1x Component_Powder | 1 Component_Sulfur, 1 Component_Coal | 1 s |
| Millstone_ShreddedBlueFlowers | 1x Component_ShreddedBlueFlowers | 2 Component_BlueFlowers | 1 s |
| Millstone_ShreddedRedFlowers | 1x Component_ShreddedRedFlowers | 2 Component_RedFlowers | 1 s |
| Millstone_StarfishFractions | 1x Component_Starfishfractions | 1 Component_Starfish | 2 s |
| Millstone_Sulfur | 1x Component_Sulfur | 2 Component_Flint, 1 Component_Stone | 1 s |
| Modular_Ceiling |  | 4 Component_Wood | 0 s |
| Modular_Doorframe |  | 4 Component_Wood | 0 s |
| Modular_Fence |  | 2 Component_Wood | 0 s |
| Modular_Foundation |  | 8 Component_Wood | 0 s |
| Modular_Half_Roof |  | 3 Component_Wood, 4 Component_PalmLeaf | 0 s |
| Modular_Ramp |  | 4 Component_Wood | 0 s |
| Modular_Roof |  | 5 Component_Wood, 6 Component_PalmLeaf | 0 s |
| Modular_Sloped_Wall_Left |  | 4 Component_Wood | 0 s |
| Modular_Sloped_Wall_Right |  | 4 Component_Wood | 0 s |
| Modular_Stairs |  | 6 Component_Wood | 0 s |
| Modular_Stone_Ceiling |  | 3 Component_Stone | 0 s |
| Modular_Stone_Doorframe |  | 4 Component_Stone, 4 Component_Plank | 0 s |
| Modular_Stone_Fence |  | 2 Component_Stone, 2 Component_Plank | 0 s |
| Modular_Stone_Foundation |  | 8 Component_Stone | 0 s |
| Modular_Stone_Half_Roof |  | 6 Component_Plank | 0 s |
| Modular_Stone_Ramp |  | 4 Component_Stone, 8 Component_Plank | 0 s |
| Modular_Stone_Roof |  | 8 Component_Plank | 0 s |
| Modular_Stone_Sloped_Wall_Left |  | 4 Component_Stone, 2 Component_Plank | 0 s |
| Modular_Stone_Sloped_Wall_Right |  | 4 Component_Stone, 2 Component_Plank | 0 s |
| Modular_Stone_Stairs |  | 6 Component_Stone, 9 Component_Plank | 0 s |
| Modular_Stone_Top_Triangle_Wall |  | 3 Component_Stone, 2 Component_Plank | 0 s |
| Modular_Stone_Triangle_Ceiling |  | 3 Component_Stone | 0 s |
| Modular_Stone_Triangle_Foundation |  | 4 Component_Stone | 0 s |
| Modular_Stone_Wall |  | 4 Component_Stone, 4 Component_Plank | 0 s |
| Modular_Stone_Windowframe |  | 4 Component_Stone, 4 Component_Plank | 0 s |
| Modular_Top_Triangle_Wall |  | 3 Component_Wood | 0 s |
| Modular_Triangle_Ceiling |  | 3 Component_Wood | 0 s |
| Modular_Triangle_Foundation |  | 4 Component_Wood | 0 s |
| Modular_Wall |  | 4 Component_Wood | 0 s |
| Modular_Windowframe |  | 4 Component_Wood | 0 s |
| Mortal_Powder | 1x Component_Powder | 1 Component_Sulfur, 1 Component_Coal | 2 s |
| Mortar_CanningSalt | 1x Component_CanningSalt | 2 Component_CrudeSalt, 1 Component_Sulfur | 4 s |
| Mortar_ShreddedBlueFlowers | 1x Component_ShreddedBlueFlowers | 2 Component_BlueFlowers | 2 s |
| Mortar_ShreddedRedFlowers | 1x Component_ShreddedRedFlowers | 2 Component_RedFlowers | 2 s |
| Mortar_StarfishFractions | 1x Component_Starfishfractions | 1 Component_Starfish | 4 s |
| Mortar_Sulfur | 1x Component_Sulfur | 2 Component_Flint, 1 Component_Stone | 2 s |
| PressBarrel_HerbalBase | 1x Component_HerbalBase | 2 Component_PalmLeaf, 4 Component_Fiber | 3 s |
| Quest_BoneDust | 1x Quest_BoneDust | 3 Quest_Bones | 3 s |
| Quest_BoneMechanism | 1x Quest_BoneMechanism | 10 Quest_BoneDust, 4 Component_GoldIngot, 6 Component_IronIngot | 120 s |
| Quest_BoneMechanism_Blueprint | 1x Quest_BoneMechanism_Blueprint | 1 Quest_StonePlate | 60 s |
| Quest_StarfishNecklace | 1x Quest_StarfishNecklace | 12 Component_Starfish, 2 Component_Cloth | 60 s |
| Quest_StarfishNecklace_Blueprint | 1x Quest_StarfishNecklace_Blueprint | 1 Quest_WoodenPlate | 60 s |
| Ranged_Blunderbuss | 1x Weapon_Blunderbuss | 8 Component_Plank, 16 Component_IronIngot, 8 Component_Cloth | 60 s |
| Ranged_Pistol | 1x Weapon_Pistol | 5 Component_Plank, 8 Component_IronIngot | 12 s |
| Ranged_Pistol_Gold | 1x Weapon_Pistol_Gold | 5 Component_Plank, 3 Component_IronIngot, 6 Component_GoldIngot | 24 s |
| Ranged_Rifle | 1x Weapon_Rifle | 14 Component_Plank, 18 Component_IronIngot, 8 Component_Cloth, 12 Component_Glass | 60 s |
| RepairKitAdvanced | 1x RepairKitAdvanced | 18 Component_IronIngot, 12 Component_Cloth | 60 s |
| RepairKit_Light | 1x RepairKit_Light | 6 Component_Wood, 4 Component_Cloth, 5 Component_IronOre | 24 s |
| Tool_Detonator | 1x Tool_Detonator | 1 Usable_Banana, 4 Component_Cloth, 2 Component_IronIngot | 60 s |
| Usable_FishingRod | 1x Usable_FishingRod | 1 Component_Wood, 6 Component_Cloth, 1 Component_IronIngot | 12 s |
| Usable_WateringCan | 1x Usable_WateringCan | 4 Component_IronIngot, 12 Component_Cloth, 6 Usable_WaterJar | 30 s |
| Weapon_AssaultRifle | 1x Weapon_AssaultRifle | 1 Weapon_Sword_002, 6 Component_GoldIngot, 28 Component_IronIngot, 12 Component_Plank | 300 s |
| Weapon_Bomb | 1x Weapon_Bomb | 4 Component_IronIngot, 12 Component_Powder | 20 s |
| Weapon_Bomb_Contact | 1x Weapon_Bomb_Contact | 4 Component_IronIngot, 24 Component_Powder, 4 Component_Cloth | 30 s |
| Weapon_Bomb_Remote | 1x Weapon_Bomb_Remote | 2 Usable_WaterJar, 4 Component_Cloth, 24 Component_Powder | 60 s |
| Weapon_Bone_Hammer_Gut | 1x Weapon_Bone_Hammer_Gut | 9 Component_Wood, 6 Quest_Bones, 2 Component_Cloth | 13 s |
| Weapon_Bone_Hammer_Meister | 1x Weapon_Bone_Hammer_Meister | 12 Component_Wood, 8 Quest_Bones, 2 Component_Cloth | 13 s |
| Weapon_Bone_Polearm_Gut | 1x Weapon_Bone_Polearm_Gut | 11 Component_Wood, 8 Quest_Bones | 14 s |
| Weapon_Bone_Polearm_Meister | 1x Weapon_Bone_Polearm_Meister | 14 Component_Wood, 10 Quest_Bones | 14 s |
| Weapon_Bow | 1x Weapon_Bow | 6 Component_Wood, 12 Component_Cloth | 30 s |
| Weapon_Bow_Gut | 1x Weapon_Bow_Gut | 9 Component_Wood, 18 Component_Cloth | 30 s |
| Weapon_Bow_Meister | 1x Weapon_Bow_Meister | 12 Component_Wood, 24 Component_Cloth | 30 s |
| Weapon_Crossbow | 1x Weapon_Crossbow | 6 Component_Plank, 3 Component_IronIngot, 12 Component_Cloth | 60 s |
| Weapon_Crossbow_002 | 1x Weapon_Crossbow_002 | 8 Quest_Bones, 3 Component_Wood, 4 Component_Cloth | 45 s |
| Weapon_Crossbow_Gut | 1x Weapon_Crossbow_Gut | 9 Component_Plank, 5 Component_IronIngot, 18 Component_Cloth | 60 s |
| Weapon_Crossbow_Meister | 1x Weapon_Crossbow_Meister | 12 Component_Plank, 6 Component_IronIngot, 24 Component_Cloth | 60 s |
| Weapon_GoldBlunderbuss | 1x Weapon_GoldBlunderbuss | 8 Component_Plank, 12 Component_GoldIngot, 8 Component_Cloth | 180 s |
| Weapon_GrenadeLauncher | 1x Weapon_GrenadeLauncher | 16 Component_Plank, 38 Component_IronIngot, 14 Component_Cloth | 180 s |
| Weapon_Metal_Axe | 1x Weapon_Metal_Axe | 5 Component_Wood, 12 Component_IronIngot, 4 Component_Cloth | 12 s |
| Weapon_Metal_Axe_Gut | 1x Weapon_Metal_Axe_Gut | 8 Component_Wood, 18 Component_IronIngot, 6 Component_Cloth | 12 s |
| Weapon_Metal_Axe_Meister | 1x Weapon_Metal_Axe_Meister | 10 Component_Wood, 24 Component_IronIngot, 8 Component_Cloth | 12 s |
| Weapon_Metal_Hammer | 1x Weapon_Metal_Hammer | 6 Component_Wood, 14 Component_IronIngot, 3 Component_Cloth | 14 s |
| Weapon_Metal_Hammer_Gut | 1x Weapon_Metal_Hammer_Gut | 9 Component_Wood, 21 Component_IronIngot, 5 Component_Cloth | 14 s |
| Weapon_Metal_Hammer_Meister | 1x Weapon_Metal_Hammer_Meister | 12 Component_Wood, 28 Component_IronIngot, 6 Component_Cloth | 14 s |
| Weapon_Metal_Polearm | 1x Weapon_Metal_Polearm | 5 Component_Wood, 15 Component_IronIngot, 4 Component_Cloth | 12 s |
| Weapon_Metal_Polearm_Gut | 1x Weapon_Metal_Polearm_Gut | 8 Component_Wood, 23 Component_IronIngot, 6 Component_Cloth | 12 s |
| Weapon_Metal_Polearm_Meister | 1x Weapon_Metal_Polearm_Meister | 10 Component_Wood, 30 Component_IronIngot, 8 Component_Cloth | 12 s |
| Weapon_Starfish_Axe | 1x Weapon_Starfish_Axe | 6 Component_Plank, 1 Component_Starfish | 12 s |
| Weapon_ThrowingBlade | 1x Weapon_ThrowingBlade | 1 Component_IronIngot, 2 Component_Cloth | 16 s |
| Workbench_AlchemicalCauldron | 1x Building_AlchemicalCauldron | 1 Building_Campfire, 7 Component_IronIngot, 10 Usable_WaterJar | 25 s |
| Workbench_Dummy | 1x Building_Dummy | 10 Component_Wood, 1 Component_IronIngot, 10 Component_Cloth, 8 Component_PalmLeaf | 13 s |
| Workbench_Fridge | 1x Building_Fridge | 10 Component_Plank, 10 Component_Cloth, 3 Component_IronIngot, 1 Component_Stone | 17 s |
| Workbench_Jar | 1x Component_Jar | 2 Component_Glass | 1 s |
| Workbench_LockPick | 1x Component_LockPick | 1 Component_IronIngot | 3 s |
| Workbench_MetalDoorLock | 1x Building_Metaldoorlock | 5 Component_Wood, 3 Component_IronIngot | 6 s |
| Workbench_MetalHatchet | 1x Tool_MetalHatchet | 5 Component_Wood, 3 Component_IronIngot | 6 s |
| Workbench_MetalHatchet_Gut | 1x Tool_MetalHatchet_Gut | 8 Component_Wood, 5 Component_IronIngot | 6 s |
| Workbench_MetalHatchet_Meister | 1x Tool_MetalHatchet_Meister | 10 Component_Wood, 6 Component_IronIngot | 6 s |
| Workbench_MetalLock | 1x Component_Metallock | 5 Component_IronIngot | 4 s |
| Workbench_MetalPickaxe | 1x Tool_MetalPickaxe | 5 Component_Wood, 3 Component_IronIngot | 6 s |
| Workbench_MetalPickaxe_Gut | 1x Tool_MetalPickaxe_Gut | 8 Component_Wood, 5 Component_IronIngot | 6 s |
| Workbench_MetalPickaxe_Meister | 1x Tool_MetalPickaxe_Meister | 10 Component_Wood, 6 Component_IronIngot | 6 s |
| Workbench_MetalSpear | 1x Weapon_MetalSpear | 7 Component_Wood, 10 Component_IronIngot, 3 Component_Cloth | 15 s |
| Workbench_MetalSpear_Gut | 1x Weapon_MetalSpear_Gut | 11 Component_Wood, 15 Component_IronIngot, 5 Component_Cloth | 15 s |
| Workbench_MetalSpear_Meister | 1x Weapon_MetalSpear_Meister | 14 Component_Wood, 20 Component_IronIngot, 6 Component_Cloth | 15 s |
| Workbench_Millstone | 1x Building_MillStone | 25 Component_Stone, 25 Component_Fiber, 30 Component_Wood | 25 s |
| Workbench_Piston | 1x Component_Piston | 5 Component_IronIngot | 10 s |
| Workbench_PressBarrel | 1x Building_PressBarrel | 10 Component_Plank, 5 Component_IronIngot, 1 Component_Piston | 18 s |
| Workbench_Reinforced_Door | 1x Building_Reinforced_Door | 5 Component_Plank, 4 Component_IronIngot | 9 s |
| Workbench_ResearchTable | 1x Building_ResearchTable | 10 Component_Plank, 5 Component_IronIngot, 15 Component_Glass, 5 Component_Fiber | 45 s |
| Workbench_Shovel | 1x Tool_Shovel | 5 Component_Wood, 5 Component_IronIngot | 5 s |
| Workbench_Shovel_Gut | 1x Tool_Shovel_Gut | 8 Component_Wood, 8 Component_IronIngot | 5 s |
| Workbench_Shovel_Meister | 1x Tool_Shovel_Meister | 10 Component_Wood, 10 Component_IronIngot | 5 s |
| Workbench_StorageChest | 1x Building_StorageChest | 15 Component_Plank, 5 Component_IronIngot, 1 Component_Metallock | 14 s |
| Workbench_Sword | 1x Weapon_Sword | 3 Component_Wood, 5 Component_IronIngot | 6 s |
| Workbench_Sword_Gut | 1x Weapon_Sword_Gut | 5 Component_Wood, 8 Component_IronIngot | 6 s |
| Workbench_Sword_Meister | 1x Weapon_Sword_Meister | 6 Component_Wood, 10 Component_IronIngot | 6 s |
