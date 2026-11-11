# Handtest Steinmetzbank (Kapitel 16, 29.10.)

Baubare Steinmetzbank (S7even 29.10.: „in guter Quali“, Stein = Granit): schwere Bank aus dunklen Balken, darauf ein roher Granitblock, Meißel und Fäustel, daneben fertige Quader, davor Splitter. Kosten 30 Stein, 20 Holz, 2 Kupferbarren an der Werkbank, freigeschaltet wie der Steinbau (Kupfer-Stufe, Holz-Beruf 2). Seit 29.10. entstehen alle Steinbau-Teile (Fundament, Wand, Treppe, Dach usw.) an der Steinmetzbank statt an der Werkbank; ihre Kosten bleiben Stein, Holz und Stroh wie bisher (S7even: „lass sie auf Stein“). `BP_AshMasonBench` = Kind des ESRPG-Mörsers (`Tools/archiv-altes-ash/setup_masonbench.py`), Modell aus `Tools/archiv-altes-ash/build_steinmetzbank.py` und `Tools/blender/make_steinbloecke.py`. Ohne Play geprüft: Rezeptlisten (`check_crafting_lists.py`), Rezept-Info (`check_recipe_info.py`).

Ort: Testkarte `L_AshTests_V2`, solo, Hof „Herstellen“, hinten links neben dem Köhlermeiler: Bank mit Schild und Prüfpunkt `V2_herstellen_Steinmetz_P`, Kiste `V2_Kiste_Steinmetz` daneben (Bank, 40 Stein, 20 Holz, 5 Stroh, 2 Kupferbarren; `Tools/testkarte_v2/steinmetz.py`). Die Bank liegt auch in der Stationen-Kiste im Bauen-Hof.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Bau-Rezept | Mit Holz-Beruf 2 die Werkbank öffnen, 30 Stein, 20 Holz, 2 Kupferbarren im Gepäck | „Steinmetzbank“ steht in der Liste, Symbol: Bank mit Granitblock |
| 2 | Setzen | Bank aus der Kiste auf ebenem Boden setzen, rundherum ansehen | Bank steht gerade auf dem Boden, nichts schwebt oder steckt im Boden, man kann nicht hindurchlaufen |
| 3 | Aussehen | Nah herangehen, Bank von vorn und von der Seite ansehen | Dunkles Balkenholz, Granitblock mit Hiebspuren, Meißel und Fäustel liegen auf der Platte, helle Splitter davor |
| 4 | Steinbau an der Bank | Bank öffnen, mit Holz-Beruf 2 eine Steinwand herstellen (4 Stein, 2 Holz, 1 Stroh) | Steinteile stehen in der Liste der Steinmetzbank; die Wand landet im Inventar |
| 5 | Nicht mehr an der Werkbank | Werkbank öffnen und nach Steinteilen suchen | An der Werkbank gibt es keine Steinteile mehr, Holzteile schon |
| 6 | Steinwand setzen | Die hergestellte Steinwand setzen | Steht wie bisher, nichts am Steinbau hat sich verändert |
| 7 | Name, Aufheben, Zerstören | Bank anvisieren; mit dem Hammer einmal „Aufheben“, einmal „Zerstören“ | „Steinmetzbank“, nicht „Mörser“; Aufheben gibt die Bank zurück, Zerstören Stein, Holz und Kupfer |
