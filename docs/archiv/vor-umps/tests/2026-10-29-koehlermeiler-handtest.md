# Handtest Köhlermeiler (Kapitel 16, 29.10.)

Baubarer Köhlermeiler nach S7evens Konzeptblatt (Lehmkuppel mit Steinen, Bogenöffnung, Zuglöcher, Rauchloch). Kosten 40 Lehm, 25 Stein, 10 Holz an der Werkbank, für alle von Anfang an. Rezept im Meiler: 10 Holz → 4 Holzkohle, 120 Sekunden. Solange gebrannt wird, steigt Rauch aus dem Rauchloch, in der Öffnung brennen Feuer und Glut (S7even „wenn er brennt Rauch und Feuer“). `BP_AshCharcoalKiln` = Kind des ESRPG-Mörsers (`Tools/archiv-altes-ash/setup_charcoalkiln.py`), Modell aus `Tools/archiv-altes-ash/build_koehlermeiler.py`, Effekte schaltet `AC_AshCraftLook` auf dem Server (repliziert). Ohne Play geprüft: Rezeptlisten (`check_crafting_lists.py` PASSED), Rezept-Info (`check_recipe_info.py` PASSED).

Ort: Testkarte `L_AshTests_V2`, solo (Punkt 7 zu zweit), Hof „Herstellen“, hintere Ecke: Meiler mit Schild und Prüfpunkt `V2_herstellen_Koehler_P`, Kiste `V2_Kiste_Koehler` daneben (Meiler, 40 Lehm, 25 Stein, 40 Holz, 4 Holzkohle; `Tools/testkarte_v2/koehler.py`). Der Meiler liegt auch in der Stationen-Kiste im Bauen-Hof.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Bau-Rezept | Werkbank öffnen, 40 Lehm, 25 Stein, 10 Holz im Gepäck | „Köhlermeiler“ steht in der Liste, Symbol: Lehmkuppel mit Steinen |
| 2 | Setzen | Meiler aus der Kiste auf ebenem Boden setzen | Ganze Kuppel, Steine liegen flach im Lehm, man kann nicht hindurchlaufen |
| 3 | Holzkohle brennen | Meiler öffnen, 10 Holz im Gepäck, „Holzkohle“ herstellen | Nach 120 Sekunden liegen 4 Holzkohle im Inventar |
| 4 | Rauch und Feuer | Während des Brennens den Meiler ansehen, danach warten bis fertig | Beim Brennen Rauch oben, Feuer und Glut in der Öffnung; danach geht beides aus |
| 5 | Name beim Anvisieren | Meiler anvisieren | „Köhlermeiler“, nicht „Mörser“ |
| 6 | Holzkohle verwenden | Mit der Holzkohle die Esse bauen oder Stahl schmelzen | Holzkohle wird angenommen |
| 7 | Koop | Zu zweit: einer brennt Holzkohle, der andere schaut zu | Beide sehen Rauch und Feuer, und beide sehen es wieder ausgehen |
| 8 | Aufheben und Zerstören | Mit dem Hammer einmal „Aufheben“, einmal „Zerstören“ | Aufheben gibt den Meiler zurück, Zerstören Lehm, Stein und Holz |
