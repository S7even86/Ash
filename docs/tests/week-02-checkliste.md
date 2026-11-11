# Woche 2: Tal-Karte im Koop (2 Fenster, L_AshValley)

Plan v2 Teil 1, Task 1. Ausgefüllt von S7even (Spielen) und Claude (Log).

- [x] FPS Dorfplatz: VSM aus **50** / VSM an **50 (Sichtmessung, vermutlich vor Shader-Aktivierung)** (Ziel ≥ 60 → nicht erreicht, VSM bleibt aus)
- [x] Beide Spieler spawnen frei auf dem Dorfplatz
- [x] Beide sehen Nanite-Gebäude und Wald ohne Löcher (World Partition streamt)
- [x] Spieler 1 fällt einen Baum, Spieler 2 sieht Holz droppen
- [x] Spieler 2 baut ein Fundament (auf freier Wiese; im Dorf/auf Pflaster verbietet ESRPG das Bauen)
- [x] Speichern, PIE neu, laden: Fundament da
- [x] Output Log ohne rote Fehler (Claude): nur die erwarteten Verbindungsabbrüche von Spieler 2 beim Laden aus dem Pausemenü (bekannt, Paket 8)

## Befunde
- **FPS (28.09.):** PIE im Editor, 1 Spieler, 3440×1440, RTX 5080. FPS-Chart mit Editor im Vordergrund: 50,2 FPS, GPU 12,9 ms, Render-Thread 9,5 ms, Game-Thread 14,8 ms (Game-Thread ist der längste Posten). Vergleich VSM aus/an unter gleichen (gedrosselten) Bedingungen: GPU 19,4 → 36,7 ms, VSM kostet also deutlich. Entscheidung nach Plan: `r.Shadow.Virtual.Enable=0` bleibt. Messung ohne Editor (Standalone/Paket) und Optimierung → Paket 14 (Politur; bis 06.10. Paket 13).
- Messhinweis: Der Editor drosselt sich auf ~3 FPS, wenn sein Fenster nicht im Vordergrund ist („Use Less CPU when in Background“). Automatische Messungen nur mit Editor im Vordergrund.
- Umzug: L_AshValley neu aus der vollständigen Quixel-Karte (6.964 Actors), 0 Fehler im PIE-Log (2 Spieler). 39 kopierte HLOD-Actors zeigen noch auf die Quixel-Karte → HLOD-Neubau offen.
- Bekannt: `M_VolumetricCloud_Profile_ParamColl` (Quixel) kompiliert unter 5.8 nicht (seit 27.09., nicht vom Umzug) → Paket 6. `/Engine/EngineMeshes/Humanoid` fehlt (ESRPG unter 5.8) → Paket 4 Spike D.
- **Level-Gestaltung S7even (28.09.):** 197 BlockingVolumes und 179 Blockout-Würfel des Quixel-Demos gelöscht (sie begrenzten den Demo-Laufweg; die Palmen waren nicht erreichbar), einzelne Objekte verschoben. Karte danach 6.602 Actor-Dateien.
- **Startinventar:** ESRPG vergibt Startgegenstände und Start-Rezepte nur über Hauptmenü → Neues Spiel (`MakeStartingPlayerData_BPI` setzt die Kennzeichen); beim direkten PIE-Start ist das Inventar leer. Lösung für Tests: zwei Kisten `Ash_Dev_TestKiste_Material` (Debug_CraftingLoot) und `Ash_Dev_TestKiste_Werkzeug` (Debug_CommonItems) hinter den Startpunkten (`Tools/archiv-altes-ash/place_test_chests.py`). **Vor dem Release entfernen.**
- **Bauen auf World Partition:** ESRPG erkennt Boden nur an der Klasse `Landscape` oder am Tag `IsLandscape` (`BP_BuildingSystemLibrary.ActorIsLandscape`); die WP-Landschaft besteht aus `LandscapeStreamingProxy`-Actors. Lösung ohne ESRPG-Änderung: Tag `IsLandscape` + „Generate Overlap Events“ auf allen 5 Landschafts-Actors (`Tools/archiv-altes-ash/fix_landscape_overlap.py`). Nachweis live: `CheckSupport` false → true. Diagnose-Skript: `Tools/archiv-altes-ash/diag_building.py`.
- **Bau-Vorschau** bleibt dunkel, auch wenn Bauen erlaubt ist (`MI_Can_Build` wirkt unter der Quixel-Beleuchtung schwarz) → Paket 8.
- **Quixel-Krähen** zerstören sich unter dem ESRPG-GameMode („Invalid game mode, destroying crow“, 182 Log-Zeilen) → Tiere in Paket 7, Aufräumen in Paket 14 (Politur).
- **Offen:** 39 kopierte HLOD-Actors zeigen auf Actors der Quixel-Karte → HLOD-Neubau für L_AshValley (Commandlet `WorldPartitionBuilderCommandlet -Builder=WorldPartitionHLODsBuilder`, Editor geschlossen). `BP_GameInstance.SingleplayerStartLevel/MultiplayerStartLevel` zeigen noch auf die ESRPG-Demos (relevant für Start über das Hauptmenü).
- **Kollision Quixel-Meshes (Befund S7even 28.09.: Holz fällt durch `SM_JapaneseShrineStoneFloor*`):** 238 von 303 physik-blockierenden Quixel-Meshes in L_AshValley haben keine einfache Kollision (≈ 4.000 Platzierungen: Wege, Geländefelsen, Mauern, Treppen, Böden, Fässer, Zäune, Pfosten, Seile …). Simulierte Physik (fallende Items) und vermutlich die Charakterbewegung ignorieren sie. Lösung „Use Complex Collision As Simple“ per Skript (Vendor-Inhalte sind nicht im Repo → reproduzierbar halten), Kleinkram (Seile, Haken, Äste, Moos) ausnehmen. **Entscheidung S7even: in Paket 5 umsetzen.** Prüfskript: Audit wie in dieser Sitzung (Meshes mit `get_simple_collision_count == 0` und Kollisionskomplexität ≠ ComplexAsSimple).
