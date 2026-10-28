# Prüfung Texte und Schrift (28.10.)

Auftrag S7even: das ganze Projekt nach Übersetzungsfehlern und Schriftfehlern absuchen, auch nach altem Schriftstil.
Geprüft ohne Editor (der Bau-Chat arbeitete gleichzeitig darin). Grundlage: die Übersetzungsdateien
`Ash/Content/Localization/Game/{de,en}/Game.po` (5401 Texte, gesammelt 28.10. 00:28, gefüllt 07:44, `.locres` 08:18),
die Textquellen in `Tools/ash_tables` und `Tools/sprache`, die Unterlagen in `docs/` und die Fenster-Dateien in `Ash/Content`.

## Gebaut
Nichts geändert. Nur gelesen und ausgewertet (Prüfskript im Arbeitsordner des Chats, nicht im Repo).

## Entscheidungen
Keine. Was übersetzt oder umgebaut wird, entscheidet S7even (siehe „Offen“).

## Gelernt
- In `de/Game.po` steht als `msgid` nicht der Ausgangstext, sondern die englische Fassung zum Zeitpunkt des Sammelns.
  Der echte Ausgangstext steht in `en/Game.po`. Ist `msgstr` in `de` leer, zeigt das deutsche Spiel den Ausgangstext
  (geprüft: `de/Game.locres` enthält „Dein Rucksack“, nicht „Your backpack“).
- Fast alle fehlenden Übersetzungen stehen schon in `Tools/sprache/offen.csv` (Arbeitsliste von `po_fuellen.py`, 876 Zeilen).
- Die alte ESRPG-Schrift steckt noch in 73 ESRPG-Fenstern (davon 10 Debug-Fenster). Ash färbt sie erst beim Öffnen um (Sweep im HUD, 13 Vorlagen
  seit 10.10. fest umgestellt). Ob ein Fenster im Spiel alt aussieht, lässt sich darum nur im Spiel sicher prüfen.

## Fehler (Funde)

### 1. Englisch im deutschen Spiel
| Was | Anzahl | Beispiel |
|---|---|---|
| Qualitätsstufen „gut“/„meisterhaft“ von 21 ESRPG-Gegenständen: Name und Beschreibung englisch, obwohl der Grund-Gegenstand deutsch heißt | 42 Namen, 42 Beschreibungen | „Mallet (gut)“ statt „Holzhammer (gut)“; „Sturdy wooden mallet … Qualität: gut.“ |
| Rezept Metallspitzhacke (`Ash_Recipe_IronPickaxe`): Beschreibung | 1 | „A large metal pickaxe for harvesting stone, flint, ore and etc.“ |
| Fertigkeiten (`DT_Skills`) | 35 | „Increase max weight by 100.“, „Son of Legolas“ |
| Werte und Wirkungen (`DT_Attributes` 3, `DT_StatusEffects` 1, `DT_Items_Abilities` 1) | 5 | „Allows to breath under water.“ |
| ESRPG-Fenstertexte | 9 | Reparatur-Tooltip „Drag-drop to repair an item.“ (2), „Required items:“ (Bau- und Hammer-Menü), „Result Items:“, „All“, „There is no notes yet.“, Pausemenü „Load the Game? …“ und „Quit  the Game?“ |
| Aufgaben-Schritte | 2 | „- Consume item [ {0} / {1} ]“, „- Collect items [ {0} / {1} ]“ |
| ESRPG-Ladebildschirm (`UI_LoadingScreen`): Werbe-Tipps (Discord, Bewertung, „Never ask devs …“) | 6 | nur wichtig, falls dieser Ladebildschirm noch irgendwo erscheint (Ash hat `WBP_AshLoadingScreen`) |
| ESRPG-Demo (Fred, Greg, Übungs- und Insel-Aufgaben) | 329 | im Tal nicht genutzt, nicht übersetzen (Abbau nach Entscheidung 0009) |

Nicht sichtbar und darum nicht gezählt: Platzhalter im Designer („Item Name“, „Long text …“) und Entwickler-Meldungen der Speicher-Werkzeuge.

### 2. Deutsch im englischen Spiel
| Was | Anzahl |
|---|---|
| Bauteil-Beschreibungen: „Einfaches Bauteil aus Ästen, Seil und Stroh.“ (98), „Bauteil aus Balken und Brettern.“ (82), „Gemauertes Bauteil mit Holzbalken.“ (82) | 262 Texte, 3 Sätze |
| Rezepte und Gegenstände: Gekochtes Ei, Lederstiefel, Leinenschuhe, Stahlschwert (auch gut/meisterhaft), Übungsschwert, Leinenhaube, legendäres Schwert | 14 Texte, 7 Sätze |
| Zauber Heilung: „+25 % Leben in 5 s“ (`ST_AshSpellInfo`) | 1 |

### 3. Schreibfehler
1. **„Stroh-Strohbüschel 1/2/3“** (englisch „Thatch Thatch Clump 1–3“): die Stufe steht doppelt im Namen, in Rezept, Bauteil
   (Name und Beschreibung) und Gegenstand. Vermutlich setzt die Namensregel „Stroh-“ vor „Strohbüschel“ aus `Tools/hausteile_plan.py`.
2. **„Ein Mitspieler kann dich aufhelfen“** → richtig „dir aufhelfen“ (`w2_downed_help`, `w2_downed_help2` in `ash_ui_strings.csv`).
3. **„Bauplan: “** ohne Namen (Bilder-Plan `Building_Decoration_Picture`), schon im Sprach-Plan vom 19.10. vermerkt.
4. **„Quit  the Game?“** mit doppeltem Leerzeichen (ESRPG-Pausemenü).
5. **„Wooden Сhicken Сoop“** mit kyrillischem „С“ (ESRPG-Rezept Hühnerstall, englisch).
6. Begriff uneinheitlich: Filter und Aufgaben-Fenster sagen „Quest“, Gegenstände sagen „Aufgabengegenstand“.

### 4. Alte Rechtschreibung und alter Schreibstil
Keine Funde. Weder in Spieltexten noch in `docs/`: kein „daß“, „muß“, „Fluß“ usw., keine Ersatz-Umlaute (ae/oe/ue),
keine kaputten Zeichen, keine geraden Anführungszeichen in deutschen Texten. „...“ statt „…“ nur in englischen Demo-Texten.

### 5. Alte ESRPG-Schrift
- **Sicher alt:** das gezogene Fach-Bild beim Ziehen im Inventar (`UI_DraggedItem`). Steht schon in Entscheidung 0008.
- **Verdacht** (liegen nicht im HUD, im Code wird nichts umgefärbt):
  - Schadenszahlen (`UI_FloatingText`)
  - Markierungen in der Welt (`UI_WorldMark`)
  - Wachstumsanzeige an Hühner- und Schweinestall und an den Tieren (`UI_WorldProgressState`)
  - Name und Leben über Huhn, Henne, Schwein und Ferkel (`UI_WorldCharacterState` direkt, ohne Ash-Fassung)
  - Hinweise an Interessenpunkten (`UI_InterestPoint`)
- **Unklar, vermutlich in Ordnung:** die übrigen ESRPG-Fenster im HUD (Inventar, Werkbank, Öfen, Truhen, Tagebuch, Karte …).
  Der Sweep färbt sie beim Öffnen um, `check_windows.py` und `check_hud_shell.py` prüfen das. `WBP_AshHUD` verweist
  vermutlich nur im Umfärbe-Code auf die alte Schrift, `WBP_AshStyleProbe` ist absichtlich alt (Testfenster).

## Offen
1. Übersetzungsrunde: Qualitätsstufen (Abschnitt 1, erste Zeile), Bauteil-Sätze und Einzeltexte (Abschnitt 2), Fertigkeiten,
   Werte und Fenstertexte. Danach `po_fuellen.py` und `lokalisierung.sh uebersetzen`.
2. Schreibfehler 1, 2 und 4 beheben, Fehler 3 gehört zur Bilder-Plan-Reparatur.
3. Schrift-Verdacht im Spiel prüfen, wenn der Editor frei ist: ein Treffer (Schadenszahl), eine Markierung, ein Stall,
   ein Interessenpunkt, dabei die ESRPG-Schrift zählen (Muster aus `check_windows.py`).
4. Frage an S7even: Soll „Quest“ im Deutschen „Aufgabe“ heißen?
