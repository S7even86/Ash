# Handtest Farming Teil 1 – Kern (Kapitel 15)

Stand 28.10.2026, Chat „Farming“. Gebaut nach [Plan](../superpowers/plans/2026-10-28-farming.md), Entwurf [hier](../archiv/vor-umps/superpowers/specs/2026-10-28-farming-design.md). Urteile: passt / falsch / später, dazu eine Notiz.

**Vorbereitung:** Editor einmal neu starten. Auf `L_AshTests_V2` in Hof 7 Essen, Ecke „Kochen und Anbau“, liegen in der Kiste `Ash_Debug_Essen` Samen, Dünger, Gießkanne und Fleisch, Kupferbarren und Bretter gibt die Kiste `Ash_Debug_Metall` in Hof 5 Herstellen. Zeitraffer mit `slomo 30` in der Konsole: Ein Spieltag dauert dann 2 statt 60 Minuten, eine Rübe ist nach 2 Minuten reif, ein Beet trocknet nach 1 Minute aus; zurück mit `slomo 1`. Die drei schon stehenden Beete der Ecke sind schon Ash-Beete.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | Werkbank | Gießkanne herstellen (2 Kupferbarren, 2 Bretter) | Rezept steht an der Werkbank, Kanne hat 20 Ladungen |
| 2 | Badeteich in Hof 8 Wasser oder Fluss | Mit der Kanne im Inventar am Wasser E halten | Kanne wieder voll (20) |
| 3 | Werkbank, dann Boden | Kleines Beet und Komposter herstellen und setzen | Beides baubar, Beet sieht aus wie bisher (Holzrahmen, Erde) |
| 4 | Werkbank | Mittleres und großes Beet suchen, dann Konsole `ke * AshTestBeruf Landwirtschaft 3` | Vorher nicht da, danach beide herstellbar; Meldung „Landwirtschaft: Stufe 3“ |
| 5 | Beet | Rüben-Samen setzen, viermal gießen | Nach 4 Treffern ist die Erde ganz dunkel (voll); ein Treffer reicht fürs Wachsen |
| 6 | Beet, `slomo 30` | Zusehen | Rübe wächst in etwa 2 Minuten bis zur Reife, mit zwei Zwischenstufen |
| 7 | zweites Beet, `slomo 30` | Samen setzen, nicht gießen | Pflanze bleibt klein, wächst erst nach dem Gießen |
| 8 | Beet | Nach einem Guss etwa 1 Minute warten (`slomo 30`) | Erde wird wieder hell, Pflanze wächst nicht weiter |
| 9 | Beet | Beet öffnen (E), Dünger hineinlegen | Dünger verschwindet aus dem Behälter, dunkle Dünger-Schicht sichtbar, Pflanze wächst doppelt so schnell |
| 10 | reife Rübe | Ernten | Rübe und manchmal Samen im Inventar, Pflanze weg, Platz frei |
| 11 | reifer Mais oder Paprika | Ernten | Pflanze bleibt in halber Größe stehen und wächst mit Wasser wieder bis zur Reife (nicht sofort reif) |
| 12 | Komposter, `slomo 30` | 3 verdorbenes Fleisch hineinlegen, etwa 1 Minute warten; danach 10 Fasern | Je 1 Dünger im Komposter, Zutaten verbraucht |
| 13 | Gießkanne | 20-mal gießen | Danach kommt kein Wasser mehr; am Wasser wieder füllbar |
| 14 | Hauptmenü → neues Spiel | Beete mit wachsenden, gedüngten und abgeernteten Pflanzen anlegen, speichern, neu laden | Wachstum, Nässe, Dünger stimmen; abgeernteter Mais wächst weiter |
| 15 | Koop, zwei Fenster | Gast sät, gießt und erntet, Host sieht zu | Beide sehen Nässe, Stufen und Ernte gleich; die Beute bekommt der Gast |
| 16 | Werkbank, Beruf Landwirtschaft 2 | Samen aus einer Frucht gewinnen | 1 Frucht ergibt 2 Samen |
