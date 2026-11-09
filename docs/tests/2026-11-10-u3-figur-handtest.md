# Handtest: U5 u3 – MH_Ash_M ist die Spielfigur (10.11.2026)

Gebaut im Chat „U5-Figur“ (09.11. 21:12–23:29) auf UMPS in `H:\ASH`, Testkarte `L_AshTests`. Skript-Prüfungen grün: `u5_u3_check_figur.py`
(Schritte 01, 03, 03b, 04), `u5_u3_check_haar.py` (Schritt 6). Schritt 7 (Koop) und 8 (Spiegel-Ecke) sind gelaufen (10.11. nachts): Koop 7a grün, Gast-Bild zeigt den Wirt ohne Haar (offen, STAND Frage 10); Spiegel-Ecke mit drei Kameras liefert die Nahbilder. Was hier steht, hat außer dem Überwacher noch kein Mensch gesehen.
Urteile: passt / falsch / später. Interaktive Seite: https://claude.ai/artifact/86rytUD8fBTUBrAfeDVZxr (veröffentlicht 10.11. 00:55, Urteile in der Sammlung `handtest`; Quelle `docs/tests/seiten/2026-11-10-u3-figur-handtest.html`).

Spielnamen englisch (Gegenstände, Menüpunkte), Text Deutsch. Werkzeuge liegen im Inventar auf den Plätzen 10 und 11 (Hotbar), die Spiegel-Ecke steht im
Hof „Character“ der Testkarte (Schritt 8).

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | Testkarte, Start | Play starten, V drückt in die Schulter-Sicht | Die Figur ist der Ash-Mann (Head 1, Buzz Cut, Stubble, Flat Thick Brows), keine Manny-Puppe, kein Oskar; Füße stehen auf dem Boden (Ballen nicht im Gras, nicht schwebend) |
| 2 | Spiegel-Ecke „Character“ | Vor den Spiegel stellen, Gesicht von vorn ansehen | Bürstenschnitt, Stoppelbart, Brauen und Wimpern sitzen auf dem Kopf, keine Strähnen über der Wange, kein Absatz am Hals |
| 3 | Spiegel-Ecke | Figur um 90° drehen (seitlich), dann Rücken zum Spiegel | Haar liegt an, Ohr frei, Hinterkopf mit Bürstenschnitt (kein kahler Kopf) |
| 4 | Testkarte | Bruche (die weiße Unterhose) am Körper ansehen, auch beim Gehen | Weiß, ohne hautfarbene Flecken; kein Körper sticht durch den Stoff |
| 5 | Inventar → Hotbar Platz 10 | Stone Hatchet in die Hand nehmen | Griff in der rechten Hand, Finger schließen um den Stiel, Axtkopf zeigt nach vorn-unten, nichts schwebt neben der Hand |
| 6 | Inventar → Hotbar Platz 11 | Sword in die Hand nehmen | Griff in der rechten Hand, Klinge hängt in der Ruhehaltung neben dem Bein, nicht durch den Körper |
| 7 | Testkarte | 3–4 Schritte vom Spiegel weg, dann zurück | Haar, Bart und Brauen bleiben bei 3,3 m sichtbar und gleich dicht (keine springende Stufe, kein kahler Kopf) |
| 8 | Spielstand | `Saved/SaveGames/SAVE_Customization.sav` beiseite legen, Play starten | Figur ist trotzdem der Ash-Mann (Head 1 mit Buzz Cut), nicht die UMPS-Male-Puppe; danach Datei zurück |
| 9 | Koop (Listen Server, 2 Fenster) | Gast tritt bei, beide stehen voreinander | Gast sieht den Wirt mit Kopf, Haar, Bart, Brauen; Wirt sieht den Gast genauso (Schritt 7, Bilder folgen) |
| 10 | Koop | Beide drücken V (Ich-Sicht) und zurück | Jeder sieht den anderen weiter mit Kopf und Haar; keiner sieht sich selbst ohne Kopf in der Schulter-Sicht (Schritt 7) |
| 11 | Spiegel-Ecke | Schild lesen, Prüfpunkt vor dem Spiegel | Blaues Schild „Character“, Spiegel zeigt die ganze Figur, Prüfpunkt steht so, dass das Gesicht ein Drittel der Spiegelhöhe füllt (Schritt 8) |
| 12 | Ich-Sicht | V drücken, nach unten sehen | Hinweis: Arme und Körper in der Ich-Sicht kommen erst mit u4 (True First Person); hier nur prüfen, dass nichts ins Gesicht ragt und der Wechsel zurück sauber ist |
