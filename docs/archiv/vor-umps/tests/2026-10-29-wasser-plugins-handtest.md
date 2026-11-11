# Handtest Wasser-Plugins (29.10.2026)

Karte L_AshTests_V2 (Ash/Dev/Maps) öffnen, Play mit 2 Spielern als Listen Server. Neu seit 29.10.: Riverology-Fluss im Süden (hinter dem Dorf, y ≈ 138 m), Strand und Oceanology-Meer im Osten (ab x ≈ 160 m), der Badeteich hat die Oceanology-Seeoberfläche. Alle Spielregeln (Schwimmen, Luft, Ausdauer, Nässe, Kälte, Trinken, Füllen) laufen über das bisherige Ash-Wassersystem. Bei „falsch“ bitte kurz notieren, was nicht stimmt.

Seite: https://claude.ai/artifact/PvLTn4LKkgK7PDZezUNXXW

## 1. Fluss, Aussehen
- So geht's: Vom Dorf nach Süden gehen und am Ufer entlang laufen
- Erwartet: Fließendes Wasser mit Schaum, keine dunklen Kleckse, das Ufer schließt ohne Lücken an
- Urteil: passt / falsch / später

## 2. Fluss, Schwimmen
- So geht's: Ins Wasser gehen, schwimmen, tauchen (Strg), wieder auftauchen
- Erwartet: Ab etwa 1 m Tiefe schwimmt man, Luft sinkt nur beim Tauchen, Ausdauer sinkt beim Schwimmen
- Urteil: passt / falsch / später

## 3. Fluss, unter Wasser
- So geht's: Unter Wasser umsehen
- Erwartet: Klares, grünliches Wasser mit Sicht auf den Grund (Bild vom Plugin), dazu der Unterwasser-Ton
- Urteil: passt / falsch / später

## 4. Fluss, Trinken und Füllen
- So geht's: Am flachen Ufer stehen, E tippen, dann E halten (leeren Trinkschlauch dabei)
- Erwartet: Tippen stillt Durst (+25), Halten füllt den Trinkschlauch, Ufer-Animation läuft
- Urteil: passt / falsch / später

## 5. Mündung
- So geht's: Zur Mündung ins Meer gehen (Osten)
- Erwartet: Fluss geht ohne harten Farbwechsel ins türkise Flachwasser des Meeres über
- Urteil: passt / falsch / später

## 6. Strand und Meer, Aussehen
- So geht's: Am Strand stehen, aufs Meer schauen, ins flache Wasser gehen
- Erwartet: Sandstrand, türkis im Flachen, tiefblau weiter draußen, leichte Wellen
- Urteil: passt / falsch / später

## 7. Meer, Schwimmen
- So geht's: Hinausschwimmen, tauchen, bis die Ausdauer ausgeht
- Erwartet: Schwimmen und Tauchen wie im Fluss; ohne Ausdauer geht die Luft verloren; niemand fällt durch den Meeresboden
- Urteil: passt / falsch / später

## 8. Meer, unter Wasser
- So geht's: Unter Wasser umsehen
- Erwartet: Blaues Meerwasser mit dem Unterwasser-Bild von Oceanology (seit 29.10. auch im Spiel)
- Urteil: passt / falsch / später

## 9. Meer, Salzwasser
- So geht's: Im Flachen E tippen, dann mit leerem Trinkschlauch E halten
- Erwartet: Tippen: Meldung „Salzwasser – davon wirst du nur durstiger“, Durst wird schlechter (−10); Halten: „Meerwasser taugt nicht für deine Behälter“, nichts gefüllt
- Urteil: passt / falsch / später

## 10. Kartenrand im Meer
- So geht's: Am Süd- und Nordende des Strandes stehen
- Erwartet: Die Landschaft fällt ins Meer ab, keine sichtbare Plattenkante (westlich des Strandes bleibt der normale Kartenrand). Bekannt und bleibt so (S7even 29.10.): seitlich neben der Insel zeigt die Westkante des Meeres einen hellblauen Streifen, die Stufe zum abgesenkten Horizont-Ring; im echten Tal wird das Meer neu gesetzt
- Urteil: passt / falsch / später

## 11. Badeteich
- So geht's: In den Badeteich gehen, schwimmen, tauchen, vom Steg aus schauen
- Erwartet: Oceanology-Seeoberfläche, unter Wasser blau mit Lichtflecken, Schwimmen wie bisher
- Urteil: passt / falsch / später

## 12. Nässe und Kälte
- So geht's: Nach dem Schwimmen an Land gehen, Anzeige beobachten
- Erwartet: „nass 100 %“, trocknet langsam; im kalten Wasser sinkt die Körpertemperatur schneller
- Urteil: passt / falsch / später

## 13. Koop
- So geht's: Zweiten Spieler im Fluss und im Meer schwimmen und Salzwasser trinken lassen
- Erwartet: Gleiches Verhalten wie beim Host, Durst ändert sich nur beim Trinkenden
- Urteil: passt / falsch / später

## 14. Leistung
- So geht's: Am Strand stehen und über Meer und Dorf schauen (stat fps)
- Erwartet: Flüssig, keine Ruckler beim Umdrehen
- Urteil: passt / falsch / später

## 15. Fluss, Strömung
- So geht's: Am blauen Schild „Fluss: Strömung“ (Nordufer südlich des Dorfs) ins Wasser gehen und ohne Taste schwimmen, dann gegen den Strom (Westen) und mit dem Strom (Osten) schwimmen; danach im Badeteich ohne Taste schwimmen
- Erwartet: Im Fluss treibt man ohne Taste langsam nach Osten (etwa 0,5 m/s), gegen den Strom kommt man langsamer voran, mit dem Strom nicht schneller als sonst; im Badeteich und im Meer treibt nichts. Ist die Stärke richtig?
- Urteil: passt / falsch / später

## 16. Wasser-Töne
- So geht's: Am Fluss stehen, zum Strand gehen, zum Badeteich gehen; dann im Fluss schwimmen, schnell schwimmen (Umschalt), tauchen; vom Steg ins Wasser springen; zweiten Spieler schwimmen lassen und zuhören
- Erwartet: Fluss rauscht am Ufer, am Strand Brandung, am Badeteich leises Plätschern (jeweils mit Abstand leiser). Beim Schwimmen an der Oberfläche platscht es im Takt der Züge, schneller öfter, getaucht nicht, beim Treiben ohne Taste nicht; Sprung ins Wasser: Platscher (ESRPG). Den Mitspieler hört man auch. Lautstärke passend?
- Urteil: passt / falsch / später

## 17. Auf den Wellen treiben
- So geht's: Am blauen Schild „Meer“ am Strand ins Meer gehen, ohne Taste an der Oberfläche liegen bleiben und auf die Wellen schauen; dann tauchen; danach im Badeteich und im Fluss an der Oberfläche liegen
- Erwartet: Im Meer hebt und senkt sich der Blick sanft mit den Wellen (bis etwa ±25 cm), der Kopf taucht nicht durch Wellenberge ein; getaucht ruhig; im Badeteich und Fluss kein Schaukeln. Fühlt es sich gut an oder zu stark/zu schwach?
- Urteil: passt / falsch / später

## 18. Spritzer und Blasen
- So geht's: Vom Steg oder aus 3 m Höhe ins Wasser springen; an der Oberfläche schwimmen; tauchen und nach oben schauen; zweiter Spieler macht dasselbe
- Erwartet: Beim Sprung ein großer Spritzer am Wasserspiegel, bei Schwimmzügen kleine Spritzer im Takt des Platschens, getaucht steigen Blasen vom Kopf auf und verschwinden beim Auftauchen; beim Mitspieler sieht man dasselbe
- Urteil: passt / falsch / später

## 19. Waten
- So geht's: Langsam und schnell durch knietiefes Wasser am Strand und am Flussufer laufen, dann an Land
- Erwartet: Im Wasser platschen die Schritte (ESRPG-Wasserschritte), an Land wieder normale Schritte
- Urteil: passt / falsch / später

## 20. Nasse Haut
- So geht's: Schwimmen, an Land gehen, Figur von vorne ansehen (Kamera umschalten, V); einige Minuten warten
- Erwartet: Nach dem Schwimmen glänzt die Haut (Körper und Gesicht) feucht und wird mit dem Trocknen (Anzeige „nass“) wieder matt; beim Mitspieler gleich. Kleidung glänzt nicht mit
- Urteil: passt / falsch / später

## 21. Gegenstände treiben
- So geht's: Am Strand, im Badeteich und am Fluss je einen Gegenstand aus dem Inventar ins Wasser werfen; zweiter Spieler schaut zu
- Erwartet: Gegenstände sinken nicht, sondern treiben an der Oberfläche; im Meer heben und senken sie sich mit den Wellen, im Fluss treiben sie langsam flussabwärts, im Teich bleiben sie liegen; aufheben mit E geht; beim Mitspieler an derselben Stelle
- Urteil: passt / falsch / später

## 22. Ufer
- So geht's: Am Strand stehen und die Wasserlinie entlang schauen
- Erwartet: Ruhiges Auslaufen am Ufer. Bei leichter Brise (jetzt) keine Brandungswellen – die kommen erst mit stärkerem Wind (Bild „Meer bei starkem Wind“, später mit dem Wetter)
- Urteil: passt / falsch / später
