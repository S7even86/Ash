# Ressourcen-Kapitel: Sichtung Holz und Stein/Erz (16.10.2026)

Auftrag S7even 16.10. nachts: „Erstelle eine Sichtungskarte im Lager, je einmal für Holz und einmal für Stein und Erze. Durchsuche die
Fab-Galerie, meine Festplatten und sortiere sie wieder nach Pack. Achte auf Qualität, aber auch auf Leistung und Performance – wir wollen
sie später als Foliage und als BP zum Abbauen.“ Gehört zum **Ressourcen-Kapitel** (Roadmap Schritt H).

## 1. Die zwei Karten (im Lager, nicht in Ash)

| Karte | Inhalt | Nummern |
|---|---|---|
| `/Game/Sichtung/L_Sichtung_7_Holz` | 114 Modelle aus 9 Packs: Bäume, Stämme, Stümpfe, Äste, Wurzeln | 1–114 |
| `/Game/Sichtung/L_Sichtung_8_Stein` | 168 Modelle aus 8 Packs: Felsen, Brocken, Kohle, Steinquader | 1–168 |

Je Pack eine Reihe mit **blauem Schild**, Modelle in **Originalgröße**, Nummer davor. Alle Nummern mit Leistungswerten:
`docs/reference/ressourcen-sichtung-karten.md`. Bitte wie bei den Animations-Karten **Nummern nennen** (gut / weg / Frage).
Lager öffnen: `G:\AshLager\AshLager\AshLager.uproject` – **Ash vorher schließen** (Arbeitsspeicher).

### Holz (Reihen von oben)

| Nr | Pack | Leistung (gemessen) | Kurzurteil aus der Recherche |
|---|---|---|---|
| 1–18 | European Beech (Quixel) | Nanite alle, 7 LODs, sehr schwer (bis 0,97 Mio. Dreiecke Ersatzmodell), 8K-Texturen | ✔✔ Leitart Laubwald, Texturen beim Übernehmen auf 4K begrenzen |
| 19–30 | MAE Oak Forest | Nanite fast alle, 3–5 LODs, leicht (bis 7 400) | ✔✔ leichteste realistische Eiche, mit liegenden Stämmen |
| 31–44 | MGE Fichtenwald (Project Nature) | Nanite, 4–5 LODs, sehr leicht (bis 12 800) | ✔✔ beste Leistung als Foliage, Stamm/Äste getrennt (gut zum Fällen) |
| 45–73 | MGE Megascans Totholz | Nanite, 3–6 LODs, leicht | ✔✔ Stümpfe, umgestürzte Fichte/Kiefer, Moos-Stamm, Äste, Wurzeln |
| 74–87 | Brushify | gemischt Nanite, bis 109 000 | ✔ Kiefern/Fichten + Holzstämme, passt zum Tal-Material |
| 88–92 | Kite Demo | kein Nanite, 3–4 LODs, bis 60 000 | ? Waldkiefer, schöne Optik, alt (UE4) |
| 93–106 | Ruined Crypt | halb Nanite, 4 LODs | ? Fotoscan-Bäume/Stümpfe, eher düster |
| 107–109 | LakeTown | klein, kein Nanite | ? nur Holzstücke |
| 110–114 | Modular Lost Ruins Kit | kein Nanite, 4 LODs | ? Wurzeln/Stämme aus dem Ruinen-Set |

### Stein und Erz (Reihen von oben)

| Nr | Pack | Leistung (gemessen) | Kurzurteil aus der Recherche |
|---|---|---|---|
| 1–14 | MGE Megascans Fels + Kohle | Nanite, 4–6 LODs, leicht | ✔✔ Granit, Findling, Moos-Steine, **zwei echte Kohlebrocken** |
| 15–31 | MAE Oak Forest Felsen | Nanite teils, 3–5 LODs, sehr leicht | ✔✔ mittlere/kleine Felsen mit eigener Kollision – ideal für Abbau-BPs |
| 32–61 | Ultimate Ship Package Felsen | **kein Nanite, nur 1 LOD**, bis 34 000 | ✔ Staffel groß/mittel/klein (Abbau-Stufen), für Foliage LODs nachrüsten |
| 62–90 | Modular Lost Ruins Kit Felsen | Nanite fast alle | ✔ großes Felsset klein bis groß |
| 91–123 | Brushify Felsen | kaum Nanite, 5–6 LODs, bis 149 000 | ✔ passt zum Tal-Material |
| 124–140 | Kite Demo Felsen/Klippen | kein Nanite | ? Klippen und Flussfelsen, alt |
| 141–144 | Ruined Crypt Steine | Nanite, klein | ? Bodensteine |
| 145–168 | Temples of Cambodia Steinquader | Nanite | ? Ersatz für Steinbruch-Teile (Quader) |

## 2. Nicht auf den Karten

- **Megaplants** (13 Laubarten im Lager): beste Optik, aber Skelett-Meshes mit experimentellem Plugin (Nanite-Foliage/Knochen-Wind) –
  nur auf einer Testfläche mit fps-Messung prüfen, nicht auf der Sichtungskarte.
- **Nanite Env Bundle 1** (Klippen): 8K-Texturen und über 1 Mio. Punkte je Fels – zu schwer für Abbau/Foliage.
- **Infinity Blade**: stilisiert. **Hyper Choppable Trees / Mineable Rocks**, **Leaf Tree Forest Biome**, **The Forest**, **Swamp**: ❌ Lizenz.
- **Artisan Tools Pack**: Erzbrocken/Klumpen/Barren – nur als Gegenstände nach dem Abbau, nicht als Fels.

## 3. Zum Holen im Epic-Launcher (S7even, ich darf nicht herunterladen)

Liegen in deiner Bibliothek, aber nicht auf der Platte. Erst prüfen, ob sie noch laden:
- **Stein/Erz:** Old Mine (Quixel – einziger realistischer Bergbau-Bestand mit Kohle), African Slate Quarry (Schiefer-Steinbruch), Nordic Coast
  und Iceland Collections (Megascans, Fab-Seite offline), Quarry Collections (roter Sandstein, nur umgefärbt).
- **Holz:** European Black Alder (Erle, leichter als Buche), Black Cherry Broken Trunks (verrottende Stammstücke), Norway Maple, Chopped Wood
  (Brennholz), Dead Pine (Megaplants).
Danach baue ich sie mit auf die Karten (neue Reihen, Nummern ändern sich).

## 4. Lücken (für Kauf- oder Selbstbau-Entscheidung)

- **Erzadern im Fels** (Kupfer, Eisen, Zinn, Gold): nirgends sauber lizenziert. Vorschlag: eigenes Adern-Material auf MAE- oder Ship-Felsen;
  Kauf-Kandidaten aus der Empfehlung vom 04.10. (Everflame Mineable Rocks, NV3D Metal Ores realistisch).
- **Kristalle**: nur stilisiert. **Abbau-Stufen** (Bruch-Zustände): keine – Ersatz = Staffel groß/mittel/klein der Ship-Felsen.
- **Stümpfe passend zur Baumart** (Buche, Erle, Hainbuche, Birke): fehlen – selbst schneiden (Rinde aus der Tree Bark Collection).
- **Baumarten**: keine Esche (gebraucht für den Stahl-Werkzeugstiel, Roadmap H), keine Linde, keine Weißtanne. **Brennholz-Scheite** kaum.
- Vorgemerkt fürs Kapitel (15.10., aus Kapitel Werkzeuge): Baum zittert/Blätter/Kerbe, Steinstaub, Funken bei Erz, Kadaver ohne Fell.

## 5. Leistungs-Hinweise für Foliage und Abbau-BP

- Foliage: Nanite-Modelle mit wenigen Dreiecken (MAE, MGE Fichte/Totholz, MGE Fels) sind die sicheren Kandidaten. Ship-Felsen haben nur 1 LOD
  und kein Nanite → vor Foliage-Einsatz Nanite einschalten oder LODs erzeugen.
- Abbau-BP: Felsen mit eigener Kollision (MAE) bevorzugen; Bäume mit getrenntem Stamm (Project-Nature-Fichte) erleichtern das Fällen.
- European Beech: Texturen beim Übernehmen nach Ash auf 4K begrenzen, sonst Speicher.
- Alle Leistungsangaben der Recherche-Dateien sind Verkäufertext; gemessen sind nur die Werte in `ressourcen-sichtung-karten.md`.

## 6. Dateien

- `docs/reference/ressourcen-sichtung-fab.md` – Fab-/Cosmos-Bestand (40 Holz-, 36 Stein-Zeilen, Empfehlungen, Launcher-Hinweise)
- `docs/reference/ressourcen-sichtung-platte.md` – Festplatten + Lager (Fundorte, Größen, Lizenzen)
- `docs/reference/ressourcen-sichtung-karten.md` – alle Nummern beider Karten mit Leistungswerten
- Im Lager neu: `Content/Vendor/MedievalGameEnvironment` (14,4 GB) und `Content/Vendor/ModularLostRuinKit` (1,3 GB), aus Ash kopiert.
- Hinweis: `/Game/Brushify` in der Lager-Wurzel enthält nur Umleitungen (1,4 KB je Datei); die echten Modelle liegen unter `/Game/Vendor/Brushify`.

## 7. Zweite Runde (16.10. vormittags): weitere Vorschläge

Auftrag S7even: „Karten prüfen, mehr Vorschläge, als BP und Foliage geeignet, nach Leistung analysieren; Platten, Fab, Quixel, Megascans.“

### 7.1 Neu auf den Karten (hinten angehängt, alte Nummern bleiben)

| Reihe | Quelle | Was | Hinweis |
|---|---|---|---|
| NEU Post Apocalyptic District Bäume / Felsen | Platte F (UE 4.26), ins Lager kopiert `/Game/PostDistrict` | Kiefer, Fichte, Weide je klein/groß mit Billboard; Felsen klein 1–5, mittel 1–5, Geröll 1–3 | leicht, Staffel klein/mittel = Abbau-Stufen; **Lizenz ?** (game-asset-Link) |
| NEU Abandoned Hut Holz / Findlinge | Platte F (UE 5.3), ins Lager kopiert `/Game/SurvivalIsland01` | Stumpf, Stamm, 3 Äste, 3 Bäume (tropisch), 4 Findlinge | **Lizenz ?** |
| NEU Paragon Felsen | schon im Lager `/Game/Vendor/ParagonProps` (Epic, frei) | RockNordic 1–8 + klein + Ecke, Agelsjon-Felsen, Findling, Geröll (Scree) | Optik von 2016 prüfen |
| NEU MGE Felsvorsprünge / Asthaufen | schon im Lager (MGE) | SmallOutcrop, BigOutcrop, RockWall, BranchScatter | ✅ |

Die Karten zeigen jetzt zusätzlich je Modell: echtes Nanite-Netz, Kollision (ja/Netz/fehlt), Material-Plätze, größte Textur und ein
Foliage-Urteil – siehe `docs/reference/ressourcen-sichtung-karten.md`.

### 7.2 Kostenlos auf Fab – S7even müsste sie selbst einlösen und im Launcher ins Lager holen

| Holz | Stein |
|---|---|
| **Black Cherry Firewood Pieces 01** (Baldinoboy): 12 Scheite/Stapel, 4–6 LODs, Kollision – bestes Brennholz | **Environment – Rock Collection 04 (Free)** (Shadowmire): 7 Felsen, Nanite, Kollision |
| **Stump Scanned** (GreenBugGames): 10 Stümpfe, 3–4 LODs, Kollision | **Real Stones Pack 01**: 8 kleine Steine, 3 LODs, Kollision – kleine Abbau-Steine |
| Megascans gratis: Oak Tree Log, Old Wooden Log, Dead Tree, Nordic Forest Tree Fallen, Broken Stump, Burnt Firewood Pack, Wood/Tree Debris Pack | Megascans gratis: Mossy Rocks, Limestone Rubble, Rubble Pack, Nordic Forest Rock Small, Small Stones Pack |
| Megaplants Black Alder, Norway Maple Forest, Rowan Saplings (Eberesche) – Fällen mit Knochen-Wind ungeklärt | Free Limestone Rock Strata (Schichtfels, Steinbruch-Look), Dolomites Free Sample |

Achtung: Megascans, die in der Suche „0,00“ zeigen, sind oft nur „UEFN – Reference only“; für Unreal kostet ein Einzel-Asset 1,77–2,66 € (Personal).

### 7.3 Zum Kaufen (Preise 16.10., Personal-Lizenz, Oktober-Ausverkauf läuft)

| Lücke | Vorschlag | Preis |
|---|---|---|
| **Esche** | Dekogon Foliage VOL.28 – Ash Trees (10 Nanite + 10 Low-Poly, 4K) – Baumart vorher in der Galerie prüfen | 31,20 € |
| Esche: echter Stamm/Stumpf | Megascans Ash Tree Trunk ×2 (dazu Beech ×3, Alder) zum Zuschneiden als artgleiche Stümpfe | je 2,66 € |
| Buche + Eiche passend zu MAE Oak | **MAE Beech Forest** (8 Buchen, Totholz, 17 Felsen, LODs + Impostor, Kollision) | 31,20 € statt 62,41 € |
| Stümpfe | Broken Tree Stumps 01 (Baldinoboy, LOD0 bis LOD6 + Nanite + Kollision) | 1,60 € statt 5,34 € |
| **Erzadern** | Mineral & Ore Vein Materials (EL HASSAR): Gold/Kupfer/Eisen/Silber/Kohle/Quarz als Material, UE 5.8 – auf vorhandene Felsen legen | 8,90 € |
| **Bruchstufen** (Logik-Vorlage) | Shatter Stone: Metal Ores (NV3D): Chaos-Zerbrechen, Beute, Nachwachsen – Meshes gegen realistische tauschen | 22,28 € |
| Felsen unseres Waldes | Megascans-Reihe „Forest European Broadleaf“ Rock S/M/L, Cluster, Riverbed (Staffel = Abbau-Stufen) | je 2,66 € |
| Linde / Weißtanne | Tilia cordata (Nanite, ohne Wind) / PSG Abies alba (Nanite, Wind) | 26,74 € / 14,26 € |

### 7.4 Im Besitz, aber erst im Launcher zu holen (zusätzlich zu §3)

**Megascans – Forest Path** (31 Modelle: Waldboden, Wurzeln, Laub; LODs + Kollision; leicht), Megascans Fantasy Fort 1/2 und Chapel 1 (Inhalt unbekannt),
Datasmith Twinmotion Content (vage Chance auf Esche/Linde). **Megascans: Chopped Wood** (`MS_ChoppedWood`) bleibt der beste besessene Brennholz-Kandidat.

### 7.5 Geprüft und verworfen

Paragon/Electric Dreams-Bäume (tropisch), Procedural Nature Pack (Spline-BPs, keine Foliage), UMSP/SGK/BOQOLA (Low-Poly), PCGBiomeSample (Platzhalter),
Hyper-Packs und The Forest (❌ Lizenz), Megascans aus dem RPG-Tutorial (50–79 MB je Fels, zu schwer), PostApocalypticWorld414 (UE 4.14, alt).
Noch nicht geöffnet: `I:\UnrealAssets\Landscape\Island_1.rar` (Lizenz ?).
