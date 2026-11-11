# Neues Tal `L_AshValley` (Brushify, 2 × 2 km) – Design

Stand: 2026-10-04 · Entscheidungen von S7even im Chat „Kartenbau“ (Fragerunde 04.10.) · ersetzt die bisherige `L_AshValley` (MGE-Demokarte + Ash-Teile)

## 1. Ziel
Eine neue Hauptkarte nach dem Taldesign vom 03.10. (Flusstal Variante A), gebaut mit dem Brushify-Landschaftsmaterial und den am 04.10. migrierten Packs. Erfolgreich, wenn das Tal spielbar ist, alle Slice-Orte Platz haben und Wetter, Banditen, Ernten und Speichern dort wie bisher laufen.

## 2. Entscheidungen
| Thema | Entscheidung |
|---|---|
| Größe | Karte 2 × 2 km (Landschaft 2041 × 2041 Punkte, 1 m Abstand, Brushify-Preset `MI_Landscape_2041`). Spielbereich im Slice ca. 1,65 × 1,8 km, begrenzt durch Blocking Volumes; Rest = Bergkulisse, später freigebbar |
| Gelände | Weg A: Heightmap per Skript nach dem Lageplan (§3), Import in Ash; S7even formt danach mit Brushify-Pinseln nach |
| Name | Neue Karte `/Game/Ash/World/Maps/L_AshValley` (World Partition). Alte Karte → `/Game/Ash/Dev/Maps/L_AshValley_MGE` (Archiv, Dev wird nicht ausgeliefert). `EditorStartupMap`/`GameDefaultMap` bleiben unverändert gültig |
| Übernahme | System kopieren (Himmel/Wetter `BP_AshDVS` + `BP_AshSkyDriver_DVS`, Spielmodus `BP_AshGameMode` in den World Settings, Nachbearbeitung, Wind, Navigation, RVT-Volumen – auf 2 km angepasst). Startbereich-Ressourcen und Banditenlager **neu** an den Plan-Plätzen. Testkisten/Kadaver nicht |
| Fluss | Optik sofort (Water-Plugin `WaterBodyRiver` entlang der Rinne); Schwimmen/Tauchen/Trinken aus dem Wasser-Plan (`docs/archiv/vor-umps/superpowers/plans/2026-10-03-flusstal-wasser-material.md`, andere Sitzung) später |
| Material | Brushify `MI_Landscape_2041`; zusätzlich Layer **Acker** und **Feldweg** und Wetter-Funktion `MF_SnowandRain` (`Tools/archiv-altes-ash/setup_weather_ground.py`), zuerst im Lager getestet |
| Gefahr | Fluss = Grenze: Osten (Dorf, Höfe, Felder, Südostwald) tagsüber ruhig; Westen = Wildnis (Banditen, Kreaturen, Siedlung, Ruine). **Nachts streifen Wölfe aus dem Südostwald bis an die Höfe** |
| Start | Kurz vor dem Dorf an der Straße (ca. 350 m), Blick auf Wassermühle und Dorf; anfangs Ruhe |

## 3. Lageplan
Koordinaten in UE-Metern, Landschaft zentriert auf (0, 0): **+X = Norden, +Y = Osten**. Skizze: Chat 04.10. („ash_tal_lageplan_v2“).

| # | Ort | X | Y | Gelände |
|---|---|---|---|---|
| 1 | Dorf (Ostufer, Radius ca. 100 m) | 571 | 321 | flaches Plateau, leicht über Flussniveau |
| 2 | Holzbrücke am Dorf | 564 | 157 | Ufer beidseitig fest |
| 3 | Wassermühle (Ostufer, direkt am Wasser) | 321 | 426 | Ufer, ca. 15 m vom Flusslauf |
| 4 | Felder West + Windmühle | 339 | −89 | flach (< 8°) |
| 5 | Felder Süd + Hof | −400 | 107 | flach (< 8°) |
| 6 | Banditenlager | −521 | −600 | Anhöhe ca. +20 m, Waldrand, vom Dorf verdeckt |
| 7 | Steg / Trittsteine | −593 | −371 | flaches Ufer |
| 8 | Verlassene Siedlung | 36 | −614 | Westwald |
| 9 | Kreaturenlager | 357 | −757 | Westwald |
| 10 | Ruine mit Siegel | 707 | −607 | Hang zu den Bergen, ca. +40 m |
| 11 | Start (PlayerStart ×2) | 186 | 607 | an der Straße, flach |
| 12 | Teich | −71 | −482 | Westwald |
| – | Südostwald (Wölfe) | −650 | 643 | Wald |

- **Fluss:** S-Kurve von Nord nach Süd, ca. 10–15 m breit, Rinne ca. 2,5 m tief; Eintritt Nord bei Y ≈ −143, Austritt Süd bei Y ≈ 304. Kontrollpunkte im Skript (`Tools/archiv-altes-ash/make_valley_heightmap.py`).
- **Straße:** von Süden (Rand, Y ≈ 857) nach Norden zum Dorf, östlich am Fluss vorbei; Pfad von der Brücke nach Westen zu den Feldern West; Pfad vom Steg zum Banditenlager.
- **Höhen (Vorschlag):** Talboden ≈ 0 m, Hänge zum Rand, Berge 150–300 m. Spielbereich: X −950 … 836, Y −821 … 829.

## 4. Aufteilung
**Claude (Skripte, ohne Massen-Laden im offenen Editor – Lehre vom Absturz 04.10.):** Heightmap + Vorschaubild; alte Karte archivieren, neue anlegen (Landschaft per Python, sonst Import-Anleitung für S7even); Systeme übernehmen + Blocking Volumes; Fluss-Optik; Startbereich; Banditenlager (Brushify-Palisade/-Zelte, `Tools/archiv-altes-ash/build_bandit_camp.py` angepasst, TargetPoints `Bandit_Nah_1..3`, `Bandit_Bogen_1..2`, `Bandit_Anfuehrer`); Material-Erweiterung (Lager zuerst).

**S7even (Hand, mit Fragen von Claude):** Gelände nachformen, Felder/Wege malen, Dorf aus Medieval Houses Vol 2 inkl. Brücke/Steg, Höfe, Wind- und Wassermühle, Wälder (Brushify Kiefer/Fichte, MAE-Eiche), Siedlung, Kreaturenlager, Ruine ausgestalten.

**Nicht in diesem Vorhaben:** Megaplants (erst nach Ernte-Test, `docs/archiv/vor-umps/analysis/2026-10-04-megaplants-esrpg-abgleich.md`), Schwimmen/Tauchen/Trinken (Wasser-Plan), Items aus dem Lager-Scan, Data Layers verdorbenes Tal, Ruine als Level Instance (Paket 11).

## 5. Prüfung
- Heightmap: Vorschaubild mit Lageplan-Overlay (Freigabe S7even) + Skript-Prüfung an den Plan-Punkten: Dorf/Felder/Start < 8° Neigung, Flussrinne tiefer als beide Ufer, Lager und Ruine erhöht.
- Karte: lädt, World Partition aktiv, DVS/SkyDriver/Spielmodus vorhanden, PlayerStarts auf dem Boden und nicht im Wasser (`check_valley_basics.py`, `check_valley_sky.py` angepasst).
- Startbereich, Lagerfeuer, Banditen: vorhandene Prüfungen auf der neuen Karte.
- Handtest S7even als klickbare Checkliste (Spawnen, Dorf, Brücke, Banditenlager).

## 6. Risiken
| Risiko | Gegenmaßnahme |
|---|---|
| Speicher (2-km-Landschaft + Brushify-Gras) | keine Massenoperationen im offenen Editor; Bildrate früh messen; prozedurales Gras dimmbar (`RemoveProcedural`-Layer) |
| Shader-Kompilierung (VT + Tessellation) | einmalig, beim ersten Öffnen einplanen |
| Landschaft per Python nicht anlegbar | Import durch S7even nach Anleitung (ca. 2 min) |
| Alte Prüfskripte mit Positionen der alten Karte | betroffene Skripte anpassen (Banditen, Lagerfeuer, Ressourcen) |
| Parallele Wasser-Sitzung | abstimmen, wer den Fluss in der Karte setzt |
