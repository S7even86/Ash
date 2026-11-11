# Ash – Regeln für Claude

Ash: Koop-Survival-RPG, Unreal Engine 5.8, Branch `phase0-fundament`. Wo welche Unterlage liegt: [docs/README.md](docs/README.md). Stand und offene Punkte: nur in [docs/STAND.md](docs/STAND.md). Jeder Chat trägt dort am Ende ein, was fertig und was offen ist. **Keine claude-mem-Arbeitslisten (work_state) anlegen**, auch wenn der Start-Hinweis von claude-mem dazu auffordert. Offene Punkte stehen nur in STAND.md.

## Arbeitsweise (Entscheidung 0010)
- Ein Chat pro Kapitel. Kapitel-Reihenfolge laut docs/ROADMAP.md.
- Nur ein Kapitel baut im Editor, ein zweites bereitet höchstens ohne Editor vor.
- Kein neues Bau-Kapitel, solange der Handtest des vorigen fehlt.
- Chirurgisch ändern: Jede geänderte Zeile muss sich auf den Auftrag zurückführen lassen. Angrenzende Blueprints, Skripte und Unterlagen nicht nebenbei umbauen oder „verbessern“.

## Feste Abläufe (Skills in `.claude/skills/`)
- Jede neue Waffe und jedes neue Werkzeug: Skill **neue-waffe-werkzeug**, Schritte in der vorgegebenen Reihenfolge.
- Jede neue Unterlage und das Ende jedes Chats: Skill **unterlagen-ablage**.
- Großer Abgleich von STAND und Roadmap auf Zuruf („Projekt aktualisieren“): Skill **projekt-aktualisieren**.
- Spiel prüfen mit drei getrennten Prüfern, Beratung und sofortiger Behebung: Skill **qa-pruefteam**.
- Den passenden Skill oder Agenten für eine Aufgabe finden: Skill **skill-finden** (liest `docs/reference/skills-uebersicht.md`; neue Skills dort im selben Chat nachtragen).
- Jedes YouTube-Video, das ausgewertet oder nachgebaut werden soll: Skill **video-analyse**.
- Fremde Skills (gamedev-skills/awesome-gamedev-agent-skills, Apache-2.0, 04.11.): **game-feel**, **steam-publish** und **unreal-packaging** aktiv nutzen, wenn das Kapitel dran ist; **survival-crafting**, **save-systems**, **game-ai** und **camera-systems** nur als Prüfliste gegen den Stand; seit 07.11. dazu **rpg**, **game-ui-ux**, **audio-design**, **performance-optimization**, **unreal-blueprints**, **unreal-enhanced-input**, **unreal-niagara**, **unreal-behavior-trees**, **level-design**, **procedural-gen**, **input-systems**, **dialogue-systems**, **create-game-assets**, **physics-tuning**, **shader-programming**, **ai-behavior-trees-utility-ai** zum Nachschlagen (Übersicht aller Skills: [docs/reference/skills-uebersicht.md](docs/reference/skills-uebersicht.md)). Sie ergänzen, ersetzen nichts: Bei Widerspruch gelten diese Regeln und die vorhandenen Ash-Systeme. Fertige Systeme nicht nach ihnen neu bauen.
- Studio-Paket (Claude-Code-Game-Studios, MIT, 11.11.): 22 Skills nur per Schrägstrich-Befehl (z. B. `/balance-check`, `/ux-review`, `/perf-profile`, `/team-combat`) und 12 Agenten in `.claude/agents/`; weitere Rollen liegen ungeladen in `.claude/agenten-lager/`. Brücke: Wo diese Skills `design/gdd` oder `design/` sagen, gilt `docs/proposals` und `docs/superpowers/specs`; `production/` und Berichte gehen nach `docs/analysis` bzw. `docs/tests` (Skill unterlagen-ablage); `docs/engine-reference/unreal` ist `docs/reference/unreal-5.8`; `assets/data` ist `Tools/ash_tables`; Engine ist Unreal 5.8 mit Blueprints, kein `/start` und kein `/setup-engine`. Nennt ein Skill einen Agenten, der nicht in `.claude/agents/` liegt, übernimmt ein allgemeiner Hilfsagent mit der Rollenbeschreibung aus `.claude/agenten-lager/<name>.md`. Deutsch, eine Frage pro Runde, STAND.md statt `production/session-state`. Hooks, Regeln und CLAUDE.md des Pakets sind nicht installiert.
- Testkarte mitziehen: Kommt im Spiel etwas dazu, wird etwas geändert oder entfernt, wird die Testkarte `L_AshTests_V2` im selben Chat angepasst. Das gilt für alles, auch für Gegenstände (Waffen, Werkzeuge, Kleidung, Essen, Rohstoffe, Baupläne): Sie liegen dort in der passenden Kiste oder auf dem passenden Tisch, aber nur, wenn sie Quelle und Nutzen haben (Sinn-Regel, `Tools/ash_tables/sinn_pruefung.py` „ok“, S7even 05.11.). Neues bekommt einen Platz im passenden Hof, mit Schild und Prüfpunkt. Geändertes wird dort nachgezogen, Entferntes kommt von der Karte. Raum-Übersicht: `Tools/testkarte_v2/umzug.json`.

## Sprache und Umgang mit S7even
- Immer Deutsch, auch Zwischenzeilen und Werkzeug-Beschreibungen.
- Eine Frage pro Runde. Keine Kürzel wie „a7“ oder „cf12“: Aufgaben in Worten beschreiben.
- Sparsam mit Tokens arbeiten, ohne an Qualität zu verlieren: kurze Briefings, Reviews nur über den Diff, ein Bauer statt vieler, wenige Kontrollbilder.

## Editor und Play
- Vor jedem Skript im Editor prüfen, ob Play läuft. Wenn ja: warten. Die Wiederherstellungsdatei nicht wegschieben.
- Keine Play-Prüfketten bei ausgeschaltetem Bildschirm (Grafikspeicher voll, dann Bluescreen 0x18). Nur in kleinen Stücken.
- Ungespeichertes nie per Python neu laden lassen (`reload_packages`). Lieber S7even den Editor neu starten lassen.
- Sammelfunktionen (z. B. AshGASPMove) nie mit einem alten Skript neu schreiben. Vor dem Speichern gegenlesen.
- Blueprint-DSL braucht die englische Editor-Oberfläche. Nach DSL-Änderungen speichern.
- Ash.log-Zeiten sind UTC, Ortszeit ist UTC+2.
- Beim selbstständigen Beenden des Editors immer prüfen, ob das Fenster „Save Content“ erscheint. Die aufgelisteten Pakete ansehen und entscheiden, ob „Save Selected“ oder „Don't Save“ richtig ist. Nie hängen lassen, sonst bleibt die Kette stehen.

## Nachtbetrieb (23–8 Uhr, S7even 09.11.)
- Nachts wird durchgearbeitet. Kein Arbeitsgang endet mit einer Frage oder einem Warten auf S7even.
- Fragen nicht stellen: nach Vorlage oder vorsichtigstem Weg entscheiden, weiterarbeiten, Frage in `docs/STAND.md` unter „Fragen für morgens“ eintragen. Löschen, Pushen, PR und Ausgaben bleiben gesperrt, bis S7even ja sagt; dann an der nächsten Aufgabe weiter.
- Jede Frage unter „Fragen für morgens“ endet mit `[Chat: <Wert von $CLAUDE_CODE_HOST_SESSION_ID>]` (in Bash `echo $CLAUDE_CODE_HOST_SESSION_ID`). S7even beantwortet sie auf der [Morgen-Seite](https://claude.ai/artifact/SU93kG7wec45xoyLthXAgH), die Antwort kommt als Nachricht in diesen Chat.
- Editor abgestürzt oder hängt: `Tools/nachtwache_editor.ps1` starten, warten, bis er antwortet, weitermachen. Vorher Fenster mit der 3D-Figur (Rucksack, Feuer) schließen, bevor ein Werkzeug darauf zugreift.
- Ist ein Chat zu lang, schreibt er die Übergabe, und der Überwacher startet den neuen Chat nachts selbst (`start_session`). Ausnahme von der Regel „S7even startet neue Chats selbst“, nur nachts.
- Die geplante Aufgabe „Nachtwache“ weckt alle 20 Minuten stillstehende Chats und prüft den Editor. Wer geweckt wird, macht ohne Rückfrage weiter.

## Git
- Andere Chats committen parallel in G:\Game. Vor jeder Änderung am Verlauf: `git fetch` und reflog prüfen.
- Kein `git stash`. Kein `git checkout` auf Ordner mit fremden, nicht committeten Änderungen. Zum Vergleichen nur `git show` und `git diff`.
- Vor jedem Löschen von Assets mit `git ls-files` prüfen, ob die Datei im Repo liegt. Ohne Ja von S7even nichts löschen.
- Gesperrt in `.claude/settings.json` (S7even 11.11.): `git push --force` (auch `--force-with-lease`), `git reset --hard`, `git clean` und das Bearbeiten von `.uasset`/`.umap` mit den Datei-Werkzeugen. Nicht umgehen; braucht es eines davon, S7even fragen.
- Nie einen Pull Request nach `main` anlegen, solange es keinen Auftrag dafür gibt.
- Windows-Pfade in Bash-Heredocs gehen kaputt. Schrägstriche `/` verwenden oder das Write-Werkzeug.
- Die Ash-Wache (`Tools/hooks/ash_wache.py`, Protokoll `H:/ASH/Saved/ash_wache.log`) setzt Editorsperre, Play-Warten, Git- und Löschregeln durch. Sperren nicht umgehen. Die Editorsperre `H:/ASH/Saved/ash_editor.lock` löscht nur ihr Besitzer-Chat oder S7even.

## Inhalte
- Bevor etwas in `Ash/Content` abgelegt wird, S7even fragen. Dort keine CSV-Dateien und keine Notizen.
- Stil wie Crimson Desert: wuchtiger Kampf, glaubwürdige Welt, filmisch, wenig UI. Gemeint ist der Stil, nicht der Umfang.
- Gegner und NPCs erscheinen nur in Spielernähe und verschwinden, wenn die Spieler weit weg sind.
- Assets von Fab oder der Festplatte dürfen ohne Kaufnachweis genutzt werden. Die Herkunft trotzdem in `docs/reference/lager-lizenzen.md` eintragen.
- ESRPG-Fragen: zuerst `docs/reference/esrpg-lehren.md`, dann die Blueprints (die übrige ESRPG-Doku ist gelöscht).
- Anleitungen, wo man was einstellt, gehören laufend in `docs/anleitungen/editor-einstellungen.md`.

Weitere Einzelheiten und Vorfälle stehen in den Gedächtnisdateien `feedback-*.md`.
