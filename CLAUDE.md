# Ash – Regeln für Claude

Ash: Koop-Survival-RPG, Unreal Engine 5.8, Branch `phase0-fundament`. Wo welche Unterlage liegt: [docs/README.md](docs/README.md).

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

## Git
- Andere Chats committen parallel in G:\Game. Vor jeder Änderung am Verlauf: `git fetch` und reflog prüfen.
- Kein `git stash`. Kein `git checkout` auf Ordner mit fremden, nicht committeten Änderungen. Zum Vergleichen nur `git show` und `git diff`.
- Vor jedem Löschen von Assets mit `git ls-files` prüfen, ob die Datei im Repo liegt. Ohne Ja von S7even nichts löschen.
- Nie einen Pull Request nach `main` anlegen, solange es keinen Auftrag dafür gibt.
- Windows-Pfade in Bash-Heredocs gehen kaputt. Schrägstriche `/` verwenden oder das Write-Werkzeug.

## Inhalte
- Bevor etwas in `Ash/Content` abgelegt wird, S7even fragen. Dort keine CSV-Dateien und keine Notizen.
- Stil wie Crimson Desert: wuchtiger Kampf, glaubwürdige Welt, filmisch, wenig UI. Gemeint ist der Stil, nicht der Umfang.
- Gegner und NPCs erscheinen nur in Spielernähe und verschwinden, wenn die Spieler weit weg sind.
- Assets von Fab oder der Festplatte dürfen ohne Kaufnachweis genutzt werden. Die Herkunft trotzdem in `docs/reference/lager-lizenzen.md` eintragen.
- ESRPG-Fragen: zuerst `docs/reference/esrpg-v4-doku.md`, dann `esrpg-intern.md`, erst danach die Blueprints. Die Doku nie wörtlich zitieren.
- Anleitungen, wo man was einstellt, gehören laufend in `docs/anleitungen/editor-einstellungen.md`.

Weitere Einzelheiten und Vorfälle stehen in den Gedächtnisdateien `feedback-*.md`.
