# Handtest Wasserspeicher (Kapitel 16, 29.10.)

Der Wasserspeicher hat ein eigenes Modell (S7even 29.10. „Passt so“): ein Regenfänger aus einer Lederhaut (Brushify-Zeltleder) auf vier Balkenpfosten, die zur Mitte durchhängt und in ein offenes Fass leitet (Ultimate Farming `SM_GreenHouse_Barrel`, S7evens Wahl), darin Wasser (Brushify `MI_WoodenBucket_Water`, kein ESRPG-Wasser). Bau: `Tools/blender/make_wasserspeicher.py`, `Tools/archiv-altes-ash/build_wasserspeicher.py`. `BP_AshWaterStorage` = Kind des ESRPG-Wasserspeichers (`Tools/archiv-altes-ash/setup_wasserspeicher.py`): Fach, Rezeptliste und der Knopf „Behälter füllen“ bleiben geerbt. `Building_WaterStorage` baut jetzt `BP_AshWaterStorage`, neues Symbol. Kosten und Freischaltung unverändert (Holz 3).

Ort: Testkarte `L_AshTests_V2`, Wasser-Hof, Uferstreifen neben dem Brunnen: `V2_Wasserspeicher` mit Schild und Prüfpunkt `V2_wasser_Wasserspeicher_P`, Kiste `V2_Kiste_Wasserspeicher` (Wasserspeicher, Holz, Leder, Trinkschlauch, Tonkrug; `Tools/testkarte_v2/wasserspeicher.py`).

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Aussehen | Zum Wasserspeicher gehen, rundherum ansehen | Lederhaut hängt zur Mitte durch über dem offenen Fass, im Fass dunkles Wasser; nichts schwebt; keine blaue ESRPG-Plane |
| 2 | Bauen und Setzen | Mit Holz 3 an der Werkbank einen Wasserspeicher herstellen und setzen | Symbol zeigt den Regenfänger; Vorschau und gesetzter Speicher zeigen das neue Modell; man kann nicht durch Pfosten und Fass laufen |
| 3 | Behälter füllen | Speicher öffnen, Trinkschlauch und Tonkrug hineinlegen, „Behälter füllen“ | Wie beim alten Wasserspeicher: Behälter werden gefüllt, sofern Wasser im Speicher ist |
| 4 | Name, Aufheben, Zerstören | Speicher anvisieren; mit dem Hammer einmal „Aufheben“, einmal „Zerstören“ | „Wasserspeicher“; Aufheben gibt ihn zurück, Zerstören die Baukosten |
| 5 | Koop | Zu zweit: einer füllt, der andere öffnet den Speicher | Beide sehen denselben Inhalt |
