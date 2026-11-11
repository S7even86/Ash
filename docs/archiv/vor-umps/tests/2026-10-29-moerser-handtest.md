# Handtest Mörser (Kapitel 16, 29.10.)

Der Mörser hat ein eigenes Modell (S7even 29.10. „Passt so“, ohne Beiwerk am Boden): Granitschale mit Holzstößel auf einem Hackklotz aus einem aufgestellten Brushify-Stamm (`Tools/blender/make_moerser.py`, `Tools/archiv-altes-ash/build_moerser.py`). `BP_AshMortar` = Kind des ESRPG-Mörsers (`Tools/archiv-altes-ash/setup_moerser.py`), Rezeptliste „Mortar“ unverändert geerbt, ESRPG-Stößel-Animation aus, Stößel als eigenes Bauteil (bewegt sich noch nicht). `Building_Mortar` baut jetzt `BP_AshMortar`, neues Symbol. Rezepte, Kosten und Freischaltung unverändert (von Anfang an, aus der Hand).

Ort: Testkarte `L_AshTests_V2`, Hof „Herstellen“, `Ash_Test_Moerser` (auf `BP_AshMortar` getauscht); Moos und Leinen aus den Kisten im Hof.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Aussehen | Zum Mörser gehen, rundherum ansehen | Granitschale auf Holzklotz, Stößel steckt schräg in der Mulde, nichts schwebt; nichts liegt am Boden daneben |
| 2 | Bauen und Setzen | Ohne Station aus der Hand einen Mörser herstellen und setzen | Symbol zeigt den Steinmörser; Vorschau und gesetzter Mörser zeigen das neue Modell; man kann nicht hindurchlaufen |
| 3 | Herstellen | Mörser öffnen, 3 Moos + 1 Leinen → Verband | Rezepte wie bisher, der Verband landet im Inventar; das Modell bleibt beim Arbeiten sichtbar |
| 4 | Name, Aufheben, Zerstören | Mörser anvisieren; mit dem Hammer einmal „Aufheben“, einmal „Zerstören“ | „Mörser“; Aufheben gibt den Mörser zurück, Zerstören die Baukosten |
| 5 | Koop | Zu zweit: einer stellt her, der andere schaut zu | Beide sehen denselben Mörser, das Herstellen klappt auch beim Gast |
