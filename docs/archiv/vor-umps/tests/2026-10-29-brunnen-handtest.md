# Handtest Brunnen (Kapitel 16, 29.10.)

Baubarer Brunnen, S7even 29.10. Modell „F“: MGE-Brunnen aus vier Teilen (Steinsockel, Gestell, Detailteile, Schindeldach), Kosten 30 Stein, 12 Holz, 6 Fasern an der Werkbank, für alle von Anfang an. `BP_AshWell` = Kind des ESRPG-Wasserspeichers (`Tools/archiv-altes-ash/setup_well.py`), Rezeptliste `Well` (steht in `AC_AshWater.FillStations` → Knopf „Behälter füllen“ wirkt), Fach-Fenster mit Titel BRUNNEN. Ohne Play geprüft: Tabellen und Listen (`check_crafting_lists.py` PASSED).

Ort: Testkarte `L_AshTests_V2`, solo (Punkt 6 zu zweit), Wasser-Hof am trockenen Ostrand neben dem Steg: Brunnen mit Schild und Prüfpunkt `V2_wasser_Brunnen_P`, Kiste `V2_Kiste_Brunnen` auf dem Steg (Brunnen, Baustoffe, leerer Trinkschlauch, Tonkrug, 2 leere Krüge; `Tools/testkarte_v2/brunnen.py`). Der Brunnen liegt auch in der Stationen-Kiste im Bauen-Hof.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Bau-Rezept | Werkbank öffnen, 30 Stein, 12 Holz, 6 Fasern im Gepäck | „Brunnen“ steht in der Liste, Symbol: Brunnen mit Dach |
| 2 | Setzen | Brunnen aus der Kiste auf ebenem Boden setzen | Ganzer Brunnen mit Sockel, Gestell und Dach, steht gerade |
| 3 | Behälter füllen | Leeren Trinkschlauch, Tonkrug und Krüge im Gepäck, Brunnen öffnen, „Behälter füllen“ | Fenster mit Titel BRUNNEN; alle Behälter voll, leere Krüge werden Glasflaschen |
| 4 | Unbegrenzt | Behälter austrinken und erneut füllen, mehrmals | Der Brunnen wird nie leer |
| 5 | Name beim Anvisieren | Brunnen anvisieren | „Brunnen“, nicht „Wasserspeicher“ |
| 6 | Koop | Zu zweit: beide füllen am selben Brunnen | Beide bekommen Wasser |
| 7 | Aufheben und Zerstören | Mit dem Hammer einmal „Aufheben“, einmal „Zerstören“ | Aufheben gibt den Brunnen zurück, Zerstören Stein, Holz und Fasern |
