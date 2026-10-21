# Handtest Bogen Essential, Befunde von S7even (20.10.)

Handtest-Seite: https://claude.ai/artifact/6frJJQJVKNsQGaUDAmjAvS (Punkte 5.1–5.22, Entscheidungen E1/E2). Stand im Spiel: Commit c8aca09ec.
Hier stehen die Befunde, die S7even im Chat meldet, in der Reihenfolge der Meldung. Gebaut wird nach dem Handtest in einem Rutsch.

## Befunde

1. **Kurzer Linksklick beim Zielen lässt den Pfeil verschwinden.** Zielen (rechte Taste halten), dann kurz links klicken: kein Schuss, aber der Pfeil ist weg. Zielen loslassen und wieder zielen: Pfeil wieder da.
   Vermutung: der Spann-Start blendet den Pfeil aus oder setzt ihn an die Zughand, der Abbruch unter der Mindest-Spannzeit stellt ihn nicht zurück (`BgPfeilZeigen` sendet nur bei Wechsel). Prüfteil: zielen, 0,1 s klicken, Pfeil sichtbar?
   Status: gebaut (`abbrechen_pfeil`, Prüfteil `pfeil_kurzklick` grün).

## Urteile von der Seite (20.10. abends, 24 von 24)

OK: 5.2, 5.4–5.13, 5.16, 5.18, 5.20–5.22, E1 (Schulterkamera bleibt ESRPG 0/40/0, Arm 75).
Nicht OK, als Befunde 3–9 unten.

3. **5.1 Erstladen: kurz die Schieß-Animation vor dem Nachladen.** → gebaut: Reload_Hip aus der gesenkten Haltung, kein Aim_Begin mehr (`nachladen_hip`). Ablauf stimmt, aber zwischen Bogen-in-der-Hand und dem Reload-Clip blitzt ganz kurz die Schuss-/Release-Haltung auf. Vermutlich derselbe Sprung wie Befund 2: ZielAn-Montage und Reload mit kurzem Fenster, in dem die Zustands-Montage (Zustand 6 → Zeile Schuss?) oder der Zielversatz greift. Messen mit `erstladen_glitch` plus Montage-Name je Bild.
4. **5.3 Ohne Pfeile ziehen, dann Pfeile geben: kein Laden, Pfeil ist auf einmal da.** → gebaut: `laden_leer` (Bogen ohne Pfeile in der Hand merkt sich „laden nötig“), Prüfteile `nachladen_leer`, `erstladen_ohne` grün. `LadenNoetig` bleibt zwar gesetzt, aber `BgPfeilRuhe` (Zustand 1 mit Vorrat → Pfeil sichtbar) greift vor dem Laden. Erwartet: erst Reload-Clip, dann Pfeil. Prüfteil: ohne Pfeile ziehen, 2 s später Pfeile geben, Spur Zustand/Pfeil.
5. **5.14 Schuss-Kombo „sollte man noch optimieren“** und **5.17: beim dritten Schuss zieht er die Sehne zu lang, müsste früher loslassen.** → gebaut: Sehne löst an der Schuss-Marke (`biegen`, Prüfteil `kombo_sehne` grün). Attack_14 löst bei 0,15 s Clip-Zeit, S7even sieht die Sehne danach noch gezogen: die Sehne an der Zughand (`SchussRolle`) bleibt wohl bis zum Rollen-Ende statt bis zur Schuss-Marke. Prüfen: Sehnen-Punkt je Bild bei Rolle 18 gegen die Marke; Sehne ab der Marke loslassen (ZiehtSoll nur bis Pfeilabschuss).
6. **5.15 Rückmeldung je Schuss „noch nicht so gut“.** Kein Detail; nach Befund 5 nochmal zeigen lassen (Ton, Effekt, Ruck, Schweif einzeln abfragen).
7. **5.19 Bogen liegt beim Schlagen nicht ganz in der Hand.** → gebaut: Versatz nur B1–B3, neuer Wert −24,4/2,7/7,9 (`melee_b13`); Attack_07 und Salto hatten im Paket gar keinen Versatz. `SchlagVersatz` (-25,8/0,5/0,3) ist noch aus der Paket-Geometrie vor S7evens Griff-Umstellung; seit die Griff-Sockel neu stehen (3e4c30b0e), passt der Melee-Versatz nicht mehr. Neu messen aus Paket-Idle gegen Paket-Attack_01 im neuen Sockelraum (`griff_paket.py` Melee-Versatz).
8. **E2 Schweif immer beim Schießen.** → gebaut (`schweif_gezielt`). S7even: „der gezielte Schuss ist eigentlich nur ein voll aufgeladener, oder?“ – ja, gezielt = Stil A voll gespannt. Schweif P_Trail auch am gezielten Pfeil (`BgSchiessen` wie `BgSchussKombo`).
9. **Frage von S7even zur Einordnung:** Antwort im Chat: gezielt = rechte Taste + voll spannen (Stil A), Kombo = Linksklick aus der Hüfte (Stil C). Keine Halb-Spannung mehr.

2. **Kurzes Zucken beim allerersten Ausrüsten eines Bogens.** Beim ersten Bogen-Ziehen in der Sitzung zuckt die Figur ganz kurz, erst danach läuft der Zieh-Clip und alles Weitere nach Plan. Bei späteren Wechseln nicht.
   Gemessen (`erstladen_diag`): im Bild, in dem die Haltung auf Bogen wechselt, springt die Oberkörper-Grundhaltung unter der Zieh-Montage (Bogenhand 70 cm), Beine und Becken nicht; die Montage war erst zu 10–20 % eingeblendet. Quelle nicht gefunden (Weichen AshGASP/AshBogen mit 0,2 s, CurrentWeapon 0 bei Haltung 4 änderten nichts; nur die Archer-Montage läuft, keine zweite).
   Status: gebaut als Umgehung – Zieh-Montage blendet sofort ein (`AC_AshHolster.ZiehEin` 0), Rest 24 cm Zughand im ersten Clip-Bild. Tritt es noch auf: ZiehEin wieder 0,05 und die Grundhaltungs-Quelle suchen (Jess-Schicht).

## Zweite Runde (20.10. 22:00, nach den Commits 9d8b862ce / 4147d2de7 / e5e502bb9)

- 5.1 OK, 5.3 OK (Erstladen mit Reload_Hip, Laden bei leerem Köcher).
- **5.17 „jetzt bewegt sich die Sehne gar nicht mehr“:** die Marken liegen bei 0,34/0,16/0,15 s, das Einlaufen der Sehne (30/s) fraß die Zeit auf. Gebaut: bei der Schuss-Kombo springt die Sehne sofort an die Hand (`SehneDirekt` in ABP_AshBogenBiegen), gelöst an der Marke mit dem normalen Ausklingen. Prüfteil `kombo_sehne` grün.
- **5.6 „Pfeil neben dem Holz hat sich bei allen verzogen, kann ich das selbst nachstellen?“:** gemessen (`pfeil_mass` je Bogen, Achse neben der Bogenmitte): Hartholz 2,5 cm, Legende 5,5 cm (wie am 19.10.), **Holzbogen 7,4 cm** (soll ~2; seit S7evens Griff-Lage vom 19.10. spät, nicht von heute). Gebaut: `ash_boegen.csv` Spalte `pfeil_seite` Holz 2,0 → 7,5 (Achse jetzt 2,0 cm). Selbst nachstellen: Spalte `pfeil_seite` je Bogen (cm nach rechts in Blickrichtung; +1 = Achse ~1 cm weiter rechts vom Holz), dann `bogen_setup.py werte` + `speichern`; Kontrolle `check_bogen.py pfeil_mass <Bogen>`.
- **E2 „Schweif: hat sich nichts geändert“:** Prüfteil `schweif_mass` – es gab nie einen Schweif, auch nicht bei der Kombo: `SpawnEmitterAttached` mit `bAutoDestroy true` erzeugt das Bauteil und zerstört es im selben Bild wieder (das Schweif-System gilt sofort als „fertig“); mit `bAutoDestroy false` hängt es am Pfeil (Besitzer Pfeil, stirbt mit ihm). Dazu die Effekte als Variablen `SchweifFX` / `MuendungFX` (Ash|Bogen) statt Pfad am Knoten (`add_bogen.mjs schweif_fx`, `bogen_setup.py schweif_fx`). `schweif_mass` grün (gezielt und Kombo).
- **5.19 „Bogen liegt beim Schlagen nicht ganz in der Hand – noch immer“:** Bilder `Ash/Saved/BogenRig/Bild_Schlag_B1/B3/B4/B5.png` (Prüfteil `schlag_bild`, Seitenkamera) zeigen den Griff nicht eindeutig; braucht ein Bild oder Video von S7even mit dem Moment. Offen.
- 5.14/5.15 (Kombo-Gefühl, Rückmeldung) ohne neue Einzelheiten; mit Schweif und Sehne jetzt neu ansehen.
- **5.19, Nachtrag (S7even: Griff passt, „beim Schlagen verdreht er zu stark den Körper“):** gemessen (`check_bogen.py schlag_drehung`, Brust gegen Becken in der Waagerechten): im Spiel beim ersten Schlag bis 110° – exakt der Paket-Clip Attack_01 (Umrechnung = Quelle auf 2°), der Schlag läuft als Ganzkörper-Montage (StateSlot). Alle Clips des Pakets vermessen (Attack_01 110°, 02 113°, 05 112°, 07 127°, 09 Salto 179°; ruhig: Attack_04 31°, 17 64°, 15 80°). **S7even: tauschen → B1 = Attack_04** (`bogen_setup.py melee_calm` → `A_Ash_Bow_Melee_1_Calm` + `_Upper`, `kampf_setup.py marken` / `einstieg`), im Spiel jetzt ≤ 30°. Nebenbei: `kampf_setup.py` kannte die seit der Namensordnung umbenannten Oberkörper-Kopien (`_Upper`) nicht (`oben()`), und in `einstieg` überdeckte eine Liste `neu` die Namensfunktion – beides behoben.
- S7even nach dem Test: „1 und 3 tauschen“ → B1 = Attack_05, B3 = Attack_04 (Kette 05, 02, 04, 07, 09). Prüfungen schlag, schlag_lauf, ess_ablauf grün.
- S7even: „bei Anim 1 im Gehen dreht sich nur der Oberkörper, realistisch nicht möglich“ → Oberkörper-Fassung im Lauf für B1 = Attack_04 (31°), Stand bleibt Attack_05 (`OBEN_ERSATZ`). B2/B4/B5 im Gehen weiter stark, Kandidaten Attack_17/15.
- S7even: „jetzt buggen 4 und 5 im Laufen“ → Attack_07 und der Salto taugen nicht als Oberkörper-Fassung; im Lauf spielen B4/B5 jetzt die Ganzkörper-Zeile (hält den Lauf kurz an, wie im Paket). schlag, schlag_lauf grün.

## 21.10. 00:00–01:00: „Bögen sitzen nicht richtig in der linken Hand“ (Abbruch durch S7even)

- Erst Suche nach einer Änderung von heute: Zielhaltung, Weichen, CurrentWeapon, Koop – nichts (Messungen `ziel_pose`, `koop_ziel`, `kant`). Letzte Sockel-Änderung: 3e4c30b0e (19.10. 23:36, Zuglinien-Drehung der Bogen-Leiter-Sitzung, Roll 27–36°); S7evens eigene Lage davor nicht gespeichert.
- Ich-Sicht gespannt (`ego_bild`): Holz rechts neben der Faust (7,3 cm), Hartholz 3,2, Legende 2,3 neben der Achse (`faust_mass`).
- Gebaut: Sockel nur verschoben (`bogen_griff.py faust`), zuletzt auf die tiefe Faustmitte (0 cm Rest); Zugweg und `pfeil_seite` (2,5 / 3,0 / 7,0) nachgezogen. S7even: „beide noch nicht ganz in der Mitte, Holz zu weit vorne“ (zur ersten Fassung), die zweite Fassung nicht mehr beurteilt → „Stop, merke dir den Stand“.
- Rückweg: `git revert` des Commits „Griff-Sockel auf die Faustmitte“, oder Sockel am PC selbst legen.

## Nacht 21.10. ohne S7even
- Erledigt: Crafting-Liste neu, `check_recipe_info` grün, Low-Poly-Liste, Handtest-Seite Gruppe 6, STAND gekürzt, `pfeil_mass` hinter das Erstladen, Koop-Prüfungen `koop_ziel`/`koop_r1`/`koop_halter` grün.
- Offen: `koop_gehen` rot (Geh-Taste erreicht den Server nicht), Zucken-Quelle beim Ausrüsten.

## 21.10. abends (am PC)

- 6.1 Griff-Lage: S7even hat die Sockel selbst gelegt, OK.
- 6.5 Schweif: erst „ein bisschen, manchmal buggt er, beim gezielten Schuss nichts“; nach BeginTrails und Quer-Sockeln: „cool, endlich sieht man es“. Pfeiltempo jetzt 5500 (Weite „ein bisschen erhöhen“).
- Wunsch: Weite je Bogen im Blueprint einstellbar → liegt in `AC_AshBogen.BogenTempo` (§47); Erinnerung fürs Kapitel Schaden in STAND.
- Kapitel vorerst beendet.
