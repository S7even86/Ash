# Handtest Gerbgestell (Kapitel 16, 29.10.)

S7even 29.10.: Gerbgestell als eigene Station, das Leder-Rezept wandert vom Lagerfeuer dorthin. Modell Brushify: im Normalzustand der leere Rahmen `S_TanningRack_02` („C“), solange gegerbt wird der Rahmen mit Haut `S_TanningRack_01` („B“) – Bauteil `AC_AshCraftLook` (`Tools/archiv-altes-ash/setup_craftlook.py`) schaut jede halbe Sekunde in die Warteschlange der Station. Station `BP_AshTanningRack` (`Tools/archiv-altes-ash/setup_tanningrack.py`), Liste `TanningRack`, Gegenstand `Ash_Build_TanningRack`, Bau-Rezept an der Werkbank (12 Holz, 6 Fasern, für alle von Anfang an). Leder (S7even 29.10.: „kein Holz, nur Zeit“) aus 1 Fell, 60 Sekunden. Ohne Play geprüft: Tabellen und Listen (`check_crafting_lists.py` PASSED).

Ort: Testkarte `L_AshTests_V2`, solo (Punkt 6 zu zweit), Schneiderhof (Raum 1 Kleidung): Gerbgestell in der Hofmitte rechts mit Schild und Prüfpunkt `V2_kleidung_Gerbgestell_P`, daneben die Kiste `V2_Kiste_Gerbgestell` (Gestell, 6 Felle, 6 Eichenholz, 2 Leder; `Tools/testkarte_v2/gerbgestell.py`). Das Gestell liegt auch in der Stationen-Kiste im Bauen-Hof.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Bau-Rezept | Werkbank öffnen, 12 Holz und 6 Fasern im Gepäck | „Gerbgestell“ steht in der Liste, Symbol: Rahmen mit Haut |
| 2 | Setzen | Gerbgestell aus der Kiste setzen | Leerer Holzrahmen, steht gerade auf dem Boden |
| 3 | Leder gerben | Gestell öffnen, Felle hineinlegen, Leder herstellen | Nur Fell nötig, kein Holz; dauert eine Minute je Leder, solange hängt die rote Haut im Rahmen |
| 4 | Zurück zu leer | Warten, bis alles fertig ist | Der Rahmen ist wieder leer |
| 5 | Lagerfeuer ohne Leder | Ein Lagerfeuer öffnen (mit und ohne Topf) | Kein Leder-Rezept mehr am Feuer |
| 6 | Koop | Zu zweit: einer gerbt, der andere schaut zu | Beide sehen die Haut im Rahmen, solange gegerbt wird |
| 8 | Name beim Anvisieren | Gerbgestell, Schneiderbank, Kochtopf, Amboss auf der Testkarte anvisieren | Jeweils der richtige Name, nirgends „Mörser“ |
| 7 | Aufheben und Zerstören | Mit dem Hammer einmal „Aufheben“, einmal „Zerstören“ | Aufheben gibt das Gestell zurück, Zerstören Holz und Fasern |
