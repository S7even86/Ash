# Übergabe an „Offen“ – Kampf, Banditen, Wetter (Stand 06.10.2026, ca. 22:30)

Von P6 an das Fenster „Offen“. Alles ist lokal committet, **nichts gepusht** (letzte P6-Commits `346c2121b`, `8ccaca379`).

## Handtest-Seite

- Seite: **Ash Testlauf Offen** – https://claude.ai/artifact/7BFFmG3sMHoD9njgYtWoih
- Markierungen liegen in der Seiten-Datenbank, Sammlung `checks` (Dokument je Punkt-ID: `status` ok/problem/open, `note`). Auslesen mit ArtifactData `list` auf die URL.
- **Gruppe 4 (Nachtests 06.10.) ist nicht angekommen.** S7even meldete „Gruppe 4 ist durch“, in der DB steht aber keiner der Punkte. Vermutlich war eine alte Fassung der Seite offen oder sie hatte keine Verbindung. S7even soll die Seite neu laden. Sind die Markierungen noch sichtbar, einmal umklicken; sonst die Ergebnisse im Chat nennen.

### Noch offene Punkte auf der Seite

| Stand | Punkte |
|---|---|
| Gruppe 4, neu (Korrekturen 06.10.) | nr1 Regen unter dem Dach · ng8b Bogenschütze trifft öfter · ng5b Pause nach dem Ansturm · ng6b Ansturm parieren · ng7b Flucht mitten im Ansturm · ng4b alle Nahkämpfer schlagen zu · ni1b V im Kampf |
| Nachtest nach Korrektur vom 04.10. (Notiz an der Seite) | k1, k7 Rolle länger · k5 Rolle aus dem Schlag · l2 Rolle um das Ziel · l4 Lebensbalken nicht mehr schwarz · i1 Ich-Sicht im Kampf · g1, g3 Banditen-Füße/Schritte · g5, g6 Ausholen/Pausen · g7 Flucht erreichbar · g9 Härte · ws2 Bildschirmtropfen je Stufe |
| am Übungsplatz allein testbar | b1–b4 Block/Parieren · t1, t2, t4 Treffer-Reaktion |
| optional, zwei Fenster | b5, t3 |
| noch nie getestet | k2 Rolle nach hinten · k8 keine Rolle im Wasser/überladen · g8 Bogenschütze · iu1 Gegenstand benutzen |
| Problem, gemeinsam ansehen | ws7 Regen-Spritzer sehen aus wie Ringe (Dach-Teil ist korrigiert → nr1) |

## Entscheidungen für S7even

1. **Streuung des Bogenschützen:** ESRPG-Standard ±5° bleibt bisher. Er trifft auf 12 m etwa jeden 2. Pfeil. Soll das so bleiben oder genauer bzw. ungenauer werden? Hängt an ng8b.
2. **Verteilen:** Der Vorschlag „C bleibt hinter A“ (Verhaltensänderung) ist nach den Korrekturen wohl unnötig. Die Prüfung „verteilen“ besteht jetzt 4 von 4 Läufen. Nur wieder aufgreifen, wenn ng4b oder g4 im Handtest schlecht ausfallen.
3. **ws7-Ringe:** gemeinsam ansehen (Aussehen der Spritzer).

## Kleinigkeiten, ohne S7even machbar (Ash-Editor nötig)

- ESRPG-Rennen: Wird ein Ziel in den ersten 0,1 s nach dem Controller-Start gesetzt, fehlt es im Blackboard. Der Bandit läuft dann mit, greift aber nie an. Abhilfe in `Tools/archiv-altes-ash/add_bandit.mjs`: nach `RunAI` das Ziel erneut ins Blackboard schreiben. Im Spiel selten.
- Weitere Prüfskripte (`Tools/check_*.py`) auf die Spielzeit-Uhr umstellen, wie in `check_bandits.py` und `check_combat.py` (`tick`: `GetTimeSeconds` des Servers statt Slate-dt). Bei 3–15 Bildern/s messen sie sonst falsch.
- Aufgeschoben aus der Durchsicht: Ansturm-Treffer ohne Sichtprüfung; `StopAnimMontage` beim Fliehen nur auf dem Server; Übungs-Angreifer flieht nach ca. 3750 Schaden.

## Werkzeuge und Ablauf

- Ledger mit allen Entscheidungen: `.superpowers/sdd/2026-10-03-paket7b-banditen/progress.md` (git-ignoriert).
- Checkliste: `docs/tests/week-08-checkliste.md`.
- Prüfungen: `Tools/run_check.sh "Tools/<skript>" <TAG>`
  - `check_bandits_all.sh` (19 Teile)
  - `check_combat.py` ASH-COMBATCHECK
  - `check_combat_view.py` ASH-CVIEWCHECK
  - `check_first_person.py` ASH-FPCHECK
  - `check_uebungsplatz.py` ASH-UEBUNGCHECK
- Logik neu einspielen, jeweils Skript, dann Setup:
  - `node Tools/archiv-altes-ash/add_bandit.mjs` + `Tools/archiv-altes-ash/setup_bandits.py`
  - `add_dodge.mjs` / `add_lockon.mjs` + `setup_combat.py`
  - `add_fp_holdpose.mjs` + `setup_fp_holdpose.py`
  - Aufrufe mit `MSYS_NO_PATHCONV=1`; Python über `Tools/ue_remote.py`.
- Bildrate: Mit offenem AshLager läuft das Testspiel nur mit 7–20 Bildern/s, kurzzeitig auch mit 3. Zeitkritische Prüfungen sind darauf jetzt eingestellt.
- Editor-Absprache: Mehrere Fenster benutzen den Ash-Editor. Vor jedem Play bei den anderen „frei/fertig“ abstimmen.

## Weitere offene Hinweise (nicht von P6)

- AshLager: 5 ungespeicherte Fab-Assets „Survival Kit – Bow“. S7even muss dort „Save All“ klicken.
- `AC_AshTemperature`, `L_AshTests`, `DT_Relationships.*` sind geändert, aber nicht committet. Sie stammen von anderen Fenstern.
- Wasser-Prüfungen `becken`/`unterwasser` sind seit 16:15 Ortszeit rot (erster Lauf nach Crafting Task 10). Das Crafting-Fenster untersucht es.
