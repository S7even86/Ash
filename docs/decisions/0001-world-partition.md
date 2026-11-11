# Entscheidung 0001: World Partition für Ash

Datum: 2026-09-27 · Status: **entschieden** · Bezug: Spec Abschnitt 4.4 und 7, Plan Task 5

## Entscheidung: World Partition

`L_AshValley` und alle künftigen Karten werden als World-Partition-Karten angelegt. ESRPGs Speichersystem bleibt zunächst unverändert.

## Belege aus dem Spike (Task 5)

**Konvertierung** (`WorldPartitionConvertCommandlet` auf einer Kopie von `Demo_Singleplayer` → `/Game/Ash/Spike/Demo_WP`):
- Dauer 5:04 min, keine Fehler außer Landschafts-Textur-Warnungen („contains no miplevels“, stammen aus der ESRPG-Landschaft, harmlos).
- Karte 9,6 MB → 0,3 MB; 807 externe Actor-Dateien (`__ExternalActors__`), HLOD-Layer `Demo_WP_HLODLayer_Instanced/Merged`, Foliage in Zellen aufgeteilt (Grid 12.800 cm).
- Original: 773 Actors. Konvertiert im Editor sichtbar: 245 (nur nicht-räumlich geladene: Items, Spawnpunkte, Container, Campfire, Landschaft); räumlich geladene Meshes/Emitter/Sounds sind im Editor entladen. In PIE war die Welt laut Tester vollständig, keine Löcher.

**Speichersystem:**
- `BP_SaveLibrary.FindAllSaveActors` = `GetAllActorsWithInterface(BPI_SaveData)`, also nur geladene Actors. `SaveLevelData`/`LoadLevelData` (BP_GameInstance) laufen darüber.
- Test: Item A am Spawn abgelegt, ca. 300 m entfernt Item B abgelegt, dort gespeichert (`wp.sav`), Spiel neu gestartet, geladen (Eintrag → Load → Yes; `LogLoad: LoadMap: /Game/Ash/Spike/Demo_WP`). **Beide Items waren nach dem Laden vorhanden.** Keine `LoadData_BPI`-Meldungen auf der WP-Karte (auf `Demo_Multiplayer` gab es sie).
- Erklärung: ESRPG-Actors mit Speicher-Interface (`BP_Item_C`, Spawnpunkte, Container, Bauwerke) sind nach der Konvertierung nicht räumlich geladen bzw. zur Laufzeit gespawnt und damit immer auffindbar.

## Regeln, die daraus folgen
1. Jeder neue Actor mit `BPI_SaveData` (Ressourcen, Container, Bauteile, NPC-Zustände) wird **nicht räumlich geladen** (`Is Spatially Loaded = false`) oder als zur Laufzeit gespawnter Actor geführt. Sonst fehlt er beim Speichern, wenn seine Zelle entladen ist.
2. Rein visuelle Actors (Meshes, Foliage, Sounds, Decals) bleiben räumlich geladen; sie tragen keinen Spielzustand.
3. Wird die Menge nicht-räumlicher Speicher-Actors groß (Richtwert > 2.000), wird das Speichersystem auf Zellen-basiertes Speichern umgebaut (eigene Aufgabe, nach dem Slice).
4. Task 6 dupliziert die **WP-Variante** der Quixel-Dorfkarte (`MedievalVillage_P_WP`).

## Offene Punkte
- `LoadData_BPI`-Meldungen auf `Demo_Multiplayer` (SpawnPoint, Spieler-Charakter) sind auf der WP-Karte nicht aufgetreten; Ursache dort noch offen, für Ash nicht blockierend.
- Laden aus dem Pausemenü ist bei ESRPG Einzelspieler (siehe `docs/archiv/vor-umps/tests/week-01-checkliste.md`); Koop-Laden für Ash in Woche 11.
- Abgelegte Items: Beim ersten Test (Demo_Multiplayer) war ein abgelegter Trank nach dem Laden weg; auf `Demo_WP` blieben abgelegte Items erhalten. Vermutlich war der Trank nach dem Speichern abgelegt worden. Beobachten.
