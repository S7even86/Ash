# Übergabe: Prüf-Chat (Skill qa-pruefteam)

Datum: 07.11.2026 · Erstellt im Chat „Promterstellung“, ohne Editor.

## Worum es geht
Ein eigener Chat prüft das gebaute Spiel mit drei getrennten Prüfern (Fehler und Ausnutzen, Gleichgewicht und Wirtschaft, Bedienung und Spielspaß), lässt sie sich beraten, behebt bestätigte Fehler sofort und liefert Bericht, Handtest-Seite und STAND-Einträge. Ablauf im Skill `.claude/skills/qa-pruefteam/SKILL.md`.

## Stand
- U4a Spiel-Fenster gebaut, Handtest mit 47 Punkten läuft ([Seite](https://claude.ai/artifact/RX8K2QyLhPUvAp8MRy7r3Y)). U4b Menüs vorbereitet, noch nicht gebaut.
- Grundlage UMPS in H:\ASH, Unterlagen in G:\Game. Alle 23 Fach-Skills aus dem Paket liegen bereit (Übersicht `docs/reference/skills-uebersicht.md`).

## Was der nächste Chat zuerst tut
1. `/qa-pruefteam` aufrufen.
2. S7even fragen, welche Systeme zuerst dran sind (eine Frage). Vorschlag: U4a-Fenster und Spielschleife Sammeln–Herstellen–Bauen, weil dort die jüngsten Änderungen liegen.
3. Runde 1 bis 5 nach Skill. Nur ein Bauer im Editor, vorher prüfen, ob Play läuft.

## Regeln
CLAUDE.md, Skill unterlagen-ablage am Ende. Kein neues Bau-Kapitel nebenbei; Behebungen gelten als Nachbesserung bestehender Kapitel. Testkarte `L_AshTests_V2` mitziehen. Nichts löschen ohne Ja.

## Offene Fragen an S7even
- Reihenfolge der Systeme (siehe oben).
- Dürfen Behebungen der Stufe Mittel (Gleichgewicht) Rezeptwerte in den Tabellen ändern, oder nur als Vorschlag?

## Start-Text zum Kopieren
```
/qa-pruefteam
Lies zuerst docs/analysis/2026-11-07-uebergabe-qa-pruefteam.md. Dann stell mir deine eine Frage zur Reihenfolge.
```

## Aus STAND übernommen (09.11.2026)

- **Skills vollständig und Prüf-Team-Skill (07.11. vormittags, ohne Editor):** alle 23 Skills aus gamedev-skills/awesome-gamedev-agent-skills in `.claude/skills/` (neu: rpg, game-ui-ux, audio-design, performance-optimization, unreal-blueprints, -enhanced-input, -niagara, -behavior-trees, level-design, procedural-gen, input-systems, dialogue-systems, create-game-assets, physics-tuning, shader-programming, ai-behavior-trees-utility-ai), eigener Skill `qa-pruefteam` (drei Prüfer, Beratung, sofortige Behebung), Übersicht [skills-uebersicht.md](reference/skills-uebersicht.md) und [Seite](https://claude.ai/artifact/Abwb4yzZ3ANWAX6GBcgcVr), Übergabe für den Prüf-Chat [2026-11-07-uebergabe-qa-pruefteam.md](analysis/2026-11-07-uebergabe-qa-pruefteam.md). Nächster Schritt: Prüf-Chat starten, sobald U4a-Handtest (47 Punkte) geurteilt ist.
