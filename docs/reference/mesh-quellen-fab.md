# Mesh-Quellen aus der eigenen Fab-Bibliothek (Stand 2026-09-29)

Bewertung der **eigenen** Fab-Pakete als Mesh-Quellen für „Ash“ (dunkles Mittelalter-Fantasy-Survival-RPG, UE 5.8, realistisch mit leichter Stilisierung). Rohdaten: `mesh-quellen-fab-rohdaten.csv` (495 Einträge, alle Typen außer Audio/Tools/Tutorials/Animation).

## 1. Methode und Grenzen

- Quelle: `docs/fab-library/fab_library.json` (632 Einträge) und `owned-titles_2026-09-28.csv` (Spalte `CompatibleUE`). Aus `technicalDetails` wurden per Regex Nanite, LODs, Tri-/Vertex-Zahlen, Mesh-Anzahl, Texturgrößen, Kollision und Rigging gezogen.
- **`technicalDetails` ist Verkäufertext, nichts davon ist gemessen.** Viele Verkäufer füllen die Felder unvollständig oder falsch (z. B. „LODs: generated inside UE4“). Vertex- und Triangle-Angaben werden gemischt; Zahlen hier sind nur Größenordnungen.
- Nanite-Angabe „ja“ heißt nur, dass der Verkäufer Nanite erwähnt. Statische Meshes ohne Masked-Material lassen sich in 5.8 fast immer nachträglich auf Nanite stellen; das gleicht fehlende LODs bei Fels/Architektur aus, **nicht** bei Skeletal Meshes und nur eingeschränkt bei Vegetation.
- Bewertungsskalen: **Optik** 1–5 (Seller-Ruf, PBR/Texturauflösung, realistisch vs. Cartoon; Low-Poly/Cartoon = 1–2). **Leistung** 1–5 (Nanite = 5; LODs und ≤ 20 k Tris = 4; keine LODs oder > 100 k Tris ohne Nanite = 2; unbekannt = 3 mit Vermerk). **Passung** 1–5 zum dunklen Mittelalter-Fantasy.
- **UE 5.8**: ✓ = laut Fab-CSV 5.8-kompatibel; „x.y“ = höchste gelistete Version (im Launcher als x.y laden, in 5.8 öffnen); „?“ = keine Versionsangabe im Cache (im Launcher prüfen, meist Fab-Neuformat ohne Engine-Tag).
- **Lizenz**: „P/Pro/UEM“ = Personal + Professional + UE Marketplace License (voll kommerziell). „Personal“ allein = kommerziell bis 100 k $ Jahresumsatz erlaubt, danach Professional nachkaufen (kein Blocker für den Slice, aber Liste für die Release-Checkliste). „Professional“ allein = voll. „CC-BY“ = Namensnennung in den Credits. „UEFN-Ref“ = zusätzlich UEFN-Referenz, sonst wie P/Pro/UEM.
- Nicht bewertet: Animationspakete, Audio, Plugins, Tutorials; Vigilante-Militär (≈ 90 Titel), Sci-Fi, ArchViz/Modern (Dekogon City/Freeway, Twinmotion, Leartes Bank/Conference usw.).

## 2. Empfehlung pro Bedarf

Spalten: Bedarf | Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Nanite/LOD/Tris/Texturen laut Details | Lizenz | Bemerkung

### 2.1 Waffen (Schwert, Schild, Axt, Speer, Bogen, Dolch)

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Free Fantasy Weapon Sample Pack` (AFox1) | 4 | 4 | 5 | ✓ | Nanite ?; keine LODs („nicht nötig“); 500–1 200 Tris; 30 Meshes; 2K/4K; Kollision custom+auto | P/Pro/UEM | Schwert, 2 Dolche, Schild, Sichel, Hammer, Streitkolben, Axt, Großaxt, Wurfmesser, Speer. **Kein Bogen.** Erste Wahl für Slice-Rezepte. |
| `Atris swords` (Petr Luchko) | 4 | 3 | 4 | ? | Nanite ?; keine LODs; 2 200–8 800 Tris; 9 Meshes; 2K; Kollision auto | Personal | Realistische Schwerter, mit Nanite oder Auto-LOD nachrüsten. |
| `Atris axes` (Petr Luchko) | 4 | 4 | 4 | ? | Nanite ja (5.0+); keine LODs; 750–2 600 Tris; 8 Meshes; 4K/2K + Icons; **keine Kollision** | Personal | Äxte als Waffe und Werkzeug; Kollision selbst erzeugen. |

Weitere Optionen: `Dark Knight Longsword | Game Ready Weapon` (DZTFIX, 13,5 k Tris LOD0, 3 LODs, 2K, rigged, ?, Personal) – Boss-/General-Waffe; `Ruinbreaker Hammer` (DZTFIX, 15 k, 3 LODs, ?) – General Phase 2; `Sword` (AGTRI, 1 946 Tris, 5–6 LODs, 2K/4K, ?) – sauber, aber nur ein Mesh; `Free Dark Fantasy Stone Statue, Pedestal, and Sword` (TEMPORAL ANOMALY, Nanite, 4K) – Zeremonialschwert für die Siegel-Szene; `Infinity Blade: Weapons` (Epic, 5.4, 100 Skeletal Meshes, Mobile-Ziel, ohne LOD-Angabe) – große Auswahl, aber 2014er Look, nur als Platzhalter; ESRPG-V5-Waffen (622 Static Meshes im Template) – Platzhalter.
**Bogen:** kein eigenes Mesh-Paket → ESRPG-Bogen oder `Third Person Archery` (5.8, Systempaket mit Bogen) verwenden, später kaufen.

### 2.2 Werkzeuge

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Ultimate Farming` (CropCraft Studios) | 4 | 5 | 4 | ✓ | Nanite ja (alle Meshes); keine LODs (Nanite); 366 Meshes; 4K; Kollision auto/per-poly | P/Pro/UEM | Landwirtschaftswerkzeuge, Zäune, Körbe, Ernte; 4K überall → Textur-Budget beachten. |
| `Basic Pickaxe` (REAL DEDICATED) | 3 | 4 | 4 | ? | keine Nanite-Angabe; 4 LODs (510→102 Tris); 1 Mesh; 1024×2048; Kollision custom | Personal | Ein Mesh, sauber; Vorlage für Spitzhacke. |
| `Workshop Tools And Props Barrels Boxes Bundle vol.1` (Defect-Ant) | 5 | 4 | 2 | ✓ | LOD0–2 custom; Kollision meist custom; 120 × 4K, 29 × 2K | P/Pro/UEM | Fotogrammetrie; nur Holzkisten, Paletten, Holzfässer brauchbar, Rest modern (Reifen, Kanister). |

Weitere Optionen: `Atris axes` (Axt als Werkzeug); Dolch aus `Free Fantasy Weapon Sample Pack` als Messer; ESRPG-Werkzeuge (Steinaxt, Steinspitzhacke) als Platzhalter. **Lücke:** Steinzeit-/Primitivwerkzeuge (Steinaxt, Steinspitzhacke, Mörser) als hochwertige Meshes.

### 2.3 Rüstung/Kleidung (MetaHuman-tauglich?)

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `ROG Modular Medieval Accessories and Robes` (Atlant Games) | 4 | 4 | 5 | ✓ | 4 LODs auf allen 1 073 SK/438 SM; Roben 2,6–5,7 k, Umhänge 1,1–9 k Verts; 2K/4K; Cloth-Sim; Epic-Skelett | P/Pro/UEM | 106 Teile (16 Roben, 26 Umhänge, 34 Schultern, Handschuhe, Armschienen). Auf Epic-Skelett, **nicht MetaHuman**: Skin-Transfer/Retarget nötig. Dorf-NPCs, Heiler, Händler. |
| `Fantasy Characters (Pack)` (Bugrimov Maksim) | 3 | 3 | 4 | ✓ | keine LOD-Angabe; Barbarian 86 k Verts, Knight 5,6 k, Viking 11 k, Warrior 6,2 k; 2K–4K; 92 Anims | P/Pro/UEM | Banditen (Barbarian, Viking Ulf, Warrior, RPG Knight, Dwarf) + Troll/Orc/Golem/Werewolf. Qualität gemischt; Barbarian ohne LODs zu schwer. |
| `Paladin RPG Set` (Polyphoria) | ? | ? | 4 | ? | keine Details; Format **metahuman** + unreal-engine | Professional | Einziges Paket im MetaHuman-Format → im Launcher öffnen und prüfen. |

Weitere Optionen: `Dark Knight - Male and Female` (AhmedSagov, 34,5 k Tris, 104 Anims, 4K, keine LODs, ?, Professional) – Banditenführer/General; `Warrior` (Evin Store, 47 k Verts, 43 Anims, ?, Professional); `Elf Blacksmith` (Art.Hiraeth, 26 k, 4K, ?) – Schmied-NPC (Elfenohren); `Quantum Modular Character Free Sample` (Tall-MetaHuman-Skelett, modular, 150 k Tris gesamt, 4K, ?) – nur als Rig-Referenz, Stil modern. **Nicht passend:** `Adventure Character/Female/Characters (Pack)`, `Pirate`, `Survival Character`, `Survival Hero`, `Scanned 3D People Pack`, `Wasteland Warrior`, `Stylized Cloth Casual_01` (modern/postapokalyptisch).
**Lücke bestätigt:** keine MetaHuman-Kleidung/Grooms außer `MHC: Nomad Wave Undercut`.

### 2.4 Bauteile Holz/Stein (modular)

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Medieval Houses Modular Vol 2` (GameAssetFactory) | 4 | 4 | 5 | ✓ | bis 5 LODs; Modulteile 8–14 k Tris (Ø 633), Fertighäuser 35–367 k; 230 + 73 Natur-Meshes; 4K/2K/1K-Atlas; Kollision ja | P/Pro/UEM | 209 Module + 16 Fertighäuser + Landscape-Automaterial. Fertighäuser nur mit Nanite. Fachwerk/Stein/Holz. |
| `Modular Medieval Town with Interior` (Wily Pumpkin) | 3 | 4 | 4 | ✓ | 4 LODs; 12–3 056 Tris; 151 Meshes; Gebäude 2K–4K, Props 1K–4K; Kollision auto | P/Pro/UEM | Sehr leicht, mit Innenräumen; Stil leicht stilisiert (im Editor gegen MGE prüfen). |
| `Sunset - Modular Medieval Brick Buildings` (XS Gamestudios) | 4 | 4 | 5 | 5.2 | 3–4 LODs; 50–15 k Tris; 170+ Meshes; 2K/4K; POM/PDO | UEM | Burgmauern, Kirche, Keep, Haus (Raster 100); 40 Innen-Meshes; Türen-BP. Von 5.2 migrieren. |

Weitere Optionen: `Procedural Spline Walls System` (Karl Muller, ✓, 262–591 Verts, 16 Looks, keine LODs) – Mauern/Palisaden per Spline; `Slavic Village` (GeorgeShachnev, ✓, 244 Meshes, 2–20 k, LODs, 4K, Vertex-Paint, Schnee) – Holzhäuser/Zäune; `Countryside: Windmills & Barns` (GeorgeShachnev, ✓, 189 Meshes, ≤ 13 k, LODs, Spline-Zäune) – Scheunen; `Medieval Castle` (Dexsoft, ?, 301 Meshes, LODs 1–4, 4K) – Mauern/Tore/Türme; `Modular Rural Cabins` (Maarten Hof, ?, Professional, 156 Meshes, **nur LOD0**, 2K) – Blockhütten; `Viking Village` (Dmitriy2604, ?, 63 Meshes, 2K, keine LOD-Angabe).
**Achtung:** `Modular Building Set` (PurePolygons, 5.4) ist ein **modernes Ladenfront-Set**, nicht Mittelalter – die Spec §4.7 nennt es fälschlich für P1. Die ESRPG-Holzbauteile bleiben Basis für das Bausystem (Snap-Logik), Optik mit Megascans-Materialien.

### 2.5 Möbel/Requisiten (Kiste, Bett, Werkbank, Fässer, Laternen, Karren)

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Fantasy Interior Environment` (Leartes Studios) | 4 | 4 | 5 | ✓ | bis 4 LODs; 182 Meshes; 1K/2K; Kollision in UE | P/Pro/UEM | Taverne, Bibliothek, Alchemie, Möbel, Kerzen; niedrige Texturen = günstig. |
| `Medieval Dungeon` (Infuse Studio) | 4 | 3 | 5 | 5.4 | keine LODs; 200–10 k Verts; 152 Meshes (59 Props, 36 Skelett-Deko); 2K/4K; Kollision auto+custom | UEM | Fässer, Kisten, Kerzen, Ketten, Käfige; Türen-BP, Wind-Flaggen. Von 5.4 migrieren, Nanite für Architektur. |
| `Food Pack 01` (Patchs) | 4 | 4 | 4 | 5.3 | LOD1+2; 50–1 200 Tris; 111 Meshes; 2K; Kollision auto | UEM | Brot, Fleisch, Gemüse, Krüge für Taverne/Loot. |

Weitere Optionen: `Dungeon Lamps` (MaxStudios, 5.4, 195 Modul-Laternen/Fackeln, 50–5 k Verts, keine LODs, **18 × 8K-Atlas** – Texturen auf 4K begrenzen); `Dungeon Environment / 135+ Assets` (PackDev, ?, Personal, keine LODs, Ø 5,6 k Tris, 1K–4K) – Tavernen-Props, Folter, Fackeln; `Medieval Campfire` (Zombified, ?, 5,4 k Verts, 2K, keine LODs) – Lagerfeuer; `Sewer Dungeon` (NM Studio, ?, Personal, 183 Meshes, 90 BPs, Auto-LODs, 2K/4K); `Old West VOL.1 - Interior Furniture` / `VOL.3 Travel Supplies` / `VOL.4 Goods` / `VOL.5 Town Props` (Dekogon, ✓, LODs, UEFN-Ref+P/Pro/UEM) – Holzmöbel, Säcke, Fässer, Karren, aber 19. Jh.; `Mediterranean Rustic Interior` (Jaime Perez, ✓, 47 Meshes, **98 × 4K**, keine LODs) – rustikale Möbel; `Ultimate Farming` (Körbe, Karren?, Zäune); ESRPG (Kiste, Bett, Werkbank) als Basis.
**Karren/Laterne:** Karren in `Slavic Village`, `Medieval Castle`, `Old West VOL.3` prüfen; Laternen aus `Dungeon Lamps`/`Fantasy Interior`.

### 2.6 Ressourcen (Bäume Fichte/Eiche, Felsen/Erz, Kräuter, Beeren, Pilze)

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `temperate Vegetation: Spruce Forest` (Project Nature) | 5 | 4 | 5 | 5.4 | 4 LODs + Impostor; Bäume LOD0 14–25 k Ø (bis 33 k), kleine 420; 14 Meshes; 4K; Kollision ja; Wind- und Interaktionssystem | P/Pro/UEM | **Fichte** für Holz-Ressource; identisch mit `PN_interactiveSpruceForest` in MGE. Von 5.4 migrieren (rein Content, unkritisch). |
| `MAE Oak Forest` (Maelstrom Library) | 5 | 4 | 5 | 5.7 | LODs + Impostor; 96–34 k Tris; 50 Meshes; **217 × 4K**; Kollision custom | P/Pro/UEM | **Eiche** (Spec). Texturbudget hoch, aber Referenzqualität. |
| `Temperate Vegetation: Wild Berries` (Project Nature) | 5 | 4 | 5 | 5.4 | 4 LODs; LOD0 200–8 k (Ø 1 850); 24 Meshes; 4K + 8K-Set; Kollision ja | P/Pro/UEM | 3 Beerenarten × 8 Pflanzen → Beeren-Sammelstellen. |

Weitere Optionen: **Felsen** – `Modular Lost Ruins Kit` (KK Design, ✓, großes Felsset, LODs), `Nordic Coast Collections` (Quixel, 5.3, UEM, 87 Scans, keine LODs → Nanite, 4K/8K), `Fantasy Cave Environment Set` (Rutkovskyi, 5.7, 26 Felsmodule, LODs, 4K), `Procedural Biomes` (9 Felsen), `Quarry Collections`/`Iceland Collections` (Quixel, 5.3, keine Details); **Kräuter** – `temperate Vegetation: Meadow Flowers` (96 Typen, 4 LODs), `temperate Vegetation: Ground Foliage` (72), `Temperate Vegetation: Fern Collection` (37, 4K/8K); **Eiche/Laub alternativ** – `Megaplants: English Oak` (Quixel, ?, Personal, Nanite, Skeletal-Wind, 4K, keine LODs, braucht PVE-Workflow), `European Beech`/`European Hornbeam`/`Common Hazel` (Quixel, 5.6, 7–14 LODs + Impostor, **LOD0 1,4–2,4 M Verts, 8K** → nur mit Nanite); **Nadelbaum alternativ** – `Black Spruce Tree Pack (Nanite Voxelized …)` (DarkViz, ?, Personal, Nanite-Foliage, braucht PVE-Plugin); `Megaplants: Dead Pine` (tote Kiefern für die verdorbene Zone).
**Lücken:** Erz (kein Erz-/Adern-Mesh → Fels aus Lost Ruins/Nordic Coast + eigenes Erz-Material; `Gathering Resources - Advanced System` 5.7 auf mitgelieferte Erzknoten prüfen); **Pilze** (kein Paket nennt Pilze → Megascans-Bridge in 5.8 oder kaufen).

### 2.7 Vegetation/Landschaft (Wald, Gras, Boden)

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `temperate Vegetation: optimized Grass Library` (Project Nature) | 5 | 4 | 5 | 5.4 | 4 LODs; LOD0 60–3 000; 110 Meshes; 7 × 4K Boden, 8K Gras-Atlas; 3 Landscape-Materialien | P/Pro/UEM | Spielgras mit Wind/Interaktion; zusammen mit `Foliage Collection` (277 Foliage-Typen) und `Ground Foliage`. |
| `Procedural Biomes` (MYTHRA TECH) | 4 | 3 | 4 | ✓ | LODs ja; 288–138 k Verts; 84 Meshes; 4K/2K; PFS, Auto-Material, RVT, Wind | P/Pro/UEM | Biom „Northern“ passt (Eiche, Pappel, Kiefer, Nadel); 138 k-Meshes prüfen. Komplettes Landscape-Setup als Vorlage. |
| `Megascans - Forest Path` (Quixel) | 5 | 4 | 5 | 5.3 | LODs; 168–12,6 k; 31 Meshes; 4K/8K | UEM | Waldboden-Assemblies, Wurzeln, Laub; mit `Megascans: Forest Floors Vol. 1/2` (Materialien 2K–8K) und `Megascans - Forest Undergrowth`. |

Weitere Optionen: `Forest Landscape Materials Vol.I/Vol. II`, `Grass Landscape Material Vol. I`, `Tree Bark Collection` (Project Nature, 5.4, 4K); `Dynamic Ivy Creation Pack` (PN, 5.4, 4 LODs) – Efeu auf Ruinen; `Temperate Vegetation: conifer Bushes & Saplings I`; `Elite Landscapes: Bundle Pack` (✓, 23 Heightmaps 8K) – Talform; `Landscape Backgrounds` (5.7, Horizontberge 60 k/15 k Tris, 4K); `Landscape Material | MW Landscape Auto Material` (MAWI, ?, 4K); `Open World Demo Collection` (Epic, 5.2, Kite-Demo, 2K–8K, sehr schwer); `Free Shrubs Pack (Ultra Realistic Wind)` (?, Nanite 20 k–2,8 M Tris, keine Kollision); `Stone Pine Forest`/`Mediterranean Coast` (✓, mediterran → nur Küstenkulisse). **Nicht:** `Landscape Pro 2.0` (4.18–4.24), `Winter Forest` (4.27), Harrington-Lab-Sümpfe (Florida), `Rural Australia`, `Low Poly Nature`, `Stylized Spruce Forest`.

### 2.8 Dorf/Gebäude (Häuser, Taverne, Schmiede, Mauern, Tore, Türme, Palisade)

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Medieval Village Megascans Sample` (Quixel) = MGE | 5 | 5 | 5 | 5.3 | Nanite auf allem gültigen; Lumen, VSM, World Partition, Niagara | P/Pro/UEM | Basis laut Spec (Dorf, Fichtenwald, TimeOfDay, Musikmanager). Migration 5.3 → 5.8 bereits eingeplant. |
| `Medieval Village` (Marco Maria Rossi) | 5 | 5 | 5 | ? | Nanite + Nanite-Displacement; Lumen; 496 Meshes; 174 Texturen; 41 Master-Mats | Professional | Zweites Dorf-Set (Lager, verlassene Siedlung) in MGE-Qualität; Engine-Version im Launcher prüfen. |
| `UCreate - Gothic Cathedral Asset Pack` (MichalSornat) | 5 | 4 | 5 | ✓ | LODs 1–5; 56–61 k Verts; 158 Meshes; 4K/2K (im Projekt herunterskaliert); Fotoscan-Boden; RVT, Moos-Layer | P/Pro/UEM | Kathedrale/Kirche/Ordensruine; Moos↔Schnee umschaltbar. |

Weitere Optionen: `Modular Medieval Town with Interior` und `Medieval Houses Modular Vol 2` (§2.4) – Taverne/Häuser mit Innenraum; `Ithris Cemetery` (Rasmus Bagner, ✓, 100 Module + 60 Props, 2–4 LODs, 512–4K) – Friedhof, Kapellen (nur außen), verlassene Siedlung; `ElderBoom Hollow Massive Medieval Village Environment` (karaman, ?, Personal, Nanite 5.2+, LODs 1–4, 24–570 k Verts, **Texturen bis 8K**) – Fertigdorf, schwer; `Modular Gothic/Fantasy Environment` (Stormcrow, 5.6, 63 Meshes, Trim-Sheets, Auto-LODs) – Gotik/Fantasy-Mauern; `Modular Gothic Temple (medieval/winter/snow)` (5.6, 133 Meshes, LODs 1–3) – Tempel/Kirche; `Watermills / Nature Environment` (Leartes, ✓, 80 Meshes, 4 LODs, 1K/2K) – Mühle am Fluss; `Countryside: Windmills & Barns` (✓); `Slavic Village` (✓); `Medieval Castle` (Dexsoft, ?, LODs 1–4) – Tore/Türme; `Modular Old Town` (CropCraft, ✓, Nanite, 187 Meshes, 4K) – eher Neuzeit-Altstadt, Passung 3; `Sharur's Normandy Village + PCG Plants` (?, Professional, Nanite, 127 × 4K, nur Lumen) – Fachwerk, Passung 3; `Laketown` (?, Professional, 45 Meshes, Auto-LOD 2–3, 4K) – Pfahlbauten; `Flying Fantasy Town` (?, 358 Meshes, LODs, 4K); `Dwarven City Modular Environment` (?, Professional, 130 Meshes, LODs) – später (Zwergenstadt).
**Schmiede:** kein eigenes Set – Schmiede aus `Medieval Houses Vol 2`/`Modular Medieval Town` + Amboss/Esse aus `Fantasy Interior Environment`, `Dungeon Environment` prüfen. **Palisade:** `Procedural Spline Walls System` mit eigenem Pfahl-Mesh oder ESRPG-Zaun.

### 2.9 Ruinen/Tempel/Dungeon/Höhle

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Modular Lost Ruins Kit` (KK Design) | 4 | 4 | 5 | ✓ | LODs ja; Kollision eingebaut; 169+ Modelle; 3-Layer-Landscape-Material (Parallax/Triplanar); Felsen, Foliage, Schatz-Meshes; **keine Tri-Angaben** | P/Pro/UEM | Ruine mit Innenraum (Spec). Beim Import „Don't Import“ wählen (Quelldateien). Nanite für Felsen/Mauern setzen. |
| `[SCANS] Ruined Crypt` (Scans Factory) | 5 | 4 | 5 | ? | LODs ja (meist auto); 32–6 462 Tris; 125+ Meshes; meist 4K; Kollision auto | Professional | Fotoscan-Krypta = Siegelraum/Skelett-Wachen-Bereich. Engine-Version prüfen (Screens 5.0/5.4). |
| `Fantasy Bundle Environment Kit 3 in 1` (Denys Rutkovskyi) | 4 | 4 | 5 | 5.7 | LODs ab 200 Polys; 10–15 k; 291 Meshes; 4K/2K; Kollision custom+auto | P/Pro/UEM | Enthält Architecture Kit + `Fantasy Cave Environment Set` + Castle Kit → Höhle, Ruine, Burg in einem. |

Weitere Optionen: `Medieval Dungeon` (Infuse, 5.4, §2.5; 32 Dungeon- + 25 Krypta-Architekturteile, Raster 50, keine LODs); `Dragon Cave` (Rutkovskyi, ?, Professional, 115 Meshes, 10–50 k, LODs, 4K) – Kreaturenlager-Höhle; `Soul: Cave` (Epic, ✓, 173 Meshes, keine LODs, ≤ 2K, Mobile-Look) – Platzhalter; `Maridalen Ruins` (William Faucher, ?, Personal, 9 Nanite-Scan-Meshes, **keine Kollision**) – nordische Steinruine, klein aber hochwertig; `[VP] Temples of Cambodia` (Scans Factory, ✓, 190+ Meshes, 400–10 k, LODs, 2K–4K) – überwachsene Tempel, Stil Khmer (Passung 3); `Dungeon Environment / 135+ Assets` und `Sewer Dungeon` (§2.5); `Cave Ruins / 47 Assets` (PackDev, 5.7, keine LODs); `Goddess Temple Megascans Sample` (5.3, 266 Meshes, Auto-LODs, **keine Kollision**, 2–5 M Verts gezeichnet) – antik, schwer; `Modular Temple Plaza 4k PBR` (5.7, römisch); `Midgardr FREE` (?, 18 Meshes ≈ 1 M Verts, keine LODs); `Free Sample Dark Fantasy Gothic Environment Kitbash` (1 Mesh, 1,2 M Polys, 4K → nur Nanite).

### 2.10 Siegel-/Altar-/Ritual-Props (Steinkreise, Runensteine, Statuen)

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Free Dark Fantasy Stone Statue, Pedestal, and Sword` (TEMPORAL ANOMALY) | 4 | 4 | 5 | ? | „optimiert für Nanite“; keine LODs; 3–26 k Verts; 3 Meshes; 4K; Kollision auto | Personal | Statue + Sockel + Schwert = fertiges Siegel-Podest. |
| `Ithris Cemetery` (Rasmus Bagner) | 4 | 4 | 5 | ✓ | 2–4 LODs; 512–4K; Kollision custom/auto | P/Pro/UEM | Grabsteine, Statuen, Kapellen, Ground-Scatter. |
| `Maridalen Ruins` (William Faucher) | 5 | 5 | 5 | ? | Nanite; 9 Meshes; keine Kollision | Personal | Gescannte Mauerreste als Steinkreis-Ersatz (Kollision selbst setzen). |

Weitere Optionen: Sarkophag in `Fantasy Cave Environment Set`; Krypta-Set und Skelett-Deko in `Medieval Dungeon`; Statuen in `UCreate - Gothic Cathedral`, `Dwarven City`; Schatz-/Altarmeshes in `Modular Lost Ruins Kit`; Felsen aus `Nordic Coast Collections` (Nanite) für Steinkreise.
**Lücke:** keine Runensteine/Steinkreise als eigenes Paket → Fels + Runen-Decal/Emissive-Material (Mana-Sicht) selbst bauen.

### 2.11 Kreaturen/Monster

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Quadruped Fantasy Creatures` (PROTOFACTOR INC) | 4 | 3 | 5 | 5.5 | keine LOD-Angabe; 9,5–28,8 k Verts; 4 Kreaturen; 19–38 Anims je; 2K/4K; eigenes Skelett | P/Pro/UEM | Jagdtiere der Kreaturen (Spec). Von 5.5 migrieren; LODs im Editor erzeugen. |
| `"Werewolf" - Mythical Creature` (Andrew Ermakov) | 4 | 4 | 5 | ? | 5,9–15,9 k Verts; Epic-Skelett + Kiefer/Schwanz-Bones; 6 Anims; 4K | Personal | Werwolf für Nacht-/Wald-Begegnung; Epic-Skelett → ESRPG-Anims retargetbar. |
| `Pack of tree ents` (SAN 3D Art) | 3 | 3 | 4 | ? | 5 Ents; 47 Anims; Epic-UE5-Skelett; 2K–4K; keine LOD-/Vertex-Angabe | Personal | Waldwesen für die verdorbene Zone; Qualität im Launcher prüfen. |

Weitere Optionen: `Fantasy Characters (Pack)` (✓; Troll 16,5 k/11 Anims, Golem 8,7 k, Orc Hammer 2,2 k/12 Anims, Werewolf 9,2 k); `Swamp goblin` (Alexandr33D, ?, 23,6 k, Epic-Skelett, 7 Demo-Anims, 4K); `Vampire` (Khornes, ?, 37,8 k, **kein Epic-Skelett**, 29 Anims, 4K); `ROG Creatures: Stickman` (Atlant, ?, 9,2 k mit 4 LODs, 15 Anims, 8 × 4K) – Horror-Wesen; `Dragon for Boss Monster : PBR` (Dungeon Mason, ?, 4 Drachen, 16–18 Anims, 2K, eher stilisiert); `Ancient Golem` (5.4, keine Details); Paragon-Helden `Paragon: Sevarog` (Sensenmann, ?, Personal), `Paragon: Morigesh` (Hexe, ✓), `Paragon: Grux` (?, Personal), `Paragon: Rampage`/`Narbash`/`Countess`/`Kallari`/`Revenant`/`Boris` – hochwertig, aber MOBA-Stilisierung und viele Materialien (Passung 3). **Nicht:** `Kraken` (8K-Body), `TEUTHISAN` (809 k Verts, kein Epic-Skelett), `Sci-Fi Dog`, `Robot 3`.

### 2.12 Tiere

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `ANIMAL VARIETY PACK` (PROTOFACTOR INC) | 3 | 4 | 5 | 5.5 | 1,2–5,7 k Verts; 6 Tiere (Krähe, Hirsch, Fuchs, Schwein, Wolf …); 17–26 Anims; 2K/4K; eigenes Skelett | P/Pro/UEM | Wolf, Hirsch, Schwein (Spec). Kein Wildschwein-Modell, Schwein umtexturieren. |
| `Horse Starter Kit` (Living Systems) | 4 | 3 | 5 | ✓ | Pferd rigged + Sattel; 69 Anims (Manny/Quinn-kompatibel); Groom-Mähne (teuer) oder Plane-Variante; 4K | P/Pro/UEM | Reittier P1; Plane-Mähne für Leistung. |
| `German Shepherd 3D Dog Model` (RetroStyle Games) | 3 | 4 | 3 | ? | 2,9 k Verts; 7 Anims; eigenes Rig; 2K; keine LODs | Personal | Dorfhund; Rasse modern, als Hofhund akzeptabel. |

Weitere Optionen: `Low Poly Cow 3D Model` (RetroStyle, ?, 2,5 k, 5 Anims, 2K) – Kuh für den Hof, texturiert trotz „Low Poly“; ESRPG-Hühner; `AFRICAN ANIMALS PACK` (5.5) – nicht passend; `Animals FREE - Low Poly 3D Models Pack` (ithappy) – Einfarb-Low-Poly, nicht verwenden. **Lücken:** Wildschwein, Bär, Hase, Fische (`Advanced Flock System` ist Plugin, Fischmeshes prüfen).

### 2.13 Untote/Skelette

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Skeleton Knight Modular` (buxoided) | 4 | 3 | 5 | 5.7 | 7 Sets 12–33,5 k Verts; Epic-Skelett UE4 (IK-Bones); **keine Anims**; 4K; 47 Mat-Instanzen; keine LOD-Angabe | P/Pro/UEM | Skelett-Wache (klein) und General (groß, Rüstung modular → Phase 2 „Rüstung bricht“). ESRPG-Undead-Anims retargeten. |
| `Dark Knight - Male and Female` (AhmedSagov) | 4 | 3 | 5 | ? | 34,5 k Tris; 104 Anims; Epic-Skelett; 4K; keine LODs | Professional | Alternative für General/Banditenführer mit eigenen Anims. |
| `Medieval Dungeon` (Infuse Studio) | 4 | 3 | 5 | 5.4 | 36 Skelett-Meshes (statisch) | UEM | Knochen-Deko in Krypta/Nestern. |

Weitere Optionen: ESRPG V5 (Undead-Patch der Vorlage, 95 Skeletal Meshes) als animierte Platzhalter; `Paragon: Revenant` (✓, untoter Revolverheld, Passung 2); `Vampire` (§2.11). **Nicht:** `Zombie Female: Nurse` (modern).

### 2.14 NPC-Charaktere (Banditen)

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Fantasy Characters (Pack)` (Bugrimov Maksim) | 3 | 3 | 4 | ✓ | s. §2.3 | P/Pro/UEM | Barbarian, Viking Ulf, Warrior, RPG Knight, Dwarf = Banditen Nah/Bogen/Führer. Rüstungen als Skeletal-Teile für MetaHuman-Banditen ablösbar. |
| MetaHuman Creator 5.8 + `ROG Modular Medieval Accessories and Robes` | 5 | 3 | 5 | ✓ | MetaHuman-LODs 0–7; Roben 4 LODs, Cloth-Sim | – / P/Pro/UEM | Spieler, Auftraggeber, Händler, Wirt, Heiler. Roben-Transfer auf MetaHuman-Body nötig (Skin-Weights übertragen). |
| `Dark Knight - Male and Female` (AhmedSagov) | 4 | 3 | 5 | ? | s. §2.13 | Professional | Banditenführer. |

Weitere Optionen: `Warrior` (Evin Store, ?, Professional, 47 k, 43 Anims); `Elf Blacksmith` (Schmied); `Metahuman Male Base`, `MetaGoblin – Editable MetaHuman Character` (Format metahuman, ?); `Primitive Characters (Pack)` (✓, Steinzeit-Familie, **8K-Texturen, 24–140 k Verts**) – höchstens als „Wilde“, schwer; `Whisper` (Leks, ?, 8,9 k, 16 Anims, 4K) – Inhalt unklar, prüfen.

### 2.15 Wasser/Boote

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Water Materials` (tharlevfx) | 4 | 4 | 4 | ✓ | 26 Materialien, 13 Funktionen, 11 Meshes, 2 Partikel, ≤ 2K | UEM | Fluss/Teich-Shader, ergänzend zum Engine-Water-Plugin. |
| `Ultimate Ship Package / 110+ Assets` (PackDev) | 4 | 3 | 3 | 5.7 | keine LODs; 256–4 096 Tris Ø; 179 Meshes; 1K–4K; Kollision ja | UEFN-Ref + P/Pro/UEM | Segel-/Ruderboote, Docks, Fässer, Taue; auf mittelalterliche Formen filtern. |
| `Megascans: Aquatic` (Quixel) | 5 | 3 | 3 | 5.3 | keine LODs; 87–15 k Verts; 36 Meshes; 4K/8K | UEM | Uferpflanzen/Schilf für Flussufer → Nanite. |

Weitere Optionen: `Laketown` (Pfahlbauten, Stege); `Abandoned Lighthouse Island` (?, Professional, 101 Meshes, 4 LODs, 4K, neuzeitlich); `Countryside: Windmills & Barns`/`Sunset`/`Stylized Spruce Forest` enthalten je ein Wasser-Material. **Lücke:** kein mittelalterlicher Kahn als Einzel-Mesh, kein Bootsfahr-System (bekannt).

### 2.16 Himmel/Wetter-Meshes

| Paket (Seller) | Optik | Leistung | Passung | UE 5.8 | Details laut Verkäufer | Lizenz | Bemerkung |
|---|---|---|---|---|---|---|---|
| `Dynamic Volumetric Sky` (Natural Level) | 5 | 3 | 5 | ✓ | Volumetric Clouds/Sky, Wetter, Mondphasen, repliziert; 1 Mesh, 41 Texturen | P/Pro/UEM | Spec: erst P1; GPU-Kosten der Volumetrics messen. |
| `Good SKY` (Uneasy Game Dev) | 3 | 5 | 4 | ✓ | Sky-Sphäre 3 120 / 1 560 Tris; ≤ 2K; Sturm-Lichtfunktion | P/Pro/UEM | Leichter Fallback/Slice-Himmel neben MGE `BP_TimeOfDay`. |
| `Matte Painting Skybox Pack: Chaotic Skies` (Velarion) | 4 | 5 | 5 | ? | 6 Himmel 4K, Flowmap-Animation; 1 Mesh | Professional | Dramatische Unwetterhimmel für die verdorbene Region. |

Weitere Optionen: `Clouds & Skies` (Leeyo, ✓, 38 Wolken-Meshes mit 4K-Sprites, 9 Himmel 8K×4K, keine Kollision/LODs) – Wolkenkarten für Horizont; `Atmospheric Skybox` (?, 17 Materialien 4K); `Landscape Backgrounds` (Horizontberge, §2.7); `Elite Landscapes` (7 Sky-Images).

## 3. Lücken (kein gutes eigenes Paket)

- **Bogen** als hochwertiges Mesh (nur ESRPG/Third Person Archery).
- **Primitivwerkzeuge** (Steinaxt, Steinspitzhacke, Mörser) und **Werkbank** in Slice-Qualität (nur ESRPG-Platzhalter).
- **MetaHuman-Kleidung/Rüstung** im MetaHuman-Format (nur `Paladin RPG Set` prüfen; ROG-Roben brauchen Transfer).
- **Erz-Knoten** und **Pilze** (Ressourcen laut §4.4 der Spec).
- **Runensteine/Steinkreise** und ein **Siegel-Mesh** selbst (nur Statue/Podest vorhanden).
- **Wildschwein, Bär, Hase, Fische**; **Wolf** nur in Low-Poly-Qualität (Animal Variety Pack, 5,7 k Verts).
- **Animierte Skelette**: `Skeleton Knight Modular` hat keine Animationen; ESRPG-Undead-Anims nötig.
- **Schmiede** (Amboss, Esse, Blasebalg) und **Karren** als sichere Treffer – in §2.5/§2.8 genannte Pakete prüfen.
- **Mittelalterlicher Kahn**, **Palisadenpfähle** (nur Spline-Wall-System mit eigenem Mesh).
- Bekannt aus `asset-inventory.md` §9: Fantasy-HUD/Icon-Kit, Mittelalter-SFX, Schwert-&-Schild-Animset.

## 4. Warnungen

- **Stilisiert/Low-Poly, nicht verwenden:** `Low Poly Medieval Interior and Constructions`, `Low Poly Viking World`, `POLY - Medieval Camp` (keine Kollision, keine LODs), `Stylized Village`, `Stylized - Clay Forest Village Pack`, `Stylized - Nanite Dungeon Pack`, `Stylized Spruce Forest`, `STYLIZED Fantasy Armory`, `GanzSe FREE Weapons - Fantasy Low Poly Pack` (CC-BY), `Free - Stylized Dark Sword`, `Animals FREE - Low Poly 3D Models Pack`, `Low Poly Nature`, `Dragon for Boss Monster : PBR` (grenzwertig), Paragon-Helden (MOBA-Shading), `Infinity Blade`-Serie (2014, Mobile, keine LODs → nur Platzhalter).
- **Falsches Setting trotz Name:** `Modular Building Set` (PurePolygons) = moderne Ladenfronten (Spec §4.7 korrigieren); `Modular Old Town` = Neuzeit-Altstadt; `Old West`-Serie = 19. Jh.; `Modular Rural Cabins` = neuzeitliche Hütten; `Atlantis Ruins`, `Modular Temple Plaza`, `Goddess Temple` = Antike; `[VP] Temples of Cambodia` = Khmer.
- **UE4-only / sehr alt:** `Landscape Pro 2.0` (4.18–4.24), `Winter Forest` (4.27), `FPS Weapon Bundle` (4.27), `Modular Gothic/Fantasy Environment` (in 4.26 gebaut, Lumen nachjustieren), `Sunset - Modular Medieval Brick Buildings` (5.2, Tessellation-Teile nur UE4).
- **Sehr schwer (8K/Millionen Tris, ohne Nanite unbrauchbar):** `European Beech`/`European Hornbeam`/`European Black Alder`/`Common Hazel` (LOD0 0,6–2,4 M Verts, 8K), `2 in 1 Nanite Environment Bundle 1` (alles 8K, 1 M+ Verts), `ElderBoom Hollow` (bis 8K, 570 k Verts), `Dungeon Lamps` (18 × 8K), `Primitive Characters (Pack)` und `Adventure Characters (Pack)` (8K-Charaktere, 100 k+ Verts), `Kraken` (8K), `Open World Demo Collection` (8K, „Ladezeit bis 1 h“), `Free Shrubs Pack` (bis 2,8 M Tris, keine Kollision), `FREE Sword + Animation` (73 k Verts für ein Schwert), `TEUTHISAN` (809 k), `Midgardr FREE` (≈ 1 M ohne LODs), `Free Sample Dark Fantasy Gothic Environment Kitbash` (1,2 M), `Environments Bundle 6 Maps` (bis 5 M Verts, 978 Texturen).
- **Keine Kollision laut Verkäufer:** `Atris axes`, `Maridalen Ruins`, `Goddess Temple`, `Free Shrubs Pack`, `Clouds & Skies`, `White castle` (auch „Windows: no“ – vermutlich Unity-Export, nicht laden).
- **Lizenz nur „Personal“ (bis 100 k $ Umsatz, für Release-Checkliste):** `Atris swords`/`axes`, `Dark Knight Longsword`, `Ruinbreaker Hammer`, `Basic Pickaxe`, `Free Dark Fantasy Stone Statue …`, `Maridalen Ruins`, `Medieval Castle`, `Viking Village`, `ElderBoom Hollow`, `Medieval Campfire`, `Dungeon Environment / 135+`, `Sewer Dungeon`, `"Werewolf"`, `Pack of tree ents`, `Swamp goblin`, `Vampire`, `Elf Blacksmith`, `German Shepherd`, `Low Poly Cow`, `Megaplants: *`, `Black Spruce Tree Pack`, `Paragon: Grux/Rampage/Sevarog/Narbash/Countess`, `Atmospheric Skybox`. **CC-BY (Credits):** `FREE Sword + Animation`, `GanzSe FREE Weapons`, `Gothic props (pack 1)` (keine Details), `HighPoly Tree Model`, `Wasteland Warrior`.
- **Ohne Engine-Angabe (?) – vor Planung im Launcher öffnen:** `Medieval Village` (Rossi), `Medieval Castle`, `[SCANS] Ruined Crypt`, `Dragon Cave`, `Werewolf`, `Paladin RPG Set`, `Dark Knight`, `Warrior`, `Maridalen Ruins`, `Atris *`, `Black Spruce Tree Pack`, `Megaplants: *`, `Laketown`, `Sharur's Normandy Village`, `Flying Fantasy Town`, `Dwarven City`.

## 5. Gesamtempfehlung für den Slice (zuerst laden, ~12 Pakete)

Reihenfolge nach Spec-Abhängigkeit (Welt → Ruine → Gegner → Props → Waffen):

1. `Medieval Village Megascans Sample` (MGE, 5.3 → 5.8) – Dorf, Fichten, Himmel, Basis. Bereits geplant.
2. `temperate Vegetation: Spruce Forest` + `optimized Grass Library` + `Wild Berries` + `Meadow Flowers` (Project Nature, 5.4; ein Migrationsschritt für alle) – Wald, Gras, Beeren, Kräuter, Interaktion.
3. `MAE Oak Forest` (5.7) – Eiche als zweite Holzart.
4. `Megascans - Forest Path` + `Forest Floors Vol. 1` (5.3) – Waldboden.
5. `Modular Lost Ruins Kit` (✓) – Ruine mit Innenraum, Felsen, Efeu (dazu `Dynamic Ivy Creation Pack` 5.4).
6. `[SCANS] Ruined Crypt` (?, prüfen) oder als Ersatz `Medieval Dungeon` (5.4) – Siegelraum, Krypta, Skelett-Deko.
7. `Fantasy Bundle Environment Kit 3 in 1` (5.7) – Höhle (Kreaturenlager), Burgreste (Banditenlager), Architektur.
8. `Medieval Houses Modular Vol 2` (✓) + `Modular Medieval Town with Interior` (✓) – verlassene Siedlung, Taverne, Schmiede, Innenräume.
9. `Ithris Cemetery` (✓) – Friedhof/Statuen/Kapelle, Siegel-Umfeld; ergänzt durch `Free Dark Fantasy Stone Statue, Pedestal, and Sword`.
10. `Fantasy Interior Environment` (✓) + `Food Pack 01` (5.3) – Möbel, Kisten, Laternen, Essen.
11. `Skeleton Knight Modular` (5.7) + `Quadruped Fantasy Creatures` (5.5) + `ANIMAL VARIETY PACK` (5.5) – Skelett-Wache, General, Jagdtiere, Wolf/Hirsch.
12. `Fantasy Characters (Pack)` (✓) + `ROG Modular Medieval Accessories and Robes` (✓) – Banditen, NPC-Kleidung auf MetaHuman.
13. `Free Fantasy Weapon Sample Pack` (✓) + `Atris axes` (?) – Waffen/Werkzeuge der Rezepte; `Dark Knight Longsword` für den General.

Zweite Welle (P1): `Medieval Village` (Rossi, Nanite), `UCreate - Gothic Cathedral` (Ordensruine), `Dynamic Volumetric Sky`, `Horse Starter Kit`, `Ultimate Farming`, `Sunset - Modular Medieval Brick Buildings`, `Watermills`, `Procedural Spline Walls System`, `Water Materials`, `Werewolf`, `Pack of tree ents`, `Matte Painting Skybox Pack: Chaotic Skies`.

Vor dem ersten Laden je Paket: Engine-Version im Launcher bestätigen, Texturen > 4K auf 4K begrenzen (Max Texture Size), statische Architektur/Fels auf Nanite prüfen, Vegetation mit LODs belassen; Ergebnis in `docs/reference/asset-inventory.md` §9 nachtragen.
