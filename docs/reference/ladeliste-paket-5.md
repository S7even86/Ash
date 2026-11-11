# Ladeliste Paket 5 (Überleben-Content): Meshes aus der Fab-Bibliothek

Stand 2026-09-29. Für Plan v2 Teil 1, Task 5 (Ressourcen, Zerlegen, Rezepte, Kleidung, Schlafrolle). Quelle der Bewertungen: `docs/reference/mesh-quellen.md`. Alles ✅ in der Fab-Bibliothek; nichts zu kaufen.

**Was NICHT geladen werden muss (liegt schon im Projekt, `Content/Vendor/MedievalGameEnvironment`):** Fichten (`ThirdParty/PN_interactiveSpruceForest`, Slice-Baumart 1), Kräuter (`Megascans/3D_Plants`: Crownbeard, WhiteEverlasting, LeafyDandelions), Felsen (Megascans IcelandicBoulder, MossyRocks, GraniteRockAssembly), Werkzeug-Props (BlacksmithHammer, Axe, OldShovel, Tongs, Anvil), Fässer/Kisten/Truhe, Kerzen/Laternen, Stoffstreifen/Seile (für die Schlafrolle).

## 1. Pflicht (8 Pakete, Reihenfolge = Nutzen für Task 5)

| # | Paket (Fab-Titel exakt) | Version | Wofür in Task 5 | Was übernehmen | Beim Import |
|---|---|---|---|---|---|
| 1 | `Free Fantasy Weapon Sample Pack` | 5.8 ✓ | Rezepte: Schwert, Axt, Speer, Dolch = Messer (Zerlegen), Schild (Paket 7) | ganzes Paket (30 Meshes, 500–1 200 Tris, 2K/4K) | 4K-Cap; Kollision ist dabei |
| 2 | `MAE Oak Forest` | 5.7 → 5.8 | Baumart 2 (Eiche → `BP_AshTree_Oak`) | 3–5 Eichen-Varianten + Setzlinge; **nicht** alle 217 Texturen – nur die der gewählten Bäume | Texturen auf 2K für Rinde/Blätter, LODs + Impostor behalten, **kein Nanite** auf Bäumen |
| 3 | `Temperate Vegetation: Wild Berries` | 5.4 → 5.8 | Beeren-Sammelstelle (`BP_AshCollectable_Berry`) | 1 Beerenart (8 Pflanzen, LODs) | 4K-Cap, LODs behalten |
| 4 | `Modular Lost Ruins Kit` | 5.8 ✓ | Felsen für Kupfer-Erz (`BP_AshMine_Copper`), später Ruine (Paket 11) | Felsen-Ordner jetzt, Rest bleibt für Paket 11 im Vendor-Ordner | Import-Dialog „Don't Import“ für Quelldateien; Nanite auf Felsen an |
| 5 | `Food Pack 01` | 5.3 → 5.8 | Pickups: rohes/gekochtes Fleisch, Beeren, Brot, Krug (Rezept-Ergebnisse) | ganzes Paket (111 Meshes, LOD1+2, 2K) | – |
| 6 | `Craft Resources Icons` | 5.4 → 5.8 | Item-Icons für ~25 neue Zeilen in `DT_Items` (Holz, Erz, Kräuter, Verband, Trank …) | ganzes Paket (nur Texturen) | Texture Group UI, sRGB an |
| 7 | `Fantasy Interior Environment` | 5.8 ✓ | Schlafrolle/Decke (`BP_AshBedroll`-Mesh), Mörser, Werkbank-Optik, Kessel (Paket 8: Möbel) | Betten/Decken, Mörser, Tische, Kisten; Rest bleibt für Paket 8 | 1K/2K, sehr leicht |
| 8 | `Basic Pickaxe` | ? (im Launcher prüfen) | Spitzhacke (Rezept) mit 4 LODs, 510 Tris | 1 Mesh | Lizenz „Personal“ → Release-Liste |

## 2. Optional (wenn Zeit bleibt; sonst Paket 7/8)

| Paket | Version | Wofür |
|---|---|---|
| `ROG Modular Medieval Accessories and Robes` | 5.8 ✓ | Kleidung Leinen/Wolle/Leder als sichtbare Meshes – **im Slice erst als Icon + Isolationswert** (Task 5), sichtbar am MetaHuman erst mit Skin-Transfer (Paket 7/12) |
| `Ultimate Farming` | 5.8 ✓, Nanite | Körbe, Zäune, Ernte-Props, Werkzeuge in Nanite; 366 Meshes, 4K → nur gezielt einzelne Meshes |
| `temperate Vegetation: Meadow Flowers` | 5.4 | weitere Kräuter (96 Typen), falls die drei MGE-Pflanzen optisch nicht reichen |

## 3. Ablauf pro Paket (S7even lädt, Claude verschiebt und verdrahtet)

1. **Epic Games Launcher** → *Unreal Engine* → *Bibliothek* → Reiter *Fab-Bibliothek* → Paket suchen.
2. **Add to Project**: Bei 5.8 ✓ erscheint `Ash` direkt. Bei älterer Version (5.3/5.4/5.7): Häkchen **„Show all projects“** setzen, `Ash` wählen, Versionswarnung mit *Add* bestätigen (reine Content-Pakete funktionieren in 5.8; der Editor speichert sie beim ersten Speichern neu). Ist *Add to Project* ausgegraut: *Create Project* mit 5.8 in `G:\Game\Spike\Import58` und mir Bescheid sagen.
3. Das Paket landet unter `Ash/Content/<Paketordner>/`. **Nicht selbst verschieben.** Claude verschiebt es per `Tools/archiv-altes-ash/move_content.py`-Aufruf nach `/Game/Vendor/<Paketordner>/` und trägt den `[CoreRedirects]`-Eintrag in `DefaultEngine.ini` ein (gleiches Verfahren wie beim Quixel-Umzug), dann `.gitignore`-Muster `Ash/Content/Vendor/<Paketordner>/` (Fab-Inhalte werden nicht versioniert).
4. Claude prüft im Log „Failed to load“, setzt Nanite/LODs/4K-Cap wie in der Tabelle (Python über `ue_remote.py`, Editor offen) und trägt Paket + Version in `docs/reference/asset-inventory.md` §9 ein.
5. Erst danach entstehen die Kind-Blueprints aus Task 5 (`BP_AshTree_Oak`, `BP_AshMine_Copper`, `BP_AshCollectable_*`, `BP_AshBedroll`) mit Verweisen auf `/Game/Vendor/...`.

**Reihenfolge und Zeit:** Pakete 1–8 in einer Sitzung (Downloads zusammen ca. 6–8 GB, MAE Oak allein ~3 GB); Claude-Nacharbeit ca. 1 Stunde. Vor dem Start: Editor gespeichert, Commit der anderen Sitzung abgeschlossen (die Ladeliste ist für die ausführende Sitzung gedacht).

## 4. Was Task 5 danach noch selbst baut (kein Fab)
- Kupfer-Material auf dem Lost-Ruins-Fels (Emissive-Adern, spätere Mana-Sicht).
- Schlafrolle: Decke aus Fantasy Interior + MGE-Seil kombiniert, oder MGE `SK_ClothStripA` als Hülle.
- Icons, die im Icons-Paket fehlen (Schlafrolle, Kleidung): mit `IconMakerV2`-Ansatz aus dem alten Repo (eigene Icons ✅) oder Render-Target im Editor.
- Kleidung im Slice: Tabellenzeilen mit Isolation + Icon; sichtbare Meshes erst später.

## 5. Stand 2026-09-30: alle 8 Pflichtpakete geladen (S7even)

Liegen im Content-Wurzelordner, **noch nicht nach `Vendor/` verschoben**, per `.gitignore` ausgeschlossen (zusammen ≈ 12 GB):

| Paket | Ordner unter `Ash/Content/` | Assets | Größe |
|---|---|---|---|
| Free Fantasy Weapon Sample Pack | `Weapon_Pack/` | 155 | 1,2 GB |
| MAE Oak Forest | `MAEOakForest/` | 482 | 4,5 GB |
| Temperate Vegetation: Wild Berries | `PN_WildBerries/` | 153 | 635 MB |
| Modular Lost Ruins Kit | `ModularLostRuinKit/` | 356 | 1,4 GB |
| Food Pack 01 | `Food_Pack_01/` | 348 | 885 MB |
| Craft Resources Icons | `CraftResourcesIcons/` | 432 | 83 MB |
| Fantasy Interior Environment | `FantasyInterior01/` | 852 | 3,4 GB |
| Basic Pickaxe | `BasicPickaxe/` | 7 | 11 MB |

Offen für die ausführende Sitzung (Task 5, Schritt 0):
1. Editor-Rename je Ordner nach `/Game/Vendor/<Ordner>/` (keine WP-Karten enthalten → `rename_directory` reicht), `[CoreRedirects]`-Zeile je Ordner in `DefaultEngine.ini`, Redirectors fixen, Log auf „Failed to load“ prüfen.
2. MAE Oak: nur 3–5 Eichen behalten? (4,5 GB; ungenutzte Varianten können im Vendor-Ordner bleiben, kosten nur Platte) – Texturen der genutzten Bäume auf 2K.
3. 4K-Cap, Nanite auf Lost-Ruins-Felsen und Interior-Props, LODs der Beeren/Eichen prüfen; Kollision prüfen.
4. Launcher-Befund: „Zum Projekt hinzufügen“ listet Ash nur, wenn `CreatedProjectPaths=G:/Game` in `%LOCALAPPDATA%\EpicGamesLauncher\Saved\Config\WindowsEditor\GameUserSettings.ini` steht (oder über das Fab-Fenster im Editor).
5. `Ash/MAEOakForest.png` (Paket-Vorschaubild im Projektordner) kann gelöscht werden.
6. Eintrag in `docs/reference/asset-inventory.md` §9 (Paket, Version, Ordner).

## 6. Stand 2026-09-30, später: Umzug nach `Vendor/` erledigt

- Alle 8 Ordner liegen unter `Ash/Content/Vendor/<Ordner>/` (Datei-Umzug bei geschlossenem Editor, 8 `[CoreRedirects]`-Zeilen in `DefaultEngine.ini`, wie beim MGE-Umzug; kein Editor-Rename nötig, weil noch nichts im Projekt auf die Pakete verwies). Prüfung `Tools/archiv-altes-ash/check_vendor_packs.py`: **VENDOR CHECK PASSED** (Asset-Zahlen je Paket, nichts mehr unter den alten Pfaden, Stichprobe Blueprints + Meshes lädt mit Materialien). Food Pack hat 347 Assets (die 348. Datei ist ein leerer Hersteller-Redirector).
- Erledigt aus §5: Punkt 1 (Umzug), Punkt 6 (Inventar, Abschnitt „Fab-Pakete im Projekt“). `Ash/MAEOakForest.png` ist per `.gitignore` ausgeblendet (Löschen: S7even).
- Weiter offen: Punkt 2/3 (Textur-Obergrenzen, Nanite/LODs, Kollision – jeweils beim ersten Einsatz eines Meshes), Mesh-Tausch in den Ernte-Blueprints (Eiche, Beeren), Icons, Schlafrolle, Spitzhacke.
