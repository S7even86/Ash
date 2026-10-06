# Galerie-Sichtung der eigenen Fab- und Cosmos-Bibliothek: die Basics (Stand 06.10.2026)

Ziel: nicht nach Verkäufertext, sondern nach **Bildern** beurteilen, was von S7evens Paketen für Ash (dunkles, realistisches Mittelalter-Survival, UE 5.8) wirklich taugt. Erster Durchgang = **Basics**: Boden, Bäume, Gras/Unterwuchs, Felsen, Werkzeuge/Waffen, Lagerfeuer/Werkbank/Behälter, Dorfbauten, Wasser/Himmel.

## Methode und Grenzen

- Grundlage ist der Fab-Export vom 02.10.2026 (`docs/fab-library/fab_library.json`, 685 Einträge). **Fab und Cosmos waren im Browserfenster abgemeldet**, deshalb fehlen Käufe und Cosmos-Einlösungen nach dem 02.10. Für einen Nachtrag muss S7even sich im Browserfenster der Claude-App bei Fab (Epic-Konto) anmelden; dann lässt sich die Bibliothek frisch exportieren.
- Alle 450 Modell- und Material-Pakete (ohne Audio, Animationen, Plugins, Vorlagen) als Kontaktbögen mit Vorschaubild gesichtet: `galerie-basics/uebersicht_01..23.jpg` (20 Pakete je Bogen, Nummer `#n` = Zeile in `galerie-basics/index.csv`).
- 58 Basis-Kandidaten mit **kompletter Galerie** (bis 8 Bilder), Bewertung, Kategorie und Tags von der öffentlichen Fab-Produktseite: `galerie-basics/detail_01..20.jpg`, Rohtext `galerie-basics/details-rohtext.md`.
- Cosmos: die 9 Umgebungs-Pakete aus dem Inventar (05.10.) über die öffentliche Cosmos-API mit Galerie: `galerie-basics/cosmos_01..03.jpg`, Treffer `galerie-basics/cosmos-treffer.json`.
- Technik für spätere Durchgänge: Produktdaten kommen von `https://www.fab.com/i/listings/<uid>` (ohne Anmeldung, aber nur mit Browser-Kennung; per Python `curl_cffi` mit `impersonate="chrome"`, oder per JavaScript im Browserfenster auf einer fab.com-Seite). Feld `medias[].images[]` enthält die Galerie. Cosmos: `https://api.cosmos.leartesstudios.com/products?search=<Titel>` (12 je Seite, 2 087 Produkte), Details `…/products/<slug>` mit `details.ue.images[]`.
- **8 Megascans-Pakete sind auf Fab offline** (Produktseite 404): Forest Floors Vol. 1, Dry Grass, Meadow Pack, Forest Undergrowth, Nordic Coast, Quarry, Iceland, Lava Field. Sie stehen in der Bibliothek und waren bis 02.10. ladbar (Epic hat die kostenlosen Megascans Ende 2024 in die Bibliotheken der Besitzer übernommen). Vor dem Einplanen einmal im Launcher prüfen, ob der Download noch angeboten wird.
- Lizenz-Kürzel wie bisher: P = Personal (kommerziell bis 100 k $ Jahresumsatz), Pro = Professional, UEM = UE-Marketplace-Lizenz, CC-BY = Namensnennung.

Urteile: **✔✔** erste Wahl, **✔** brauchbar, **~** nur Teile, **✗** nicht für Ash. „Ash“ = liegt schon in `Ash/Content/Vendor`, „Lager“ = liegt in `G:\AshLager`, „holen“ = noch nicht auf der Platte.

## 1. Boden und Landschaftsmaterial

| # | Paket | Urteil | Wo | Was die Bilder zeigen |
|---|---|---|---|---|
| 16 | Forest Landscape Materials Vol. II (5.4, P/Pro/UEM, 4,6★) | ✔✔ | holen | Fotogescannter **Laubwaldboden** (Eiche/Buche): Laubstreu, Moos, Erde, 3×3 m Kacheln, mehrere Displacement-Varianten. Genau der Boden unter Buchen und Eichen. |
| 17 | Forest Landscape Materials Vol. I (5.4) | ✔ | holen | Nur Übersicht gesehen; gleicher Hersteller, Nadelwaldboden. |
| 72/73 | Megascans: Forest Floors Vol. 1 + 2 (5.3, UEM, offline) | ✔ | holen | Material-Kugeln aus Waldboden-Scans; gute Ergänzung, wenn noch ladbar. |
| 20 | Grass Landscape Material Vol. I (5.4, 3,9★) | ✔ | holen | Gras/Schlamm-Scans als Bodenlayer unter dem Grasmesh; flacher als Vol. II, aber sauber. |
| 26 | MW Landscape Auto Material (MAWI, 5.8, P, 4,4★) | ~ | holen | Starkes Auto-Material (5 Lagen, Inseln bis Schneeberge), aber **Brushify ist im Tal schon gesetzt**. Nur als Reserve. |
| 27 | Landscape Pro 2.0 (5.5) | ✗ | – | Älterer Fichtenwald-Look; Brushify deckt das ab. |
| 284 | Surface Forge (5.8, Pro) | ✗ | – | Material-Werkzeug (Kacheln ohne Wiederholung), kein Inhalt für die Basics. |

## 2. Bäume (Vorgabe: Laubbäume, keine reinen Fichtentäler)

| # | Paket | Urteil | Wo | Was die Bilder zeigen |
|---|---|---|---|---|
| 13 | European Beech (Quixel, 5.6, P/Pro/UEM, 4,7★/170) | ✔✔ | Lager | 17 fotogescannte **Buchen**, Waldszenen sehen echt aus; LODs + Impostor dabei. Schwer (8K-Texturen, LOD0 bis 2,4 M Verts) → Texturen auf 4K, LODs behalten, Nanite testen. Der Hero-Laubwald. |
| 29 | MAE Oak Forest (5.7, P/Pro/UEM, 4,2★/89) | ✔✔ | Ash | Fotogrammetrie-**Eichenwald**, dicht und dunkel, mit Boden-Scans und Felsen. Passt zur Stimmung „düster“. Schon in Ash. |
| 47 | Megaplants: English Oak (5.8, P) | ✔ | Lager (Megaplant_Library) | Quixel-Megaplants, Nanite-Laub, junge bis alte Eichen; braucht den Procedural Vegetation Editor (PVE). Leistung im Tal messen. |
| 64 | Megaplants: Silver Birch (5.8, P) | ✔ | Lager | Birkenhain, sehr gut; gleiche Technik wie Oak. |
| 50/52/48/40/42 | Megaplants: European Beech, Hornbeam, Aspen, Black Poplar, Common Hazel (5.8, P) | ✔ | Lager | Nur Übersicht gesehen, gleiche Megaplants-Linie → Laubmischwald komplett vorhanden. |
| 7/14/15 | Common Hazel, European Black Alder, European Hornbeam (Quixel-Scans, 5.6) | ✔ | holen | Wie Beech: Fotoscans, sehr schwer (bis 8K). Nur für Hero-Stellen (Ufer: Erle; Hasel als Haselnuss-Ressource). |
| 81 | Procedural Biomes (5.8, P/Pro/UEM, 4,3★/123) | ✔ | holen | 3 Biome (grün gemäßigt, Schnee-Nadel, Herbst-Birke/Pappel); gute Bilder, Laub etwas älter als Quixel. Zweite Wahl für Herbst und Übergang zum Hochland. |
| 98 | temperate Vegetation: Spruce Forest (Project Nature, 5.4) | ✔ | holen | Nur Übersicht; Leistungs-Standard für Nadelwald-Anteile (Höhenlagen). |
| 5 | Black Spruce Tree Pack (5.8, P) | ✗ | – | Dünne, karge Schwarzfichten (Taiga). Nicht fürs Tal. |
| 416 | PSG Realistic Abies lasiocarpa (5.8, P) | ✗ | – | Subalpine Tannen, in den Bildern spärlich und grau. |
| 104 | Free Nanite Plants Tree Grass Shrub Sample (5.8, P) | ~ | holen | Nur Übersicht; Probe-Paket, erst anschauen. |

## 3. Gras, Büsche, Unterwuchs, Beeren, Pilze

| # | Paket | Urteil | Wo | Was die Bilder zeigen |
|---|---|---|---|---|
| 23 | interactive Open World Foliage (Project Nature, 5.4, 4,7★/242) | ✔✔ | holen | Dichtes Wiesen-Gras mit Blumen, ein Dreieck je Halm, interaktiv, Farbvarianten (frisch, Herbst). Der Gras-Standard. |
| 97/95/96 | optimized Grass Library, Ground Foliage, Meadow Flowers (Project Nature, 5.4) | ✔ | holen | Nur Übersicht; gleiche Linie, Ergänzung. |
| 99 | Temperate Vegetation: Wild Berries (5.4, 4,7★/52) | ✔✔ | Ash (PN_WildBerries) | Himbeere, Heidelbeere, Brombeere als Fotoscan mit Beeren – die Beeren-Ressource. Schon in Ash. |
| 77 | Mushrooms (DzenGame, 5.7, P) | ✔✔ | holen | 11 Pilze (Fliegenpilz, Steinpilz, Hallimasch, Reizker, Violetter Rötelritterling), fotoscan-artig. **Schließt die Pilz-Lücke** aus dem Mesh-Katalog. |
| 19 | Free Shrubs Pack (Greenleaf, 5.8, P, 4,8★) | ✔ | holen | 11 dichte Sträucher, sehr realistisch, Wind. Nanite-Vollgeometrie, **keine Kollision**, Millionen Dreiecke → nur mit Nanite und Messung. |
| 39/61/43/66/67/65 | Megaplants: Bilberry, Lingonberry, Heather, Nettle, Wood Anemone, Small Balsam (5.8, P) | ✔ | Lager | Nur Übersicht; Unterwuchs für Wald und Heide, Nessel/Heidelbeere als Ressourcen. |
| 70 | Megascans Meadow Pack (5.3, offline) | ✔ | holen | Wiesen-/Klee-Scans. |
| 69 | Megascans Forest Undergrowth (5.3, offline) | ✔ | holen | Moos, Felsen, Unterwuchs-Scans. |
| 9 | Dry Grass Collections (5.3, offline) | ✔ | holen | Trockengras mit Steinen: Herbst, trockene Hänge. |
| 93/94/92 | Fern Collection, Foliage Collection, conifer Bushes & Saplings (Project Nature, 5.4) | ✔ | holen | Nur Übersicht; Farne für den dunklen Wald. |
| 10 | Dynamic Ivy Creation Pack (5.4) | ✔ | holen | Nur Übersicht; Efeu für Ruinen (laut Mesh-Katalog geplant). |

## 4. Felsen

| # | Paket | Urteil | Wo | Was die Bilder zeigen |
|---|---|---|---|---|
| 78 | Nordic Coast Collections (Megascans, 5.3, offline) | ✔✔ | holen | Graue Küstenfelsen-Scans, Nanite. Beste Felsquelle neben MGE. |
| 353 | Iceland Collections (Megascans, 5.3, offline) | ✔ | holen | Graue Vulkanfelsen mit Moos; passt zu Hochland/Grau. |
| – | Brushify Klippen, Bodenfelsen, Geröll | ✔ | Ash | Schon im Tal (Nanite nach jedem Neu-Import erneut setzen). |
| – | MGE Megascans (14 Felsen), Lost Ruins Felsen, Medieval Houses Vol 2 (73 Natur-Meshes), Procedural Biomes (13 Felsen) | ✔ | Ash/holen | Ergänzung. |
| 31 | Mediterranean Coast (5.8, 4,4★/107) | ~ | Lager | Felsen und Findlinge brauchbar, Pinien und Küste nicht. |
| 417 | Quarry Collections (5.3, offline) | ✗ | – | Roter Sandstein, falsche Farbe fürs Tal. |
| 359 | Lava Field Collections (5.3, offline) | ✗ | – | Lavagestein. |
| 374–376 | Megascans Iceland Vol. 1–3 (Oberflächen, 5.3) | ✔ | holen | Nur Übersicht; Fels- und Bodenmaterialien (grau, Moos). |
| – | **Erzadern** | Lücke | – | Weiter nichts; Fels-Mesh + eigenes Erz-Material (siehe Mesh-Katalog). |

## 5. Werkzeuge und Waffen

| # | Paket | Urteil | Wo | Was die Bilder zeigen |
|---|---|---|---|---|
| 171 | Free Fantasy Weapon Sample Pack (5.8, P/Pro/UEM, 4,8★/186) | ✔✔ | Ash (Weapon_Pack, vermutlich) | Axt, Streitaxt, Hammer, Streitkolben, Flegel, Schwert, Dolche, Rundschild, Sichel, Wurfmesser; sauberes PBR, leicht stilisiert, aber realistisch genug. Basis für Rezepte. |
| 183 | Sword (AGTRI, 5.8, P) | ✔✔ | holen | **Ein** realistisches Einhandschwert in echter Größe, 5–6 LODs, Foto-Look. Kandidat für das Spieler-Schwert. |
| 164 | Atris swords (5.8, P, 4,7★) | ✔ | holen | 9 dunkle Fantasy-Schwerter (Lang-, Krumm-, Kurzschwert), gute Texturen, keine LODs → Nanite/Auto-LOD. Banditen- und Fundwaffen. |
| 163 | Atris axes (5.8, P) | ✔ | holen | 8 verzierte Fantasy-Äxte; als **Waffe** gut, als Werkzeug-Axt zu verziert. Keine Kollision. |
| 165 | Basic Pickaxe (5.6, P) | ✔ | Ash | Schlichte Eisen-Spitzhacke mit 4 LODs. Schon in Ash. |
| 139 | Orphans of the Great War – Props (5.8, P) | ~ | holen | 19./20. Jh., aber **die Fällaxt (971 Verts), die Messer und der Spaten** sind zeitlos und sauber – als Werkzeug-Axt und Messer nutzbar. Taschenlampe und Granate nicht. |
| 337 | Dark Fantasy Equipment Pack (5.7, P) | ✔ | holen | 3 Schwerter, 2 Rundschilde, 1 Nasalhelm; mittlere Qualität, einfache Renders. Banditen-Ausrüstung; Schilde erst P1. |
| 170 | Free Dark Fantasy Stone Statue, Pedestal, Sword (5.8, P) | ✔ | holen | Verhüllte Skelett-Statue mit Zeremonienschwert, Podest mit Schalen. Nicht Basics, aber erste Wahl fürs Siegel. |
| 182 | Ruinbreaker Hammer (5.8, P) | ✔ | holen | Nur Übersicht; Boss-/General-Waffe. |
| 166/168/169/173 | Dark Crescent Dualblades, Stylized Dark Sword, Stylized Axe, GanzSe Low Poly | ✗ | – | Stilisiert. |
| 177 | Infinity Blade: Weapons (5.4) | ✗ | – | 2014-Look, nur Platzhalter. |
| – | **Steinwerkzeuge (Steinaxt, Steinspitzhacke), Bogen, Köcher** | Lücke | – | Weiter nichts Gutes in der Bibliothek. Bogen: `Third Person Archery` (Systempaket) oder Kauf. |

## 6. Lagerfeuer, Schmiede/Werkbank, Behälter, Kram

| # | Paket | Urteil | Wo | Was die Bilder zeigen |
|---|---|---|---|---|
| 235 | Medieval Campfire (5.8, P) | ✔✔ | Lager | Steinring mit aufgeschichtetem Holz, verbrannter Boden, Asche. **Ersetzt das ESRPG-Lagerfeuer.** |
| 233 | Medieval Blacksmith Set (J-M-Muzio, 5.8, P) | ✔✔ | holen | Amboss auf Baumstumpf, 4 Hämmer, 3 Zangen, Werkzeug-Gestell, **Schleifstein mit Kurbel**; 4K. Schmiede- und Werkbank-Station in Slice-Qualität. |
| 234 | Medieval Burlap Sack Pack (5.8, CC-BY) | ✔ | Lager | 15 Jutesäcke, 6 Typen; Lagerkram, Namensnennung nötig. |
| 241 | Medieval Village Props – Furniture, Containers & Clutter (DuplexG, 5.7, P) | ✔ | holen | 70 Meshes: Brunnen, Tische, Bänke, Fässer, Truhen, Karren, Krüge, Käfige. Renders sind hell und etwas glatt → mittlere Qualität, als Füllmaterial gut. |
| 214 | Fantasy Interior Environment (Leartes, 5.8, 4,6★/66) | ✔✔ | Ash (FantasyInterior01) | Taverne, Küche, Regale, Möbel, Kerzen; hochwertig, leicht viktorianisch. Schon in Ash. |
| 288 | Ultimate Farming (5.8, 4,8★/63) | ✔ | Ash | Feldfrüchte in Wachstumsstufen, Zäune, Bienenstöcke, Kisten, Körbe. Für Ackerbau (P1), Zäune und Körbe sofort. Schon in Ash. |
| 216 | Food Pack 01 (5.3, UEM, 4,4★) | ~ | Ash (Food_Pack_01) | Fotogrammetrie, aber viel Modernes (Pizza, Donuts, Ananas, Bananen). Nur Brot, Äpfel, Kohl, Kürbis, Kartoffeln, Zwiebeln nehmen. |
| 262/263/265 | Old West Vol. 3/4/5 (Dekogon, 5.8) | ~ | Lager (OldWest) | 19. Jh., aber zeitlose Teile in hoher Qualität: Holzfässer, Kisten, Töpfe, Körbe, Säcke, Krüge, Bänke, Stühle, Vorhänge, Laternen. Dosen mit Etiketten, Gewehre, Hüte nicht. |
| 298 | Workshop Tools And Props (Defect, 5.8, 4,8★) | ~ | holen | Fotogrammetrie, aber modern (Reifen, Kanister, Gasflaschen). Nur die Holzkisten. |
| 208 | Dungeon Environment / 135+ (PackDev, 5.4, P, 4,6★) | ✔ | Ash (Dungeon) | Folterkammer, Altäre, Kerzen, Skelette, Küche; dunkel und stimmig. Nicht Basics, aber Krypta/Verlies. |
| 209 | Dungeon Kit (Druid Mechanics, 5.8, P) | ✗ | – | Gelb beleuchtete Blockwände, Platzhalter-Niveau. |
| 352 | Horror Dining Room | ✗ | – | 20. Jahrhundert. |

## 7. Dorf und Bauten (sichtbare Architektur)

| # | Paket | Urteil | Wo | Was die Bilder zeigen |
|---|---|---|---|---|
| 239 | Medieval Village (Rossi, 5.8, Pro, 4,1★/36) | ✔✔ | Lager (MedievalVillage) | Dunkles, grobes Steindorf mit Gassen, Karren, Fackeln; Nanite. **Trifft die Stimmung „düster“ am besten** von allen Dorf-Sets. |
| 238 | Medieval Houses Modular Vol 2 (5.8, 4,8★/47) | ✔✔ | Ash (Medieval_Environment) | Reet-/Stein-/Fachwerkhäuser, 200+ Module, Brücke, Steg, 73 Natur-Meshes; realistisch. Schon in Ash. |
| 251 | Modular Medieval Town with Interior (5.8, 4,3★/57) | ✔ | Ash | Fachwerkstadt mit Taverne und Innenräumen; etwas sauberer/heller als Rossi. Schon in Ash. |
| 204 | Countryside: Windmills & Barns (5.8, 4,9★/37) | ✔ | Ash (Windmills) | Scheune, Windmühle, Bretter, Zäune, Laternen; realistisch-ländlich. Schon in Ash. |
| 105 | Watermills / Nature Environment (Leartes, 5.8) | ✔ | Ash | Nur Übersicht; schon in Ash. |
| 277 | Slavic Village (5.8, 4,5★/71) | ~ | holen | Russische Blockhäuser mit prozeduralem Schnee sind gut (nördliche Siedlung), aber Kiosk, UAZ-Auto und Strommasten im Paket. Nur die Holzhäuser und Zäune. |
| 159 | Viking Village (5.0, P) | ~ | holen | Wikingerhäuser, Karren, Trockengestelle, Schilde; älterer Look, UE 5.0 → migrieren. Einzelne Props. |
| 212 | ElderBoom Hollow (5.7, P) | ~ | holen | Hübsches Fachwerkdorf mit Kirche und Blumengärten, eher „gemütlich“ als düster; 8K, 570 k Verts. Höchstens Kirche und Steinmauern. |
| 24 | Laketown (5.4, Pro) | ✔ | Ash | Nur Übersicht; Pfahlbauten, schon in Ash. |
| – | Modular Lost Ruins Kit, Fantasy Bundle 3 in 1, Ruined Crypt, Dragon Cave, Ithris Cemetery, Gothic Cathedral | ✔ | Ash/Lager | Nicht Basics (Ruinen, Höhlen, Friedhof); im Mesh-Katalog bewertet. |

## 8. Wasser und Himmel

| # | Paket | Urteil | Begründung |
|---|---|---|---|
| 445 | Water Materials (tharlevfx, 5.8, 4,6★/341) | ✗ | Materialien von 2016; das Engine-Wasser-Plugin ist gesetzt. |
| 333 | Clouds & Skies (5.8) | ✗ | Wolken-Karten und Panoramen, hell und billig; Dynamic Volumetric Sky ist gesetzt. |
| 319 | Atmospheric Skybox (5.4, P) | ✗ | 15 Foto-Skyboxen, statisch. |
| 372 | Matte Painting Skybox: Chaotic Skies (5.8, Pro, 5★/13) | ✔ | Apokalyptische Sturmhimmel mit Flowmaps; nicht Basics, aber für die verdorbene Zone und Ereignisse. |
| 444 | Underwater World / 70 Assets (5.7) | ✔ | Nur Übersicht; Tauch-Inhalte P1. |

## 9. Cosmos (Leartes), Galerie gesehen

| Paket | Urteil | Was die Bilder zeigen |
|---|---|---|
| Underwater Sunken Ship (5★/3) | ✔ P1 | Hochwertiges Wrack, Kanonen, Truhen, Globus, Unterwasser-Innenräume. Für das Tauchen. |
| Dwarven Citadel Megapack (5★/2) | ✔ P1 | Beeindruckende Zwergenhallen, Drachentor, Grimoire, Schatzkammer. Für Dungeons und die offene Frage „weitere Völker“. |
| Frozen Norse (5★/2) | ✔ P1 | Eisruinen mit leuchtenden Toren und Statuen; stärker Fantasy als der Rest, passt zu mythischen Winterorten. |
| Ancient Tech Sanctuary (5★/1) | ~ | Schwebende Inseln, leuchtende Glyphen: zu „Tech“. Nur Ruinenteile und das Becken. |
| Asian Spirit Tree Temple, Feudal Japanese Village | ✗ | Japan. Höchstens Holzgestelle, Zäune, Brunnen aus dem Dorf als zeitlose Props. |
| 1900s Industrial, Cold War Bunker, Sci-fi Cargo Ship | ✗ | Falsche Epoche. |
| Hyper v4, Modular Save, POT, Pivot Manager, Batch Rename | – | Werkzeuge ohne Galerie-Relevanz; Bewertung in `cosmos-leartes-inventar.md`. |

## 10. Was in der Übersicht sonst auffiel

- **Vigilante-Militär (~90 Pakete, Raketen, Panzer, Flugzeuge), Paragon-Figuren, Stylized-/Low-Poly-Serien, Tokyo, Labor, Sport, Lagerregale, Roboter, Alien (TEUTHISAN, Whisper):** ✗, nichts davon für Ash.
- **UCF Habitat Brushes (Florida-Sümpfe, Palmen), Rural Australia, Megascans Tropical:** ✗ (falsche Vegetation).
- **Soul: Cave (Epic, 5.8):** ✔ als Höhlen-Vorlage (Lager).
- **Megaplants: Norway Spruce, Baltic Pine, Dead Pine, Goat Willow, Elder, Common Bulrush, Dry Common Reed:** ✔ (Lager), hohes Schilf aus Bulrush/Reed – das fehlte beim Ufer (siehe Wasser-Notizen).

## 11. Lücken nach diesem Durchgang

1. Steinzeit-Werkzeuge (Steinaxt, Steinspitzhacke, Mörser) in Slice-Qualität.
2. Bogen und Köcher als gutes Mesh.
3. Erzadern (Fels + eigenes Material bleibt der Plan).
4. Werkbank als eigenes Mesh: Blacksmith-Set deckt Schmiede und Schleifstein, ein Holz-Werktisch fehlt (Kandidat: Tisch aus Medieval Village Props oder Fantasy Interior).

## 12. Empfohlene Reihenfolge „Basics ins Tal“

1. **Boden:** Forest Landscape Materials Vol. II als Wald-Layer in das Brushify-Landschaftsmaterial einhängen.
2. **Bäume:** European Beech (Lager → Ash, Texturen 4K) + MAE Oak (schon da) als Laubwald; Megaplants Oak/Birch als Nanite-Probe auf einer Testfläche mit Bildraten-Messung.
3. **Unterwuchs:** interactive Open World Foliage + Wild Berries (da) + Mushrooms + Free Shrubs (Nanite, Messung).
4. **Felsen:** Nordic Coast + Iceland holen (Launcher-Verfügbarkeit prüfen).
5. **Lager und Handwerk:** Medieval Campfire (Lager → Ash), Medieval Blacksmith Set holen, Burlap Sacks, Fässer/Kisten aus Old West und Village Props.
6. **Waffen/Werkzeuge:** Sword (AGTRI) als Spieler-Schwert, Atris swords/axes für Banditen, Orphans-Axt und -Messer als Werkzeuge, Basic Pickaxe (da).
7. **Dorf:** Medieval Village (Rossi) aus dem Lager als düsteres Haupt-Set neben Medieval Houses Vol 2.

Alle Übernahmen laufen wie bisher über das Lager (`vendor-migrationen.md`), Packs als Ganzes verschieben, Lizenz in `lager-lizenzen.md` eintragen.

## 13. Nachtrag 06.10. (nach Anmeldung in Fab und Cosmos)

S7even hat das Browserfenster bei Fab und Cosmos angemeldet. Frischer Fab-Export: **694 Einträge, 9 neu seit dem 02.10., keiner weggefallen** (`docs/fab-library/neu_2026-10-06.md`, Galerien `galerie-basics/neu-0610_01.jpg` und `_02.jpg`). Cosmos: Inventar unverändert bei 24, noch nichts nach Fab eingelöst.

Für die Basics relevant:

| Paket | Urteil | Hinweis |
|---|---|---|
| Old West – VOL 2 – Tradesmen Tools and Props (Dekogon, UE 5.8, 4,6★) | ✔ (Teile) | Holzkarren, Baumstämme, Bretter, Holzstapel, Planwagen: Holzlager und Sägeplatz. Kreissäge und Gusseisen-Pumpe weglassen. |
| [FREE] Mountain Tops (UE 5.3+, 4,9★) | ✔ | 14 verschneite Gipfel-Meshes als Horizont hinter dem Tal; Nanite an. |
| Classic Sword – 3D Model (nur Blender) | ~ | Schlichtes, realistisches Einhandschwert; müsste über Blender als FBX in UE. `Sword` (AGTRI) bleibt erste Wahl, weil UE-fertig mit LODs. |
| Survival Kit – Bow (FBX, CC-BY) | ~ | Einfacher Langbogen, Platzhalter-Niveau; die Bogen-Lücke bleibt für einen guten Bogen offen. |
| Crimson Object Pool / Input / Interaction (UE 5.8 Plugins) | – | Nur Object Pool später für Paket 7c interessant. |
| Curve to Lightning Generator | ✗ | Blender-Werkzeug. |

Brushify bleibt laut S7even das Landschaftsmaterial des Tals und wird **erweitert**, nicht ersetzt: neue Bodenscans (Forest Landscape Materials Vol. II, Megascans Forest Floors) kommen als zusätzliche Lagen in das Brushify-Material; MW Landscape Auto Material entfällt damit.
