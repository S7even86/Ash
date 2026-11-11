# Brushify-Fantasy-Karte wird das Tal (Spec, 04.10.2026)

## Ziel und Entscheidungen (S7even, 04.10. abends)
- Die Brushify-Demokarte `Vendor/Brushify/Maps/Fantasy/Fantasy` (Lager) wird unser Tal: **erst einmal komplett so, wie sie ist**
  (Gelände, Klippen, Bewuchs, Demo-Dorf, Deko). Unsere Inhalte kommen danach Schritt für Schritt dazu.
- **Schritt 1 = spielbar:** Startpunkt, Ash-Spielmodus, Ich-Sicht, Wetter, Tag/Nacht, Hunger/Durst/Temperatur, so wie im bisherigen Tal.
- **Altes Tal** wird archiviert: `/Game/Ash/Dev/Maps/L_AshValley_Alt` (bleibt ladbar, dient als Teile-Lager).
  Die Brushify-Karte bekommt den Pfad **`/Game/Ash/World/Maps/L_AshValley`**.
- **Grenzen am Kartenrand setzt S7even selbst**, sie sind nicht Teil dieser Arbeit.
- Technischer Weg: Karte nach Ash kopieren und in **World Partition umwandeln** (gewählt gegenüber Einzeldatei und Nur-Gelände-Übernahme).

## Fakten zur Karte (gelesen 04.10., headless im Lager)
- Landschaft 2.040 x 2.040 m (Mitte X/Y 1.020/1.020 m), 228 m Höhenunterschied, Material `MaterialOverrides/MI_Landscape_2041`.
- 3.387 Actors: 3.098 StaticMeshActor, 189 ProceduralFoliageBlockingVolume, 14 ProceduralFoliageVolume, 19 Niagara, 14 Zaun-, 9 Planken-BPs,
  Laternen, Karren, Windmühlen-Flügel, 7 Kameras, 1 PlayerStart, 1 DirectionalLight, 1 SkyLight, 1 ExponentialHeightFog, 1 PostProcessVolume.
- 87.383 Foliage-Instanzen (Deko, noch nicht fällbar). Keine World Partition (eine 76-MB-Datei).
- 237 Verweise, alle auf `/Game/Vendor/Brushify`. In Ash fehlen nur die Karte selbst und `MaterialOverrides/MI_Landscape`.

## Ablauf
1. **Kopieren (Lager → Ash):** `Fantasy.umap` und `MaterialOverrides/MI_Landscape` per Datei-Kopie nach
   `Ash/Content/Vendor/Brushify/Maps/Fantasy/` (gleicher Pfad wie im Lager, damit keine Verweise brechen). Danach Verweis-Prüfung auf Dateiebene.
2. **Altes Tal archivieren:** `L_AshValley` → `/Game/Ash/Dev/Maps/L_AshValley_Alt` mit `WorldPartitionRenameDuplicateBuilder -Rename`
   (headless, Ash geschlossen, wie am 04.10. beim Umzug `L_AshValley_Neu2` → `L_AshValley`).
3. **Umwandeln:** `Fantasy` mit `WorldPartitionConvertCommandlet` in eine World-Partition-Karte umwandeln und als
   `/Game/Ash/World/Maps/L_AshValley` ablegen (Ausgabe des Commandlets per RenameDuplicate an den Zielpfad). Die Quellkarte `Fantasy` bleibt unverändert.
4. **Systeme einbauen** (neues Skript `Tools/archiv-altes-ash/setup_brushify_valley.py`, Editor offen, mehrfach ausführbar, Ordner `Ash/System`, `Ash/Start`):
   - Himmel und Wetter wie im alten Tal: `BP_AshDVS` + `BP_AshSkyDriver_DVS` (Einstellungen aus `L_AshValley_Alt` übernommen), Wind, falls dort vorhanden.
   - Demo-Licht, das mit DVS kollidiert, entfernen: DirectionalLight, SkyLight, ExponentialHeightFog. Den **Demo-PostProcessVolume behalten**
     (er trägt den Look). Unsere alte Nachbearbeitung wird nur übernommen, wenn der Bildvergleich sie braucht.
   - Ash-Spielmodus `BP_AshGameMode` in den World Settings.
   - 2 PlayerStarts am Demo-PlayerStart (3 m links/rechts, gleiche Blickrichtung, nicht räumlich geladen).
   - `NavMeshBoundsVolume` über die Landschaft (für KI und Spawnpunkte), `BP_MapSelectionVolume` (Karte), `BP_LevelUpdater` (Quests).
   - Die 7 Demo-Kameras bleiben.
5. **Werkzeuge absichern:** Alle Skripte mit Koordinaten des alten Tals (`populate_new_valley.py`, `place_valley_*.py`, `plant_valley_forests.py`,
   `scatter_valley_ground.py`, `dress_valley_brushify.py`, `place_grass_tufts.py`, `place_reeds.py`, `build_water_volumes.py` u. a.) zeigen auf
   `L_AshValley_Alt` oder brechen auf der neuen Karte ab. So kann kein altes Skript Dorf, Wege oder Wasser in die Brushify-Karte setzen.
   Prüfungen, die Tal-Inhalte erwarten (Ressourcen, Bäume, Banditenlager, Wasser), laufen auf `L_AshValley_Alt`, bis die Inhalte neu gebaut sind.
6. **Startkarte:** `GameDefaultMap`/`EditorStartupMap` zeigen schon auf `/Game/Ash/World/Maps/L_AshValley`, keine Änderung nötig (prüfen).

## Nicht in Schritt 1
- Fällbare Bäume, Ressourcen, Banditenlager, Wasser/Schwimmen, unsere Orte und Wege (spätere Schritte, je eigene Rückfrage).
- Grenzen am Rand (S7even).
- Optik-Änderungen an der Demo außer dem Licht-Tausch.

## Prüfung (Schritt 1 fertig, wenn alles grün ist)
- `check_valley_basics.py` auf der neuen Karte: PlayerStart ≥ 2, Navigation vorhanden, World Partition aktiv (ausgelagerte Actors gezählt).
- `check_valley_sky.py` auf der neuen Karte: Wettermanager, Himmelstreiber und DVS vorhanden, Sonne mittags oben, nachts unten (MGE-Tageszeit entfällt).
- Play-Prüfung: Spieler erscheint am Start auf dem Boden, Hunger/Durst/Temperatur laufen (`check_survival.py` auf der neuen Karte),
  Bildrate im Editor-Play am Start und im Dorf ≥ 35 fps.
- Bildvergleich: 3 Ansichten (Start, Dorf, Hang) mittags bei klarem Wetter neben den Demo-Bildern. Der Look muss erhalten bleiben.
- Altes Tal: `L_AshValley_Alt` lädt, und `check_valley_resources.py L_AshValley_Alt` ist weiter PASSED.

## Risiken
- **Umwandlung** (Procedural Foliage Volumes, 87.000 Instanzen): Das Commandlet kann einzelne Actor-Typen anders ablegen.
  Gegenmaßnahme: Zählung vorher/nachher (Actors je Klasse, Foliage-Instanzen) muss übereinstimmen.
- **Licht-Tausch ändert den Look:** Gegenmaßnahme Bildvergleich. Der Demo-PostProcess bleibt, und DVS-Werte (Sonnenstärke, Nebel) werden an die Demo angeglichen.
- **Andere Sessions** arbeiten in Ash: Commandlets brauchen Ash geschlossen. Vorher per Nachricht abstimmen.
- **Alte Skripte** könnten die neue Karte verändern: Absicherung nach Schritt 5 **vor** dem ersten Editor-Lauf auf der neuen Karte.
