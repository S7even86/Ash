# Prüfung Texte und Schrift (28.10.)

Auftrag S7even: das ganze Projekt nach Übersetzungsfehlern und Schriftfehlern absuchen, auch nach altem Schriftstil.
Geprüft ohne Editor (der Bau-Chat arbeitete gleichzeitig darin). Grundlage: die Übersetzungsdateien
`Ash/Content/Localization/Game/{de,en}/Game.po` (5401 Texte, gesammelt 28.10. 00:28, gefüllt 07:44, `.locres` 08:18),
die Textquellen in `Tools/ash_tables` und `Tools/sprache`, die Unterlagen in `docs/` und die Fenster-Dateien in `Ash/Content`.

## Gebaut
Erst nur geprüft (Commit 9421d2d39). Danach behoben (S7even 28.10.: „Erst Schrift prüfen“, dann Erlaubnis, alles zu beheben):
- **Übersetzungen** (Commit 9b015835b und Nachtrag): `po_fuellen.py` suchte die deutschen Fassungen über das `msgid` der deutschen
  Datei, dort steht aber die englische Fassung. Jetzt gilt der Ausgangstext aus `en/Game.po`. Dadurch sind 352 Texte deutsch,
  die trotz Wörterbuch englisch waren (alle Qualitätsstufen wie „Holzhammer (gut)“, 35 Fertigkeiten, Werte, Reparatur-Tooltip,
  ESRPG-Rückfragen). Nebenbei behoben: Ausrüstungsplatz „Brust“ hieß „Truhe“. Neu im Wörterbuch: Englisch für die drei Bauteil-Sätze
  (262 Texte) und sieben Einzelsätze, „+25 % health over 5 s“, Deutsch für Stall-Anzeigen (Wachstum, Ei legen, Zucht, Küken schlüpft,
  Paarung), „Spiel laden/speichern“, drei Bauplan-Hinweise und die ESRPG-Platzhalter. Ablauf: füllen, kompilieren, sammeln, füllen,
  kompilieren (deutsche Fassungen greifen erst, wenn die englische Vorlage beim Sammeln schon stimmt).
- **Schreibfehler:** „Strohbüschel“ statt „Stroh-Strohbüschel“ (Namensregel `hausteile_plan.name` mit Selbsttest; bis zum nächsten
  `apply_hausteile`-Lauf über das Wörterbuch), „dir aufhelfen“ (`ash_ui_strings.csv`, bis zum nächsten `setup_ui_style.py` über das
  Wörterbuch), „Bauplan: Bild“ für die zwölf Bilder-Pläne.
- **Alte Schrift:** `Tools/restyle_esrpg_templates.mjs` stellt 16 weitere Vorlagen fest um (Schadenszahlen, Namensschild und Leben
  über Wolf, Testpuppen, Tieren und Mitspieler, Stall-Anzeige, Emote-Menü, Fackel-Schalter, Codeschloss, Hammer-Menü-Mitte, Chat,
  Warteschlange, Tooltip-Werte, Koop-Sitzungszeilen, Dialog). Neu: Schrift-Variablen (`UI_Button.TextFont`, `UI_Value.NameTextFont`/
  `ValueTextFont`) im Klassen-Standard und an 55 eingebauten Knöpfen in 23 Fenstern (Pausemenü, Speichern, Laden, Rückfrage, Stationen,
  Tagebuch …), Filter `--nur`. 40 Vorlagen gesichert unter `Ash/Saved/VendorBackup/2026-10-28-vorlagen/`, Liste in `docs/reference/esrpg-lehren.md`.
- **Prüfung** `Tools/check_schrift.py` (ASH-SCHRIFT): zählt alle Textfelder der Play-Welt, legt jede umgestellte Vorlage an, trifft die
  Testpuppe A, öffnet Pausemenü › Speichern und die Beenden-Rückfrage – **PASSED** (Testgelände, 1 Spieler). Gegenprobe
  `check_windows.py` (Entwicklungslauf): Inventar 0 von 146, Tagebuch 0 von 51 Textfeldern in alter Schrift, Tooltip nach 0,11 s in Ash-Schrift.
- Vorprüfung ohne Editor durch sieben Prüfer und eine Gegenprüfung (Workflow), Ergebnis in den Abschnitten 5 und „Offen“.

## Entscheidungen
- Übersetzungen nur über die Lokalisierung (Wörterbuch, `.po`), keine Tabellen-Änderung – so wie im Sprach-Plan vom 19.10.,
  und weil der Bau-Chat gleichzeitig an den Bauteil-Tabellen arbeitete.
- ESRPG-Fenster, die der HUD-Sweep beim Öffnen färbt, bleiben so; dort nur die Knopf-Schrift fest umgestellt (`VAR_ONLY`).
- Fenster mit fremden, nicht committeten Änderungen (UI_MainMenu, UI_LoadingScreen, die Ash-Menüs) nicht angefasst.

## Gelernt
- In `de/Game.po` steht als `msgid` nicht der Ausgangstext, sondern die englische Fassung zum Zeitpunkt des Sammelns.
  Der echte Ausgangstext steht in `en/Game.po`. Ist `msgstr` in `de` leer, zeigt das deutsche Spiel den Ausgangstext
  (geprüft: `de/Game.locres` enthält „Dein Rucksack“, nicht „Your backpack“).
- Fast alle fehlenden Übersetzungen stehen schon in `Tools/sprache/offen.csv` (Arbeitsliste von `po_fuellen.py`, 876 Zeilen).
- Ein Knopf (`UI_Button`) setzt seine Beschriftung beim Aufbau aus der Variable `TextFont`. Umfärben zur Laufzeit hält darum nur bis
  zum nächsten Aufbau. Nach einer Änderung am Klassen-Standard halten schon geladene Fenster im laufenden Editor die alte Kopie.
- In Unreal-Python gibt es kein verzögertes Spawnen (`begin_deferred_actor_spawn_from_class`) und kein `WidgetBlueprintLibrary`;
  Widgets legt man mit `get_default_object(unreal.WidgetLibrary).call_method("Create", …)` an. BP-Aufzählungen lassen sich nicht als
  Zahl an `call_method` geben – ein echter Treffer über `BP_DamageSystemLibrary` ist der bessere Auslöser.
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
1. **Einfache Tooltips in Engine-Schrift (Roboto): erledigt 01.11.** Neue Funktion `BFL_AshUI.SetAshTip` zeigt sie über `UI_DescriptionToolTip`.
   Getauscht: Filter-Symbole im Inventar (`WBP_AshInvFilter`), Halskette/Ringe (`WBP_AshFigure`), Reparieren-Knopf (`WBP_AshHUD`), `BtnFill` in
   `WellContainer`/`WaterStorageContainer` (`Tools/archiv-altes-ash/fix_tooltips_ash.mjs`). `BtnRepair`/`BtnRepairAll` in `WBP_AshWorkbenchContainer` bleiben: Die Knopfzeile ist
   zugeklappt, ihre Tooltips erscheinen nie. Beim echten Überfahren im Bild gesehen.
2. **Namensfeld der Figur: erledigt 01.11.** Es war belegt Roboto Bold 24, weil `setup_figur.py` die Schrift von `FVal0` kopierte, das erst zur Laufzeit Ash-Schrift bekommt.
   Jetzt Source Sans Bold 19, `check_schrift.py` prüft es.
3. **UI_MainMenu: überholt, nichts zu tun.** Gemessen 01.11. in `L_AshMainMenu`: Startseite ohne Roboto und ohne sichtbare alte Schrift, 76 Felder Oswald, 13 Source Sans.
   51 Felder in `F_ESRPG` sind versteckt (`UI_GameSettings` und andere). `--nur=UI_MainMenu` tut nichts, `UI_MainMenu` steht in keiner Liste des Skripts.
4. **Schadenszahlen-Einstellung:** Das Ash-Menü „Schadenszahlen: Aus“ ist nicht angeschlossen; ob Zahlen erscheinen, entscheidet ESRPGs
   `ShowFloatingText` (auf diesem Rechner an). Der Hilfetext sagt „wirkt ab Paket 14“ – dort mit anschließen.
5. **`check_windows.py` ist veraltet** (Stand 09.10.): erwartet deutsche Titel und Herstellen Fassung 2; Play zeigt die englische Fassung.
   Die Schrift-Teile sind grün, der Rest braucht eine Nacharbeit der Prüfung.
6. Nicht im Spiel gesehen: Mitspieler-Namensschild im Koop (2 Spieler) und Koop-Sitzungszeilen mit gefundener Welt – die Vorlagen sind
   umgestellt und einzeln geprüft (`check_schrift.py` legt sie an).
7. Frage an S7even: Soll „Quest“ im Deutschen „Aufgabe“ heißen? (Filter und Aufgaben-Fenster sagen „Quest“.)
