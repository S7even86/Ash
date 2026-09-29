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
2. **Haare mal da, mal nicht:** LOD-Synchronisierung fehlte (ergänzt). Nachtest: Haare wechseln beim Bewegen/auf Entfernung → Haar-Stufen auf 1/1/1/3 gesetzt (nah und mittel gleich). Nachtest offen.
3. **Hemd wie Gewand, Füße im Boden / auf Zehenspitzen:** Ursache war ein Fehler im Umrechner (Schritt „Root Motion“ mit Ziel-Wurzel `pelvis`): Das Becken lag in allen Animationen auf Bodenhöhe, Hemd und Hose (am Becken befestigt) wurden bis zum Boden gezogen. Umrechner korrigiert, 383 Animationen neu berechnet, 19 Montagen neu verknüpft (Commit `ec5aded3`). Messung im Spiel: Becken auf Hüfthöhe, Ballen ca. 1 cm über dem Boden. Nachtest offen.
