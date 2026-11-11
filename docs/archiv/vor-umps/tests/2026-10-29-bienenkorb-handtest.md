# Handtest Bienenkorb (Kapitel 16, 29.10.)

Baubarer Bienenkorb (S7even 29.10.: Strohkorb statt Farm-Kasten, „diesmal in guter Quali“): 16 Strohwülste mit Weidenbändern und Flugloch auf einem alten Baumstumpf. Kosten 15 Stroh, 6 Fasern, 10 Holz an der Werkbank, für alle von Anfang an. Rezepte im Korb: 3 Schafgarbe → 2 Honig, 3 Schafgarbe → 1 Bienenwachs, je 5 Minuten. Honig ist Essen (macht satt, gibt beim Verdauen etwas Leben, verdirbt nicht), Bienenwachs ist Werkstoff (noch ohne Verwendung). Solange die Bienen arbeiten, schwärmen sie am Flugloch. `BP_AshBeeSkep` = Kind des ESRPG-Mörsers (`Tools/archiv-altes-ash/setup_beeskep.py`), Modell aus `Tools/archiv-altes-ash/build_bienenkorb.py`, Schwarm schaltet `AC_AshCraftLook` auf dem Server (repliziert). Ohne Play geprüft: Rezeptlisten (`check_crafting_lists.py`), Rezept-Info (`check_recipe_info.py`).

Ort: Testkarte `L_AshTests_V2`, solo (Punkt 7 zu zweit), Hof „Essen, Tiere, Feld“, vordere rechte Ecke: Korb mit Schild und Prüfpunkt `V2_essen_Bienen_P`, Kiste `V2_Kiste_Bienen` daneben (Korb, 15 Stroh, 6 Fasern, 10 Holz, 12 Schafgarbe, 2 Honig, 1 Wachs; `Tools/testkarte_v2/bienen.py`). Der Korb liegt auch in der Stationen-Kiste im Bauen-Hof.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Bau-Rezept | Werkbank öffnen, 15 Stroh, 6 Fasern, 10 Holz im Gepäck | „Bienenkorb“ steht in der Liste, Symbol: Strohkorb auf Stumpf |
| 2 | Setzen | Korb aus der Kiste auf ebenem Boden setzen | Strohkorb steht mittig auf dem Baumstumpf, man kann nicht hindurchlaufen |
| 3 | Honig | Korb öffnen, 3 Schafgarbe im Gepäck, „Honig“ herstellen | Nach 5 Minuten 2 Honig im Inventar, Symbol: Honigtopf |
| 4 | Bienenwachs | Korb öffnen, 3 Schafgarbe, „Bienenwachs“ herstellen | Nach 5 Minuten 1 Bienenwachs im Inventar, Symbol: Wabe |
| 5 | Bienenschwarm | Während die Bienen arbeiten den Korb ansehen, danach warten bis fertig | Am Flugloch schwärmen Bienen, danach ist Ruhe |
| 6 | Honig essen | Honig essen, Hunger und Leben ansehen, Honig länger liegen lassen | Hunger sinkt, Leben steigt beim Verdauen, Honig verdirbt nicht |
| 7 | Koop | Zu zweit: einer lässt Honig machen, der andere schaut zu | Beide sehen den Schwarm kommen und gehen |
| 8 | Name, Aufheben, Zerstören | Korb anvisieren; mit dem Hammer einmal „Aufheben“, einmal „Zerstören“ | „Bienenkorb“, nicht „Mörser“; Aufheben gibt den Korb zurück, Zerstören Stroh, Fasern und Holz |
