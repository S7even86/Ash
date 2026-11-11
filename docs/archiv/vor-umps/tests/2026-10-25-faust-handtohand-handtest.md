# Handtest: Faustkampf mit Hand-to-Hand-Animationen (25.10.2026)

Chat „Kampfsteuerung Nahkampf“. S7even: „wechsele die animation im nahkampfmodus zu den neuen aus dem handtohand“.
Interaktive Prüfseite mit Urteils-Knöpfen: https://claude.ai/artifact/9eSeHCzidSigcNcyqJ3vMi.
Anleitung §43.1 (Zuordnung), Bauskript `Tools/archiv-altes-ash/kampf_setup.py`, Auswahl `Tools/archiv-altes-ash/kampf_auswahl.txt`.

Ort für alle Punkte: L_AshTests_V2, Hof 3 Kampf mit Testpuppe, **keine Waffe in der Hand** (leeres Schnellleisten-Fach).
Play-Prüfungen faust_kombo_bew, faust_schwer_bew, faust_haltung_bew, faust_block_bew: PASSED 25.10. früh.

| Nr | Punkt | So geht's | Erwartet |
|---|---|---|---|
| 1 | Leichte Kombo | Vor der Puppe viermal Linksklick | Drei schnelle Fausthiebe (Hand-to-Hand Combo D1–D3), dann ein Ausfallschlag (C1). Kein Fight-Animations-Schlag mehr. |
| 2 | Tempo der Schläge | Punkt 1 ansehen | Paket-Tempo 1,0 (vorher 80 % bei den alten Clips). Urteil: passt, zu schnell oder zu langsam? Knopf `SCHLAG_RATE_DHTH`. |
| 3 | Schwerer Tritt aus dem Stand | Rechtsklick ohne vorherigen Schlag | Tritt im Stand (CommonATK2), Puppe nimmt 1,8-fachen Schaden. |
| 4 | Schwere Tritte nach Schlägen | Linksklick, dann Rechtsklick; Linksklick Linksklick Rechtsklick | Tritt B1 bzw. B2 aus der Tritt-Kombo, wenig Schritt nach vorn (70 cm gestaucht). |
| 5 | Lauf-Schlag | Im Sprint Linksklick | Sprint-Schlag mit langem Schritt (CommonATK1, auf 330 cm gestaucht), danach geht es mit L2 weiter. |
| 6 | Konter | Strg kurz vor dem Treffer der Puppe drücken, dann Linksklick | Parade, dann der schnellste Schlag (C3, 0,38 s) mit doppeltem Schaden. |
| 7 | Kampfhaltung | R antippen, stehen bleiben | Hand-to-Hand-Haltung am ganzen Körper (A_Ash_Fist_Idle_RM), auch die Beine stehen so (Stand-Punkte des Kampf-Bewegungssatzes). Nicht mehr die aufgerichtete alte Haltung. |
| 8 | Haltung aufrecht genug? | Punkt 7 von der Seite ansehen | Kein „Bauch“ wie bei der alten Haltung (14.10.). Falls doch: Teil `idle_aufrecht` kann eine aufgerichtete Kopie bauen. |
| 9 | Schläge im Laufen | Joggen und Linksklick | Nur der Oberkörper schlägt (Kopien `…_Upper`), die Beine laufen weiter, Treffer-Marke sitzt wie im Stand. |
| 10 | Block | Strg halten | Block-Schleife und Block-Treffer sind noch Fight Animations (Hand-to-Hand hat keinen Block). Passt das zusammen? |
| 11 | Schritt nach vorn | Punkt 1 neben einer Bodenlinie | Leichte Schläge rücken etwa 30 cm vor, der Ausfall C1 wurde von 108 auf 30 cm gestaucht. Urteil: Ausfall länger lassen? |
| 12 | Bogen und Schwert unverändert | Bogen bzw. Schwert nehmen, Nahkampf-Kette und Hiebe spielen | Nichts geändert: Bogen-Schläge (Zeilen zurückgesetzt), Schwert-Hiebe BCD wie am 24.10. |

Urteile: passt / falsch / später, je Punkt mit Notiz. Offene Entscheidungen von S7even: Tempo (Punkt 2), Haltung aufrichten (Punkt 8),
Ausfall-Schritt (Punkt 11), Block aus einem anderen Paket (Punkt 10).

Nicht geändert: Kampfbewegung ohne Waffe (Fight Animations Gehen/Laufen in 8 Richtungen, Dreh-Schritte), Ausweichen, Bogen- und Schwert-Rollen.
