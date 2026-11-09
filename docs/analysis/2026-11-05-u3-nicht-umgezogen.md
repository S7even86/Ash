# Liste: Was in U3 nicht umzieht

Datum: 2026-11-05 · Bezug: [Plan U3](../superpowers/plans/2026-11-05-u3-umrechnung.md), Antworten von S7even 04.11. abends (Umfang: nur Erreichbares; Baupläne, Verderben, Stationsstufen in U6; Qualität nach dem Gleichstand). Erzeugt aus `G:/Game/Tools/ash_tables/` (Stand des Exports), Regeln oben im Skript `Tools/ash_tables/u3_umfang.py` (neu erzeugen: `python -I Tools/ash_tables/u3_umfang.py docs/analysis/2026-11-05-u3-nicht-umgezogen.md`).

**Zahlen:** Gegenstände 682, davon ziehen **431 um**, 77 sind erreichbar, aber gestrichen, 174 sind im Spiel nicht erreichbar. Rezepte 627, davon ziehen **430 um** (darunter 94 Aufwertungen nach `DT_Crafting_Building`), 197 fallen weg (97 in Ash gestrichen, 92 Qualitätsstufe Gut/Meister, 5 ESRPG-Quest ohne Station, 3 braucht einen gestrichenen Gegenstand).

Quelle der Freischaltung ist `ash_recipe_info.csv` (Spalte `Unlock`: Start, Beruf, Fund = Bauplan, Fest, Raus). Weil in U3 alle Rezepte frei sind, ziehen alle Rezepte mit Start, Beruf, Fund und Fest in der Stufe „Einfach“ um, dazu die 64 Aufwertungen. Gegenstände ziehen um, wenn eines dieser Rezepte, eine Beute-Liste oder die Startausrüstung sie nennt. Die Bauplan-Gegenstände selbst ziehen nicht um.

## 1. Gegenstände, erreichbar, aber gestrichen

| ID | Name | Grund |
|---|---|---|
| `Ash_Plan_Building_Decoration_Carpet_001` | Bauplan: Roter Teppich | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Carpet_002` | Bauplan: Gemusterter Teppich | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Carpet_003` | Bauplan: Alter Teppich | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Carpet_004` | Bauplan: Fremdländischer Teppich | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Carpet_005` | Bauplan: Runder alter Teppich | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Carpet_006` | Bauplan: Runder edler Teppich | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Carpet_007` | Bauplan: Kleiner Teppich | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_001` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_002` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_003` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_004` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_005` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_006` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_007` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_008` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_009` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_010` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_011` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Ash_Plan_Building_Decoration_Picture_012` |  | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Debug_PicturesPlan` | Bilder-Plan | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Debug_SecretPlan` | Geheimplan | Bauplan (in U3 sind alle Rezepte frei, zurück in U6) |
| `Quest_BoneMechanism` | Knochenmechanismus | ESRPG-Quest-Gegenstand (Quests kommen nicht mit) |
| `Quest_Bones` | Knochen | ESRPG-Quest-Gegenstand (Quests kommen nicht mit) |
| `Quest_GregStuff_1` | Gregs Beutel | ESRPG-Quest-Gegenstand (Quests kommen nicht mit) |
| `Quest_GregStuff_2` | Gregs Geldbeutel | ESRPG-Quest-Gegenstand (Quests kommen nicht mit) |
| `Ash_Plan_Ash_Recipe_CopperHammer_Meister` | Bauplan: Kupferhammer (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_CopperHatchet_Meister` | Bauplan: Kupferbeil (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_CopperHoe_Meister` | Bauplan: Kupferhacke (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_CopperKnife_Meister` | Bauplan: Kupfermesser (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_CopperPickaxe_Meister` | Bauplan: Kupferspitzhacke (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_HunterBow_Meister` | Bauplan: Hartholzbogen (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_IronHammer_Meister` | Bauplan: Eisenhammer (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_IronHatchet_Meister` | Bauplan: Metallbeil (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_IronHoe_Meister` | Bauplan: Eisenhacke (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_IronKnife_Meister` | Bauplan: Eisenmesser (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_IronPickaxe_Meister` | Bauplan: Metallspitzhacke (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_IronShovel_Meister` | Bauplan: Schaufel (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_Knife_Meister` | Bauplan: Messer (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_Linen_Body_Meister` | Bauplan: Leinenhemd (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_Linen_Legs_Meister` | Bauplan: Leinenhose (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_SteelHammer_Meister` | Bauplan: Stahlhammer (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_SteelHatchet_Meister` | Bauplan: Stahlbeil (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_SteelHoe_Meister` | Bauplan: Stahlhacke (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_SteelKnife_Meister` | Bauplan: Stahlmesser (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_SteelPickaxe_Meister` | Bauplan: Stahlspitzhacke (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_SteelShovel_Meister` | Bauplan: Stahlschaufel (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Ash_Recipe_SteelSword_Meister` | Bauplan: Stahlschwert (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Character_Mallet_Meister` | Bauplan: Holzhammer (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Character_StoneHatchet_Meister` | Bauplan: Steinbeil (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Character_StonePickaxe_Meister` | Bauplan: Steinspitzhacke (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Character_StoneShovel_Meister` | Bauplan: Steinschaufel (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Character_WoodenClub_Meister` | Bauplan: Holzknüppel (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Character_WoodenSpear_Meister` | Bauplan: Holzspeer (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Equipment_BigClub_Meister` | Bauplan: Riesige Keule (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Equipment_ElegantCutlass_Meister` | Bauplan: Eleganter Säbel (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Equipment_MetalHat_Meister` | Bauplan: Metallhut (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Equipment_MetalJacket_Meister` | Bauplan: Metalljacke (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Equipment_RopeGloves_Meister` | Bauplan: Seilhandschuhe (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Equipment_RopePants_Meister` | Bauplan: Seilhose (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Equipment_RopeShoes_Meister` | Bauplan: Seilschuhe (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Equipment_RoughIronSword_Meister` | Bauplan: Grobes Eisenschwert (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Equipment_WoodenHat_Meister` | Bauplan: Holzhut (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Weapon_Bone_Hammer_Meister` | Bauplan: Knochenhammer (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Weapon_Bone_Polearm_Meister` | Bauplan: Knochen-Stangenwaffe (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Weapon_Bow_Meister` | Bauplan: Bogen (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Weapon_Crossbow_Meister` | Bauplan: Schwere Armbrust (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Weapon_Metal_Axe_Meister` | Bauplan: Metallaxt (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Weapon_Metal_Hammer_Meister` | Bauplan: Metallhammer (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Weapon_Metal_Polearm_Meister` | Bauplan: Metall-Stangenwaffe (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Workbench_MetalSpear_Meister` | Bauplan: Metallspeer (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Plan_Workbench_Sword_Meister` | Bauplan: Krummschwert (meisterhaft) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Tool_StoneHatchet_Gut` | Steinbeil (gut) | Qualitätsstufe (kommt nach dem Gleichstand) |
| `Ash_Build_Stall_Holz` | Holzstall | Stall und Trog (U6 nach UMPS-Züchten) |
| `Ash_Build_Trog` | Futtertrog | Stall und Trog (U6 nach UMPS-Züchten) |
| `Building_AlchemicalCauldron` | Alchemistenkessel | Station entfällt (keine eigenen Rezepte, siehe Abschnitt 4) |
| `Building_MillStone` | Mühlstein | Station entfällt (keine eigenen Rezepte, siehe Abschnitt 4) |
| `Usable_SpoiledMeat` | Verdorbenes Fleisch | Verderben-Ergebnis (Verderben zurück in U6) |

## 2. Rezepte, die wegfallen (gestrichen, Qualität oder ein Gegenstand fehlt)

| Rezept | Grund |
|---|---|
| `AlchemicalCauldron_BlueDrink` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `AlchemicalCauldron_Fertilizer` | braucht Usable_SpoiledMeat |
| `AlchemicalCauldron_Fuel_1` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `AlchemicalCauldron_Fuel_2` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `AlchemicalCauldron_Fuel_3` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `AlchemicalCauldron_RedDrink` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `AlchemicalCauldron_SeaDrink` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ammo_AssaultRifle` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ammo_Blunderbuss` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ammo_GrenadeLauncher` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ammo_Pistol` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ammo_Rifle` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ash_Recipe_Build_RoofWall` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ash_Recipe_Build_Stone_RoofWall` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ash_Recipe_Build_Stone_TopRoof` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ash_Recipe_Build_TopRoof` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ash_Recipe_CopperHammer_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_CopperHammer_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_CopperHatchet_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_CopperHatchet_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_CopperHoe_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_CopperHoe_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_CopperKnife_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_CopperKnife_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_CopperPickaxe_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_CopperPickaxe_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_Forge` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ash_Recipe_HunterBow_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_HunterBow_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronHammer_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronHammer_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronHatchet_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronHatchet_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronHoe_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronHoe_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronKnife_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronKnife_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronPickaxe_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronPickaxe_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronShovel_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_IronShovel_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_Knife_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_Knife_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_Linen_Body_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_Linen_Body_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_Linen_Legs_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_Linen_Legs_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_Stall` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ash_Recipe_Stall_Holz` | braucht Ash_Build_Stall_Holz |
| `Ash_Recipe_SteelHammer_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelHammer_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelHatchet_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelHatchet_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelHoe_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelHoe_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelKnife_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelKnife_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelPickaxe_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelPickaxe_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelShovel_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelShovel_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelSword_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_SteelSword_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Ash_Recipe_Trog` | braucht Ash_Build_Trog |
| `Building_Decoration_Aqua_001` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Building_Decoration_ShovelStand` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Building_Farming_Fence_Gate_002` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Building_Trap_Mine` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Campfire_BurnedCrabMeat` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Campfire_CookedCrabMeat` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Character_BrokenShovel` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Character_BuildingPlan` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Character_Door` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Character_Mallet_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_Mallet_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_StoneHatchet_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_StoneHatchet_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_StonePickaxe_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_StonePickaxe_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_StoneShovel_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_StoneShovel_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_Window` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Character_WoodenClub_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_WoodenClub_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_WoodenSpear_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Character_WoodenSpear_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_Backpack_Backpack` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_BigClub_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_BigClub_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_BlueHat` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_Body` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_DarkLeatherBoots` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_DarkLeatherGloves` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_DarkLeatherPants` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_ElegantCutlass_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_ElegantCutlass_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_Feet` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_GoldHat` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_GoldJacket` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_Hands` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_Head` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_LeatherShoes` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_LightLeatherBoots` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_LightLeatherGloves` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_LightLeatherPants` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_MagicHat_1` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_MagicHat_2` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_MetalHat_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_MetalHat_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_MetalJacket_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_MetalJacket_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_Pants` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_Rapier` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_RareHat` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_RopeGloves_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_RopeGloves_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_RopePants_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_RopePants_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_RopeShoes_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_RopeShoes_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_RoughIronSword_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_RoughIronSword_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_Slippers` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Equipment_WoodenHat_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Equipment_WoodenHat_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Furnace_GoldPlateIngot` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Furnace_IronIngot` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Millstone_CanningSalt` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Millstone_Powder` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Millstone_ShreddedBlueFlowers` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Millstone_ShreddedRedFlowers` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Millstone_StarfishFractions` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Millstone_Sulfur` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Mortal_Powder` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Mortar_CanningSalt` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Mortar_ShreddedBlueFlowers` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Mortar_ShreddedRedFlowers` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Mortar_StarfishFractions` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Mortar_Sulfur` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Quest_BoneDust` | ESRPG-Quest ohne Station (Quests kommen nicht mit) |
| `Quest_BoneMechanism` | ESRPG-Quest ohne Station (Quests kommen nicht mit) |
| `Quest_BoneMechanism_Blueprint` | ESRPG-Quest ohne Station (Quests kommen nicht mit) |
| `Quest_StarfishNecklace` | ESRPG-Quest ohne Station (Quests kommen nicht mit) |
| `Quest_StarfishNecklace_Blueprint` | ESRPG-Quest ohne Station (Quests kommen nicht mit) |
| `Ranged_Blunderbuss` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ranged_Pistol` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ranged_Pistol_Gold` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Ranged_Rifle` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `RepairKitAdvanced` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `ResearchTable_Bookofknowledge` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `ResearchTable_Scrollofknowledge` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Tool_Detonator` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Usable_CookedFish_3` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Usable_CookedFish_4` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Usable_WateringCan` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Weapon_AssaultRifle` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Weapon_Bomb` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Weapon_Bomb_Contact` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Weapon_Bomb_Remote` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Weapon_Bone_Hammer_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Bone_Hammer_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Bone_Polearm_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Bone_Polearm_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Bow_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Bow_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Crossbow_002` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Weapon_Crossbow_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Crossbow_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_GoldBlunderbuss` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Weapon_GrenadeLauncher` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Weapon_Metal_Axe_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Metal_Axe_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Metal_Hammer_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Metal_Hammer_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Metal_Polearm_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Metal_Polearm_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Weapon_Starfish_Axe` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_AlchemicalCauldron` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_Cloth` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_Fridge` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_MetalHatchet` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_MetalHatchet_Gut` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_MetalHatchet_Meister` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_MetalPickaxe` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_MetalPickaxe_Gut` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_MetalPickaxe_Meister` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_MetalSpear_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Workbench_MetalSpear_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Workbench_Millstone` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_Piston` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_Reinforced_Door` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_ResearchTable` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_Shovel` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_Shovel_Gut` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_Shovel_Meister` | in Ash gestrichen (`ash_recipe_info.csv` Unlock = Raus) |
| `Workbench_Sword_Gut` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |
| `Workbench_Sword_Meister` | Qualitätsstufe Gut/Meister (kommt nach dem Gleichstand) |

## 3. Gegenstände, im Spiel nicht erreichbar (ziehen nicht um)

Kein Start-Rezept, kein freischaltbares Rezept, keine Beute und keine Startausrüstung führt zu ihnen. Fast nur ESRPG-Reste.

| ID | Name |
|---|---|
| `Ammo_AssaultRifle` | Sturmgewehr-Magazin |
| `Ammo_Blunderbuss` | Donnerbüchsen-Munition |
| `Ammo_GrenadeLauncher` | Granate |
| `Ammo_Pistol` | Pistolenmunition |
| `Ammo_Rifle` | Gewehrmunition |
| `Ash_Berries_Spoiled` | Verdorbene Beeren |
| `Ash_Bow_Hunter_Gut` | Hartholzbogen (gut) |
| `Ash_Bow_Hunter_Meister` | Hartholzbogen (meisterhaft) |
| `Ash_Build_Forge` | Esse |
| `Ash_Build_RoofWall` | Giebelwand |
| `Ash_Build_Stall` | Scheunenstall |
| `Ash_Build_Stone_RoofWall` | Stein-Giebelwand |
| `Ash_Build_Stone_TopRoof` | Halbes Schindeldach |
| `Ash_Build_TopRoof` | Halbes Strohdach |
| `Ash_Cloth_Linen_Body_Gut` | Leinenhemd (gut) |
| `Ash_Cloth_Linen_Body_Meister` | Leinenhemd (meisterhaft) |
| `Ash_Cloth_Linen_Legs_Gut` | Leinenhose (gut) |
| `Ash_Cloth_Linen_Legs_Meister` | Leinenhose (meisterhaft) |
| `Ash_Knife_Copper_Gut` | Kupfermesser (gut) |
| `Ash_Knife_Copper_Meister` | Kupfermesser (meisterhaft) |
| `Ash_Knife_Gut` | Messer (gut) |
| `Ash_Knife_Iron_Gut` | Eisenmesser (gut) |
| `Ash_Knife_Iron_Meister` | Eisenmesser (meisterhaft) |
| `Ash_Knife_Meister` | Messer (meisterhaft) |
| `Ash_Knife_Steel_Gut` | Stahlmesser (gut) |
| `Ash_Knife_Steel_Meister` | Stahlmesser (meisterhaft) |
| `Ash_Mushroom_Spoiled` | Verdorbene Pilze |
| `Ash_Plan_Workbench_MetalHatchet_Meister` | Bauplan: Metallbeil (meisterhaft) |
| `Ash_Plan_Workbench_MetalPickaxe_Meister` | Bauplan: Metallspitzhacke (meisterhaft) |
| `Ash_Plan_Workbench_Shovel_Meister` | Bauplan: Schaufel (meisterhaft) |
| `Building_Decoration_Aqua_001` | Aquarium |
| `Building_Decoration_ShovelStand` |  |
| `Building_Door` | Holztür |
| `Building_Farming_Fence_Gate_002` | Verziertes Zauntor |
| `Building_Fridge` | Kühlschrank |
| `Building_Reinforced_Door` | Verstärkte Tür |
| `Building_ResearchTable` | Forschungstisch |
| `Building_Trap_Mine` | Landmine |
| `Building_Window` | Fenster |
| `Catched_Chick` | Gefangenes Küken |
| `Component_CanningSalt` | Pökelsalz |
| `Component_Cloth` | Stoff |
| `Component_CrudeSalt` | Rohsalz |
| `Component_Piston` | Kolben |
| `Component_Powder` | Pulver |
| `Component_ShreddedBlueFlowers` | Zerriebene blaue Blüten |
| `Component_ShreddedRedFlowers` | Zerriebene rote Blüten |
| `Component_Starfish` | Seestern |
| `Component_Starfishfractions` | Seestern-Stücke |
| `Equipment_BigClub_Gut` | Riesige Keule (gut) |
| `Equipment_BigClub_Meister` | Riesige Keule (meisterhaft) |
| `Equipment_BlueHat` | Blauer Hut |
| `Equipment_ElegantCutlass_Gut` | Eleganter Säbel (gut) |
| `Equipment_ElegantCutlass_Meister` | Eleganter Säbel (meisterhaft) |
| `Equipment_Hands` | Handschuhe |
| `Equipment_Head` | Hut |
| `Equipment_LeatherShoes` | Lederschuhe |
| `Equipment_MagicHat_1` | Blauer Zauberhut |
| `Equipment_MagicHat_2` | Brauner Zauberhut |
| `Equipment_MetalHat_Gut` | Metallhut (gut) |
| `Equipment_MetalHat_Meister` | Metallhut (meisterhaft) |
| `Equipment_MetalJacket_Gut` | Metalljacke (gut) |
| `Equipment_MetalJacket_Meister` | Metalljacke (meisterhaft) |
| `Equipment_RareHat` | Kapitänshut |
| `Equipment_RopeGloves_Gut` | Seilhandschuhe (gut) |
| `Equipment_RopeGloves_Meister` | Seilhandschuhe (meisterhaft) |
| `Equipment_RopePants_Gut` | Seilhose (gut) |
| `Equipment_RopePants_Meister` | Seilhose (meisterhaft) |
| `Equipment_RopeShoes_Gut` | Seilschuhe (gut) |
| `Equipment_RopeShoes_Meister` | Seilschuhe (meisterhaft) |
| `Equipment_RoughIronSword_Gut` | Grobes Eisenschwert (gut) |
| `Equipment_RoughIronSword_Meister` | Grobes Eisenschwert (meisterhaft) |
| `Equipment_Slippers` | Pantoffeln |
| `Equipment_TShirt` | Hemd |
| `Equipment_WoodenHat_Gut` | Holzhut (gut) |
| `Equipment_WoodenHat_Meister` | Holzhut (meisterhaft) |
| `Quest_BoneDust` | Knochenstaub |
| `Quest_BoneDust_Blueprint` | Bauplan: Knochenstaub |
| `Quest_BoneMechanism_Blueprint` | Bauplan: Knochenmechanismus |
| `Quest_GregKey` | Gregs Schlüssel |
| `Quest_StarfishNecklace` | Seestern-Kette |
| `Quest_StarfishNecklace_Blueprint` | Bauplan: Seestern-Kette |
| `Quest_StonePlate` | Steintafel |
| `Quest_WoodenPlate` | Holztafel |
| `RepairKitAdvanced` | Gutes Reparaturset |
| `Tool_CopperHammer_Gut` | Kupferhammer (gut) |
| `Tool_CopperHammer_Meister` | Kupferhammer (meisterhaft) |
| `Tool_CopperHatchet_Gut` | Kupferbeil (gut) |
| `Tool_CopperHatchet_Meister` | Kupferbeil (meisterhaft) |
| `Tool_CopperHoe_Gut` | Kupferhacke (gut) |
| `Tool_CopperHoe_Meister` | Kupferhacke (meisterhaft) |
| `Tool_CopperPickaxe_Gut` | Kupferspitzhacke (gut) |
| `Tool_CopperPickaxe_Meister` | Kupferspitzhacke (meisterhaft) |
| `Tool_Detonator` | Zünder |
| `Tool_IronHammer_Gut` | Eisenhammer (gut) |
| `Tool_IronHammer_Meister` | Eisenhammer (meisterhaft) |
| `Tool_IronHoe_Gut` | Eisenhacke (gut) |
| `Tool_IronHoe_Meister` | Eisenhacke (meisterhaft) |
| `Tool_Mallet_Gut` | Holzhammer (gut) |
| `Tool_Mallet_Meister` | Holzhammer (meisterhaft) |
| `Tool_MetalHatchet_Gut` | Metallbeil (gut) |
| `Tool_MetalHatchet_Meister` | Metallbeil (meisterhaft) |
| `Tool_MetalPickaxe_Gut` | Metallspitzhacke (gut) |
| `Tool_MetalPickaxe_Meister` | Metallspitzhacke (meisterhaft) |
| `Tool_Shovel_Gut` | Schaufel (gut) |
| `Tool_Shovel_Meister` | Schaufel (meisterhaft) |
| `Tool_SteelHammer_Gut` | Stahlhammer (gut) |
| `Tool_SteelHammer_Meister` | Stahlhammer (meisterhaft) |
| `Tool_SteelHatchet_Gut` | Stahlbeil (gut) |
| `Tool_SteelHatchet_Meister` | Stahlbeil (meisterhaft) |
| `Tool_SteelHoe_Gut` | Stahlhacke (gut) |
| `Tool_SteelHoe_Meister` | Stahlhacke (meisterhaft) |
| `Tool_SteelPickaxe_Gut` | Stahlspitzhacke (gut) |
| `Tool_SteelPickaxe_Meister` | Stahlspitzhacke (meisterhaft) |
| `Tool_SteelShovel_Gut` | Stahlschaufel (gut) |
| `Tool_SteelShovel_Meister` | Stahlschaufel (meisterhaft) |
| `Tool_StoneHatchet_Meister` | Steinbeil (meisterhaft) |
| `Tool_StonePickaxe_Gut` | Steinspitzhacke (gut) |
| `Tool_StonePickaxe_Meister` | Steinspitzhacke (meisterhaft) |
| `Tool_StoneShovel_Gut` | Steinschaufel (gut) |
| `Tool_StoneShovel_Meister` | Steinschaufel (meisterhaft) |
| `Usable_Banana` | Banane |
| `Usable_BurnedCrabMeat` | Verbranntes Krabbenfleisch |
| `Usable_Coconut` | Kokosnuss |
| `Usable_CookedCrabMeat` | Gebratenes Krabbenfleisch |
| `Usable_CookedFish_3` | Gebratener türkiser Fisch |
| `Usable_CookedFish_4` | Gebratener gestreifter Fisch |
| `Usable_Fish_3` | Türkiser Fisch |
| `Usable_Fish_4` | Gestreifter Fisch |
| `Usable_HalfCoconut` | Halbe Kokosnuss |
| `Usable_RawCrabMeat` | Rohes Krabbenfleisch |
| `Usable_Scrollofknowledge` | Schriftrolle des Wissens |
| `Usable_Seadrink` | Meerestrank |
| `Usable_SpoiledCrabMeat` | Verdorbenes Krabbenfleisch |
| `Usable_Spoiledbanana` | Verdorbene Banane |
| `Usable_Spoiledcoconut` | Verdorbene Kokosnuss |
| `Usable_Sugar` | Zucker |
| `Weapon_AssaultRifle` | Sturmgewehr |
| `Weapon_Blunderbuss` | Seemanns-Donnerbüchse |
| `Weapon_Bomb` | Wurfbombe |
| `Weapon_Bomb_Contact` | Kontakt-Wurfbombe |
| `Weapon_Bomb_Remote` | Fernzündbombe |
| `Weapon_Bone_Hammer_Gut` | Knochenhammer (gut) |
| `Weapon_Bone_Hammer_Meister` | Knochenhammer (meisterhaft) |
| `Weapon_Bone_Polearm_Gut` | Knochen-Stangenwaffe (gut) |
| `Weapon_Bone_Polearm_Meister` | Knochen-Stangenwaffe (meisterhaft) |
| `Weapon_Bow_Gut` | Bogen (gut) |
| `Weapon_Bow_Meister` | Bogen (meisterhaft) |
| `Weapon_BrokenShovel` | Kaputte Schaufel |
| `Weapon_Club_001_Gut` | Holzknüppel (gut) |
| `Weapon_Club_001_Meister` | Holzknüppel (meisterhaft) |
| `Weapon_Crossbow_Gut` | Schwere Armbrust (gut) |
| `Weapon_Crossbow_Meister` | Schwere Armbrust (meisterhaft) |
| `Weapon_Devastator` | Verwüster |
| `Weapon_GoldBlunderbuss` | Gold-Donnerbüchse |
| `Weapon_GrenadeLauncher` | Granatwerfer |
| `Weapon_MetalSpear_Gut` | Metallspeer (gut) |
| `Weapon_MetalSpear_Meister` | Metallspeer (meisterhaft) |
| `Weapon_Metal_Axe_Gut` | Metallaxt (gut) |
| `Weapon_Metal_Axe_Meister` | Metallaxt (meisterhaft) |
| `Weapon_Metal_Hammer_Gut` | Metallhammer (gut) |
| `Weapon_Metal_Hammer_Meister` | Metallhammer (meisterhaft) |
| `Weapon_Metal_Polearm_Gut` | Metall-Stangenwaffe (gut) |
| `Weapon_Metal_Polearm_Meister` | Metall-Stangenwaffe (meisterhaft) |
| `Weapon_Pistol` | Seemannspistole |
| `Weapon_Pistol_Gold` | Goldpistole |
| `Weapon_Rifle` | Langgewehr |
| `Weapon_Starfish_Axe` | Seestern-Axt |
| `Weapon_Sword_Gut` | Krummschwert (gut) |
| `Weapon_Sword_Meister` | Krummschwert (meisterhaft) |
| `Weapon_Sword_Steel_Gut` | Stahlschwert (gut) |
| `Weapon_Sword_Steel_Meister` | Stahlschwert (meisterhaft) |
| `Weapon_WoodenSpear_Gut` | Holzspeer (gut) |
| `Weapon_WoodenSpear_Meister` | Holzspeer (meisterhaft) |

## 4. Stationen, die entfallen

- `AlchemicalCauldron`, `ResearchTable`, `Furnace2`: Liste leer, kein Ash-Rezept.
- `MillStone`: sein einziges Rezept steht auch am Mörser (`Mortar/MillStone`), es kommt nur dorthin.
- Stufen `Anvil2`, `Anvil3`, `Campfire2`: gehen in der Tabelle ihrer Station auf (Stufen zurück in U6).
- Rezepte mit mehreren Stationen (`Character/Workbench`, `Campfire/Campfire2/Furnace`): eine Zeile in jeder Tabelle, Stufen ausgenommen.

## 5. Daten und Funktionen, die nicht mitkommen

| Was | Wo in Ash | Wann zurück |
|---|---|---|
| Verderben (25 Gegenstände) | `CanDecay`, `DecayTime`, `DecayItem` | U6 |
| Rezepte lernen über Baupläne | `Ash_Plan_*`, `BP_AshAbility_Plan` | U6 |
| Stationsstufen | Listen `Anvil2/3`, `Furnace2`, `Campfire2` | U6 |
| Qualitätsstufen Gut/Meister | `ash_quality.csv`, Zeilen `_Gut`, `_Meister` | nach dem Gleichstand |
| Rezept-Erfahrung | `Experience` (überall 0) | entfällt |
| Rezept-Name, -Beschreibung, -Symbol | `DT_Blueprints` | entfällt, UMPS zeigt den Gegenstand |
| Kleidungswerte Höchst-Energie, Höchst-Leben | `EquipmentAttributes` `MaxEnergy`, `MaxHealth` | offen, UMPS kennt sie nicht |
| Kleidung anlegen | Jess-Modelle `SkeletalMeshes` | U5 |
| Mehrere Pfeilarten | `Ammo_*`, Ash-Pfeile | U6 (Feinschliff Waffen) |
| Gegenstands-Tags | `ItemTags` (Brennstoff, reparierbar, Haltung) | gehen in Brennstoff-Liste, Reparatur-Tabelle, Halte-Klasse auf |
| Geräusche je Gegenstand | `Sounds` | entfällt, UMPS-Geräusche je Halte-Klasse |
| Ladungen | `MaxCharges`, `Charges` | entfällt |
| Beute von Bäumen, Felsen, Tieren | `DT_LootLists` | U6 (Fällen, Sammeln) |
| Händlerlisten (nur ESRPG-Standard `Default`, `Trader_Multiplayer`, kein Händler auf den Ash-Karten; nur dort: Pökelsalz, Stoff, zerriebene Blüten, Hemd) | `DT_TradeLists` | Dorf-Händler nach dem Gleichstand |
| Stall nach Ash-Regeln | `BP_AshStall_Holz` | U6 nach UMPS-Züchten |
| ESRPG-Modelle und -Symbole | `/Game/EasySurvivalRPG/…` | UMPS-Modell oder Platzhalter, Ersatz in eigenem Durchgang |

## Anhang: Gegenstände, die umziehen, nach Art

Ash_Build 143, Building 72, Ash_Cloth 36, Component 30, Equipment 25, Weapon 21, Tool 19, Usable 18, Ammo 6, Ash_Herb 4, Ash_Knife 4, Ash_Mushroom 3, Ash_Food 3, Ash_Berries 3, Ash_Handle 3, Ash_HealthPotion 2, Ash_Steel 2, Ash_Copper 2, Ash_ClayJug 2, Ash_Wood 2, Ash_StaminaPotion 2, Ash_Bow 2, Ash_Bedroll 1, Ash_Leather 1, Ash_Sinew 1, Ash_Stick 1, Resource 1, Ash_Feather 1, Ash_Resin 1, Ash_Egg 1, Ash_Beeswax 1, Ash_Waterskin 1, Ash_Tea 1, Ash_PlantString 1, Ash_Ore 1, Ash_Bandage 1, Ash_Honey 1, Ash_Bone 1, Ash_Siegelkette 1, RepairKit 1, Ash_HerbalPotion 1, Ash_Iron 1, Ash_Fur 1, Ash_Linen 1, Ash_Water 1, Ash_Straw 1, Ash_Hemp 1, Ash_Wool 1, Ash_Flax 1

## Aus STAND übernommen (09.11.2026)

- **Kapitel U3 vorbereitet und geteilt, ohne Editor (04.11. abends, Auftrag aus „UMPS Pack evaluation“):** [Plan](superpowers/plans/2026-11-05-u3-umrechnung.md), von einem Senior-Agenten gegengeprüft, mit S7even besprochen. **U3a Gegenstände** (2–3 Tage) und **U3b Bauen** (3–4 Tage), je eigener Handtest. Entschieden: Ash-Rohstoffnamen gelten (UMPS-Rohstoffe werden zugeordnet, alle UMPS-Verweise umgestellt), nur Erreichbares zieht um (431 Gegenstände, 430 Rezepte), Englisch, ESRPG-Modelle durch UMPS-Modell oder Platzhalter, Verderben, Baupläne und Stationsstufen zurück in U6, Qualität nach dem Gleichstand. [Liste: was nicht umzieht](analysis/2026-11-05-u3-nicht-umgezogen.md) (`Tools/ash_tables/u3_umfang.py`). Wichtige Funde: Rezept-Zutaten sind `S_InventoryItem`, `GhostMesh` ist eine Klasse, Rezept-Zeilen heißen wie der Gegenstand, vorhandene Skripte (`apply_slice.py`, `setup_hausteile.py`, `gen_build_items.py`, `setup_item_bps.py`, `lager_migrate.py`) werden weiterverwendet. Zuordnung UMPS-Rohstoff → Ash-Rohstoff abgenickt (Aufgabe a1, Pfeil = Holzpfeil). Umbenennungsliste abgenickt ([Tools/ash_tables/u3_umbenennen.csv](../Tools/ash_tables/u3_umbenennen.csv), 201 Zeilen); Mühlstein und Alchemistenkessel entfallen als Stationen. 73 englische Namen abgenickt ([Tools/sprache/u3_namen_en.csv](../Tools/sprache/u3_namen_en.csv)); Holzstall und Futtertrog gehen mit dem Stall nach U6. Ash-Pfade seit U2: Tabellen in `/Game/Ash/Core/Data`, Bauen in `/Game/Ash/Buildings/Blueprints`.
