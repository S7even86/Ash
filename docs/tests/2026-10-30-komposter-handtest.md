# Handtest Komposter (Kapitel 16, 30.10.)

Der Komposter hat ein eigenes Modell (S7even 30.10. „Passt, bau das alles so“): Lattenkasten aus dunklen Balken; leer nur der Kasten, voll mit einem Erdhügel aus Beeterde (S7even: „voll soll er gefüllt sein und leer nix drin“). Bau: `Tools/blender/make_kompost.py`, `Tools/archiv-altes-ash/build_kompost.py` (Modelle `SM_AshCompost_Leer`, `SM_AshCompost_001`). `BP_AshCompostBin` (Farming) bekommt das Modell über `Tools/archiv-altes-ash/setup_kompost.py`; das neue Bauteil `AC_AshCompostLook` (`Tools/archiv-altes-ash/setup_compostlook.py`) zeigt auf dem Server alle 0,5 s „voll“, solange 3 verdorbenes Fleisch, 10 Fasern oder Dünger im Fach liegen; das Standmodell repliziert. Kompost-Logik (`AC_AshCompost`: nach ½ Spieltag 1 Dünger) unverändert.

Ort: Testkarte `L_AshTests_V2`, Hof „Essen, Tiere, Feld“, bei den Beeten neben dem Lagerfeuer: `V2_Komposter` mit Schild und Prüfpunkt `V2_essen_Kompost_P`, Kiste `V2_Kiste_Kompost` (Komposter, 20 Fasern, 6 verdorbenes Fleisch; `Tools/testkarte_v2/komposter.py`). Punkt 5 zu zweit.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Leer | Zum Komposter gehen | Lattenkasten ohne Inhalt, nichts schwebt; keine ESRPG-Tonne |
| 2 | Voll | 10 Fasern hineinlegen | Innerhalb einer Sekunde wölbt sich der Erdhügel im Kasten |
| 3 | Dünger | ½ Spieltag warten (oder Zeit vorspulen) | Fasern weg, 1 Dünger im Fach, Kasten bleibt voll; Dünger herausnehmen → leer |
| 4 | Bauen | Mit Landwirtschaft 1 an der Werkbank einen Komposter herstellen und setzen | Symbol und Vorschau zeigen den Lattenkasten |
| 5 | Koop | Zu zweit: einer legt Fasern hinein, der andere schaut zu | Beide sehen den Wechsel leer → voll |
