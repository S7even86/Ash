# Interface-Vorgabe HUD „Hexer-Grundriss“ (Stand 06.10.2026, 22:05)

Ergebnis der drei Bildrunden vom 06.10.2026 (siehe `docs/analysis/2026-10-06-brainstorm-interface.md` §10 und
`docs/reference/hud-vorbilder.md`). S7even hat Vorschlag **19 „Synthese A: Hexer-Grundriss“** als Grundlage
gewählt (Seite „Ash Interface Runde 3“, https://claude.ai/artifact/RxBN5sQX6e3k8t2Q1Ci7Yr). Diese Datei ist die
Arbeitsvorgabe für alle HUD-Teile; Fenster (Inventar, Tagebuch, Karte, Werkbank) folgen in einer eigenen Runde.

Herkunft der Teile: Anordnung oben links und Quest rechts nach The Witcher 3, Statuskreise nach Conan Exiles,
Gruppenleisten nach Elden Ring, Zahlen an den Werten nach Horizon, Schnellleiste mit Namen nach ARK/Icarus.
Eigene Formen und Symbole, nichts aus einem Spiel kopiert.

Maße in % der Bildschirmbreite (bei 1920 px: 1 % = 19,2 px). Alle Werte sind Startwerte für den Feinschliff im Spiel.

## 1. Anordnung

| Element | Position | Größe | Inhalt |
|---|---|---|---|
| Siegel-Medaillon | links 2,2 %, oben 2,0 % | Ø 5,6 % (108 px) | rundes Eisen-Medaillon mit Siegel-Zeichen; später Rissbild bei geschwächtem Siegel (Idee, offen) |
| Lebensleiste | links 7,4 %, oben 3,6 % | 18 % × 1,4 % (346 × 27 px) | rot, 4 Kerben, Pfeilende rechts; Zahl „72 / 100“ rechts neben der Spitze |
| Ausdauer | links 9,2 %, oben 5,6 % | 10 % × 0,7 % | gelb, Zahl rechts |
| Statuskreise | links 8,4 %, oben 7,0 % | Ø 2,4 % (46 px), Abstand 0,55 % | Reihenfolge fest: Hunger (ocker), Durst (blau), Temperatur (orange), Nässe (eisblau); Füllung von unten nach Wert; kritisch (< 25 %) = roter Schein |
| Gruppe | links 2,4 %, oben 10,6 % | Zeile je Mitspieler | Symbol, Name, Leiste 6 % × 0,4 % (grün); max. 3 Zeilen (Koop 4) |
| Kompass | Mitte, oben 1,2 % | 28 % × 2,6 % | 16 Striche, Buchstaben NW N NO (laufend), Marker: Lager, Mitspieler (grün), Grab, Questziel als gestrichelter Kreis („ungefähr“); keine Gegner |
| Meldung | Mitte, oben 4,6 % | eine Zeile | kursiv, blendet nach 4 s aus; nur Dichte „Voll“ |
| Zeit und Wetter | rechts 2,2 %, oben 2,2 % | Pille | „19:40 · Regen“ + Wettersymbol im Kreis; Tag nur im Tagebuch |
| Quest | rechts 2,2 %, oben 8,6 % | max. 26 % breit, rechtsbündig | Titel in Gold, Versalien; Ziel weiß darunter; zweite Quest blass (65 %) darunter, nur „Voll“ |
| Schnellleiste | Mitte, unten 2,2 % | 6 Plätze à 4,2 % (81 px), Rahmen | Nummer oben links, Anzahl unten rechts, Haltbarkeit als Strich, Name darunter (nur „Voll“); aktiver Platz goldener Rand |
| Log | links 2,2 %, unten 2,6 % | bis 3 Zeilen | Aufgesammeltes („+ 6× Stein“) und Berufs-Erfahrung („+2 Erfahrung Holz“), blendet aus |
| Werkzeugkasten | rechts 2,2 %, unten 8,6 % | Kasten | Symbol, Name, Haltbarkeitsstrich des gehaltenen Werkzeugs/der Waffe |
| Tasten | rechts 2,4 %, unten 2,6 % | 3 Zeilen | „Aufheben E · Mana-Sicht Q · Karte M“, Taste als Kästchen; kontextabhängig |
| Gegner | über dem Kopf | Name + Stufe, Leiste 6 % × 0,45 % | nur bei Zielerfassung oder Treffer; keine Boss-Leiste oben |
| Zielpunkt | Bildmitte | Ø 0,45 % (9 px) | weißer Punkt mit Schatten, in Ich- und Dritte-Person gleich |
| Hinweis | Mitte, 57 % Höhe | Kasten | Taste im Kästchen + Text („E Zettel aufheben“) |

Frei bleiben: die Bildmitte (außer Zielpunkt/Hinweis/Gegner), der Streifen zwischen Gruppe und Log links, der
Bereich zwischen Quest und Werkzeugkasten rechts.

## 2. Dichte

- **Voll** (Standard): alles oben.
- **Schlank** (Einstellung, Entscheidung offen): Meldung, zweite Quest, Platznamen und die fünf inaktiven
  Schnellplätze ausgeblendet; Statuskreise nur bei Änderung oder kritisch; Zahlen bleiben.
- **Aus**: nur Zielpunkt, Hinweis, Gegner (ESRPG `ToggleHUD` vorhanden).

## 3. Optik

- **Schrift:** Titel/Zahlen `Oswald` 500, Fließtext `Source Sans 3` 400/600 (beide OFL; Umlaute prüfen, Englisch braucht ~30 % mehr Platz, Felder mit Umbruch).
- **Farben:** Text `#EFE9DC`, Nebentext `#C9C2B4`, Gold `#D9A84A`, Leben `#C8382C`, Ausdauer `#D9B24A`, Hunger ocker (= Ausdauer-Gelb gedämpft), Durst `#4F8FD0`, Wärme `#E08A3A`, Kälte/Nässe `#6FB4E8`, Erfahrung `#8FB36A`, Kasten `rgba(8,8,10,.6)`, Linie `rgba(255,255,255,.35)`.
- **Leisten:** dunkler Grund, 1 px schwarzer Rand, 1 px heller Innenrand, Füllung mit leichtem Glanz oben; Lebensleiste mit Pfeilende und Kerben; nie dicker als 1,4 %.
- **Text:** ohne Kasten, Schlagschatten `0 1px 2px schwarz`; Kästen nur für Quest-Liste, Werkzeug, Hinweis.
- **Symbole:** eine Linienstärke, weiß, 24er-Raster; Quelle `Craft Resources Icons` (migrieren) oder eigene; keine Emoji.
- **Ton:** kurze Materialklänge (Leder, Eisen, Pergament), kein Piepen.

## 4. Abbildung auf ESRPG (für die Umsetzung, Paket 13 bzw. früher)

| HUD-Teil | Quelle | Weg |
|---|---|---|
| Leben, Ausdauer, Zahlen | `UI_CharacterState` (Funktionen `UpdateHealth/Energy`) | Kind-Widget mit neuer Optik, gleiche Werte; Hunger/Durst-Balken ausblenden |
| Statuskreise | `BPI_Player.GetCharacterHunger/Thirst_BPI`, `AC_AshTemperature`, `AC_AshWater` (Nässe) | neues `WBP_AshStatusRings` |
| Gruppe | Spielerliste im GameState, Leben über `BPI_Player` | neues `WBP_AshParty` (nur Client) |
| Kompass | Spieler-Yaw, Marker-Positionen (Lager/Flagge, Mitspieler, Grab, Questziel) | neues `WBP_AshCompass`; ESRPG `UI_Minimap` bleibt aus |
| Zeit/Wetter-Pille | `WBP_AshSurvivalInfo` (heute Text) | umbauen auf Pille mit Symbol (Beschluss Wetter E2) |
| Quest | `UI_ActiveQuests` | Kind-Widget, Titel/Ziel umgefärbt, zweite Quest blass |
| Schnellleiste | `UI_Hotbar` | Kind-Widget: Nummer, Anzahl, Haltbarkeit, Name |
| Log | `PickedItemsBox`, `AddEventMessage` | Position unten links, Serifen-Kursiv raus, Symbol + Text |
| Werkzeugkasten | Ausrüstung über `BPI_Player` | neues kleines Widget |
| Tasten | ESRPG `UI_InteractionSwitcher` + eigene Kontextliste | Kind-Widget |
| Gegner | `UI_WorldCharacterState` | Kind-Widget, nur bei Zielerfassung (`AC_AshLockOn`) |
| Dichte | `BP_GameSave_Settings` (neue Variable) + `ApplyLocalSettings` | Umschalter in den Ash-Einstellungen |

Regel aus dem Plan bleibt: ESRPG-Logik nicht anfassen, nur Kind-Widgets, Texturen und Materialien.

## 5. Offen (nächste Runden)

1. **Fenster** in Witcher-3-Art (Inventar mit Figur und Raster, Tagebuch als Buch, Karte handgezeichnet mit Aufdecken, Werkbank): eigene Bildrunde.
2. Dichte als Einstellung oder fest „Voll“.
3. Welt-Mana: nur in der Mana-Sicht (Glut-Rahmen) oder dauerhaft klein.
4. Siegel-Risse im Medaillon und Kompass (Idee aus der Ideensammlung).
5. Schriftprobe mit Umlauten im Spiel; Alternative zu Oswald, falls zu „modern“.
6. Zeitpunkt: HUD-Umsetzung in Paket 13; die vorher entstehenden Fenster (Berufe, Fertigkeiten) bekommen schon Kasten-, Schrift- und Farbwerte aus Abschnitt 3.
