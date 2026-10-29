# Handtest Schneiderbank (Kapitel 16, 29.10.)

Schneiderbank = Rüstungsbank für Stoff und Leder. Modell selbst in Blender gebaut nach dem Konzeptblatt von S7even (Tisch mit zwei Schubladen, Ablage, Eisenbeschläge, Garnrollen, Nadelkissen, Maß, Stoffstapel), in Ash als `/Game/Ash/Items/TailorBench/SM_AshTailorBench_001`, Station `BP_AshTailorBench`, Bauzeile `Ash_TailorBench`, Gegenstand `Ash_Build_TailorBench`, Rezept `Ash_Recipe_TailorBench` an der Werkbank (20 Holz, 8 Fasern, für alle von Anfang an). Die acht Kleidungsrezepte (Leinen Hemd/Hose/Schuhe, Wolle Wams/Hose, Leder Oberteil/Hose/Stiefel) samt den Qualitätsstufen „gut“/„meisterhaft“ der Leinenstücke stehen jetzt an der Schneiderbank statt an der Werkbank. Ohne Play geprüft: Tabellen, Listen und Berufsangaben (`check_crafting_lists.py` PASSED).

Ort: Testkarte `L_AshTests_V2`, solo.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Bau-Rezept an der Werkbank | Werkbank öffnen, 20 Holz und 8 Fasern im Gepäck | „Schneiderbank“ steht in der Liste, mit eigenem Symbol (Tisch mit Schubladen), herstellbar |
| 2 | Setzen | Schneiderbank aus dem Gepäck wählen und auf ebenem Boden setzen | Vorschau passt zum Modell, steht gerade auf dem Boden, nichts schwebt oder versinkt |
| 3 | Aussehen | Nah heran, rundherum ansehen | Helle Eiche, rostige Beschläge, Garnrollen, Nadelkissen, Maß, Stoffstapel unten; keine grauen oder fehlenden Flächen |
| 4 | Kollision | Gegen die Bank laufen, auf die Platte springen | Man läuft nicht hindurch; die Kollision ist eine einfache Kiste |
| 5 | Öffnen ohne Beruf | Schneiderbank benutzen (Beruf Leder unter Stufe 2) | Fenster der Station geht auf; die Kleidung ist noch gesperrt |
| 6 | Kleidung herstellen | Konsole `ke * AshTestBeruf Leder 3`, dann Schneiderbank öffnen, Leinen/Wolle/Leder/Sehnen im Gepäck | Alle acht Kleidungsstücke stehen hier und lassen sich herstellen; Leinen auch in „gut“ |
| 7 | Werkbank ohne Kleidung | Danach die Werkbank öffnen | Keine Kleidung mehr an der Werkbank; Leinen weben und alles andere wie vorher |
| 8 | Aufheben und Zerstören | Mit dem Hammer einmal „Aufheben“, einmal „Zerstören“ | Aufheben gibt die Schneiderbank zurück; Zerstören gibt Holz und Fasern zurück |
