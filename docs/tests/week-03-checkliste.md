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

## Bekannt, kein Fehler
- Angelegte Kleidung aus dem Inventar ist am MetaHuman **nicht sichtbar** (ESRPG-Kleidung gibt es nur für die alte Figur). Werte (Isolation, Rüstung) wirken trotzdem.
- Die Bewegungen sind noch die einfachen ESRPG-Animationen; realistische Fortbewegung (GASP) folgt als eigenes Paket.
- Die Frau (MH_Ash_F) ist noch nicht zusammengebaut.

## Befunde
1. **Erster Testlauf (29.09.):** 13 Punkte ok (Bewegung, Kombo, Werkzeuge, Bauen, Fackel, Essen, Zerlegen, Koop, ca. 70 FPS). Werkzeug sitzt nicht exakt in der Hand → später mit eigenen Meshes.
2. **Haare mal da, mal nicht:** LOD-Synchronisierung fehlte (ergänzt). Nachtest: Haare wechseln beim Bewegen/auf Entfernung → Haar-Stufen auf 1/1/1/3 gesetzt (nah und mittel gleich). Nachtest: Haar-„Mesh verschiebt sich“ beim Loslaufen nach vorn, nur bei der eigenen Figur, beim Stehenbleiben weg.
   **Ursache (gefunden 29./30.09.):** Die Spielkamera hängt 300 cm hinter der Figur – knapp unter der Grenze (ca. 330 cm), an der der MetaHuman von Detailstufe 0 auf 1 umschaltet. Beim Loslaufen bleibt die Kamera kurz zurück (Kamera-Verzögerung, bis ca. 360 cm) → Körper und Gesicht schalten auf Stufe 1 → die Haare sitzen auf dem gröberen Gesicht und sehen anders aus. Beim Stehenbleiben holt die Kamera auf → wieder Stufe 0. Der andere Spieler sieht das nicht, weil sich sein Abstand dabei nicht ändert. Nachweis per Bildfolgen: mit fest eingestellter Stufe 0 (oder fest 1) sehen Stand und Lauf gleich aus; ohne Kamera-Verzögerung ebenso; Kamera stehend auf 345 cm zeigt schon den Lauf-Look. Material, Haar-Breite und Bildglättung waren es nicht.
   **Lösung:** Die eigene Figur zeigt immer Stufe 0 (Funktion `UpdateLocalPlayerLOD` in `BP_AshPlayerCharacter`, aufgerufen bei „Controller Changed“; nachbaubar mit `Tools/add_local_player_lod.mjs`). Andere Spieler bleiben automatisch. Bildfolge mit Lösung: Stand und Lauf gleich. Prüfung mit 2 Spielern: in beiden Fenstern eigene Figur fest Stufe 0, andere Figur automatisch. Nachtest S7even offen.
3. **Hemd wie Gewand, Füße im Boden / auf Zehenspitzen:** Ursache war ein Fehler im Umrechner (Schritt „Root Motion“ mit Ziel-Wurzel `pelvis`): Das Becken lag in allen Animationen auf Bodenhöhe, Hemd und Hose (am Becken befestigt) wurden bis zum Boden gezogen. Umrechner korrigiert, 383 Animationen neu berechnet, 19 Montagen neu verknüpft (Commit `ec5aded3`). Messung im Spiel: Becken auf Hüfthöhe, Ballen ca. 1 cm über dem Boden. Nachtest offen.
