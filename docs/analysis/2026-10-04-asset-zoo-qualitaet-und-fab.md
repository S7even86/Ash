# Asset-Zoo: Qualität, Leistung und fehlende Assets (04.10.2026)

Stand: Neuaufbau der Karte am 04.10. nach dem Ressourcen-Tausch von Mapbau. Quelle: `Ash/Saved/asset_zoo_stats.json` (Tris = Dreiecke LOD0 bzw. Nanite-Quelle; Tex = größte Textur; Tex-MB = grobe Schätzung unkomprimiert über alle Material-Texturen inkl. Elternmaterial, eher zu hoch). Figuren und Skelett-Meshes ohne Dreieckszahl (API liefert 0).

## 1. Befund in Kürze

**Leistungsrisiken im Tal**
- **Buche Beech_04: 972.000 Dreiecke, 8K-Texturen, 7 LODs** (Quixel). Beech_02 269k, Beech_03 84k. Nanite ist an, die Geometrie trägt, aber 8K-Texturen auf 4 Arten kosten Speicher und Streaming. Empfehlung: Texturen auf 4K begrenzen (LOD-Bias) oder nur zwei Buchenarten nutzen.
- **Brushify-Kiefern 91–95k und Fichte Fir_01 109k Dreiecke OHNE Nanite** (5 LODs). Bei rund 4.600 Bäumen im Tal die teuersten Meshes. Empfehlung: Nanite für die Brushify-Bäume einschalten (Brushify-Doku, Tutorial „Enable Nanite“) oder Fir_01 und Pine_02 durch die leichteren Fir_02/03 ersetzen.
- **Erledigt durch Mapbau (04.10. nachmittags):** Büsche (SM_AshBush_*_v3, ~2,3k Tris), Lehm (SM_AshClay_Mound), Kupfer und Eisen (Material M_Ash_Erzfels) und Brennnessel (SM_AshHerb_Nettle) haben jetzt Nanite.
- **Noch ohne Nanite:** Beere (1,9k, 4 LODs, ~900 Triebe), Moos (jetzt MAE SM_Mossy_Small_Rock_b, 2k), Schafgarbe (jetzt Brushify S_Flowers_01_Large, 2k). Als Foliage-Instanzen tragbar; Nanite wäre günstiger.
- Brushify Fort 59k, Palisade 52k, Schmiede-Ofen 36k: Nanite an, 4K, als Einzelstücke unkritisch.

**Qualitätsschwächen**
- Alle 17 roten Objekte (ESRPG) sind Low-Poly-Stil: Werkbank 3.280 Tris mit 4K-Texturen, Keule 130 Tris, Loot-Sack 381 Tris. Sie fallen neben Brushify und MGE auf.
- Grasbüschel (MGE, 360 Tris, Nanite) sind absichtlich leicht, optisch gut, kein Problem.
- Weapon_Pack-Kandidaten (Axt, Schwert, Speer, 340–370 Tris, 2K): sauber, aber einfach; für die Ich-Sicht grenzwertig.

## 2. Tabelle je Reihe

### 01 Baeume
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Eiche Oak | im Tal | MAE | 5076 | ja | 5 | 4 | 4096 | 920.4 | gut | ok |
| Eiche Oak_b | im Tal | MAE | 4222 | ja | 4 | 4 | 4096 | 1143.8 | gut | ok |
| Eiche Oak_c | im Tal | MAE | 4991 | ja | 4 | 4 | 4096 | 1090.6 | gut | ok |
| Eiche Oak_d | im Tal | MAE | 5148 | ja | 4 | 4 | 4096 | 1090.6 | gut | ok |
| Eiche Oak_e | im Tal | MAE | 3902 | ja | 5 | 4 | 4096 | 1090.6 | gut | ok |
| Eiche Oak_f | im Tal | MAE | 3298 | ja | 5 | 4 | 4096 | 1090.6 | gut | ok |
| Buche Beech_01 | im Tal | Quixel | 10433 | ja | 7 | 5 | 8192 | 3027.3 | hoch, aber teuer | 8K-Texturen, 5 Materialien |
| Buche Beech_02 | im Tal | Quixel | 269428 | ja | 7 | 5 | 8192 | 3027.3 | hoch, aber teuer | 269k Tris, 8K-Texturen, 5 Materialien |
| Buche Beech_03 | im Tal | Quixel | 83881 | ja | 7 | 4 | 8192 | 2516.5 | hoch, aber teuer | 8K-Texturen |
| Buche Beech_04 | im Tal | Quixel | 972734 | ja | 7 | 5 | 8192 | 3027.3 | hoch, aber teuer | 972k Tris, 8K-Texturen, 5 Materialien |
| Fichte gruen Spruce | im Tal | Ash | 7927 | ja | 5 | 4 | 4096 | 564.1 | gut | ok |
| Fichte gruen Spruce_02 | im Tal | Ash | 12826 | ja | 5 | 4 | 4096 | 564.1 | gut | ok |
| Fichte gruen Spruce_03 | im Tal | Ash | 10604 | ja | 5 | 4 | 4096 | 564.1 | gut | ok |
| Fichte Brushify Fir_01 | im Tal | Brushify | 108792 | nein | 5 | 2 | 4096 | 421.7 | hoch, aber teuer | 108k Tris ohne Nanite |
| Fichte Brushify Fir_02 | im Tal | Brushify | 7160 | nein | 5 | 2 | 4096 | 421.7 | gut | kein Nanite |
| Fichte Brushify Fir_03 | im Tal | Brushify | 2470 | nein | 5 | 2 | 4096 | 421.7 | gut | ok |
| Kiefer Pine_01 | im Tal | Brushify | 93242 | nein | 5 | 2 | 4096 | 421.7 | hoch, aber teuer | 93k Tris ohne Nanite |
| Kiefer Pine_02 | im Tal | Brushify | 95400 | nein | 5 | 3 | 4096 | 424.4 | hoch, aber teuer | 95k Tris ohne Nanite |
| Kiefer Pine_03 | im Tal | Brushify | 91665 | nein | 5 | 3 | 4096 | 421.7 | hoch, aber teuer | 91k Tris ohne Nanite |
| ESRPG Palme (nie benutzt) | Vorlage | ESRPG | 1335 | nein | 2 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |

### 02 Sammelpflanzen
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| ESRPG Paprika (alter Beeren-Platzhalter) | alt | ESRPG | 4284 | nein | 4 | 2 | 256 | 0.3 | niedrig (Low-Poly-Stil) | ok |
| Beere | im Tal | PN | 1920 | nein | 4 | 1 | 4096 | 255.4 | gut | ok |
| Moos | im Tal | MAE | 1997 | nein | 4 | 1 | 4096 | 234.1 | gut | ok |
| Brennnessel | im Tal | Ash | 778 | ja | 1 | 2 | 4096 | 493.5 | gut | ok |
| Schafgarbe | im Tal | Brushify | 1986 | nein | 5 | 1 | 4096 | 95.8 | gut | ok |
| Busch S (Stoecke/Fasern) | im Tal | Ash | 2369 | ja | 1 | 1 | 4096 | 537.3 | gut | ok |
| Busch M (Stoecke/Fasern) | im Tal | Ash | 2257 | ja | 1 | 3 | 4096 | 857.2 | gut | ok |
| Busch L (Stoecke/Fasern) | im Tal | Ash | 2332 | ja | 1 | 1 | 4096 | 537.3 | gut | ok |
| Grasbueschel A (Fasern) | im Tal | MGE | 369 | ja | 5 | 1 | 4096 | 254.5 | gut | ok |
| Grasbueschel B (Fasern) | im Tal | MGE | 362 | ja | 5 | 1 | 4096 | 254.5 | gut | ok |
| ESRPG Lehm | alt | ESRPG | 50 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Lehm | im Tal | Ash | 1372 | ja | 6 | 1 | 4096 | 276.6 | gut | ok |
| Sand (ESRPG) | Vorlage | ESRPG | 50 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |

### 03 Stein und Erz
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Stein 01 | im Tal | MAE | 7667 | ja | 5 | 1 | 4096 | 212.8 | gut | ok |
| Stein 02 | im Tal | Brushify | 2470 | ja | 5 | 1 | 4096 | 256.7 | gut | ok |
| ESRPG Erzfels | alt | ESRPG | 248 | nein | 1 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Kupfer | im Tal | Ash | 7667 | ja | 5 | 1 | 4096 | 127.7 | gut | ok |
| Eisen | im Tal | Ash | 2470 | ja | 5 | 1 | 4096 | 191.5 | gut | ok |

### 04 Kadaver und Loot
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Kadaver | Testkarte | ESRPG | 381 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Loot-Beutel (Tod) | ESRPG im Spiel | ESRPG | 381 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Kandidat Beutel | Kandidat | Vendor | 4544 | nein | 4 | 1 | 2048 | 63.8 | gut | ok |
| Kandidat Sack | Kandidat | Vendor | 2014 | nein | 3 | 1 | 2048 | 106.5 | gut | ok |
| Kandidat Kadaver: Wolf | Kandidat | Vendor | 6210 | – | None | 2 | 4096 | 255.4 | gut | ok |

### 05 Stationen
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Lagerfeuer | ESRPG im Spiel | Ash | – | – | – | – | – | – | – | keine Daten |
| Kandidat Lagerfeuer | Kandidat | Brushify | 1474 | ja | 4 | 1 | 4096 | 256.7 | gut | ok |
| Werkbank | ESRPG im Spiel | ESRPG | 3280 | nein | 4 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Kandidat Werkbank: Tisch | Kandidat | Vendor | 660 | nein | 1 | 1 | 2048 | 63.8 | gut | ok |
| Kandidat Amboss | Kandidat | MGE | 3925 | ja | 6 | 1 | 4096 | 283.4 | gut | ok |
| Moerser | Testkarte | ESRPG | 838 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Kandidat Moerser | Kandidat | Vendor | 1612 | nein | 4 | 1 | 2048 | 127.7 | gut | ok |
| Brunnen nutzbar | Testkarte | ESRPG | 3020 | nein | 3 | 2 | 4096 | 240.1 | niedrig (Low-Poly-Stil) | ok |
| Dorfbrunnen (ohne Funktion) | Deko | Brushify | 1439 | ja | 6 | 8 | 4096 | 896.4 | gut | 8 Materialien |
| Schmelzofen | Vorlage | ESRPG | 2017 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Kandidat Kessel | Kandidat | Vendor | 8840 | nein | 4 | 1 | 2048 | 127.7 | gut | ok |
| Wasserspeicher/Regenfass | Vorlage | ESRPG | 5995 | nein | 4 | 4 | 4096 | 240.8 | niedrig (Low-Poly-Stil) | ok |

### 06 Container
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Truhe Anfuehrerzelt | ESRPG im Spiel | ESRPG | 1156 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Kandidat Truhe MGE | Kandidat | MGE | 5168 | ja | 6 | 1 | 4096 | 271.4 | gut | ok |
| Kandidat Kiste Brushify | Kandidat | Brushify | 356 | ja | 1 | 1 | 4096 | 214.1 | gut | ok |
| Kandidat Truhe Interior | Kandidat | Vendor | 4108 | nein | 4 | 1 | 2048 | 127.7 | gut | ok |
| Kandidat Kiste MGE | Kandidat | MGE | 4486 | ja | 6 | 1 | 4096 | 283.4 | gut | ok |

### 07 Schlafen
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Bett | Testkarte | ESRPG | 2802 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Schlafrolle | Testkarte | ESRPG | 2802 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |

### 08 Licht
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Stehfackel | Testkarte | ESRPG | 917 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Kandidat Fackel LostRuins | Kandidat | Vendor | 1738 | ja | 4 | 1 | 1024 | 31.9 | gut | ok |
| Kandidat Fackel Dungeon | Kandidat | Vendor | 3760 | nein | 1 | 1 | 4096 | 510.7 | gut | ok |
| Laterne Dorf | Deko | Brushify | 2592 | ja | 7 | 3 | 4096 | 737.2 | gut | ok |

### 09 Lager und Verteidigung
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| ESRPG Spike-Wall | alt | ESRPG | – | – | – | – | – | – | – | keine Daten |
| Palisade Brushify | im Tal | Brushify | 52262 | ja | 5 | 3 | 4096 | 533.3 | gut | ok |
| Fort | im Tal | Brushify | 59258 | ja | 5 | 2 | 4096 | 363.1 | gut | ok |
| Turm | im Tal | Brushify | 14926 | ja | 5 | 3 | 4096 | 618.5 | gut | ok |
| Zelt 1 | im Tal | Brushify | 21494 | ja | 5 | 4 | 4096 | 810.1 | gut | ok |
| Zelt 2 | im Tal | Brushify | 19588 | ja | 5 | 6 | 4096 | 959.0 | gut | 6 Materialien |

### 10 Waffen und Werkzeuge
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| ESRPG Axe_001 | ESRPG im Spiel | ESRPG | 2923 | nein | 3 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG Hatchet_001 | ESRPG im Spiel | ESRPG | 1068 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG Pickaxe_001 | ESRPG im Spiel | ESRPG | 1096 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG Sword_001 | ESRPG im Spiel | ESRPG | 563 | nein | 3 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG Sword_002 | ESRPG im Spiel | ESRPG | 717 | nein | 3 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG Sword_003 | ESRPG im Spiel | ESRPG | 479 | nein | 3 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG Spear_001 | ESRPG im Spiel | ESRPG | 556 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG Bow_001 | ESRPG im Spiel | ESRPG | 1824 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG Torch_001 | ESRPG im Spiel | ESRPG | 877 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG FishingRod_001 | ESRPG im Spiel | ESRPG | 2880 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG Club_001 | ESRPG im Spiel | ESRPG | 130 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| ESRPG Hammer_001 | ESRPG im Spiel | ESRPG | 4210 | nein | 3 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| ESRPG TH_Sword_001 | ESRPG im Spiel | ESRPG | 1043 | nein | 3 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Kandidat Axe | Kandidat | Vendor | 448 | nein | 1 | 1 | 4096 | 255.4 | gut | ok |
| Kandidat GreatAxe | Kandidat | Vendor | 628 | nein | 1 | 1 | 4096 | 255.4 | gut | ok |
| Kandidat Sword | Kandidat | Vendor | 824 | nein | 1 | 1 | 4096 | 255.4 | gut | ok |
| Kandidat Spear | Kandidat | Vendor | 370 | nein | 1 | 1 | 4096 | 255.4 | gut | ok |
| Kandidat Dagger_1 | Kandidat | Vendor | 448 | nein | 1 | 1 | 4096 | 255.4 | gut | ok |
| Kandidat Mace | Kandidat | Vendor | 570 | nein | 1 | 1 | 4096 | 255.4 | gut | ok |
| Kandidat GreatHammer | Kandidat | Vendor | 656 | nein | 1 | 1 | 4096 | 255.4 | gut | ok |
| Kandidat Shield | Kandidat | Vendor | 1272 | nein | 1 | 1 | 4096 | 255.4 | gut | ok |
| Kandidat Sickle | Kandidat | Vendor | 340 | nein | 1 | 1 | 4096 | 255.4 | gut | ok |

### 11 Figuren
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| ESRPG Jess | alt | ESRPG | 9814 | – | None | 1 | 512 | 1.7 | niedrig (Low-Poly-Stil) | ok |
| Spieler MetaHuman | im Tal | MetaHuman | 25328 | – | None | 1 | 8192 | 778.1 | gut | ok |
| Bandit Nahkampf | im Tal | ESRPG | 306 | – | None | 1 | 512 | 1.7 | niedrig (Low-Poly-Stil) | ok |
| Bandit Bogen | im Tal | ESRPG | 306 | – | None | 1 | 512 | 1.7 | niedrig (Low-Poly-Stil) | ok |
| Bandit Anfuehrer | im Tal | ESRPG | 306 | – | None | 1 | 512 | 1.7 | niedrig (Low-Poly-Stil) | ok |
| Wolf (ohne KI) | Vorlage | Vendor | 6210 | – | None | 2 | 4096 | 255.4 | gut | ok |

### 12 Deko im Tal
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Schmiede-Ofen | Deko | Brushify | 36321 | ja | 5 | 3 | 4096 | 639.7 | gut | ok |
| Schleifstein | Deko | Brushify | 1416 | ja | 5 | 1 | 4096 | 278.0 | gut | ok |
| Wegweiser | Deko | Brushify | 2364 | ja | 5 | 1 | 4096 | 469.5 | gut | ok |
| Weizen | Deko | Vendor | 1596 | ja | 1 | 3 | 4096 | 748.8 | gut | ok |
| Kartoffel | Deko | Vendor | 1808 | ja | 1 | 3 | 4096 | 748.8 | gut | ok |
| Kohl | Deko | Vendor | 1151 | ja | 1 | 1 | 4096 | 365.8 | gut | ok |

### 20 ESRPG-Vorlage BuildingObjects/Base
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| BaseObject | Vorlage | ESRPG | – | – | – | – | – | – | – | keine Daten |
| FloorObject | Vorlage | ESRPG | – | – | – | – | – | – | – | keine Daten |
| WallObject | Vorlage | ESRPG | 1088 | nein | 4 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |

### 20 ESRPG-Vorlage BuildingObjects/Debug
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Debug_SecretChest | Vorlage | ESRPG | 372 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Debug_CraftingChest | Vorlage | ESRPG | 372 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |

### 20 ESRPG-Vorlage BuildingObjects/Decorations
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| WallTorch | Vorlage | ESRPG | 1088 | nein | 4 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Picture_1 | Vorlage | ESRPG | 276 | nein | 1 | 2 | 4096 | 261.0 | niedrig (Low-Poly-Stil) | Low-Poly |
| Picture_2 | Vorlage | ESRPG | 276 | nein | 1 | 2 | 4096 | 261.0 | niedrig (Low-Poly-Stil) | Low-Poly |
| Picture_3 | Vorlage | ESRPG | 276 | nein | 1 | 2 | 4096 | 261.0 | niedrig (Low-Poly-Stil) | Low-Poly |
| Picture_4 | Vorlage | ESRPG | 276 | nein | 1 | 2 | 4096 | 245.1 | niedrig (Low-Poly-Stil) | Low-Poly |
| Picture_5 | Vorlage | ESRPG | 276 | nein | 1 | 2 | 4096 | 245.1 | niedrig (Low-Poly-Stil) | Low-Poly |
| Table_1 | Vorlage | ESRPG | 276 | nein | 4 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Table_2 | Vorlage | ESRPG | 276 | nein | 4 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Table_3 | Vorlage | ESRPG | 471 | nein | 4 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Table_4 | Vorlage | ESRPG | 7084 | nein | 4 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Chair_1 | Vorlage | ESRPG | 218 | nein | 4 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Carpet_1 | Vorlage | ESRPG | 128 | nein | 1 | 1 | 4096 | 260.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Carpet_2 | Vorlage | ESRPG | 128 | nein | 1 | 1 | 4096 | 260.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Carpet_3 | Vorlage | ESRPG | 56 | nein | 1 | 1 | 4096 | 260.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Pot_1 | Vorlage | ESRPG | 106 | nein | 3 | 2 | 4096 | 245.1 | niedrig (Low-Poly-Stil) | Low-Poly |
| Pot_2 | Vorlage | ESRPG | 300 | nein | 3 | 2 | 4096 | 246.4 | niedrig (Low-Poly-Stil) | Low-Poly |
| Shelf_1 | Vorlage | ESRPG | 1008 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Aquarium | Vorlage | ESRPG | 2174 | nein | 1 | 4 | 4096 | 241.4 | niedrig (Low-Poly-Stil) | ok |
| StandingShovel | Vorlage | ESRPG | 4274 | nein | 4 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Pot_3 | Vorlage | ESRPG | 1965 | nein | 3 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |

### 20 ESRPG-Vorlage BuildingObjects/Farming
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| ChickenFeeder | Vorlage | ESRPG | 3256 | nein | 3 | 2 | 4096 | 245.1 | niedrig (Low-Poly-Stil) | ok |
| PigCoop | Vorlage | ESRPG | 7356 | nein | 4 | 3 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| PigFeeder | Vorlage | ESRPG | 7844 | nein | 4 | 3 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| MudPile | Vorlage | ESRPG | 393 | nein | 3 | 1 | 256 | 1.0 | niedrig (Low-Poly-Stil) | Low-Poly |
| CropPlot_Small | Vorlage | ESRPG | 1911 | nein | 4 | 1 | 256 | 1.0 | niedrig (Low-Poly-Stil) | ok |
| CropPlot_Medium | Vorlage | ESRPG | 1911 | nein | 4 | 1 | 256 | 1.0 | niedrig (Low-Poly-Stil) | ok |
| CropPlot_Large | Vorlage | ESRPG | 1911 | nein | 4 | 1 | 256 | 1.0 | niedrig (Low-Poly-Stil) | ok |
| Plant_Corn | Vorlage | ESRPG | 3178 | nein | 4 | 1 | 256 | 0.3 | niedrig (Low-Poly-Stil) | ok |
| Plant_Beet | Vorlage | ESRPG | 1568 | nein | 4 | 1 | 256 | 0.3 | niedrig (Low-Poly-Stil) | ok |
| Plant_Pumpkin | Vorlage | ESRPG | 4716 | nein | 3 | 2 | 256 | 0.3 | niedrig (Low-Poly-Stil) | ok |
| Plant_Cabbage | Vorlage | ESRPG | 1302 | nein | 4 | 1 | 256 | 0.3 | niedrig (Low-Poly-Stil) | ok |
| ChickenCoop | Vorlage | ESRPG | 8803 | nein | 4 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Fence_Gate_1 | Vorlage | ESRPG | 846 | nein | 3 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Fence_Gate_2 | Vorlage | ESRPG | 846 | nein | 3 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |

### 20 ESRPG-Vorlage BuildingObjects/Modular
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Foundation | Vorlage | ESRPG | 1052 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |
| Foundation_Triangle | Vorlage | ESRPG | 502 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |
| Wall | Vorlage | ESRPG | 1395 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |
| DoorFrame | Vorlage | ESRPG | 1338 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |
| WindowFrame | Vorlage | ESRPG | 1509 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |
| Ceiling | Vorlage | ESRPG | 700 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |
| Ceiling_Triangle | Vorlage | ESRPG | 358 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | Low-Poly |
| RoofWall_Top | Vorlage | ESRPG | 414 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |
| RoofWall_Left | Vorlage | ESRPG | 804 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |
| RoofWall_Right | Vorlage | ESRPG | 755 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |
| Stairs | Vorlage | ESRPG | 504 | nein | 1 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Ramp | Vorlage | ESRPG | 295 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Fence | Vorlage | ESRPG | 420 | nein | 2 | 2 | 4096 | 250.4 | niedrig (Low-Poly-Stil) | ok |
| Roof | Vorlage | ESRPG | 953 | nein | 2 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Roof_Top | Vorlage | ESRPG | 272 | nein | 2 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |

### 20 ESRPG-Vorlage BuildingObjects/Placeable
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Lock | Vorlage | ESRPG | 320 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| CodeLock | Vorlage | ESRPG | 426 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Totem | Vorlage | ESRPG | 425 | nein | 4 | 1 | 4096 | 240.7 | niedrig (Low-Poly-Stil) | ok |
| StorageChest | Vorlage | ESRPG | 1822 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| AlchemicalCauldron | Vorlage | ESRPG | 1974 | nein | 3 | 2 | 4096 | 240.1 | niedrig (Low-Poly-Stil) | ok |
| Campfire | Vorlage | ESRPG | – | – | – | – | – | – | – | keine Daten |
| MillStone | Vorlage | ESRPG | 1961 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Chest | Vorlage | ESRPG | 372 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| ResearchTable | Vorlage | ESRPG | 3438 | nein | 2 | 3 | 4096 | 241.1 | niedrig (Low-Poly-Stil) | ok |
| CompostBin | Vorlage | ESRPG | 616 | nein | 2 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Fridge | Vorlage | ESRPG | 1818 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Dummy | Vorlage | ESRPG | 2577 | nein | 3 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| PressBarrel | Vorlage | ESRPG | 3223 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Bed | Vorlage | ESRPG | 2802 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Door | Vorlage | ESRPG | 337 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Window | Vorlage | ESRPG | 254 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Mannequin | Vorlage | ESRPG | 6157 | nein | 4 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| SpikedWall_Fortified | Vorlage | ESRPG | 2251 | nein | 4 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| SpikedWall_Gate | Vorlage | ESRPG | 2500 | nein | 4 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |

### 20 ESRPG-Vorlage BuildingObjects/Traps
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Trap_Beartrap | Vorlage | ESRPG | 2617 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Trap_Mine | Vorlage | ESRPG | 660 | nein | 4 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Trap_Remote | Vorlage | ESRPG | 4024 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |

### 20 ESRPG-Vorlage BuildingObjects/Utilities
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| BlockBuildingZone_Box | Vorlage | ESRPG | – | – | – | – | – | – | – | keine Daten |
| EditorBuildingUtility | Vorlage | ESRPG | – | – | – | – | – | – | – | keine Daten |
| BlockBuildingZone_Sphere | Vorlage | ESRPG | – | – | – | – | – | – | – | keine Daten |
| BlockBuildingZone_Capsule | Vorlage | ESRPG | – | – | – | – | – | – | – | keine Daten |

### 20 ESRPG-Vorlage Collectable
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Collectable_RedFlowers | Vorlage | ESRPG | 108 | nein | 1 | 1 | 1024 | 6.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Collectable_Starfish | Vorlage | ESRPG | 178 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Collectable_Coins | Vorlage | ESRPG | 247 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |
| Collectable_BlueFlower | Vorlage | ESRPG | 108 | nein | 1 | 1 | 1024 | 6.7 | niedrig (Low-Poly-Stil) | Low-Poly |

### 20 ESRPG-Vorlage Containers
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Container_Sack2 | Vorlage | ESRPG | 952 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Container_Sack1 | Vorlage | ESRPG | 931 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Container_Crate2 | Vorlage | ESRPG | 652 | nein | 2 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Container_Barrel2 | Vorlage | ESRPG | 1236 | nein | 3 | 2 | 4096 | 240.1 | niedrig (Low-Poly-Stil) | ok |
| Container_Barrel1 | Vorlage | ESRPG | 964 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| LockedChest | Vorlage | ESRPG | 1974 | – | None | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |

### 20 ESRPG-Vorlage Mine
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Mine_Iron_Overview | Vorlage | ESRPG | 248 | nein | 1 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | Low-Poly |

### 20 ESRPG-Vorlage Misc
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| FoliageChecker | Vorlage | ESRPG | – | – | – | – | – | – | – | keine Daten |
| Boombox | Vorlage | ESRPG | 4705 | nein | 3 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| PortalPedestal | Vorlage | ESRPG | 490 | nein | 1 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Portal | Vorlage | ESRPG | 471 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| LevelPortal | Vorlage | ESRPG | 471 | nein | 3 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| InteractionFoliage_Fern | Vorlage | ESRPG | 392 | – | None | 1 | 1024 | 5.3 | niedrig (Low-Poly-Stil) | ok |
| FishingPlace_Sphere | Vorlage | ESRPG | – | – | – | – | – | – | – | keine Daten |

### 20 ESRPG-Vorlage Switchers
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| InteractionSwitcher_StaticMesh | Vorlage | ESRPG | 490 | nein | 1 | 1 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| InteractionSwitcher_SkeletalMesh | Vorlage | ESRPG | 1719 | – | None | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |

### 20 ESRPG-Vorlage Trees
| Objekt | Status | Herkunft | Tris | Nanite | LODs | Mat. | Tex max | Tex-MB (grob) | Bewertung | Hinweis |
|---|---|---|---|---|---|---|---|---|---|---|
| Tree_Palm_Overview2 | Vorlage | ESRPG | 1502 | nein | 1 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Tree_Palm_Overview1 | Vorlage | ESRPG | 1335 | nein | 2 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Tree_Palm5 | Vorlage | ESRPG | 1347 | nein | 2 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Tree_Palm4 | Vorlage | ESRPG | 1649 | nein | 2 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Tree_Palm3 | Vorlage | ESRPG | 1554 | nein | 2 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |
| Tree_Palm2 | Vorlage | ESRPG | 1502 | nein | 1 | 2 | 4096 | 239.7 | niedrig (Low-Poly-Stil) | ok |

## 3. Fehlende Assets: Fab-Suche (04.10.2026, Preise inkl. Steuern, günstigste Lizenz)

Nur Angebote mit **Format Unreal Engine** sind direkt nutzbar; FBX/Blender-Angebote brauchen Import, Materialaufbau und Kollision von Hand.

| Bedarf | Empfehlung | Preis | Format / UE | Anmerkung |
|---|---|---|---|---|
| Spitzhacke, Axt | [Resource Gathering Tool Pack](https://www.fab.com/listings/f567259a-b5ad-4632-a323-d5bb64c10d73) (3 Äxte, 3 Spitzhacken, 3 Netze) | 4,21 € | UE 4.15–5.7 | älteres Pack, Stil im Lager prüfen |
| Spitzhacke, Axt, Hammer realistisch | [Medieval Tools Pack – Pickaxe, Axe, Hammer](https://www.fab.com/listings/a26a85ca-6386-4bf7-8f3b-82bae9bf5398) | 4,21 € | **nur FBX/Blender**, 2K | Import nötig |
| Werkzeuge groß | Medieval Tools 3D Asset Pack (Orama) | 26,41 € | ungeprüft | |
| Bogen, Pfeile, Köcher | [PBR Medieval Arrows Bows Crossbows Kit](https://www.fab.com/listings/27d4e62c-ff87-4200-87f6-903994c9af3e) (57 Assets) | 31,70 € | UE 5.3–5.5 | Fantasy-Stil, 5.8 offen |
| Bogen günstig | [Bow & Arrow Set – Longbow with Quiver](https://www.fab.com/listings/baae01b0-b315-4bd5-be85-237993c84077) | 4,21 € | **nur FBX/Blender** | Import nötig |
| Bogen (Wunschliste) | Modular Longbow Pack (Kozak) | 42,28 € | ungeprüft | 4,7 Sterne |
| Angel | [Fishing Rods / 81 Assets (PackDev)](https://www.fab.com/listings/798964f8-9613-4f48-9b36-5f87ed4db3b2) | 31,70 € | PackDev = UE-Pakete (wie Ultimate Ship) | viel Inhalt; günstiger Fishing Rod Game ready (Gesta2) 8,43 €, Format prüfen |
| Werkbank, Stationen | [Medieval Workbenches / 91 Assets (PackDev)](https://www.fab.com/listings/87f74022-fe31-4fd0-a735-ef1f12bb1fa9) | 31,70 € | UE 5.0–5.7 | Tischler, Schmied, Alchemie: deckt Werkbank, Mörser, Schmelzofen |
| Schmiede (Amboss, Esse) | [Blacksmith Props (Hivemind)](https://www.fab.com/listings/c027408e-d8b4-41ce-9939-0b937a8aa373), 21 Nanite-Meshes, 4K | 21,13 € | UE 5.0–5.8 | gleicher Hersteller wie die geplanten Wooden Buildings |
| Werkzeug-Deko | Medieval VOL.7 Craftsman Tools (Dekogon) | 19,01 € | **nur UEFN** | nicht nutzbar |
| Bett | [ROG Modular Medieval Beds (Atlant Games)](https://www.fab.com/listings/564fdc17-d707-4e1a-9bcd-bfde88fa0bb5) | 10,55 € | UE 4.22–5.8 | gleicher Hersteller wie ROG Modular Armor im Lager |
| Bett, Möbel breit | Medieval Props: Furniture (Dragon Motion) 15,83 €; Medieval Furniture Props (Studio Nychta) 21,13 € | | ungeprüft | Fantasy Interior (schon in Ash) auf Bett prüfen |
| Schlafrolle | kein Treffer unter „bedroll“ | – | – | Eigenbau aus MGE-Stoff oder Brushify-Zelt-Props |
| Pilze | Bolete Mushrooms (Quixel) kostenlos; Scatter Mushrooms Pack / Scatter Mushroom Set (Quixel) je 2,09 € | 0–2,09 € | Megascans, Nanite | passt zu MGE |
| Bärenfalle | Bear Trap – Game-ready PBR (ROKAY3D) 7,38 €; Bear Trap – Dungeon Interactables (Pundalf) kostenlos | 0–7,38 € | Format prüfen | erst P1 |
| Wegstein | Real Viking Age Runestones – 3D Scans (4K, Nanite) 21,13 €; Runic Standing Stone (4K PBR) 2,09 € | 2,09–21,13 € | Format prüfen | Lore: Wegstein im Dorf |
| Loot-Beutel | kein Kauf nötig: FantasyInterior SM_Bag_01, Town SM_BurlapBag (in Ash) | 0 € | | |
| Lagerfeuer, Truhe, Mörser, Kessel | kein Kauf nötig: Brushify S_Campfire_01, MGE OldWoodenChest, FantasyInterior Mörser und Kessel (in Ash) | 0 € | | |
| Regenfass | kein Kauf nötig: MGE WoodenBarrel A/B/C | 0 € | | Funktion fehlt (BP) |
| Schilf | läuft über Mapbau (Megascans Aquatic) | – | | |

**Kleinste Einkaufsliste:** ROG Modular Medieval Beds 10,55 € · Resource Gathering Tool Pack 4,21 € · Blacksmith Props 21,13 € **oder** Medieval Workbenches 31,70 € · Quixel-Pilze 0–4 €. Summe ca. 36–47 €. Angel (31,70 €) nur, wenn Angeln im Slice bleibt. Bogen: Longbow Pack (42 €) erst nach Stilprüfung; bis dahin bleibt der ESRPG-Bogen das kleinere Übel.

**Vor jedem Kauf:** Format = Unreal Engine, UE 5.8 in der Liste, Bilder gegen MGE und Brushify halten (realistisch, nicht stylized).