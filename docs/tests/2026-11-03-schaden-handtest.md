# Handtest Schaden (Kapitel 8, vorbereitet 03.11.)

Alle Schadens-, Rüstungs- und Haltbarkeitswerte stehen jetzt in `Tools/ash_tables/ash_schaden.csv` (Bericht [2026-11-03-schaden-cloud.md](../analysis/2026-11-03-schaden-cloud.md)). Dieser Handtest gilt erst nach den Editor-Schritten aus dem Bericht (Offen 1–5): `apply_schaden.py` gelaufen, `check_schaden.py` grün, Messreihe gemacht, `Gemessen` = 1. Die erwarteten Zahlen sind gerechnet, nicht gemessen; die Messreihe kann sie verschieben.

Ort: Testkarte `L_AshTests_V2`: Testpuppe, Banditen-Hof, Rohstoff-Hof, Lagerfeuer. Prüfpunkt „Schaden“ am Banditen-Hof mit Schild fehlt noch (Bericht, Offen 8). Seite mit Urteils-Knöpfen: später mit `Tools/build_*_handtest.py`-Muster und Kontrollbild.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Schwert gegen Bandit | Mit dem Stahlschwert einen Nahkampf-Banditen ohne Rüstung schlagen, Hiebe zählen | 4 Hiebe (90 Leben, je Hieb ca. 23 + 5) wie vor dem Kapitel |
| 2 | Leiter der Schwerter | Testpuppe mit Holz-, Eisen-, Stahlschwert und Ahnenklinge je einmal leicht schlagen | Zahlen steigen: ca. 14 / 23 / 28 / 36 (Waffe + Grundschaden 5, Streuung ±20 %) |
| 3 | Rüstung spürbar | Vom Banditen treffen lassen: einmal ohne Kleidung, einmal ganz in Leder, einmal ganz in Platte | Platte schluckt deutlich mehr als Leder, Leder mehr als nichts (Staffel 25 % / 55 %) |
| 4 | Stoffe unterscheiden sich | Kettenhemd und Lederwams nacheinander anziehen, Charakter-Fenster ansehen | Rüstung Kette höher als Leder; Plattenharnisch höchster Körperwert |
| 5 | Wolf | Gegen den Wolf (Paket 7d) kämpfen | Biss ca. 20, Wolf fällt nach Leben 80; kein zweiter, stärkerer Einzelwolf mehr |
| 6 | Fundwaffen weg | Werkbank und Schmieden-Rezepte durchsehen, menschliche ESRPG-Gegner plündern | Kein Metallhammer, keine Metallstangenwaffe, kein grobes Eisenschwert, kein Entermesser |
| 7 | Baum | Jungen, mittleren und großen Baum mit dem Steinbeil fällen | 5 / 10 / 15 Hiebe |
| 8 | Lagerfeuer | Ins brennende Lagerfeuer stellen | ca. 10 Leben je Sekunde |
| 9 | Haltbarkeit | Mit dem Eisenbeil 10-mal auf einen Baum schlagen, Haltbarkeit im Tooltip ansehen | sinkt um 10 von 100 |
| 10 | Stufen | Leinenhemd einfach / gut / meisterhaft vergleichen | Rüstung und Haltbarkeit steigen × 1,2 / × 1,4 bzw. × 1,5 / × 2 |
