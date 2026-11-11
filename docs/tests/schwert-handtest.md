# Handtest Schwert Teil 1 (Gegenstände, Griff, Halter, Werte, Rezepte)

Prüfseite mit Urteils-Knöpfen (Teil 1, Teil 2, Kampfbewegung, Entscheidungen E1–E3): https://claude.ai/artifact/HCv94BDoBGeHcji1RLAL21 (23.10.)

Seit 23.10. abends (Teil 3): Schläge, Stehen und Kampfbewegung aus BCD CoolSword V3, schwere Kombo mit Aufladen – Punkte 12, 13, 21, 22, 24, 25 gelten dafür.

Stand 22.10.2026. Plan: [2026-10-21-schwert.md](../superpowers/plans/2026-10-21-schwert.md). Ort für alle Punkte: `L_AshTests_V2`,
Testkiste mit der Beute-Liste `Ash_Debug_Metall` in Hof 5 Herstellen (enthält Eisen-, Holz-, Stahlschwert und Ahnenklinge). Seit 24.10. liegen alle vier auch auf dem Schwert-Tisch in Hof 2 Waffen (`Tools/archiv-altes-ash/place_schwert_tisch.py`). Urteile: passt / falsch / später.
Die Angriffs-Animationen sind noch die alten ESRPG-Einhand-Clips – sie kommen in Teil 2 neu. Hier geht es nur um Gegenstand, Lage und Werte.

| Nr. | So geht's | Erwartet | Urteil |
|---|---|---|---|
| 1 | Testkiste öffnen, alle vier Schwerter nehmen. | Holzschwert, Schwert (Eisen), Stahlschwert, Ahnenklinge mit eigenem Symbol im Inventar. | |
| 2 | Jedes Schwert einmal in die Hand nehmen (Schnellleiste). | Liegt in der Hand, Griff in der Faust, Klinge zeigt nach vorn; keins schwebt neben der Hand. | |
| 3 | Mit jedem Schwert ein paar Schläge auf die Übungspuppe. | Schaden steigt: Holz < Eisen < Stahl < Ahnenklinge (9 / 18 / 23 / 31). | |
| 4 | Ein Schwert ziehen, wegstecken; dann ein zweites ziehen und wegstecken. | Das zuletzt weggesteckte hängt links an der Hüfte, das vorige rechts. | |
| 5 | Die Schwerter an der Hüfte von nahem ansehen (Ich-Sicht aus). | Sie hängen quer, nicht durch Bein oder Bauch; alle drei neuen wie das Eisen-Schwert. | |
| 6 | Ahnenklinge im Licht drehen (Tag, Fackel). | Dunkle Klinge, Bronze-Griff, roter Stein, kein Leuchten. | |
| 7 | Werkbank: Holzschwert herstellen (3 Hartholz + 2 Pflanzenfaser). | Rezept steht frei in der Werkbank-Liste, Holzschwert entsteht. | |
| 8 | Amboss Stufe 3 (mit Löschtrog und Blasebalg), Schmieden Stufe 3: Stahlschwert herstellen (5 Stahlbarren + 1 Eichenstiel + 1 Leder). Vorher Konsole `ke * AshTestBeruf Schmieden 3`. | Rezept erscheint, Stahlschwert entsteht; gut ab Schmieden 4. | |
| 9 | Einen Banditen mit Schwert ansehen (Lager oder `Kampf_Bandit_A`). | Er hält sein Schwert wie bisher (Sockel `AshGrip_Sword_Iron` am Jess-Modell). | |

Feinausrichtung von Hand- und Hüft-Sockeln (`AshGrip_Sword_*`, `AshHalter_L_/R_*Sword`) erst nach den neuen Animationen (Skill Schritt 11a),
Anleitung §35.

## Teil 2: Kampf (9CG-Animationen, 23.10.2026)

Plan: [2026-10-23-schwert-teil2.md](../superpowers/plans/2026-10-23-schwert-teil2.md), Einstellungen: Anleitung §50. Ort: `L_AshTests_V2`,
Hof 3 Kampf mit Übungspuppe `Kampf_Puppe_A` und Banditen `Kampf_Bandit_A`. Ein Schwert aus der Testkiste in die Hand nehmen.

| Nr. | So geht's | Erwartet | Urteil |
|---|---|---|---|
| 10 | Schwert ziehen (Schnellleiste) und wieder wegstecken, im Stand. | Rechte Hand greift quer an die linke Hüfte (Griff vorn am Bauch), Schwert kommt aus der Scheide; beim Wegstecken zurück (9CG, seit 23.10. mittags). | |
| 11 | Im Gehen und Laufen ziehen/wegstecken. | Wie bisher (Oberkörper), Beine laufen weiter. | |
| 12 | Linksklick einmal, dann mehrmals schnell. | Ein Hieb; mehrere Klicks = Kombo aus 4 Hieben (BCD CoolSword V3, seit 23.10. abends), bleibt am Boden, je Hieb unter 80 cm nach vorn. Wuchtig, nicht tänzelnd? | |
| 13 | Rechtsklick kurz antippen, dreimal hintereinander. | Schwere Kombo aus drei Überkopf-Hieben (WH → WH2 → WH3), Puppe nimmt etwa doppelten Schaden; Rechtsklick blockt nicht. | |
| 14 | Laufen (Sprint) + Linksklick. | Lauf-Angriff, trägt höchstens etwa 3 m nach vorn. | |
| 15 | Strg halten, Banditen zuschlagen lassen. | Schwert-Deckung (9CG-Block: Griff vor der Brust, Klinge hängt schräg nach unten – so im Paket) auf dem Oberkörper; Treffer werden abgefangen, Ausdauer sinkt; bei leerer Ausdauer Block-Bruch. | |
| 16 | Strg kurz vor dem Treffer drücken (Parade), dann Linksklick. | Angreifer taumelt, danach Konter-Hieb (Faktor 1,5) – auch wenn Strg noch gehalten wird. | |
| 17 | Geduckt hinter ahnungslosen Banditen + Linksklick; wehrlosen Banditen von vorn. | Schleich-Angriff bzw. Hinrichtung wie bisher (bisherige Clips, gepaart mit der Gegner-Animation). | |
| 18 | Wie weit tragen die Hiebe? Mehrere Kombos hintereinander. | Höchstens etwa 1 m je Hieb, Figur rutscht nicht aus der Kapsel. | |
| 19 | Mit Faust und Bogen kurz gegenprüfen (Faust-Kombo, Faust-Block, Bogen-Nahkampf F). | Alles wie vorher. | |
| 20 | (23.10. früh von Claude erledigt: schwert_rechts_bew, schwert_kampf_bew, faust_block_bew, faust_kombo_bew PASSED; mittags nach der Überarbeitung erneut schwert_rechts_bew, schwert_kampf_bew, faust_haltung_bew, schwert_lauf_bew PASSED) Play-Prüfungen (Bildschirm an): `Tools/run_check.sh "Tools/archiv-altes-ash/check_gasp_bewegung.py schwert_rechts_bew" ASH-GASPBEW` und `schwert_kampf_bew`, dazu `faust_kombo_bew`, `faust_block_bew`. | PASSED. | |
| 21 | Schwert gezogen: stehen, gehen (Gehen-Taste), joggen, sprinten – je vorwärts. | Ganzer Körper in 9CG-Kampfhaltung (leicht geduckt, Schwert in der rechten Hand), Füße rutschen nicht, Übergänge weich (0,2 s). Kein Wechsel in die alte Einhand-Haltung. | |
| 22 | Schwert gezogen, Strg halten und seitwärts/rückwärts/schräg laufen (A, D, S). | Echte Seitschritte und Rückwärts-Schritte aus 9CG, Hüfte verdreht nicht; Block-Deckung oben bleibt. Tempo im Block (läuft wie ohne Block) passend oder zu schnell? | |
| 23 | Schwert gezogen ducken, springen, schwimmen; Schwert wegstecken und laufen. | Geduckt das bisherige Schleichen, Sprung/Wasser wie bisher; weggesteckt wieder die normale Bewegung. Fehlt beim Anlaufen/Anhalten ein Schritt (9CG Start/Stopp noch nicht eingebaut)? | |
| 24 | (entfällt seit 24.10.: Aufladen auf S7evens Wunsch wieder aus) Rechtsklick gedrückt halten, nach etwa 1 s loslassen; dann bis zum Ende (1,5 s) halten. | Figur holt beidhändig über den Kopf aus und hält dort an; beim Loslassen (oder nach 1,5 s) schlägt sie zu. Je länger gehalten, desto mehr Schaden (bis doppelt). Kein Zucken beim Anhalten und Weiterlaufen. | |
| 25 | Schwert in der Hand bei allen Hieben ansehen. | Griff in der Faust, Klinge zeigt in Schlagrichtung (Griff jetzt nach dem BCD-Schwert ausgerichtet); beim Block und beim Ziehen (9CG) liegt die Klinge noch passend? | |
