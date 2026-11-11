# Plan: AGLS-Bewegung nach Ash (Klettern, Überspringen, Schwimmen)

Stand 02.11.2026 nachts, Koordinator-Hilfsagent, ohne Editor geschrieben. Entwurf: [2026-11-02-agls-nutzung-design.md](../specs/2026-11-02-agls-nutzung-design.md). Der Plan folgt dem empfohlenen Weg B (nur Animationen, eigene Logik mit Koop) und deckt Kapitel 9 der Roadmap ab. Zeitangaben sind grob; „**Hand S7even**“ = S7even muss selbst etwas tun, „**Ja S7even**“ = Freigabe nötig, bevor es weitergeht.

## Ziel

Mit der Sprungtaste setzt die Figur vor einem Hindernis flüssig darüber (Hürde, Überspringen) oder zieht sich bis 2 m hoch, mit AGLS-Animationen auf dem MetaHuman, im Koop gleich auf allen Rechnern. Schwimmen bekommt, wo AGLS besser ist, neue Züge. Alles auf `L_AshTests_V2` prüfbar, Handtest als Seite mit Urteils-Knöpfen.

## Voraussetzungen

- Antworten von S7even auf die fünf offenen Fragen des Entwurfs; mindestens Frage 1 (Weg) und 5 (Lizenz-Beleg). Ohne Beleg bleibt alles im Lager.
- Kein zweiter Editor: Lager-Editor nur, wenn Ash geschlossen ist; Ash-Editor nur, wenn kein anderer Chat baut (Bluescreen-Gefahr).
- Platz auf G: rund 3 GB (heute 73 GB frei).
- Vorhandene Werkzeuge: `Tools/bewegung_setup.py` (`gasp_umrechner`, `gasp_umrechnen`, `bogen_umrechner`), `Tools/archiv-altes-ash/create_retarget.py`, `Tools/archiv-altes-ash/retarget_anims.py`, `Tools/lager_ressourcen_karte.py`, `Tools/testkarte_v2/`, Prüfskript-Muster `Tools/archiv-altes-ash/check_gasp_bewegung.py`.
- Bewegungsplan §9 (`2026-10-15-bewegung-runde-b.md`) bleibt die Grundlage für die Logik; dieser Plan ersetzt dort die Animationsquelle (AGLS statt 14 GASP-Clips).

## Aufgaben

### Aufgabe 0: Lizenz und Beleg (15 Minuten, **Hand S7even**)
Schritte: S7even nennt Patreon-Monat und Stufe, sichert den Lizenztext vom Drive-Link aus `Config/DefaultGame.ini` als PDF oder Text nach `docs/reference/lizenzen/agls-v2-lizenz.*` (neuer Unterordner, nur dieser Text). Zeile aus dem Entwurf §5 in `docs/reference/lager-lizenzen.md` unter einem Nachtrag „02.11.2026 (AGLS v2)“ eintragen, Beleg einsetzen.
Prüfung: Zeile steht, Beleg-Datei liegt, `git status` zeigt nur diese zwei Dateien.
Commit: „Lizenzen: AGLS v2 (Patreon Jakub W) eingetragen“.

### Aufgabe 1: Lager-Umzug und Skelett-Prüfung (1 Stunde Kopieren, 1 Stunde Prüfung; Lager-Editor nötig)
Schritte:
1. Mit `robocopy` (nur lesen aus Downloads) nach `G:/AshLager/AshLager/Content/`: `Characters/UE5_Mannequins`, `Characters/UE4_Mannequin`, `AdvancedLocomotionV4/CharacterAssets` (ganz, mit Zombie), `Blueprints`, `AdvancedLocomotionV4/Blueprints/AnimNotifys`, `AdvancedLocomotionV4/Blueprints/AnimModifiers`. Originalpfade behalten, keine Plugins.
2. Vorher prüfen, dass kein Lager-Commandlet eines anderen Chats läuft (`tasklist`), und dass Ash geschlossen ist.
3. Lager-Editor öffnen (S7even darf, Hinweis „Restore Packages“ entscheidet er). Skript `Tools/lager_agls_skelett.py` (neu, klein): lädt je eine Animation aus `AnimsMM/Traversal/Climb`, `Climbing_System/Vault`, `Locomotion_Anim_set/Swimming`, `AnimsMM/Jumps` und schreibt Skelett-Pfad, Länge, Root-Motion-Flag und Kurvennamen nach `Saved/lager_agls_skelett.txt`. Ladefehler der Animations-Blueprints (fehlende JakubAnimNodes) werden erwartet und notiert, nicht behoben.
4. Zeile in `docs/reference/vendor-migrationen.md`.
Prüfung: alle vier Proben laden, Skelett je Gruppe bekannt (UEFN-/Manny-Art oder UE4-Art), Zahl der kopierten Dateien = 3 787 + 110 + 18 + 60.
Commit: „AGLS: Bewegungsordner im Lager, Skelett-Befund“ (nur Repo-Dateien; das Lager liegt außerhalb von git).

### Aufgabe 2: Sichtungskarte und Auswahl (1 Abend bauen, 1 Abend Urteil; **Ja S7even**)
Schritte:
1. Lager-Karte `L_Sichtung_16_AGLS` nach dem Muster `lager_ressourcen_karte.py`: Reihen mit blauen Schildern. Reihe A Überspringen/Hochziehen (Vault 10 + Climb 34), Reihe B Kante halten (36), Reihe C Sprünge und Landung (Auswahl 30 aus Jumps/InAir/Fall), Reihe D Schwimmen (AGLS 16 neben Easy Swim 24, gleiche Züge nebeneinander), Reihe E Zusatz (Rollen 18, Rutschen 6, Treppen 32, schmale Kante 17). Jede Figur spielt ihren Clip in Schleife auf dem Paket-Mannequin (nicht umgerechnet; das zeigt die Bewegung am besten).
2. Bilder je Reihe (Skript nach `sichtung_kleidung_bilder.py`), Seite mit Urteils-Knöpfen (Artifact, Regel „Handtests interaktiv“).
3. S7even wählt je Zug: nehmen / nicht / später. Auswahl als Liste `docs/reference/agls-auswahl.md` (Clip, Gruppe, Zweck).
Prüfung: Seite veröffentlicht, Urteile gespeichert, Liste mit mindestens Hürde, Überspringen 1 m, Überspringen 2 m, Hochziehen 2 m, Kletter-Start 2,5 m, Sprung, Landung.
Commit: „AGLS: Sichtungskarte 16 und Auswahl S7even“.

### Aufgabe 3: Umrechnung auf den MetaHuman (1 Tag; Lager-Editor, dann Ash-Editor; **Ja S7even** für den Zielordner in `Ash/Content`)
Schritte:
1. Je Skelett ein Umrechner: UEFN-Art mit `bewegung_setup.py gasp_umrechner` (vorhanden `RTG_AshAuto_UEFN_To_MH`), UE4-Art nach dem Muster `bogen_umrechner` (Mittelhand-Ketten auf None). Beide mit Root-Motion-Ziel `root`.
2. Eine Ruhe-Animation umrechnen, Beckenhöhe messen (≈ 86,5 cm, Knöchel ≈ 7,5 cm). Erst dann der Stapel.
3. Nur Sequenzen der Auswahl umrechnen (kein Überschreiben von Montagen, keine `_MH1`). Ziel in Ash: Vorschlag `/Game/Ash/Characters/Animations/AGLS_MH/<Gruppe>` mit Schema `A_Ash_Klettern_<Aktion>_MH`, `A_Ash_Schwimmen_<Zug>_MH` (Animations-Ordnung 20.10.). S7even bestätigt den Ordner.
4. Montagen in Ash neu anlegen (Slot `DefaultSlot`, Wurzelbewegung an, Motion-Warping-Fenster je Montage mit Ziel `TraversalZiel`). Umzug Lager → Ash per Kopie der fertigen `_MH`-Dateien (kleine Menge, robocopy) und `check_vendor_migration.py`-Muster.
Prüfung: `Tools/check_agls_umrechnung.py` (neu): alle Ziel-Dateien vorhanden, Skelett = MetaHuman, Beckenhöhe im Rahmen, Wurzelweg je Montage gemessen (Hürde ≈ 1 m, Überspringen ≈ 1–2 m, Hochziehen ≈ 2 m hoch).
Commit: „AGLS: Auswahl auf MetaHuman umgerechnet, Montagen gebaut“.

### Aufgabe 4: Klettern und Überspringen in Ash (2–3 Tage; Ash-Editor)
Schritte:
1. Neue Komponente `AC_AshTraversal` an `BP_AshPlayerCharacter` (Blueprint-DSL, englische Oberfläche). Eingang: Sprungtaste. Drei Strahlen: Höhe der Vorderkante, Tiefe des Hindernisses, Boden dahinter. Daraus Aktion: Hürde (bis 0,6 m, dünn), Überspringen (bis 1,2 m, dünn), Hochziehen (bis 2 m, dick), Kletter-Start (2–2,5 m, wenn Stufe 2 gewählt), sonst normaler Sprung.
2. Motion-Warping-Ziel an der Kante setzen, Montage spielen. Kapsel während der Montage ohne Schwerkraft (`Flying`), danach zurück. ESRPG-Sprungweg sperren, solange die Montage läuft (keine Doppel-Auslösung, siehe `sprung_bew`); `IsCanInteract` nicht blockieren (Wurzelbewegung nur in Montagen).
3. Koop: Server prüft und entscheidet, Server-Ereignis `AshServerTraversal(Aktion, Zielpunkt)` startet die Montage per Multicast auf allen Rechnern, Warp-Ziel kommt mit. Häkchen „Run on Server“/„Multicast“ gegebenenfalls von Hand (Lehre Geh-Taste).
4. Waffe bleibt in der Hand; Bogen-Zielen und Kampfhaltung sperren das Klettern. Ausdauer −5 je Aktion (Empfehlung §9, S7even kann es ändern).
5. Anleitung §-neu in `docs/anleitungen/editor-einstellungen.md`: wo Höhen, Ausdauer und Montagen eingestellt werden.
Prüfung: `Tools/check_klettern.py` Teil `klettern_bew`: Anlauf auf Zaun 1 m, Mauer 1,5 m, Kante 2 m; richtige Montage, Figur danach auf oder hinter dem Hindernis (±5 cm), Kapsel und Modell zusammen, keine Doppel-Auslösung. Bildschirm an, kleine Stücke.
Commit: „Klettern: AC_AshTraversal mit AGLS-Montagen, Server-Entscheid“.

### Aufgabe 5: Schwimmen ergänzen (0,5–1 Tag; nur bei Antwort 3b oder 3c)
Schritte: Gewählte AGLS-Züge in `AC_AshWater`/Anim-Blueprint an die Stelle der Easy-Swim-Züge setzen (Ruhe, langsam, normal, unter Wasser, Ruhe→Tauchen, Sprung ins Wasser). Mischzeiten prüfen. Easy-Swim-Clips bleiben als Rückfall im Ordner.
Prüfung: bestehender Teil `schwimm_bew` grün, Sichtprüfung am Badeteich auf V2.
Commit: „Schwimmen: AGLS-Züge statt Easy Swim für <Liste>“.

### Aufgabe 6: Grundbewegung als Probe (1 Tag; nur bei Antwort 4b oder 4c; **Ja S7even**)
Schritte: Gewählte AGLS-Clips (Treppen, Rollen, Rutschen oder ein ganzer Satz) umrechnen und in eine Kopie der GASP-PoseSearch-Datenbank legen; Probe auf Zweig `spike-agls-mm`; Bildrate und Fußgleiten vergleichen. Bei Gefallen auf `phase0-fundament` übernehmen, sonst Zweig stehen lassen.
Prüfung: `check_gasp_bewegung.py` grün, zwei Vergleichsbilder (vorher/nachher).
Commit: „Probe: AGLS-Clips in der GASP-Datenbank“.

### Aufgabe 7: Testkarte `L_AshTests_V2` mitziehen (0,5 Tag; Ash-Editor)
Schritte: Im Hof `bewegung` (Tools/testkarte_v2/umzug.json) eine Reihe Hindernisse: Zaun 1 m, Mauer 1,5 m, Kante 2 m, Vorsprung 2,5 m (Kletter-Start), bei Stufe 2 eine Kletterwand 4 m mit Kanten alle 1 m. Am Hof `wasser` ein Beckenrand 0,5 m über dem Wasser (Sprung ins Wasser, Ausstieg). Je Hindernis ein blaues Schild mit Prüfpunkt-Nummer. `umzug.json` nachziehen, Rohbau nicht neu laufen lassen.
Prüfung: Schilder sichtbar, Prüfpunkte in der Handtest-Liste nummeriert, Karte gespeichert.
Commit: „Testkarte V2: Kletter-Reihe und Beckenrand im Hof Bewegung“.

### Aufgabe 8: Handtest und Koop (0,5 Tag bauen, 1 Abend **Hand S7even**)
Schritte: `docs/tests/2026-11-XX-klettern-handtest.md` (je Punkt Nummer, Ort, So geht's, Erwartet) und Seite `docs/tests/seiten/klettern-handtest.html` mit Urteils-Knöpfen. Punkte: je Hindernis einmal gehend, einmal laufend; mit Waffe; beim Zielen gesperrt; Ausdauer; Koop mit zwei Fenstern (Mitspieler sieht dieselbe Bewegung am selben Ort, kein Springen der Figur); Schwimmen, falls geändert.
Prüfung: S7even urteilt; „falsch“-Punkte werden zu Aufgaben in STAND.
Commit: „Klettern: Handtest-Liste und Seite“.

## Abschluss

- `docs/STAND.md`: Kapitel 9 von „Läuft gerade“ nach „Fertig“ oder offene Punkte; `docs/ROADMAP.md` Zeile 9 (Stand, Handtest, Verweise).
- Bericht `docs/analysis/2026-11-XX-klettern-bericht.md` (Gebaut, Entscheidungen, Gelernt, Fehler, Offen).
- Gedächtnis: nur Fallen, die nicht im Repo stehen (z. B. Skelett-Befund AGLS, Umrechner-Besonderheiten).
- `docs/README.md`: Bericht und Handtest eintragen.
- Nicht in diesem Plan: Stufe 2 Hangeln (eigener Plan, wenn Frage 2b), Leiter/Seil, Foley-Töne.

Summe Weg B ohne Stufe 2: etwa 7–9 Arbeitstage plus drei Abende S7even (Sichtung, Handtest, Koop).
