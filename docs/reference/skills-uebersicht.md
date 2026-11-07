# Skills in Ash: Übersicht

Stand 07.11.2026. Ein Skill ist eine feste Anleitung in `.claude/skills/<name>/SKILL.md`, die Claude vor einer bestimmten Arbeit liest und befolgt. Eigene Skills regeln Abläufe in Ash. Fremde Skills (Paket gamedev-skills/awesome-gamedev-agent-skills, Apache-2.0, geholt 04.11. und 07.11.) sind Fachwissen; bei Widerspruch gelten CLAUDE.md und die vorhandenen Ash-Systeme, fertige Systeme werden nicht nach ihnen neu gebaut.

## Eigene Skills (Abläufe in Ash)

| Skill | Wofür | Wann Claude ihn nimmt |
|---|---|---|
| neue-waffe-werkzeug | Fester Ablauf für jede neue Waffe und jedes Werkzeug: Fragerunde, Gegenstands-Blueprint, Halter-Sockel, Animationen, Kampf-Schritte, Handtest, Eintrag in STAND.md | Sobald eine Waffe oder ein Werkzeug neu kommt, umgebaut oder auf Kampf-Niveau gebracht wird |
| unterlagen-ablage | Wo welche Unterlage liegt, wie sie heißt und gegliedert ist; Routine am Chat-Ende (STAND.md, Gedächtnis, Landkarte) | Vor jedem Entwurf, Plan, Bericht, jeder Übergabe oder Handtest-Liste und am Ende jedes Chats |
| projekt-aktualisieren | Großer Abgleich von STAND.md und ROADMAP.md mit Commits, Prüfseiten und Fristen, danach aufräumen und Übersichtsseite neu veröffentlichen | Auf Zuruf „Projekt aktualisieren“, „Stand abgleichen“, „aufräumen“ |
| video-analyse | YouTube-Video über Untertitel und Einzelbilder mit Zeitstempeln auswerten und das Gezeigte in Ash umsetzen | Sobald ein Video-Link kommt oder etwas „wie im Video“ gebaut werden soll |

## Fremde Skills: Spielgestaltung (allgemein, ohne Engine)

| Skill | Wofür | Umgang in Ash |
|---|---|---|
| game-feel | Wucht und Rückmeldung: Kamerastoß, Trefferpause, Rückstoß, Ein- und Ausfedern, Ton- und Bildschichten | Aktiv nutzen, wenn das Kampf-Wumms-Kapitel dran ist |
| game-ui-ux | HUD, Menüs und Überlagerungen, die auf jedem Bildschirm sitzen: Verankerung, Auflösung und Seitenverhältnis, Tastatur- und Controller-Navigation, Menü-Stapel, HUD per Ereignis statt Dauerabfrage | Prüfliste gegen U4a/U4b; Fassungen (Inventar 3, Herstellen 4, HUD §1a) bleiben maßgeblich |
| audio-design | Ton-Busse und Lautstärke in Dezibel, Absenken (Ducking), Musik, die sich der Lage anpasst, Varianten je Geräusch, Takt-Abgleich | Nachschlagen, wenn Ton gebaut wird |
| performance-optimization | Leistungsprobleme messen statt raten: Profiler, Bildzeit-Budget, CPU gegen GPU, Objekt-Pools, weniger Zeichenaufrufe, Speicher-Spitzen | Nachschlagen bei Rucklern oder niedriger Bildrate |
| camera-systems | Kameras, die sich gut anfühlen: Verfolgung mit Totzone, Vorausschau, Glättung, Dritte-Person-Umkreisung mit Kollision, Ich-Sicht | Nur Prüfliste; Ich-Sicht ist entschieden (True First Person, FOV 90) |
| game-ai | Entscheidungen von Gegnern und NPCs: Zustandsautomaten, Verhaltensbäume, Steuerverhalten, Wegfindung A* | Nur Prüfliste gegen Wolf und Tiere |
| save-systems | Speichern und Laden: was gesichert wird, Dateiformat, Spielstand-Plätze, absturzsichere Schreibweise, Versionswechsel, Autospeichern | Nur Prüfliste; Speichern liegt bei UMPS |
| survival-crafting | Sammeln, Rucksack, Herstellen und Technik-Baum, Bedürfnisse (Hunger, Durst, Kälte), Bauen | Nur Prüfliste gegen den Stand |
| rpg | Werte und Stufen, Rucksack und Ausrüstung, Aufträge, Verzweigte Gespräche, Kampf | Nur Prüfliste; nichts davon neu bauen, was UMPS hat |

## Fremde Skills: Unreal Engine 5

| Skill | Wofür | Umgang in Ash |
|---|---|---|
| unreal-blueprints | Blueprint-Klassen, Ereignisgraph und Konstruktionsskript, Variablen, Funktionen, Makros; wie Blueprints miteinander reden (Cast, Schnittstelle, Ereignis-Verteiler) | Nachschlagen beim Verdrahten; Ash-Muster (AshMesh, Blueprint-DSL) gehen vor |
| unreal-enhanced-input | Eingabe: Input Actions, Mapping Contexts, Modifikatoren und Auslöser, Bindung nach Auslöse-Ereignis | Nachschlagen bei Tastenbelegung (IA_/IMC_) |
| unreal-niagara | Effekte: Systeme und Emitter, Module, Spawn- und Update-Stufen, freigegebene Parameter, Start aus Blueprint | Nachschlagen bei Partikeln (Treffer, Feuer, Staub) |
| unreal-behavior-trees | Gegner-Verhalten mit Verhaltensbaum und Blackboard: Selector, Sequence, Tasks, Decorators, Services, Start aus dem AIController | Nachschlagen bei Wolf, Tieren, späteren Gegnern |
| unreal-packaging | Paket bauen und ausliefern: Package Project, Development gegen Shipping, Cooking, Standardkarte, Kommandozeile BuildCookRun | Aktiv nutzen beim Tester-Build |
| steam-publish | Veröffentlichung auf Steam: Depots und Pakete, Hochladen mit steamcmd, Zweig live schalten, Prüflisten vor dem Start | Aktiv nutzen, wenn das Steam-Kapitel dran ist |

## Skills außerhalb des Projekts (immer da)

Im Nutzerordner liegen weitere Skills, die nicht zu Ash gehören, aber in jedem Chat greifen: graphify (Wissensgraph aus Code und Unterlagen), superpowers (Ablauf-Regeln: erst besprechen, dann planen, dann bauen, Fehler systematisch suchen, vor „fertig“ prüfen), ponytail (kürzeste Lösung, die geht), unreal-mcp (Arbeiten im laufenden Editor), docs/pdf/xlsx/pptx (Dateiformate), code-review und simplify (Prüfung des Diffs).
