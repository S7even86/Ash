# Flusstal: Auto-Landschaftsmaterial, funktionales Wasser, Brücken und Ressourcen – Plan

> **Wasser-Teil ersetzt durch** `docs/superpowers/plans/2026-10-04-wasser.md` (gebaut 04.10., Angeln zurückgestellt). Material: Brushify Fantasy Pack gekauft statt Eigenbau.

> **Für agentische Arbeiter:** Pflicht-Skill: superpowers:subagent-driven-development (empfohlen) oder superpowers:executing-plans. Schritte mit Checkbox (`- [ ]`).

**Ziel:** Das Tal bekommt ein Brushify-artiges Auto-Landschaftsmaterial (Gras, Acker, Weg, Kies/Fels automatisch nach Neigung und Höhe), einen Fluss, in dem man trinken, Flaschen füllen, schwimmen und tauchen kann, dazu Brücke, Steg, Trittsteine, Ufer-Pflanzen und Kulturland-Props.

**Architektur:** Das Material entsteht als Kopie von `M_Landscape_Master` (behält alle 8 MGE-Layer, RVT, Pfützen, Wetter) plus ein neuer Layer `Auto`, der sich selbst nach Neigung/Höhe/Rauschen mischt; gemalte Layer überschreiben ihn (Prinzip wie `Auto_LYR` im Oak-Forest-Material). Wasser nutzt das aktivierte Engine-Water-Plugin für die Optik; Schwimmen läuft über das ESRPG-Movement (`MOVE_Swimming` via Physics Volume mit `bWaterVolume`), Trinken über einen eigenen Interaktions-Actor mit `BPI_InteractionObject` (Tutorial `eGfvr66mA6Q`).

**Tech Stack:** UE 5.8 Material-Graph (MCP `MaterialTools`), Water-Plugin (experimentell, in `Ash.uproject` aktiv), ESRPG-Blueprints (`BP_Character_Player`, `BP_FishingPlace_Sphere`, `BPI_InteractionObject`), Python-Tools über `Tools/ue_remote.py`, Prüfskripte über `Tools/run_check.sh <script> <TAG>`.

**Spec:** `docs/archiv/vor-umps/analysis/2026-10-03-abend-levelbau.md` (Entscheidungen 03.10.), Faktenbasis: Recherche vom 03.10. (Wasser-, Brücken-, Foliage- und Material-Bestand, siehe Abschnitt „Bestand“).

## Global Constraints

- Mittelalterliche Kulturlandschaft, Flusstal Variante A: Hauptfluss in großer S-Kurve durch die Mitte, Dorf auf einer Seite, Holzbrücke am Dorf, Steg/Trittsteine abseits, **keine Furt**.
- Pflicht-Layer: Gras/Wiese, Acker/Feldboden, Feldweg/Trampelpfad, Kies/Fels/Pflaster.
- Brushify nur als Lernvorlage (Logik mit eigenen Nodes nachbauen). Keine Brushify-Dateien ins Projekt (Lizenz unbelegt, nicht in der Fab-Liste). Riverology/Oceanology/LakeSideCabin nicht verwenden (Lizenz unbelegt).
- **Zwei Wasser-Varianten (Entscheidung S7even 04.10.):** Fließgewässer (Fluss, Bach) mit dem Engine-Water-Plugin (`WaterBodyRiver` am Spline). Stehende Gewässer (See, Teich, Tümpel, später Moor) als einfache Wasserfläche nach ESRPG-Muster (`BP_WaterPlane` + eigenes Material). Schwimmen und Trinken sind bei beiden gleich: Wasser-Volumen (`PhysicsVolume`, `bWaterVolume`) plus `BP_AshDrinkZone` mit `WaterType`. Optik bei Bedarf über die Fab-Shader „Water Materials“ (tharlevfx, im Besitz, Download nötig). Zusatz zu Task 3: zweiter Prüfkörper „See“ als Wasserfläche auf `L_AshTerrain`; `check_water.py` prüft Schwimmen und Trinken an beiden Varianten.
- **Material für See/Teich (Fund 04.10.):** Brushify (gekauft, Projekt `G:UnrealProjectsBrushify`, gemeinsamer Ordner `Brushify/Materials/Water/Ocean`): `M_Ocean` ist durchscheinend, mit Tiefen-Ausblendung, Uferschaum (`EdgeFoam`, `Foam_Distance`), bewegten Normalen (`Motion_4WayChaos_Normal`) und `WaterColor`; die Instanz `MI_Forest_Inst` ist die Waldsee-Variante. Für stehende Gewässer passend (keine Fließrichtung nötig), über das Lager holen. Nicht verwenden: die Brushify-Kopien auf F: (Tropical 4.26) und I: (Smart Brush System, RAR), Lizenz unbelegt. Ersatz ohne Kauf: `StarterContent/M_Water_Lake` (Epic). Unter Wasser braucht die Wasserfläche ein eigenes Unterwasser-PostProcess-Volumen (das Water-Plugin bringt das selbst mit).
- **Tauchen (Entscheidung S7even 04.10.):** **45 s Luft** (einstellbar in der Tuning-Tabelle, z. B. `DT_AshCombatTuning`/Spielwerte, Name `DiveAirSeconds`). Luftleiste nur, wenn der **Kopf** unter Wasser ist (Atempunkt am Kopf, Thread 1448964319214829648). Danach Schaden je Sekunde, schnelles Auffüllen beim Auftauchen. Unterwasser-Sicht je `WaterType` (Fluss klar, See grünlich trüb, Moor später fast blind). Schwimmen/Tauchen macht nass und kühlt über `AC_AshTemperature`. P1: Unterwasser-Ressourcen, Höhlen/Ruinen, Trank/Fertigkeit für längeres Tauchen.
- Neues Landschaftsmaterial muss `MF_SnowandRain` bekommen (Tool `Tools/archiv-altes-ash/setup_weather_ground.py`, Liste `MATERIALS`), sonst bleibt es bei Regen/Schnee trocken.
- Vor dem Bearbeiten von Vendor-Dateien sichern (`Ash\Saved\VendorBackup\<Datum>\`). Vendor liegt nicht in git.
- Ablageort neuer Assets: `Ash/Environment/Materials/Landscape` für Material (von S7even bestätigt). Für alle weiteren neuen Ordner im Content **vorher bei S7even per Klick nachfragen**, keine CSV/Notizen in Content.
- `L_AshValley` wird erst nach OK von S7even angefasst; Tests laufen auf eigener Testkarte.
- `EditorAssetLibrary` liefert während PIE `False`: Klassen vor dem Play auflösen. Nach Änderung eines BP-Klassen-Defaults und Compile den `Ash_SkyDriver` des Tals speichern, sonst verweigern Checks das Laden.
- ESRPG-Bäume/Pflanzen als erntbare Ressource nur über Foliage-Typen (pro Art 3 Assets: Baum-BP, `FT_`, `BP_AshInstanced_`).
- Sprache der Commit-Messages: Deutsch wie im Repo; Anhang `Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`.

## Review Focus

1. Auto-Maske auf unbemaltem Landscape: ohne gemalten Layer `Auto` ist der Boden schwarz oder weiß. Erwartung: Fill von `Auto` auf 100 % beim Anlegen, Test prüft den Pixelwert.
2. Wasser tief genug für Kopf: Wenn das Physics Volume zu flach ist, schwimmt die Figur nie, wenn zu hoch, schwimmt sie am Ufer in der Luft. Erwartung: Schwimmen beginnt ab Brusttiefe, Ufer bleibt Laufen.
3. Ertrinken/Sauerstoff: Tauchen verbraucht Sauerstoff, danach Schaden, Auftauchen füllt auf. Bisher durch nichts im Projekt geprüft.
4. Trinken im Mehrspieler: Durst muss auf dem Server geändert werden (Client-Interaktion → Server), sonst nur lokal sichtbar.
5. Brücke ohne Kollision/ohne Navmesh: Spieler fällt durch oder Banditen-KI findet keinen Weg über die Brücke.
6. Wetter auf Wasser/Uferboden: Regen/Schnee über dem Fluss und Schnee auf nassem Ufer dürfen nicht den Wasserkörper weiß überziehen.
7. Speichern/Laden: Wasserzonen sind Level-Actors und überleben das Laden, gefüllte Flaschen sind Items (müssen im Savegame bleiben).

---

## Bestand (Fakten, nicht neu suchen)

- **Water-Plugin:** aktiv, experimentell (`G:\Unreal Engine\UE_5.8\Engine\Plugins\Experimental\Water`, Materialien `/Water/Materials/WaterSurface/Water_Material_River` u. a.). Im Projekt: kein WaterBody, kein Wasser im Tal.
- **Schwimmen (ESRPG):** `BP_Character_Player/_Human` haben `MOVE_Swimming`, `Dive`, `FastSwim`, `Oxygen/MaxOxygen`, `Death_Swimming`, `BreathPoint`. Demo-Maps nutzen `Water_PhysicsVolume` mit `bWaterVolume` plus `BP_WaterPlane`. Unterwasser: `PI_LocalFog_UnderWater`, `SC_Underwater_Loop`.
- **Trinken:** Durst vorhanden (`ChangeThirst_BPI`). Trinken aus Item `Usable_WaterJar` (`BP_Ability_ChangeState_WaterJar`). Brunnen `BP_Well` ist Crafting-Station (Rezept `Well_WaterJar`). **Fehlt:** direkt am Gewässer trinken, Flasche füllen am Gewässer, Regenfass.
- **Angeln:** `BP_FishingPlace_Sphere` (in Wasser stellen), Angel vorhanden.
- **Kollisionskanäle:** `WaterTrace` (ECC_GameTraceChannel5), `Water` (ECC_GameTraceChannel6) aus ESRPG in `DefaultEngine.ini`.
- **Brücke:** im Projekt `Vendor\ModularLostRuinKit\Models\Structure\SM_Wood_Structure_Bridge_1` (Nanite). Steg: `FantasyBundle\Meshes\SM_WoodenPier01` im Lager `G:\AshLager` (Migration über `Tools\lager_migrate.py`, Nanite nein). Zaun: MGE `Meshes\Fences\*`, `BP_FenceTool`. Planken: MGE `OldWoodenBoards`, `WoodenPlank`.
- **Steine:** `Vendor\MAEOakForest\Meshes\Environments\Rocks\SM_Mossy_Rock_a-e`, `SM_Rock_a-d`; `Vendor\ModularLostRuinKit\Models\Nature\Rocks\SM_Medium_Rock_1-9`; MGE `3D_Assets\MossyRock*`, `MossyStonesPack`.
- **Kulturland:** MGE `3D_Plants\WheatGrassA/B` mit `F_*`, PCG `PFS_WheatField`, `PFS_GrassField`; Karren: MGE `WoodenWheelbarrow`, `WoodenWheelA/B`, Lager `Ship\Medieval_Carts\SM_Medieval_Cart_02/03`; Fässer/Kisten/Eimer: MGE `WoodenBarrel*`, `WoodenBox`, `OldWoodenBucket*`; Windmühle: MGE `SM_WindmillWings`, `BP_Windmill_Blades`; Vogelscheuche `SK_Scarecrow`.
- **Fehlt auf der Platte (nur Fab-Besitz, Download nötig):** Schilf/Rohrkolben/Ufer-Pflanzen (`Megascans: Aquatic`, `Megaplants: Common Bulrush`, `Megaplants: Dry Common Reed`), Scheune/Mühle (`Countryside: Windmills & Barns`, `Watermills / Nature Environment`), Wasser-Shader (`Water Materials` von tharlevfx), Heuballen (kein gutes Mesh; Notlösung `UltimateFarming\SM_Load_of_Wheat` aus dem Lager). Seerosen und Trittsteine gibt es nirgends fertig.
- **Material:** `M_Landscape_Master`-Layer: Dirt, Fields, ForestGround, Grass, HeavyMud, Mud, PlowedSoil, StonyGround (+ Hilfslayer FoliageMask, Wetness); LayerInfos unter `/Game/Vendor/MedievalGameEnvironment/Environment/LayerInfo/`. Tal hat echte Landscape; `L_AshTests` hat **keine** (Boden ist Mesh `Ash_Test_Boden`).
- **Wetter-Tool:** `Tools/archiv-altes-ash/setup_weather_ground.py` ist idempotent; Doku „8 Master“ ist veraltet, das Skript führt 11.

## Dateistruktur

| Pfad | Aufgabe |
|---|---|
| `Ash/Environment/Materials/Landscape/M_AshLandscape_Auto` | Master: Kopie von `M_Landscape_Master` + Layer `Auto` |
| `Ash/Environment/Materials/Landscape/MI_AshLandscape_Valley` | Instanz mit Tal-Parametern |
| `Ash/Environment/Materials/Landscape/Auto_LayerInfo` | LayerInfo für `Auto` |
| `Ash/Dev/Maps/L_AshTerrain` (Ordner vorher bestätigen) | Test-Landscape 1009×1009 mit Fluss-Testbereich |
| `Ash/World/Water/` (Ordner vorher bestätigen) | `BP_AshDrinkZone`, `BP_AshWaterSwimVolume`, Wasser-Materialinstanzen |
| `Ash/World/Props/Bridges/` (Ordner vorher bestätigen) | `BP_AshBridge_Wood`, `BP_AshFootbridge` |
| `Tools/build_auto_landscape.py` | Material anlegen und verdrahten |
| `Tools/archiv-altes-ash/setup_water.py` | WaterZone/WaterBody/Volumes/Drink-Zones auf Testkarte |
| `Tools/add_water_interaction.mjs` | Blueprint-DSL für `BP_AshDrinkZone` und Flaschen-Füllen |
| `Tools/check_landscape_auto.py`, `check_water.py`, `check_bridges.py` | Prüfungen (Muster: `Tools/archiv-altes-ash/check_camp_fire.py`) |
| `docs/tests/bilder/` | Vergleichsbilder, `docs/tests/week-07-wasser-checkliste.md` Handtest |

---

## Phase 0 – Vorbereitung (S7even, vor dem Bau)

### Task 0: Downloads und Bestätigungen

**Files:** keine Code-Änderung.

- [ ] **Schritt 1:** S7even lädt aus seiner Fab-Bibliothek in einen eigenen Staging-Ordner (nicht ins Projekt): `Megascans: Aquatic`, `Megaplants: Common Bulrush`, `Megaplants: Dry Common Reed`. Ohne diese Pakete gibt es kein Schilf (Task 8 fällt auf Notlösung zurück).
- [ ] **Schritt 2 (optional):** `Countryside: Windmills & Barns` laden, falls Scheunen/Höfe gewünscht sind.
- [ ] **Schritt 3:** Per Klick bestätigen lassen: Ordner `Ash/World/Water`, `Ash/World/Props/Bridges`, Testkarte `Ash/Dev/Maps/L_AshTerrain`.
- [x] **Schritt 4:** Entschieden 04.10. (S7even): Flusswasser ist roh trinkbar, ohne Nachteil. Später kommen weitere Wasserarten mit eigener Wirkung: Salzwasser (macht durstiger), Moorwasser, verdorbenes Wasser. Die Trinkzone bekommt dafür schon jetzt eine Variable `WaterType` (Standard `Fresh`), damit spätere Arten nur einen neuen Wert brauchen.

---

## Phase 1 – Material (heute Abend machbar)

### Task 1: Testlandschaft anlegen

**Files:** Create `Ash/Dev/Maps/L_AshTerrain.umap`, Create `Tools/create_terrain_test.py`.

**Interfaces:** Produces: Karte `L_AshTerrain` mit Landscape-Actor (Tag `IsLandscape`), Seed-Gelände: flaches Tal mit 20 m Höhenunterschied, steiler Hang an einer Seite, vertiefte Flussrinne in S-Kurve.

- [ ] **Schritt 1:** Neue leere Karte `L_AshTerrain` in `Ash/Dev/Maps` (Ordner bestätigt in Task 0), Landscape 1009×1009 Quads (63×63 Components, 1×1) per Python (`unreal.LandscapeProxy`/Landscape-Mode) erzeugen. **Wenn Python-Erzeugung fehlschlägt:** S7even legt per Landscape-Mode > Manage > New an (2 Minuten), danach läuft das Skript weiter.
- [ ] **Schritt 2:** Heightmap-Seed schreiben: Sinus-Hügel (Amplitude 6 m), Hang (Rampe 0→25 m auf 80 m Breite), Flussrinne 2,5 m tief, 10 m breit in S-Kurve.
- [ ] **Schritt 3:** Tag `IsLandscape` auf den Proxy setzen (Muster `Tools/archiv-altes-ash/fix_landscape_overlap.py`).
- [ ] **Schritt 4:** Test: `python Tools/ue_remote.py G:/Game/Tools/create_terrain_test.py --timeout 120`, danach Karte laden und prüfen, dass Landscape-Actor existiert.
- [ ] **Schritt 5:** Commit `Testlandschaft L_AshTerrain angelegt`.

### Task 2: Master `M_AshLandscape_Auto` bauen

**Files:** Create `Tools/build_auto_landscape.py`, `Ash/Environment/Materials/Landscape/M_AshLandscape_Auto`, `MI_AshLandscape_Valley`, `Auto_LayerInfo`.

**Interfaces:** Consumes: `M_Landscape_Master` (Layer-Namen siehe Bestand). Produces: Material mit Layer `Auto`; Parameter `WaterLevelZ` (Skalar, Weltkoordinate Wasseroberfläche in cm), `MudBand` (Breite der Schlammzone, Default 120), `SlopeStart` (Default 25), `SlopeEnd` (Default 42), `NoiseScale`, `NoiseAmount` (Default 0.25).

Regeln des `Auto`-Layers (Brushify-Prinzip, mit eigenen Nodes):
1. Basis: `Grass`.
2. Neigung: Winkel = `acos(VertexNormalWS.z)` in Grad; `SlopeMask = smoothstep(SlopeStart, SlopeEnd, Winkel)`, mit Rauschen (`NoiseAmount`) gebrochen → `StonyGround`.
3. Ufer: `BankMask = 1 - saturate((WorldPosition.z - WaterLevelZ) / MudBand)` → `Mud` (nass) und unter `WaterLevelZ` → `StonyGround` (Kies im Flussbett).
4. Variation: großflächiges Rauschen (`NoiseScale`) mischt 15 % `Dirt` in `Grass`.
5. Gemalte Layer (`Dirt` = Feldweg, `Fields`/`PlowedSoil` = Acker, `HeavyMud`, `ForestGround`) überschreiben `Auto`.

- [ ] **Schritt 1 (Test zuerst):** `Tools/check_landscape_auto.py` schreiben. Es lädt `L_AshTerrain`, liest `M_AshLandscape_Auto` und prüft: Layer `Auto` im `LandscapeLayerBlend` vorhanden, alle 8 MGE-Layer noch vorhanden, Parameter `WaterLevelZ/MudBand/SlopeStart/SlopeEnd` existieren, Material kompiliert ohne Fehler. Lauf: `Tools/run_check.sh check_landscape_auto.py AUTO1`. Erwartung: FAIL („Material nicht gefunden“).
- [ ] **Schritt 2:** Backup: `M_Landscape_Master` nach `Ash\Saved\VendorBackup\2026-10-03\` kopieren (nur Sicherung, Original bleibt unverändert).
- [ ] **Schritt 3:** `build_auto_landscape.py`: `M_Landscape_Master` duplizieren nach `Ash/Environment/Materials/Landscape/M_AshLandscape_Auto`, neuen Layer-Eingang `Auto` im `LandscapeLayerBlend` anlegen (Blend-Typ wie die übrigen), Auto-Zweig aus den Knoten oben aufbauen (`VertexNormalWS`, `ArcCosine`, `SmoothStep`/`Lerp`, `WorldPosition`, `Noise`, `BlendMaterialAttributes`, Layer-Funktionen `ML_Grass`, `ML_StonyGround`, `ML_Mud`, `ML_Dirt` wiederverwenden), `recompile`.
- [ ] **Schritt 4:** `Auto_LayerInfo` anlegen (Weight-Blended), Instanz `MI_AshLandscape_Valley` mit Defaults anlegen.
- [ ] **Schritt 5:** Wetter: `M_AshLandscape_Auto` in die Liste `MATERIALS` in `Tools/archiv-altes-ash/setup_weather_ground.py` eintragen (die Kopie enthält die Funktion evtl. schon; das Tool ist idempotent und meldet „schon drin“). Aufruf `python Tools/ue_remote.py G:/Game/Tools/archiv-altes-ash/setup_weather_ground.py --timeout 30` bei offenem Editor ohne Play.
- [ ] **Schritt 6:** Material auf die Landscape in `L_AshTerrain` setzen, `Auto` voll füllen (Fill-Layer), Screenshot Draufsicht und Hang nach `docs/tests/bilder/auto_material_01.png`.
- [ ] **Schritt 7:** Lauf `Tools/run_check.sh check_landscape_auto.py AUTO1`, Erwartung PASSED. Zusätzlich prüfen: Landscape-Pixel am Hang ≈ Fels, in der Rinne ≈ Kies/Schlamm, auf der Ebene ≈ Gras.
- [ ] **Schritt 8:** Commit `Auto-Landschaftsmaterial M_AshLandscape_Auto (MGE-Layer + Layer Auto nach Neigung/Hoehe)`.

**Handtest (S7even):** auf `L_AshTerrain` Feldweg (`Dirt`) und Acker (`PlowedSoil`) selbst malen; Regen/Schnee per `ke * SetWeatherIndex` prüfen.

---

## Phase 2 – Wasser

### Task 3: Spike Wasserkörper (Entscheidung A oder B)

**Files:** Create `Tools/archiv-altes-ash/setup_water.py`; Modify Karte `L_AshTerrain`.

**Interfaces:** Produces: `WaterZone` und ein `WaterBodyRiver` entlang der Rinne, Splinepunkte mit Breite 10 m, Tiefe 2,5 m; Entscheidung A = Water-Plugin-Körper trägt auch das Schwimm-Volume, B = Water-Plugin nur Optik, separates `PhysicsVolume`.

- [ ] **Schritt 1:** WaterZone-Actor auf `L_AshTerrain`, Bounds über das Testgebiet.
- [ ] **Schritt 2:** `WaterBodyRiver` mit Spline entlang der Rinne, `WaterMaterial` = `/Water/Materials/WaterSurface/Water_Material_River_Inst`. Option „affect landscape“ **aus** (Rinne ist schon geformt).
- [ ] **Schritt 3:** Test per PIE (2 Spieler wie bisher): Spieler läuft in den Fluss. Erwartung A: Movement-Mode wechselt auf `Swimming`, `IsSwimming` an. Prüfung über `Tools/archiv-altes-ash/check_water.py` Teil „Schwimmen“ (liest `BP_Character_Player.IsSwimming` nach 3 s im Wasser).
- [ ] **Schritt 4:** Falls Schritt 3 fehlschlägt (ESRPG-Kollisionskanal `Water` vs. WaterBody-Kollision): Variante B bauen: `PhysicsVolume` mit `bWaterVolume=true`, Form folgt der Rinne (mehrere Boxen entlang der Spline), Oberkante auf Wasserspiegel; Schwimm-Splash über `BP_WaterPlane`-Kanal `WaterTrace` kompatibel halten.
- [ ] **Schritt 6:** Entscheidung und Ursache in `docs/analysis/2026-10-03-wasser-spike.md` festhalten, Commit `Wasser-Spike: Variante <A|B>`.

### Task 4: Funktionen Schwimmen, Tauchen, Sauerstoff, Unterwasser

**Files:** Modify `Tools/archiv-altes-ash/setup_water.py`; Create `Tools/archiv-altes-ash/check_water.py`.

- [ ] **Schritt 1 (Test zuerst):** `check_water.py` Teile: (a) Schwimmen beginnt ab Brusttiefe: Spieler an Uferkante = Walking, 1,3 m Wassertiefe = Swimming; (b) Tauchen (`Dive` aus-lösen) senkt Sauerstoff, `Oxygen` fällt unter `MaxOxygen`; (c) nach Sauerstoff 0 Schaden/`Death_Swimming` nach definierter Zeit; (d) Auftauchen regeneriert; (e) Ausweichrolle im Wasser gesperrt (besteht aus Commit `27049d6b`, nur Regression). Lauf, Erwartung FAIL bis Wasser steht.
- [ ] **Schritt 2:** Unterwasser-Postprocess: `PI_LocalFog_UnderWater` über Volume am Wasserkörper, wenn Kamera unter Oberfläche (Muster Demo_Singleplayer); Ambiente `SC_Underwater_Loop`.
- [ ] **Schritt 3:** Prüfen, ob Schwimmen Ausdauer kostet (bisher unbekannt). Wenn nein: bewusst lassen und in der Doku vermerken; wenn ja: Wert notieren.
- [ ] **Schritt 4:** Prüfen, ob die Temperatur im Wasser sinkt (`AC_AshTemperature`). Wenn nicht, als offener Punkt in `docs/analysis/2026-10-01-offene-punkte.md` eintragen (nicht in diesem Plan lösen).
- [ ] **Schritt 5:** `Tools/run_check.sh check_water.py WATER1` bis PASSED, Commit `Wasser: Schwimmen, Tauchen, Sauerstoff, Unterwasser-Effekt`.

### Task 5: Trinken am Fluss und Flasche füllen

**Files:** Create `Ash/World/Water/BP_AshDrinkZone`, `Tools/add_water_interaction.mjs`; Modify `Tools/archiv-altes-ash/check_water.py`.

**Interfaces:** Produces: Actor `BP_AshDrinkZone` (Box-Kollision `Visibility=Block`, `BPI_InteractionObject`): `TryInteract` → Server → `ChangeThirst_BPI(+25)` und Trinken-Animation `A_Jess_Drink_MH` + `SC_Drink_001`; zweite Aktion „Flasche füllen“ wandelt ein leeres Gefäß im Inventar in `Usable_WaterJar` um (vor Bau prüfen: Item-IDs in `DT_Items`/`DT_CraftingLists`, Rezept `Well_WaterJar` als Muster).

- [ ] **Schritt 1 (Test zuerst):** `check_water.py` Teil „Trinken“: Durst auf 20 setzen (`ke * ForceThirst`-Äquivalent, vorher prüfen welcher Konsolenhelfer existiert, sonst im Check per RPC), Interaktion auslösen, Erwartung Durst +25 auf **Server und Client**; Teil „Flasche“: leeres Gefäß → `Usable_WaterJar`. FAIL bis gebaut.
- [ ] **Schritt 2:** `add_water_interaction.mjs` baut `BP_AshDrinkZone` per Blueprint-DSL (englische Editor-Oberfläche nötig). Ereignis läuft über `ServerDrink`, Serverseite ändert Durst.
- [ ] **Schritt 3:** Drink-Zonen entlang des Ufers der Testkarte platzieren (Tool `Tools/archiv-altes-ash/setup_water.py`), eine an der Brücke, eine am Steg.
- [ ] **Schritt 4:** Hinweis-Text „Trinken (E)“ im ESRPG-Interaktionssystem (Muster `BP_Well`).
- [ ] **Schritt 5:** Lauf bis PASSED, Commit `Trinken am Gewaesser und Flasche fuellen`.

### Task 6: Angeln und Fischplätze (optional)

- [ ] **Schritt 1:** Zwei `BP_FishingPlace_Sphere` im Wasser platzieren (Loot `Fishing_*` in `DT_LootLists`). Nur bauen, wenn S7even es heute Abend will; sonst aus dem Plan streichen.

---

## Phase 3 – Brücke, Steg und Props

### Task 7: Brücke, Steg, Trittsteine

**Files:** Create `Ash/World/Props/Bridges/BP_AshBridge_Wood`, `BP_AshFootbridge`, `Tools/setup_bridges.py`, `Tools/check_bridges.py`.

- [ ] **Schritt 1 (Test zuerst):** `check_bridges.py`: pro Brücke (a) Kollision begehbar: Linetrace von oben trifft das Deck, (b) ein NavMesh-Punkt liegt auf dem Deck und ein Pfad zwischen beiden Ufern existiert (Navigation für die Banditen), (c) Wasser unter der Brücke (Brücke überspannt Flussbreite plus 1 m je Seite). FAIL bis gebaut.
- [ ] **Schritt 2:** Holzbrücke am Dorf: `SM_Wood_Structure_Bridge_1` (Nanite) in `BP_AshBridge_Wood`, komplexe Kollision als einfache Kollision verwenden, Geländer-Kollision prüfen; Pfosten aus MGE `WoodenPost`.
- [ ] **Schritt 3:** Steg: `FantasyBundle\Meshes\SM_WoodenPier01` über `Tools/archiv-altes-ash/lager_migrate.py` ins Projekt holen (vorher Lizenz in `docs/reference/lager-lizenzen.md` nachlesen und Ordner bestätigen lassen); Fallback ohne Migration: MGE-`OldWoodenBoards` als Planken auf Pfosten.
- [ ] **Schritt 4:** Trittsteine: 6–8 Flusssteine (`SM_Medium_Rock_*` aus ModularLostRuinKit, Nanite) im flachen Teil, Oberkante 15 cm über Wasser, Abstand 70 cm; Kollision begehbar prüfen.
- [ ] **Schritt 5:** Navigation: Nav-Modifier und Neuberechnung des Navmesh (Navmesh existiert nur auf `L_AshTests`; auf der Terrain-Karte `NavMeshBoundsVolume` anlegen).
- [ ] **Schritt 6:** Lauf bis PASSED, Commit `Bruecke, Steg und Trittsteine am Fluss`.

### Task 8: Ufer-Pflanzen, Felder und Kulturland-Props

**Files:** Create `Tools/place_riverside.py`; Foliage-Types nach Bestand-Regel.

- [ ] **Schritt 1:** Ufer: Schilf/Rohrkolben aus den in Task 0 geladenen Paketen migrieren (Foliage-Type pro Mesh, Nanite ja). Ohne Download: `SM_Fol_Grass_Hay_Set1-3` und `WheatGrassB` als Notlösung (kein echtes Schilf).
- [ ] **Schritt 2:** Felder: PCG-Volumes `PFS_WheatField` (MGE) auf Ackerflächen, `PFS_GrassField` auf Wiesen.
- [ ] **Schritt 3:** Props nur aus dem Bestand: Zaun mit `BP_FenceTool`, Fässer, Eimer, Schubkarre, Karren (`SM_Medieval_Cart_02/03` aus dem Lager nach Lizenzcheck), Vogelscheuche, Brunnen am Dorf (vorhanden). Heuballen: nur wenn S7even die Notlösung akzeptiert.
- [ ] **Schritt 4:** Ernte-Ressourcen am Fluss (bisher nur BP): Ton `BP_Collectable_Clay`, Sand `BP_Collectable_Sand` an Uferbänken, Schilf als sammelbare Pflanze optional als neuer `FT_AshCollectable_Reed` nach der 3-Asset-Regel (nur auf Wunsch, mit Rückfrage).
- [ ] **Schritt 5:** Commit `Ufer, Felder und Kulturland-Props auf Terrain-Testkarte`.

---

## Phase 4 – Tal und Abschluss (mit S7even)

### Task 9: Übernahme ins Tal (erst nach OK)

- [ ] **Schritt 1:** S7even gibt `L_AshValley` frei (Handarbeit ruht, keine paralleles Bearbeiten).
- [ ] **Schritt 2:** Backup der Tal-Landscape-Proxys (`__ExternalActors__\Ash\World\Maps\L_AshValley`, 155 Proxys) und `MI_Landscape_Master`-Zuweisung notieren.
- [ ] **Schritt 3:** `MI_AshLandscape_Valley` auf die 9 Proxys mit `MI_Landscape_Master` zuweisen, LayerInfo `Auto` an jedem Proxy ergänzen und `Auto` über das Tal füllen, danach Wege/Acker neu malen.
- [ ] **Schritt 4:** Fluss, Drink-Zonen, Brücke, Steg und Trittsteine vom Test in das Tal übernehmen (Wasserspiegel `WaterLevelZ` messen und im Material setzen).
- [ ] **Schritt 5:** `Tools/archiv-altes-ash/check_valley_basics.py` laufen lassen (Hinweisstufe „Wasser zum Schwimmen“ soll jetzt kein Hinweis mehr sein), Weltpartitions-Speichern prüfen.
- [ ] **Schritt 6:** Commit `Tal: Fluss, Auto-Material, Bruecke`.

### Task 10: Dokumentation und Handtest

- [ ] **Schritt 1:** `docs/tests/week-07-wasser-checkliste.md` schreiben: Schwimmen, Tauchen/Luft, Trinken, Flasche füllen, Brücke begehen, Banditen über Brücke, Regen/Schnee am Ufer, Speichern/Laden mit Flasche.
- [ ] **Schritt 2:** Testseite als Artifact (Muster „Ash Testlauf Nachtrag“) mit Items `w1…`, danach `slice-progress.md` aktualisieren.
- [ ] **Schritt 3:** Offene Punkte nachtragen: „Lumen aus“-Option mit Wasser prüfen (Lumen-Reflexionen auf Wasser), Regenfass, Wassertemperatur, verdorbenes Wasser.

## Nicht Teil dieses Plans

Boote und Fahrsystem (P2), Regenfass, kaltes Wasser/Temperatur, weitere Wasserarten (Salzwasser, Moor, verdorbenes Wasser – Entscheidung 04.10.), Ozean, Wasserräder/Mühlen (Download nötig, nur auf Wunsch).

## Zeitplan-Vorschlag

- **Heute Abend:** Task 0, 1, 2 (Material sichtbar auf Testlandschaft), danach Task 3 (Spike).
- **Danach:** Task 4, 5, 7, 8, 9, 10.

## Self-Review

- Spec-Abdeckung: Wasser trinken/schwimmen (Task 3–5), Material (Task 1–2), Ressourcen (Task 8), Brücke/Assets (Task 7); Angeln optional (Task 6).
- Bekannte Schwäche: Die genauen Item-IDs für „Flasche füllen“ und der Konsolenhelfer für Durst stehen im Plan als „vorher prüfen“, weil sie in den Recherchen nicht belegt sind. Task 5 Schritt 1 und 2 beginnen deshalb mit dieser Prüfung.
- Offen und unverifiziert: ob die WaterBody-Kollision mit den ESRPG-Kanälen `Water`/`WaterTrace` zusammenspielt (deshalb Spike in Task 3 mit Variante B als Rückfall); ob Nanite-Angaben stimmen (Heuristik); ob Python die Landscape erzeugen kann.
