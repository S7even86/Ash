# Übergabe Hauptmenü-Umbau (11.11.2026, nach Aufgabe 3)

## Worum es geht
Neues Hauptmenü nach [Plan](../superpowers/plans/2026-11-10-hauptmenue-umbau.md) und [Entwurf](../superpowers/specs/2026-11-10-hauptmenue-ablauf-design.md). Bau in `H:\ASH`, Skripte in `G:\Game\Tools`.

## Stand
- Aufgabe 1 fertig (Texte `hm.*` in ST_AshUI 2504 Einträge, `BFL_AshMenuDaten` mit Platzhaltern, `hm_pruefung.py basis` 9/9).
- Aufgabe 2 fertig: `WBP_AshWorlds` (Listen-Seite, `hm_pruefung.py worlds` 13/13, Bilder in `H:/ASH/Saved/qa/hm/`). Enter nutzt echte Spielstände nur, wenn der Schlüssel existiert; Platzhalter-Welten tun nichts.
- Aufgabe 3 Teil: Band mit sechs Einträgen, `ContinueZeile`, Name unten rechts, kleine Schriften. Bild 1920 ok. Offen: Klickprüfung aller Einträge, Eintrag Characters ruft noch eine Platzhalter-Zeile (wird `CharactersAuf`, sobald `WBP_AshCharacters` existiert: `hm_menue.py band` neu laufen lassen).
- Git: H:\ASH `915f24f`, `9d21c70`; Tag `vor-hauptmenue-umbau`.

## Was der nächste Chat zuerst tut
1. Plan, Entwurf, diese Datei lesen. Bilder-Seite: https://claude.ai/artifact/EtP9YwMNVjNA4UZmRDVn6V (mit dem Artifact-Werkzeug lesen).
2. Aufgabe 4 (New World), 5 (Backups), 6 (Join Co-op), 7 (Characters), 9a, 8, 9, 10.
3. Bausteine: `Tools/hm_bausteine.py` (`listen_seite`, `listen_logik`, `zeilen_widget`, `zeilen_logik`), Muster siehe Worlds-Abschnitt in `Tools/hm_menue.py`. Backups und Characters sind dieselbe Listen-Seite mit anderen Daten.

## Werkzeuge
- `Tools/hm_ue.sh "<skript> <args>" [timeout] [versuche]` führt Editor-Skripte mit Wiederholung aus (anderer Chat im Play).
- `Tools/hm_play.sh [timeout] [zeilen] [wartesekunden]` + Plan `H:/ASH/Saved/qa/hm/plan.json` (Schritte siehe Kopf von `Tools/hm_play.py`): startet Play schwebend (StartPIE), macht Bilder (`pie_fenster_bild.ps1`), liest Texte/Lagen, stellt Spielstände beiseite und danach per Prüfsumme zurück.
- `hm_menue.py` Abschnitte: `st`, `bfl`, `worlds_designer`, `worlds_logik`, `main_auf <Funktion>=<Seite>`, `band`, `dsl_lesen`, `dsl_pruefen`, `graph_weg`.

## Regeln und Fallen (neu gelernt)
- Funktionen eigener Seiten immer eindeutig benennen (`Hm…`): `CallFunction|Name` bindet sonst an gleichnamige Funktionen fremder Widgets (SaveWindow, MainMenu). Nach jedem Schreiben `dsl_pruefen`.
- Erst alle Funktionen leer anlegen, dann Rümpfe schreiben; vorher EventGraph/OnKeyDown leeren. Funktionsname darf nicht gleich einem Widget-Namen sein.
- DSL schreibt keine Listen-Rückgaben: Datensätze als Zeichenketten (`;` Felder, `~` Datensätze).
- BFL-Funktionen sind unrein: Aufrufe nur in der DSL (bind), nicht als lose Knoten.
- Play: der Editor spielt in der Ansicht, wenn nicht über `StartPIE` mit `PlayMode_InEditorFloating` gestartet wird; Fenster heißt „NetMode: Server 0“. Ein anderer Chat („Eyelashes“) spielt zeitweise im selben Editor; `ash_pie.lock` älter als 15 Minuten gilt als verwaist.
- Python kann Array-Variablen nicht setzen: Test-Funktion `HmTest` an der Seite.

## Offene Fragen an S7even
Keine.
