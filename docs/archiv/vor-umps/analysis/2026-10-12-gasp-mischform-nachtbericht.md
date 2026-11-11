# GASP-Mischform – Nachtbericht 12.10.2026

Plan: [2026-10-11-gasp-bewegung-mischform.md](../../../superpowers/plans/2026-10-11-gasp-bewegung-mischform.md) · Aufbau und Wiederherstellung:
[gasp-einbau.md](../../../reference/gasp-einbau.md) · Handtest-Seite: https://claude.ai/artifact/VW6jJMwgx7PcquhUnCCkym

Gebaut direkt auf `phase0-fundament` (Sicherungs-Tag `vor-gasp-mischform`), nichts gepusht. Bildschirm war aus → Play-Prüfungen in
Häppchen ≤ 5, keine Zwei-Fenster-Läufe.

## Was jetzt im Spiel ist

- **Deine Spielfigur bewegt sich mit GASP:** Stehen, Gehen, Joggen, Rennen, Ducken, Springen. Haltungen mit Gegenständen, Angriffe,
  Block, Schwimmen, Tod und Ich-Sicht laufen wie vorher über ESRPG (Kopie `ABP_AshPlayer_MH`, das Original `ABP_Jess_MH` ist unverändert).
- **Drehung wie Souls:** frei in Laufrichtung; zur Kamera beim Bogen-Zielen, Blocken, Anvisieren und in der Ich-Sicht. ESRPGs Sperren
  (Schlafen, Aktionen) halten die Figur fest.
- **Fußschritte:** GASPs Schritt-Marken laufen jetzt über ESRPGs Fußschritt-System (Untergrund, 3D-Ton, Abdruck). Vorher spielte GASP
  eigene Töne überall gleich laut ab.
- GASP-Plugins fest im Projekt, die zwei experimentellen (Mover, MovieSceneAnimMixer) bleiben aus.

## Prüfungen (an der echten Spielfigur)

| Prüfung | Ergebnis |
|---|---|
| Laufen, Rolle, Ducken | PASSED – 101 Bilder/s, Füße am Boden |
| Souls-Drehung (frei, Zielen, Ich-Sicht, Anvisieren, gesperrt) | PASSED |
| Lenken (Kamera / A-D) | Kamera 38° Schiefe (wie Handtest 3, Grenze 45°), A/D 17°, Fuß max 15 cm |
| Fackel tragen | PASSED – Hand 5,6 cm wie alte Figur |
| Schwerthieb + Block | PASSED |
| Schwimmen | PASSED – im Wasser 11° geneigt (alte Figur 1°) |
| Fußschritte | PASSED – Schritt-Effekte entstehen (vorher 0) |
| Tod | PASSED – liegt (Becken 37 cm) |
| Alte Prüfungen | Kampf-Animationen, Ich-Sicht (1 Spieler), Schärfen, Pfeilarten PASSED |

**Abschluss-Review** (frischer Prüfer): „mit Fixes“, nichts Kritisches. Behoben: Drehsperren, Prüfteile an der echten Figur, Umzugs-Skript
im Repo. Offen (unten).

## Offen – für den Morgen mit dir (Bildschirm an)

1. **Koop mit 2 Fenstern:** Prüfteil `Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py koop_figur" ASH-GASPBEW` ist geschrieben,
   noch nicht gelaufen. Dazu die alten Zwei-Fenster-Prüfungen `check_dodge_release.py`, `check_fp_holdpose.py`.
   Risiko laut Review: Ich-Sicht/Anvisieren sind lokale Zustände – beim Mitspieler könnte die Drehung kurz abweichen, und seine Kopie
   bekommt keine Beschleunigung (Gleiten?).
2. **Handtest-Seite** durchklicken (20 Punkte + 2 Fragen).
3. **Fragen:** Armbrust behalten? (davon hängt ab, ob die Zustände Bomben/Schusswaffen aus der Kopie dürfen) · Probe aufräumen?
4. Beobachten: Ducken-Höhe (Becken 55 cm statt 43 cm in der Probe), Schwimm-Neigung 11°, Sprung/Landung ohne Ton.

## Entscheidungen, die ich nachts getroffen habe

Alle mit Begründung und Folgen im Ledger `.superpowers/sdd/2026-10-11-gasp-bewegung-mischform/progress.md` (Zeilen „Ruling“).
Die wichtigsten: Weiche hinter der alten Zustandsmaschine statt Umbau der Zustände (Werkzeug-Grenze); Prüfgrenzen Kamera-Lenken 45°,
Schwimmen 15°, Fußschritte „mind. 1 Effekt“; Koop auf morgen; Editor zweimal neu gestartet (erlaubt).
