# Mesh-Quellen für Ash – Gesamtkatalog (Stand 2026-09-29)

Zusammenführung aus drei Recherchen (nur gelesen, kein Editor):
- `mesh-quellen-fab.md` – alle 632 eigenen Fab-Titel technisch bewertet (Herstellerangaben zu Nanite/LOD/Tris/Texturen; Rohdaten `mesh-quellen-fab-rohdaten.csv`)
- `mesh-quellen-platte.md` – was im Projekt, auf E/F/G/I und in den Repos schon liegt (nur belegte Lizenzen)
- `mesh-quellen-web.md` – Alternativen auf Fab/Megascans 2026 für die Lücken, mit Preisen ([V] verifiziert / [S] Suchtreffer / [?] unklar)

**Grundregel Leistung:** Statische Architektur/Fels → Nanite an (gleicht fehlende LODs aus). Vegetation → LODs + Impostor behalten (Project Nature) oder Nanite-Foliage (Quixel Megaplants, PVE). Skeletal Meshes → LODs im Editor erzeugen (kein Nanite). Texturen beim Import auf **4K begrenzen** (Max Texture Size), 8K-Pakete nur für Hero-Assets. Budget-Referenz: 60 FPS in 1440p auf RTX 5080; heute 50 FPS im PIE mit dem Quixel-Dorf (Editor-Overhead, Messung ohne Editor in Paket 14, Politur).

**Lizenz:** ✅ = in der Fab-Bibliothek belegt (Personal/Professional/UE Marketplace = kommerziell nutzbar); „Personal“ allein bis 100 k $ Umsatz; CC-BY = Credits. Kaufoptionen sind mit Preis markiert.

## 1. Empfehlung pro Bedarf (Slice zuerst)

| Bedarf | Erste Wahl (✅ vorhanden) | Leistung/Optik | Ergänzung / Kauf für die Lücke |
|---|---|---|---|
| **Dorf, Schmiede, Brunnen, Zäune** | Quixel MGE im Projekt (Häuser-Baukasten 143 SM, 7 Dächer, Forge/Furnace, Brunnen, Windmühle; Megascans-Props Nanite) | Nanite, tuned; Kollision vieler Megascans-Meshes fehlt → „Complex as Simple“ per Skript (Befund Woche 2) | `Medieval Village` (Rossi, ✅, 496 Nanite-Meshes, Version prüfen) als zweites Dorf-Set; `Medieval Houses Modular Vol 2` (✅ 5.8, 209 Module + 16 Häuser, LODs) für die verlassene Siedlung; `Modular Medieval Town with Interior` (✅ 5.8, sehr leicht) für Innenräume/Taverne |
| **Ruine mit Innenraum, Siegelraum** | `Modular Lost Ruins Kit` (✅ 5.8, 169 Module, LODs, Felsen, Efeu) | Nanite für Mauern/Fels | `[SCANS] Ruined Crypt` (✅, Fotoscan, Version prüfen) als Siegelraum; Rückfall `Medieval Dungeon` (✅ 5.4, Altar, Mausoleum, Statue_Hooded, Gargoyle, 36 Skelett-Meshes – liegt auf F:) |
| **Kreaturenlager (Höhle/Felsnische)** | `Fantasy Bundle Environment Kit 3 in 1` (✅ 5.7: Cave + Castle + Architecture) | LODs ab 200 Polys, 10–15 k | `Dragon Cave` (✅, Version prüfen). SoulCave enthält keine Meshes. |
| **Banditenlager** | MGE Palisade-Spikes/-Struts, Balken, Fässer, Kisten (Nanite); `Procedural Spline Walls System` (✅ 5.8) für Palisaden | leicht | Kauf: `[Nanite] Medieval War Camp Kit` (~29,99 $ [S]) oder `Medieval Camp Environment Prop Pack` (günstig, Zelte/Palisade/Schilde [S]) |
| **Wald (Fichte, Eiche), Gras, Boden** | MGE-Fichten `PN_interactiveSpruceForest` (im Projekt, LOD + Impostor); `temperate Vegetation: Spruce Forest / optimized Grass Library / Ground Foliage / Meadow Flowers` (✅ 5.4, Referenzqualität); `MAE Oak Forest` (✅ 5.7, 217×4K → auf 4K/2K begrenzen); `Megascans - Forest Path` + `Forest Floors` (✅ 5.3) | LODs vorhanden; Project Nature ist der Leistungs-Standard | Quixel Megaplants (✅ Personal, Nanite-Foliage, braucht PVE) nur wenn Nanite-Foliage gewünscht; `Procedural Biomes` (✅ 5.8, 84 SM: Birke, Eiche, Kiefer, Pappel, 10 Büsche, 13 Felsen) als Ergänzung – 138 k-Meshes prüfen |
| **Felsen, Erz** | Megascans in MGE (14 Fels-Assets, Nanite); `Modular Lost Ruins Kit` Felsen; `Nordic Coast Collections` (✅ 5.3, 87 Scans, Nanite) | Nanite | **Erzader: nichts** → Fels-Mesh + eigenes Erz-Material (Emissive-Adern, Mana-Sicht-tauglich); `Gathering Resources - Advanced System` (✅ 5.7) auf Erzknoten prüfen |
| **Kräuter, Beeren, Pilze** | Kräuter: MGE 3D_Plants (Crownbeard, WhiteEverlasting, LeafyDandelions, KidneyWeed, Nanite); **Beeren:** `Temperate Vegetation: Wild Berries` (✅ 5.4, 3 Arten × 8, LODs) | LODs | **Pilze:** DzenGame `Mushrooms` (✅ Bibliothek, Sichtung 06.10., schließt die Lücke); vorher Kauf `NV3D Wild Harvest: Mushrooms/Herbs` (mit Wachstumsstufen, Ernte-BP, Icons [S]) oder Megascans-Einzelassets (~0,99 $) |
| **Waffen (Schwert, Axt, Speer)** | `Free Fantasy Weapon Sample Pack` (✅ 5.8, 30 Meshes 500–1 200 Tris, 2K/4K: Schwert, Dolche, Schild, Axt, Großaxt, Speer, Streitkolben) | sehr leicht | General: `Dark Knight Longsword` / `Ruinbreaker Hammer` (✅ Personal, 3 LODs); `Atris axes/swords` (✅ Personal, Nanite, ohne Kollision); Megascans Sword/Axe in MGE; Infinity Blade Weapons (✅ F:, 71 SK, 2014-Look) nur Platzhalter |
| **Schild, Köcher, Bogen** | Schild: 1 im Free Fantasy Weapon Pack; Bogen: `Third Person Archery` (✅ 5.8) | – | **Gekauft 06.10.:** `Historic Medieval Weapon Bow Wood 01` + `Quiver Leather 01 / 02 / Full 01` (Quixel-Scans, Kauf-Bogen D in `docs/analysis/2026-10-06-asset-leiter-stufe1.md`). Alt: `Realistic Medieval Weapons and Shields Kit` (3 Schilde, 2 Speere, Bogen, Armbrust [S]) oder `RPG Weapons & Shields` (Kite/Rund/Buckler [S]); Köcher `Medieval Trival Arrow Quiver` (Einzelasset [S]) |
| **Werkzeuge (Axt, Spitzhacke, Messer, Hammer)** | MGE Megascans: BlacksmithHammer, Tongs, Anvil ×3, Bellows, OldShovel, OldScythe, Axe (Nanite); `Basic Pickaxe` (✅ Personal, 4 LODs, 510 Tris); Dolch aus Free Fantasy Weapon Pack als Messer; `Ultimate Farming` (✅ 5.8, Nanite, 366 Meshes: Landwirtschaft, Körbe, Zäune) | leicht | **Stein-Werkzeuge (Steinaxt/-spitzhacke) und Werkbank/Mörser in Slice-Qualität: nichts** → ESRPG-Meshes mit Megascans-Materialien umtexturieren (Paket 5) oder Einzelassets kaufen; **Gekauft 06.10.:** `Artisan Tools Pack` (Metallwerkzeug: Hämmer, Beile, Schaufel, Rechen) und `Garden Potting Bench` (Werkbank-Kandidat); **Steinwerkzeuge: Kauf offen** (Kauf-Bögen A–C, Asset-Leiter §14) |
| **Bauteile (Spieler-Bauen)** | ESRPG Wood/Stone-Set (✅, 66 Meshes mit `_LOD1`, Snap-Logik) mit Megascans-Holz-Materialien (Spec Paket 8) | leicht | P1-Ersatz: `Medieval Houses Modular Vol 2` Wood Wall/Floor/Beam/Plank (~180 Module, ✅ 5.8) oder Kauf `Hivemind Modular Wooden Buildings` (~49,99 $ [S], Nanite, „survival building system ready“). **Nicht:** `Modular Building Set` (PurePolygons) – modernes Ladenfront-Set, Spec §4.7 korrigiert |
| **Möbel, Kiste, Bett, Laterne, Karren** | MGE Megascans (Tisch, Bank, Truhe, Tür, Fässer, Eimer, Töpfe, Schubkarre, Sattel, Kerzen, Laternen, Ketten, Nanite); `Fantasy Interior Environment` (✅ 5.8, 182 Meshes, 1K/2K – günstig); `Food Pack 01` (✅ 5.3, 111 Meshes, LODs) | leicht | `Dungeon Lamps` (✅ 5.4, 195 Laternen, **18×8K → auf 4K**); `Medieval Dungeon` Props (Bett, Tisch, Kronleuchter, Fackel) |
| **Siegel, Altar, Runensteine** | `Free Dark Fantasy Stone Statue, Pedestal, and Sword` (✅ Personal, Nanite, 4K) = Siegel-Podest; `Ithris Cemetery` (✅ 5.8, Statuen, Grabsteine, Kapellen); `Maridalen Ruins` (✅ Personal, 9 Nanite-Scans, Kollision selbst); MGE Talismans ×3 + JapaneseShrineStoneFloor; `Medieval Dungeon` Altar/Statue_Hooded; Infinity Blade Rune_Tiles/Brazier/OrbLight (F:); Megascans-Decals (Bane, Asche, Blut) | Nanite | **Runenstein/Steinkreis: nichts** → Nordic-Coast-Fels + Runen-Decal + Emissive (Mana-Sicht); Kauf `Runestone Pack` (~7,99 $ [S]) / `Glowing Runestones` (VFX-Siegel [S]) / `FREE Ancient Ruins 26-piece` [S] |
| **Skelett-Wache, General** | `Skeleton Knight Modular` (✅ 5.7, 7 Sets 12–33 k Verts, Epic-UE4-Skelett, **ohne Animationen** → ESRPG-Undead-Anims retargeten, LODs erzeugen) | mittel (LODs nötig) | `Dark Knight - Male and Female` (✅ Professional, 34 k Tris, 104 Anims) als General/Banditenführer mit eigenen Anims; Kauf-Alternative `Undead Pack` (6 Chars, UE5-Skelett [S]), `Old Undead Draugr` (~29,99 $ [S]) |
| **Jagdtier der Kreaturen** | `Quadruped Fantasy Creatures` (✅ 5.5, 4 Kreaturen, 9–29 k Verts, 19–38 Anims) | LODs erzeugen | `"Werewolf"` (✅ Personal, Epic-Skelett, 6 Anims); `Pack of tree ents` (✅ Personal, 5 Ents, 47 Anims) für die verdorbene Zone |
| **Wolf, Hirsch, Wildschwein, Bär** | `ANIMAL VARIETY PACK` (✅ 5.5, auf F: vorhanden: Wolf 29 Anims, Hirsch/Hirschkuh 46, Fuchs, Schwein, Krähe; 1–6 k Verts) | leicht, Optik 3/5 | **Wildschwein/Bär/Hase: nichts** → Kauf `FOREST ANIMALS PACK` (Protofactor: Bär 24 Anims, Wildschwein, Hirsch, Wolf, Fuchs, Hase; 4K, LODs [S]) – ersetzt dann das Variety Pack in Optik; Schwein aus AVP als Wildschwein umtexturieren im Slice |
| **Banditen (NPC-Gegner)** | `Fantasy Characters (Pack)` (✅ 5.8: Barbarian 86 k ohne LOD → LODs erzeugen, Viking 11 k, Warrior 6 k, Knight 5,6 k; 92 Anims) | mittel | MetaHuman-NPCs + `ROG Modular Medieval Accessories and Robes` (✅ 5.8, 4 LODs, Epic-Skelett → Skin-Transfer) für Dorf-NPCs; Kauf `Medieval Bandit – Metahuman`, `Medieval Cloth 03: Town Folk` [S] |
| **Spieler-/NPC-Kleidung, Rüstung (MetaHuman)** | `Paladin RPG Set` (✅ Professional, einziges Paket im MetaHuman-Format, parametrische Rüstung) – im Launcher prüfen | ? | Kauf für Kleidung: `Medieval Cloth 03`, `Mesh Chords`-Bauernkleidung, PolyWear-Tuniken [S]; Premium `Polyphoria Modular Medieval NPC V2` (~100 $ [S]) |
| **Untote Deko, Gräber** | `Medieval Dungeon` Skelette ×36, Sarkophage; Megascans GraveA/B; `Ithris Cemetery` | Nanite | – |
| **Himmel/Wetter** | MGE `BP_TimeOfDay` (Slice); `Good SKY` (✅ 5.8, 3 k Tris) als leichter Fallback | leicht | `Dynamic Volumetric Sky` (✅ 5.8) P1 – GPU-Kosten messen; `Matte Painting Skybox: Chaotic Skies` (✅ Professional) für die verdorbene Region |
| **Wasser, Boote, Stege** | Engine-Water-Plugin + `Water Materials` (✅ 5.8); `Megascans: Aquatic` (✅ 5.3, Schilf, Nanite) | – | Boote (P2): `Ultimate Ship Package` (✅ 5.7, filtern), Kauf `Medieval Boats, Rowboats & Ships Vol. 1` [S] oder Dekogon `Old Boats` (~39,99 $ [S]) |
| **Zweite Region Schnee/Hochland** | Megascans 5.0 auf F: (Dolerit-Klippen, Snow_Embankment ×9, Rocky_Forest_Path; Nanite, **8K, 24 GB** → auf 4K), Infinity Blade IceLands (F:, Festung, Friedhof, Klippen; UE4-Look), `Landscape Backgrounds` (✅ 5.7, Horizontberge), `Elite Landscapes` (Heightmaps, Lizenz ❓) | schwer | `Modular Gothic Temple (winter/snow)` (✅ 5.6); Quixel `Nordic Rauk Coast` (kostenpflichtig 2026) |
| **Ordensruine (P1)** | `UCreate - Gothic Cathedral Asset Pack` (✅ 5.8, LODs 1–5, Moos↔Schnee) | gut | `Modular Gothic/Fantasy Environment` (✅ 5.6, Trim-Sheets) |

## 2. Was auf Platte liegt und im Slice direkt genutzt wird
- **Im Projekt:** Quixel MGE komplett (Dorf, 152 Megascans-Props, 19 Pflanzenarten, Fichtenwald, Krähe, Decals).
- **Auf F: (Fab ✅, sofort kopierbar, aber besser frisch aus Fab in 5.8 laden):** Animal Variety Pack mit Wolf, Medieval Dungeon (5.0), Infinity Blade Weapons/GrassLands/IceLands, Megascans-Schnee-Set.
- **Auf E: (✅):** Procedural Biomes (UE 5.2 → besser frisch aus Fab), ESRPG-Meshes (Vorlage, Low-Poly – nur Bausystem-Teile und Funktions-Props umtexturieren).
- **Im Repo ASS_Survival (✅):** Medieval Houses Vol 2 (20 Häuser, ~180 Module) → frisch aus Fab statt Sparse-Checkout.

## 3. Bestätigte Lücken und Kaufplan (Preise aus Suchtreffern, vor dem Kauf auf Fab prüfen)
| Priorität | Lücke | Kauf | ca. Preis |
|---|---|---|---|
| ~~Slice~~ erledigt 06.10. | Köcher, realistischer Bogen (Schilde erst P1) | gekauft: `Bow Wood 01` + 3 Lederköcher (Quixel, Kauf-Bogen D) | ca. 10 € |
| P1 (01.10.: kein Schild im Slice) | Schwert-&-Schild-Animationen | zuerst kostenlos: Mixamo „Sword And Shield Pack“ (Adobe-Konto, kommerziell erlaubt) oder eigene Aufnahme mit Remocapp (✅); sonst GameDevHero Sword & Shield V1–V3 (287 Anims, UE5 Manny) | 0 $ / ~18 $ |
| Slice | Banditenlager (Zelte, Palisade) | [Nanite] Medieval War Camp Kit | ~30 $ |
| Slice/P1 | Wildschwein, Bär, Hase (und besserer Wolf) | FOREST ANIMALS PACK (Protofactor) | 30–60 $ |
| P1 | Kräuter/Pilze mit Wachstum und Icons | NV3D Wild Harvest: Herbs / Mushrooms | 10–20 $ je |
| P1 | MetaHuman-Kleidung Banditen/Bauern | Medieval Bandit – Metahuman, Medieval Cloth 03 | 15–40 $ |
| P1 | Bauteil-Ersatz für ESRPG-Holz | Hivemind Modular Wooden Buildings | ~50 $ |
| P1 | Runensteine / Siegel-VFX | Runestone Pack, Glowing Runestones | 8–15 $ |
| P1 | Untote mit Animationen | Undead Pack / Old Undead Draugr | 30–70 $ |
| P2 | Boote | Medieval Boats Vol. 1 / Dekogon Old Boats | 20–40 $ |
| P2 | Mittelalter-SFX, Fantasy-Icons | Gravity Sound Medieval, Fantasy RPG Icons 500+ | 15–30 $ |

Summe Slice-Käufe ≈ 90–140 $; mit P1 ≈ 250–350 $ – innerhalb des 500-€-Budgets. Kostenlose Fab-Rotation alle zwei Wochen prüfen (aktuell bis 06.10.2026: Paladin RPG Set – bereits geholt).

## 4. Nicht verwenden (trotz passendem Namen)
`Modular Building Set` (modern), `Modular Old Town` (Neuzeit), `Old West`-Serie, `Modular Rural Cabins`, `Atlantis Ruins`/`Goddess Temple`/`Temple Plaza` (Antike), `[VP] Temples of Cambodia` (Khmer), alle „Stylized“/„Low Poly“-Pakete, Paragon-Helden (MOBA-Shading), `White castle` (keine Kollision/LODs), `Kraken`/`TEUTHISAN`/`Midgardr FREE`/`Free Shrubs Pack` (Millionen Tris ohne LOD), `ElderBoom Hollow` (8K, 570 k Verts – höchstens einzelne Props), Infinity Blade nur als Platzhalter. Alles ❌ aus `asset-inventory.md` §9 (WeTransfer-Sets, Brushify, Animal_pack_ultra, Ship-Packs, Tutorial-Rüstung).

## 5. Vor dem ersten Laden (jedes Paket)
1. Engine-Version im Launcher bestätigen; < 5.8 über Zwischenprojekt der freigegebenen Version migrieren.
2. Import-Einstellung: Texturen „Max Texture Size 4096“, keine Quelldateien (`Lost Ruins`: „Don't Import“).
3. Statische Meshes: Nanite an (Architektur, Fels, Props), Vegetation LODs prüfen, Skeletal Meshes LODs erzeugen (Reduction 50/25/12 %).
4. Kollision prüfen (Megascans oft ohne einfache Kollision → Complex as Simple oder Auto-Convex).
5. Ergebnis (Paket, Version, Nanite/LOD, Texturbudget) in `docs/reference/asset-inventory.md` §9 nachtragen; Lizenzstufe „Personal“/CC-BY in die Release-Checkliste.
