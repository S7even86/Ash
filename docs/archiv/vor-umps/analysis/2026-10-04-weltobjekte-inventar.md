# Inventar: Weltobjekte, Ressourcen, Interaktion und Mesh-Stand (04.10.2026)

Zweck: Überblick, was sichtbar in der Welt stehen kann, womit der Spieler interagiert, und was davon schon ein realistisches Mesh hat (Regel: keine Low-Poly-ESRPG-Modelle im Spiel).

Legende Status: **getauscht** = realistisches Vendor-Mesh · **Ash-Asset** = eigene Kopie/Tönung auf Vendor-Basis · **ESRPG** = noch Low-Poly · **Vorlage** = nur im ESRPG-Ordner, nicht platziert · **Deko** = ohne Funktion.
Karte „Tal“ = neues Tal (`L_AshValley_Neu2`), „Tests“ = `L_AshTests`. Zahlen aus den Actor-Dateien gezählt.

## 1. Abbaubare Ressourcen

| Ressource | Blueprint | Mesh (Herkunft) | Status | Platziert |
|---|---|---|---|---|
| Eiche (6 Formen) | `BP_AshTree_Oak*` + FT/Instanced | `SM_Oak_Tree_a–f`, Stumpf `SM_Oak_Log_b` (MAE Oak Forest) | getauscht | Tal: 2 am Start + Foliage |
| Fichte grün (3) | `BP_AshTree_Spruce{,_02,_03}` | `SM_AshTree_Spruce_Gruen*` (eigene MGE-Kopie, `MI_Ash_Fichte_Blatt`), Stumpf MGE | Ash-Asset | Tal: 3 + Foliage |
| Fichte Brushify (3) | `BP_AshTree_Fir_01–03` | `S_Spruce_01–03` (Brushify) | getauscht | Tal-Foliage |
| Kiefer (3) | `BP_AshTree_Pine_01–03` | `S_Pine_01–03` (Brushify) | getauscht | Tal-Foliage |
| Buche (4) | `BP_AshTree_Beech_01–04` | `SM_EuropeanBeech_*` (Quixel), Stumpf MAE | getauscht | Tal-Foliage |
| Stein | `BP_AshMine_Stone_01/02` | MAE `SM_Large_Rock_a` / Brushify `S_FantasyRock_02` | getauscht | Tal: 31 + 19 |
| Kupfer | `BP_AshMine_Copper` | `SM_AshRock_Copper` (MAE-Fels, Tönung `MI_Ash_Fels_Kupfer`) | Ash-Asset | Tal: 14, Tests: 1 |
| Eisen | `BP_AshMine_Iron` (neu 04.10.) | `SM_AshRock_Iron` (Brushify-Fels, Tönung `MI_Ash_Fels_Eisen`) | Ash-Asset | Tal: 10 |
| Lehm | `BP_AshCollectable_Clay` | `SM_AshClay` (MAE `SM_Small_Rock_c`, `MI_Ash_Lehm`) | Ash-Asset | Tal: 19 (Ufer, Teich, Start) |
| Beeren | `BP_AshCollectable_Berry` + FT | `Blackberry_08` (PN Wild Berries) – vorher ESRPG-Paprika | getauscht | Tal: 6 + ~900 Foliage |
| Moos | `BP_AshCollectable_Herb_Moss` + FT | MGE `SM_MattedPratia_00` | getauscht | Tal: 4 + Foliage |
| Brennnessel | `…_Herb_Nettle` + FT | MGE `SM_KidneyWeed_V4` (botanisch keine Nessel) | getauscht | Tal: 5 + Foliage |
| Schafgarbe | `…_Herb_Yarrow` + FT | MGE `SM_WhiteEverlasting_00` | getauscht | Tal: 5 + Foliage |
| Büsche S/M/L (Stöcke, Fasern) | `BP_AshCollectable_Bush_S/M/L` + FT | Brushify `S_GenericBush_*` | getauscht | Tal: ~9.350 |
| Grasbüschel (Fasern) | `BP_/FT_AshCollectable_Grass_A/B` | MGE `SM_ThatchingGrass00_V2/V10` | getauscht, **nicht committet** | Tal-Foliage (68 Dateien) |
| Kadaver | `Ash/Items/BP_AshCarcass` | kein eigenes Mesh, erbt vermutlich ESRPG-Sack (ungeprüft) | **ESRPG** | Tests, alte Karte; Tal: 0 |
| Sand | ESRPG `BP_Collectable_Sand` | ESRPG `SM_SandItem_002` | Vorlage | nirgends |
| Äste/Bodensteine | ESRPG `FT_Branch_*`, `FT_Ground_Stone_*` | ESRPG | Vorlage | nirgends |
| Pilze, Schilf | – | – | fehlt | – |
| Totholz, Felsen, Farn, Nieswurz, Winterbeere, Wegerich | `Ash/World/Regions/Valley/FT_Tal_*` (MAE/Brushify) | – | Deko, nicht erntbar | Tal |

Hinweis Erz: Kupfer und Eisen sind derzeit eingefärbte Steine. Offene Empfehlung (`docs/archiv/vor-umps/analysis/2026-10-04-kaufempfehlung-abbau-steine.md`, untracked): eigenes Erzadern-Material, alternativ Everflame „Mineable Rocks“.

## 2. Interaktionsobjekte und nutzbare Gegenstände

### 2a. Im Spiel platziert

| Objekt | Blueprint | Mesh (Herkunft) | Status | Platziert |
|---|---|---|---|---|
| Lagerfeuer | `Ash/Items/BP_AshCampfire` (ESRPG-Kind, Feuerschaden) | ESRPG `SM_Campfire_001` | **ESRPG** | Tal: Start + Banditenlager; Tests |
| Werkbank | ESRPG `BP_Building_Workbench` | ESRPG `SM_/SK_WorkingBench_001` | **ESRPG** | Tal: Start (1); Tests |
| Truhe (Anführerzelt) | ESRPG `BP_Container_Crate1` | ESRPG (vermutlich `SM_Crate_00x`, ungeprüft) | **ESRPG** | Tal: 1; Tests: 5 |
| Teich | ESRPG `BP_WaterPlane` | Material Brushify `MI_Forest_Inst` | ESRPG-Logik, Optik ok | Tal |
| Dorfbrunnen | Brushify `S_StoneWell_01` (Static Mesh) | Brushify | getauscht, **ohne Funktion** | Tal Dorfplatz |
| Laternen | Brushify `BP_LampPost` | Brushify | getauscht (nur Licht) | Tal Dorf (4) |
| Schmiede-Ofen, Schleifstein | Brushify `S_Furnace`, `S_GrindWheel` | Brushify | Deko, keine Station | Tal Dorf |
| Wegweiser | Brushify `S_SignPost_01` | Brushify | Deko | Tal (7) |
| Palisade, Tor, Türme, Zelte | Brushify `S_Fort`, `S_Wall_01`, `S_Tower_01`, `S_Tent_01/02` | Brushify | getauscht (statt ESRPG-Spike-Wall) | Tal Banditenlager |
| Lagerkram (Fass, Kiste, Sack, Gerbrahmen, Zielscheibe, Topf, Waffen) | Brushify-Props | Brushify | Deko | Tal Banditenlager |
| Felder | UltimateFarming `SM_Wheat_E`, `SM_Potato_C`, `SM_Cabbage_C`; Windmills-Zaun | Vendor | Deko, nicht erntbar | Tal West/Hof |
| Banditenlager-Spawner | `Ash/Systems/Combat/BP_AshBanditCamp` | ohne Mesh | Ash-Asset | Tal (1) |
| Bausperre Dorf, Kartenvolumen, Quest-Updater | ESRPG-Volumes | unsichtbar | ok | Tal |
| Loot-Beutel nach Tod | ESRPG `BP_LootContainer` | ESRPG `SM_InventorySack_001` | **ESRPG** | zur Laufzeit |

### 2b. Nur auf der Testkarte

| Objekt | Blueprint | Mesh | Status |
|---|---|---|---|
| Mörser (Pflichtstation laut Spec) | ESRPG `BP_Building_Mortar` | ESRPG `SM_Mortar_001` | **ESRPG** |
| Brunnen nutzbar | ESRPG `BP_Well` | ESRPG `SM_Well_001` | **ESRPG** |
| Bett | `Ash/Items/BP_AshBed` | ESRPG `SM_Bed_001` | **ESRPG** |
| Schlafrolle | `Ash/Items/BP_AshBedroll` | ESRPG `SM_Carpet_003` | **ESRPG** |
| Stehfackel | ESRPG `BP_Building_StandingTorch` | ESRPG `SM_Standing_Torch_001` | **ESRPG** |

### 2c. Nur Vorlage (ESRPG-Ordner, nichts platziert)

Totem (`BP_Building_Totem`, soll Flagge werden), Regenfass/Wasserspeicher, Schmelzofen, Kessel, Truhen, Tür/Fenster/Schloss, Kühlschrank, Forschungstisch, Mühlstein, Pressfass, Kompost, Übungspuppe, Farming (Beete, Ställe, Zaun), Fallen (Bärenfalle, Mine), Angelplatz, Spike-Wall. Dazu Vendor-Türen (MH Vol2, Modular Town) und Boote (LakeTown) – vorhanden, nicht platziert.

**Spielerbau:** Das komplette ESRPG-Bauset (Holz/Stein: Fundament, Wand, Tür, Dach, Treppe, Zaun + Chaos-Varianten) ist Low-Poly. `DT_BuildingObjects` unverändert außer Bett, Lagerfeuer, Schlafrolle. Ersatz erst P1 (MH Vol2 oder Hivemind).

## 3. Waffen und Werkzeuge in der Hand

| Objekt | Mesh | Status |
|---|---|---|
| Axt, Beil, Spitzhacke, Schwert, Speer, Bogen, Fackel, Angel, Messer | ESRPG `SM_Axe_*`, `SM_Pickaxe_*`, `SM_Sword_001–003`, `SM_Bow_001`, `SM_Torch_001`, `SM_FishingRod_001` … | **alle ESRPG**; `DT_Items` hat 0 Vendor-Verweise |
| Banditen-Waffen | ESRPG `Weapon_Sword` / `Weapon_Bow` | **ESRPG** |

Ungenutzt im Vendor-Ordner: `Weapon_Pack` (Free Fantasy Weapon Sample), `BasicPickaxe`, `DarkFantasyPack_01` (Schwerter, Lizenz prüfen), `Dungeon` (Schwerter, Speer). Axt, Bogen, Spitzhacke und Angel fehlen in den Lager-Packs.

## 4. Bereits getauscht (Zusammenfassung)

| Bereich | Alt (ESRPG) | Neu | Beleg |
|---|---|---|---|
| Kupfer, Eisen, Lehm, Beeren | Erzfelsen, Paprika | MAE-/Brushify-Felsen mit Tönung, PN-Brombeere | Commit `d438f0bb0` (04.10.) |
| Bäume (17 Arten) | – | MAE-Eiche, MGE-Fichte (eigen), Brushify-Kiefer/-Fichte, Quixel-Buche | Commits `5bf4e31e1`, `be1d28db7` |
| Büsche, Grasbüschel | – | Brushify-Büsche, MGE-Gras | `be1d28db7`, untracked |
| Banditenlager | Spike-Wall | Brushify Fort, Mauer, Türme, Zelte, Props | `populate_new_valley.py` |
| Banditen | Jess | Fantasy_Pack `SK_Warrior`, `SK_Fantasy_Barbarian_Full`, `SK_Knight_Full` | Paket 7b |
| Spieler | Jess | MetaHuman `MH_Ash_M` | Paket 3 |
| Wolf | – | Animal Variety Pack (noch ohne KI im Tal) | Lager-Migration |
| Dorf, Höfe, Mühlen, Ruine | – | Medieval Houses Vol 2, Brushify, Watermills, Windmills, UltimateFarming, Lost Ruins Kit | Deko |
| Megaplants | – | **nicht** in Ash (Skeletal Meshes) | megaplants-abgleich.md |

## 5. Noch zu tauschen (ESRPG sichtbar im Spiel)

Priorität nach Sichtbarkeit im Slice:
1. **Lagerfeuer** (Start + Banditenlager) – Kandidat: Brushify Campfire-Props oder MGE `Megascans` Feuerstelle + eigenes Niagara.
2. **Werkbank** (Start) – Kandidat: Brushify `S_Workbench`/Tisch-Props, MH Vol2 Werkstatt-Props (prüfen).
3. **Truhe** (Anführerzelt) – Kandidat: MGE `OldWoodenChest`, Brushify Crate.
4. **Bett, Schlafrolle, Mörser, Brunnen nutzbar, Stehfackel** – sobald sie ins Tal kommen (Brunnen: Funktion auf Brushify `S_StoneWell_01` legen).
5. **Kadaver** – Tier-Mesh des Wolfs statt Sack.
6. **Loot-Beutel** – kleiner Beutel/Sack aus Brushify oder MGE `JuteJug`.
7. **Alle Hand-Werkzeuge und Waffen** – `Weapon_Pack` prüfen; Axt, Spitzhacke, Bogen, Angel müssen gekauft oder gefunden werden.
8. **Bauset** – P1.

## 6. Fehlt noch ganz (Konzept/Slice-Spec)

| Fehlt | Verlangt in |
|---|---|
| Flagge statt Totem | Spec v2 Z. 54/160, Konzept Z. 743 |
| ~~Trinken am Fluss, Schwimmen~~ **gebaut 04.10.** (147 Fluss-Paare + Teich, Krug füllen, Nässe, Kälte, Ausdauer) | Handtest `docs/tests/week-07-wasser-checkliste.md` |
| Regenfass | Wetter-Fragenkatalog C6 |
| Wegstein im Dorf | Konzept Z. 1554 |
| Siegel `BP_AshSeal`, Mana-Quellen | Spec v2 Z. 96/130 |
| Bett/Schlafplatz im Tal (Respawn), Mörser im Tal | Spec v2 Z. 143/160 |
| NPC-Stationen (Händler, Wirt, Heiler, Auftraggeber) | Spec v2 Z. 159 |
| Journal-Notiz/Pergament als Weltobjekt | Spec v2 Z. 194 |
| Pilze, Schilf, Sand am Ufer | Wasser-Plan Task 8 |
| Angelplatz (zurückgestellt 04.10., erst Spike), Fallen, nutzbare Felder | Konzept §15–17 |

**Ungeprüft:** Mesh der `BP_Container_Crate1`, Mesh-Erbe des Kadavers, ein einzelnes `SM_Pepper_Stage` in `L_AshTests.umap` (alter Beeren-Rest).
**Doku-Widerspruch:** `2026-10-04-autonomer-block.md:89` nennt noch ESRPG-Erzfelsen für Kupfer/Eisen (durch `d438f0bb0` überholt); `offene-punkte.md:78` nennt das ESRPG-Lagerfeuer als „echt“, der Commit `d438` zählt es nicht zu den Rest-ESRPG-Objekten.
