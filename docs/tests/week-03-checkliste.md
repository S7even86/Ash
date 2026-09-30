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
Taste **V** wechselt zwischen Schulter-Sicht und Ich-Sicht. Automatische Prüfung: `Tools/check_first_person.py` („ASH-FPCHECK PASSED“, 30.09.: Kamera 2–3 cm an den Augen, auch beim Hinunterschauen; Kopf/Haare nur für den eigenen Blick ausgeblendet; Körper folgt dem Blick; Wahl bleibt nach Neustart).
- [ ] V wechselt die Sicht weich hin und zurück, kein Springen der Kamera.
- [ ] Kein Kopf, keine Haare im Bild – auch beim Hinunterschauen und beim Laufen; der eigene Schatten hat weiterhin einen Kopf.
- [ ] Hände und Werkzeug (Fackel, Axt, Spitzhacke) sind im Bild; beim Schlagen sieht man die Arme.
- [ ] Maus schnell drehen: Arme und Werkzeug bleiben vor der Kamera.
- [ ] Treffen, was in der Bildmitte ist: Baum fällen, Kräuter mit E sammeln, mit dem Holzhammer ein Bauteil setzen.
- [ ] In der Ich-Sicht Play beenden und neu starten: startet wieder in der Ich-Sicht.
- [ ] Koop: Fenster 1 in der Ich-Sicht – in Fenster 2 hat diese Figur Kopf und Haare; V auch in Fenster 2 drücken.

## Neu auf der Testkarte (30.09.)
- [ ] Eiche (Reihe 4) mit dem Modell aus „MAE Oak Forest“ statt der Palme; fällen → Stumpf bleibt, Eichenholz fällt.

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
   **Lösung (Entscheidung S7even „Weg A“ + Creator-Farben):** Funktion `UseUnbakedScalpSkin` im Konstruktions-Skript gibt den groben Gesichts-Stufen die Haut der Stufe 0 (per Slot-Name, gilt auch für weitere MetaHumans; `Tools/add_unbaked_scalp_skin.mjs`); echte Haare auf allen Stufen (Zuordnung 1,1,1,1 – Karten wirkten auf 13 m heller/gemustert, Helm dunkler); Haare mit Creator-Materialien (`Tools/create_player_character.py`). Prüfung: `Tools/check_player_hair.py` (PASSED, 4 Figuren in 2 Fenstern); Bildfolgen Stufe 0–3 und Automatik gleich. Die Notlösung aus `e0615dc3` (`UpdateLocalPlayerLOD`, eigene Figur fest Stufe 0) ist entfernt (S7even, 30.09.); alle Figuren wählen ihre Stufe wieder automatisch. Später mit weiteren Figuren nochmal prüfen (S7even). **Nachtest S7even (30.09.): ok** – eigene und fremde Figur, beide Fenster.
3. **Hemd wie Gewand, Füße im Boden / auf Zehenspitzen:** Ursache war ein Fehler im Umrechner (Schritt „Root Motion“ mit Ziel-Wurzel `pelvis`): Das Becken lag in allen Animationen auf Bodenhöhe, Hemd und Hose (am Becken befestigt) wurden bis zum Boden gezogen. Umrechner korrigiert, 383 Animationen neu berechnet, 19 Montagen neu verknüpft (Commit `ec5aded3`). Messung im Spiel: Becken auf Hüfthöhe, Ballen ca. 1 cm über dem Boden. **Nachtest S7even (30.09., Seite: „Stehen“ und „Kleidung sitzt“): ok.**
