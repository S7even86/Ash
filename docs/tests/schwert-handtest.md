# Handtest Schwert Teil 1 (Gegenstände, Griff, Halter, Werte, Rezepte)

Stand 22.10.2026. Plan: [2026-10-21-schwert.md](../superpowers/plans/2026-10-21-schwert.md). Ort für alle Punkte: `L_AshTests`,
Testkiste mit der Beute-Liste `Ash_Debug_Metall` (enthält Eisen-, Holz-, Stahlschwert und Ahnenklinge). Urteile: passt / falsch / später.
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
