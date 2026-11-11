# Handtest: Schwert-Steuerung aus Powerful Sword (25.10.2026)

Chat „Schwert-Steuerung PS“. S7even nach dem Spielen der Lager-Figur `BP_PS_Player`: „genau so soll sich mein char in ash steuern wenn
er ein schwert in der hand hat“, dazu „Bewegungen komplett, sowie die beiden combos“. Plan: [2026-10-25-schwert-ps-bewegung](../../../superpowers/plans/2026-10-25-schwert-ps-bewegung.md).
Interaktive Prüfseite mit Urteils-Knöpfen: https://claude.ai/artifact/FFHQHMJHmWpU9H897FymR9 (Urteile im Seitenspeicher, Sammlung `bewertung`)
Anleitung §50 (Abschnitt „Teil 4“), Bauskripte `Tools/archiv-altes-ash/schwert_kampf.py`, `Tools/archiv-altes-ash/add_kampf.mjs schwert_steuer`.

Ort für alle Punkte: L_AshTests_V2, Schwert (Eisen) vom Schwert-Tisch in Hof 2 Waffen in der Schnellleiste, Testpuppe in Hof 3 Kampf. Vergleich: im Lager `DemoMap_PowerfulSword` (Anleitung §52.2).
Play-Prüfungen 25.10. PASSED: schwert_ps_bew (neu), schwert_lauf_bew, schwert_sprint_bew, schwert_griff_bew, schwert_kampf_bew,
schwert_rechts_bew, schwert_laden_bew, faust_kombo_bew, normal_bew, stand_ohne_bild_bew, animtest_bew, animtest_alle_bew (Sätze 1 und 19),
check_weapons nahkampf.

| Nr | Punkt | So geht's | Erwartet |
|---|---|---|---|
| 1 | Stehen mit Schwert | Schwert ziehen, stehen bleiben | Powerful-Sword-Stehen: Schwert tief vor dem Körper, Klinge schräg nach unten (wie das PS-Mannequin im Lager). |
| 2 | Gehen | Y (Geh-Taste), dann W/A/S/D auch schräg und rückwärts | 150 cm/s, PS-Gehen in 8 Richtungen. Vorn-rechts mischt der Raum aus vorn und rechts (der PS-Clip dafür läuft geradeaus, Paket-Fehler). |
| 3 | Joggen | Y wieder aus, in alle Richtungen laufen | 350 cm/s wie im Lager, vorwärts Rate 1,0, schräg 0,7. Füße rutschen etwas, so wie im Lager (ungleiche Schritte im Paket). |
| 4 | Sprint | Umschalt halten, vorwärts | 750 cm/s, 9CG schnelles Kampf-Laufen; die Figur dreht in die Laufrichtung. |
| 5 | Griff beim Sprint | Punkt 4 von der Seite ansehen | Schwert sitzt richtig in der Hand (9CG greift anders, die Kurve AshGriff9CG gleicht aus; Versatz jetzt 8,4 cm). |
| 6 | Anfahren und Bremsen | Joggen, loslassen; schnell Richtung wechseln | Weiches Anfahren (etwa 0,3 s) und Bremsen (gemessen 0,38 s, Lager 0,36 s), Richtungswechsel ohne Ruck. |
| 7 | Drehen | Beim Joggen die Maus zur Seite ziehen; seitwärts laufen | Die Figur schaut zur Kamera und läuft seitwärts/rückwärts (wie die Lager-Figur), dreht mit 540°/s nach. Wirkt das Joggen beim Drehen komisch? Dann Frage: sofort mit der Kamera drehen? |
| 8 | Leichte Kombo | Linksklick, in der zweiten Hälfte jedes Hiebs nachklicken | PS_Combo_A1 → A2 → A3 → A4, danach von vorn. |
| 9 | Schwere Kombo | Rechtsklick, ebenso nachklicken | PS_Combo_C1 → C2 → C3 → **C4** (neu als vierter schwerer Hieb). |
| 10 | Schritt nach vorn | Punkt 8 und 9 neben einer Bodenlinie | Ungestaucht wie im Lager: A1 etwa 1,8 m, A4 2,3 m, C4 3,5 m. Zu weit? Notieren. |
| 11 | Treffer an der Puppe | Kombos an der Testpuppe | Jeder Hieb trifft im Moment der schnellsten Schwerthand, Schwung-Ton dazu. |
| 12 | Hiebe im Laufen | Joggen und Linksklick | Nur der Oberkörper schlägt, die Beine laufen weiter. |
| 13 | Lauf-Angriff, Konter, Block | Im Sprint Linksklick; Strg halten; Parade und Linksklick | Unverändert BCD bzw. 9CG, aber mit dem neuen Hand-Griff (PS hält die Klinge 23° anders als BCD). Sieht das Schwert dabei richtig aus? |
| 14 | Ausweichen mit Schwert | Alt in alle Richtungen | Wie bisher in Ash (nicht aus dem Lager). |
| 15 | Ohne Schwert unverändert | Schwert wegstecken, laufen, sprinten, bremsen | Wie vorher: 515 cm/s, Drehung in Laufrichtung, kurzes Bremsen, GASP-Bewegung. |
| 16 | Test-Figur Satz 19 | In Hof 2 Waffen durch das Tor, Bild auf/ab bis Satz 19 „Powerful Sword“ | Gleich wie die echte Figur; Satz 1 „BCD V3 (bis 25.10. im Spiel)“ zum Vergleich. |

Urteile: passt / falsch / später, je Punkt mit Notiz. Offene Frage aus dem Plan: Drehung 540°/s oder sofort (Punkt 7).
