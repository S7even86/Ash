# Abend 03.10.2026: Level weiterbauen

**Vorhaben (S7even):** Heute Abend baut S7even das Level weiter (Tal `L_AshValley`).

**Was er dafuer braucht**
- Mehr Ressourcen als nur Blueprints: Meshes, Foliage, Props aus den Paketen (siehe `docs/reference/asset-inventory.md`, `docs/reference/mesh-quellen*.md`).
- Materialien mit mehreren Layern (Landscape-Layer-Blend: Gras, Erde, Fels, Schnee, Pfad usw.), nicht nur Einzelmaterialien.
- Weiteres nach Bedarf waehrend des Bauens.

**Auftrag an Claude:** S7even gerne waehrend des Abends Fragen zur Levelgestaltung stellen (Gelaende, Wege, Siedlungen, Sichtachsen, Biome, Platzierung von Lagern/Ressourcen). Eine Frage nach der anderen, auf Deutsch.

**Entscheidungen 03.10. abends**
- Stimmung: mittelalterliche Kulturlandschaft (Felder, Wiesen, Dorf).
- Pflicht-Layer: Gras/Wiese, Acker/Feldboden, Feldweg/Trampelpfad, Kies/Fels/Pflaster.
- Ziel: Brushify-artiges Auto-Material (automatisch nach Neigung, Hoehe, Weltposition). Brushify nur als Lernvorlage (Logik mit eigenen Nodes nachbauen, keine Dateien uebernehmen: Lizenz unbelegt, nicht in der Fab-Liste).
- Basis: MGE `Vendor/MedievalGameEnvironment/Materials/Landscape/M_Landscape_Master` (Layer Dirt, Fields, ForestGround, Grass, HeavyMud, Mud, PlowedGround, StonyGround; RVT, Pfuetzen, MF_SnowandRain; mischt nur von Hand gemalt). Slope-Vorlagen: Procedural Biomes (`I:\Import5_2\...\M_Northern`) und ModularLostRuinKit `M_Landscape`.
- Ablageort: `Ash/Environment/Materials/Landscape`: `M_AshLandscape_Auto` + Instanz `MI_AshLandscape_Valley`.
- Test zuerst auf `L_AshTests`; `L_AshValley` stellt S7even nach seinem OK selbst um.
- Offen: MW Landscape Auto Material (Fab-Besitz, nicht auf Platte) auf UE-5.8-Tauglichkeit pruefen; Procedural Biomes 5.8 aus Fab.

**Hinweise**
- Weather-Material-Funktion `MF_SnowandRain` steckt in den 8 Master-Materialien (`Tools/archiv-altes-ash/setup_weather_ground.py`). Neue Layer-Materialien muessen das ebenfalls bekommen, sonst bleiben sie bei Regen/Schnee trocken.
- Vendor-Dateien vor dem Bearbeiten sichern (nicht in Git).
- Nicht in `L_AshValley` eingreifen, solange S7even dort baut (Session „Fragen“ / Handarbeit).
- Content-Ordner nur nach Rueckfrage anfassen (agreed Struktur).

**Taldesign (Fragerunde 03.10. abends)**
- Flusstal, Variante A: Hauptfluss in grosser S-Kurve durch die Mitte, Haenge/Berge an den Raendern, Felder auf den Flaechen zwischen Kurven.
- Dorf auf einer Seite des Flusses (Skizze: oben rechts der Kurve).
- Querungen: Holzbruecke am Dorf, Steg/Trittsteine abseits (Wild-/Banditenpfade). Keine Furt.

**Entscheidung Material (03.10. spaet): S7even kauft ein Brushify-Pack** (Landscape Auto Material, 11 Layer, gute Texturen). Das ersetzt den Eigenbau auf MGE-Basis als Hauptweg; der Plan `docs/archiv/vor-umps/superpowers/plans/2026-10-03-flusstal-wasser-material.md` Task 1-2 wird nach dem Kauf angepasst.
- Kauf ueber die eigene Fab-Bibliothek (dann ist die Lizenz belegt; danach Fab-Export aktualisieren und `docs/reference/lager-lizenzen.md` nachtragen).
- Pack zuerst ins Lager (`G:\AshLager`), nicht direkt nach Ash (Regel Spec v2 §3.1); Migration mit `lager_sort_pack.py` / `lager_deps.py` / `lager_migrate.py`.
- Bekannte Fallen: Acker- und Feldweg-Layer fehlen (muessen als eigene Layer ergaenzt werden, z. B. aus MGE `ML_PlowedGround`/`ML_Dirt`); `MF_SnowandRain` einbauen (`setup_weather_ground.py`); Nanite-Displacement braucht ini-Eintraege (`r.Nanite.AllowTesselation=1`, `r.Nanite.Tesselation=1`); Edit Layers bei Landscape-Erstellung aktivieren; gemeldeter RVT-Fehler (Landscape flach) in UE 5.5, unter 5.8 ungeprueft; Procedural Grass ist performancehungrig.
- Brushify-Materialien bringen Foliage direkt mit (prozedurales Gras/Felsen ueber Landscape Grass Output). Folgen: Gras ist reine Deko (nicht erntbar, keine ESRPG-Foliage-Types); Gras-Materialien brauchen ebenfalls `MF_SnowandRain`; Performance im Lager messen (Layer `RemoveProcedural` zum Ausblenden); Ressourcen-Pflanzen (Beere, Kraeuter, Moos) bleiben weiter eigene Foliage-Types nach der 3-Asset-Regel.

**Prüfung im Lager (04.10.)**
- Brushify Fantasy Pack: Demo-Karte `Brushify/Maps/Fantasy` lädt unter UE 5.8 ohne Fehler, Optik gut (S7even). Offen: Neigungs-Mischung, Leistung des Procedural Grass, Auswahl aus `DesignPacks/Fantasy`, Inhalt `DesignPacks/Medieval`.
- Megaplants-Bäume (04.10.): Material da, Wind geht, Optik gut (S7even).
- Rossi Medieval Village (04.10.): echte Häuser (Levels/Blueprints) aus der Nähe sauber, keine Stacheln (S7even).
- Modular Medieval Town WI (04.10.): Demo `Medieval_Daytime` lädt ohne Fehler, Innenräume gut (S7even).
- Windmills (Countryside Windmills & Barns, 04.10.): Demo lädt ohne Fehler, passt gut zum ärmlichen Stil (S7even).
- Watermills (04.10.): SampleScene lädt ohne Fehler, Mühlrad dreht sich, passt gut (S7even).
- UltimateFarming (04.10.): Showcase lädt ohne Fehler, passt sehr gut für Farming (S7even).
- **Auswertung abgeschlossen** – alle Packs geprüft.
- Megaplants im Lager ohne Material (04.10.) – GELÖST, Plugin an, Bäume haben Material: Ursache = Grundmaterial `MA_Foliage_Trees` liegt im experimentellen Engine-Plugin **Procedural Vegetation Editor** (`/ProceduralVegetationEditor/SampleAssets/...`), das im Lager aus war. Plugin einschalten (zieht Dataflow, PCG, DynamicWind, GeometryScripting nach). Gilt später auch für Ash; Packaging mit dem experimentellen Plugin vor der Migration prüfen.
- Rossi „stachelige Häuser“ (04.10.): `BP_Village_001/002` sind Hintergrund-Silhouetten fürs Fernbild – Mesh `SM_Background_village_00x` ist ein Mini-Modell (ca. 2 m, 256 Dreiecke), im BP auf 19-fach skaliert (Block 36 × 42 × 16 m). Das Nanite-Displacement der Materialien (8 cm) wird mitskaliert → ca. 1,5 m Stacheln, sichtbar seit `r.Nanite.AllowTessellation=1` (Lager-ini 03.10. 23:10). Kein 5.8-Fehler: diese BPs nicht als Dorfhäuser nutzen; echte Häuser = Rossi-Bauteile / `MedievalVillage/Levels/Blueprints`.
- **Entscheidung 04.10. (S7even): Häuser im Tal aus `Medieval Houses Modular Vol 2`** (GameAssetFactory, ✅ P/Pro/UEM, Lager `Medieval_Environment/Medieval_Houses_Vol2`) – wirken ärmlicher als Rossi und passen damit besser zum Bauerndorf. 209 Module + 16 Fertighäuser (Fertighäuser nur mit Nanite), dazu Brücken, Unterstand, Holzsteg. Innenräume weiter aus Modular Medieval Town WI. Rossi bleibt im Lager für später (P1: Stadt, Gutshof, Burgumfeld), nicht in den Slice.

**Brushify-Auswahl (Gruppenfragen 04.10.)**
- Gruppe 1 Boden: **das ganze Landschaftsmaterial komplett** (alle Layer, inkl. Grass Types, prozedurale Gras-/Blumen-/Fels-Meshes, Layer-Infos, Presets, Decals, Funktionen, Wind) – S7even: „was anderes macht keinen Sinn“. Acker- und Feldweg-Layer + `MF_SnowandRain` kommen zusätzlich.
- Gruppe 2 Fantasy-Bauten: **alle** (Fort/Palisade 1,6 GB, Zelte 2,5 GB, Holzhäuser inkl. zerstört/Ruine/Windmühle 1,1 GB, Anbauten 35 MB).
- Gruppe 3 Fantasy-Props: **alle** (Lager & Handwerk, Haushalt & Vorrat, Dorf & Wege, Waffen & Training – Waffen/Schild nur Deko).
- Gruppe 4 Natur-Meshes: **alle** (Klippen 4,5 GB, Bodenfelsen 670 MB, Nadelbäume Kiefer/Fichte 140 MB, Büsche 19 MB).
- Gruppe 5 Umgebung: **Ferne Berge (900 MB), Wege (840 MB), Alpha-Pinsel (135 MB)**. Nicht: Himmel/Wolken/Nebel (Konflikt mit Ash-Wetter), Filmkorn. Meerwasser: Frage nach Wasser für den Fluss offen.
- Wasser für den Fluss (04.10.): Brushify hat nur einen Meeres-Shader (`Materials/Water/Ocean`, flache Ebene ohne Fließrichtung) → nicht nehmen. Fluss bleibt wie im Plan `2026-10-03-flusstal-wasser-material.md` beim Engine-Water-Plugin (`WaterBodyRiver` entlang Spline, `Water_Material_River`), Schwimmen über ESRPG-PhysicsVolume. `DesignPacks/MasterMaterial` wird von den Fantasy-Bauten gebraucht (Fort-Materialien verweisen darauf) und kommt bei der Migration automatisch mit.
- `DesignPacks/Medieval` (1,5 GB): kam mit dem Fantasy-Pack-Download (gleicher Lauf 03.10. 22:05), Fort-Materialien des Fantasy Packs (`MI_RoofTiles`, `MI_Stone`, `MI_StoneWall`, `MI_DebrisRock`, `MI_MossStone`) verweisen darauf → Teil des gekauften Downloads, durch den Kauf gedeckt (meine Annahme „anderes Pack, Lizenz unklar“ war falsch).
- Gruppe 6 `DesignPacks/Medieval`: **nützliche Teile** (Brücke, Zugbrücke, Karren, Fence Creator, Kerzen, Regal, Tisch) + automatisch die Fort-Texturen; Demo-Karte samt Kulissen-Bäumen/-Bergen bleibt im Lager.
