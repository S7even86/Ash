# Handtest Vorrat (Kapitel 16, 29.10.)

Baubarer Vorrat statt des ESRPG-Kühlschranks (S7even 29.10. „Passt so“): Regal aus dunklen Megascans-Balken mit Getreidesäcken, Jutekrug, Tonkrügen, Korb, Käse, Holzschalen, Zwiebel- und Knoblauchzöpfen, daneben ein Fass. Behälter mit 20 Plätzen; was darin liegt, verdirbt viermal langsamer (Abklingfaktor 0,25 wie beim Kühlschrank). Kosten 30 Holz, 10 Fasern, 5 Stroh an der Werkbank, für alle von Anfang an. `BP_AshLarder` = Kind von `BP_Building_Fridge` (`Tools/archiv-altes-ash/setup_larder.py`), Modell aus `Tools/archiv-altes-ash/build_vorrat.py`. Ohne Play geprüft: Rezeptlisten (`check_crafting_lists.py`), Rezept-Info (`check_recipe_info.py`).

Ort: Testkarte `L_AshTests_V2`, solo (Punkt 6 zu zweit), Hof „Essen, Tiere, Feld“, vorn links neben dem Bienenkorb: Regal mit Schild und Prüfpunkt `V2_essen_Vorrat_P`, Kiste `V2_Kiste_Vorrat` daneben (Vorrat, 30 Holz, 10 Fasern, 5 Stroh, 20 Beeren, 10 Steinpilze; `Tools/testkarte_v2/vorrat.py`). Der Vorrat liegt auch in der Stationen-Kiste im Bauen-Hof.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Bau-Rezept | Werkbank öffnen, 30 Holz, 10 Fasern, 5 Stroh im Gepäck | „Vorrat“ steht in der Liste, Symbol: Regal mit Zöpfen |
| 2 | Setzen und Aussehen | Vorrat aus der Kiste auf ebenem Boden setzen, nah von vorn und von der Seite ansehen | Regal steht gerade, nichts schwebt; Säcke, Krüge, Korb, Käse und Zöpfe sitzen auf den Böden bzw. hängen am Querholz; keine Kühlschrank-Teile |
| 3 | Öffnen | Vorrat öffnen | Behälter mit 20 Plätzen, Name „Vorrat“ |
| 4 | Langsamer verderben | 10 Beeren in den Vorrat legen, 10 Beeren im Inventar behalten, 10 Minuten warten | Die Beeren im Inventar sind verdorben, die im Vorrat noch frisch (halten etwa 40 Minuten) |
| 5 | Name, Aufheben, Zerstören | Vorrat anvisieren; mit dem Hammer einmal „Aufheben“, einmal „Zerstören“ | „Vorrat“, nicht „Kühlschrank“; Aufheben gibt den Vorrat zurück, Zerstören Holz, Fasern und Stroh |
| 6 | Koop | Zu zweit: einer legt Beeren hinein, der andere öffnet den Vorrat | Beide sehen denselben Inhalt |
