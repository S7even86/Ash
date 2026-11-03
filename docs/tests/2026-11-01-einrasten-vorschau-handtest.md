# Handtest Einrasten, Bauvorschau, Schnellleiste (Kapitel 6, 01.11.)

Fehlerliste von S7even aus dem Paket-Test: Säule und Dach rasten nicht ein, Bauvorschau zeigt nicht, wo vorn ist. Die Play-Prüfung `Tools/check_hausteile.py einrasten` ist grün; hier urteilt ein Mensch.

**Ergebnis 02.11.:** Von S7even mit „fertig“ abgeschlossen: Punkte 1 bis 6 und 9 passt, Punkte 7, 8 und 10 falsch. Punkt 7: Die Variante 2 ist gestrichen, die Prüfung läuft jetzt mit dem normalen Dachende. Punkt 8 (Haare) und Punkt 10 (Namen) sind behoben. Nachtest: [Bauteile-Handtest](2026-10-28-bauteile-handtest.md) Punkte 20 bis 22.

Ort: Testkarte `L_AshTests_V2` im Editor-Play (das Paket enthält die Änderungen noch nicht), Bauen-Hof, Kiste Holz (`Ash_Test_Kiste_Bau_Holz`), freie Wiese.

| Nr | Titel | So geht's | Erwartet |
|---|---|---|---|
| 1 | Säule neben Geländer | Fundament setzen, Geländer an eine Seite, dann Holzsäule Variante 2 auf die Fundament-Ecke | Vorschau grün, Säule lässt sich setzen, auch dort, wo zwei Geländer aneinanderstoßen |
| 2 | Geländer neben Säule | Erst Säule auf die Ecke, dann Geländer an die Seite daneben | Geländer lässt sich setzen |
| 3 | Zweite Säule | Noch eine Säule auf dieselbe Ecke | Vorschau rot, nicht setzbar |
| 4 | Dach hinauf | Dach auf eine Wand, zweites Dach an die obere Kante zielen | Rastet in gleicher Neigung ein, grün, setzbar, die Teile bilden eine gerade Fläche |
| 5 | Dach hinunter | An die untere Kante eines Dachs zielen, das auf einer Wand sitzt | Rastet als Überstand ein, setzbar. Ein Dach unter dem Überstand geht nicht |
| 6 | Einsturz | Die Wand unter der Dachkette abreißen | Alle Dächer der Kette stürzen ein, Rohstoffe kommen zurück |
| 7 | Dachabschluss oben | Erledigt 02.11.: Die Variante 2 ist gestrichen, Nachtest mit dem normalen Dachende auf der Seite Bauteile, Punkt 20. Damals: Dachabschluss links Variante 2 am unteren Dach, dann am oberen Dach setzen. Das obere Dach muss stehen, das Teil rastet am Dach ein, nicht an der Schrägwand | Beide rasten ein und lassen sich setzen |
| 8 | Bauvorschau | Wand als Vorschau drehen, von vorn und hinten ansehen, einmal grün, einmal rot | Echtes Modell mit Brettern und Balken sichtbar, Grün oder Rot liegt nur darüber, vorn und hinten sind zu unterscheiden |
| 9 | Drehen im Stand | Faust oder Schwert ziehen, im Stand die Kamera weit zur Seite drehen | Die Figur dreht wie bisher mit Dreh-Schritten nach, kein Fehler im Protokoll |
| 10 | Name der Schnellleiste | Mehrere Gegenstände auf die Schnellleiste legen, darunter einen mit langem Namen wie Holz-Bogen-Fensterwand, mit 1–9 durchschalten | Nur unter dem aktiven Platz steht ein Name, vollständig lesbar, er wechselt sofort mit. Leerer Platz: kein Name |
