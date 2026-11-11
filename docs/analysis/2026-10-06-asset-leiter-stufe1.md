# Asset-Leiter Stufe 1 – welches Modell für welche Sprosse (Entwurf 06.10.2026, Auswahl und Plan je Sprosse in §16)



Stand: Entwurf zum Abstimmen. Gegenstück zur Crafting-Leiter (`2026-10-05-crafting-leiter.md`): Dort steht, **was** man in Stufe 1 herstellt; hier steht, **wie es aussieht** – welches Modell aus welchem Paket jede Sprosse bekommt, wo es liegt und was noch fehlt. Grundlage ist die Galerie-Sichtung vom 06.10. (`docs/reference/asset-galerie-basics.md`) und die Modell-Listen aus `Ash/Content/Vendor` und dem Lager.



**Entscheidungen 06.10. (S7even):**

1. Umfang: ganze Stufe 1 **plus** die Rohstoff-Fundstellen in der Welt.

2. Steinwerkzeuge: **kaufen**; bei der Suche auch Quixel-Megascans-Einzelstücke (gescannte Steinwerkzeuge, Feuerstein) mitnehmen.

3. Werkbank Stufe 1: **grober Holztisch mit Handwerkzeug**. Amboss und Schleifstein (Medieval Blacksmith Set) bleiben der Schmiede in Stufe 3.

4. Holzbauteile, Palisaden, Zäune: **ESRPG-Formen behalten, neue Materialien** (Megascans-Holz, Stroh). Austausch der Formen später.

5. Qualität: **gleiches Modell, andere Oberfläche** (gut = saubere Materialvariante, meisterhaft = dunkler/verziert).

6. Brushify bleibt das Landschaftsmaterial und wird erweitert (06.10., Nachmittag).



**Zeichen:** ✔ Modell passt und liegt in Ash · ✔L passt, liegt im Lager · ✔F passt, in der Fab-Bibliothek, noch nicht geladen · 👁 mehrere Kandidaten, **Auswahl per Bild** (Zoo-Bogen) · ✚ anpassen (ESRPG-Form mit neuem Material, Teile zusammensetzen, Maße angleichen) · 🛒 kaufen · ✖ nichts Brauchbares da · ▶ eigenes Kapitel später.



**Zwei Dinge, die für alle Sprossen gelten:**

- Stationen mit Skelett-Modell und Animation (Werkbank, Mörser, Truhe mit Deckel, Übungspuppe) bekommen statische Modelle. Dafür braucht jede dieser Stationen eine kleine Blueprint-Anpassung: Skelett-Komponente gegen Static Mesh tauschen, die Animation entfällt oder wird durch Geräusch und Partikel ersetzt (Werkbank, Mörser) bzw. durch ein Deckel-Teil mit eigener Drehung (Truhe).

- Neue Modelle brauchen neue Inventarbilder. Die lassen sich aus dem Zoo rendern (eigenes Thema, nicht hier).



**Was die ESRPG-Doku für die Umsetzung festlegt** (nachgelesen 06.10. in `docs/reference/esrpg-lehren.md` §3.2.5–3.2.7, §3.3, §3.4 und `esrpg-v5-doku.md` §3.2.5, §3.4; eigene Worte):



- **Werkzeuge, Waffen, Gegenstände:** Jedes Item trägt seine Modelle in einer Map mit festen Schlüsseln: `Drop` (liegt in der Welt), `Usable` (in der Hand), `Dummy` (auf der Schaufensterpuppe). Ein neues Modell heißt also pro Gegenstand: beide Einträge `Drop` und `Usable` in `DT_Items` tauschen; Kleidung zusätzlich `Dummy`. Fackel und Bogen sind „erweiterte“ Handgegenstände mit eigener Zeile in `DT_UsableItems` (Modell, Partikel, Haltung) – dort wird das Modell getauscht, nicht nur im Item.

- **Qualität „gleiches Modell, andere Oberfläche“:** gut und meisterhaft sind eigene Item-Zeilen, die dieselbe Modell-Map bekommen (Kopieren reicht laut Doku). Für die andere Oberfläche entweder je Stufe eine Kopie des Modells mit anderem Standard-Material (kein Code) oder das Material in der Usable-Klasse nach Qualität setzen (Code). Vorschlag: Modell-Kopie, weil es ohne Blueprint-Arbeit geht.

- **Geräusche:** Treffer-, Fall- und Schrittgeräusche hängen an den festen ESRPG-Oberflächentypen (Gras, Sand, Fels, Holz, Fleisch, Wasser). Jedes neue Material (Werkbank-Holz, Megascans-Boden, Steinwerkzeug) braucht ein Physik-Material, das auf einen dieser Typen zeigt, sonst sind die neuen Dinge stumm. Das gehört als fester Schritt in jede Umsetzung.

- **Stationen (Lagerfeuer, Werkbank, Mörser, Truhe, Bett, Puppe):** Bodenobjekte der Klasse `BP_Building_FloorObject`. Das Modell steht in `DT_BuildingObjects` (Spalten StaticMesh und DestructibleMesh, Versatz über CorrectMeshTransform). Nach dem Tausch müssen Baukollisionen, die Stützprüfung (`CheckSupport`-Volumen, alle müssen Boden treffen) und – falls vorhanden – Sockel an die neuen Maße. Auf dem unebenen Brushify-Gelände die Stützvolumen großzügig setzen. Werkbank, Mörser und Truhe tragen ihr Modell als animiertes Skelett in der Klasse, nicht in der Tabelle; dort ist der Tausch auf ein statisches Modell die oben genannte Blueprint-Anpassung.

- **Lagerfeuer:** Zeile `Building_Campfire` in `DT_BuildingObjects`; Brennen, Licht und Partikel laufen über die Brennstoff-Komponente, das neue Modell braucht nur den Partikel-Punkt an der richtigen Stelle. Im Tal gesetzte Lagerfeuer müssen danach getauscht werden.

- **Flagge (Landanspruch):** Eigenes Bodenobjekt (steht auf Landschaft, kein Einrasten), eigene Zeile in `DT_BuildingObjects`, Item mit Tag `Building` und Handle `Building`. Den Gebietsanspruch sieht ESRPG über das Interface `BPI_Ownership` vor; die Regel „ohne Flagge nur Bettrolle und Lagerfeuer“ muss zusätzlich in die Bauprüfung. Flagge, Fundament und Lagerfeuer bekommen die V5-Komponente zum Ausblenden von Gras und Farn darunter.

- **Tür und Fenster:** Türrahmen und Fensterrahmen sind Wandteile im ESRPG-Raster; die Formen bleiben (Entscheidung 4). Getauscht wird nur das Türblatt bzw. der Fensterladen, und der muss in die Rahmenöffnung passen – Maß vorher messen.

- **Holzbau, Palisaden, Zäune:** Da die Formen bleiben, ändert sich in den Tabellen nichts. Nur die Materialien der Meshes und ihrer Zerstörungs-Fassungen (Chaos-Meshes) werden ersetzt; Physik-Material beachten.

- **Puppe (Kleiderständer):** Zeigt Kleidung über die `Dummy`-Modelle der Items. Solange die Kleidung aus ESRPG stammt, passt nur die ESRPG-Puppe dazu; deshalb bleibt ihre Form bis zum Kleidungs-Kapitel.

- **Rohstoffe in der Welt:** Fällbare Bäume laufen über das austauschbare Instanz-System (Foliage-Typ mit Kollision `StaticFoliage`, Tausch erst beim Axtschlag); im Koop nur der Server spawnt. Kleine Fundstücke (Stöcke, Feuerstein, Lehm) sind Sammelobjekte (`BP_Collectable_*`) mit eigenem Modell oder Foliage-Instanzen, die in Spielernähe getauscht werden. Beides erlaubt die neuen Modelle ohne Eingriff in die Logik.

- **Werkbank-Zusammenstellung (Tisch + Werkzeug):** ESRPG erwartet ein einzelnes Modell in der Tabelle. Tisch und aufgelegtes Werkzeug deshalb im Editor zu einem Mesh zusammenführen (Merge), dann wie ein normales Bodenobjekt eintragen.



## 0. Rohstoffe in der Welt



| Rohstoff | Heute im Tal | Vorschlag | Zeichen |

|---|---|---|---|

| Stein | Stein-Vorkommen = Brushify `S_FantasyRock_02` (seit 04.10., abbaubar in Stufen) | bleibt | ✔ |

| Feuerstein | kommt aus dem Stein-Vorkommen mit | eigene kleine Fundstelle als dunkler Kiesel: Brushify `S_Pebbles_01` / MGE `SM_MossyStonesPack` mit dunklem Material | ✚ |

| Holz, Eichenholz | fällbare Bäume `FT_AshTree_*`: European Beech (`SM_EuropeanBeech_*`), Stumpf MGE `SM_BrokenTreeStump` | bleibt; Eiche als zweite fällbare Art aus MAE Oak Forest (`SM_Oak_Log_*` für Stämme) | ✔ / ✚ Eiche |

| Faser | Gras MGE `SM_ThatchingGrass00_*`, Schilf MS_Aquatic (Sumpfgras) | bleibt | ✔ |

| Stöcke | Büsche Brushify `S_GenericBush_*` (geben `Ash_Stick`) | bleibt; zusätzlich liegende Äste als Fund: MGE `SM_DeadBranches_00…05`, Medieval Houses `SM_Dead_Branch_01…09` | ✔ / ✚ Äste |

| Lehm | ESRPG `BP_Collectable_Clay` (Start_Ton) | Lehmstelle realistisch: flacher Schlamm-Kiesel Brushify `S_Pebbles_01_mud` oder Megascans-Schlammfläche; ESRPG-Modell prüfen und ersetzen | ✚ |

| Beeren | **ESRPG `SM_Pepper_Stage_3`** (Paprika als Beerenbusch) | Wild Berries `PN_WildBerries` (liegt in Ash): Himbeere, Heidelbeere, Brombeere | ✚ tauschen |

| Kräuter, Moos | MGE 3D_Plants (Crownbeard, Dandelion …) | bleibt | ✔ |

| Pilze | – | Mushrooms (DzenGame, 11 Pilze) | ✔F |

| Knochen, Fell, Sehnen | keine Kadaver im Tal | Jagd-Thema (Konzept Kap. 15). Kadaver-Modell: Animal Variety Pack (Hirsch/Wolf, liegende Pose) | ✖ Spielregel offen |



## 1. Erste Handgriffe (Grundwerkzeug, Gruppe g01)



| Gegenstand | Heute (ESRPG) | Vorschlag | Zeichen |

|---|---|---|---|

| Scharfer Stein (SharpStone) | ESRPG-Stein | Steinzeit-Paket oder Megascans-Feuerstein-Scan | 🛒 |

| Steinbeil (StoneHatchet) | `SM_Hatchet_001` | Steinzeit-Paket | 🛒 |

| Steinhacke (StonePickaxe) | `SM_Pickaxe_001` | Steinzeit-Paket | 🛒 |

| Steinschaufel (StoneShovel) | `SM_Shovel_001` | Steinzeit-Paket (Holzschaufel mit Steinblatt) | 🛒 |

| Holzhammer (Mallet) | `SM_Mallet_001` | in keinem Paket. Mit ins Steinzeit-Paket, sonst zusammensetzen: Brushify `S_WoodenLog_01` (Kopf) + `S_WoodenPole` (Stiel) | 🛒 / ✚ |

| Messer (Ash_Knife) | ESRPG-Dolch | Weapon_Pack `SM_Dagger_1` / `SM_Dagger_2` (Ash) · Modular Town `SM_Knife` (Ash) · Orphans-Messer (✔F) | 👁 |

| Fackel (Torch) | `SM_Torch_001` | Fantasy Bundle `SM_Torch01…03` (Ash) · Dungeon `SM_Torch` (Ash) · LakeTown `SM_Torch` (Ash) · Medieval Village `SM_Torch_01/02` (Lager) | 👁 |



## 2. Erste Waffen (g01 Rest, Knochenwaffen g27)



| Gegenstand | Heute | Vorschlag | Zeichen |

|---|---|---|---|

| Holzkeule (Club_001), große Keule (BigClub) | `SM_Club_001`, `SM_TH_Club_001` | keine Keule in den Paketen. Aus Ast zuschneiden (MGE `SM_WoodBranchA…C`, MAE `SM_Oak_Stick_a`) oder mit ins Steinzeit-Paket | ✚ / 🛒 |

| Holzspeer (WoodenSpear) | `SM_Spear_001` | Weapon_Pack `SM_Spear` (Ash, Metallspitze prüfen) · Dungeon `SM_Spear` (Ash) · angespitzter Brushify `S_WoodenPole` | 👁 |

| Knochenhammer, Knochen-Stangenwaffe | `SM_BoneWeapon_001/002` | nichts Fertiges. Zusammensetzen: Schädel Dungeon `SM_Skull_00…02` oder Fantasy_Pack `SK_Barbarian_Skull` + Stock; oder kleines Knochenwaffen-Paket | ✚ / 🛒 |



## 3. Lager und Stationen (g02)



| Station | Heute | Vorschlag | Zeichen |

|---|---|---|---|

| Lagerfeuer (Campfire) | `SM_Campfire_001` | Medieval Campfire (Lager, Steinring + Holz + Asche) · Brushify `S_Campfire_01` (Ash) | 👁 (✔L voraus) |

| **Werkbank** (Workbench) | `SK_Workbench` (animiert) | Grober Holztisch + Werkzeug als ein zusammengesetztes Modell. Tisch: Brushify `S_TableWooden` (Ash) · Fantasy Interior `SM_Table_01/02` (Ash) · MGE `SM_OldWoodenTable` (Ash) · Village Props (✔F). Werkzeug darauf: Weapon_Pack `SM_Dagger_1`, Brushify `S_Axe`, `S_WoodPlank_Single_01`, MGE `SM_RopeLoop`, `SM_OldHammer` | 👁 + ✚ |

| Mörser (Mortar) | `SK_Mortar_001` (animiert) | keine Mörser-Station in den Paketen (Fantasy Interior `SM_PestleAndMortar_01` ist handgroß). Zusammensetzen: Steinblock mit Mulde (Brushify `S_FantasyRock_01` / MGE `SM_MossyRock`) + Stößel aus `S_WoodenPole`; oder kaufen | ✚ / 🛒 |

| Truhe (Chest) | `SK_StorageChest_1/2` (Deckel animiert) | MGE `SM_OldWoodenChest` (Ash) · Fantasy Interior `SM_Chest_01/02` (Ash) · Old West `SM_Chest_02a…c` (Lager) · Animated Wooden Crate `SK_WoodenCrate` (Lager, mit Deckel-Animation) | 👁 |

| Bett (Bed) | `SM_Bed_001` | Modular Town `SM_Bed` (Ash) · Dungeon `SM_Dungeon_bed` (Ash) · Stufe-1-Alternative Strohlager aus MGE Thatch + Fantasy Interior `SM_Cloth` | 👁 |

| Tür (Door) | `SM_Wood_Door_001` + Rahmen | MGE `SM_OldWoodenDoor` (Ash) · Medieval Houses `SM_MH_02_Wood_Door_01…03` (Ash) · Fantasy Bundle `SM_WoodenDoor01/02` (Ash) · Fantasy Interior `SM_Door_01/02` (Ash). Muss in den ESRPG-Türrahmen passen (Maß angleichen) | 👁 + ✚ |

| Fenster (Window) | `SM_Wood_Window_001` | MGE `SM_Window`, `SM_WindowOpen_L/R` (Ash) · Medieval Houses `SM_MH_02_Wood_Window_01`, `…Half_Open_01` (Ash) · Modular Town `SM_Window_1/2` (Ash). Rahmenmaß angleichen | 👁 + ✚ |

| Einfaches Schloss (Simpledoorlock) | `SM_Lock_001`, `SM_LockItem_001` | kein Vorhängeschloss in den Paketen; klein und selten sichtbar → ESRPG-Form mit Megascans-Metall | ✚ |

| Bauplan (BuildingPlan) | `SM_Blueprint_*` (Papierrolle) | Fantasy Interior `SM_Scroll_01…03` (Ash) | ✔ |

| Flagge (Totem → Flagge, Landanspruch) | `SM_Totem_001` | Fantasy Bundle `SM_Flag01/02` + `SM_FlagPole01/02` (Ash) · MGE `SK_FlagA/B` (Stoff mit Wind, Ash) · ESRPG `SK_Banner_001/002` nur Form. Eigenes Wappen-Material nötig | 👁 + ✚ |



## 4. Grundmaterial (g03)



| Gegenstand | Heute | Vorschlag | Zeichen |

|---|---|---|---|

| Stoff (Cloth), Leinen (Ash_Linen) | `SM_Cloth_001` | Fantasy Interior `SM_Cloth_01…06` (gefaltete Tücher, Ash) | ✔ |

| Bretter (Plank) | `SM_Plank_001`, `SM_Planks_001` | Brushify `S_WoodPlanks_01…04`, `S_WoodPlank_Single_01…05` (Ash) · Fantasy Bundle `SM_Planks` (Ash) | ✔ |

| Stroh (neu) | – | MGE `SM_ThatchingGrass00_*` als Bündel (Ash) | ✔ |



## 5. Holzbau, Palisaden, Zäune (g04, g05) – entschieden: ESRPG-Formen, neue Materialien



| Teile | Heute | Vorschlag | Zeichen |

|---|---|---|---|

| 15 Holzbauteile (Fundament, Wand, Decke, Rahmen, Treppe, Schrägen, Tür-/Fensterrahmen) | `Structures/Wood/SM_Wood_*` | Megascans-Holz aus MGE auf die ESRPG-Meshes (Balken-, Bretter-Materialien), Kanten dunkel | ✚ |

| Strohdach (statt Palmblatt) | `SM_Wood_Roof_001`, `SM_Wood_Half_Roof_001` mit Palm-Textur | Dachform bleibt, Stroh-Material aus MGE `SM_ThatchD_Dense_*` (Textur + Normal) | ✚ |

| Palisade, verstärkte Palisade, Tor (SpikedWall_*) | `SM_Spike_Wall_01/02` | neue Materialien jetzt; später Brushify `S_Fort`, `S_Fort_GatePost`, `S_Fort_Door_*` (Ash) als Formersatz | ✚ |

| Zäune (Farming_Fence_*) | `Structures/Fences/SM_Fence_01…05`, Tor | neue Materialien jetzt; später Windmills `SM_FencePrefab01`/`SM_FenceBoardA…C`, Ultimate Farming `SM_Fence`, MGE `SM_Fence_Rough_01/02` (alle Ash) | ✚ |



## 6. Möbel (g19)



| Gegenstand | Heute | Vorschlag | Zeichen |

|---|---|---|---|

| Tische 1–4 | `SM_Table_001…004` | Brushify `S_Table`, `S_TableWooden`, `S_Table_Round` · Fantasy Interior `SM_Table_01/02` · Modular Town `SM_Table_1…3` · MGE `SM_OldWoodenTable` (alle Ash) – vier auswählen | ✔ (Auswahl) |

| Hocker 1–3, Bank | `SM_Stool_001…003` | Brushify `S_Stool`, `S_Bench` · Fantasy Interior `SM_Stool_01` · Modular Town `SM_Stool`, `SM_Bench` · MGE `SM_OldWoodenBench` | ✔ |

| Regal 1–2 | `SM_Shelf_001/002` | Brushify `S_Shelf` · Modular Town `SM_Shelf`, `SM_CabinetShelf` | ✔ |

| Wandfackel, Standfackel | `SM_Wall_Torch_001`, `SM_Standing_Torch_001` | Weapon_Pack `SM_Wall_Torch1` · Dungeon `SM_Torch` · Fantasy Bundle `SM_Torch01…03`; Standfackel: MGE `SM_LanternPost` (Laterne) oder Fackel auf `S_WoodenPole` | ✔ (gleiche Wahl wie Fackel) |

| Töpfe 1–3 | `SM_Pot_001…004` | Brushify `S_MetalPot*`, `S_MetalFrame` (Kochstelle) · Fantasy Interior `SM_Pot_01/02`, `SM_CeramicPot_01`, `SM_CeramicBowl_*` | ✔ |

| Puppe (Mannequin, Kleiderständer) | `SM_Jess_Dummy_001` | kein Kleiderständer in den Paketen; ESRPG-Form mit Holz-Material | ✚ |

| Übungspuppe (Dummy) | `SK_Dummy` (Treffer-Animation) | Brushify `S_TrainingDummy_01` (Ash); Treffer-Animation entfällt | ✔ + ✚ |



## 7. Bogen und Pfeile (g07, Stufe-1-Teil)



| Gegenstand | Heute | Vorschlag | Zeichen |

|---|---|---|---|

| Bogen (Bow) | `SM_Bow_001` | Brushify `S_Arrow_Bow` (Ash) · Survival Kit Bow (✔F, FBX, CC-BY, einfach) · ESRPG-Form mit neuem Material | 👁 |

| Pfeile (5x Ammo_Arrow) | `SM_Arrow_001` | MGE `SM_Arrow`, `SM_ArrowBundle` (Ash) · Brushify `S_Arrow_Arrow` (Ash) | ✔ |

| Köcher (war Lücke im Mesh-Katalog) | – | Brushify `S_Arrow_Quiver_01/02` (Ash) | ✔ |



## 8. Kleidung und Tasche (g08, g12)



| Gegenstand | Heute | Vorschlag | Zeichen |

|---|---|---|---|

| Seil-Schuhe/-Handschuhe/-Hose, Holzhut, Leinen-Hemd/-Hose | ESRPG-Kleidung auf dem MetaHuman | MetaHuman-Kleidung gibt es in keinem Paket der Stufe 1 → eigenes Kapitel Figuren und Kleidung. Bodenmodelle (`SM_Dropped_RopeShoes_001` …) bis dahin mit neuem Material | ▶ / ✚ |

| Umhängetasche (Backpack_Bag) | `SM_Backpack_001` | Der Rucksack-Platz am Spieler (`BackpackMesh`) nimmt laut Doku ein **statisches** Modell: Fantasy Interior `SM_Bag_01/02` (Ash) oder Dungeon `SM_Pouch_01`; `SK_Barbarian_Bag` nur nach Umwandlung in ein statisches Mesh. Am Boden dasselbe Modell | ✔ + ✚ |



## 9. Wasser, Kochen, Heilung (g24, g21, g22)



| Gegenstand | Heute | Vorschlag | Zeichen |

|---|---|---|---|

| Leder-Trinkschlauch (neu, Stufe 1) | – | in keinem Paket → Einzelstück „waterskin“ auf Fab/Megascans | 🛒 |

| Tonkrug (neu) | `SM_Jar_001` (heute WaterJar) | Brushify `S_WaterJug`, `S_MilkJug` (Ash) · MGE `SM_JuteJug` (Ash) · Fantasy Interior `SM_Jug_01` · Dungeon `SM_Jug`, `SM_Pitcher_01` | 👁 |

| Wasserspeicher (WaterStorage) | `SM_WaterStorage_NoCloth` | Brushify `S_Barrel` oder MGE `SM_WoodenBarrelA` + Tuch | ✚ |

| Gebratenes Fleisch, Fische (Bodenmodelle) | ESRPG | später; Food Pack 01 hat kein rohes Fleisch | ▶ |

| Verband, Moos-Verband | ESRPG | MGE `SK_ClothStripA/B` (Ash) | ✔ |

| Kräutertrank, Brennnesseltrank | ESRPG-Flasche | Fantasy Interior `SM_Flask_01…03` · Modular Town `SM_Bottle_1/2` | ✔ |



## 10. Käufe in einer Runde (🛒)



1. **Steinzeit-Werkzeuge:** scharfer Stein, Steinbeil, Steinhacke, Steinschaufel; wenn im selben Paket: Holzhammer, Keule. Auf Fab nach Paketen suchen und zusätzlich Quixel-Megascans-Einzelscans (Steinwerkzeuge, Feuerstein) prüfen. Galerie, Preis, Lizenz als Bogen vorlegen.

2. **Trinkschlauch** (waterskin) als Einzelstück.

3. Optional: Knochenwaffen, Mörser-Station, Vorhängeschloss – nur wenn beim Zusammensetzen nichts Brauchbares entsteht.



## 11. Lücken, die bleiben



- Kleidung auf dem MetaHuman (Stufe 1 ganz): eigenes Kapitel.

- Knochen, Fell, Sehnen ohne Quelle im Tal (Spielregel, nicht Modell).

- Kleiderständer, Vorhängeschloss: nur ESRPG-Form mit neuem Material.



## 12. Nächste Schritte (Vorschlag)



1. S7even liest den Entwurf, streicht und ergänzt.

2. Claude stellt die 👁-Sprossen als Zoo-Bogen nebeneinander (Messer, Fackel, Speer, Lagerfeuer, Werkbank-Tische, Truhe, Bett, Tür, Fenster, Flagge, Bogen, Tonkrug; Karte `L_AshAssetZoo`, Nahaufnahmen) – S7even wählt je Sprosse.

3. Claude sucht die 🛒-Stücke auf Fab mit Galerie-Bogen – S7even kauft.

4. Danach je Sprosse die Umsetzung als Plan: Lager → Ash, Gegenstands-Tabellen umstellen, Materialien, Blueprint-Anpassung der animierten Stationen, Inventarbilder.



## 13. Bild-Auswahl: Kandidaten-Bögen (Nachtzug 06.10.)



Je 👁-Sprosse ein Bogen unter `docs/reference/galerie-basics/kandidaten_<Sprosse>.jpg`. Alle Ash-Kandidaten sind echte Aufnahmen aus dem Editor (gleiche Bühne, gleiches Licht, Texturen vollständig geladen; Skript `Tools/archiv-altes-ash/capture_candidates.py`, temporäre Actors, nichts gespeichert). Das heutige ESRPG-Modell steht jeweils als Nr. 1 zum Vergleich. **Lager-Kandidaten sind nur als Fab-Galeriebild drin:** Im Lager-Editor liefert die Szenen-Aufnahme nur Schwarz, mit und ohne eigenes Licht, auch auf einer leeren Karte und auch als reine Farbaufnahme – Ursache offen (vermutlich Editor-Fenster im Hintergrund ohne Bildschirm-Tick); beim nächsten Mal mit Lager-Fenster im Vordergrund prüfen oder die gewählten Lager-Pakete erst nach Ash holen und dort aufnehmen.



Beim Antworten reicht je Sprosse die Nummer vom Bogen. Meine Empfehlung:



| Sprosse | Bogen | Empfehlung | Begründung |

|---|---|---|---|

| Messer | 01 | **3** Modular Town Knife (Alternative 5 Orphans) | schlichtes Messer mit Holzgriff, passt zu Stein/Holz; die Weapon-Pack-Dolche (1, 2) sind Waffen, nicht Werkzeug |

| Fackel | 02 | Hand **2** Torch01 · Wand **3/4** Torch02/03 (gleicher Kopf mit Halterung) · Stand: 5 Dungeon-Korb auf Pfahl | eine Familie, dunkles Holz, Kopf aus Stoffwicklung |

| Holzspeer | 03 | **4** Brushify WoodenPole, vorn angespitzt (✚) | 2 und 3 haben Metallspitzen → später Eisenspeer (2) |

| Lagerfeuer | 04 | **3** Medieval Campfire (Lager) · sofort verfügbar: 2 Brushify | Steinring mit Asche liest sich als Feuerstelle; Brushify-Variante glüht bereits (gut für brennend) |

| Werkbank-Tisch | 05 | **7** MGE OldWoodenTable (Alternative 2 Brushify TableWooden) | grobe Bohlen auf Astbeinen = Stein-und-Holz-Zeit; Brushify-Tisch ist glatter, Modular-Town-Tische orange-stilisiert |

| Truhe | 06 | **2** MGE OldWoodenChest · 3/4 Fantasy Interior als „gut“/spätere Truhe | schlichtes Holz mit Runddeckel; die beschlagenen Truhen wirken wie Eisenzeit |

| Bett | 07 | **ESRPG-Form behalten**, neues Holz-Material; später Strohlager (✚) | 2 ist ein Vollbett (Dorf), 3 eine Hängepritsche (Kerker) – beides nicht Stufe 1 |

| Tür | 08 | **4** Medieval Houses Door 02 (Alternative 3) | schlichte Bohlentür ohne Gitter; 2 hat Gitterfenster (Kerker), 6/7 zu hoch |

| Fenster | 09 | **4** Window 01 (zu) + **5** Half Open (offen) aus Medieval Houses | Holzladen statt Glasgitter (6/7 = Stadt, Stufe 3) |

| Flagge | 10 | **4** Fantasy Bundle Flag02 mit eigenem Wappen-Material | stehende Fahne an Stange; 3 ist ein Wandbanner, MGE-Fahnen (6/7) sind Stoffstücke ohne Stange |

| Bogen | 11 | **2** Brushify Arrow Bow + Köcher 3 + Pfeil 5 | schlichter Holzbogen, Köcher schließt die alte Lücke |

| Tonkrug | 12 | **2** Brushify WaterJug (Alternative 3 MilkJug) | runder Lehmkrug mit Ausguss, genau der Tonkrug aus der Crafting-Leiter |

| Axt, Hacke, Spaten | 13 | Steinschaufel → **6** MGE OldShovel (Holzschaufel) · Holzhammer → **7** MGE OldHammer · Eisenbeil später **9** Orphans-Axt oder **4** Brushify | **damit schrumpft der Kauf** auf scharfer Stein, Steinbeil, Steinhacke (Keule bleibt ✚ aus Ast) |



**Nebenbefund Lager:** Der Lager-Editor hat fünf ungespeicherte Assets der Fab-Einfuhr „Survival Kit – Bow“ (`/Game/Fab/Survival_Kit_-_Bow/…`, Bogen-Mesh, Material, 3 Texturen). Deshalb wurde er nicht geschlossen; S7even sollte dort „Alles speichern“ klicken. Der Bogen liegt damit im Lager und kann beim nächsten Aufnahme-Lauf mit verglichen werden.



**Nächste Schritte nach S7evens Wahl:** (1) Kauf-Bogen für scharfer Stein, Steinbeil, Steinhacke, Trinkschlauch (Fab + Megascans). (2) Je gewählter Sprosse die Umsetzung planen: Lager → Ash als ganzes Paket (Medieval Campfire, ggf. Village Props, Orphans), Tabelleneinträge `Drop`/`Usable`, Bau-Tabelle, Physik-Materialien, Inventarbilder.



## 14. Kauf-Bogen Steinwerkzeuge und Trinkschlauch (06.10., nur Suche, nichts gekauft)



Drei Bögen unter `docs/reference/galerie-basics/`: `kauf_A_Pakete.jpg` (15 Steinzeit-Pakete), `kauf_B_Steinwerkzeuge.jpg` (22 Einzelstücke), `kauf_C_Hammer_Keule_Schlauch.jpg` (20 Stück). Rohdaten `kauf_index.json`. Preise brutto geschätzt (Netto-Preis der Fab-API × 1,19; die Fab-Seite zeigt denselben Wert); „UE“ = fertiges Unreal-Paket über den Launcher, „FBX“ = Rohmodell, das über das Lager importiert werden muss. Rot markiert = vom Anbieter als KI-generiert gekennzeichnet (eher meiden).



**Empfehlung (Summe etwa 12–25 €):**



| Sprosse | Empfehlung | Preis | Warum |

|---|---|---|---|

| Steinbeil, Steinhacke, Messer, Holzhammer, Keule in einem | **A-15 Stone Age Weapons** (Etherion Designs, UE) | 21,21 € | Kompletter Satz inkl. Speer und Handstein, realistisch, UE-fertig. Günstigere Alternative **A-11 Survival Stone Tools – Primal Gathering Pack** (Nillusion, UE, 9,53 €): Beil, Hacke, Messer, Hammer mit Feuerstein-Optik, sehr stimmig; dritte Wahl **A-4 Survival Series – Tools and Weapons** (Daniele Calvi, UE, 21,21 €, 5★). |

| Scharfer Stein | **B-15 Sharpened flint** (1,05 €, FBX) oder aus A-15 | 1 € | echter Feuerstein-Scan; B-22 Handaxe Neolithic (15,90 €, Fotogrammetrie) wäre die Luxus-Variante |

| Steinhacke einzeln (falls kein Paket) | **B-14 Stone Pickaxe Miners** (Dereza, UE, 13,78 €) oder B-12 Pickaxe Stone (Arigasoft, FBX, 4,22 €) | 4–14 € | gebundener Steinkopf, realistisch |

| Steinbeil einzeln | **B-5 Stone hatchet** (3,17 €, FBX) oder B-3 Old Primitive Axe (Quixel-Scan, 2,11 €, FBX) | 2–3 € | Lederwicklung, glaubwürdig |

| Trinkschlauch | **C-15 Leather Water Pot** (Quixel Megascans, FBX) | Privat-Preis auf der Seite prüfen, vermutlich ~2 € | gescannter Ledersack mit Riemen, genau der Leder-Trinkschlauch; C-18 Leather Flask ist eine moderne Flachmann-Form |

| Keule | **C-7 Wooden Club** (Polyzero, kostenlos, FBX) oder C-10 Club weapon (AnimaZ, 5,28 €) | 0–5 € | sonst ✚ aus Ast |

| Holzhammer | **kein Kauf**: MGE OldHammer liegt schon in Ash; Quixel-Holzhämmer C-1…C-4 (je 2,11 €) nur, wenn der MGE-Hammer im Spiel nicht gefällt | 0 € | |



Nicht passend: A-5 Survival Tools (Schusswaffen), A-6 Survival Gear (modern), A-8 Tribal Clubs (Low Poly), A-14 Ultimate Stone Age (KI), B-7/B-13/B-19 Flintbound (KI), B-9 Prehistoric Axe Jaw (51 €), C-13/C-14 Mac4D-Keulen (32–38 €), C-16/C-17 (KI).



**Ablauf nach Freigabe:** S7even kauft im Browser (Personal-Lizenz reicht), UE-Pakete über den Launcher ins Lager, FBX-Stücke als Download ins Lager importieren (Texturen mitnehmen, 4K-Grenze), Lizenz in `lager-lizenzen.md`, dann wie die anderen Sprossen in die Tabellen.



**Nachtrag Bogen (Kauf-Bogen D, `kauf_D_Bogen.jpg`, 32 Angebote, Rohdaten `kauf_D_index.json`):** S7even will einen besseren Bogen als die vorhandenen Kandidaten (Brushify-Bogen, Survival-Kit-Bogen). Empfehlung:



| Wahl | Angebot | Preis | Warum |

|---|---|---|---|

| **Erste Wahl** | **D-17 oder D-18 „Historic Medieval Weapon Bow Wood 01/02“** (Quixel Megascans, FBX) + **D-15 „Historic Medieval Weapon Quiver Leather Full 01“** (Quixel, FBX) | 3,17 € + 2,11 € | gescannte echte Langbögen und ein Lederköcher mit Pfeilen, realistischer geht es nicht; FBX über das Lager importieren |

| UE-fertig, günstig | **D-1 HB Medieval Weapons Pack 3** (HB, UE, 5★) | 6,35 € | Bogen, Armbrust, Speer, Schwerter in einem; Bogen schlicht, Rest für Stufe 3 brauchbar |

| Mehr Auswahl | D-7 Medieval Ranged Weapons (Polygonmaker, UE) | 21,21 € | mehrere Bögen und Armbrüste, teils Fantasy-Leuchten |

| Nicht | D-4 (42 €), D-10 (48 €), D-11 (64 €), D-5 Animated Medieval Bows (2,9★) | | zu teuer oder schlecht bewertet |



Die ESRPG-Bogenlogik nutzt ein statisches Bogen-Modell ohne Sehnen-Animation; jeder dieser Kandidaten passt in `DT_UsableItems`, die Pfeile bleiben MGE `SM_Arrow`.



## 15. Stand nach den Käufen vom 06.10. abends



S7even hat gekauft (Galerie `galerie-basics/gekauft_0610.jpg`): **Artisan Tools Pack** (38 Werkzeuge in Holz, Stein, Kupfer, Eisen + Erze, Klumpen, Barren, Ast; UE-Paket bis 5.6), **Quixel Bow Wood 01** und drei **Quixel Lederköcher** (voll, leer 01, leer 02; FBX), **Garden Potting Bench** (FBX). Dazu das KI-Plugin AdaptivePathfindingSystem (für später).



Was sich in der Leiter ändert:

- **Bogen und Köcher:** gesetzt → Quixel Bow Wood 01 als Bogen, Quiver Leather Full 01 getragen, die leeren Köcher als Fund und Deko. Brushify-Bogen/-Köcher werden Zweitwahl (Banditen).

- **Steinwerkzeuge:** zuerst das Artisan Tools Pack im Lager ansehen. Es enthält Steinhämmer, Steinmeißel/-messer, Handsteine und Holzhämmer; ob Steinbeil und Steinhacke als eigene Form dabei sind, muss die Sichtung zeigen. Erst danach entscheiden, ob A-15/A-11 vom Kauf-Bogen noch nötig sind.

- **Holzhammer:** Artisan (Holzhammer) oder MGE OldHammer, kein Kauf.

- **Stufe 2 und 3:** Kupfer- und Eisenwerkzeuge, Erze, Klumpen und Barren aus Artisan ersetzen die ESRPG-Modelle dort gleich mit.

- **Werkbank:** Garden Potting Bench kommt als Kandidat zum MGE OldWoodenTable dazu; Holz dunkler und abgenutzt machen (Material-Instanz).

- **Noch offen zum Kauf:** scharfer Stein (B-15, 1 €) falls Artisan keinen losen Feuerstein hat, Trinkschlauch (C-15 Quixel Leather Water Pot).



**Ins Lager geholt (06.10. 23:10, Claude):** Bogen und drei Köcher als Quixel-glTF („ue_high“, 4K) und die Potting Bench als FBX per Skript importiert nach `/Game/Fab/Quixel_Bow_Wood_01`, `…/Quixel_Quiver_Leather_Full_01`, `…/Quixel_Quiver_Leather_01`, `…/Quixel_Quiver_Leather_02`, `…/Garden_Potting_Bench` (Rohdateien in `G:\AshLager\Import\2026-10-06`). Artisan Tools Pack über den Launcher als 5.6 in das 5.8-Lager geladen. Lizenzen in `lager-lizenzen.md`. Weg für spätere Fab-Einzelkäufe: Download-Adresse über `/i/listings/<uid>/asset-formats/<format>/files/<datei-uid>/download-info` (angemeldet, 10 Minuten gültig), dann `AssetImportTask` im Lager-Editor. Danach: Artisan-Sichtung als Zoo-Reihe, Bogen/Köcher in `DT_UsableItems`.


**Artisan Tools Pack gesichtet (Dateinamen, 06.10. 23:20):** Stein: `StoneAxe`, `StonePickaxe`, `StoneShovel`, `StoneCarvingKnife`, `StoneMallet`, `StoneHoe`, `StoneOre`. Holz: `WoodenMallet`, `WoodenMalletRectangle`, `WoodenShovel`, `WoodenRake`, `WoodenHoe`, `WoodenWoodenBranch`. Kupfer: Axt, Hacke, Meißel, Schnitzmesser, zwei Hämmer, Hacke (Hoe), Erz, Klumpen, Barren. Eisen: Axt, großer Hammer, Hammer, Meißelhammer, Meißel, Schnitzmesser, Hacke, Spitzhacke, Schaufel, Rechen, Mistgabel, Erz, Klumpen, Barren. 38 Meshes, 114 Texturen, Vorführkarte `Maps/Overview`.

→ **Steinbeil, Steinhacke, Steinschaufel, Messer und Holzhammer der Stufe 1 sind damit abgedeckt; der Kauf-Bogen A entfällt.** Offen zum Kauf bleiben nur der lose Feuerstein (B-15, 1 €, optional) und der Trinkschlauch (C-15 Quixel Leather Water Pot). Nächster Schritt: Artisan-Sichtung im Zoo (Lager → Ash als ganzes Paket nach dem Lager-Ablauf), dann die Zuordnung in `DT_Items` (`Drop`/`Usable`).

**In Ash (06.10. 23:40):** Alle sechs Pakete liegen in `Ash/Content/Vendor` (Prüfung PASSED, siehe `vendor-migrationen.md`) und stehen auf der Karte `L_AshKandidaten`: Potting Bench als Nr. 21 in der Werkbank-Reihe, Quixel-Bogen und die drei Köcher als Nr. 21–24 in der Bogen-Reihe, dazu zwei neue Reihen **14 Artisan Stein/Holz** (ESRPG-Werkzeuge daneben) und **15 Artisan Kupfer/Eisen**. Damit ist die Beschaffung der Stufe-1-Basics abgeschlossen; offen sind nur noch Feuerstein und Trinkschlauch als Einzelkauf.

## 16. Auswahl (06.10. abends, S7even) und Austausch-Plan je Sprosse

S7even hat die Karte `L_AshKandidaten` abgelaufen: Die neuen Pakete (Artisan-Werkzeuge, Quixel-Bogen mit Köchern, Potting Bench) gefallen, für die übrigen Reihen gelten die Empfehlungen aus §13 („passt vorerst“). Vor dem Plan wurden alle gewählten Modelle und ihre ESRPG-Gegenstücke im Ash-Editor vermessen (Maße, Pivot, Material, Physik-Material; `Ash/Saved/probe_rungs.json`) und die Bauteile der betroffenen ESRPG-Klassen gelesen (`Ash/Saved/probe_classes.json`). Daraus ergeben sich drei Abweichungen von §13, siehe Fenster, Stehfackel und Bogen.

**Drei Arbeitsarten.** **A** = nur Tabellen (`DT_Items` Schlüssel `Drop`/`Usable`, bei Griff- oder Drehkorrektur zusätzlich eine Zeile in `DT_UsableItems` mit `RelativeTransform` und Handle `Usable`). **B** = Bauobjekt (`DT_BuildingObjects` Spalten `StaticMesh`, `Class`, `CorrectMeshTransform`; dazu eine Ash-Kindklasse nach dem Muster `BP_AshBed`/`BP_AshCampfire`, wenn Kollisionen, Stützpunkte oder Zusatz-Bauteile angepasst werden müssen). **C** = eigene Modellarbeit (Blender) oder Abstimmung mit einem anderen Paket. Qualitätsstufen (`_Gut`, `_Meister`) bekommen dieselben Meshes.

| Sprosse | Zeile(n) | Heute (ESRPG) | Gewählt | Art | Was zu tun ist | Haken |
|---|---|---|---|---|---|---|
| Messer | `Ash_Knife` | `SM_Weapon_Stone_001` (scharfer Stein) | Artisan `StoneCarvingKnife_Mesh` (46 cm) | A | Drop + Usable; Griff-Versatz prüfen (Pivot in der Mitte) | Symbol `T_Icon_Throwing_Blade` passt nicht mehr |
| Beil, Hacke, Schaufel, Holzhammer | `Tool_StoneHatchet`, `Tool_StonePickaxe`, `Tool_StoneShovel`, `Tool_Mallet` | `SM_Hatchet_001` 30×10×77 (Blatt auf X), `SM_Pickaxe_001` 50×11×80 (Kopf auf X), `SM_Shovel_003` 175 cm, `SM_Mallet_001` 58 cm | Artisan `StoneAxe_Mesh` 8×24×83 (Blatt auf **Y**), `StonePickaxe_Mesh` 10×32×82 (Kopf auf **Y**), `StoneShovel_Mesh` 136 cm (Pivot Mitte), `WoodenMallet_Mesh` 57 cm | A | Drop + Usable; Beil und Hacke sind um 90° anders ausgerichtet, Schaufel hat einen anderen Griffpunkt → je Werkzeug eine `DT_UsableItems`-Zeile `Ash_U_<Item>` (Klasse `BP_UsableItem_Base`, Socket `socket_weapon_r`, Drehung/Versatz) + Handle `Usable` | Treffer-Fähigkeiten (`Item_Launch_Tool_Stone`, `_Shovel_Stone`) laufen über die Figur, nicht über das Mesh → Handtest Baum fällen, Stein hauen, graben. Stufe 2/3 (`Workbench_MetalHatchet` usw.) gleich mit Artisan Copper*/Iron* vorbereiten |
| Rohstoffe (Sprosse 0) | `Component_IronOre`, `Ash_Ore_Copper`, Klumpen/Barren-Zeilen | ESRPG-Erz/-Barren | Artisan `StoneOre`/`CopperOre`/`IronOre`, `*Lump`, `*Ingot` | A | nur Drop | – |
| Fackel (Hand) | `Weapon_Torch` (Drop in `DT_Items`, Mesh in `DT_UsableItems.Weapon_Torch`) | `SM_Torch_001` 12×12×91 | Fantasy Bundle `SM_Torch01` 19×19×103 | A, evtl. Kind | Drop + `DT_UsableItems.StaticMesh`; `BP_UsableItem_Torch` hat Licht, Partikel `PS_TorchFire` und Ton bei 0/0/0 ohne Socket → im Play prüfen, wo die Flamme sitzt; wenn falsch: Kindklasse `BP_AshTorch` mit Versatz auf den Fackelkopf, Klasse in `DT_UsableItems` | Fackel-Pivot liegt in der Mitte (ESRPG 5 cm darüber) |
| Fackel (Wand) | `Building_Decoration_Wall_Torch` | `SM_Wall_Torch_001` 15×33×93 | Fantasy Bundle `SM_Torch02` 43×65×104 (ragt 65 cm aus der Wand) | B | `StaticMesh`; Partikel sitzt im BP fest bei (0, 25, 65) → Kindklasse `BP_AshWallTorch` (Parent `BP_Building_WallTorch`) mit Partikel/Licht am neuen Kopf, `Class` in der Tabelle | – |
| Fackel (stehend) | `Building_Decoration_Standing_Torch` | `SM_Standing_Torch_001` 173 cm | **Abweichung:** die Dungeon-Fackel vom Bogen (Nr. 5) ist eine Wandfackel (70 cm, Halterung) → ESRPG-Form behalten, Holzmaterial neu (wie Bett) | B (Material) | Mesh-Kopie mit neuem Material | – |
| Holzspeer | `Weapon_WoodenSpear` | `SM_Spear_001` 7×55×210 | Brushify `S_WoodenPole` 295 cm, liegt auf X | C | Blender: auf ~200 cm kürzen, Spitze anschnitzen, Pivot an den Griff, Achse Z → Import `SM_AshSpear_Wood` nach `Ash/Items/Meshes`, dann A | bis dahin bleibt der ESRPG-Speer |
| Lagerfeuer | `Building_Campfire` | `SM_Campfire_001` 87×90×40 (Feuer-Partikel z 20, Licht z 25, Baukollision 45×45×10, Stützpunkte ±30) | Medieval Campfire `Campfire` 146×148×47, Pivot unten, 9,4 k Verts, 1 LOD (**seit 06.10. 23:53 in `Ash/Content/Vendor/Medieval_Campfire`, Prüfung PASSED**) | B | `StaticMesh`; in `BP_AshCampfire` (vorhanden) Partikel/Licht auf ≈ z 40/45 heben, Baukollision auf 70×70×20; Feuerschaden-Kugel (65 cm) bleibt | Zerstörungs-Mesh (`BP_Building_Chaos_Campfire`) zeigt weiter ESRPG-Trümmer; kein Physik-Material; Brushify `S_Campfire_01` (glüht) später als brennende Variante denkbar |
| Werkbank | `Building_Workbench` | `SM_WorkingBench_001` 255×83×128 + Skelett-Mesh `SK_WorkingBench_001` mit `ABP_Workbench` (bewegte Werkzeuge), Baukollision 260×90×120, Stützpunkte ±130/±30 | Garden Potting Bench 85×37×77 | B | Kindklasse `BP_AshWorkbench` (Parent `BP_Building_Workbench`, erbt das Reparatur-Fach): Skelett-Werkzeuge ausblenden, Baukollision und Stützpunkte auf die Bank; `Class`, `StaticMesh`, `CorrectMeshTransform` **Scale ≈ 1,4** (→ 119×52×108 cm; auf der Karte prüfen); Material `Material_002` dunkler (Material hat keine Parameter → Kopie mit Multiply oder kleines Ash-Master-Material + MI); laut Entscheidung „Tisch mit Handwerkzeug“ Artisan-Steinwerkzeuge als Deko-Bauteile auf die Bank legen | Bewegte Werkzeuge beim Herstellen entfallen (akzeptiert) |
| Truhe | `Building_Chest` | `SM_Chest_003` 90×63×50 (Vorschau) + `SK_StorageChest_1` mit `ABP_Chest` (Deckel), Baukollision 90×70×40 | MGE `SM_OldWoodenChest` 112×52×37 (hat schon `PM_Wood`) | B | Kindklasse `BP_AshChest` (Parent `BP_Building_Chest`): Skelett-Mesh leer, Baukollision 112×52×38, Stützpunkte ±45/±20; `Class`, `StaticMesh` | Deckel öffnet nicht mehr (ein Stück); später Deckel abtrennen + riggen |
| Bett | `Building_Bed` | `SM_Bed_001` 244×119×51 | ESRPG-Form behalten | B (Material) | Mesh-Kopie `SM_AshBed_001` in `Ash/Items/Meshes` mit neuem Holzmaterial (MI aus MGE/Brushify-Holz, `PM_Wood`), `StaticMesh` auf die Kopie | später Strohlager (✚) |
| Tür | `Building_Door` | `SM_Wood_Door_001` 121×25×215 (Pivot 42 cm über Mitte), `DoorLockSocket` bei (30, 0, −42) | Medieval Houses `SM_MH_02_Wood_Door_02` 132×17×225, Pivot an der Angel-Ecke unten | B | `StaticMesh` + `CorrectMeshTransform` (Scale ≈ 0,92 / 1 / 0,96, Versatz so, dass die Angel am ESRPG-Rahmen sitzt; Rahmen-Öffnung ≈ Türmaß 121×215); `BP_AshDoor` (Parent `BP_Building_Door`) nur, falls das Schloss verrutscht | Drehachse beim Öffnen im Play prüfen; Zerstörungs-Mesh ESRPG; kein Physik-Material |
| Fenster | `Building_Window` | `SM_Wood_Window_001` 164×16×114 (Rahmen-Öffnung) | **Abweichung:** Medieval-Houses-Fenster sind 60×60 cm → 2,7-fach skaliert würden die Bretter zu dick → ESRPG-Form behalten, Material neu (wie Bett); die MH-Fenster/-Läden für Dorfhäuser und POIs | B (Material) | Mesh-Kopie mit neuem Material | – |
| Flagge | `Building_Totem` | `SM_Totem_001` 82×29×175, Baukollision 80×80×160, Besitz-Kugel 32 | Fantasy Bundle `SM_Flag02` **234×123×793** (7,9 m, Stoff animiert `M_FabricAnimated`) | B | `StaticMesh` + `CorrectMeshTransform` **Scale 0,35** (→ 82×43×278 cm), `BP_AshFlag` (Parent `BP_Building_Totem`) für Baukollision 50×50×280; Name/Beschreibung „Flagge“ (deutsch) in `DT_Items` und `DT_BuildingObjects`; eigenes Wappen-Material später (Wappen-Runde) | Stoffanimation skaliert mit (prüfen); Besitz-Logik (`BPI_Ownership`) unverändert |
| Bogen | `Weapon_Bow` (Mesh in `DT_UsableItems.Weapon_Bow`) | Skelett-Mesh `SK_Bow` 144 cm (Achse Z, Socket `hand_l`, Sehne animiert), Pfeil-Bauteil „Arrow“ im `BP_UsableItem_Bow` | Quixel `SM_xiwkeab_tier_1` 178 cm, **liegt auf X, starr** | A jetzt, C später | **Stufe A:** `DT_UsableItems.StaticMesh` = Quixel, `SkeletalMesh` leer, `RelativeTransform` Drehung 90° (X→Z) + Scale 0,8; Drop in `DT_Items`. **Stufe B (Animationskapitel):** Quixel-Bogen in Blender auf das `SK_Bow`-Skelett riggen → Sehne bewegt sich wieder wie bei ESRPG | Stufe A: Sehne starr, Pfeil-Bauteil sitzt evtl. falsch (Socket auf `SK_Bow`) → Play prüfen |
| Köcher | neu | – | Quixel `Quiver Leather Full 01` 87 cm (getragen), `01`/`02` leer | C | Getragen = Ausrüstungskapitel (Rücken-Platz ist der Rucksack-Platz, Schlüssel `Jess`/BackpackMesh → eigener Socket nötig); leere Köcher jetzt als Fund-/Deko-Props (Banditenlager, Spawner) | – |
| Pfeil | `Ammo_Arrow` (Drop), Projektil `Ammo_Bow_Arrow` (`BP_Projectile_Arrow`, `SM_Arrow_Projectile`) | `SM_Arrow_001` 79 cm auf X | MGE `SM_Arrow` 96 cm, **Achse Z**, Pivot an der Nocke | C | Drop = MGE; Projektil-Mesh und Flugrichtung mit P6 (Paket 7c Bogen) abstimmen: 90° Drehung über Kindklasse oder gedrehte Mesh-Kopie | nicht ohne P6 anfassen |
| Tonkrug | `Ash_ClayJug`, `Ash_ClayJug_Raw` | – | **erledigt 06.10.** (Brushify `S_WaterJug` 32 cm; ungebrannt `SM_AshClay` Platzhalter) | – | nur noch Symbol | – |

**Werkzeuge dafür (Vorschlag, noch nicht gebaut):**
1. `Tools/ash_tables/ash_meshes.csv` (Zeile, Drop, Usable, Drehung, Versatz) + `apply_meshes.py` – schreibt `Drop`/`Usable` in `DT_Items` (Helfer wie `set_drop_mesh` in `apply_slice.py`), legt bei Drehung/Versatz die `DT_UsableItems`-Zeile an und setzt den Handle; `--dry`, CSV-Sicherung, Vergleich aller anderen Zeilen wie bei `apply_items.py`.
2. `ash_building_meshes.csv` + `apply_building_meshes.py` – `StaticMesh`, `Class`, `CorrectMeshTransform` in `DT_BuildingObjects` (Muster `apply_campfire.py`).
3. Kindklassen per Python/DSL in `/Game/Ash/Items`: `BP_AshWorkbench`, `BP_AshChest`, `BP_AshWallTorch`, bei Bedarf `BP_AshDoor`, `BP_AshFlag`, `BP_AshTorch`; `BP_AshCampfire` anpassen.
4. `check_meshes.py` – jede getauschte Zeile zeigt das neue Modell, Pfade existieren, keine ESRPG-Pfade mehr in getauschten Zeilen; Handtest-Punkte: Griff/Ausrichtung in der Hand, Flamme, Tür-Angel, Bogen-Pfeil, Baum fällen.
5. Danach: Physik-Materialien auf die neuen Materialien (Artisan, Quixel, Medieval Houses, Fantasy Bundle, Medieval Campfire haben keine → `PM_Wood`/`PM_Rock`/Metall; Vendor-Änderung, nach Neu-Import wiederholen, wie Brushify-Nanite); Symbole rendern (SceneCapture-Skript, alle getauschten Zeilen); Zerstörungs-Meshes bleiben vorerst ESRPG.

**Reihenfolge (Vorschlag):** (1) A-Block Werkzeuge, Messer, Rohstoffe, Hand-Fackel – ein Skript, eine Handtest-Runde. (2) B-Block Lagerfeuer (Paket ist in Ash), Truhe, Werkbank, Flagge. (3) Tür, Bett- und Fenster-Material, Wandfackel. (4) Bogen Stufe A und Pfeil mit P6 abstimmen. (5) Speer in Blender. (6) Physik-Materialien und Symbole.

**Lager-Stand 06.10. 23:50:** S7even hat den Lager-Editor gespeichert und geschlossen (Survival-Kit-Bow-Assets liegen auf der Platte). Das Paket `Medieval_Campfire` wurde danach ohne Fenster nach `/Game/Vendor/Medieval_Campfire` sortiert (`-run=pythonscript lager_sort_pack.py`), nach Ash kopiert (ohne `Map/`); Prüfung `check_vendor_migration.py` **PASSED** um 23:53 (6 Assets), sobald Play im Ash-Editor zu Ende war.

**Entschieden 06.10. 23:58 (S7even):** Fenster ja (ESRPG-Form, neues Material), Stehfackel ja (ESRPG-Form, neues Material), Bogen ja (Stufe A starr jetzt, Stufe B Rig im Animationskapitel), Rest auch ja (Potting Bench Scale 1,4, Flagge Scale 0,35, alle übrigen Zeilen der Tabelle). Die Umsetzung übernimmt der Chat „Asset-Wechsel“ (S7even 07.10.; Übergabe in `2026-10-06-uebergabe-offen.md`, Abschnitt 8).

**Stand 07.10. mittags (Chat „Asset-Wechsel“):** Block A und B fertig und handgetestet. Dazu: Schlafrollen-Symbol, Werkbank 1,8-fach (S7even), Bogen Stufe A als eigene Klasse `BP_AshBow` (ESRPG-Skelett unsichtbar für Sehne/Pfeil, Lage aus den `SK_Bow`-Knochen; Handtest ok), Holzspeer ohne Blender per `Tools/archiv-altes-ash/make_spear.py` aus Brushify `S_WoodenPole` (Handtest „passt erstmal grob“), Symbole für Bogen und Speer. Leere Köcher als Lager-Deko gestrichen (S7even). Offen: Pfeil/Projektil mit P6 (Paket 7c), getragener Köcher und Bogen-Rig (Ausrüstungs-/Animationskapitel), Start-Werkbank im Tal (L_AshValley vorerst außen vor).
