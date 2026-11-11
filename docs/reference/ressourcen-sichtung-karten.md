# Ressourcen-Sichtung: Nummern auf den Lager-Karten (16.10.2026, zweite Runde)

Karten im Lager: `/Game/Sichtung/L_Sichtung_7_Holz` und `/Game/Sichtung/L_Sichtung_8_Stein` (gebaut mit `Tools/lager_ressourcen_karte.py`,
Pack-Liste `Tools/archiv-altes-ash/ressourcen_sichtung_packs.json`, diese Liste aus `Tools/archiv-altes-ash/ressourcen_sichtung_liste.py`). Neue Packs stehen hinten (Name beginnt mit NEU),
die alten Nummern sind gleich geblieben.

**Spalten (alles im Lager gemessen):** Nanite-Dr. = echtes Nanite-Netz; LOD0-Dr. = Ersatzmodell bzw. Modell ohne Nanite; Mat. = Material-Plätze
(ohne Nanite je ein Zeichenaufruf); Textur = größte Textur in Pixeln; Kollision ja = eigene einfache Kollision, Netz = Kollision aus dem Modell selbst,
fehlt = für einen Abbau-Blueprint nachrüsten.

**Foliage-Urteil:** ✔✔ Nanite bis 200 000 Dreiecke bzw. ohne Nanite ab 3 LODs und bis 20 000; ✔ Nanite bis 1 Mio. bzw. 2 LODs und bis 50 000,
oder 8K-Texturen/viele Materialien; ⚠ Nanite über 1 Mio.; ✘ ohne Nanite mit zu wenigen LODs (vor Foliage Nanite einschalten).

## Holz (181 Modelle)

### Packs im Überblick

| Pack | Nummern | Foliage ✔✔ | Kollision vorhanden | 8K-Texturen |
|---|---|---|---|---|
| European Beech (Quixel) | 1–18 | 0/18 | 18/18 | 18 |
| MAE Oak Forest | 19–30 | 6/12 | 11/12 | 0 |
| MGE Fichtenwald (Project Nature) | 31–44 | 7/14 | 14/14 | 0 |
| MGE Megascans Totholz | 45–73 | 29/29 | 22/29 | 0 |
| Brushify | 74–87 | 9/14 | 14/14 | 0 |
| Kite Demo | 88–92 | 0/5 | 5/5 | 2 |
| Ruined Crypt | 93–106 | 11/14 | 14/14 | 0 |
| LakeTown | 107–109 | 3/3 | 3/3 | 0 |
| Modular Lost Ruins Kit | 110–114 | 5/5 | 5/5 | 0 |
| NEU Post Apocalyptic District Bäume (Platte F, Lizenz ?) | 115–120 | 3/6 | 6/6 | 0 |
| NEU Abandoned Hut Holz (Platte F, Lizenz ?) | 121–128 | 7/8 | 8/8 | 0 |
| NEU MGE Asthaufen | 129–129 | 1/1 | 0/1 | 0 |
| NEU Buche Setzlinge (Quixel) | 130–133 | 0/4 | 4/4 | 4 |
| NEU Black Cherry Broken Trunks | 134–137 | 2/4 | 4/4 | 2 |
| NEU Black Cherry Brennholz | 138–143 | 4/6 | 6/6 | 0 |
| NEU Stump Scanned | 144–153 | 10/10 | 10/10 | 0 |
| NEU Forest Path Stümpfe + Äste (Megascans) | 154–164 | 0/11 | 11/11 | 11 |
| NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | 165–181 | 0/17 | 0/17 | 0 |

### Alle Nummern

| Nr | Pack | Modell | Nanite | Nanite-Dr. | LODs | LOD0-Dr. | Mat. | Textur | Kollision | Höhe cm | Foliage |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | European Beech (Quixel) | SM_EuropeanBeech_Field_01_PP | ja | 3.039.796 | 7 | 972.734 | 5 | 8.192 | ja | 2392 | ⚠ |
| 2 | European Beech (Quixel) | SM_EuropeanBeech_Forest_01_PP | ja | 1.768.316 | 7 | 442.079 | 5 | 8.192 | ja | 4847 | ⚠ |
| 3 | European Beech (Quixel) | SM_EuropeanBeech_Forest_02_PP | ja | 2.203.124 | 7 | 550.781 | 5 | 8.192 | ja | 4489 | ⚠ |
| 4 | European Beech (Quixel) | SM_EuropeanBeech_Forest_03_PP | ja | 1.600.389 | 7 | 400.096 | 4 | 8.192 | ja | 3280 | ⚠ |
| 5 | European Beech (Quixel) | SM_EuropeanBeech_Forest_04_PP | ja | 1.077.713 | 7 | 269.428 | 5 | 8.192 | ja | 3173 | ⚠ |
| 6 | European Beech (Quixel) | SM_EuropeanBeech_Forest_05_PP | ja | 477.606 | 7 | 119.401 | 5 | 8.192 | ja | 2530 | ✔ |
| 7 | European Beech (Quixel) | SM_EuropeanBeech_Forest_06_PP | ja | 365.887 | 7 | 91.471 | 5 | 8.192 | ja | 1532 | ✔ |
| 8 | European Beech (Quixel) | SM_EuropeanBeech_Forest_07_PP | ja | 335.530 | 7 | 83.881 | 4 | 8.192 | ja | 1431 | ✔ |
| 9 | European Beech (Quixel) | SM_EuropeanBeech_Forest_08_PP | ja | 167.321 | 7 | 13.384 | 4 | 8.192 | ja | 762 | ✔ |
| 10 | European Beech (Quixel) | SM_EuropeanBeech_Field_01 | ja | 3.039.796 | 7 | 972.734 | 5 | 8.192 | ja | 2392 | ⚠ |
| 11 | European Beech (Quixel) | SM_EuropeanBeech_Forest_01 | ja | 1.768.316 | 7 | 10.433 | 5 | 8.192 | ja | 4847 | ⚠ |
| 12 | European Beech (Quixel) | SM_EuropeanBeech_Forest_02 | ja | 2.203.124 | 7 | 550.781 | 5 | 8.192 | ja | 4489 | ⚠ |
| 13 | European Beech (Quixel) | SM_EuropeanBeech_Forest_03 | ja | 1.600.389 | 7 | 400.096 | 4 | 8.192 | ja | 3280 | ⚠ |
| 14 | European Beech (Quixel) | SM_EuropeanBeech_Forest_04 | ja | 1.077.713 | 7 | 269.428 | 5 | 8.192 | ja | 3173 | ⚠ |
| 15 | European Beech (Quixel) | SM_EuropeanBeech_Forest_05 | ja | 477.606 | 7 | 119.401 | 5 | 8.192 | ja | 2530 | ✔ |
| 16 | European Beech (Quixel) | SM_EuropeanBeech_Forest_06 | ja | 365.887 | 7 | 91.471 | 5 | 8.192 | ja | 1532 | ✔ |
| 17 | European Beech (Quixel) | SM_EuropeanBeech_Forest_07 | ja | 335.530 | 7 | 83.881 | 4 | 8.192 | ja | 1431 | ✔ |
| 18 | European Beech (Quixel) | SM_EuropeanBeech_Forest_08 | ja | 167.321 | 7 | 25.098 | 4 | 8.192 | ja | 762 | ✔ |
| 19 | MAE Oak Forest | SM_Downy_Oak_a | nein | – | 3 | 228 | 1 | 4.096 | fehlt | 125 | ✔✔ |
| 20 | MAE Oak Forest | SM_Mossy_Log_a | ja | 9.884 | 4 | 5.716 | 1 | 4.096 | ja | 78 | ✔✔ |
| 21 | MAE Oak Forest | SM_Oak_Log_b | ja | 4.982 | 5 | 3.514 | 1 | 4.096 | ja | 41 | ✔✔ |
| 22 | MAE Oak Forest | SM_Oak_Log_c | ja | 8.582 | 3 | 5.488 | 1 | 4.096 | ja | 65 | ✔✔ |
| 23 | MAE Oak Forest | SM_Oak_Log_d | ja | 14.954 | 4 | 7.386 | 1 | 4.096 | ja | 71 | ✔✔ |
| 24 | MAE Oak Forest | SM_Oak_Log_d_2 | ja | 14.954 | 4 | 7.272 | 1 | 4.096 | ja | 80 | ✔✔ |
| 25 | MAE Oak Forest | SM_Oak_Tree_a | ja | 28.058 | 5 | 5.076 | 4 | 4.096 | ja | 2161 | ✔ |
| 26 | MAE Oak Forest | SM_Oak_Tree_b | ja | 34.298 | 4 | 4.222 | 4 | 4.096 | ja | 2753 | ✔ |
| 27 | MAE Oak Forest | SM_Oak_Tree_c | ja | 26.368 | 4 | 4.991 | 4 | 4.096 | ja | 3338 | ✔ |
| 28 | MAE Oak Forest | SM_Oak_Tree_d | ja | 34.309 | 4 | 5.148 | 4 | 4.096 | ja | 2511 | ✔ |
| 29 | MAE Oak Forest | SM_Oak_Tree_e | ja | 21.789 | 5 | 3.902 | 4 | 4.096 | ja | 2959 | ✔ |
| 30 | MAE Oak Forest | SM_Oak_Tree_f | ja | 21.738 | 5 | 3.298 | 4 | 4.096 | ja | 3194 | ✔ |
| 31 | MGE Fichtenwald (Project Nature) | spruce_full_01 | ja | 18.131 | 5 | 7.927 | 4 | 4.096 | ja | 1052 | ✔ |
| 32 | MGE Fichtenwald (Project Nature) | spruce_full_02 | ja | 40.395 | 5 | 12.826 | 4 | 4.096 | ja | 1191 | ✔ |
| 33 | MGE Fichtenwald (Project Nature) | spruce_full_03 | ja | 36.335 | 5 | 10.604 | 4 | 4.096 | ja | 1234 | ✔ |
| 34 | MGE Fichtenwald (Project Nature) | spruce_half_01 | ja | 51.740 | 5 | 6.738 | 4 | 4.096 | ja | 1672 | ✔ |
| 35 | MGE Fichtenwald (Project Nature) | spruce_half_02 | ja | 80.613 | 5 | 7.050 | 4 | 4.096 | ja | 1465 | ✔ |
| 36 | MGE Fichtenwald (Project Nature) | spruce_half_03 | ja | 71.277 | 5 | 11.234 | 4 | 4.096 | ja | 1642 | ✔ |
| 37 | MGE Fichtenwald (Project Nature) | spruce_half_04 | ja | 65.972 | 5 | 9.390 | 4 | 4.096 | ja | 1581 | ✔ |
| 38 | MGE Fichtenwald (Project Nature) | spruce_small_01 | ja | 65 | 4 | 65 | 2 | 4.096 | ja | 56 | ✔✔ |
| 39 | MGE Fichtenwald (Project Nature) | spruce_small_02 | ja | 147 | 4 | 147 | 2 | 4.096 | ja | 120 | ✔✔ |
| 40 | MGE Fichtenwald (Project Nature) | spruce_small_03 | ja | 160 | 4 | 160 | 2 | 4.096 | ja | 178 | ✔✔ |
| 41 | MGE Fichtenwald (Project Nature) | spruce_small_04 | ja | 228 | 4 | 228 | 2 | 4.096 | ja | 256 | ✔✔ |
| 42 | MGE Fichtenwald (Project Nature) | spruce_small_05 | ja | 3.255 | 4 | 1.071 | 3 | 4.096 | ja | 453 | ✔✔ |
| 43 | MGE Fichtenwald (Project Nature) | spruce_small_06 | ja | 8.010 | 4 | 1.957 | 3 | 4.096 | ja | 635 | ✔✔ |
| 44 | MGE Fichtenwald (Project Nature) | spruce_small_07 | ja | 8.059 | 4 | 1.804 | 3 | 4.096 | ja | 774 | ✔✔ |
| 45 | MGE Megascans Totholz | SM_Branch_00 | ja | 9.732 | 4 | 574 | 1 | 4.096 | ja | 21 | ✔✔ |
| 46 | MGE Megascans Totholz | SM_Branch_01 | ja | 9.732 | 4 | 606 | 1 | 4.096 | ja | 19 | ✔✔ |
| 47 | MGE Megascans Totholz | SM_Branch_02 | ja | 9.732 | 4 | 720 | 1 | 4.096 | ja | 4 | ✔✔ |
| 48 | MGE Megascans Totholz | SM_BrokenPineAssembly | ja | 27.079 | 6 | 2.878 | 1 | 4.096 | Netz | 63 | ✔✔ |
| 49 | MGE Megascans Totholz | SM_BrokenPineStump | ja | 11.900 | 6 | 1.532 | 1 | 4.096 | Netz | 140 | ✔✔ |
| 50 | MGE Megascans Totholz | SM_BrokenTreeStump | ja | 14.948 | 6 | 4.120 | 1 | 4.096 | ja | 82 | ✔✔ |
| 51 | MGE Megascans Totholz | SM_FallenFirTree | ja | 16.336 | 4 | 3.050 | 1 | 4.096 | ja | 91 | ✔✔ |
| 52 | MGE Megascans Totholz | SM_FallenPineAssembly | ja | 21.325 | 4 | 2.304 | 1 | 4.096 | Netz | 52 | ✔✔ |
| 53 | MGE Megascans Totholz | SM_FallenPineTree | ja | 24.274 | 6 | 2.908 | 1 | 4.096 | Netz | 94 | ✔✔ |
| 54 | MGE Megascans Totholz | SM_FallenTreeAssembly | ja | 19.745 | 4 | 3.404 | 1 | 4.096 | Netz | 47 | ✔✔ |
| 55 | MGE Megascans Totholz | SM_FirTreeStump | ja | 8.436 | 6 | 1.530 | 1 | 4.096 | Netz | 210 | ✔✔ |
| 56 | MGE Megascans Totholz | SM_ForestRootsA | ja | 16.554 | 6 | 5.186 | 1 | 4.096 | Netz | 20 | ✔✔ |
| 57 | MGE Megascans Totholz | SM_ForestRootsB | ja | 9.268 | 4 | 4.009 | 1 | 4.096 | ja | 20 | ✔✔ |
| 58 | MGE Megascans Totholz | SM_LichenStump | ja | 20.040 | 5 | 3.568 | 1 | 4.096 | Netz | 50 | ✔✔ |
| 59 | MGE Megascans Totholz | SM_MossyLog | ja | 12.978 | 6 | 2.184 | 1 | 4.096 | fehlt | 127 | ✔✔ |
| 60 | MGE Megascans Totholz | SM_OldStump | ja | 22.380 | 6 | 3.787 | 1 | 4.096 | Netz | 63 | ✔✔ |
| 61 | MGE Megascans Totholz | SM_TreeLog | ja | 46.552 | 6 | 4.662 | 1 | 4.096 | Netz | 143 | ✔✔ |
| 62 | MGE Megascans Totholz | SM_TreeStumpA_00 | ja | 10.496 | 3 | 1.506 | 2 | 4.096 | ja | 738 | ✔✔ |
| 63 | MGE Megascans Totholz | SM_TreeStumpB | ja | 17.105 | 6 | 4.633 | 1 | 4.096 | Netz | 108 | ✔✔ |
| 64 | MGE Megascans Totholz | SM_WoodBranchA | ja | 24.007 | 4 | 1.948 | 1 | 4.096 | ja | 36 | ✔✔ |
| 65 | MGE Megascans Totholz | SM_WoodBranchB | ja | 24.238 | 6 | 1.900 | 1 | 4.096 | ja | 33 | ✔✔ |
| 66 | MGE Megascans Totholz | SM_WoodBranchC | ja | 16.148 | 6 | 2.284 | 1 | 4.096 | ja | 68 | ✔✔ |
| 67 | MGE Megascans Totholz | SM_WoodStump | ja | 26.355 | 6 | 3.315 | 1 | 4.096 | Netz | 119 | ✔✔ |
| 68 | MGE Megascans Totholz | SM_DeadBranches_00 | ja | 3.262 | 5 | 1.248 | 1 | 4.096 | fehlt | 4 | ✔✔ |
| 69 | MGE Megascans Totholz | SM_DeadBranches_01 | ja | 3.606 | 5 | 1.176 | 1 | 4.096 | fehlt | 5 | ✔✔ |
| 70 | MGE Megascans Totholz | SM_DeadBranches_02 | ja | 5.354 | 5 | 1.168 | 1 | 4.096 | fehlt | 11 | ✔✔ |
| 71 | MGE Megascans Totholz | SM_DeadBranches_03 | ja | 1.228 | 5 | 670 | 1 | 4.096 | fehlt | 3 | ✔✔ |
| 72 | MGE Megascans Totholz | SM_DeadBranches_04 | ja | 2.784 | 5 | 932 | 1 | 4.096 | fehlt | 6 | ✔✔ |
| 73 | MGE Megascans Totholz | SM_DeadBranches_05 | ja | 1.964 | 5 | 892 | 1 | 4.096 | fehlt | 5 | ✔✔ |
| 74 | Brushify | S_Campfire_01 | ja | 1.834 | 4 | 1.474 | 1 | 4.096 | ja | 40 | ✔✔ |
| 75 | Brushify | S_WoodLogsPile_01 | ja | 67.652 | 5 | 41.630 | 2 | 4.096 | ja | 141 | ✔✔ |
| 76 | Brushify | S_WoodLogsPile_02 | ja | 38.398 | 5 | 29.465 | 2 | 4.096 | ja | 110 | ✔✔ |
| 77 | Brushify | S_WoodLogsStacked | ja | 215.314 | 5 | 20.714 | 2 | 4.096 | ja | 36 | ✔ |
| 78 | Brushify | S_WoodenLog_01 | ja | 45.056 | 5 | 9.312 | 2 | 4.096 | ja | 44 | ✔✔ |
| 79 | Brushify | S_WoodenLog_02 | ja | 20.282 | 5 | 5.178 | 2 | 4.096 | ja | 42 | ✔✔ |
| 80 | Brushify | S_WoodenLog_03 | ja | 14.808 | 5 | 4.224 | 2 | 4.096 | ja | 33 | ✔✔ |
| 81 | Brushify | S_WoodenStump_01 | ja | 8.919 | 5 | 4.185 | 2 | 4.096 | ja | 19 | ✔✔ |
| 82 | Brushify | S_Pine_01 | nein | – | 5 | 93.242 | 2 | 4.096 | ja | 1338 | ✘ |
| 83 | Brushify | S_Pine_02 | nein | – | 5 | 95.400 | 3 | 4.096 | ja | 913 | ✘ |
| 84 | Brushify | S_Pine_03 | nein | – | 5 | 91.665 | 3 | 4.096 | ja | 877 | ✘ |
| 85 | Brushify | S_Spruce_01 | nein | – | 5 | 108.792 | 2 | 4.096 | ja | 884 | ✘ |
| 86 | Brushify | S_Spruce_02 | nein | – | 5 | 7.160 | 2 | 4.096 | ja | 1120 | ✔✔ |
| 87 | Brushify | S_Spruce_03 | nein | – | 5 | 2.470 | 2 | 4.096 | ja | 560 | ✔✔ |
| 88 | Kite Demo | HillTree_Tall_02 | nein | – | 4 | 58.321 | 5 | 4.096 | ja | 2254 | ✘ |
| 89 | Kite Demo | ScotsPineTall_01 | nein | – | 3 | 27.824 | 5 | 4.096 | ja | 2210 | ✔ |
| 90 | Kite Demo | ScotsPine_01 | nein | – | 3 | 60.120 | 5 | 4.096 | ja | 1270 | ✘ |
| 91 | Kite Demo | Tree_Stump_01 | nein | – | 4 | 5.853 | 1 | 8.192 | ja | 233 | ✔ |
| 92 | Kite Demo | SM_Vegetation_Debris_002 | nein | – | 4 | 4.538 | 1 | 8.192 | ja | 75 | ✔ |
| 93 | Ruined Crypt | sm_BrokenTree_01_01 | ja | 3.682 | 4 | 1.279 | 1 | 2.048 | ja | 251 | ✔✔ |
| 94 | Ruined Crypt | sm_FallenTree_01_01 | ja | 10.306 | 4 | 3.558 | 1 | 2.048 | ja | 40 | ✔✔ |
| 95 | Ruined Crypt | sm_FallenTree_01_01_low | ja | 2.532 | 4 | 1.834 | 1 | 2.048 | ja | 39 | ✔✔ |
| 96 | Ruined Crypt | sm_TreeStump_01_01 | ja | 5.007 | 4 | 2.696 | 1 | 2.048 | ja | 160 | ✔✔ |
| 97 | Ruined Crypt | sm_TreeStump_02_01 | ja | 4.128 | 4 | 2.422 | 1 | 2.048 | ja | 97 | ✔✔ |
| 98 | Ruined Crypt | sm_TreeStump_02_02 | ja | 4.186 | 4 | 2.598 | 1 | 2.048 | ja | 35 | ✔✔ |
| 99 | Ruined Crypt | sm_TreeStump_03_01 | ja | 3.414 | 4 | 2.411 | 1 | 2.048 | ja | 83 | ✔✔ |
| 100 | Ruined Crypt | sm_TreeSamll_01_01 | nein | – | 4 | 2.671 | 3 | 4.096 | ja | 621 | ✔✔ |
| 101 | Ruined Crypt | sm_TreeSmall_01_02 | nein | – | 4 | 1.444 | 3 | 4.096 | ja | 400 | ✔✔ |
| 102 | Ruined Crypt | sm_TreeSmall_01_03 | nein | – | 4 | 3.099 | 3 | 4.096 | ja | 704 | ✔✔ |
| 103 | Ruined Crypt | sm_TreeSmall_01_04 | nein | – | 4 | 3.372 | 3 | 4.096 | ja | 966 | ✔✔ |
| 104 | Ruined Crypt | sm_Tree_01_01 | nein | – | 4 | 11.348 | 4 | 4.096 | ja | 1178 | ✔ |
| 105 | Ruined Crypt | sm_Tree_02_01 | nein | – | 4 | 16.883 | 4 | 4.096 | ja | 1515 | ✔ |
| 106 | Ruined Crypt | sm_Tree_03_01 | nein | – | 4 | 13.717 | 4 | 4.096 | ja | 1306 | ✔ |
| 107 | LakeTown | SM_WoodPileA | nein | – | 3 | 828 | 1 | 4.096 | ja | 62 | ✔✔ |
| 108 | LakeTown | SM_WoodPileB | nein | – | 3 | 856 | 1 | 4.096 | ja | 19 | ✔✔ |
| 109 | LakeTown | SM_WoodPileC | nein | – | 3 | 404 | 1 | 4.096 | ja | 9 | ✔✔ |
| 110 | Modular Lost Ruins Kit | SM_Fol_TreeA_1 | nein | – | 4 | 2.418 | 2 | 2.048 | ja | 380 | ✔✔ |
| 111 | Modular Lost Ruins Kit | SM_Fol_TreeA_2 | nein | – | 4 | 1.778 | 2 | 2.048 | ja | 261 | ✔✔ |
| 112 | Modular Lost Ruins Kit | SM_Fol_TreeA_3 | nein | – | 4 | 736 | 2 | 2.048 | ja | 166 | ✔✔ |
| 113 | Modular Lost Ruins Kit | SM_Fol_TreeB_1 | nein | – | 4 | 5.222 | 2 | 2.048 | ja | 515 | ✔✔ |
| 114 | Modular Lost Ruins Kit | SM_Fol_TreeB_2 | nein | – | 4 | 8.458 | 2 | 2.048 | ja | 615 | ✔✔ |
| 115 | NEU Post Apocalyptic District Bäume (Platte F, Lizenz ?) | SM_Osier_Small | nein | – | 4 | 4.479 | 3 | 2.048 | ja | 446 | ✔✔ |
| 116 | NEU Post Apocalyptic District Bäume (Platte F, Lizenz ?) | SM_Osier_Tall | nein | – | 4 | 8.484 | 3 | 2.048 | ja | 666 | ✔✔ |
| 117 | NEU Post Apocalyptic District Bäume (Platte F, Lizenz ?) | SM_Pine_Small | nein | – | 4 | 4.147 | 3 | 2.048 | ja | 465 | ✔✔ |
| 118 | NEU Post Apocalyptic District Bäume (Platte F, Lizenz ?) | SM_Pine_Tall | nein | – | 4 | 10.911 | 4 | 2.048 | ja | 2194 | ✔ |
| 119 | NEU Post Apocalyptic District Bäume (Platte F, Lizenz ?) | SM_Spruce_Small | nein | – | 4 | 5.373 | 4 | 2.048 | ja | 533 | ✔ |
| 120 | NEU Post Apocalyptic District Bäume (Platte F, Lizenz ?) | SM_Spruce_Tall | nein | – | 4 | 8.811 | 4 | 2.048 | ja | 1554 | ✔ |
| 121 | NEU Abandoned Hut Holz (Platte F, Lizenz ?) | SM_Branch1 | nein | – | 4 | 68 | 1 | 4.096 | ja | 83 | ✔✔ |
| 122 | NEU Abandoned Hut Holz (Platte F, Lizenz ?) | SM_Branch2 | nein | – | 4 | 68 | 1 | 4.096 | ja | 83 | ✔✔ |
| 123 | NEU Abandoned Hut Holz (Platte F, Lizenz ?) | SM_Branch3 | nein | – | 4 | 68 | 1 | 4.096 | ja | 83 | ✔✔ |
| 124 | NEU Abandoned Hut Holz (Platte F, Lizenz ?) | SM_Log | nein | – | 4 | 68 | 1 | 2.048 | ja | 11 | ✔✔ |
| 125 | NEU Abandoned Hut Holz (Platte F, Lizenz ?) | SM_Stump | nein | – | 4 | 284 | 1 | 4.096 | ja | 62 | ✔✔ |
| 126 | NEU Abandoned Hut Holz (Platte F, Lizenz ?) | SM_Tree1 | nein | – | 3 | 11.050 | 2 | 1.024 | ja | 1732 | ✔✔ |
| 127 | NEU Abandoned Hut Holz (Platte F, Lizenz ?) | SM_Tree2 | nein | – | 3 | 9.548 | 2 | 800 | ja | 1286 | ✔✔ |
| 128 | NEU Abandoned Hut Holz (Platte F, Lizenz ?) | SM_Tree3 | nein | – | 3 | 356 | 4 | 958 | ja | 164 | ✔ |
| 129 | NEU MGE Asthaufen | SM_BranchScatter_A | ja | 185.121 | 6 | 5.184 | 3 | 4.096 | fehlt | 85 | ✔✔ |
| 130 | NEU Buche Setzlinge (Quixel) | SM_EuropeanBeech_Sapling_01_PP | ja | 130.530 | 4 | 19.578 | 2 | 8.192 | ja | 318 | ✔ |
| 131 | NEU Buche Setzlinge (Quixel) | SM_EuropeanBeech_Sapling_02_PP | ja | 173.363 | 4 | 26.004 | 2 | 8.192 | ja | 302 | ✔ |
| 132 | NEU Buche Setzlinge (Quixel) | SM_EuropeanBeech_Sapling_03_PP | ja | 464.889 | 4 | 69.733 | 2 | 8.192 | ja | 261 | ✔ |
| 133 | NEU Buche Setzlinge (Quixel) | SM_EuropeanBeech_Sapling_04_PP | ja | 343.844 | 4 | 51.575 | 2 | 8.192 | ja | 208 | ✔ |
| 134 | NEU Black Cherry Broken Trunks | SM_BlackCherryBrokenTrunk01_HIGH | nein | – | 7 | 17.984 | 1 | 8.192 | ja | 11 | ✔ |
| 135 | NEU Black Cherry Broken Trunks | SM_BlackCherryBrokenTrunk02_HIGH | nein | – | 7 | 15.952 | 1 | 8.192 | ja | 10 | ✔ |
| 136 | NEU Black Cherry Broken Trunks | SM_BlackCherryBrokenTrunk01_LOW | nein | – | 7 | 9.000 | 1 | 4.096 | ja | 11 | ✔✔ |
| 137 | NEU Black Cherry Broken Trunks | SM_BlackCherryBrokenTrunk02_LOW | nein | – | 7 | 8.000 | 1 | 4.096 | ja | 10 | ✔✔ |
| 138 | NEU Black Cherry Brennholz | SM_FirewoodBlackCherryPiece01 | nein | – | 4 | 2.992 | 1 | 4.096 | ja | 11 | ✔✔ |
| 139 | NEU Black Cherry Brennholz | SM_FirewoodBlackCherryPiece02 | nein | – | 4 | 2.972 | 1 | 4.096 | ja | 9 | ✔✔ |
| 140 | NEU Black Cherry Brennholz | SM_FirewoodBlackCherryPiece03 | nein | – | 4 | 2.968 | 1 | 4.096 | ja | 10 | ✔✔ |
| 141 | NEU Black Cherry Brennholz | SM_FirewoodBlackCherryPiece04 | nein | – | 4 | 2.990 | 1 | 4.096 | ja | 8 | ✔✔ |
| 142 | NEU Black Cherry Brennholz | SM_FirewoodStackBlackCherry01 | nein | – | 7 | 71.536 | 1 | 4.096 | ja | 32 | ✘ |
| 143 | NEU Black Cherry Brennholz | SM_FirewoodStackBlackCherry02 | nein | – | 7 | 62.604 | 1 | 4.096 | ja | 40 | ✘ |
| 144 | NEU Stump Scanned | Stump_10_mesh | nein | – | 4 | 6.625 | 1 | 4.096 | ja | 62 | ✔✔ |
| 145 | NEU Stump Scanned | Stump_1_mesh | nein | – | 5 | 6.472 | 1 | 4.096 | ja | 210 | ✔✔ |
| 146 | NEU Stump Scanned | Stump_2_mesh | nein | – | 4 | 4.814 | 1 | 4.096 | ja | 42 | ✔✔ |
| 147 | NEU Stump Scanned | Stump_3_mesh | nein | – | 4 | 5.959 | 1 | 4.096 | ja | 76 | ✔✔ |
| 148 | NEU Stump Scanned | Stump_4_mesh | nein | – | 5 | 6.759 | 1 | 4.096 | ja | 96 | ✔✔ |
| 149 | NEU Stump Scanned | Stump_5_mesh | nein | – | 4 | 6.793 | 1 | 4.096 | ja | 100 | ✔✔ |
| 150 | NEU Stump Scanned | Stump_6_mesh | nein | – | 5 | 7.626 | 1 | 4.096 | ja | 94 | ✔✔ |
| 151 | NEU Stump Scanned | Stump_7_mesh | nein | – | 5 | 7.057 | 1 | 4.096 | ja | 230 | ✔✔ |
| 152 | NEU Stump Scanned | Stump_8_mesh | nein | – | 4 | 6.694 | 1 | 4.096 | ja | 97 | ✔✔ |
| 153 | NEU Stump Scanned | Stump_9_mesh | nein | – | 4 | 4.227 | 1 | 4.096 | ja | 18 | ✔✔ |
| 154 | NEU Forest Path Stümpfe + Äste (Megascans) | Aset_wood_stump_M_rcnxx_LOD0 | nein | – | 6 | 22.380 | 2 | 8.192 | ja | 63 | ✔ |
| 155 | NEU Forest Path Stümpfe + Äste (Megascans) | Aset_wood_stump_X_rcBdD_LOD0 | nein | – | 6 | 20.040 | 2 | 8.192 | ja | 50 | ✔ |
| 156 | NEU Forest Path Stümpfe + Äste (Megascans) | Sctr_wood_stick_M_pdye3_LOD0_Aset_tree_branch_M_pdye3_000_LOD0 | nein | – | 4 | 2.976 | 2 | 8.192 | ja | 6 | ✔ |
| 157 | NEU Forest Path Stümpfe + Äste (Megascans) | Sctr_wood_stick_M_pdye3_LOD0_Aset_tree_branch_M_pdye3_001_LOD0 | nein | – | 4 | 2.032 | 2 | 8.192 | ja | 2 | ✔ |
| 158 | NEU Forest Path Stümpfe + Äste (Megascans) | Sctr_wood_stick_M_pdye3_LOD0_Aset_tree_branch_M_pdye3_002_LOD0 | nein | – | 4 | 3.300 | 2 | 8.192 | ja | 3 | ✔ |
| 159 | NEU Forest Path Stümpfe + Äste (Megascans) | Sctr_wood_stick_M_pdye3_LOD0_Aset_tree_branch_M_pdye3_003_LOD0 | nein | – | 4 | 2.074 | 2 | 8.192 | ja | 7 | ✔ |
| 160 | NEU Forest Path Stümpfe + Äste (Megascans) | Sctr_wood_stick_M_pdye3_LOD0_Aset_tree_branch_M_pdye3_004_LOD0 | nein | – | 4 | 3.126 | 2 | 8.192 | ja | 7 | ✔ |
| 161 | NEU Forest Path Stümpfe + Äste (Megascans) | Sctr_wood_stick_M_pdye3_LOD0_Aset_tree_branch_M_pdye3_005_LOD0 | nein | – | 4 | 1.840 | 2 | 8.192 | ja | 2 | ✔ |
| 162 | NEU Forest Path Stümpfe + Äste (Megascans) | Sctr_wood_stick_M_pdye3_LOD0_Aset_tree_branch_M_pdye3_006_LOD0 | nein | – | 4 | 2.250 | 2 | 8.192 | ja | 3 | ✔ |
| 163 | NEU Forest Path Stümpfe + Äste (Megascans) | Sctr_wood_stick_M_pdye3_LOD0_Aset_tree_branch_M_pdye3_007_LOD0 | nein | – | 4 | 2.512 | 2 | 8.192 | ja | 3 | ✔ |
| 164 | NEU Forest Path Stümpfe + Äste (Megascans) | Sctr_wood_stick_M_pdye3_LOD0_Aset_tree_branch_M_pdye3_008_LOD0 | nein | – | 4 | 1.930 | 2 | 8.192 | ja | 2 | ✔ |
| 165 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Black_Alder_01_A | nein | – | – | – | – | – | ? | 1652 | Waldtest |
| 166 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Black_Alder_01_B | nein | – | – | – | – | – | ? | 1176 | Waldtest |
| 167 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Black_Alder_01_C | nein | – | – | – | – | – | ? | 1529 | Waldtest |
| 168 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Black_Alder_01_D | nein | – | – | – | – | – | ? | 1740 | Waldtest |
| 169 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Dead_Pine_A | nein | – | – | – | – | – | ? | 2359 | Waldtest |
| 170 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Dead_Pine_B | nein | – | – | – | – | – | ? | 2324 | Waldtest |
| 171 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Dead_Pine_C | nein | – | – | – | – | – | ? | 1917 | Waldtest |
| 172 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Dead_Pine_D | nein | – | – | – | – | – | ? | 1341 | Waldtest |
| 173 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Dead_Pine_E | nein | – | – | – | – | – | ? | 788 | Waldtest |
| 174 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Norway_Maple_Forest_01_A | nein | – | – | – | – | – | ? | 1291 | Waldtest |
| 175 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Norway_Maple_Forest_01_B | nein | – | – | – | – | – | ? | 1530 | Waldtest |
| 176 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Norway_Maple_Forest_01_C | nein | – | – | – | – | – | ? | 616 | Waldtest |
| 177 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Norway_Maple_Forest_01_D | nein | – | – | – | – | – | ? | 257 | Waldtest |
| 178 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Rowan_Sapling_01_A | nein | – | – | – | – | – | ? | 300 | Waldtest |
| 179 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Rowan_Sapling_01_B | nein | – | – | – | – | – | ? | 169 | Waldtest |
| 180 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Rowan_Sapling_01_C | nein | – | – | – | – | – | ? | 512 | Waldtest |
| 181 | NEU Megaplants Bäume (Skelett, Leistung nur im Waldtest) | Tree_Rowan_Sapling_01_D | nein | – | – | – | – | – | ? | 532 | Waldtest |

## Stein und Erz (266 Modelle)

### Packs im Überblick

| Pack | Nummern | Foliage ✔✔ | Kollision vorhanden | 8K-Texturen |
|---|---|---|---|---|
| MGE Megascans Fels + Kohle | 1–14 | 13/14 | 7/14 | 0 |
| MAE Oak Forest Felsen | 15–31 | 17/17 | 17/17 | 0 |
| Ultimate Ship Package Felsen (groß/mittel/klein) | 32–61 | 0/30 | 30/30 | 0 |
| Modular Lost Ruins Kit Felsen | 62–90 | 26/29 | 21/29 | 0 |
| Brushify Felsen | 91–123 | 26/33 | 33/33 | 2 |
| Kite Demo Felsen | 124–140 | 3/17 | 17/17 | 14 |
| Ruined Crypt Steine | 141–144 | 4/4 | 4/4 | 0 |
| Temples of Cambodia Steinquader (Steinbruch-Ersatz) | 145–168 | 15/24 | 24/24 | 0 |
| NEU Paragon Felsen (Nordic + Agora) | 169–193 | 5/25 | 22/25 | 8 |
| NEU MGE Felsvorsprünge | 194–195 | 2/2 | 2/2 | 0 |
| NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | 196–208 | 13/13 | 13/13 | 0 |
| NEU Abandoned Hut Findlinge (Platte F, Lizenz ?) | 209–212 | 3/4 | 4/4 | 0 |
| NEU Old Mine (Quixel) | 213–215 | 1/3 | 0/3 | 0 |
| NEU Slate Quarry (Quixel) | 216–240 | 0/25 | 25/25 | 0 |
| NEU Real Stones Pack 01 | 241–248 | 8/8 | 8/8 | 0 |
| NEU Rock Collection 04 | 249–255 | 0/7 | 7/7 | 0 |
| NEU Forest Path Fels (Megascans) | 256–266 | 0/11 | 11/11 | 11 |

### Alle Nummern

| Nr | Pack | Modell | Nanite | Nanite-Dr. | LODs | LOD0-Dr. | Mat. | Textur | Kollision | Höhe cm | Foliage |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MGE Megascans Fels + Kohle | SM_CoalA | ja | 9.276 | 5 | 3.566 | 1 | 4.096 | ja | 2 | ✔✔ |
| 2 | MGE Megascans Fels + Kohle | SM_CoalB | ja | 8.656 | 4 | 2.038 | 1 | 4.096 | ja | 2 | ✔✔ |
| 3 | MGE Megascans Fels + Kohle | SM_GraniteRockAssembly | ja | 19.361 | 6 | 2.749 | 1 | 4.096 | Netz | 138 | ✔✔ |
| 4 | MGE Megascans Fels + Kohle | SM_HovsBeachRock | ja | 12.026 | 6 | 3.042 | 1 | 4.096 | Netz | 132 | ✔✔ |
| 5 | MGE Megascans Fels + Kohle | SM_IcelandicBoulder | ja | 16.120 | 6 | 3.838 | 1 | 4.096 | Netz | 159 | ✔✔ |
| 6 | MGE Megascans Fels + Kohle | SM_IcelandicMossyRock | ja | 1.998.910 | 4 | 23.226 | 1 | 4.096 | ja | 84 | ⚠ |
| 7 | MGE Megascans Fels + Kohle | SM_IcelandicMossyRocks | ja | 35.953 | 6 | 8.037 | 1 | 4.096 | fehlt | 80 | ✔✔ |
| 8 | MGE Megascans Fels + Kohle | SM_MossyRock | ja | 8.329 | 6 | 2.008 | 1 | 4.096 | fehlt | 26 | ✔✔ |
| 9 | MGE Megascans Fels + Kohle | SM_MossyRocksA | ja | 16.141 | 4 | 4.719 | 1 | 4.096 | fehlt | 50 | ✔✔ |
| 10 | MGE Megascans Fels + Kohle | SM_MossyRocksB | ja | 14.527 | 6 | 6.237 | 1 | 4.096 | ja | 28 | ✔✔ |
| 11 | MGE Megascans Fels + Kohle | SM_MossyStonesPack_00 | ja | 4.070 | 5 | 1.732 | 1 | 4.096 | fehlt | 12 | ✔✔ |
| 12 | MGE Megascans Fels + Kohle | SM_MossyStonesPack_01 | ja | 3.960 | 5 | 1.364 | 1 | 4.096 | fehlt | 19 | ✔✔ |
| 13 | MGE Megascans Fels + Kohle | SM_MossyStonesPack_02 | ja | 4.860 | 5 | 1.094 | 1 | 4.096 | fehlt | 13 | ✔✔ |
| 14 | MGE Megascans Fels + Kohle | SM_MossyStonesPack_03 | ja | 3.552 | 5 | 1.458 | 1 | 4.096 | fehlt | 8 | ✔✔ |
| 15 | MAE Oak Forest Felsen | SM_Large_Rock_a | ja | 15.014 | 5 | 7.667 | 1 | 4.096 | ja | 164 | ✔✔ |
| 16 | MAE Oak Forest Felsen | SM_Mossy_Rock_a | ja | 4.966 | 3 | 3.451 | 1 | 4.096 | ja | 45 | ✔✔ |
| 17 | MAE Oak Forest Felsen | SM_Mossy_Rock_b | ja | 6.983 | 5 | 4.874 | 1 | 4.096 | ja | 28 | ✔✔ |
| 18 | MAE Oak Forest Felsen | SM_Mossy_Rock_c | ja | 5.843 | 4 | 2.876 | 1 | 4.096 | ja | 103 | ✔✔ |
| 19 | MAE Oak Forest Felsen | SM_Mossy_Rock_d | ja | 2.881 | 3 | 1.740 | 1 | 4.096 | ja | 69 | ✔✔ |
| 20 | MAE Oak Forest Felsen | SM_Mossy_Rock_e | ja | 4.704 | 3 | 1.788 | 1 | 4.096 | ja | 74 | ✔✔ |
| 21 | MAE Oak Forest Felsen | SM_Mossy_Small_Rock_a | nein | – | 4 | 1.994 | 1 | 4.096 | ja | 6 | ✔✔ |
| 22 | MAE Oak Forest Felsen | SM_Mossy_Small_Rock_b | nein | – | 4 | 1.997 | 1 | 4.096 | ja | 10 | ✔✔ |
| 23 | MAE Oak Forest Felsen | SM_Mossy_Small_Rock_c | nein | – | 4 | 2.420 | 1 | 4.096 | ja | 9 | ✔✔ |
| 24 | MAE Oak Forest Felsen | SM_Rock_a | ja | 4.926 | 4 | 2.399 | 1 | 4.096 | ja | 76 | ✔✔ |
| 25 | MAE Oak Forest Felsen | SM_Rock_b | ja | 1.916 | 3 | 1.644 | 1 | 4.096 | ja | 48 | ✔✔ |
| 26 | MAE Oak Forest Felsen | SM_Rock_c | ja | 2.657 | 4 | 2.100 | 1 | 4.096 | ja | 44 | ✔✔ |
| 27 | MAE Oak Forest Felsen | SM_Rock_d | ja | 984 | 5 | 924 | 1 | 4.096 | ja | 20 | ✔✔ |
| 28 | MAE Oak Forest Felsen | SM_Small_Rock_a | nein | – | 3 | 2.000 | 1 | 4.096 | ja | 11 | ✔✔ |
| 29 | MAE Oak Forest Felsen | SM_Small_Rock_b | nein | – | 4 | 1.999 | 1 | 4.096 | ja | 8 | ✔✔ |
| 30 | MAE Oak Forest Felsen | SM_Small_Rock_c | nein | – | 4 | 1.998 | 1 | 4.096 | ja | 16 | ✔✔ |
| 31 | MAE Oak Forest Felsen | SM_Small_Rock_d | nein | – | 4 | 1.997 | 1 | 4.096 | ja | 13 | ✔✔ |
| 32 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Large_00 | nein | – | 1 | 6.378 | 1 | 4.096 | ja | 320 | ✘ |
| 33 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Large_01 | nein | – | 1 | 2.978 | 1 | 4.096 | ja | 109 | ✘ |
| 34 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Large_02 | nein | – | 1 | 3.400 | 1 | 4.096 | ja | 110 | ✘ |
| 35 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Large_03 | nein | – | 1 | 3.400 | 1 | 4.096 | ja | 108 | ✘ |
| 36 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Large_04 | nein | – | 1 | 2.978 | 1 | 4.096 | ja | 190 | ✘ |
| 37 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Large_05 | nein | – | 1 | 2.978 | 1 | 4.096 | ja | 202 | ✘ |
| 38 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Large_06 | nein | – | 1 | 34.188 | 1 | 4.096 | ja | 107 | ✘ |
| 39 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Large_07 | nein | – | 1 | 34.188 | 1 | 4.096 | ja | 103 | ✘ |
| 40 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Large_09 | nein | – | 1 | 34.188 | 1 | 4.096 | ja | 224 | ✘ |
| 41 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Large_10 | nein | – | 1 | 34.188 | 1 | 4.096 | ja | 224 | ✘ |
| 42 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Medium_00 | nein | – | 1 | 15.360 | 1 | 4.096 | ja | 57 | ✘ |
| 43 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Medium_01 | nein | – | 1 | 18.432 | 1 | 4.096 | ja | 84 | ✘ |
| 44 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Medium_02 | nein | – | 1 | 12.288 | 1 | 4.096 | ja | 99 | ✘ |
| 45 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Medium_04 | nein | – | 1 | 18.432 | 1 | 4.096 | ja | 110 | ✘ |
| 46 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Medium_05 | nein | – | 1 | 24.576 | 1 | 4.096 | ja | 65 | ✘ |
| 47 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Medium_06 | nein | – | 1 | 24.575 | 1 | 4.096 | ja | 94 | ✘ |
| 48 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Medium_07 | nein | – | 1 | 12.288 | 1 | 4.096 | ja | 76 | ✘ |
| 49 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Medium_08 | nein | – | 1 | 11.264 | 1 | 4.096 | ja | 90 | ✘ |
| 50 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Medium_09 | nein | – | 1 | 15.360 | 1 | 4.096 | ja | 91 | ✘ |
| 51 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Medium_10 | nein | – | 1 | 24.576 | 1 | 4.096 | ja | 93 | ✘ |
| 52 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Small_00 | nein | – | 1 | 768 | 1 | 4.096 | ja | 11 | ✘ |
| 53 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Small_01 | nein | – | 1 | 768 | 1 | 4.096 | ja | 20 | ✘ |
| 54 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Small_02 | nein | – | 1 | 768 | 1 | 4.096 | ja | 16 | ✘ |
| 55 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Small_03 | nein | – | 1 | 768 | 1 | 4.096 | ja | 18 | ✘ |
| 56 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Small_04 | nein | – | 1 | 768 | 1 | 4.096 | ja | 19 | ✘ |
| 57 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Small_05 | nein | – | 1 | 768 | 1 | 4.096 | ja | 17 | ✘ |
| 58 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Small_06 | nein | – | 1 | 768 | 1 | 4.096 | ja | 8 | ✘ |
| 59 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Small_07 | nein | – | 1 | 768 | 1 | 4.096 | ja | 14 | ✘ |
| 60 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Small_08 | nein | – | 1 | 767 | 1 | 4.096 | ja | 20 | ✘ |
| 61 | Ultimate Ship Package Felsen (groß/mittel/klein) | SM_Rocks_Small_09 | nein | – | 1 | 768 | 1 | 4.096 | ja | 30 | ✘ |
| 62 | Modular Lost Ruins Kit Felsen | SM_Medium_Rock_1 | ja | 5.356 | 4 | 2.760 | 1 | 4.096 | ja | 233 | ✔✔ |
| 63 | Modular Lost Ruins Kit Felsen | SM_Medium_Rock_2 | ja | 7.523 | 4 | 3.451 | 1 | 4.096 | ja | 212 | ✔✔ |
| 64 | Modular Lost Ruins Kit Felsen | SM_Medium_Rock_3 | ja | 6.146 | 4 | 3.585 | 1 | 4.096 | ja | 193 | ✔✔ |
| 65 | Modular Lost Ruins Kit Felsen | SM_Medium_Rock_4 | ja | 6.934 | 4 | 3.523 | 1 | 4.096 | ja | 256 | ✔✔ |
| 66 | Modular Lost Ruins Kit Felsen | SM_Medium_Rock_5 | ja | 4.070 | 4 | 2.505 | 1 | 4.096 | ja | 182 | ✔✔ |
| 67 | Modular Lost Ruins Kit Felsen | SM_Medium_Rock_6 | ja | 5.291 | 4 | 2.600 | 1 | 4.096 | ja | 133 | ✔✔ |
| 68 | Modular Lost Ruins Kit Felsen | SM_Medium_Rock_7 | ja | 6.933 | 4 | 3.154 | 1 | 4.096 | ja | 115 | ✔✔ |
| 69 | Modular Lost Ruins Kit Felsen | SM_Medium_Rock_8 | ja | 3.010 | 4 | 1.949 | 1 | 4.096 | ja | 93 | ✔✔ |
| 70 | Modular Lost Ruins Kit Felsen | SM_Medium_Rock_9 | ja | 5.349 | 4 | 2.713 | 1 | 4.096 | ja | 90 | ✔✔ |
| 71 | Modular Lost Ruins Kit Felsen | SM_Plate_Rock_1 | ja | 17.963 | 4 | 5.937 | 1 | 4.096 | ja | 390 | ✔✔ |
| 72 | Modular Lost Ruins Kit Felsen | SM_Plate_Rock_2 | ja | 19.077 | 4 | 3.459 | 1 | 4.096 | ja | 350 | ✔✔ |
| 73 | Modular Lost Ruins Kit Felsen | SM_Plate_Rock_3 | ja | 18.985 | 4 | 5.578 | 1 | 4.096 | ja | 294 | ✔✔ |
| 74 | Modular Lost Ruins Kit Felsen | SM_Plate_Rock_4 | ja | 18.025 | 4 | 6.069 | 1 | 4.096 | ja | 478 | ✔✔ |
| 75 | Modular Lost Ruins Kit Felsen | SM_Relic_Rock_1 | ja | 2.084 | 4 | 1.662 | 1 | 4.096 | ja | 225 | ✔✔ |
| 76 | Modular Lost Ruins Kit Felsen | SM_Relic_Rock_2 | ja | 1.646 | 4 | 1.326 | 1 | 4.096 | ja | 213 | ✔✔ |
| 77 | Modular Lost Ruins Kit Felsen | SM_Relic_Rock_3 | ja | 2.158 | 4 | 1.688 | 1 | 4.096 | ja | 232 | ✔✔ |
| 78 | Modular Lost Ruins Kit Felsen | SM_Relic_Rock_4 | ja | 2.182 | 4 | 1.612 | 1 | 4.096 | ja | 235 | ✔✔ |
| 79 | Modular Lost Ruins Kit Felsen | SM_Plate_Rock_1_Fol | nein | – | 4 | 18.504 | 2 | 4.096 | ja | 512 | ✔✔ |
| 80 | Modular Lost Ruins Kit Felsen | SM_Plate_Rock_2_Fol | nein | – | 4 | 20.678 | 2 | 4.096 | ja | 440 | ✔ |
| 81 | Modular Lost Ruins Kit Felsen | SM_Plate_Rock_3_Fol | nein | – | 4 | 21.037 | 2 | 4.096 | ja | 406 | ✔ |
| 82 | Modular Lost Ruins Kit Felsen | SM_Plate_Rock_4_Fol | nein | – | 4 | 20.920 | 2 | 4.096 | ja | 602 | ✔ |
| 83 | Modular Lost Ruins Kit Felsen | SM_Rock_Debris_1X1 | ja | 198 | 1 | 198 | 1 | 4.096 | fehlt | 29 | ✔✔ |
| 84 | Modular Lost Ruins Kit Felsen | SM_Rock_Debris_1X1_1 | ja | 479 | 4 | 448 | 1 | 4.096 | fehlt | 34 | ✔✔ |
| 85 | Modular Lost Ruins Kit Felsen | SM_Rock_Debris_1X1_2 | ja | 547 | 4 | 538 | 1 | 4.096 | fehlt | 42 | ✔✔ |
| 86 | Modular Lost Ruins Kit Felsen | SM_Rock_Debris_1X1_3 | ja | 533 | 4 | 529 | 1 | 4.096 | fehlt | 22 | ✔✔ |
| 87 | Modular Lost Ruins Kit Felsen | SM_Rock_Debris_1X1_4 | ja | 720 | 4 | 647 | 1 | 4.096 | fehlt | 41 | ✔✔ |
| 88 | Modular Lost Ruins Kit Felsen | SM_Rock_Debris_2X1 | ja | 406 | 4 | 404 | 1 | 4.096 | fehlt | 52 | ✔✔ |
| 89 | Modular Lost Ruins Kit Felsen | SM_Rock_Debris_4X4 | ja | 4.317 | 4 | 2.912 | 1 | 4.096 | fehlt | 43 | ✔✔ |
| 90 | Modular Lost Ruins Kit Felsen | SM_Rock_Debris_4X4_1 | ja | 2.411 | 4 | 1.618 | 1 | 4.096 | fehlt | 35 | ✔✔ |
| 91 | Brushify Felsen | S_StoneWell_01 | ja | 16.088 | 6 | 1.439 | 8 | 4.096 | ja | 250 | ✔ |
| 92 | Brushify Felsen | S_Pebbles_01 | nein | – | 5 | 84 | 1 | 4.096 | ja | 8 | ✔✔ |
| 93 | Brushify Felsen | S_Pebbles_01_beach | nein | – | 5 | 84 | 1 | 4.096 | ja | 8 | ✔✔ |
| 94 | Brushify Felsen | S_Pebbles_01_dry | nein | – | 5 | 84 | 1 | 4.096 | ja | 8 | ✔✔ |
| 95 | Brushify Felsen | S_Pebbles_01_mud | nein | – | 5 | 84 | 1 | 4.096 | ja | 8 | ✔✔ |
| 96 | Brushify Felsen | S_Pebbles_01_snow | nein | – | 5 | 84 | 1 | 4.096 | ja | 8 | ✔✔ |
| 97 | Brushify Felsen | S_Rock_01 | nein | – | 5 | 7.348 | 1 | 4.096 | ja | 111 | ✔✔ |
| 98 | Brushify Felsen | S_Rock_02 | nein | – | 5 | 8.964 | 1 | 4.096 | ja | 129 | ✔✔ |
| 99 | Brushify Felsen | S_Rock_02_Desert | nein | – | 5 | 8.964 | 1 | 4.096 | ja | 129 | ✔✔ |
| 100 | Brushify Felsen | S_Rock_02_Snow | nein | – | 5 | 8.964 | 1 | 4.096 | ja | 129 | ✔✔ |
| 101 | Brushify Felsen | S_Rock_03 | nein | – | 5 | 15.446 | 1 | 4.096 | ja | 111 | ✔✔ |
| 102 | Brushify Felsen | S_Rock_03_Desert | nein | – | 5 | 15.446 | 1 | 4.096 | ja | 111 | ✔✔ |
| 103 | Brushify Felsen | S_Rock_03_Snow | nein | – | 5 | 15.446 | 1 | 4.096 | ja | 111 | ✔✔ |
| 104 | Brushify Felsen | S_Rock_04 | nein | – | 5 | 11.014 | 1 | 4.096 | ja | 116 | ✔✔ |
| 105 | Brushify Felsen | S_Rock_04_Desert | nein | – | 5 | 11.014 | 1 | 4.096 | ja | 116 | ✔✔ |
| 106 | Brushify Felsen | S_Rock_04_Snow | nein | – | 5 | 11.014 | 1 | 4.096 | ja | 116 | ✔✔ |
| 107 | Brushify Felsen | S_Rock_05 | nein | – | 5 | 20.397 | 1 | 4.096 | ja | 190 | ✔ |
| 108 | Brushify Felsen | S_Rock_05_Desert | nein | – | 5 | 20.397 | 1 | 4.096 | ja | 190 | ✔ |
| 109 | Brushify Felsen | S_Rock_05_Snow | nein | – | 5 | 20.397 | 1 | 4.096 | ja | 190 | ✔ |
| 110 | Brushify Felsen | S_Rock_06 | nein | – | 5 | 15.752 | 1 | 4.096 | ja | 123 | ✔✔ |
| 111 | Brushify Felsen | S_Rock_06_Desert | nein | – | 5 | 15.752 | 1 | 4.096 | ja | 123 | ✔✔ |
| 112 | Brushify Felsen | S_Rock_06_Snow | nein | – | 5 | 15.752 | 1 | 4.096 | ja | 123 | ✔✔ |
| 113 | Brushify Felsen | S_Cliff_Slab_01 | nein | – | 5 | 3.328 | 1 | 4.096 | ja | 68 | ✔✔ |
| 114 | Brushify Felsen | S_Cliff_Slab_01_Desert | nein | – | 5 | 3.328 | 1 | 4.096 | ja | 68 | ✔✔ |
| 115 | Brushify Felsen | S_Cliff_Slab_01_Snow | nein | – | 5 | 3.328 | 1 | 4.096 | ja | 68 | ✔✔ |
| 116 | Brushify Felsen | S_Cliff_Slab_02 | nein | – | 5 | 832 | 1 | 4.096 | ja | 122 | ✔✔ |
| 117 | Brushify Felsen | S_Cliff_Slab_02_Desert | nein | – | 5 | 832 | 1 | 4.096 | ja | 122 | ✔✔ |
| 118 | Brushify Felsen | S_Cliff_Slab_02_Snow | nein | – | 5 | 832 | 1 | 4.096 | ja | 122 | ✔✔ |
| 119 | Brushify Felsen | S_Cliff_Slab_03 | nein | – | 5 | 2.508 | 1 | 4.096 | ja | 286 | ✔✔ |
| 120 | Brushify Felsen | S_FantasyRock_01 | nein | – | 5 | 148.936 | 2 | 8.192 | Netz | 620 | ✘ |
| 121 | Brushify Felsen | S_FantasyRock_01_Var02 | nein | – | 5 | 56.859 | 2 | 8.192 | Netz | 579 | ✘ |
| 122 | Brushify Felsen | S_FantasyRock_02 | nein | – | 5 | 15.422 | 1 | 4.096 | ja | 372 | ✔✔ |
| 123 | Brushify Felsen | S_FantasyRock_02_Cluster | nein | – | 6 | 69.881 | 1 | 4.096 | ja | 412 | ✘ |
| 124 | Kite Demo Felsen | SM_Cliff01 | nein | – | 4 | 29.154 | 1 | 8.192 | ja | 1562 | ✔ |
| 125 | Kite Demo Felsen | SM_GroundRevealRock001 | nein | – | 4 | 13.536 | 1 | 8.192 | ja | 65 | ✔ |
| 126 | Kite Demo Felsen | LargeVolcanicRock_001 | nein | – | 4 | 16.257 | 1 | 8.192 | ja | 175 | ✔ |
| 127 | Kite Demo Felsen | LargeVolcanicRock_002 | nein | – | 4 | 16.257 | 1 | 8.192 | ja | 198 | ✔ |
| 128 | Kite Demo Felsen | LargeVolcanicRock_004 | nein | – | 4 | 16.257 | 1 | 8.192 | ja | 168 | ✔ |
| 129 | Kite Demo Felsen | Medium_Boulder_001 | nein | – | 4 | 4.136 | 1 | 4.096 | ja | 130 | ✔✔ |
| 130 | Kite Demo Felsen | Medium_Boulder_LowPoly | nein | – | 4 | 2.712 | 1 | 4.096 | ja | 141 | ✔✔ |
| 131 | Kite Demo Felsen | SM_MountainRock | nein | – | 4 | 9.088 | 1 | 8.192 | ja | 290 | ✔ |
| 132 | Kite Demo Felsen | SM_MountainRock_Closed | nein | – | 4 | 15.320 | 1 | 8.192 | ja | 384 | ✔ |
| 133 | Kite Demo Felsen | SM_River_Rock_01 | nein | – | 4 | 2.038 | 1 | 4.096 | ja | 39 | ✔✔ |
| 134 | Kite Demo Felsen | Scree_001 | nein | – | 4 | 33.855 | 1 | 8.192 | ja | 47 | ✔ |
| 135 | Kite Demo Felsen | Scree_001_A | nein | – | 4 | 15.566 | 1 | 8.192 | ja | 49 | ✔ |
| 136 | Kite Demo Felsen | Scree_001_B | nein | – | 4 | 20.218 | 1 | 8.192 | ja | 52 | ✔ |
| 137 | Kite Demo Felsen | SM_Scree002_Bend | nein | – | 3 | 27.354 | 1 | 8.192 | ja | 72 | ✔ |
| 138 | Kite Demo Felsen | SM_Scree002_NEW | nein | – | 4 | 27.354 | 1 | 8.192 | ja | 54 | ✔ |
| 139 | Kite Demo Felsen | SM_Scree002a | nein | – | 4 | 15.425 | 1 | 8.192 | ja | 54 | ✔ |
| 140 | Kite Demo Felsen | SM_Scree002b | nein | – | 4 | 11.947 | 1 | 8.192 | ja | 55 | ✔ |
| 141 | Ruined Crypt Steine | sm_GroundRocks_01_01 | ja | 4.954 | 3 | 3.655 | 1 | 4.096 | ja | 13 | ✔✔ |
| 142 | Ruined Crypt Steine | sm_GroundRocks_01_02 | ja | 4.488 | 4 | 3.252 | 1 | 4.096 | ja | 21 | ✔✔ |
| 143 | Ruined Crypt Steine | sm_GroundStones_01_01 | ja | 3.566 | 4 | 1.326 | 1 | 2.048 | ja | 12 | ✔✔ |
| 144 | Ruined Crypt Steine | sm_GroundStones_01_02 | ja | 3.517 | 4 | 1.721 | 1 | 2.048 | ja | 13 | ✔✔ |
| 145 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_BigRock_01_01 | ja | 18.620 | 4 | 8.876 | 7 | 4.096 | ja | 1246 | ✔ |
| 146 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_BigRock_01_02 | ja | 6.997 | 4 | 4.409 | 7 | 4.096 | ja | 621 | ✔ |
| 147 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_BigRock_01_03 | ja | 4.893 | 4 | 3.418 | 6 | 4.096 | ja | 420 | ✔ |
| 148 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_BigRock_02_01 | ja | 32.294 | 4 | 9.463 | 8 | 4.096 | ja | 782 | ✔ |
| 149 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_BigRock_03_01 | ja | 18.967 | 4 | 7.139 | 5 | 4.096 | ja | 999 | ✔ |
| 150 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_BigRock_04_01 | ja | 5.131 | 4 | 2.442 | 4 | 4.096 | ja | 907 | ✔ |
| 151 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_BigRock_04_02 | ja | 8.443 | 4 | 3.653 | 4 | 4.096 | ja | 1084 | ✔ |
| 152 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_BigRock_04_03 | ja | 12.328 | 4 | 3.834 | 4 | 4.096 | ja | 1012 | ✔ |
| 153 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_BigRock_04_04 | ja | 19.409 | 4 | 5.317 | 4 | 4.096 | ja | 922 | ✔ |
| 154 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_01_01 | ja | 590 | 4 | 466 | 1 | 2.048 | ja | 27 | ✔✔ |
| 155 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_01_02 | ja | 1.090 | 4 | 852 | 1 | 2.048 | ja | 30 | ✔✔ |
| 156 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_01_03 | ja | 1.350 | 4 | 1.010 | 1 | 2.048 | ja | 32 | ✔✔ |
| 157 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_01_04 | ja | 634 | 4 | 448 | 1 | 2.048 | ja | 33 | ✔✔ |
| 158 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_01_05 | ja | 540 | 4 | 380 | 1 | 2.048 | ja | 27 | ✔✔ |
| 159 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_01_06 | ja | 902 | 4 | 600 | 1 | 2.048 | ja | 26 | ✔✔ |
| 160 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_01_07 | ja | 924 | 4 | 592 | 1 | 2.048 | ja | 23 | ✔✔ |
| 161 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_01_08 | ja | 700 | 4 | 482 | 1 | 2.048 | ja | 24 | ✔✔ |
| 162 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_02_01 | ja | 384 | 4 | 294 | 1 | 4.096 | ja | 48 | ✔✔ |
| 163 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_02_02 | ja | 404 | 4 | 330 | 1 | 4.096 | ja | 45 | ✔✔ |
| 164 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_02_03 | ja | 348 | 4 | 306 | 1 | 4.096 | ja | 51 | ✔✔ |
| 165 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_02_04 | ja | 442 | 4 | 344 | 1 | 4.096 | ja | 43 | ✔✔ |
| 166 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_02_05 | ja | 376 | 4 | 298 | 1 | 4.096 | ja | 25 | ✔✔ |
| 167 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_02_06 | ja | 380 | 4 | 316 | 1 | 4.096 | ja | 46 | ✔✔ |
| 168 | Temples of Cambodia Steinquader (Steinbruch-Ersatz) | sm_StoneBlocks_02_07 | ja | 384 | 4 | 306 | 1 | 4.096 | ja | 45 | ✔✔ |
| 169 | NEU Paragon Felsen (Nordic + Agora) | SM_Agelsjon02_Cliff | nein | – | 1 | 6.416 | 1 | 8.192 | fehlt | 245 | ✘ |
| 170 | NEU Paragon Felsen (Nordic + Agora) | SM_Agelsjon_Rock_1 | nein | – | 2 | 3.218 | 1 | 4.096 | Netz | 246 | ✔ |
| 171 | NEU Paragon Felsen (Nordic + Agora) | SM_Agelsjon_Rock_2_WB | nein | – | 2 | 3.288 | 2 | 4.096 | Netz | 246 | ✔ |
| 172 | NEU Paragon Felsen (Nordic + Agora) | SM_Agelsjon_Rock_Boulder_1 | nein | – | 3 | 4.984 | 1 | 4.096 | ja | 228 | ✔✔ |
| 173 | NEU Paragon Felsen (Nordic + Agora) | SM_Burnhope_Rock_01 | nein | – | 4 | 2.038 | 1 | 4.096 | ja | 39 | ✔✔ |
| 174 | NEU Paragon Felsen (Nordic + Agora) | SM_GroundRevealRock001 | nein | – | 3 | 6.768 | 1 | 8.192 | Netz | 65 | ✔ |
| 175 | NEU Paragon Felsen (Nordic + Agora) | SM_GroundRevealRock010 | nein | – | 2 | 11.518 | 1 | 8.192 | ja | 67 | ✔ |
| 176 | NEU Paragon Felsen (Nordic + Agora) | SM_GroundRevealRock_Cliff | nein | – | 4 | 7.837 | 1 | 8.192 | ja | 73 | ✔ |
| 177 | NEU Paragon Felsen (Nordic + Agora) | SM_GroundRevealRock_CliffBent | nein | – | 4 | 7.837 | 1 | 8.192 | ja | 79 | ✔ |
| 178 | NEU Paragon Felsen (Nordic + Agora) | SM_LargePlainsBoulder002 | nein | – | 3 | 13.998 | 1 | 8.192 | fehlt | 273 | ✔ |
| 179 | NEU Paragon Felsen (Nordic + Agora) | SM_Scree002_NEW | nein | – | 4 | 27.354 | 1 | 8.192 | fehlt | 54 | ✔ |
| 180 | NEU Paragon Felsen (Nordic + Agora) | SM_Scree002b | nein | – | 2 | 4.181 | 1 | 8.192 | Netz | 55 | ✔ |
| 181 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_01 | nein | – | 4 | 5.313 | 1 | 4.096 | ja | 538 | ✔✔ |
| 182 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_02 | nein | – | 3 | 2.666 | 1 | 4.096 | ja | 303 | ✔✔ |
| 183 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_03 | nein | – | 2 | 4.047 | 1 | 4.096 | ja | 433 | ✔ |
| 184 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_04 | nein | – | 1 | 1.342 | 1 | 4.096 | ja | 64 | ✘ |
| 185 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_05 | nein | – | 1 | 1.122 | 1 | 4.096 | ja | 67 | ✘ |
| 186 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_06 | nein | – | 1 | 1.471 | 1 | 4.096 | ja | 72 | ✘ |
| 187 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_07 | nein | – | 1 | 1.850 | 1 | 4.096 | ja | 70 | ✘ |
| 188 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_08 | nein | – | 1 | 668 | 1 | 4.096 | ja | 12 | ✘ |
| 189 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_Corner_01 | nein | – | 3 | 1.919 | 1 | 4.096 | ja | 249 | ✔✔ |
| 190 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_Small_01 | nein | – | 1 | 1.690 | 1 | 4.096 | ja | 229 | ✘ |
| 191 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_Small_02 | nein | – | 1 | 942 | 1 | 4.096 | ja | 137 | ✘ |
| 192 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_Small_03 | nein | – | 1 | 1.335 | 1 | 4.096 | ja | 117 | ✘ |
| 193 | NEU Paragon Felsen (Nordic + Agora) | SM_RockNordic_Small_04 | nein | – | 1 | 2.234 | 1 | 4.096 | ja | 138 | ✘ |
| 194 | NEU MGE Felsvorsprünge | SM_RockWall | ja | 6.542 | 6 | 4.867 | 1 | 4.096 | ja | 66 | ✔✔ |
| 195 | NEU MGE Felsvorsprünge | SM_SmallOutcrop | ja | 40.848 | 4 | 1.373 | 3 | 4.096 | Netz | 294 | ✔✔ |
| 196 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Debris_Rocks_1 | nein | – | 4 | 1.112 | 1 | 2.048 | ja | 17 | ✔✔ |
| 197 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Debris_Rocks_2 | nein | – | 4 | 970 | 1 | 2.048 | ja | 17 | ✔✔ |
| 198 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Debris_Rocks_3 | nein | – | 4 | 1.738 | 1 | 2.048 | ja | 17 | ✔✔ |
| 199 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Rock_Medium_1 | nein | – | 4 | 3.898 | 1 | 2.048 | ja | 190 | ✔✔ |
| 200 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Rock_Medium_2 | nein | – | 4 | 4.720 | 1 | 2.048 | ja | 218 | ✔✔ |
| 201 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Rock_Medium_3 | nein | – | 4 | 4.750 | 1 | 2.048 | ja | 264 | ✔✔ |
| 202 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Rock_Medium_4 | nein | – | 4 | 5.054 | 1 | 2.048 | ja | 264 | ✔✔ |
| 203 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Rock_Medium_5 | nein | – | 4 | 6.492 | 1 | 2.048 | ja | 256 | ✔✔ |
| 204 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Rock_Small_1 | nein | – | 4 | 674 | 1 | 2.048 | ja | 118 | ✔✔ |
| 205 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Rock_Small_2 | nein | – | 4 | 498 | 1 | 2.048 | ja | 76 | ✔✔ |
| 206 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Rock_Small_3 | nein | – | 4 | 838 | 1 | 2.048 | ja | 94 | ✔✔ |
| 207 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Rock_Small_4 | nein | – | 4 | 540 | 1 | 2.048 | ja | 59 | ✔✔ |
| 208 | NEU Post Apocalyptic District Felsen (Platte F, Lizenz ?) | SM_Rock_Small_5 | nein | – | 4 | 392 | 1 | 2.048 | ja | 60 | ✔✔ |
| 209 | NEU Abandoned Hut Findlinge (Platte F, Lizenz ?) | SM_Boulder1 | nein | – | 3 | 8.472 | 1 | 4.096 | ja | 535 | ✔✔ |
| 210 | NEU Abandoned Hut Findlinge (Platte F, Lizenz ?) | SM_Boulder2 | nein | – | 3 | 5.868 | 1 | 4.096 | ja | 457 | ✔✔ |
| 211 | NEU Abandoned Hut Findlinge (Platte F, Lizenz ?) | SM_Boulder3 | nein | – | 3 | 6.042 | 1 | 4.096 | ja | 645 | ✔✔ |
| 212 | NEU Abandoned Hut Findlinge (Platte F, Lizenz ?) | SM_Boulder4 | nein | – | 3 | 20.015 | 1 | 4.096 | ja | 1783 | ✔ |
| 213 | NEU Old Mine (Quixel) | SM_Des_Pak_Patch_Ground_Rocky_06 | ja | 999.999 | 1 | 26.342 | 1 | 2.048 | fehlt | 15 | ✔ |
| 214 | NEU Old Mine (Quixel) | SM_Des_Wes_Rock_Sand_Weathered_25 | ja | 498.820 | 1 | 17.278 | 1 | 2.048 | fehlt | 39 | ✔ |
| 215 | NEU Old Mine (Quixel) | SM_For_Tro_Rock_S_03 | ja | 4.978 | 5 | 1.714 | 1 | 1.024 | fehlt | 7 | ✔✔ |
| 216 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Cluster_Ledge_Rock_M_01 | ja | 1.998.128 | 1 | 9.561 | 1 | 2.048 | ja | 46 | ⚠ |
| 217 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Cluster_Rock_M_06 | ja | 997.987 | 1 | 10.668 | 1 | 2.048 | ja | 51 | ✔ |
| 218 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Cluster_Rock_M_07 | ja | 998.309 | 1 | 23.783 | 1 | 2.048 | ja | 24 | ✔ |
| 219 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Cluster_Rock_S_02 | ja | 998.611 | 1 | 14.621 | 1 | 2.048 | ja | 45 | ✔ |
| 220 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Cluster_Rock_S_05 | ja | 1.000.241 | 1 | 11.076 | 1 | 1.024 | ja | 52 | ⚠ |
| 221 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Ledge_Rock_L_01 | ja | 999.013 | 1 | 13.204 | 1 | 4.096 | ja | 213 | ✔ |
| 222 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Ledge_Rock_M_01 | ja | 999.532 | 1 | 13.888 | 1 | 2.048 | ja | 152 | ✔ |
| 223 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Ledge_Rock_M_03 | ja | 999.126 | 1 | 7.187 | 1 | 2.048 | ja | 93 | ✔ |
| 224 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Ledge_Rock_S_01 | ja | 999.227 | 1 | 6.439 | 1 | 2.048 | ja | 93 | ✔ |
| 225 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Pile_Rock_S_01 | ja | 999.987 | 1 | 52.781 | 1 | 2.048 | ja | 29 | ✔ |
| 226 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_M_01 | ja | 999.996 | 1 | 9.654 | 1 | 1.024 | ja | 46 | ✔ |
| 227 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_M_06 | ja | 999.994 | 1 | 6.592 | 1 | 1.024 | ja | 80 | ✔ |
| 228 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_01 | ja | 997.883 | 1 | 5.896 | 1 | 1.024 | ja | 9 | ✔ |
| 229 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_02 | ja | 999.919 | 1 | 4.628 | 1 | 1.024 | ja | 14 | ✔ |
| 230 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_03 | ja | 976.571 | 1 | 6.986 | 1 | 1.024 | ja | 13 | ✔ |
| 231 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_04 | ja | 999.826 | 1 | 3.310 | 1 | 1.024 | ja | 16 | ✔ |
| 232 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_05 | ja | 999.389 | 1 | 4.200 | 1 | 1.024 | ja | 20 | ✔ |
| 233 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_07 | ja | 985.411 | 1 | 5.213 | 1 | 1.024 | ja | 8 | ✔ |
| 234 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_08 | ja | 999.828 | 1 | 5.128 | 1 | 1.024 | ja | 21 | ✔ |
| 235 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_09 | ja | 999.985 | 1 | 4.058 | 1 | 1.024 | ja | 20 | ✔ |
| 236 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_10 | ja | 999.813 | 1 | 5.218 | 1 | 1.024 | ja | 14 | ✔ |
| 237 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_11 | ja | 999.874 | 1 | 5.561 | 1 | 1.024 | ja | 18 | ✔ |
| 238 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_14 | ja | 999.916 | 1 | 6.684 | 1 | 1.024 | ja | 25 | ✔ |
| 239 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_15 | ja | 999.938 | 1 | 5.442 | 1 | 1.024 | ja | 25 | ✔ |
| 240 | NEU Slate Quarry (Quixel) | SM_Qua_Sla_Rock_S_16 | ja | 1.999.972 | 1 | 7.530 | 1 | 2.048 | ja | 64 | ⚠ |
| 241 | NEU Real Stones Pack 01 | SM_Stone_01 | nein | – | 3 | 8.000 | 1 | 4.096 | ja | 129 | ✔✔ |
| 242 | NEU Real Stones Pack 01 | SM_Stone_02 | nein | – | 3 | 8.000 | 1 | 4.096 | ja | 146 | ✔✔ |
| 243 | NEU Real Stones Pack 01 | SM_Stone_03 | nein | – | 3 | 8.000 | 1 | 4.096 | ja | 144 | ✔✔ |
| 244 | NEU Real Stones Pack 01 | SM_Stone_04 | nein | – | 3 | 8.000 | 1 | 4.096 | ja | 130 | ✔✔ |
| 245 | NEU Real Stones Pack 01 | SM_Stone_05 | nein | – | 3 | 8.000 | 1 | 4.096 | ja | 160 | ✔✔ |
| 246 | NEU Real Stones Pack 01 | SM_Stone_06 | nein | – | 3 | 8.000 | 1 | 4.096 | ja | 101 | ✔✔ |
| 247 | NEU Real Stones Pack 01 | SM_Stone_07 | nein | – | 3 | 7.998 | 1 | 4.096 | ja | 192 | ✔✔ |
| 248 | NEU Real Stones Pack 01 | SM_Stone_08 | nein | – | 3 | 8.000 | 1 | 4.096 | ja | 236 | ✔✔ |
| 249 | NEU Rock Collection 04 | SM_Rock_01 | nein | – | 1 | 13.904 | 1 | 4.096 | Netz | 169 | ✘ |
| 250 | NEU Rock Collection 04 | SM_Rock_02 | nein | – | 1 | 15.944 | 1 | 4.096 | Netz | 201 | ✘ |
| 251 | NEU Rock Collection 04 | SM_Rock_03 | nein | – | 1 | 9.962 | 1 | 4.096 | Netz | 239 | ✘ |
| 252 | NEU Rock Collection 04 | SM_Rock_04 | nein | – | 1 | 24.914 | 1 | 4.096 | Netz | 178 | ✘ |
| 253 | NEU Rock Collection 04 | SM_Rock_05 | nein | – | 1 | 24.932 | 1 | 4.096 | Netz | 190 | ✘ |
| 254 | NEU Rock Collection 04 | SM_Rock_06 | nein | – | 1 | 11.936 | 1 | 4.096 | Netz | 214 | ✘ |
| 255 | NEU Rock Collection 04 | SM_Rock_07 | nein | – | 1 | 19.948 | 1 | 4.096 | Netz | 231 | ✘ |
| 256 | NEU Forest Path Fels (Megascans) | Aset_rock_granite_M_pkeeM_LOD0 | nein | – | 6 | 6.902 | 2 | 8.192 | ja | 95 | ✔ |
| 257 | NEU Forest Path Fels (Megascans) | Sctr_rock_granite_T_phxuF_LOD0_Aset_scatter_rock_T_phxuF_000_LOD0 | nein | – | 4 | 674 | 2 | 8.192 | ja | 6 | ✔ |
| 258 | NEU Forest Path Fels (Megascans) | Sctr_rock_granite_T_phxuF_LOD0_Aset_scatter_rock_T_phxuF_001_LOD0 | nein | – | 4 | 624 | 2 | 8.192 | ja | 5 | ✔ |
| 259 | NEU Forest Path Fels (Megascans) | Sctr_rock_granite_T_phxuF_LOD0_Aset_scatter_rock_T_phxuF_002_LOD0 | nein | – | 4 | 692 | 2 | 8.192 | ja | 6 | ✔ |
| 260 | NEU Forest Path Fels (Megascans) | Sctr_rock_granite_T_phxuF_LOD0_Aset_scatter_rock_T_phxuF_003_LOD0 | nein | – | 4 | 606 | 2 | 8.192 | ja | 9 | ✔ |
| 261 | NEU Forest Path Fels (Megascans) | Sctr_rock_granite_T_phxuF_LOD0_Aset_scatter_rock_T_phxuF_004_LOD0 | nein | – | 4 | 490 | 2 | 8.192 | ja | 3 | ✔ |
| 262 | NEU Forest Path Fels (Megascans) | Sctr_rock_granite_T_phxuF_LOD0_Aset_scatter_rock_T_phxuF_005_LOD0 | nein | – | 4 | 470 | 2 | 8.192 | ja | 3 | ✔ |
| 263 | NEU Forest Path Fels (Megascans) | Sctr_rock_granite_T_phxuF_LOD0_Aset_scatter_rock_T_phxuF_006_LOD0 | nein | – | 4 | 296 | 2 | 8.192 | ja | 4 | ✔ |
| 264 | NEU Forest Path Fels (Megascans) | Sctr_rock_granite_T_phxuF_LOD0_Aset_scatter_rock_T_phxuF_007_LOD0 | nein | – | 4 | 464 | 2 | 8.192 | ja | 4 | ✔ |
| 265 | NEU Forest Path Fels (Megascans) | Sctr_rock_granite_T_phxuF_LOD0_Aset_scatter_rock_T_phxuF_008_LOD0 | nein | – | 4 | 360 | 2 | 8.192 | ja | 4 | ✔ |
| 266 | NEU Forest Path Fels (Megascans) | Sctr_rock_granite_T_phxuF_LOD0_Aset_scatter_rock_T_phxuF_009_LOD0 | nein | – | 4 | 364 | 2 | 8.192 | ja | 4 | ✔ |
