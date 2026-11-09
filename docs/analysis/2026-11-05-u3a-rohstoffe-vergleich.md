# U3a: Rohstoffe UMPS gegen Ash

Erzeugt von `Tools/ash_tables/u3_rohstoffe_vergleich.py` ohne Editor, aus den CSV-Exporten (`H:/ASH/Saved/u3`) und einer Byte-Suche in den Assets. Anlass: Handtest p3 („keinen Stein gefunden“, Wunsch: erst alle Rohstoffe vergleichen).

## 1. UMPS-Rohstoffe und ihr Ash-Ersatz

„Alte ID noch in“: Dort steht die UMPS-ID noch als Text, meist als Knoten-Wert im Graphen oder als Zeile in Spawner-, Händler- und Missionstabellen. U3a hat nur Klassen-Standardwerte umgestellt. Dort gibt die Welt also weiter den UMPS-Gegenstand aus.

| UMPS-ID | UMPS-Name | UMPS-Symbol | Quelle in der Welt (Anzahl auf L_AshWorld) | Ersatz Ash | Ash-Symbol | Alte ID noch in |
|---|---|---|---|---|---|---|
| `Wood` | Wood | T_WoodIcon_UI | Baumstamm, Rinde, Bäume (Log 9, Bark 72, BarkSnow 8) | `Ash_Wood` Wood | T_AshIcon_Component_Wood | BPC_ItemRefinery, BP_Campfire, BP_Furnace, DT_Missions, DT_ShopList |
| `WoodenStick` | Wooden Stick | T_WoodenSticks | Spawner | `Ash_Stick` Stick | T_AshIcon_Ash_Stick | BP_Recycler, DT_Crafting_Player, DT_ItemSpawner_Common, DT_ItemSpawner_LootBox |
| `WoodenPlank` | Wooden Plank | T_WoodenPlanks | Spawner, Händler | `Ash_Plank` Plank | T_AshIcon_Component_Plank | BP_Recycler, DT_Crafting_Player, DT_ItemSpawner_Common, DT_ItemSpawner_LootBox, DT_ShopList |
| `Stone` | Stone | T_StoneIcon_UI | Steine, Schneesteine, Felsen (Stones 34, SnowStones 4) | `Ash_Stone` Stone | T_AshIcon_Component_Stone | DT_Missions, DT_ShopList |
| `Cloth` | Cloth | T_Cloth | Kraut, Äste (Herb 28, Sticks 52, SticksSnow 18) | `Ash_Fiber` Fiber | T_AshIcon_Component_Fiber | BP_Campfire, BP_Enemy_Zombie, BP_Recycler, DT_ItemSpawner_Common, DT_ItemSpawner_LootBox, DT_ItemSpawner_ToolBox, DT_Missions, DT_ShopList |
| `Leather` | Leather | T_Leather | Rezepte | `Ash_Leather` Leather | T_AshIcon_Ash_Leather | – |
| `PurpleBerries` | Purple Berries | T_Berries | Beerenstrauch (PurpleBerryBush 15) | `Ash_Berries` Wild Berries | T_AshIcon_Ash_Berries | – |
| `BrownMushroom` | Brown Mushroom | T_BrownMushroom | brauner Pilz (BrownMushroom 13) | `Ash_Mushroom_Porcini` Porcini | T_AshIcon_Ash_Mushroom_Porcini | – |
| `RedMushroom` | Red Mushroom | T_RedMushroom | roter Pilz (RedMushroom 6) | `Ash_Mushroom_FlyAgaric` Fly Agaric | T_AshIcon_Ash_Mushroom_FlyAgaric | – |
| `WaterBottle` | WaterBottle | T_Bottle | Spawner | `Ash_GlassBottle` Glass Bottle | T_AshIcon_Usable_WaterJar | DT_ItemSpawner_Common, DT_ItemSpawner_Food |
| `Fish` | Raw Blue Fish | T_Fish | Angeln | `Ash_Fish_Blue` Blue Fish | T_AshIcon_Usable_Fish_1 | – |
| `RawPork` | Raw Pork | T_Pork | Wildschwein | `Ash_Meat_Raw` Raw Meat | T_AshIcon_Usable_RawMeat | BPC_ItemRefinery, BP_Animal_Boar |
| `RawChickenMeat` | Raw Chicken Meat | T_Chicken | Huhn | `Ash_Meat_Raw` Raw Meat | T_AshIcon_Usable_RawMeat | BPC_ItemRefinery, BP_Animal_Chicken |
| `CookedPork` | Cooked Pork | T_CookedPork | Feuer | `Ash_Meat_Cooked` Cooked Meat | T_AshIcon_Usable_CookedMeat | BPC_ItemRefinery |
| `CookedChickenMeat` | Cooked Chicken Meat | T_CookedChicken | Feuer | `Ash_Meat_Cooked` Cooked Meat | T_AshIcon_Usable_CookedMeat | BPC_ItemRefinery |
| `BurntPork` | Burnt Pork | T_BurntPork | Feuer | `Ash_Meat_Burned` Burned Meat | T_AshIcon_Usable_BurnedMeat | – |
| `BurntChickenMeat` | Burnt Chicken Meat | T_BurntChicken | Feuer | `Ash_Meat_Burned` Burned Meat | T_AshIcon_Usable_BurnedMeat | – |
| `CookedFish` | Cooked Blue Fish | T_CookedFish | Feuer | `Ash_Fish_Blue_Cooked` Cooked Blue Fish | T_AshIcon_Usable_CookedFish_1 | – |
| `Arrow` | Arrow | T_Arrow | Spawner, Rezepte | `Ash_Arrow_Wood` Wooden Arrow | T_AshIcon_Ammo_Arrow_Wood | BP_Holster_ArrowQuiver, BP_Projectile_Arrow, BP_Recycler, DT_Crafting_Player, DT_Crafting_Workbench, DT_ItemSpawner_Ammo, DT_ItemSpawner_Common, DT_ItemSpawner_LootBox, DT_ShopList |
| `Bandage` | Bandage | T_Bandage | Spawner, Start | `Ash_Bandage` Bandage | T_AshIcon_Ash_Bandage | BP_AI_HumanRanged, BP_Recycler, DT_Crafting_Player, DT_Missions, DT_ShopList |
| `Potion` | Healing Potion | T_Potion | Spawner | `Ash_HerbalPotion_1` Herbal Drink | T_AshIcon_Usable_HerbalDrink | – |
| `Nails` | Nails | T_Nails | Spawner, UMPS-Bau | fällt weg | – | BP_Recycler, DT_Crafting_Building, DT_Crafting_Repair, DT_Crafting_Workbench, DT_ItemSpawner_Common, DT_ItemSpawner_LootBox |
| `MetalScrap` | Scrap Metal | T_MetalScrap | Spawner, UMPS-Bau, Fässer, Schilder | fällt weg | – | BP_Environmental_Barrel, BP_Environmental_RoadSign_01, BP_Environmental_RoadSign_02, BP_Recycler, DT_Crafting_Building, DT_Crafting_Player, DT_Crafting_Repair, DT_Crafting_Workbench, DT_ItemSpawner_Common, DT_ItemSpawner_LootBox, DT_ItemSpawner_ToolBox, DT_Missions |

## 2. Ash-Rohstoffe ohne UMPS-Gegenstück

Sie stehen in `DT_ItemData` und in Rezepten, aber nichts in der UMPS-Welt gibt sie aus. Im Spiel gibt es sie nur über Herstellen oder die Testplätze. Quellen bringt U6a (Sammeln, Bäume, Erze, Tiere).

| Ash-ID | Name | Symbol |
|---|---|---|
| `Ash_Wheat` | Wheat | T_Wheat |
| `Ash_Beeswax` | Beeswax | T_AshIcon_Ash_Beeswax |
| `Ash_Bone` | Bone | T_AshIcon_Ash_Bone |
| `Ash_Copper_Ingot` | Copper Ingot | T_AshIcon_Ash_Copper_Ingot |
| `Ash_Copper_Lump` | Copper Lump | T_AshIcon_Ash_Copper_Lump |
| `Ash_Feather` | Feather | T_AshIcon_Ash_Feather |
| `Ash_Flax` | Flax | T_AshIcon_Ash_Flax |
| `Ash_Fur` | Hide | T_AshIcon_Ash_Fur |
| `Ash_Hemp` | Hemp | T_AshIcon_Ash_Hemp |
| `Ash_Herb_Aconite` | Monkshood | T_AshIcon_Ash_Herb_Aconite |
| `Ash_Herb_Moss` | Moss | T_AshIcon_Ash_Herb_Moss |
| `Ash_Herb_Nettle` | Nettle | T_AshIcon_Ash_Herb_Nettle |
| `Ash_Herb_Yarrow` | Yarrow | T_AshIcon_Ash_Herb_Yarrow |
| `Ash_Iron_Lump` | Iron Lump | T_AshIcon_Ash_Iron_Lump |
| `Ash_Linen` | Linen | T_AshIcon_Ash_Linen |
| `Ash_Ore_Copper` | Copper Ore | T_AshIcon_Ash_Ore_Copper |
| `Ash_PlantString` | Plant Cord | T_AshIcon_Ash_PlantString |
| `Ash_Resin` | Resin | T_AshIcon_Ash_Resin |
| `Ash_Sinew` | Sinew | T_AshIcon_Ash_Sinew |
| `Ash_Steel_Ingot` | Steel Ingot | T_AshIcon_Ash_Steel_Ingot |
| `Ash_Steel_Lump` | Steel Lump | T_AshIcon_Ash_Steel_Lump |
| `Ash_Straw` | Straw | T_AshIcon_Ash_Straw |
| `Ash_Wood_Ash` | Ash Wood | T_AshIcon_Ash_Wood_Ash |
| `Ash_Wood_Oak` | Oak Wood | T_AshIcon_Ash_Wood_Oak |
| `Ash_Wool` | Wool | T_AshIcon_Ash_Wool |
| `Ash_Flower_Blue` | Blue Flowers | T_WoodIcon_UI |
| `Ash_Clay` | Clay | T_AshIcon_Component_Clay |
| `Ash_Charcoal` | Charcoal | T_AshIcon_Component_Coal |
| `Ash_Fertilizer` | Fertilizer | T_AshIcon_Component_Fertilizer |
| `Ash_Flint` | Flint | T_AshIcon_Component_Flint |
| `Ash_Fuel` | Fuel | T_WoodIcon_UI |
| `Ash_Glass` | Glass | T_AshIcon_Component_Glass |
| `Ash_Gold_Ingot` | Gold Ingot | T_WoodIcon_UI |
| `Ash_Gold_Plate` | Gold Plate | T_WoodIcon_UI |
| `Ash_HerbalBase` | Herbal Base | T_WoodIcon_UI |
| `Ash_Iron_Ingot` | Iron Ingot | T_AshIcon_Component_IronIngot |
| `Ash_Ore_Iron` | Iron Ore | T_AshIcon_Component_IronOre |
| `Ash_PalmLeaf` | Palm Leaf | T_WoodIcon_UI |
| `Ash_Flower_Red` | Red Flowers | T_WoodIcon_UI |
| `Ash_Sand` | Sand | T_AshIcon_Component_Sand |
| `Ash_Corn_Shredded` | Shredded Corn | T_AshIcon_Component_ShreddedCorn |
| `Ash_Sulfur` | Sulfur | T_WoodIcon_UI |
| `Ash_Egg` | Egg | T_AshIcon_Usable_Egg |

## 3. Befunde aus dem Handtest und Fix als Schrittliste

**p5 Bogen erkennt die Munition nicht.** Der Bogen sucht richtig nach `Ash_Arrow_Wood`, das hat U3a im Klassen-Standardwert umgestellt. Der Köcher `BP_Holster_ArrowQuiver` (zwei Knoten) und das Geschoss `BP_Projectile_Arrow` (ein Knoten, das Aufsammeln geschossener Pfeile) nennen aber im Graphen fest die alte ID `Arrow`. U3a hat nur Standardwerte umgestellt, keine Knoten-Werte. Das prüfen die Schritte 1 und 2, bevor etwas geändert wird.

**p3 kein Stein gefunden.** Die Stein-Klasse gibt `Ash_Stone` aus. Auf `L_AshWorld` stehen etwa 34 `BP_Harvestable_Environment_Stones`, aber nicht bei den Testplätzen. Daneben gibt die Welt an vielen Stellen weiter UMPS-Gegenstände aus (Tabelle 1, Spalte „Alte ID noch in“): Lagerfeuer und Ofen (Brennstoff `Wood`), Veredeln (`RawPork` → `CookedPork`), Wildschwein und Huhn, Zombie, Spawner, Händler und Missionen.

Schritte im Editor (Freigabe S7even 05.11.: „lass U3 den Fix jetzt bauen“). Korrektur zur ersten Fassung: Spawner und Händler hat U3a schon umgestellt. Die alte ID steht dort nur noch als Zeilenname, das stört nicht. Offen ist von den Tabellen nur `DT_Missions`.
1. Bogen: `u3_fix_knoten.py --nur-bogen --trocken` listet die Knoten-Werte `Arrow` in Köcher und Geschoss. Danach ohne `--trocken` setzen, kompilieren, speichern. **10 bis 20 Minuten.**
2. Übrige Blueprints: `u3_fix_knoten.py --trocken` für Lagerfeuer, Ofen, Veredeln (`BPC_ItemRefinery`), Wildschwein, Huhn, Zombie, Fernkämpfer, Weizen- und Karottenfeld. Die Liste prüfen, ob jeder Fund eine Gegenstands-ID ist (nicht etwa ein Oberflächen-Name „Wood“). Danach ohne `--trocken`. Geprüft werden Knoten-Werte und alle Variablen, auch geerbte. **Etwa 45 Minuten.**
3. Missionen: `u3_missionen.py --trocken`, dann ohne. Einfüllen, neu exportieren, vergleichen, nur bei Gleichheit speichern. **15 Minuten.**
4. Steine: `u3_steine.py` setzt zwei `BP_Harvestable_Environment_Stones` an Platz 2 auf `L_AshWorld` und öffnet die Karte, wenn nichts Ungespeichertes offen ist. **10 Minuten.**
5. Prüfung: `vergleich_umps_ash.py` neu laufen lassen. „Noch in“ nennt bei den Rohstoffen nur noch `BP_Recycler` und die Schrott-Teile (`Nails`, `MetalScrap`). Diese fallen mit dem UMPS-Bau weg, dafür gibt es eine Löschfrage an S7even. Dazu ein kurzes Play-Stück: Bogen schießen, Stein aufheben.

Zusammen etwa 1 Stunde 30 Minuten.

## Aus STAND übernommen (09.11.2026)

- **U3a-Fix nach Handtest p3/p5 (05.11. nachmittags, H:\ASH e3264ca, 0ea92f9, gepusht):** Köcher und Pfeil-Geschoss suchten im Graphen noch fest `Arrow` (U3a hatte nur Standardwerte umgestellt). Jetzt `Ash_Arrow_Wood`. Lagerfeuer, Ofen, Veredeln, Beute von Wildschwein, Huhn, Zombie und Fernkämpfer, Missionsziele auf Ash-IDs, zwei Steine an Platz 2 auf `L_AshWorld`. Huhn und Schwein braten beide zu Raw Meat (10 s). Nachprüfen: p3b, p5b, p12, p13 auf der Handtest-Seite. Zwei Editor-Abstürze durch meine Skripte (veraltete Bauteil-Vorlage nach Kompilieren, fester PNG-Exporter), beide behoben. [Vergleich Rohstoffe](analysis/2026-11-05-u3a-rohstoffe-vergleich.md). **Wartet auf S7even:** Urteile auf der [Vergleichsseite UMPS gegen Ash](https://claude.ai/artifact/X3nra3wCHsEGUZz4CtH96X) (99 UMPS-Gegenstände, 42 Ash-Rohstoffe ohne Quelle; 32 Ash-Gegenstände tragen noch UMPS- oder Holz-Platzhalter-Symbol). Löschliste: `Nails`, `MetalScrap`.
