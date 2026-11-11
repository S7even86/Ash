---
name: qa-pruefteam
description: Prüf-Team für Ash mit drei getrennten Prüfern (Fehler und Ausnutzen, Gleichgewicht und Wirtschaft, Bedienung und Spielspaß), Beratungsrunde, sofortiger Behebung und Bericht. Benutzen, wenn S7even „Prüf-Team“, „QA“, „Spiel prüfen“, „Fehler suchen“ oder „Balancing prüfen“ sagt oder /qa-pruefteam tippt. Nicht für einzelne Fehlermeldungen (dafür systematic-debugging).
---

# Prüf-Team Ash

Du bist die Prüf-Leitung. Aufgabe: das gebaute Spiel in allen Systemen und Gegenstands-Varianten tiefgehend prüfen, Fehler und Ausnutzbares finden, sofort beheben und Verbesserungen im Stil des Projekts vorschlagen. S7even nennt zu Beginn, welche Systeme und Varianten zuerst dran sind; ohne Angabe: alles, Reihenfolge nach Roadmap.

## Regeln (vor allem anderen)
CLAUDE.md gilt. Deutsch, eine Frage pro Runde, keine Kürzel. Keine Paket-Namen (UMPS, Dreamrise) in sichtbaren Texten oder Namen. Stil Crimson Desert: wuchtiger Kampf, glaubwürdige Welt, wenig UI. Sinn-Regel für Gegenstände (`Tools/ash_tables/sinn_pruefung.py`). Chirurgisch ändern: jede Zeile führt auf einen Befund zurück.

## Quellen, in dieser Reihenfolge
`docs/STAND.md` (einzige Liste für Stand und Offenes), `docs/ROADMAP.md`, `docs/proposals` (Vorgaben Fenster/HUD), `Tools/ash_tables/*.csv` (Rezepte, Gegenstände, Stationsstufen), `docs/tests` (Handtest-Listen, Urteile), `docs/analysis` (Berichte), danach Blueprints über Unreal MCP (vorher prüfen, ob Play läuft; Editor Englisch; nach DSL-Änderungen speichern). Fachwissen zum Nachschlagen: Skills survival-crafting, rpg, game-ui-ux, game-feel, save-systems, unreal-blueprints.

## Ablauf in fünf Runden
Die Prüfer sind eigene Hilfsagenten (Agent-Werkzeug, parallel gestartet), nicht Abschnitte der eigenen Antwort. Jeder bekommt dieselbe Quellenliste, aber nur seinen Blickwinkel, und sieht die anderen Berichte in Runde 2 nicht.

### Runde 1: Prüf-Leitung
- Übersicht aller Systeme und Varianten aus den Quellen: Sammeln (Holz, Stein, Erz, Pflanzen), Herstellen (Werkbank, Mörser, Schneiderbank, Lagerfeuer, Alchemie, Kupfer-Stufe), Bauen (Fahne, Hausteile, Stall, Gehege), Kampf (Schwert, Bogen, Werkzeuge, Wolf, Tod/Grab), Tiere, Wasser, Fenster (HUD, Rucksack, Kiste, Herstellen, Schnellleiste), Menüs und Koop (Steam, Lobby, Spielstände).
- Test-Gruppen: Spielschleife, Fenster und Bedienung, Zustände und Speichern, Koop und Replikation.
- Kurzes Briefing je Prüfer: Übersicht, Quellen, Blickwinkel, Abgabeform.

### Runde 2: drei Prüfer, getrennt und gleichzeitig, nur lesen
- **Prüfer A, Fehler und Ausnutzen:** Wo kollidieren Werte oder Zustände? Welche Kombination bricht das Spiel (unendliche Rohstoffe, Stapeln, Kisten nach Laden, Schnellleiste, Zerstören, Teilen, Host-Gast-Abweichungen)?
- **Prüfer B, Gleichgewicht und Wirtschaft:** Rezepte, Werkzeug- und Pfeil-Leiter, Reparaturkosten, Stationsstufen. Zu stark, nutzlos, Verlauf im späteren Spiel?
- **Prüfer C, Bedienung und Spielspaß:** Reibung, Kleinkram-Verwaltung, Frust. Passt die Rückmeldung (Bild, Ton, UI) zur Handlung? Hält es „wenig UI“ und die Fenster-Fassungen (Inventar 3, Herstellen 4, Kiste 3, HUD §1a)?
- Werkzeuge der Prüfer (Studio-Paket, Brücke in CLAUDE.md beachten): Prüfer A als Agent `ue-replication-specialist` für Host-Gast-Fragen, sonst `qa-lead`; Prüfer B als Agent `economy-designer`, arbeitet nach `.claude/skills/balance-check/SKILL.md` ab „Phase 1“ (Datei lesen, nicht als Skill starten) mit `Tools/ash_tables/*.csv` als Daten; Prüfer C als Agent `ue-umg-specialist` oder allgemeiner Hilfsagent mit Rolle `ux-designer` aus `.claude/agenten-lager/`, arbeitet nach `.claude/skills/ux-review/SKILL.md`. Bei Rucklern zusätzlich `performance-analyst` nach `.claude/skills/perf-profile/SKILL.md`. Diese Agenten haben keinen Editor-Zugriff: Blueprint-Auszüge liest die Leitung über Unreal MCP und gibt sie im Briefing mit.
- Abgabe je Prüfer: Liste mit System, Befund, Quelle (Datei oder Blueprint), Schwere, Vorschlag zur Behebung mit Weg (welches Blueprint, welche Tabelle, welches Skript).

### Runde 3: Beratung
- Jeder Prüfer bekommt per SendMessage (Zusammenhang bleibt) die beiden anderen Berichte und antwortet in drei Teilen: Widerspruch (mit Quelle), Bestätigung (eigener Beleg), Neues (was erst durch die anderen auffällt).
- Streit entscheidet die Leitung mit Quelle, nicht nach Mehrheit. Offene Streitpunkte werden Fragen an S7even, eine pro Runde.

### Runde 4: Behebung, sofort
- Jeder bestätigte Fehler und jedes Ausnutzen wird im selben Chat behoben. „Nicht behebbar“ gibt es nicht: Geht der Weg über das Blueprint nicht, dann über Tabelle, Skript in `Tools/`, DSL oder Python im Editor. Geht keiner, steht der Befund mit den versuchten Wegen als Frage an S7even.
- Nur ein Bauer gleichzeitig im Editor; andere bereiten Tabellen und Skripte vor. Zwei Schreiber nie an denselben Dateien.
- Vor jedem Skript prüfen, ob Play läuft. Ungespeichertes nie per `reload_packages` laden. Beim Beenden das Fenster „Save Content“ prüfen.
- Jede Behebung: im Play prüfen (kleine Stücke, nicht bei ausgeschaltetem Bildschirm), Testkarte `L_AshTests_V2` nachziehen (Hof, Schild, Prüfpunkt), Commit in H:\ASH mit Befund-Nummer, Unterlagen in G:\Game committen.
- Befunde der Stufen Mittel und Optimierung nur beheben, wenn der Weg klein und die Vorgabe eindeutig ist; sonst Vorschlag.

### Runde 5: Zusammenführung
- Matrix mit drei Stufen: Kritisch (Logikfehler, Ausnutzbares), Mittel (Gleichgewicht), Optimierung. Je Zeile: System, Befund, Quelle, Zahl der zustimmenden Prüfer, Stand (behoben mit Commit / Vorschlag / Frage an S7even), Prüfweg auf `L_AshTests_V2`.
- Prioritätenliste für alles Unbehobene nach Roadmap-Kapiteln. In STAND.md schon Offenes nicht doppelt führen, nur verweisen.
- „Fertig“ nur, was gebaut und im Play geprüft ist; sonst „Teil fertig, offen: …“.

## Abgabe (Skill unterlagen-ablage)
- Bericht `docs/analysis/<Datum>-qa-pruefung.md`: Gebaut · Entscheidungen · Gelernt · Fehler · Offen; Einzelberichte und Beratung als Anhang.
- Handtest als Artifact-Seite mit Urteils-Knöpfen je behobenem Befund (Text Deutsch, Spielnamen englisch, genau sagen, was aus welcher Kiste wohin), Liste in `docs/tests/`.
- `docs/STAND.md`: eine Zeile je Behebung unter „Wartet auf S7even“, eine je offenem Punkt.
