# Übergabe U4b Menüs: Rest nach der Abnahme-Runde (09.11. nachts)

## Worum es geht
Kapitel U4b Menüs ist gebaut und in der Abnahme-Runde des Überwachers. Es fehlen vier Punkte, danach folgt der Abschluss. Einzelheiten zu allem Gebauten stehen im [Bericht U4b](2026-11-08-u4b-bericht.md). Das Bauskript ist `Tools/u4b_menue.py`; jeder Abschnitt wird mit `ue_remote.py "G:/Game/Tools/u4b_menue.py <abschnitt>"` gestartet.

## Stand
Fertig und eingecheckt (H:\ASH bis 12909d2, G:\Game bis a41bd7aec):
- Währung: Kupfer, Silber, Gold mit eigenen Münzbildern. Im Rucksack-Fach ein Münzstapel ohne Zahl.
- Rucksack: zeigt den Steam- bzw. Rechnernamen.
- Händler-Korb: Ziehen, − / +, Zusammenlegen; Posten zweizeilig.
- Meldungen: Inventar-Meldungen deutsch und kurz, Tastenhinweis „Zurück“.
- Feuer-Fenster: Bilder in „Im Feuer“ und „Fertig“.
- Testinsel: „Neues Spiel“ startet auf der Testinsel.
- Matrix-Meldung behoben.
- Steinpilz: nutzt vorläufig das Hallimasch-Modell.
- Hörprobe: 397 Klänge.

Offen:
1. **Feuer:** je ein Bild vom Ofen (`AshT_6_Furnace`) und vom Herausnehmen eines fertigen Stücks per Klick aus „Fertig“.
2. **Sieben Menü-Klänge**, gewählt von S7even (Ablage `/Game/Ash/Audio/UI/` freigegeben):
   - Öffnen: Altes Ash (Behälter) `SFX_Bag_Open`
   - Schließen: Altes Ash (UI) `SFX_Inventory_Close`
   - Klick: Ash-Grundpaket `WAV_UI_Click_01`
   - Überfahren: Altes Ash (UI) `SFX_Click_1_001`
   - Kauf: Altes Ash (Handlungen) `SFX_Take_Coins_1`
   - Fehler: Ultimate Survival Pack (Fab-Cache) `WAV_BlockedHit`
   - Reiter wechseln: Altes Ash (Handlungen) `SFX_Scroll_4`

   Quellen: `G:\Game\Ash\Content\EasySurvivalRPG\Audio\Sounds\…`, Fab-Cache `C:\ProgramData\Epic\EpicGamesLauncher\VaultCache\Ultimated9feb7647d8eV9\data`, H:\ASH `Ash/Shared/BaseAssets/Audio/Sounds/Effects`. Die gleich lauten MP3s liegen in `G:\AshLager\Hoerprobe\Menue`.

   Einbau so: Klänge gleich laut als Ash-Assets anlegen, mit Sound-Klasse UI bzw. Effekte, damit der Lautstärkeregler greift. Dann anbinden:
   - Öffnen und Schließen: Fensterkasten, Pause, Rucksack.
   - Klick: Knopf-Baustein.
   - Überfahren: MenuItem, Knöpfe, Zeilen.
   - Kauf: „Handel abschließen“.
   - Fehler: „Dafür reichen deine Münzen nicht“ und gedimmte Einträge.
   - Reiter wechseln: Q/E und Reiterzeilen.

   Herkunft in `lager-lizenzen.md` eintragen (ESRPG, Ultimate Survival Pack von Fab). Beleg über Prüfschritte bzw. Log-Zeilen.
3. **Fensterprüfung grün:** `Tools/ash_fenster_pruefung.py`, zuletzt 47/52. Rot sind „Kiste öffnet mit E“, „Q blättert an der Kiste nicht“, „Shift+G lagert alles ein“, „Tab schließt die Kiste“ und „E blättert an der Werkbank nicht“.
   - Einzeln nachgestellt (Pause auf und zu, zweimal C, dann E an der Kiste) öffnet die Kiste richtig.
   - Vermutung: Im vollen Lauf kommt das E nicht an der Kiste an. Danach öffnet Tab den Rucksack, und das E an der Werkbank blättert im Fenster-Ring weiter.
   - Prüfen, was sich seit dem grünen Lauf (50/50) geändert hat: Währung, Münz-Fach, Feuer-Fenster, Rucksack-Münzzeile.
4. **Abschluss:** Handtest-Seite (Artifact 4PbY8G4N9MsVVBbjVWHzrf) und `docs/tests/2026-11-08-u4b-handtest.md` nachziehen (Punkt 15: Münzbilder; Punkt 16: Korb; Punkt 21: Feuer). Danach Bericht, STAND (eine Zeile, höchstens 400 Zeichen) und ROADMAP.

## Was der nächste Chat zuerst tut
1. Prüfen, ob Play läuft; `git fetch` und `git status` in G:\Game und H:\ASH.
2. Punkt 3 (Fensterprüfung) zuerst laufen lassen, weil er den Ist-Stand zeigt. Danach die Punkte 2, 1 und 4.

## Ursache der Editor-Hänger (gefunden 09.11. vormittags, Leitung U4a/U4b)
- Ein Speicherabbild des hängenden Editors (`H:/ASH/Saved/qa/haenger_20261109_081139.dmp`) zeigt den Spiel-Thread wartend in `steamclient64`. Aufgerufen wurde das über AdvancedSteamSessions aus `W_Inventory.EigenerNameK`. Diese Funktion holte den Rucksack-Namen bei jeder Aktualisierung des offenen Rucksacks neu von Steam.
- Kurze Wartezeiten verschluckten Tasten (die roten Punkte der Fensterprüfung), lange ließen den Editor hängen. Die 3D-Figur und die Werkzeug-Aufrufe waren nur der Zeitpunkt, nicht die Ursache.
- Behoben: Der Name wird nur einmal geholt und gemerkt (H:\ASH 2db4abe, Abschnitt `inv_name_einmal`). Danach lief die Fensterprüfung zweimal mit 52/52.
- Regel: Die Steam-API (AdvancedSteam) nie in Tick oder in häufigen Aktualisierungen aufrufen. Beim nächsten Hänger zuerst ein Abbild ziehen, dann beenden.

## Regeln (Lehren dieser Nacht)
- **Editor-Hänger:** Der Editor hing fünfmal und war einmal ganz weg. Jedes Mal war der Fenster-Ring offen (Rucksack oder Feuer, mit 3D-Figur), und dann kam ein Werkzeug-Aufruf: Play beenden, `AppActivate`, Slate-Abfragen (Windows, WaitFor) oder ein Python-Aufruf. Darum:
  - Kein `AppActivate`.
  - Vor jedem Play-Ende und vor Slate-Abfragen das Fenster mit Tab schließen.
  - Bilder lieber über die Prüfskripte oder ohne Fokuswechsel aufnehmen.
  - Nie `get_pin_value` über alle Pins großer Komponenten.
- **Neustart:** Hängt der Editor (antwortet nicht, CPU fast 0), ihn hart beenden und neu starten. Bei „Restore Packages“: Skip Restore, wenn nur Lesespuren aufgeführt sind.
- **Bekannter Fehler:** Die Ensure „OriginMax“ beim Play-Start gibt es seit 05.11. (steht in STAND). Sie ist nicht der Hänger-Grund; nicht danach suchen.
- **Ganze Graphen:** Paket-Graphen nicht ganz per DSL zurückschreiben, das Lesen benennt einzelne Aufrufe falsch. Lieber knotengenau einhängen (`nach_knoten_einhaengen` im Skript).
- **Server-Aufrufe aus Python:** über `TimerDynamicDelegate` auslösen; direkt aufgerufen laufen sie nur lokal.

## Offene Fragen an S7even
- Die acht übrigen Tastenhinweise im Fenster-Ring (Use, Menu, Drop, Drop all, Destroy, Take all, Sort, Tabs): auch eindeutschen?
- C9 Fertigkeiten/Tagebuch: S7even bat um eine genauere Erklärung.
- Münzmodell am Boden (noch der Geldschein `SM_Cash`): Münzen aus dem Lager holen?
- Löschfrage: Test-Spielstand `SAVE_36BC…` und die alten MP3s der ersten Hörprobe in `G:\AshLager\Hoerprobe\Menue`.
