# Ash-Figur – Handtest 2 (12.10.) – Bauplan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. Steps use checkbox (`- [ ]`) syntax.

**Goal:** S7evens 11 Punkte aus dem Handtest 2 umsetzen (ohne Werkzeuge = Teilprojekt B).

**Spec:** Entwurf `docs/superpowers/specs/2026-10-12-ash-figur-animation-design.md` + Antworten S7even 12.10.:
Executions = wehrloser Gegner von vorn **und** von hinten angeschlichen; Sitzen = X an, X/Bewegung aus, nur Optik;
Wegstecken = Waffe verschwindet (Halterung am Körper später); Fackel **nur** in den Fackel-Platz, nicht in 1–9.

**Global Constraints:** wie Plan Ash-Figur (PIE-Check, L_AshTests nie speichern, nichts pushen, Vendor unverändert,
Spieler-Animationen über `DT_AshAnimations_Player`). Jede Änderung mit Prüfung, die erst rot, dann grün ist.

| Task | Punkt | Inhalt | Prüfung |
|---|---|---|---|
| 1 | 1 | Ducken-Blend-Spaces: Tempo-Raster 50 (Proben rutschten auf Tempo 0) | `review_pruefen` (keine Bewegungs-Animation bei Tempo 0) – **erledigt 2d94495a9** |
| 2 | 2 | Fackel vor sich: bei Haltung Fackel Arm-Drehung (Ober-/Unterarm rechts, Stellknopf) in `ABP_AshFigur` | Play: Hand höher/weiter vorn als ohne (Messung Hand–Becken) |
| 3 | 4 | Kombo lenkbar: während Angriff Drehung zur Eingabe mit begrenzter Rate statt Sperre | Play: Angriff mit Seitwärts-Eingabe → Gier ändert sich |
| 4 | 5 | Rolle langsamer + weiter: Rate 1,05, Wurzelbewegung ×1,25 während der Rolle | Play `laufen_bew` Rolle ≥ 350 cm, Dauer ≥ 1,1 s |
| 5 | 3 | Sprint-Angriff: im Sprint klicken → Zeile `Attack_<Haltung>_Run` (Run-To-Attack) | Play: Sprint + Klick → `AS_*_Run-To-Attack` |
| 6 | 11+10 | Ziehen/Wegstecken mit Paket-Animation im Oberkörper (Beine laufen weiter), ESRPG-Halt weg; R halten bzw. gleiche Taste nochmal → wegstecken | Play: wechseln im Laufen → Montage `AS_Equip_*` im UpperBody, Tempo > 300 |
| 7 | 8 | Sitzen: X → Sit_Start/Loop, X oder Bewegung → Sit_End | Play: X → Sitz-Montage, Bewegung → steht auf |
| 8 | 7 | Fackel nur in den Fackel-Platz (nicht 1–9) | Play/Python: Fackel lässt sich nicht in 1–9 legen |
| 9 | 6 | Executions: wehrlos von vorn + angeschlichen von hinten; Paket `AS_*_Execution_0x` + `AS_*_Enemy_Execution_0x` | Play: Puppe/Bandit wehrlos → Taste → beide Animationen, Gegner tot |

Ledger: `.superpowers/sdd/2026-10-12-ash-figur-handtest2/progress.md`. Teilprojekt B (Werkzeuge, Essen, Trinken …) danach.
