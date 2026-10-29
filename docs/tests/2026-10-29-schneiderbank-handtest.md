# Handtest Schneiderbank (Kapitel 16, 29.10.)

Schneiderbank = Rüstungsbank für Stoff und Leder. Modell selbst in Blender gebaut nach dem Konzeptblatt von S7even (Tisch mit zwei Schubladen, Ablage, Eisenbeschläge, Garnrollen, Nadelkissen, Maß, Stoffstapel), in Ash als `/Game/Ash/Items/TailorBench/SM_AshTailorBench_001`, Station `BP_AshTailorBench`, Bauzeile `Ash_TailorBench`, Gegenstand `Ash_Build_TailorBench`, Rezept `Ash_Recipe_TailorBench` an der Werkbank (20 Holz, 8 Fasern, für alle von Anfang an). Die acht Kleidungsrezepte (Leinen Hemd/Hose/Schuhe, Wolle Wams/Hose, Leder Oberteil/Hose/Stiefel) samt den Qualitätsstufen „gut“/„meisterhaft“ der Leinenstücke stehen jetzt an der Schneiderbank statt an der Werkbank. Ohne Play geprüft: Tabellen, Listen und Berufsangaben (`check_crafting_lists.py` PASSED).

Ort: Testkarte `L_AshTests_V2`, solo, Schneiderhof (Raum 1 Kleidung, Tor im Norden): Die Schneiderbank steht vorn links mit Schild und Prüfpunkt `V2_kleidung_Schneiderbank_P`, daneben die Kiste `V2_Kiste_Schneiderbank` mit Bau-Gegenstand, 20 Holz, 8 Fasern, 20 Leinen, 12 Wolle, 20 Leder, 8 Sehnen (`Tools/testkarte_v2/schneiderbank.py`).

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Bau-Rezept an der Werkbank | Kiste neben der Schneiderbank leeren, dann die Werkbank im Hof Herstellen öffnen | „Schneiderbank“ steht in der Liste, mit eigenem Symbol (Tisch mit Schubladen), herstellbar |
| 2 | Setzen | Die Schneiderbank aus der Kiste (oder die selbst gebaute) im Schneiderhof setzen | Vorschau passt zum Modell, steht gerade auf dem Boden, nichts schwebt oder versinkt |
| 3 | Aussehen | Nah heran, rundherum ansehen | Helle Eiche, rostige Beschläge, Garnrollen, Nadelkissen, Maß, Stoffstapel unten; keine grauen oder fehlenden Flächen |
| 4 | Kollision | Gegen die Bank laufen, auf die Platte springen | Man läuft nicht hindurch; die Kollision ist eine einfache Kiste |
| 5 | Öffnen ohne Beruf | Die aufgestellte Schneiderbank im Schneiderhof benutzen (Beruf Leder unter Stufe 2) | Fenster der Station geht auf; die Kleidung ist noch gesperrt |
| 6 | Kleidung herstellen | Konsole `ke * AshTestBeruf Leder 3`, dann Schneiderbank öffnen, Leinen/Wolle/Leder/Sehnen aus der Kiste im Gepäck | Alle acht Kleidungsstücke stehen hier und lassen sich herstellen; Leinen auch in „gut“ |
| 7 | Werkbank ohne Kleidung | Danach die Werkbank öffnen | Keine Kleidung mehr an der Werkbank; Leinen weben und alles andere wie vorher |
| 8 | Aufheben und Zerstören | Mit dem Hammer einmal „Aufheben“, einmal „Zerstören“ | Aufheben gibt die Schneiderbank zurück; Zerstören gibt Holz und Fasern zurück |
