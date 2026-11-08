# Nachtbericht Animationen – 13.10.2026 (PC an, Bildschirm aus)

Play-Prüfungen liefen nur in Häppchen von höchstens 5 Läufen mit Pause dazwischen, kein Absturz. Nichts gepusht.

## 1. Waffen-Halterungen – gebaut

Plan `docs/superpowers/plans/2026-10-13-halterungen.md`, Doku `docs/reference/bewegung-einbau.md` (Abschnitt Halterungen),
Einstellhilfe `docs/anleitungen/editor-einstellungen.md` §41.

- Weggesteckte Waffen hängen an der **Hüfte links** (zuletzt benutzt), **Hüfte rechts** (davor) und auf dem **Rücken** (Speer, Bögen,
  Schaufeln, Hacken). Die Fackel kommt nie an den Körper.
- **Ziehen/Wegstecken:** Es läuft die Paket-Bewegung. Die Waffe wechselt erst im Griff-Moment von der Halterung in die Hand bzw. zurück.
- **Wechsel:** Schwert → Speer dauert **1,1 s**.
- **Werkzeuge und Bogen** haben jetzt ebenfalls eine Zieh-Bewegung.
- **Die Paket-Bewegung greift nicht an die Hüfte.** Einhändig greift die Hand über die Schulter an den oberen Rücken, zweihändig hinter den
  unteren Rücken. Deshalb führe ich die Hand bei **beiden** Hüften (nicht nur rechts) per Hand-Ziel zur Halterung. Ohne Hand-Ziel war sie
  77–92 cm entfernt, jetzt 12–15 cm. Ein-/ausschalten: `HueftIK` (0 = aus).
- Waffen, die nicht mehr in der Schnellleiste liegen, verschwinden vom Körper.
- **Einstellung „Waffen am Körper zeigen“:** Speichern und Wirkung sind gebaut. Die **Zeile im Einstellungsfenster fehlt noch**, weil ein
  anderer Chat gerade an den Menütexten arbeitet (ungespeicherte Änderungen in `ST_Ash_UI.csv`).
- Prüfungen grün:
  - `halter_belegung_bew`, `halter_ziehen_bew` (auch geduckt), `halter_wechsel_bew`, `halter_werkzeug_bew`
  - `halter_doppelt_bew` (schnell hintereinander, Rolle beim Ziehen), `halter_rechts_bew`, `halter_einstellung_bew`
  - Rückfall: alle bisherigen Bewegungs-, Kombo-, Hinrichtungs-, Sitz-, Nahkampf- und Pfeil-Prüfungen
- Unabhängige Schlussprüfung: 0 kritisch. 3 von 5 wichtigen Punkten behoben:
  - Langbogen lag an der Hüfte.
  - Der Bogen hängt am Rücken jetzt mit der Lage der linken Hand.
  - Eine Waffe, die man in der Hand aus der Schnellleiste nimmt, schiebt keine andere mehr vom Körper.
- Von den zwei übrigen wichtigen Punkten war einer schon erfüllt: Die Einstellung steht im Standard auf „an“. Offen bleibt der Koop-Test.

**Bitte im Handtest ansehen:**
1. Wie die Waffen an Hüfte und Rücken hängen; Lage und Drehung sind einstellbar (`SlotPose`, Anleitung §41).
2. Ob der Griff zur Hüfte natürlich wirkt.
3. Wie der Bogen auf dem Rücken hängt.
4. Koop mit zwei Fenstern: Sieht der Mitspieler die Halterungen?

## 2. Weitere Punkte der Nachtliste

- **Eingabe merken (Fahrplan A+):** Eine neue Prüfung (`kombo_frueh_bew`) ist grün. Ein früher zweiter Klick wird gemerkt, nichts zu bauen.
- **Ausweichen aus dem eigenen Schlag (Fahrplan C/3):** Eine neue Prüfung (`rolle_schlag_bew`) ist grün. Die Rolle ist bei 0,2 s gesperrt
  und ab 0,35 s erlaubt; der Treffer von Paket-Angriff 1 liegt bei 0,26 s, also davor.
- **Teilprojekt B vorbereitet:** `docs/archiv/vor-umps/analysis/2026-10-13-teilprojekt-b-vorschlag.md` enthält, was das Paket hat, die Zuordnung, die
  Reihenfolge und 5 Fragen an dich.
- **Doppelte Animations-Marken aufräumen:** nicht gemacht (Risiko ohne Bildschirm), bleibt offen.

## 3. Schlussprüfung Handtest 2 + 3 (frischer Prüfer) – Fehlerliste

**Behoben heute Nacht:**
- Der Todesstoß einer Hinrichtung konnte durch Rüstung abgefangen werden. Der Bandit wäre dann liegen geblieben, die KI aus. Der Schaden
  liegt jetzt weit über dem Restleben.
- Das Opfer wurde bei jedem Angriff gemerkt. Ein normaler Schlag während einer Hinrichtung hätte so den falschen Gegner töten können.
  Jetzt wird das Opfer nur noch bei Hinrichtung und Schleichangriff gemerkt.
- Geprüft und nicht nötig: „Hinrichtung mit einer Waffe ohne eigene Zeile“. Alle Angriffswaffen haben Hinrichtungs-Zeilen, und Werkzeuge
  laufen über einen eigenen Weg. Eine Prüfung mit dem Steinbeil ist grün.

**Offen (wichtig):**
1. Während einer Hinrichtung kann man die Figur noch drehen (Kombo-Lenkung 240 °/s).
2. Hinrichtungen im Koop sind ungeprüft: Der Server liest die Haltung aus der Animation des Spielers.
3. Die Rollen-Prüfung misst Rolle und Gehen zusammen. Ob die Rolle noch „langsamer und weiter“ wirkt, bitte im Handtest ansehen.
4. „Gleiche Taste nochmal = wegstecken“ gilt jetzt für jeden Aufruf von ESRPG, auch wenn ESRPG selbst den Platz neu wählt.
5. Beim Sitzen fehlen Ausstiege für Springen, Rolle, Treffer, Niedergeschlagen werden, Tod und Schwimmen.

**Offen (klein):**
- Die Schleich-Prüfung prüft nicht „nur Ahnungslose“.
- Der Schleich-Bonus nutzt einen festen 0,9-s-Zeitgeber.
- `schlag_ende_bew` kann nicht fehlschlagen.
- Der Fackel↔Schwert-Impuls ist mit den Halterungen überflüssig.
- Werkzeug-Reste in `ziehen_rennen` und `zieh_bedingungen`.
- Veraltete Doku-Werte zur Rolle (Rate 1,25).

**Für den Handtest (aus beiden Prüfungen):**
- Koop: Hinrichtungen, Schleichangriff, Sitzen und Halterungen aus Sicht des Mitspielers.
- Hinrichtung, wenn ein zweiter Bandit daneben steht; während der Hinrichtung Maus bewegen oder rollen.
- Sitzen: mit W/A/S/D aufstehen; Leertaste, Rolle oder Treffer im Sitzen.
- R halten mit der Fernwaffe; Gegenstand in den gewählten leeren Platz aufheben; letzten Gegenstand eines Platzes aufbrauchen.
- Gefühl der Rolle (Dauer und Weite); geduckt mit Schwert oder Speer stehen bleiben; geduckt Fackel↔Schwert wechseln.
