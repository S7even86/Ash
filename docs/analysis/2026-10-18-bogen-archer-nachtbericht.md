# Nachtbericht: Bogen-Bewegung aus Archer Animset Pro (18.10.2026)

Für S7even zum Morgen. Entwurf `docs/superpowers/specs/2026-10-18-bogen-archer-bewegung-design.md`, Plan
`docs/superpowers/plans/2026-10-18-bogen-archer-bewegung.md`. Alle fünf Plan-Aufgaben sind gebaut und von den automatischen
Prüfungen bestätigt. Was fehlt, ist dein Blick: **Handtest-Seite** https://claude.ai/artifact/XgnqXygUepXPDFEwSWqcuu (Gruppe
„Archer-Bewegung“, Punkte 4.1–4.14), Liste `docs/tests/bogen-kapitel-handtest.md` Runde 4.

## Gebaut

| Commit | Was |
|---|---|
| 617c8da0f | Aufgabe 1: 319 Archer-Animationen auf den MetaHuman umgerechnet (Umrechner `RTG_Archer_To_MH`) |
| 6c2ea58db | Aufgabe 2+3: Gehen/Laufen in allen Richtungen, mit und ohne Zielen, geduckt; immer zur Kamera; Oberkörper folgt der Blickrichtung auch ohne Zielen; Leerlauf B2 |
| f3c08feee | Aufgabe 4: Dreh-Schritte im Stand (ab 60°), Anlauf- und Stopp-Schritte aus dem Paket |
| 8f760dc08 | Aufgabe 5: Zielen heben/senken, Spannen mit Halten, Schuss mit Nachladen (stark eigenes Bild), Ausweichen in vier Richtungen, Fallen/Landen, Ziehen/Wegstecken, Treffer und Tod; Handtest Runde 4, Anleitung §47, Dateiliste |

Schlussrunde: 21 Prüfungen grün (`check_bogen.py`: kern, bewegung, drehen, extras, ausweichen, treffer, treffer_vorn, tod, gefuehl,
biegen, koecher, schlag_kombo, archer_bewegung, archer_geduckt, archer_startstopp, archer_zielen, archer_fallen, archer_ziehen;
`check_gasp_bewegung.py`: bogen_dreh_bew, halter_werkzeug_bew – vorher seit dem 17.10. veraltet rot –, bogen_schuss_bew).

## Abschluss-Prüfung (frischer Prüfer, danach behoben)

Ein unabhängiger Prüfer hat den ganzen Code gelesen und 12 Befunde gemeldet. Acht davon waren für dich spürbar und sind behoben,
jeweils mit einer neuen Prüfung, die vorher rot und danach grün war (`archer_zielen`, `archer_startstopp`):
- lange gespannt halten: der Oberkörper fiel nach 6,7 s aus der Spannung (jetzt hält er 10,7 s, abgebrochen wird nach 9 s);
- Kamera drehen während des Abstoppens: Stopp und Dreh-Schritt würgten sich gegenseitig ab (jetzt kein Dreh-Schritt während Anlauf/Stopp);
- in der Luft kein Dreh-Schritt mehr (er kommt erst bei der Landung);
- der Anlauf kam unter etwa 50 Bildern/s fast nie (jetzt unabhängig von der Bildrate);
- Losgehen, während die Figur bis 60° neben der Kamera steht: kein schräger Anlauf mehr (nur bis 20° Abweichung);
- Sprint: kein Anlauf- und kein Stopp-Schritt mehr; Stopp beim Gehen und geduckt zielend greift jetzt (Grenze nach dem aktuellen Tempo);
- Bogen heben/senken fiel nach einem abgebrochenen Stopp oder kurz nach einem Schuss aus;
- beim Zielen nach oben/unten keine Anlauf-/Stopp-Schritte mehr (sie hätten die Zielneigung kurz verdeckt).
Dabei gefunden: der geduckte Rückwärts-Stopp mit rechtem Fuß lief nie (Rest kürzer als das Ausblenden) – jede Stopp-Zeile hat jetzt
mindestens 0,5 s. Offen im Koop-Handtest (4.15): Anlauf/Stopp beim Freund. Drei kleine Punkte stehen im Protokoll.

## Entscheidungen (in der Nacht von mir getroffen, bitte prüfen)

- **Anlauf und Stopp mit Root Motion** (die Animation bewegt die Figur): Der Archer-Anlauf braucht 1 s bis zum vollen Tempo, die
  Figur selbst nur 0,2 s; mit In-Place-Fassungen wären die Füße stark gerutscht. Der Anlauf läuft 1,5-mal so schnell und gibt nach
  0,45 s die Steuerung zurück. Der Stopp gleitet beim Laufen etwa 0,8 m aus. Beides einzeln abschaltbar (`AC_AshBogen` →
  AnlaufAn / StoppAn).
- **Dreh-Schritte nur ohne Zielen**: Im Stand folgt bis 60° nur der Oberkörper, darüber dreht die Figur mit dem Paket-Schritt
  (90°/180°, auch geduckt). Beim Zielen dreht sie direkt mit, damit das Zielen genau bleibt und der Koop-Freund die Richtung sieht.
- **Ausweichen mit dem echten Archer-Weg**: vorn eine Rolle (~1,6 m), rechts ~1 m, hinten und links nur ~0,7 m. Die alten
  Mocap-Kopien schoben 1,5 m mit rutschenden Füßen. **Frage an dich (Handtest 4.10): reicht die Weite?** Sonst strecke ich den Weg.
- **Normale Treffer auf der Stelle** (Rückstoß kommt vom Spiel), die großen Archer-Taumler (1,1–1,5 m) bleiben für schwere Treffer
  – wie deine Entscheidung vom 17.10. Beim Zielen kommt die Fassung mit erhobenem Bogen.
- **Sprung bleibt Mocap**: Archer hat keinen Absprung nach oben, nur das Fallen von einer Kante (Fall-Schleife + Landung).
- **Spannen mit Halten**: Archer `Aim_Pull` dauert nur 1,5 s; ich habe eine Kopie gebaut, die den gespannten Stand bis 10 s hält.
  Der Schuss beginnt im Bild genau am Loslass-Moment, damit der Pfeil zur Bewegung passt.
- **Ziehen/Wegstecken** mit den „Quick“-Fassungen (ähnlich lang wie bisher, Hand greift über die Schulter zum Rücken).
- Prüfungs-Grenzen: Rutschen seitwärts ohne Zielen „ideal + 20“ statt + 15 (Messstreuung 27–35 % im selben Aufbau);
  Haltungs-Prüfung vergleicht „näher am Archer-Satz als am alten Mocap“ statt fester Zentimeter.

## Gelernt

- **Mischraum-Raster verschmiert Richtungen**: UE rechnet Mischräume standardmäßig über ein Raster. Liegt ein Rasterpunkt über
  den Proben (hier seitwärts bei Tempo 300), zieht UE ihn auf die Kante zwischen den Schräg-Animationen – die laufen in Gegenphase
  und löschen die Beinbewegung aus (seitwärts rutschten die Füße 78–85 %). Abhilfe: Raster aus (`interpolate_using_grid`) und eine
  obere Probenreihe; jetzt 27–36 %, so viel wie die Animation selbst.
- **Kanal StateSlot liegt über allem** (in der Jess-Schicht hinter allen anderen Kanälen): Ganzkörper-Montagen dort verdecken
  Schläge, Treffer und die Zielhaltung – deshalb brechen Anlauf/Stopp bei jeder fremden Montage und jedem Haltungswechsel ab.
- **ESRPG beendet beim Treffer das Zielen**: Wer die Zielen-Fassung einer Reaktion will, muss den Bogen-Zustand vor dem Abbruch lesen.
- **Archer-Zielhaltung ist schon halb gespannt** (Hände 67 cm), der Schuss zieht noch einmal nach und lässt bei 0,5 s los.
- Stopp-Animationen beginnen mit sehr unterschiedlichem Tempo (seitwärts 423 cm/s) – sie starten jetzt ab dem Bild mit Lauf-Tempo.

## Fehler (meine, in der Nacht gefunden und behoben)

- Prüfschritte nicht nach Zeit sortiert: Das Loslassen lief erst nach allen Proben, die Stopp-Prüfung maß Unsinn.
- Mehrere Vorwärts-Verweise im Prüfwerkzeug (`kamera_um`, `an_platz` stehen weiter unten) brachen Läufe ab, bevor sie begannen.
- Backslash-Falle beim Bash-Heredoc zweimal wiederholt – Patches gehen nur noch als Datei.
- `kern` stand am Karten-Startpunkt direkt vor einem Hindernis; mit der Archer-Spannhaltung (Bogen 53 cm vor dem Körper) begann
  der Pfeil im Hindernis. Kein Spielfehler – Prüfung steht jetzt am freien Platz.
- Erster Entwurf von Anheben/Absenken überdeckte die Treffer-Reaktion beim Spannen; jetzt nur noch ohne fremde Montage.

## Morgen-Korrekturen (18.10., nach deinem ersten Blick)

Commit `2b18c82fd`, jede Korrektur mit Prüfung:
- **„Fetter Unterarm“ rechts:** meine Halte-Kopie von `Aim_Pull` hatte die Knochen beim Neuschreiben ein zweites Mal umgerechnet –
  der Arm war auf 72 % gestaucht. Jetzt spielt das Original, das Halten ist eine zweite Zeile desselben Originals (fast angehalten).
  `archer_zielen` misst die Armlänge (jetzt 30,5/29,1 cm wie im Stand).
- **Gleich schnell wie ohne Bogen:** Laufen 515, geduckt 232, Sprint 721 – wie ohne Bogen. Die Füße passen, weil die Mischräume über
  die obere Probenreihe schneller abspielen; Anlauf- und Stopp-Zeilen sind auf das neue Tempo gerechnet.
- **Linksklick zielt kurz vor dem Schlag:** nicht die Eingabe, sondern die Animation – alle Mocap-Bogen-Schläge beginnen in der
  Zielhaltung, der erste hält die Zughand 0,27 s am Gesicht. Der erste Schlag startet jetzt bei 0,27 s. Neue Prüfung
  `schlag_einstieg` (vorher 7 Proben in Zielhaltung, jetzt 0).

Gelernt: `get_bone_pose_for_frame` liefert schon umgerechnete Werte; wer sie als Rohdaten zurückschreibt, staucht die Knochen.
Rohdaten kommen über Python nicht heraus – Kopien mit neu geschriebenen Knochen-Spuren meiden.

## Übergangs-Prüfung (frischer Prüfer, 18.10. mittags)

Auf deinen Satz „die Übergänge sind unsauber – irgendwie alles“ hat ein frischer Prüfer den Code gelesen und jeden Übergang im
Spiel gemessen (neue Prüfteile `uebergaenge_lauf/_ziel/_kampf`: sechs Knochen je Bild, Sprung = > 150 cm/s und > 3× die Nachbarbilder).
Behoben in `ef5f0a319`, jeweils gemessen vorher/nachher:
- **Zucken am Anfang jeder Montage** (Anlauf, Stopp, Zielen, Dreh-Schritt, Schuss, Ziehen): die Jess-Schicht schaltete im ersten
  Bild auf ESRPGs Haltung (Hand 3–12 cm). Jetzt erst nach zwei Bildern – Prüfung `stance_zucken` 5 -> 0 Bilder.
- **Ausweichen mit Bogen** wurde nach 0,45 s abgewürgt (galt als Ausfallschritt) und blendete zusätzlich 0,5 s vor dem Ende aus
  (Wert aus der Rollen-Vorlage). Jetzt voller Weg (vorn 210, rechts 132, zurück 98, links 89 cm), schräg ohne 45°-Ruck.
- **Zielen an/aus, Ducken, Sprint**: die Bogen-Weichen blendeten 0,1 s (Kopf beim Ducken 58 cm in 5 Bildern). Jetzt 0,35 s, und die
  Archer-Lauf-Sätze laufen im Takt. Heben/Senken als Oberkörper-Montage nur ohne Laufeingabe (im Laufen sprang die Stand-Animation
  über die schwingenden Arme).
- **Schuss**: die Schuss-Animation hat eigene Zughaltung (21–35 cm neben der gehaltenen) – Einblenden 0,12 statt 0,05 s.
- **Dreh-Schritt** 0,15 s, **Bogen-Schläge** 0,2 s Einblenden.

Sauber gemessen jetzt: Losgehen/Anhalten (alle Richtungen bis auf 1–4 cm), Sprint an/aus, Zielen an/aus im Stand und Zielen an im
Lauf, Ducken/Aufstehen, Spannen, Halten, Absenken, Kombo-Ende, Ausweichen links, Wegstecken.

Bleibt (klein oder gewollt):
- Zielen aus im Laufen: ein Fuß 6,5 cm (die Ziel- und Lauf-Zyklen haben keine Takt-Marken; echte Abhilfe wären Sync-Marker).
- Dreh-Schritt ~6 cm, Ziehen aus dem Waffenlos-Stand ~11 cm, Schuss 2 cm am Kopf.
- Schläge: die Spitzen mitten im Schlag sind die echte Schlag-Geschwindigkeit der Animation (Fuß 1279 cm/s schon im Original).
- **Kapsel-Ruck beim Schlag aus dem Lauf: behoben** (dein Ja 18.10.): wie beim Faustkampf schlägt im Laufen nur der Oberkörper
  (fünf Kopien `Bow_Melee0*_MH_Oben` ohne Wurzelweg, Zeilen `Faust_B*_Oben`), die Beine laufen weiter – Prüfung `schlag_lauf`:
  Tempo vorher 515 -> 61, jetzt 515 -> 515. Ausweichen aus vollem Lauf bremst weiter schlagartig auf das Ausweich-Tempo (offen).
- **Bogen-Nahkampf zielte zwischendurch** (dein Hinweis nachmittags): alle Mocap-Bogen-Schläge beginnen und enden in der Zielhaltung
  (Zughand am Gesicht), der dritte zog die Hand mitten im Schlag 0,4 s zurück wie beim Spannen. Jetzt startet jeder Schlag nach der
  Zielhaltung und blendet aus, bevor die Hand zurückkommt (Kombo-Fenster endet dort, Treffer-Momente liegen alle davor); dritter Schlag
  `Bow_Melee04_Light` statt `Bow_Melee03_Light` (weiter drei leichte, zwei harte). Prüfung `schlag_kombo_ziel` (ganze Kombo + Ende):
  33 -> 0 Proben mit Zughand am Gesicht. Die dadurch unbenutzte Kopie `Bow_Melee03_Light_MH_Oben` ist mit deinem Ja gelöscht.
- Koop: Anlauf, Stopp, Dreh-Schritt und Heben/Senken starten nur auf dem Server – beim Freund kommen sie eine Netzlaufzeit später.

## Offen

- **Dein Handtest** Runde 4 (Seite oben), besonders 4.2 (Rutschen zwischen zwei Richtungen), 4.5/4.6 (Anlauf/Stopp – zu träge,
  zu lang?), 4.10 (Ausweich-Weite).
- Zwischen zwei Richtungen (z. B. halb vorn-rechts) mischen weiter Nachbar-Animationen in Gegenphase; echte Abhilfe wären
  Takt-Marken (Sync-Marker) auf allen Archer-Laufanimationen – nach deinem Urteil zu 4.2.
- In 8 von 16 Stopp-Richtungen haben beide Fuß-Fassungen am Einstieg denselben Fuß oben – dort passt der Fuß nur ungefähr.
- Geduckt ausweichen bleibt Mocap (Archer hat es nicht); geduckt ziehen nutzt die stehende Fassung (nur Oberkörper).
- `AshSetHitReaction`/`AshHealthZero` stehen auch in älteren Fassungen in `add_combat.mjs`/`add_tod_grab.mjs` – wer dort neu baut,
  überschreibt die Bogen-Fassung.
- Nicht mehr benutzte Mocap-Mischräume und -Animationen (Patrouille u. a.) liegen noch – nichts gelöscht, Löschen nur mit deinem Ja.
- `Bow_InPlace_Aim_Pull_Halten_MH` (die kaputte Kopie) wird nicht mehr benutzt – löschen nur mit deinem Ja.
- Nichts gepusht.
