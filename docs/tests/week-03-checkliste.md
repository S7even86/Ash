# Test Woche 3 – MetaHuman-Spielfigur (Paket 2)

Stand: 29.09.2026 · Tester: S7even · Karte: `L_AshTests` · Abhaken auf der Seite [Ash Testlauf Woche 3](https://claude.ai/artifact/7ns9jTCdNwEarGUeUMrg2V) (privat)

Play-Menü: **2 Spieler**, **Play As Listen Server**. Die Figur ist für beide Spieler `BP_AshPlayerCharacter` (MetaHuman „MH_Ash_M“ mit umgerechneten ESRPG-Animationen).

## Aussehen
- [ ] Kopf, Haare, Bart, Augenbrauen sichtbar; Gesicht bewegt sich nicht seltsam (keine verzerrten Stellen).
- [ ] Kleidung (Hemd/Hose des MetaHumans) sitzt am Körper und bewegt sich mit.
- [ ] Keine Reste der ESRPG-Figur (Low-Poly-Teile, Pirat mit Kopftuch).

## Bewegung
- [ ] Stehen (Idle): Füße auf dem Boden, keine Zehenspitzen, keine T-Pose.
- [ ] Gehen und Joggen (WASD).
- [ ] Sprinten (Shift).
- [ ] Springen (Leertaste) und Landen.
- [ ] Ducken (C oder Strg).

## Aktionen
- [ ] Schlagen mit bloßen Händen (Linksklick), zweiter Schlag der Kombo folgt.
- [ ] Baum fällen mit Steinaxt (Werkzeug-Animation).
- [ ] Erz abbauen mit Spitzhacke.
- [ ] Bauen (Bauplan, Fundament setzen) – Animation beim Bauen.
- [ ] Fackel in der Hand: sitzt in der rechten Hand, keine T-Pose.
- [ ] Essen oder Trinken (z. B. Beeren, Kräutertrank).
- [ ] Kadaver zerlegen mit Messer.

## Koop und Leistung
- [ ] Beide Spieler sehen einander als MetaHuman mit passenden Bewegungen.
- [ ] Leistung: Konsole (Taste `^` oder `~`) → `stat fps` eingeben: **mindestens 60 FPS**, wenn beide MetaHumans im Bild sind. Wert notieren.

## Ich-Sicht / First Person (Paket 3, 30.09.)
Taste **V** wechselt zwischen Schulter-Sicht und Ich-Sicht. Automatische Prüfung: `Tools/check_first_person.py` („ASH-FPCHECK PASSED“; vorher `Tools/archiv-altes-ash/editor_foreground.ps1`). Test S7even 30.09. über die Seite (IDs f1–f7):
- [x] **f1** V wechselt die Sicht weich hin und zurück, kein Springen der Kamera. — *Problem (Befund 4), behoben; danach „zu langsam“ (Befund 8), beschleunigt; Nachtest S7even 30.09.: „Test passt“.*
- [x] **f2** Kein Kopf, keine Haare im Bild – auch beim Hinunterschauen und beim Laufen; der eigene Schatten hat weiterhin einen Kopf.
- [ ] **f3** Hände und Werkzeug (Fackel, Axt, Spitzhacke) sind im Bild; beim Schlagen sieht man die Arme. — *Problem (Befund 5); Entscheidung 30.09.: bekannt, Lösung mit Paket 7.*
- [x] **f4** Maus schnell drehen: Arme und Werkzeug bleiben vor der Kamera.
- [x] **f5** Treffen, was in der Bildmitte ist: Baum fällen, Kräuter mit E sammeln, mit dem Holzhammer ein Bauteil setzen.
- [x] **f6** In der Ich-Sicht Play beenden und neu starten: startet wieder in der Ich-Sicht.
- [x] **f7** Koop: Fenster 1 in der Ich-Sicht – in Fenster 2 hat diese Figur Kopf und Haare; V auch in Fenster 2 drücken.

## Neu auf der Testkarte (30.09.)
- [x] **n2** Eiche (Reihe 4) mit dem Modell aus „MAE Oak Forest“ statt der Palme; fällen → Stumpf bleibt, Eichenholz fällt. — *ok (S7even 30.09.).*

## Bekannt, kein Fehler
- Angelegte Kleidung aus dem Inventar ist am MetaHuman **nicht sichtbar** (ESRPG-Kleidung gibt es nur für die alte Figur). Werte (Isolation, Rüstung) wirken trotzdem.
- Die Bewegungen sind noch die einfachen ESRPG-Animationen; realistische Fortbewegung (GASP) folgt als eigenes Paket.
- Die Frau (MH_Ash_F) ist noch nicht zusammengebaut.

## Befunde
1. **Erster Testlauf (29.09.):** 13 Punkte ok (Bewegung, Kombo, Werkzeuge, Bauen, Fackel, Essen, Zerlegen, Koop, ca. 70 FPS). Werkzeug sitzt nicht exakt in der Hand → später mit eigenen Meshes.
2. **Haare mal da, mal nicht:** LOD-Synchronisierung fehlte (ergänzt). Nachtest: Haare wechseln beim Bewegen/auf Entfernung → Haar-Stufen auf 1/1/1/3 gesetzt (nah und mittel gleich). Nachtest: Haar-„Mesh verschiebt sich“ beim Loslaufen nach vorn, nur bei der eigenen Figur, beim Stehenbleiben weg.
   **Auslöser (29./30.09.):** Die Spielkamera hängt 300 cm hinter der Figur – knapp unter der Grenze (ca. 330 cm), an der der MetaHuman von Detailstufe 0 auf 1 umschaltet. Beim Loslaufen bleibt die Kamera kurz zurück (Kamera-Verzögerung, bis ca. 360 cm) → Stufe 1; beim Stehenbleiben wieder Stufe 0. Erste Lösung (Commit `e0615dc3`): eigene Figur immer Stufe 0 (`UpdateLocalPlayerLOD`).
   **Nachtest S7even (30.09., Video):** Im zweiten Fenster wechselt die **fremde** Figur die Haar-Optik, wenn sie zwischen ca. 2,5 und 5 m läuft – dieselbe Stufe-0/1-Grenze.
   **Eigentliche Ursache (30.09.):** Nicht die Haare selbst, sondern die **Kopfhaut**. Der MetaHuman-Zusammenbau „Optimized“ hat im Gesicht nur die Original-Stufen 1/3/5/7; ab Original-Stufe 2 malt Epic die Frisur in die Haut-Texturen (`T_Head_LOD3_*`, `T_Head_LOD5to7_*`, dort auch die Augenbrauen) – gedacht für Haar-Karten/Haar-Helm auf Entfernung. Wir zeigen dort aber echte Haare → echte Haare über aufgemalten = dunkler, dichter, „verschoben“. Nachweis: Stufe 1 ohne Haare zeigt eine dunkle aufgemalte Kappe; mit der Haut der Stufe 0 ist sie kahl und die Haare sehen aus wie auf Stufe 0. Die erste Beschreibung („Haare sitzen auf dem gröberen Gesicht“, „Material war es nicht“) war unvollständig – geprüft war damals nur das Haar-Material, nicht die Haut; `e0615dc3` hat die Ursache für die eigene Figur nur verdeckt. Außerdem fehlten der Figur Epics Creator-Haarmaterialien (`MI_WI_*`), daher falsche Haarfarbe und das frühere „Perücke“-Urteil über die Haar-Karten.
   **Lösung (Entscheidung S7even „Weg A“ + Creator-Farben):** Funktion `UseUnbakedScalpSkin` im Konstruktions-Skript gibt den groben Gesichts-Stufen die Haut der Stufe 0 (per Slot-Name, gilt auch für weitere MetaHumans; `Tools/add_unbaked_scalp_skin.mjs`); echte Haare auf allen Stufen (Zuordnung 1,1,1,1 – Karten wirkten auf 13 m heller/gemustert, Helm dunkler); Haare mit Creator-Materialien (`Tools/archiv-altes-ash/create_player_character.py`). Prüfung: `Tools/check_player_hair.py` (PASSED, 4 Figuren in 2 Fenstern); Bildfolgen Stufe 0–3 und Automatik gleich. Die Notlösung aus `e0615dc3` (`UpdateLocalPlayerLOD`, eigene Figur fest Stufe 0) ist entfernt (S7even, 30.09.); alle Figuren wählen ihre Stufe wieder automatisch. Später mit weiteren Figuren nochmal prüfen (S7even). **Nachtest S7even (30.09.): ok** – eigene und fremde Figur, beide Fenster.
3. **Hemd wie Gewand, Füße im Boden / auf Zehenspitzen:** Ursache war ein Fehler im Umrechner (Schritt „Root Motion“ mit Ziel-Wurzel `pelvis`): Das Becken lag in allen Animationen auf Bodenhöhe, Hemd und Hose (am Becken befestigt) wurden bis zum Boden gezogen. Umrechner korrigiert, 383 Animationen neu berechnet, 19 Montagen neu verknüpft (Commit `ec5aded3`). Messung im Spiel: Becken auf Hüfthöhe, Ballen ca. 1 cm über dem Boden. **Nachtest S7even (30.09., Seite: „Stehen“ und „Kleidung sitzt“): ok.**
4. **Ich-Sicht, f1 (S7even 30.09.): „Der Kopf wird zu früh ausgeblendet … beim Kamerawechsel wird der Körper kurz ohne Kopf angezeigt.“** Bestätigt und gemessen: Der Kopf wurde im Bild des Tastendrucks ausgeblendet, die Kamera brauchte aber ca. 0,35 s (15 Bilder), bis sie näher als 40 cm am Kopf war. Ursache: Ausblenden hing am Umschalten, nicht an der Kamera-Position. **Lösung (Commit `f9a1f106`):** `UpdateHeadVisibility` blendet Kopf/Haare abhängig vom Abstand Kamera–Augen aus (unter 45 cm bzw. Federarm unter 40 cm) und beim Zurückschalten sofort wieder ein; die letzte Strecke durch den ausgeblendeten Kopf fährt die Kamera zügig (400 cm/s statt des langsamen Auslaufens, sonst sähe man beim Hinunterschauen ca. 0,5 s den offenen Hals). Gespeicherte Ich-Sicht beim Start: ohne Kamerafahrt. Prüfung misst jetzt jedes Bild beim Umschalten: 0 Bilder „Körper ohne Kopf“, 0 Bilder „Blick ins Kopfinnere“ (hin und zurück, 58–60 FPS), auch im Fenster des Mitspielers. Nachtest S7even offen.
5. **Ich-Sicht, f3 (S7even 30.09.): „Ich denke, das liegt am FOV, dass man das Werkzeug kaum sieht.“** Gemessen (Blick geradeaus, Fackel): rechte Hand 16 cm vor, 27 cm rechts, 27 cm unter der Kamera (60° seitlich, 60° nach unten); Fackel-Griff 42° seitlich, 24° nach unten – bei 16:9 (±45° / ±29°) genau in der Bildecke. Vergleichsbilder mit Blickwinkel 90/100/110 (`Ash/Saved/Screenshots/Ash_Vergleich/ichsicht_fov.png`): bei 100 nur die Flamme in der Ecke, bei 110 die Fackel am Rand. Ursache ist die Hand-Haltung der ESRPG-Animationen (für die Schulter-Sicht gemacht), der Blickwinkel hilft nur wenig. Wege: (A) Blickwinkel in der Ich-Sicht auf ca. 100; (B) eigene Halte-Pose für die Ich-Sicht (rechte Hand per Two-Bone-IK vor die Kamera, nur lokal, nur mit Einhand-Gegenstand, nicht während Schlag-Animationen) – Werkzeug-Knoten im Animations-Blueprint sind per MCP erreichbar. Epics „First Person Rendering“ (UE 5.8) scheidet aus (nimmt der Figur den Schatten, braucht VSM/kein statisches Licht, holt eine Hand neben der Kamera nicht ins Bild). **Entscheidung S7even (30.09.): erst mal so lassen, als bekannt führen und mit dem Kampf-Paket (Paket 7, eigene Animationen) lösen.**
6. **Bildrate (S7even 30.09.: Ich-Sicht ca. 60, Schulter-Sicht ca. 55 FPS; 29.09. ca. 70):** Kein Rückschritt durch Ich-Sicht oder Eiche. Messung im Play mit 2 Fenstern (`fps_ab`, je 3 s): Grundzustand 64–65 FPS, Ich-Sicht 66, ohne Eiche 66, ohne Fichte 65, ohne Haar-Strähnen 72, ohne Schatten 68, halbe Auflösung 66. Halbe Auflösung ändert nichts → nicht die Grafikkarte begrenzt, sondern die Rechenarbeit für zwei Spielwelten in einem Editor-Prozess (1 Fenster: 100–120 FPS). Die 70 vom 29.09. stammen von einem Stand, in dem die Haare teils fehlten; aus dem Log von heute: ca. 70 FPS in den ersten Sekunden, 54–60 nach dem Öffnen einer Kiste. Einziger klarer Posten: echte Haar-Strähnen auf allen Detailstufen (ca. 7 FPS bei 2 Fenstern, Entscheidung „Weg A“). Belastbare Zahlen erst im eigenständigen Spiel in Zielauflösung; dort begrenzt `bSmoothFrameRate` derzeit auf ca. 62 FPS (prüfen in Paket 8).
7. **Stand nach dem Nachtest (S7even 30.09.):** Eiche ok. Zur Ich-Sicht: „wir passen die Ich-Ansicht nochmal an“ – Paket 3 gilt deshalb noch nicht als abgenommen, der Tag `week-03` wird erst nach dieser Anpassung gesetzt. Was genau geändert werden soll, ist noch zu klären (Umschalt-Verhalten, Werkzeug-Sichtbarkeit aus Befund 5, Blickwinkel).
8. **Anpassung Ich-Sicht, geklärt mit S7even (30.09. nachmittags):** Drei Wünsche. (a) **Umschalten zu langsam**, Kamerafahrt soll bleiben. (b) **Hand und Werkzeug dauerhaft unten rechts im Bild**, beim Schlagen schwingt das Werkzeug sichtbar durchs Bild. (c) Blickwinkel: auch 110 zeigt zu wenig von Hand und Werkzeug – Ursache ist also die Haltung, nicht der Blickwinkel; er wird erst an Bildern mit der neuen Haltung gewählt. **Entscheidung: jetzt nur (a); (b) und (c) mit Paket 7** (vorher ein Versuch an einer Kopie von `ABP_Jess_MH` mit Vergleichsbögen: Arm per Zusatz-Drehung anheben gegen Hand per Two-Bone-IK an die Kamera binden; dem MetaHuman-Skelett fehlen `ik_hand_*`-Knochen).
   **(a) umgesetzt:** ESRPG blendet die Kamera mit festem Wert weich über (`UpdateCamera`, FInterpTo 5) – gemessen 0,43 s zum Kopf, 0,57 s zurück (bis 95 % des Abstands). Neu fährt `AC_AshCameraMode.UpdateSwitch` nach dem Tastendruck Federarm-Länge und Schulter-Versatz mit festem Tempo zum Ziel (`SwitchTime` = 0,2 s, einstellbar); Zielen und Haltungswechsel behalten das ESRPG-Tempo. Die frühere Sonderregel für die letzte Strecke durch den Kopf (`FinishSpeed`) entfällt. Gemessen: **0,14 s hin, 0,13 s zurück**, weiterhin 0 Bilder „Körper ohne Kopf“ und 0 Bilder „Blick ins Kopfinnere“, auch im Fenster des Mitspielers (`Tools/check_first_person.py` prüft jetzt auch die Dauer, höchstens 0,35 s: PASSED). **Nachtest S7even (30.09.): „Test passt“.** Damit ist Paket 3 abgenommen (Tag `week-03`); offen bleibt nur f3 (Hand/Werkzeug im Bild) – bekannt, Lösung mit Paket 7.
