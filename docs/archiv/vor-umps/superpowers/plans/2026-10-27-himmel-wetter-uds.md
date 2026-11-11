# Plan: Himmel und Wetter mit Ultra Dynamic Sky

Stand 27.10.2026 · noch nicht begonnen · Paket: Ultra Dynamic Sky v9.7 unter `/Game/UltraDynamicSky` (Commit d678ff3bc, lädt in 5.8 ohne Fehler)

## Ziel

S7even 27.10.: UDS ins Spiel bringen und alles aus dem Paket nehmen, was uns etwas bringt. Begründung: Die Qualität des Pakets ist sehr gut.

UDS ersetzt den Himmel aus Dynamic Volumetric Sky (DVS) und unsere eigenen Regen-, Schnee-, Nebel- und Bildschirmtropfen-Effekte. **Die Wetter-Logik bleibt bei uns** (Fragerunde 10.10., Z2: eigener Wettermanager, Himmel und Wolken aus einem Paket). `BP_AshWeatherManager` bestimmt weiter Uhrzeit, Tageszähler, Jahreszeit, Wetter, Regenstärke und Temperatur und speichert das alles. Ein neuer Treiber überträgt diese Werte auf UDS. Dadurch bleiben die angebundenen Teile unverändert: Speichern, Koop über den GameState, Schlafen mit Zeitsprung, Temperatur, Müdigkeit, Wasser, HUD, Feuer im Regen, Banditenlager und Wolfsbau.

Vorgaben aus den Fragerunden 03.10. und 10.10., die UDS direkt erfüllt:

| Vorgabe | Was UDS dafür hat |
|---|---|
| H2 Nacht dunkel, bei Mond Umrisse | Nachthelligkeit, Mondlicht je nach Mondphase |
| H3 Mondphasen, H4 Sterne und Milchstraße | Mondphasen, echte Sternkarte, Sterne nur bei klarem Himmel |
| H5 lange Dämmerung, H6 Winter mit tiefer Sonne | Dämmerung verlängern, Sonnenbahn nach Monat und Breitengrad |
| H7 Wolken ziehen, Arten je Wetter | Volumenwolken, Bewölkung 0–10, Wolkenschatten |
| H8 Polarlicht im Norden | Polarlicht mit Stärke und Farben |
| J3/Z5 Regen nah um die Kamera, nasse Flächen, Spritzer, Ringe, Schleier in der Ferne | Regen nur um die Kamera, Spritzer, Ring-Decals, Nässe auf Materialien, Pfützen, Regenschleier über Nebel |
| D4 Regen unter Dach anders, Wind nach Stärke, Donner verzögert | Innenraum-Erkennung dämpft Geräusche, eigene Wind- und Donner-Geräusche, Donner-Verzögerung je km |
| D5 Bildschirmtropfen | Bildschirmtropfen, auch nach dem Auftauchen aus dem Wasser |
| Z6/A3 Gewitter: Blitz in den Wolken, Donner verzögert | Blitze, verdeckte Blitze in den Wolken, Lichtblitz |
| Z8/A5 ein Wind für alles, wechselnd | Windrichtung und -stärke mit Schwankung, Material-Funktion für Laub und Gras, Windkraft auf Physik-Objekte |
| E1 indirekte Vorhersage (Himmel zieht zu) | Ferne Gewitterzellen am Horizont (Radial Storm), sanfte Übergänge |
| J5–J7/E4 „Wetter-Effekte: niedrig/hoch“ | Qualitätsstufen für Wolken, Nebel und Teilchen |

### Was wir aus dem Paket nehmen

| Teil | Wofür bei uns |
|---|---|
| `Ultra_Dynamic_Sky` | Himmel, Sonne, Mond, Sterne, Polarlicht, Wolken, Höhennebel, Himmelslicht, Belichtung |
| `Ultra_Dynamic_Weather` | Regen, Schnee, Nebel, Wind, Blitz, Geräusche, Bildschirmtropfen, Regenbogen, Nässe und Schnee auf Materialien |
| Wetter-Vorlagen (`Weather_Presets`: Clear_Skies, Partly_Cloudy, Cloudy, Overcast, Foggy, Rain_Light, Rain, Rain_Thunderstorm, Snow_Light, Snow, Snow_Blizzard) | eine Vorlage je Wetter aus unserer Liste |
| Material-Funktionen `Surface_Weather_Effects`, `Foliage_Weather_Effects`, `Foliage_Wind_Movement`, `Dynamic_Landscape_Weather_Effects_V3`, `WaterSurface_Rain_Ripples`, `Sample_UDW_Wind` | Nässe, Schnee und Pfützen auf Boden und Häusern, Wind im Laub, Regenringe auf dem Wasser |
| Innenraum-Erkennung (`UDS_PlayerOcclusion`, `UDS_Occlusion_Volume`, `UDS_Occlusion_Portal`) | Regen unter Dach leiser, Licht und Nebel innen angepasst, auch in selbst gebauten Häusern |
| `Weather_Mask_Brush` / `Weather_Mask_Projection_Box` | kein Regen und Schnee in Höhlen, unter Felsdächern, in der Ruine |
| `Weather_Override_Volume` | später eigenes Wetter für das Gebirge (Z9, mit dem neuen Tal) |
| `Rain_Drip_Spline` | Tropfen von Dachkanten im Dorf (Z5) |
| `Radial_Storm` | sichtbare Gewitterzellen in der Ferne |
| `Wind_Physics_Force` | Sturm bewegt lose Physik-Teile |
| Windböen-Laub (`Wind_Debris`) | fliegende Blätter im Herbst |
| Bildschirm-Frost (`Screen_Frost`) | Frost am Bildrand bei Schneesturm und großer Kälte |
| `AmbientSound_Time_and_Weather_Controlled`, `UDS_Environment_Sound` | Vögel am Tag, Grillen in der Nacht, verstummen bei Regen |
| `Actor_Weather_Status` | später: ist der Spieler nass oder unter Dach (C1 Nässe am Körper, Regenfass C6) |
| `Light_Day-Night_Toggle` | Laternen und Fackeln im Dorf gehen abends an |
| Werkzeuge im Editor (Configuration_Manager, Mini_Controls, Sky_Modifier_Editor, Weather_Mask_Brush_Painter) | Einstellen beim Bauen, nicht im Spiel |

### Was wir nicht nehmen

Weltraum-Ebene mit Planeten und Nebeln, Fahrzeugfenster und Scheibenwischer, Sand- und Staubstürme, Hitzeflimmern, Pfad-Tracer-Einstellungen, Uhr- und Thermometer-Widgets (wenig UI, das Spiel zeigt das Wetter nur am Himmel), Wolken-Malwerkzeug. Später, nicht jetzt: Schneespuren und Schneehöhe (`DLWE_*`, P1 nach D3), Schneewehen und Eiszapfen (Winter in P1), Pfützen-Volumen, Blitzeinschläge in Akteure (Gefahr später, A3), UDW-Temperatur und UDW-Zufallswetter (dafür haben wir eigene).

## Voraussetzungen

- Arbeitsweise (Entscheidung 0010): ein eigenes Kapitel, ein eigener Chat. Bauen erst, wenn der Handtest des vorigen Bau-Kapitels gelaufen ist. Den Zeitpunkt legt S7even fest.
- Editor in Englisch, Play aus, keine ungespeicherten fremden Pakete vor Skripten.
- Werte von UDS: Die Uhrzeit läuft dort von 0 bis 2400 (1200 = Mittag). Bewölkung, Regen, Schnee, Nebel und Wind laufen von 0 bis 10.
- Koop: Jeder Rechner stellt UDS selbst nach den replizierten Werten des Wettermanagers ein. Die eigene Zeit-Replikation von UDS bleibt aus, damit nicht zwei Systeme die Zeit setzen. Blitze sind nur Optik und dürfen auf beiden Rechnern verschieden fallen.
- Leistungsziel (Z3): Himmel plus Wetter höchstens 2 ms bei „hoch“ und 1 ms bei „niedrig“. Schlechtes Wetter kostet höchstens 20 % Bildrate gegenüber klar (J2).

## Aufgaben

### 0. Probe und Messung
- Schritte: Kopie der Testkarte `L_AshTests_V2` als `L_AshTests_UDS` anlegen. DVS und `BP_AshSkyDriver` dort ausblenden, `Ultra_Dynamic_Sky` und `Ultra_Dynamic_Weather` setzen, Projekt-Einstellungen nach den Hinweisen des Pakets prüfen (Konfigurations-Manager). Mit `Tools/archiv-altes-ash/probe_perf.py` messen: klar, bewölkt, Nebel, Regen, Gewitter, je „niedrig“ und „hoch“, einmal mit DVS auf der Originalkarte zum Vergleich.
- Prüfung: Messwerte als Tabelle im Bericht. Vier Tageszeiten als Bilder, Wahl nach Bildern (H10). Zwei Fenster im Koop starten ohne Fehler.
- Commit: Probekarte und Messbericht `docs/analysis/2026-…-uds-probe.md`.

### 1. Treiber vom Wettermanager zu UDS
- Schritte: Neuer `BP_AshSkyDriver_UDS` neben den alten Treibern. Er liest vom Wettermanager `TimeOfDay`, `DayLengthMinutes`, `Season`, `WeatherState` und `PrecipStrength` und setzt in UDS die Uhrzeit, in UDW die passende Wetter-Vorlage mit Übergangsdauer und die Jahreszeit. Beim Schlafen mit Zeitsprung schaltet er sofort um, ohne Übergang. Im Paket bleiben aus: eigene Zeit-Animation, Zufallswetter, Zeit-Replikation.
- Prüfung: `Tools/archiv-altes-ash/check_weather_uds.py`: Uhrzeit, Wetterwechsel, Schlafen und Laden eines Spielstands setzen UDS richtig. Zweites Fenster im Koop zeigt dasselbe Wetter.
- Commit: Treiber, Prüfskript, Anleitung § „Himmel und Wetter (UDS)“.

### 2. Himmel und Licht (Reihenfolge Z10, Schritt 1)
- Schritte: Nacht dunkel mit Mondlicht nach Phase (H2/H3), Sterne und Milchstraße (H4), Dämmerung zusammen etwa 6–8 echte Minuten (H5), Sonnenbahn je Jahreszeit über Monat und Breitengrad (H6, Slice bleibt Herbst), Polarlicht nur im Norden und selten (H8), Belichtung an unsere Nachbearbeitung angleichen. Linsen-Spiegelungen aus (Crimson-Desert-Stil, filmisch, wenig Effekthascherei).
- Prüfung: Bilderreihe 6, 12, 18, 21, 0 Uhr. Witcher-3-Stimmung als Maßstab (H1).
- Commit: Einstellungen im Treiber oder in einer eigenen UDS-Konfiguration.

### 3. Wolken und Nebel (Schritt 2)
- Schritte: Volumenwolken mit Wolkenschatten, Wolkenart je Wetter über die Vorlagen. „Wetter-Effekte: niedrig“ = einfachere Wolken, Höhennebel ohne Volumen. „hoch“ = volle Wolken und Volumen-Nebel (J5–J7). Standard „niedrig“. Unseren eigenen Nebel (`add_fog`, Bodennebel des Wettermanagers) durch den Nebel von UDS ersetzen, Morgen- und Abendnebel über den Wettermanager (B4). Ferne Gewitterzellen am Horizont (Radial Storm) für die indirekte Vorhersage (E1).
- Prüfung: Messung wie Aufgabe 0 für beide Stufen, Ziel ≤ 1 ms und ≤ 2 ms.
- Commit.

### 4. Regen und Schnee (Schritt 3)
- Schritte: Teilchen von UDW statt `NS_AshRain` und `NS_AshSnow`. Regenstärke 0–1 (Niesel bis Starkregen, A2) auf die Vorlagen Rain_Light, Rain und Rain_Thunderstorm abbilden. Spritzer und Ring-Decals an (D1). Bildschirmtropfen von UDW statt `MI_AshScreenRain_*`, mit Einstellung „Bildschirmtropfen: An/Aus“ (D5). Regen nicht unter Dächern, auch unter selbst gebauten (Teilchen-Kollision von UDW). `Weather_Mask` in Höhlen und unter Felsen.
- Prüfung: Regen im Freien, unter einem gebauten Dach, in einer Höhle, nachts. Bildrate bei Starkregen höchstens 20 % unter klar.
- Commit.

### 5. Nässe und Schnee auf Oberflächen
- Schritte: Zuerst eine Brücke: Der Treiber schreibt Nässe und Schneedecke aus UDW in die DVS-Sammlung `MPC_SnowandRain`. Damit funktionieren alle Hauptmaterialien weiter, die heute daran hängen (Brushify-Landschaft und Laub, MGE-Häuser, ESRPG `MM_Base`, MAE- und MS-Laub), ohne dass sie umgebaut werden müssen. Danach erhält nur die Landschaft (Brushify `M_Landscape`) die UDS-Funktion `Dynamic_Landscape_Weather_Effects_V3` mit Pfützen in Mulden und Regenringen. Das ändert D2 („wie heute“), deshalb erst nach Bildern und einem Ja von S7even. Wasserflächen bekommen `WaterSurface_Rain_Ripples`.
- Prüfung: Boden, Haus und Baum vor, während und nach dem Regen. Antrocknen bei Sonne.
- Commit.

### 6. Wind und Sturm (Schritt 4)
- Schritte: Windrichtung und -stärke von UDW wechseln mit dem Wetter (A5). Der Treiber schreibt sie in Brushifys `MPC_Wind` und in unsere Laub-Materialien (Z8). Fliegende Blätter im Herbst, Windgeräusch nach Stärke. Sturm: schräger Regen, starkes Biegen, lauter Wind (A4). Feuer gehen im Sturm schneller aus, das bleibt im Wettermanager. Kamerawackeln im Sturm nur schwach oder aus, erst nach Handtest.
- Prüfung: Gras, Bäume, Rauch und Fahne zeigen dieselbe Richtung.
- Commit.

### 7. Gewitter (Schritt 5)
- Schritte: Blitze in den Wolken und verdeckte Blitze, Lichtblitz, Donner mit Verzögerung je km (A3/Z6). Einschläge in Akteure bleiben aus.
- Prüfung: Gewitter per Testbefehl, nachts und am Tag.
- Commit.

### 8. Geräusche und Innenräume
- Schritte: Wetter-Geräusche von UDW (Regen, Wind, Pfeifen, Donner nah und fern). Umgebung nach Tageszeit und Wetter (Vögel, Grillen). Innenraum-Erkennung des Spielers an: Regen unter Dach gedämpft, Licht und Nebel innen angepasst (D4). Dazu Innenraum-Volumen in Ruine und Taverne. Vorhandene eigene Wetter-Geräusche ablösen.
- Prüfung: Ein Haus betreten und verlassen, Regen klingt anders. Im Koop hört jeder seine eigene Umgebung.
- Commit.

### 9. Kleine Zugaben
- Schritte: Regenbogen nach dem Regen. Bildschirm-Frost bei Schneesturm. Dorf-Laternen über `Light_Day-Night_Toggle`. Dachtropfen (`Rain_Drip_Spline`) an zwei, drei Häusern im Dorf.
- Prüfung: Bilder.
- Commit.

### 10. Umstellen und Aufräumen
- Schritte: Auf `L_AshTests_V2` und `L_AshValley` den alten Treiber und DVS durch UDS, UDW und den neuen Treiber ersetzen. Die Prüfungen `check_weather*.py`, `check_rain_night.py`, `check_fog.py` und `check_valley_sky.py` auf UDS umstellen. Alte Teile (`BP_AshDVS`, `BP_AshSkyDriver*`, eigene Regen-Teilchen und -Materialien, DVS-Ordner) bleiben bis nach dem Handtest liegen. Löschen nur mit Ja von S7even und nach `git ls-files`. Den DVS-Ordner erst, wenn kein Hauptmaterial mehr an `MPC_SnowandRain` hängt.
- Prüfung: Alle Prüfungen grün, im Log keine fehlenden Verweise.
- Commit.

### 11. Handtest
- Schritte: Handtest-Seite als Artifact mit Urteils-Knöpfen (passt / falsch / später). Je Wetter und Tageszeit ein Punkt, dazu Innenraum, Koop, Schlafen, Laden, beide Stufen der „Wetter-Effekte“.
- Commit: `docs/tests/2026-…-himmel-wetter-handtest.md` und die Seite.

## Abschluss

Bericht in `docs/analysis/`, STAND und ROADMAP nachtragen, Lizenz von UDS vor dem Release klären (in `lager-lizenzen.md` mit ❓ vermerkt). Die Zeile „Himmel und Wetter neu, ganz am Schluss“ in der Roadmap entfällt dann.

**Entschieden 27.10.** (S7even: „Oke“ auf den Vorschlag): Unser Wettermanager führt das Wetter, UDS liefert Bild und Ton.

**Offene Fragen an S7even:**
1. Wann bauen? Die Handtests der Kapitel 2 (Schwert) und 11 (Charakter-Erstellung) sind noch offen.
2. Pfützen in Mulden (Aufgabe 5) statt „wie heute“ (D2)? Entscheidung nach den Bildern.
