# Interface-Vorgabe HUD „Hexer-Grundriss“ (Stand 07.10.2026, 11:30, nach zwei Prüfdurchgängen)

Ergebnis der drei Bildrunden vom 06.10.2026 (siehe `docs/analysis/2026-10-06-brainstorm-interface.md` §10 und
`docs/reference/hud-vorbilder.md`). S7even hat Vorschlag **19 „Synthese A: Hexer-Grundriss“** als Grundlage
gewählt (Seite „Ash Interface Runde 3“, https://claude.ai/artifact/RxBN5sQX6e3k8t2Q1Ci7Yr). Diese Datei ist die
Arbeitsvorgabe für alle HUD-Teile; Fenster und Menüs stehen in `docs/proposals/2026-10-06-interface-vorgabe-fenster.md`
(Teil 1–3, 06./07.10.).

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
| Statuskreise | links 8,4 %, oben 7,0 % | Ø 2,4 % (46 px), Abstand 0,55 % | Reihenfolge fest: Hunger (ocker), Durst (blau), Temperatur (orange), Nässe (eisblau), Müdigkeit (grau-violett, Augenlid-Symbol, schließt sich mit dem Wert aus `AC_AshFatigue`); Füllung von unten nach Wert; kritisch (< 25 %) = roter Schein |
| Zustände | rechts neben den Statuskreisen, gleiche Höhe | Ø 1,6 % je Symbol | runde Eisen-Symbole in fester Reihenfolge Kalt, Erfrierend, Erschöpft, Blutung, danach ESRPG-Standard (z. B. Vergiftet); nur sichtbar, solange der Zustand wirkt; kein eigenes „Nass“, das zeigt der Nässe-Kreis |
| Gruppe | links 2,4 %, oben 10,6 % | Zeile je Mitspieler | Symbol, Name, Leiste 6 % × 0,4 % (grün); max. 3 Zeilen (Koop 4) |
| Kompass | Mitte, oben 1,2 % | 28 % × 2,6 % | 16 Striche, Buchstaben NW N NO (laufend), Marker: Lager, Mitspieler (grün), Grab, Questziel als gestrichelter Kreis („ungefähr“); keine Gegner |
| Meldung | Mitte, oben 4,6 % | eine Zeile | kursiv, blendet nach 4 s aus; nur Dichte „Voll“ |
| Zeit und Wetter | rechts 2,2 %, oben 2,2 % | Pille | „19:40 · Regen“ + Wettersymbol im Kreis; Tag nur im Tagebuch |
| Quest | rechts 2,2 %, oben 8,6 % | max. 26 % breit, rechtsbündig | Titel in Gold, Versalien; Ziel weiß darunter; zweite Quest blass (65 %) darunter, nur „Voll“ |
| Angeheftetes Rezept | rechts 2,2 %, direkt unter dem Quest-Block | eine Zeile, max. 26 % breit, rechtsbündig | Name + Zutaten-Zähler („Steinaxt · 2 von 3 Zutaten“, grün wenn alles da); nur solange ein Rezept angeheftet ist (Werkbank F), nur Dichte „Voll“ |
| Schnellleiste | Mitte, unten 2,2 % | **9 Plätze + 1 Zusatzfeld** (S7even 07.10., 19:50; vorher 6) à 4,2 % (81 px), Rahmen; Tasten 1–9; Zusatzfeld rechts abgesetzt = **Lichtplatz** (S7even 07.10., 20:30: „10ter Platz für Fackel oder sowas“): Fackel, später Laterne; statt Nummer ein Fackel-Symbol, Taste F nimmt das Licht in die Hand und legt es wieder weg (zurück zum vorigen Platz); kein harter Filter im Slice, leerer Platz zeigt blass das Fackel-Symbol | Nummer oben links, Anzahl unten rechts, Haltbarkeit als Strich, Name darunter (nur „Voll“); aktiver Platz goldener Rand |
| Log | links 2,2 %, unten 2,6 % | bis 3 Zeilen | Aufgesammeltes („+ 6× Stein“) und Berufs-Erfahrung („+2 Erfahrung Holz“), blendet aus |
| Werkzeugkasten | rechts 2,2 %, unten 8,6 % | Kasten | Symbol, Name, Haltbarkeitsstrich des gehaltenen Werkzeugs/der Waffe |
| Tasten | rechts 2,4 %, unten 2,6 % | 3 Zeilen | „Aufheben E · Inventar Tab · Karte M“ (Mana-Sicht Q nach dem Erwachen), Taste als Kästchen; kontextabhängig |
| Gegner | über dem Kopf | Name + Stufe, Leiste 6 % × 0,45 % | nur bei Zielerfassung oder Treffer; keine Boss-Leiste oben |
| Zielpunkt | Bildmitte | Ø 0,45 % (9 px) | weißer Punkt mit Schatten, in Ich- und Dritte-Person gleich |
| Hinweis | Mitte, 57 % Höhe | Kasten | Taste im Kästchen + Text („E Zettel aufheben“) |
| Setz-Hinweis | Mitte, über der Schnellleiste | Kasten | nur während der Platzierung eines Bauteils: Name, „noch 5 im Stapel“, Tasten Leer Setzen · R Drehen · Esc Abbrechen, Flaggen-Hinweis in Rot (Ergänzung 07.10.: Hausteile sind Gegenstände, Fenster-Vorgabe §10) |

Frei bleiben: die Bildmitte (außer Zielpunkt/Hinweis/Gegner), der Streifen zwischen Gruppe und Log links, der
Bereich zwischen angeheftetem Rezept und Werkzeugkasten rechts.

### 1a. Lebensanzeige für U4a (S7even 05.11.2026, ersetzt die Zeilen Siegel, Lebensleiste, Ausdauer, Statuskreise und Zustände oben)

Gewählt nach acht Runden auf der Seite „Ash Lebensanzeige“ (https://claude.ai/artifact/PhPC9QhQBxtmYymyZ3taZs, Fassung „Endfassung“, Notiz „mehr Glimmen bei Gefahr, sonst passt es“). Werte aus `BPC_PlayerStatsComponent`.

| Teil | Position und Größe | Farbe | Sichtbar |
|---|---|---|---|
| Siegel | links 2 %, oben 4 %, Ø 4,4 % | Konzept-Siegel A | immer; glimmt kräftig (Schein 1,6 %, pulst 1,4 s) in der Farbe der Gefahr bei Blutung, Gift, Kälte, Hitze oder einem Wert ≤ 25 |
| Lebenslinie | 0,9 % rechts vom Siegel, 15 % × 0,46 %, goldene Endkappe 0,08 % | `#C8382C`, Trefferspur `#EFE9DC` 78 %, zieht 0,7 s nach | immer; Zahl 0,72 % Oswald rechts daneben |
| Ausdauerlinie | darunter, 11,7 % × 0,3 %, Endkappe | `#D9B24A` | immer, keine Zahl |
| Rauten | Reihe unter den Linien, je 1,6 %, Abstand 1 %, Zahl 0,7 % darunter | Hunger `#B8933C`, Durst `#4F8FD0`, Kälte `#6FB4E8`, Hitze `#E08A3A`, Gift `#8FB36A`, Luft `#9FD3E6`; Füllung = Stand | Hunger oder Durst < 50, Temperatur < 5 °C oder > 32 °C, Gift > 0, Luft nur unter Wasser; pulst ab ≤ 25; Ein- und Ausblenden 0,4 s |
| Zustände | hinter den Rauten, feiner Trennstrich, je Ø 1,75 % | Farbe des Zustands | solange er wirkt |

- Kein Gewicht, kein Schaden, keine Rüstung im HUD (S7even 05.11.); sie stehen im Inventar unter der Figur.
- Ausdauer nicht an der Figur (S7even 05.11.). Keine Statuskreise mehr, Müdigkeit kommt ab U6 als Raute.
- Die Zahl am Leben liegt mit 0,72 % bewusst unter der Untergrenze aus §3 (0,8 %), weil die Zahlen kleiner sein sollen.

**Schnellleiste für U4a bestätigt (S7even 05.11.2026, Seite „Ash Schnellleiste“ https://claude.ai/artifact/5wW7xH4atNiytf6unmVUBK, Fassung „Nach der Vorgabe vom Oktober“):** genau die Zeile „Schnellleiste“ in §1 (9 Plätze à 4,2 %, Nummer, Anzahl, Haltbarkeit, goldener Rand, Name darunter, Lichtplatz F abgesetzt), dazu eine Brennleiste unter dem Lichtplatz, solange das Licht brennt. In den Plätzen stehen die **echten Gegenstandsbilder** (Item-Icons aus U3a), keine Strichsymbole. Dieselbe Leiste steht in allen Fenstern an derselben Stelle (Herstellen Fassung 4).

## 2. Dichte

- **Voll** (Standard): alles oben.
- **Schlank** (Einstellung, Seite „Spiel“ in den Einstellungen, Fenster-Vorgabe §17): Meldung, zweite Quest, Platznamen und die fünf inaktiven
  Schnellplätze ausgeblendet; Statuskreise nur bei Änderung oder kritisch; Zahlen bleiben. Zustände bleiben in allen
  Dichten sichtbar, weil sie nur bei Wirkung erscheinen.
- **Aus**: nur Zielpunkt, Hinweis, Gegner. Umschalten über die Einstellung „HUD-Dichte“ (Fenster-Vorgabe §17); ~~ESRPG `ToggleHUD` auf Tab~~ geht seit 07.10. nicht mehr, weil Tab das Inventar öffnet – eine Schnelltaste für „Aus“ ist offen (Vorschlag H, Entscheidung S7even).

## 3. Optik

- **Schrift:** Titel/Zahlen `Oswald` 500, Fließtext `Source Sans 3` 400/600, Erzähltext (Tagebuch, Schlafblende, Slice-Ende, Zettel) `Cormorant Garamond` 400 (alle drei OFL; Umlaute prüfen, Englisch braucht ~30 % mehr Platz, Felder mit Umbruch).
- **Schriftgröße** (in % der Bildschirmbreite, Klammer = 1080p): Grundgröße 1 em = 1,0 % (19 px), darauf beziehen sich die em-Angaben der Fenster-Vorgabe; Zahlen an Leisten 1,0 % (19 px), Quest-Titel 1,15 % (22 px), Quest-Ziel 0,95 % (18 px), Meldung 1,2 % (23 px), Log 0,9 % (17 px), Gegner-Name und -Stufe 0,9 % (17 px), Platznamen und Tastenhinweise 0,8 % (15 px); Untergrenze im HUD 0,8 % = 15 px; die Einstellung „Textgröße“ (Fenster-Vorgabe §17) skaliert die Grundgröße.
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
| Zeit/Wetter-Pille | `WBP_AshSurvivalInfo` (heute Text) | umbauen auf Pille mit Symbol (Beschluss Wetter E2); die Müdigkeit aus `WBP_AshSurvivalInfo` wandert in den fünften Statuskreis |
| Zustände | ESRPG `ActiveStatusEffectsBox` in `UI_HUD` | Kind-Widget nur verschoben und umgefärbt, Symbole aus Paket 13 (Plan Teil 2 Task 6) |
| Quest | `UI_ActiveQuests` | Kind-Widget, Titel/Ziel umgefärbt, zweite Quest blass |
| Angeheftetes Rezept | Rezeptzeile aus der ESRPG-Bauplantabelle (`DT_Blueprints`, RequiredItems), Bestand über `BP_ContainerComponent.CheckRequiredItems`/`GetItemList` des Spieler-Inventars (wie `UI_SelectedBlueprintInfo`) | neues `WBP_AshPinnedRecipe`, nur Client; Anheften siehe Fenster-Vorgabe §5 |
| Schnellleiste | `UI_Hotbar` | Kind-Widget: Nummer, Anzahl, Haltbarkeit, Name |
| Log | `PickedItemsBox`, `AddEventMessage` | Position unten links, Serifen-Kursiv raus, Symbol + Text |
| Werkzeugkasten | Ausrüstung über `BPI_Player` | neues kleines Widget |
| Tasten | ESRPG `UI_InteractionSwitcher` + eigene Kontextliste | Kind-Widget |
| Gegner | `UI_WorldCharacterState` | Kind-Widget, nur bei Zielerfassung (`AC_AshLockOn`) |
| Dichte | `BP_AshSettingsSave` (Slot „AshSettings“), neue Variable `AshHudDensity` + Setter in `BFL_AshSettings` | Umschalter in den Ash-Einstellungen (Fenster-Vorgabe §17) |

Regel aus dem Plan bleibt: ESRPG-Logik nicht anfassen, nur Kind-Widgets, Texturen und Materialien.

## 5. Offen (nächste Runden)

1. **Fenster und Menüs:** erledigt 06./07.10. (Inventar 17, Tagebuch 18, Karte 19, Werkbank 20, Spiel-Fenster, Hauptmenü bis Slice-Ende) in `docs/proposals/2026-10-06-interface-vorgabe-fenster.md`; offen bleibt dort nur §20.
2. ~~Dichte als Einstellung oder fest „Voll“.~~ erledigt 07.10. (Menü-Runde, Einstellungen = Vorschlag 8): Dichte ist eine Einstellung (Voll · Schlank · Aus, Standard Voll), Feld `AshHudDensity` im Ash-Slot „AshSettings“, siehe Fenster-Vorgabe §17.
3. Welt-Mana: nur in der Mana-Sicht (Glut-Rahmen) oder dauerhaft klein. → Plan Paket 13 Task 3: nur in der Mana-Sicht (`WBP_AshManaFrame`).
4. Siegel-Risse im Medaillon und Kompass (Idee aus der Ideensammlung).
5. Schriftprobe mit Umlauten im Spiel; Alternative zu Oswald, falls zu „modern“.
6. Zeitpunkt: HUD-Umsetzung in Paket 13 (seit 07.10. das Interface-Paket, Plan `docs/superpowers/plans/2026-10-07-ash-interface-paket13.md`); die vorher entstehenden Fenster (Berufe, Fertigkeiten) bekommen schon Kasten-, Schrift- und Farbwerte aus Abschnitt 3.
