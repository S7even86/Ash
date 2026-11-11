# Übergabe: Planer und Prüfer für Hauptmenü und Speicher-Umbau

Stand: 11.11.2026, 22:50. Für einen frischen Chat. Der alte Überwacher-Chat (10./11.11.) ist zu lang und wird beendet.

## Rollen (S7even 11.11.)
- **Planer und Prüfer: Opus.** Plant, schreibt Aufträge, prüft Belege (Bilder selbst ansehen, Commits, Prüfzahlen). Baut nicht im Editor.
- **Bauer: Sonnet.** Als Helfer über das Agent-Werkzeug (`subagent_type: general-purpose`, `model: sonnet`) oder als eigener Chat. Mängel gehen als genauer Auftrag zurück an den Bauer.
- Opus als Bauer nur, wenn Sonnet an einer schweren Stelle scheitert.

## Der Prüfer haftet für das Gebaute (S7even 11.11.)
Der Prüfer behandelt alles Gebaute wie seinen eigenen Code. Er nimmt nichts ab, wofür er nicht selbst geradestehen würde.
- Er versteht, was gebaut wurde und warum es so gelöst ist (Diff, Generator-Skript, betroffene Funktionen ansehen), nicht nur das Bild.
- Er sucht selbst nach Fehlern: Randfälle, leere Daten, Koop-Gast, Schalter an und aus, Rückweg, was der Bauer nicht geprüft hat.
- Flickwerk nimmt er nicht ab. Er verlangt die Lösung an der Wurzel, auch wenn das Bild schon stimmt.
- „Nicht belegbar“ ist kein Abschluss: Er plant den Beleg (Testdaten, Play-Schritt) und lässt ihn bauen.
- Was er abnimmt, meldet er S7even als geprüft; was nicht, als offen mit Grund.

## So bleibt es schnell und sparsam
- Ein bis zwei Punkte je Bauer, mit Vorgabe zur Wurzel (nicht flicken: vorhandenen Weg des Pakets aufrufen statt Einzelteile nachbauen).
- Der Bauer liest nur `CLAUDE.md` und [die Kurz-Übergabe](2026-11-11-bau-kurzuebergabe.md), nicht die lange Kette. (Die Kurz-Übergabe schreibt der letzte Helfer am Ende; fehlt sie, zuerst von einem Haiku-Helfer aus der [Hauptmenü-Übergabe](2026-11-11-hauptmenue-uebergabe.md) ziehen lassen.)
- Nur ein Bauer im Editor. Arbeit ohne Editor (Listen, Pläne, STAND, Handtest-Seite) parallel an einen zweiten kleinen Helfer.
- Prüfen nur am Beleg: ein Bild je Punkt, `git log`, Prüfzahl. Keine langen Dateien in den Planer-Chat lesen.
- Neue Chats lassen sich nur in einem von S7even ausgelösten Arbeitsgang starten; Helfer über das Agent-Werkzeug gehen immer.

## Kontext klein halten (S7even 11.11.)
- Der Chat wird bei etwa 40 % Füllstand zusammengefasst, spätestens bei 60 %. Über 60 % wird kein neuer Auftrag begonnen.
- Damit dabei nichts verloren geht: Nach jedem Helfer-Bericht trägt der Planer den Stand in diese Datei ein (Abschnitt „Stand“), committet, und sagt S7even in einer Zeile, wenn Zusammenfassen dran ist. S7even löst es mit `/compact` aus (der Planer kann das nicht selbst und sieht den Füllstand nicht genau; S7even sieht ihn in der App).
- Füllt sich der Chat zu schnell (zweimal Zusammenfassen innerhalb eines Kapitels), oder beginnt ein neues Kapitel: neuer Planer/Prüfer und neuer Bauer mit dieser Datei als Start. Ein Kapitel = ein Planer-Chat.
- Helfer-Berichte kurz verlangen (höchstens 25 Zeilen), je Punkt ein Bild ansehen, keine langen Dateien in den Planer-Chat lesen.

## Wo was steht
- Entwürfe: `docs/superpowers/specs/2026-11-10-charakter-welt-trennung-design.md`, `…/2026-11-10-hauptmenue-ablauf-design.md`
- Pläne: `docs/superpowers/plans/2026-11-10-speicher-umbau.md`, `…/2026-11-10-hauptmenue-umbau.md`, `…/2026-11-11-menue-speicher-anschluss.md` (mit Löschliste)
- Handtest-Liste: `docs/tests/2026-11-11-menue-speicher-handtest.md` (27 Punkte, 9 brauchen einen zweiten Rechner)
- Belegbilder: `H:/ASH/Saved/qa/hm/`
- Gebaut wird in `H:\ASH`, Skripte in `G:\Game\Tools` (`hm_*.py`, `speicher_umbau/`)

## Stand
Fertig und geprüft:
- Speicher-Umbau Aufgaben 1–9 (Charakter-Datei, Ein-/Ausparken, Reise-Stufen, Sicherungen). Schalter `AshCharakterDateiAn` gespeichert AUS, bleibt aus bis nach S7evens Handtest.
- Hauptmenü: Band, Worlds, New World, Characters, Backups, Continue, Zurück-Kette, Lager mit sechs Einträgen. Daten echt (Continue, „left here“, „Last backup“, Skills, Carries).
- Lobby `L_AshLobby`: Entwurf von S7even gesichert (`de0537e`), Kamera, Plätze, Feuer, Editor-Platz angepasst (`eeaf0c6`, `de4f3b8`), Bild scharf (Kamera übersteuert `PostProcessVolume2`).
- Normalspiel-Probe: Schalter aus 4/4, an 5/5.

Läuft beim letzten Helfer (Ergebnis im letzten Nachtrag der Hauptmenü-Übergabe und in der Kurz-Übergabe nachlesen, dann am Bild prüfen):
1. Lager-Figuren ohne Spielerdaten stehen verformt (Bild `lager_haltung_1920.png`); Soll: derselbe Weg wie mit Daten (`LoadPlayerData` mit Standard-Daten).
2. `BP_AshEditorFigur` (S7even hat JA gesagt) und Aussehen-Fenster aus Characters, New Character, erstem Start, Lager.
3. Charaktername in den Paket-Fenstern über `BFL_OnlineSystem.GetPlayerName` (nur wenn kein Speicher-Schlüssel den Namen nutzt).
4. Größen-Regel der übrigen Menüs, Bild vom Pausenmenü.
5. Testkarte `L_AshTests`: Fenster-Prüfung 52/52, Schild „Speichern“, Kiste.

Danach offen:
- „Carries“ mit Waffen (Halter-Daten haben keine Gegenstands-Kennung; anderer Weg nötig).
- Welt eines Freundes gilt immer als nicht erreichbar (keine Sitzungssuche).
- Zwei-Fenster-Test ohne Steam (Anschluss Aufgabe 6).
- Handtest als Artifact-Seite mit Urteils-Knöpfen, dann Handtest durch S7even, dann Schalter an.
- Löschliste freigeben lassen (97 Testordner `H:/ASH/Saved/SaveGames_*`, Probe-Skripte, Temp-DSL, Test-Helfer, alte Kulisse am alten Lager-Ort). Nichts ohne Ja löschen.

## Offene Fragen an S7even (eine pro Runde)
- Bewegungs-Mischung (GASP 5.8 + Action Adventure Movement + Ash-Kampf): „passt“?
- Fünf Fragen im Entwurf `docs/superpowers/specs/2026-11-11-schaden-umps-design.md`.
- `CLAUDE.md`: Testkarte heißt in H:\ASH `L_AshTests`; Ortszeit ist UTC+1.
- Lockpick: Urteil „anders“ ohne Notiz.

## Fallen
- S7even arbeitet selbst an `L_AshLobby`. Vor jedem Kartenwechsel `get_dirty_map_packages()`; ungespeichert = nicht laden. Karte nur auf seinen Auftrag ändern.
- `read_graph_dsl` markiert Pakete ungespeichert. S7even speichert nur seine Karte, nie „Save All“.
- Fertige DSL nie lesen und zurückschreiben, immer aus dem Generator-Skript neu.
- Kein `python` ohne Pfad im Git Bash (hängt).
- Play-Läufe nur über `Tools/hm_play.sh` und die `lauf*.sh` (legen Spielstände beiseite).
