# Handtest: U5 Figur – MH_Ash_M ist die Spielfigur, Ich-Sicht, Creator, Leinenhemd (10.11.2026)

Gebaut im Chat „U5-Figur“ (09.11. 21:12–23:29) auf UMPS in `H:\ASH`, Testkarte `L_AshTests`. Skript-Prüfungen grün: `u5_u3_check_figur.py`
(Schritte 01, 03, 03b, 04), `u5_u3_check_haar.py` (Schritt 6), `u5_u4_check.py`/`u5_u4_06_werkzeuge.py` (Ich-Sicht), `u5_u6_05c_check.py` (Creator in der Lobby), `u5_u5_check.py` (Leinenhemd). Nacht 10.11.: u4 Ich-Sicht, u6 Creator-Band und u5 Mechanik gebaut (Punkte 12–20). Schritt 7 (Koop) und 8 (Spiegel-Ecke) sind gelaufen (10.11. nachts): Koop 7a grün, Gast-Bild zeigt den Wirt ohne Haar (offen, STAND Frage 10); Spiegel-Ecke mit drei Kameras liefert die Nahbilder. Was hier steht, hat außer dem Überwacher noch kein Mensch gesehen.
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
| 12 | Ich-Sicht | V drücken, erst halb (−45°), dann ganz (−80°) nach unten sehen | Kamera sitzt im Auge (u4), beim Hinunterschauen bleibt sie höchstens 30 cm vor der Körpermitte (u4.8): bei −80° sind Bruche und Füße zu sehen, kein Kopf ragt ins Bild, Schatten von Kopf und Haar liegt am Boden; V zurück: Schulter-Sicht sauber mit Kopf |
| 13 | Hof „Character“, Prüfpunkt „Press V – first person“ | V drücken, geradeaus und nach unten sehen, Blickfeld beurteilen | Horizont in Augenhöhe, Blickfeld 85 (UMPS-Vorgabe; Ash wollte 90 – STAND Frage 12), nichts verzerrt |
| 14 | Ich-Sicht, Hotbar Platz 10 und 11 | Stone Hatchet, dann Sword in die Hand nehmen | Werkzeug rechts unten im Bild, Griff in der Hand, nichts schwebt; beim Schlagen bleibt die Kamera ruhig |
| 15 | Lobby „Camp before setting out“ | Eintrag Appearance wählen | Kasten rechts im Ash-Stil: Titel Appearance, Steam-Name, Reiter Body · Hair · Marks, Zeilen Head/Skin/Eyes/Age/Grime; die Kamera fährt auf die eigene Figur (ganz, links des Kastens) |
| 16 | Lobby, Appearance | Bei Head ‹ › drücken, dann Reiter Hair, Beard ‹ › | Kopf und Bart wechseln sofort an der eigenen Lobby-Figur (Head 1–4, Bärte); Werte stehen gold in der Mitte |
| 17 | Lobby, Appearance | Face drücken, dann Full; Random | Face zoomt auf den Kopf (Bart, Brauen sichtbar), Full zeigt die ganze Figur; Random würfelt alle Zeilen |
| 18 | Lobby, Appearance | Back nach einer Änderung, dann Keep editing; noch einmal Back, dann Discard | Rückfrage „Discard changes?“ erscheint, Keep editing ist vorgewählt und bleibt im Band; Discard setzt die Figur auf den Stand beim Öffnen zurück und fährt die Kamera ins Lager; ohne Änderung schließt Back sofort. Done schließt nur (Senden/Speichern kommt mit dem Feld AshFigurCode, STAND Frage 13). Das Lager-Band ist während des Creators ausgeblendet und danach wieder da |
| 19 | Hof „Character“, Schild „Choose your look in the lobby“ | Vorher in der Lobby unter Appearance Head 2 und einen Bart wählen, Done; dann die Testkarte starten und zum Prüfpunkt vor dem Spiegel gehen | Blaues Schild, Prüfpunkt vor dem Spiegel; die Spielfigur trägt das in der Lobby gewählte Aussehen (Kopf, Haar, Bart, Brauen) – es steht im Spielstand (u6.3/u6.4); Mitspieler sehen es noch nicht (Punkt 22) | ☐ |
| 20 | Hof 4 „Clothes“, Kiste (U3a-Kiste mit den Ash-Kleidungsstücken) | Linen Shirt anlegen (Chest), dann Linen Pants (Legs) | Leinenhemd mit Gürtel sitzt am Körper, keine Haut sticht durch; mit Hose verschwindet die Bruche; ablegen: nackter Oberkörper, Bruche wieder da (Bilder `u5_hemd_vorn`, `u5_hose_vorn`, `u5_bruche_vorn`) |
| 22 | Lobby, Koop | Gast wählt Head 2 und drückt Done; Wirt sieht den Gast-Pod | **später:** Übertragung der Wahl braucht ein Server-Ereignis (Run on Server) in `AC_AshFigur`, das kein Werkzeug anlegen kann – von Hand (STAND Frage 13/15) |
| 21 | Koop (Listen Server, 2 Fenster) | Gast legt das Linen Shirt an, danach der Wirt | Beide sehen das Hemd am jeweils anderen mit Haut-Maske (kein Durchstechen); nach Ablegen wieder nackter Oberkörper bei beiden (Skript konnte das nicht prüfen: Server-Ereignis aus Python läuft lokal) |
