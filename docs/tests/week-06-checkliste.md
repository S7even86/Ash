# Test Woche 6 – Wetter, Temperatur, Müdigkeit, Schlafen (Paket 6)

> **Abgeschlossen 09.10.2026:** über die gemeinsame Abnahme-Seite (https://claude.ai/artifact/JymP8Q1RJRocW6vEQ9q8et, Block 1) abgenommen, Tag `week-06`. Himmel gefällt noch nicht → eigenes Kapitel nach dem Slice. Die Haken unten sind nicht nachgetragen; maßgeblich ist die Abnahme-Datenbank.

Stand: 30.09.2026 · Tester: S7even · Karten: `L_AshTests` (Testkarte), `L_AshValley` · Abhaken auf der Seite [Ash Testlauf Woche 6](https://claude.ai/artifact/Mdb9JPySvGgoQkXc6Apzdf) (privat)

## Vorbereitung

- Karte **`L_AshTests`** (Content Browser: `Ash › Dev › Maps`) doppelklicken. Play-Menü (drei Punkte neben ▶): **Number of Players = 2**, **Net Mode → Play As Listen Server**, dann ▶. Beim Schließen des Editors **„Don't Save“**.
- **Anzeige oben rechts:** „Tag 1, 8:05 – klar“, „Temperatur 46“, „Müdigkeit 0“. Eine Spielstunde dauert 150 Sekunden (ein Tag 60 Minuten, seit Wetter Schritt 1 am 03.10.; vorher 100 s / 40 Min.).
- **Neu auf der Karte** (links vom Start): Schlafrolle (Teppich) und Bett. Rechts vom Start: dunkle Platte = Testdach, darunter ein Lagerfeuer. Das zweite Lagerfeuer steht frei in Reihe 2. Holz liegt in der Kiste „Material“.
- **Konsole:** im Fenster des Hosts (das Fenster im Editor) die Taste **^** drücken, Befehl eintippen, Enter. Tut sich nichts, war es das Fenster des Mitspielers.

| Befehl | Wirkung |
|---|---|
| `ke * SetTimeOfDay 22` | Uhr stellen (0 bis 24, z. B. 5.5 = 5:30) |
| `ke * SetWeatherIndex 2` | Wetter: 0 klar, 1 Nebel, 2 Regen (volle Stärke), 3 bewölkt |
| `ke * SetRainStrength 0.3` | Regenstärke 0–1 (unter 0,4 „Nieselregen“, über 0,75 „Starkregen“) |
| `ke * ForceBodyTemperature 20` | Körpertemperatur aller Figuren setzen |
| `ke * ForceFatigue 85` | Müdigkeit aller Figuren setzen |

## Uhr und Himmel (Testkarte, beide Fenster)

- [ ] **u1** Anzeige oben rechts in beiden Fenstern; die Minuten laufen.
- [ ] **u2** Sonnenuntergang: `ke * SetTimeOfDay 17.5` – nach ca. 50 Sekunden (18 Uhr) geht die Sonne unter, danach Mondlicht.
- [ ] **u3** Sonnenaufgang: `ke * SetTimeOfDay 5.5` – nach ca. 50 Sekunden (6 Uhr) wird es hell.
- [ ] **u4** Mitternacht zählt den Tag weiter: `ke * SetTimeOfDay 23.95` – kurz darauf „Tag 2, 0:00“.

## Wetter (Wechsel dauert ca. 10 Sekunden)

- [ ] **w1** Nebel: `ke * SetWeatherIndex 1` – Anzeige „Nebel“, Sicht deutlich diesiger, in beiden Fenstern.
- [ ] **w2** Regen: `ke * SetWeatherIndex 2` – Anzeige „Starkregen“ (seit 03.10.: Konsole setzt volle Stärke), Licht trüber, leichter Dunst (Tropfen gibt es noch nicht, siehe „Bekannt“).
- [ ] **w3** Klar: `ke * SetWeatherIndex 0` – Dunst verschwindet.

## Temperatur (50 = neutral, unter 30 kalt, unter 15 frierend, 1 Punkt je Sekunde)

- [ ] **t1** Herbsttag ohne Kleidung (12 Uhr, klar): pendelt sich bei 46 ein.
- [ ] **t2** Kalt in der Regennacht (`SetTimeOfDay 23`, `SetWeatherIndex 2`): unter 30 „– kalt“, Symbol „Unterkühlt“ oben links, Figur langsamer (kein Sprinten).
- [ ] **t3** Frierend (warten oder `ForceBodyTemperature 17`): unter 15 „– frierend“, Symbol „Frierend“, Leben −1 je Sekunde.
- [ ] **t4** Wieder warm (12 Uhr, klar): über 15 endet „Frierend“, über 30 endet „Unterkühlt“, Tempo normal.
- [ ] **t5** Lagerfeuer wärmt: Holz hinein, anzünden, daneben stellen: bis +25 Punkte; 6 Meter weg keine Wirkung.
- [ ] **t6** Dach schützt: unter der dunklen Platte +10 Punkte.
- [ ] **t7** Kleidung wärmt (optional): je Teil die halbe Isolation (Leinen +2,5, Leder +5, Wolle +7,5). *Nicht automatisch geprüft.*
- [ ] **t8** Spieler 2 sieht an seiner Figur denselben Ablauf (Zustand, Symbole).

## Lagerfeuer im Regen (Prüfung alle 10 Sekunden)

- [ ] **f1** Regen löscht das freie Feuer spätestens nach 10 Sekunden.
- [ ] **f2** Das Feuer unter dem Testdach brennt im Regen weiter.

## Müdigkeit (+4 je Spielstunde)

- [ ] **m1** Steigt nach jeder vollen Spielstunde um 4 (schneller: `SetTimeOfDay 9.98`).
- [ ] **m2** Erschöpft (`ForceFatigue 85`): Symbol „Erschöpft“, Ausdauer-Balken nur noch bis 70.
- [ ] **m3** Wieder erholt (`ForceFatigue 50`): Symbol weg, Ausdauer bis 100.

## Schlafen (Schlafrolle und Bett links vom Start)

- [ ] **s1** Schlafrolle: „[E] Schlafen“, E: Figur legt sich hin und bleibt liegen.
- [ ] **s2** Aufstehen durch Bewegen (W, A, S, D) – **in beiden Fenstern** testen.
- [ ] **s3** Bett: erst „[E] Bett nehmen“, danach „[E] Schlafen“.
- [ ] **s4** Einer schläft (22 Uhr): die Uhr läuft normal weiter.
- [ ] **s5** Alle schlafen: sofort „Tag +1, 6:00“, beide stehen auf.
- [ ] **s6** Schlaf erholt (vorher `ForceFatigue 100`): im Bett 0, auf der Schlafrolle ca. 28.
- [ ] **s7** Am Tag (12 Uhr) kein Zeitsprung.
- [ ] **s8** Spieler 2 ist weg (Fenster 2 schließen), Host schläft nachts allein: nach höchstens 2 Sekunden 6:00.

## Im Tal (`L_AshValley`)

- [ ] **v1** Anzeige und Uhr im Tal (2 Spieler).
- [ ] **v2** Tag und Nacht mit dem Himmel des Dorfes (`SetTimeOfDay 19`, `23`, `6`), in beiden Fenstern gleich.
- [ ] **v3** Nebel im Tal (`SetWeatherIndex 1`).
- [ ] **v4** Speichern behält Uhr und Tag: 1 Spieler über `Demo_Menu` (EasySurvivalRPG › Maps), Play Standalone, Neues Spiel; im Tal `ke * SetTimeOfDay 15`, Esc → Speichern, Play beenden, neu starten, Laden: wieder ca. 15 Uhr, derselbe Tag.

## Wetter sichtbar (Nacharbeit 01.10., im Tal `L_AshValley`)

Regen/Schnee/Nässe baut sich langsam auf: Boden ganz nass nach ca. 45 s Regen, ganz weiß nach ca. 2½ min Schnee.

- [ ] **x1** Regen (`ke * SetWeatherIndex 2`): Regenstriche um dich herum, Himmel wird grau und dunstig, weiches Licht ohne harte Schatten, Tropfen auf dem Bildschirm.
- [ ] **x2** Nach ca. 45 s Regen: Boden, Wege, Dächer, Felsen glänzen nass, Pfützen mit Regenringen.
- [ ] **x3** Unter ein Dach gehen (Kamera unter dem Dach): keine Regenstriche und keine Tropfen mehr im Bild; wieder hinaus: Regen wieder da.
- [ ] **x4** Winter (`ke * SetSeasonIndex 3`, dann `ke * SetWeatherIndex 2`): Schneeflocken statt Regen, Anzeige „– Schnee“; nach 1–2 Minuten liegt Schnee auf Boden, Dächern und Brettern.
- [ ] **x5** Wieder klar (`ke * SetWeatherIndex 0`): Schnee bleibt im Winter liegen; Herbst (`ke * SetSeasonIndex 2`): Schnee schmilzt in ca. 5 Minuten, nasser Boden trocknet in ca. 4 Minuten.
- [ ] **x6** Beide Fenster zeigen dasselbe Wetter; jedes Fenster hat seinen eigenen Regen an der eigenen Kamera.
- [ ] **x7** Nacht im Regen (`ke * SetTimeOfDay 23`): Regen ist zu sehen, aber nicht hell leuchtend.
- [ ] **x8** Bildrate im Regen noch flüssig (Gefühl reicht).

## Nebel (neu 02.10., Seite „Ash Nebel-Vergleich“)

- [ ] **n1** Nebel (`ke * SetWeatherIndex 1`, 14 Uhr): Nach 10–20 s ist es dicht, man sieht etwa 40–60 m weit. Am besten auf der Testkarte und im Tal ansehen.
- [ ] **n2** Laufen im Nebel: Die Nebelbänke ziehen langsam, die Dichte wechselt; auf einem Hügel ist es nicht plötzlich klar.
- [ ] **n3** Morgennebel (`ke * SetWeatherIndex 0`, `ke * SetSeasonIndex 2`, `ke * SetTimeOfDay 8`): leichter Dunst, gegen die Sonne ein Lichtschein; um 12 Uhr ist er weg.
- [ ] **n4** Nachts im Nebel (`ke * SetTimeOfDay 22`): Laternen und Fackeln haben einen Schein.
- [ ] **n5** Beide Fenster zeigen den Nebel; Bildrate noch flüssig.

## Wetter Schritt 1 (neu, Nacht 03.10.; Seite „Ash Testlauf Nachtrag“, Gruppe „Wetter Schritt 1“)

- [ ] **ws1** Bewölkt (`ke * SetWeatherIndex 3`): grauer Himmel, gedämpfte Sonne, kein Regen, Anzeige „bewölkt“.
- [ ] **ws2** Nieselregen (`ke * SetWeatherIndex 2`, dann `ke * SetRainStrength 0.3`): dünner Regen, Anzeige „Nieselregen“, im zweiten Fenster genauso.
- [ ] **ws3** Starkregen (`ke * SetRainStrength 1`): dichter Regen, Anzeige „Starkregen“.
- [ ] **ws4** Wetter folgt aufeinander: Regen kommt nie direkt aus klarem Himmel (nur nach „bewölkt“ oder Nebel).
- [ ] **ws5** Spieltag 60 Minuten: eine Spielstunde ≈ 2,5 Minuten.
- [ ] **ws6** Nach dem Schlafen neues Wetter (Regen, 22 Uhr, beide schlafen → am Morgen neu bestimmt).
- [ ] **ws7** Regen-Spritzer: kleine Wasserkronen am Boden (abends mit S7even eingestellt).

## Tal-Fichten und Moos erntbar (neu, Nacht 03.10.; Seite „Ash Testlauf Nachtrag“ r9–r11)

- [ ] **r9** Irgendeine große Tal-Fichte anschlagen: reagiert wie die Test-Fichten, sieht danach gleich aus; man läuft nicht mehr hindurch.
- [ ] **r10** Flache grüne Bodenpflanze (MattedPratia) im Tal, E: Moos im Inventar.
- [ ] **r11** Bildrate im Tal (Wald) so flüssig wie vorher.

## Bekannt, kein Fehler

- **Regen/Schnee am Boden nur auf den umgebauten Materialien:** Landschaft, Wege, Gelände-Felsen, Dächer, Balken/Wände (MGE) und ESRPG-Bauteile/-Felsen. Bäume, Pflanzen und Figuren bleiben trocken und schneefrei.
- **Später beitretender Spieler** sieht zuerst trockenen Boden, der dann nass wird (Nässe/Schnee rechnet jeder Rechner selbst).
- **Hinlegen an Ort und Stelle:** Die Figur legt sich dort hin, wo sie steht (ESRPG-Schlaf-Animation), nicht auf das Bett.
- **Bett freigeben:** E am eigenen Bett heißt jetzt „Schlafen“; freigeben geht nur noch durch Abbauen (Holzhammer).
- **Körpertemperatur und Müdigkeit werden nicht gespeichert** (nach dem Laden 50 und 0) → Paket 8. Uhrzeit, Tag und Wetter werden gespeichert.
- **Symbole** für „Unterkühlt“, „Frierend“, „Erschöpft“ sind ESRPG-Platzhalter.
- **Anzeige** bleibt sichtbar, wenn ESRPG-Menüs offen sind.

## Automatische Prüfungen (Claude, 30.09.)

Aufruf: `Tools/run_check.sh <Skript> <Kennung>` (Editor offen, 2 Fenster).

| Prüfung | Inhalt | Ergebnis |
|---|---|---|
| `Tools/archiv-altes-ash/check_temperature.py` | Formel der Körpertemperatur, 7 Fälle inkl. Grenzen | PASSED |
| `Tools/archiv-altes-ash/check_weather.py` | Spielklassen, Uhr auf Host und Mitspieler, Mitternacht, Wetter, SkipToMorning, Speichern/Laden-Rundlauf, ESRPG-Speicherlauf, Konsole, Sonne/Mond/Nebel | PASSED |
| `Tools/archiv-altes-ash/check_survival.py` | Temperatur-Zustände und Effekte, Lagerfeuer, Dach, Regen aufs Feuer, Anzeige, Müdigkeit, Erschöpft, Schlafen (einer/alle/Tag), Schlafrolle + Aufstehen (Host), Konsole, Karte ohne Wettermanager | PASSED |
| `Tools/archiv-altes-ash/check_valley_sky.py` | Tal: MGE-Tageszeit folgt der Spieluhr, Nacht, Nebel | PASSED |
| `Tools/check_first_person.py` | Ich-Sicht (Rückfall-Prüfung nach den neuen Bauteilen an der Figur) | PASSED |
| `Tools/archiv-altes-ash/check_weather_assets.mjs` (01.10.) | aktive Regen-/Schnee-Emitter lesen Spawnrate und Fallgeschwindigkeit aus den Reglern des Himmels-Treibers (Befund 9) | PASSED |
| `Tools/archiv-altes-ash/check_weather.py` / `check_valley_sky.py` (02.10. auf DVS umgestellt) | DVS-Uhr = Spieluhr (Host und Mitspieler), Sonne mittags hoch / morgens flach / nachts unter dem Horizont, Mondlicht nachts | PASSED |
| `Tools/archiv-altes-ash/check_fog.py` (02.10.) | Volumennebel an; klar = kein Bodennebel; Nebel = Bodennebel am Boden unter der Kamera + 10 Schwaden; Morgennebel nach Tag/Uhr/Jahreszeit; kein Morgennebel bei Regen – Host und Mitspieler | PASSED |
| `Tools/archiv-altes-ash/check_lumen_option.py` (02.10.) | Grafikmenü-Zeile „Lumen-Beleuchtung“ im Pausenmenü; Aus/An schaltet Lumen-Beleuchtung und -Spiegelungen, wird gemerkt und beim nächsten Start wieder angewendet | PASSED |
| `Tools/archiv-altes-ash/check_camp_fire.py` (02.10.) | Banditenlager: ein Dauerfeuer statt Modell + Effekt; brennt (Host und Mitspieler), Craften an, kein Holzverbrauch in 30 s, Regen löscht es nicht, wärmt (18 statt 2), hineinlaufen 10 Leben/s | PASSED |
| `Tools/archiv-altes-ash/check_campfire_damage.py` (03.10.) | jedes Lagerfeuer (`BP_AshCampfire`, Bautabelle): aus = kein Schaden, an = 1,3 m daneben keiner, mittendrin Schaden | PASSED |
| `Tools/archiv-altes-ash/check_sleep_fade.py` (03.10.) | „Die Nacht vergeht“ nicht beim Einloggen, beim Schlafen schwarz in beiden Fenstern | PASSED |
| `Tools/archiv-altes-ash/check_rain_night.py` (03.10.) | Regen nachts mit Eigenschimmer (13 Uhr 0, 23 Uhr Stellwert) in beiden Fenstern | PASSED |
| `Tools/archiv-altes-ash/check_weather_control.py` (03.10. nachts) | Wetter Schritt 1: 4 Zustände (bewölkt), gleich lange Listen, Tabellen; Abfolgen (klar → nie direkt Regen, bewölkt → oft Regen, Nebel morgens häufiger), Tabelle außerhalb = 0; Regenstärke 0,2–1,0, Konsole `SetWeatherIndex 2` = voll, `SetRainStrength 0.3` → „Nieselregen“, Regendichte 0,3 und Temperatur −3,9 in beiden Fenstern; Durchschlafen würfelt das Wetter neu (20/20) | PASSED |
| `Tools/archiv-altes-ash/check_valley_foliage.py` (03.10. nachts) | Tal: keine großen Fichten/MattedPratia mehr als Deko, 1787/1506/1335 Fichten und 659 Moos erntbar; im Play je Fichtenart Axthieb → Ernte-Fichte mit demselben Modell, Moos → Sammel-Actor | PASSED |
| `Tools/archiv-altes-ash/check_weather_fx.py` (01.10.) | Regen/Schnee-Stärke, Spawnraten an der Kamera, Nässe = MPC, Bildschirmtropfen, Dach schaltet ab (nur für den Spieler darunter), Winter → Schnee + Schneedecke + „Schnee“, Sommer → Schmelzen, Konsole `SetSeasonIndex` | PASSED |

Nicht automatisch geprüft: Aufstehen im Fenster des Mitspielers, Kleidung (Isolation), Laden über das Hauptmenü, abgemeldeter Mitspieler (s8), Optik.

## Abweichungen vom Plan (Begründung im Ledger)

- Zustände als GameplayTags (`Ash.Weather.*`, `Ash.Season.*`, `Ash.Temperature.*`) statt Enums; Stellwerte als Variablen (Quelle `Tools/archiv-altes-ash/setup_paket6.py`) statt eigener Tabellen – Enums/Structs lassen sich per Skript nicht füllen.
- Sichtbares über einen eigenen Actor je Karte (`BP_AshSkyDriver`, im Tal `BP_AshSkyDriver_MGE`) statt direkt im Wettermanager – kein Verweis auf Hersteller-Inhalte im Kern.
- Speichern über `BP_AshSaveActor` (Kopie des kleinsten ESRPG-Actors mit `BPI_SaveData`) mit fester SaveID.
- Wärmequelle = jedes brennende ESRPG-Lagerfeuer; keine Kindklasse `BP_AshCampfire`, keine Schnittstelle `BPI_AshHeatSource`.
- ESRPG hat kein Schlafen im Bett → eigenes Schlafen (`AC_AshFatigue`, `BP_AshBed`, Schlafrolle), Aufstehen durch Bewegen.
- Prüfungen als Python-Skripte statt Functional-Test-Blueprints.

## Befunde

Erster Testlauf S7even 30.09. abends (13 von 33 Punkten): Geht – u3, u4, w3, t1–t6. Probleme und Wünsche:

1. **Konsolenbefehle „gehen nicht“:** eingegeben ohne `ke *` („Command not recognized“); `ke * SetTimeOfDay 22` und `ke * SetWeatherIndex 2` wirkten (Log). **Behoben:** Testseite mit Kopier-Knöpfen und deutlicher Regel; im Fenster des Mitspielers erscheint jetzt „Nur im Fenster des Hosts …“ (vorher geschah dort still nichts). Prüfung `check_weather.py` (Konsole beim Mitspieler: Uhr unverändert, Hinweis im Log).
2. **u1 „Temperatur in Celsius – was soll 46 bedeuten?“:** **Behoben:** Anzeige „Luft 12 °C · gefühlt 14 °C – kalt“. Luft = Temperatur der Jahreszeit (Herbst tags 12 °C, nachts 4 °C); gefühlt = Körperwert zurückgerechnet (15 + (Wert − 50) / 1,5), enthält Nässe, Nachtkälte, Feuer, Kleidung, Dach. „Kalt“ ab gefühlt unter ca. 2 °C, „frierend“ unter ca. −8 °C.
3. **Anzeige nach dem Tod doppelt (Bild):** ESRPG lässt den toten Körper liegen; sein Bauteil hielt die alte Anzeige fest, die neue Figur legte eine zweite an. **Behoben:** Eine Figur, die nicht mehr gesteuert wird, nimmt ihre Anzeige vom Bildschirm; beim Anlegen werden Reste entfernt. Prüfung `check_survival.py` (Steuerung abgeben → 0 Anzeigen, übernehmen → 1).
4. **t5 „Fackel soll auch wärmen, jede Art von Feuer“:** **Umgesetzt:** Lagerfeuer und Ofen (25 Punkte, 6 m), Stand-, Wand- und geworfene Fackel (8, 2,5 m), Fackel in der Hand (4, 2 m – wärmt den Träger um ca. 2,4 = 1,6 °C, rettet allein nicht vor dem Erfrieren). Regen löscht jetzt auch Ofen und Fackeln ohne Dach. Testkarte: Standfackel links vom Start.
5. **u2 „Mond sieht aus wie die Sonne“:** Mondlicht jetzt kühl und ohne helle Scheibe. Die Nacht auf der Testkarte bleibt heller als im Tal (Testkarte mit automatischer Belichtung; das Tal hat die MGE-Belichtung, dort ist die Nacht dunkel – Bilder 01.10.). Kein Handlungsbedarf fürs Spiel.
6. **w1/w2 „kein Unterschied bei Nebel und Regen“:** bestätigt (Vergleichsbild `Ash/Saved/Screenshots/Ash_Vergleich/wetter_jetzt.png`): Nebel +0,1 Dichte und Bewölkung sind kaum sichtbar, die automatische Belichtung gleicht die Abdunklung aus, Regen-Partikel fehlen. **Umgesetzt 01.10. (Nacht, Auftrag S7even):** Dynamic Volumetric Sky (Fab) nach `Content/Vendor/`; eigener Regen (`NS_AshRain`, GPU, Material `M_AshRain`) und Schnee (`NS_AshSnow`) an der Kamera, aus unter Dächern; Nässe mit Pfützen/Regenringen und liegender, schmelzender Schnee auf Boden, Wegen, Felsen, Dächern, Balken und ESRPG-Bauteilen; Bildschirmtropfen; bei Bewölkung grauer, dunstiger Himmel (Atmosphäre) und weiches Licht; Schnee statt Regen bei ≤ 3 °C (Winter). Neue Punkte x1–x8. Prüfung `check_weather_fx.py` PASSED, alle anderen Paket-6-Prüfungen erneut PASSED.
7. Nebenbei: Editor-Meldung „432 changes to source content files“ = die PNG-Quelldateien des Fab-Pakets Craft Resources Icons (`Content/Vendor/CraftResourcesIcons/Textures`, alle schon als Textur importiert) → „Don't Import“.
8. **`M_StandardMaster` kaputt (01.10., behoben):** Beim Einbau der Nässe-Funktion hing der Glanz dort an einer leeren Umleitung; meine Kanal-Maske davor hatte keinen Eingang → Material kompilierte nicht, Zäune/Kisten/Moos/Äste im Tal grau. Die Reparatur im Editor hatte die Rechteprüfung gestoppt (Hersteller-Dateien nicht in git, keine Sicherung). **Behoben auf Wunsch von S7even („Kannst du sie nicht ziehen?“):** Original aus `I:\MedievalGameEnvironment\Content\Materials\Masters\` zurückkopiert (kaputte Fassung gesichert), Editor ohne Speichern neu gestartet, `Tools/archiv-altes-ash/setup_weather_ground.py` überspringt jetzt leere Umleitungen und hat die Funktion sauber eingesetzt; alle 8 Grund-Materialien übersetzen ohne Fehler, Bilder: Material wieder da, Schnee auch auf Zäunen und Mauern.
9. **„Oben steht Wetter klar, aber es regnet“ (S7even 01.10. abends):** bestätigt – Wettermanager und Himmels-Treiber meldeten klar/Spawnrate 0, der Regen fiel trotzdem: Beim Umstellen von `NS_AshRain` auf den GPU-Emitter war dessen Spawnrate fest (20 000/s) und die Fallgeschwindigkeit fest (500 cm/s), nicht an die Regler `User.RainSpawnRate`/`User.Velocity` gebunden (der Schnee-Emitter war gebunden). Die Prüfung `check_weather_fx.py` sah nur die Werte im Treiber. **Behoben:** beide Eingänge an die Regler gebunden; neue Prüfung `Tools/archiv-altes-ash/check_weather_assets.mjs` (RED → GREEN) kontrolliert die Bindung der aktiven Emitter. Fotos: klar ohne Regen, Regen mit Regen.
10. **„Ich sehe keinen Nebel“ (S7even 02.10., Testkarte, `SetWeatherIndex 1`):** bestätigt (`Tools/archiv-altes-ash/diag_fog.py`, Bild klar/Nebel gleich): Das Nebel-Wetter erhöhte nur die Dichte des Höhennebels um 0,10; auf der Testkarte liegt der Nebel-Actor 68 m unter dem Boden (am Spieler kommt nur ein Drittel an), der Volumennebel war aus, und so dünner Dunst wirkt erst über Hunderte Meter. **Umgesetzt (Auftrag „durchsuche unsere Quellen … zauber was gutes“):** Bodennebel (zweite Nebelschicht am Boden unter der Kamera), 10 ziehende Nebelschwaden (Engine-Local-Fog-Volumes), Morgennebel an manchen Tagen auch bei klarem Wetter, Volumennebel überall an, Bewölkung bei Nebel 0,8. Geprüft und verworfen: MGE-Nebelwürfel (26 im Tal) und `NS_LocalFog` (Ruinen-Kit) – im Bild ohne Wirkung. Punkte n1–n5, Prüfung `check_fog.py` PASSED, `check_weather.py`, `check_weather_fx.py`, `check_valley_sky.py` erneut PASSED.

Zweiter Testlauf S7even 02.10. mittags (46 von 47 Punkten markiert, x7 offen): 39 × Geht. Probleme und Wünsche:

11. **u2 „Mond sieht noch immer aus wie Sonne, Himmel wie am Tag, langsamerer Übergang wirkt realistischer“** und S7even dazu: **„die Nacht soll halt wie Nacht aussehen, paar Sterne etc. einfach realistisch. etwas sollte man auch noch ohne Fackel sehen können. ich hab ja eigentlich ein paar packs in Fab“** → Entscheidung „DVS überall“. **Umgesetzt:** Himmel aus Dynamic Volumetric Sky (`BP_AshDVS`, gesteuert von `BP_AshSkyDriver_DVS`) im Tal und auf der Testkarte: eigene Sonne und eigener Mond, Sterne, Wolken im Mondlicht, weiche Dämmerung. DVS-Lichtstärken an die Tal-Lichter angepasst (Sonne ×1200 usw., `Tools/archiv-altes-ash/setup_dvs.py`), Nachtbelichtung begrenzt (dunkel, Umrisse im Mondlicht sichtbar). MGE-Tageszeit bleibt im Tal nur für die Tag-/Nacht-Geräusche, ihr Licht ist ausgeblendet. Bilder: `Ash/Saved/Screenshots/Ash_Vergleich/dvs_tal_final2.jpg`, `dvs_testkarte.jpg`.
12. **w2 „bei Regen sollen auch etwas mehr Wolken zu sehen sein“:** **Umgesetzt** mit DVS: Bewölkung macht die Wolkendecke dichter, den Himmel grauer und das Licht dunkler (auch die Belichtung, sonst gleicht sie es wieder aus). Bild `dvs_regen6.jpg`.
13. **n4 „Nachtnebel zu extrem, sieht verwaschen aus“:** Ursache: die Fackel in der Hand leuchtet den Volumennebel orange aus. **Behoben:** Volumennebel nachts ×0,15, bei klarem Wetter fast aus. n2 „Schwaden nicht großartig spürbar“ (Geht) – so gelassen.
14. **t7 „bitte Kiste mit Kleidung“** – noch offen.
15. **s5 „Alle schlafen: Morgen – bitte etwas ändern, das geht so schnell ohne Animation oder Benachrichtigung“** – noch offen.
16. **v4 „was muss ich genau tun?“** – Erklärung folgt (Speichern/Laden über das Hauptmenü).
17. **Rote Meldung „Accessed None … GetInstancedFoliageActor“ (BP_FoliageManagerComponent) beim Start auf der Testkarte** (Claude 02.10. abends, seit 30.09. im Log, ca. 50 je Start): ESRPG-Sammelobjekte und Bäume nehmen beim Start die gemalte Pflanze an ihrer Stelle weg; die Testkarte hat keine gemalten Pflanzen und damit keinen Foliage-Actor. Im Tal kein Fehler. **Behoben:** leerer Foliage-Actor auf der Testkarte (`Tools/place_test_foliage_actor.py`), ESRPG unverändert. Nach `check_survival.py` auf der Testkarte: 0 neue Meldungen. Alle Prüfungen mit DVS und Lumen (2 Spieler) erneut PASSED.
