# Skills in Ash: Übersicht

Stand 11.11.2026. Ein Skill ist eine feste Anleitung in `.claude/skills/<name>/SKILL.md`, die Claude vor einer bestimmten Arbeit liest und befolgt. Eigene Skills regeln Abläufe in Ash. Fremde Skills (Paket gamedev-skills/awesome-gamedev-agent-skills, Apache-2.0, geholt 04.11. und 07.11., alle 23 Skills des Pakets) sind Fachwissen; bei Widerspruch gelten CLAUDE.md und die vorhandenen Ash-Systeme, fertige Systeme werden nicht nach ihnen neu gebaut.

## Eigene Skills (Abläufe in Ash)

| Skill | Wofür | Wann Claude ihn nimmt |
|---|---|---|
| neue-waffe-werkzeug | Fester Ablauf für jede neue Waffe und jedes Werkzeug: Fragerunde, Gegenstands-Blueprint, Halter-Sockel, Animationen, Kampf-Schritte, Handtest, Eintrag in STAND.md | Sobald eine Waffe oder ein Werkzeug neu kommt, umgebaut oder auf Kampf-Niveau gebracht wird |
| unterlagen-ablage | Wo welche Unterlage liegt, wie sie heißt und gegliedert ist; Routine am Chat-Ende (STAND.md, Gedächtnis, Landkarte) | Vor jedem Entwurf, Plan, Bericht, jeder Übergabe oder Handtest-Liste und am Ende jedes Chats |
| projekt-aktualisieren | Großer Abgleich von STAND.md und ROADMAP.md mit Commits, Prüfseiten und Fristen, danach aufräumen und Übersichtsseite neu veröffentlichen | Auf Zuruf „Projekt aktualisieren“, „Stand abgleichen“, „aufräumen“ |
| skill-finden | Sucht für eine Aufgabe den besten Skill oder Agenten und liefert die fertige Aufrufzeile | Auf „welcher Skill passt“, „gibt es einen Skill für …“ oder /skill-finden |
| qa-pruefteam | Prüf-Team mit drei getrennten Prüfern (Fehler und Ausnutzen, Gleichgewicht, Bedienung), Beratungsrunde, sofortige Behebung, Bericht und Handtest-Seite | Auf „Prüf-Team“, „QA“, „Spiel prüfen“, „Balancing prüfen“ oder /qa-pruefteam |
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
| level-design | Spielbare Karten entwerfen: Blockout bis fertig, Spieler-Maße und Raster, Spannungskurve, Sperren und Hauptweg, Begegnungen planen | Nachschlagen für Testkarte und das Tal am Schluss |
| procedural-gen | Inhalte erzeugen lassen: feste Zufallssaat, Rauschen für Gelände, Verliese aus Räumen und Gängen, gewichtete Beute-Tabellen | Nachschlagen bei Beute-Tabellen und Gelände |
| input-systems | Eingabe-Aufbau: Tasten zu benannten Aktionen, Umbelegen mit Konfliktprüfung, Tastatur, Controller, Touch, Totzonen, Eingabe-Puffer, Barrierefreiheit | Prüfliste gegen Tastenbelegung und Einstellungen |
| dialogue-systems | Verzweigte Gespräche: Knoten und Wahlmöglichkeiten mit Bedingungen und Variablen, Übersetzungshaken, Werkzeuge Ink und Yarn | Nachschlagen, wenn NPC-Gespräche kommen |
| create-game-assets | Bildmaterial planen und prüfen: Kunst-Richtung, Stil-Bibel, Symbole, Texturen, Konzeptbilder, Herkunft festhalten | Nachschlagen bei Symbolen, Ladebildern, Lizenzen |
| physics-tuning | Physik, die sich gut anfühlt: fester Zeitschritt, Masse und Luftwiderstand, Durchschlagen verhindern (CCD), Zittern beheben, Kollisionsschichten | Nachschlagen bei Pfeilen, Wurf, Wasser |
| shader-programming | Shader-Grundlagen: Vertex zu Pixel, Koordinatenräume, UV-Rechnung, Effekte wie Auflösen, Umriss, Randlicht, Vignette | Nachschlagen bei Material-Effekten |
| ai-behavior-trees-utility-ai | Eigene Verhaltensbaum-Laufzeit und Nutzen-KI (Bewertungskurven, Erwägungen), Mischform | Nur Prüfliste; in Unreal gilt unreal-behavior-trees |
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

## Studio-Paket (Claude-Code-Game-Studios, MIT, seit 11.11.)

Diese Skills laufen nur, wenn S7even sie mit Schrägstrich aufruft (z. B. `/balance-check Tools/ash_tables/…csv`). Sie kosten sonst keinen Platz im Chat. Ihre Ordner-Angaben übersetzt die Brücken-Zeile in CLAUDE.md auf Ash. Hooks und Regeln des Pakets sind nicht installiert.

| Skill | Wofür | Einsatz in Ash |
|---|---|---|
| balance-check | Zahlen auf Ausreißer prüfen: Schaden, Kosten, Fortschritt, Beute, Wirtschaft | Rezept- und Werkzeug-Tabellen, Prüfer B |
| perf-profile | Leistung gegen ein Bildzeit-Budget auswerten, Engstellen benennen | bei Rucklern, mit Profiler-Daten |
| ux-review | Fenster und Menüs gegen Bedien-Grundsätze und Barrierefreiheit prüfen | Fenster-Fassungen, Prüfer C |
| ux-design | Bedien-Entwurf für ein Fenster oder HUD-Teil schreiben, mit Vorlagen | neue Fenster vor dem Bau |
| bug-report | Fehler sauber aufschreiben: Schritte, Erwartet, Tatsächlich, Schwere | Funde aus Handtests |
| bug-triage | Fehlerliste ordnen nach Schwere und Dringlichkeit | nach großen Testrunden |
| playtest-report | Spieltest auswerten: Beobachtungen, Reibung, Maßnahmen | nach Tests mit Mitspielern |
| qa-plan | Prüfplan für ein Kapitel: was, wie, womit belegt | vor einem Handtest |
| release-checklist | Prüfliste vor einem Build: Inhalt, Technik, Plattform | Tester-Build |
| launch-checklist | Prüfliste vor der Veröffentlichung, nur auf ausdrücklichen Befehl | Steam-Start |
| scope-check | Umfang gegen den Plan halten, Ausuferung zeigen | Roadmap-Abgleich |
| consistency-check | Widersprüche zwischen Unterlagen finden (Namen, Werte, Regeln) | Vorgaben gegen Tabellen |
| content-audit | Geplanten gegen vorhandenen Inhalt zählen | Gegenstände, Rezepte, Bauteile |
| asset-audit | Dateien auf Namen, Größe und Format prüfen | Content-Ordner, nur lesen |
| localize | Texte für Übersetzung vorbereiten und prüfen | Englisch zuerst, Deutsch danach |
| vertical-slice | Den spielbaren Ausschnitt planen und abnehmen | Slice-Abnahme |
| team-combat | Kampf-Runde mit mehreren Rollen (Design, Technik, Ton, QA) | Kampf-Kapitel |
| team-ui | UI-Runde: Bedien-Entwurf, Umsetzung, Prüfung | U4a, U4b |
| team-qa | QA-Runde mit Plan, Tests und Bericht | Ergänzung zu qa-pruefteam |
| team-audio | Ton-Runde: Leitung, Geräusche, Einbau | Ton-Kapitel |
| team-polish | Feinschliff-Runde: Leistung, Gefühl, Bild | vor einem Build |
| team-level | Karten-Runde: Aufbau, Begegnungen, Fluss | Testkarte, Tal |

### Agenten (Rollen für Hilfsagenten, `.claude/agents/`)

| Agent | Fachgebiet |
|---|---|
| ue-blueprint-specialist | Blueprint-Aufbau, saubere Graphen, Grenze zu C++ |
| ue-gas-specialist | Fähigkeiten-System (GAS): Fähigkeiten, Effekte, Attribute |
| ue-replication-specialist | Koop: Replikation, RPCs, Host gegen Gast |
| ue-umg-specialist | Fenster in UMG: Aufbau, Bindungen, Leistung |
| qa-lead | Prüf-Strategie, Fehler-Einstufung, Freigabe |
| economy-designer | Rohstoffe, Kosten, Quellen und Senken |
| performance-analyst | Messen, Budgets, Engstellen |
| network-programmer | Netzcode und Sitzungen |
| ui-programmer | UI-Umsetzung und Datenanbindung |
| game-designer | Regeln, Schleifen, Gleichgewicht |
| level-designer | Kartenaufbau und Begegnungen |
| sound-designer | Geräusche und ihre Einbindung |

27 weitere Rollen (z. B. creative-director, producer, ux-designer, technical-artist, writer) liegen ungeladen in `.claude/agenten-lager/` und werden nur gelesen, wenn ein Skill sie verlangt. Die Unreal-5.8-Referenz liegt in `docs/reference/unreal-5.8/`.

## Skills außerhalb des Projekts (immer da)

Im Nutzerordner liegen weitere Skills, die nicht zu Ash gehören, aber in jedem Chat greifen: graphify (Wissensgraph aus Code und Unterlagen), superpowers (Ablauf-Regeln: erst besprechen, dann planen, dann bauen, Fehler systematisch suchen, vor „fertig“ prüfen), ponytail (kürzeste Lösung, die geht), unreal-mcp (Arbeiten im laufenden Editor), docs/pdf/xlsx/pptx (Dateiformate), code-review und simplify (Prüfung des Diffs).
