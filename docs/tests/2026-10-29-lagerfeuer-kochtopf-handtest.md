# Handtest Lagerfeuer mit Kochtopf (Kapitel 16, 29.10.)

S7even 29.10.: normales Lagerfeuer und als Ausbau ein Topf mit Gestell, der am Feuer einrastet; Paar A (Warzone: Feuer Nr. 2 `SM_CampFire`, Dreibein mit Kessel Nr. 16 `SM_CauldronCookingPot`, in Ash unter `Vendor/Medieval_Warzone`). Das Lagerfeuer (`BP_AshCampfire`) hat jetzt das Warzone-Modell und den Andockpunkt `AshPotSocket`; der Kochtopf (`BP_AshCookingPot`, Gegenstand `Ash_Build_CookingPot`, an der Werkbank aus 8 Holz und 2 Kupferbarren) rastet dort ein. Steht der Topf am Feuer, schaltet `AC_AshStationLevel` das Feuer auf Stufe 2 (Liste `Campfire2`): alles von Stufe 1 und dazu Fleischeintopf (Fleisch + Kohl), Gemüsesuppe (Kohl + Rübe), Fischsuppe (2 Fische), abgekochtes Wasser (1 Holz → 2 Becher) und Kräutertee (2 Schafgarbe). Wasser ist keine Zutat (Behälter mit Schlucken lassen sich in Rezepten nicht verrechnen). Ohne Play geprüft: Tabellen und Listen (`check_crafting_lists.py` PASSED).

Ort: Testkarte `L_AshTests_V2`, solo, Bauernhof (Raum Essen, Tor im Norden): rechts in der Hofmitte ein Lagerfeuer mit Kochtopf, Schild und Prüfpunkt `V2_essen_Kochtopf_P`, daneben die Kiste `V2_Kiste_Kochtopf` mit Kochtopf, Lagerfeuer, Zutaten und je einem fertigen Gericht (`Tools/testkarte_v2/kochtopf.py`).

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Neues Lagerfeuer | Ein Lagerfeuer ohne Topf ansehen (z. B. im Bauernhof die alten Test-Feuer), anzünden | Warzone-Feuer (Steinkreis, Scheite), Flammen und Licht sitzen auf dem Holz, nicht in der Luft oder im Boden |
| 2 | Stufe 1 | Das Feuer ohne Topf öffnen | Gebratenes Fleisch, Fisch, Ei, Leder, Tonkrug wie bisher; keine Topfgerichte |
| 3 | Topf herstellen | Werkbank öffnen, 8 Holz und 2 Kupferbarren im Gepäck | „Kochtopf mit Dreibein“ steht in der Liste, mit Symbol (Dreibein mit Kessel) |
| 4 | Einrasten | Lagerfeuer aus der Kiste setzen, dann den Kochtopf darauf richten | Der Topf springt in die Feuermitte und lässt sich dort setzen, das Feuer sperrt den Platz nicht |
| 5 | Stufe 2 | Das Feuer mit Topf öffnen (das in der Hofmitte oder das eigene) | Zusätzlich Fleischeintopf, Gemüsesuppe, Fischsuppe, abgekochtes Wasser, Kräutertee |
| 6 | Kochen und Essen | Je ein Gericht kochen und essen bzw. trinken | Eintopf und Suppen stillen Hunger, Wasser stillt Durst, Tee Durst und etwas Leben; Symbole: Holzschale, Becher |
| 7 | Topf wegnehmen | Den Topf mit dem Hammer aufheben, Feuer erneut öffnen | Das Feuer fällt auf Stufe 1 zurück, die Topfgerichte sind weg |
| 8 | Koop | Zu zweit: einer setzt den Topf, der andere öffnet das Feuer | Beide sehen Stufe 2 |
