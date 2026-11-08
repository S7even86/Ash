# Handtest Bauteile House Forge (Kapitel 6 Bauen)

Stand 28.10.2026, Chat „Bauen“. Gebaut nach [Plan](../superpowers/plans/2026-10-27-bauteile-house-forge.md), Entwurf [hier](../archiv/vor-umps/superpowers/specs/2026-10-27-bauteile-house-forge-design.md). Urteile: passt / falsch / später, dazu eine Notiz.

**Vorbereitung:** `L_AshTests_V2` im Editor, Play mit einem Spieler (für Punkt 12 zwei). Die Test-Kisten `Ash_Test_Kiste_Bau_Stroh`, `Ash_Test_Kiste_Bau_Holz`, `Ash_Test_Kiste_Bau_Stein` und `Ash_Test_Kiste_Bau_Stationen` in Hof 6 Bauen enthalten alle Teile je Stufe und die Stationen. Rohstoffe aus den Kisten „Rohstoffe Holz/Stein“ in Hof 5 Herstellen. Beruf Holz 2 für Stein-Teile: Konsole `ke * AshTestBeruf Holz 2`.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | Hof 6 Bauen, ebener Boden | Aus Stöcken, Stroh und Fasern **aus der Hand** (Herstellen, ohne Werkbank) Stroh-Fundament, Stroh-Wände, Stroh-Türrahmen, Stroh-Tür und Stroh-Dach herstellen und setzen | Herstellbar ohne Werkbank; Teile rasten im 3-m-Raster ein; Strohhütte sieht gebaut aus |
| 2 | Hof 6 Bauen | Aus der Kiste Bau_Holz oder an der Werkbank ein Holzhaus mit Obergeschoss: Fundamente, Wände, Decke, Treppe mit Treppengeländer, zweites Geschoss. Dann mit der Treppe auf den äußeren Teil einer Decke zielen, danach auf eine stehende Treppe. Steht sie verdreht: Mausrad | Holz-Teile nur an der Werkbank, nicht aus der Hand; Decke und Treppe rasten ein; Treppe führt nach oben. Am äußeren Teil der Decke hängt die Treppe bündig an der Kante und führt nach unten, in der Deckenmitte steht sie darauf. An einer Treppe rastet die nächste unten an |
| 3 | Hof 6 Bauen | Steinmetzbank (liegt in der Kiste Stationen) setzen, Liste ansehen. Mit Beruf Holz 2 Stein-Teile herstellen und ein Steinhaus beginnen, die drei Stein-Weideteile in der Liste suchen | Auf Holz 1 ist die Liste leer. Stein-Teile und Stein-Weideteile nur an der Steinmetzbank und erst ab Beruf Holz 2; gleiches Raster wie Holz. Zaunpfosten zeigt einen Pfosten, Weidezaun das Geländer, Weidetor einen Pfosten mit halb offenem Feld |
| 4 | Dach eines Hauses | Dach setzen, dann Dachende an einen Rand, Dachecke innen oder außen an den anderen Rand, Dachüberstand an die Wandoberkante, auch wenn dort schon eine Decke liegt; auch ein Dreiecksdach probieren | Dachenden und Überstand docken an Dach bzw. Wandoberkante an. Am selben Dachrand geht nur Dachende oder Dachecke, sagen, ob das stört. Dreiecksdach (vorerst wie ein Dach) – sagen, ob es so taugt |
| 5 | Türrahmen | Türrahmen an den Fundamentrand, Tür hineinzielen, mit dem Mausrad drehen, setzen, öffnen und schließen; Tür oder Rahmen mit dem Hammer drehen (auch Bogen-Tür) | Ungedreht öffnet die Tür nach innen. Mausrad und Hammer stellen sie auf die andere Seite, sie öffnet nach außen. Tür sitzt immer in der Öffnung, dreht an der Angel, nicht in der Luft; eine Wand auf dem Rahmen bleibt stehen |
| 6 | Fensterwand | Holz-Fensterladen links und rechts an eine Holz-Fensterwand; Stein-Fenster in eine Stein-Fensterwand | Läden sitzen an der Öffnung; an der kleinen Holz-Fensterwand geht nur einer, solange er zu ist (ein offener Laden sperrt den zweiten nicht mehr) |
| 7 | Fundament-Ecken | Pfeiler an die Ecken, Kopfbänder oben an den Pfeiler, Randleisten unten an die Fundamentkante, Balkenrahmen wie eine Wand | Kleinteile docken an; Kopfband-Lage ist noch ungemessen – sagen, ob sie stimmt |
| 8 | beliebig | Strohbüschel auf die Wiese und auf ein Fundament setzen, mit dem Hammer aufheben und zerstören | überall frei setzbar; der Hammer trifft das Büschel |
| 9 | ein gesetztes Teil | Mit dem Hammer aufwerten: Stroh-Wand → Holz-Wand → Stein-Wand (Rohstoffe im Inventar) | Modell wechselt, Kosten = Unterschied; „Wand Variante 2“ wird zur normalen Holz-Wand |
| 10 | ein gesetztes Teil | Hammer „Aufheben“ und „Zerstören“, auch an einem aufgewerteten Teil | Aufheben gibt das Teil der aktuellen Stufe zurück, Zerstören die Rohstoffe. Teile, die dabei mitfallen, geben ihre Rohstoffe an dich zurück. Nur ein Einsturz durch Schaden gibt nichts |
| 11 | Inventar | Eine Strohhütte (Fundament, 4 Wände, Dach) tragen | Stroh-Wand 1,6 kg, Holz-Wand 3,0 kg, Stein-Wand 4,4 kg; eine Hütte passt ins Inventar |
| 12 | Koop, zwei Spieler | Gast baut Stroh- und Stein-Teile, Host wertet eine Wand auf | Beide sehen dieselben Modelle, auch beim Gast in der Vorschau und nach dem Aufwerten |
| 13 | Hauptmenü → neues Spiel | Mit einem **neuen** Spielstand bauen, speichern, neu laden (nicht mit `Schmide.sav` oder älteren Ständen) | Alle Teile stehen wieder, aufgewertete in ihrer Stufe |
| 14 | Herstellen-Fenster | Die „Variante 2“-Teile (Stroh-Wand, -Dach, -Geländer …) ansehen | Bessere Namen vorschlagen (Notiz) |
| 15 | neben der Figur | Größe und Optik je Stufe; Stroh- und Stein-Teile stehen am Rand etwas über (bis 30 cm, Strohrock bis 60 cm nach unten) | Sieht gewollt aus, nicht falsch |
| 16 | Hang und ebener Boden | Rampe (ganz, halb, doppelt) an ein Fundament setzen | Am Hang passt sie; auf ebenem Boden steckt sie tief im Gelände – sagen, ob Rampen nur am Hang gehen sollen |
| 17 | Herstellen-Fenster | Gruppen durchsehen | Neue Gruppen „Treppen und Rampen“ und „Kleinteile“; Türrahmen und Fensterwände unter „Türen und Fenster“ |
| 18 | Einstellungen → Sprache English | Bauteil-Namen ansehen, dazu den Hinweis an einem Laden (nach Editor-Neustart) | „Thatch Wall“, „Wooden Wall“, „Stone Wall“ …, am Laden „Open“ und „Close“ |
| 19 | Hof 6 Bauen, Prüfpunkt `V2_bauen_Laeden_P` (fünf Fensterwände, Schild je Wand) | Auf jeden Laden schauen, E drücken, noch einmal E, von außen und von innen. Dann selbst eine Fensterwand bauen, Laden setzen, E. Das Stroh-Fenster offen mit dem Hammer aufwerten, danach E. Im Haus mit dem Rücken dicht an die Wand neben dem Laden stellen, auf die Wand gegenüber schauen, E. Zu zweit: Gast drückt E, auch einmal im Laufen, Wirt schaut zu. Wer im Paket zu zweit testet: Wirt öffnet einen Laden, erst danach tritt der Gast bei | Hinweis „[E] Öffnen“ und „[E] Schließen“, jeder Laden schwenkt für sich nach außen und zurück, Ton wie bei der Tür. Nichts geht von selbst auf. Wand und Nachbarteile lassen sich weiter setzen. Beim Aufwerten geht das Fenster zu. Mit dem Rücken zum Laden schaltet E den Laden nicht. Im Laufen trifft der Gast den Laden, auf den er zielt. Ein später beitretender Gast sieht den Laden offen. Sagen, ob Richtung und Winkel (100 Grad) passen; das Stroh-Bündel schwenkt zur Seite wie eine Tür |
| 20 | Hof 6 Bauen, Test-Kisten Stroh, Holz, Stein und Herstellen-Fenster | Dachenden in Kisten und Herstellen-Fenster suchen. Ein normales Dachende links am unteren Dach setzen, dann am oberen Dach. Mit einem neuen Spielstand und Beruf Holz 2 auch die Liste der Steinmetzbank ansehen | „Dachende Variante 2“ gibt es in keiner Stufe mehr, auch keine leere Zeile an der Steinmetzbank. Das normale Dachende rastet unten und oben ein und lässt sich setzen |
| 21 | Bauvorschau vor der Figur | Figur mit langen Haaren, Wand als Vorschau so drehen, dass der Kopf davor liegt, einmal grün, einmal rot. Dann die Kamera schnell hin und her bewegen | Die Haare sehen aus wie ohne Vorschau, nichts ist abgeschnitten. Bekannt: Bei roter Vorschau bleibt im Standbild ein leichter roter Saum um die Haare, sagen, ob er stört. Die Vorschau zieht beim schnellen Bewegen keine störenden Schlieren (mögliche Kehrseite der Änderung) |
| 22 | Schnellleiste | Mehrere Gegenstände auf die Schnellleiste legen, mit 1–9 durchschalten, nach jedem Wechsel ein paar Sekunden warten. Dann den Gegenstand im aktiven Platz aufbrauchen oder wegziehen | Nur unter dem aktiven Platz steht ein Name, auch nach dem Warten. Leerer Platz: kein Name, auch wenn der Platz gerade erst leer wurde |
| 23 | Prüfpunkt `V2_bauen_P1`, bei Tag und bei Nacht | Bauvorschau ansehen, je erlaubt (grün) und gesperrt (rot): Dach, Brunnen, Holzstall, Wasserspeicher, Kleiderpuppe, Mais-Samen, Stroh-Wand von hinten, ganz nah auf einem belegten Platz. Eine Wand neben einem Fertighaus setzen, ohne das Mausrad zu benutzen | Grün und Rot sind überall gut zu sehen, auch auf der Puppe und von hinten. Blätter erscheinen nicht als volle Farbflächen. Die Vorschau wirft keinen Schatten. Die Wand steht richtig herum. Das alles ist bisher nur aus Dateien abgeleitet, also sagen, was stört |

## Nachtest 03.11.2026

Nur die Punkte, die nach dem ersten Durchgang (Urteile vom 02.11.) geändert wurden. Alles aus `Ash_Test_Kiste_Bau_Holz` in Hof 6 Bauen. Auf der Seite eigene Urteilsknöpfe (Schlüssel n2 … n16), die alten Urteile bleiben.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 2 | Wooden Foundation | Wooden Stairs an das Fundament, zweite Wooden Stairs (auch Wooden Half Stairs) oben an die erste. Über den Übergang laufen, dann die untere zerstören | Rastet oben ein und steigt weiter; kein Hängenbleiben am Übergang; die obere fällt mit |
| 4 | Dach | Wooden Roof Corner Outer an ein Wooden Roof, Wooden Roof Overhang unten an beide Traufen der Ecke. Wooden Triangle Roof an ein Wooden Roof, Mausrad | Überstand rastet unter der Ecke ein (grün); Dreiecksdach zeigt vier Richtungen |
| 5 | Türrahmen | Wooden Door von außen und von innen setzen, Mausrad, Hammer auf Tür, dann auf Rahmen | Rahmen bleibt stehen, nur die Tür wechselt Seite und Öffnungsrichtung; Hammer auf den Rahmen dreht den Rahmen; Wand darauf bleibt |
| 7 | Pfeiler | Wooden Brace an alle vier Seiten oben am Wooden Pillar | Rastet an jeder Seite, zeigt vom Pfeiler weg |
| 8 | Herstellen-Fenster, `Ash_Test_Kiste_Bau_Stroh` | Nach Strohbüschel suchen (frisch geöffnete Karte) | Thatch Clump 1–3 gibt es nicht mehr |
| 13 | Hauptmenü → neues Spiel | Eine Kiste öffnen und etwas herausnehmen, eine zweite (`Ash_Test_Kiste_Plaene`) nicht öffnen, speichern, laden | Geöffnete Kiste hat den Rest von vorher, ungeöffnete füllt sich mit ihrem eigenen Inhalt; alte Spielstände (vor 03.11.) kennen die Liste nicht |
| 15 | Wand mit freier Unterkante | Wooden Wall an die Unterkante einer Wooden Wall | Rastet bündig darunter ein und steht; fällt mit der oberen, wenn sie nicht auf dem Boden steht |
| 16 | Wand, Decke, Rampe | Wooden Ramp (auch halb, doppelt) oben an beide Wandseiten, an alle Seiten von Wooden Ceiling und Wooden Triangle Ceiling, oben an eine Wooden Ramp | Rastet ein, grün, steht ohne Bodenkontakt, oberes Ende bündig |

## Zweiter Nachtest 03.11.2026

Die vier im ersten Nachtest offenen Punkte. Auf der Seite eigene Knöpfe (m7, m15, m16, m4).

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 7 | Pfeiler an Fundament-Ecken | Wooden Brace an allen vier Seiten; zwischen zwei Brace-Spitzen (3 m) Wooden Beam 1 m; 6 m mit Variant 2 und Wooden Beam 2 m; ohne Kopfband Wooden Beam 3 m von Kopf zu Kopf; Balken oben und unter einen Pfeiler; Thatch/Stone Beam 1 m und 2 m, Pfeiler auch waagrecht | Kopfbänder an allen Seiten, Brace 1 m, Variant 2 2 m Reichweite; Balken rasten waagrecht und senkrecht ein und schließen die Lücke; unter dem Pfeiler ins Gelände |
| 15 | Wand am Fundament-Rand | Wooden Wall seitlich neben eine Wand, darunter eine weitere | Seitlich rastet ein (3 cm höher); unter der freien Wand grün, darf ins Gelände; auf dem Fundament bleibt sie rot |
| 16 | Fundament, Decke | Wooden Ramp hinauflaufen; Ramp und Half Ramp auf Foundation und Ceiling (Mausrad), Half Ramp an Ränder | Figur läuft hinauf; auf der Fläche steigt die Rampe zum nächsten Geschoss und dreht in vier Richtungen |
| 4 | Wand, Decke | Wooden Roof Corner Outer und Inner oben an eine Wand und auf eine Decke, Mausrad | rastet ein wie ein Dach, dreht in vier Richtungen |

## Pfosten und Balken 03.11.2026 (ersetzt die Kopfband-Teile von Punkt 7)

S7even nach dem zweiten Nachtest: Kopfbänder (Wooden Brace, Variant 2) und Pillar Variant 2 aller Stufen sind gestrichen; die Zeilen 7 der Nachtests oben entfallen. Knopf q7 auf der Seite.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 7 | Fundament-Ecke | Wooden Pillar, dann Wooden Beam 1/2/3 m und Pillar oben, darunter, an alle vier Seiten des Kopfs, am Balkenende; zwei Pfeiler 3 m mit Wooden Beam 3 m verbinden; Thatch und Stone Pillar mit Beam 1 m und 2 m | An jedem Ende und jeder Seite grün, waagrecht oben bündig mit dem Kopf, darunter ins Gelände; keine Kopfbänder und Pillar Variant 2 mehr in Kisten und Herstellen-Fenster |

## Nachtest Pfosten 03.11.2026 (Knopf r7)

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 7 | Fundament, Wand, Pfeiler | Zwei Balken waagrecht hintereinander, Stoß ansehen; Balken senkrecht auf Fundament-Ecke und beide Wand-Enden, waagrecht auf die Wand; Balken und Pfeiler unten an Fundamentkante und Pfeilerfuß; Stroh und Stein ebenso | Keine Fuge am Stoß (5 cm Überstand, Längen bleiben ganze Meter); auf Fundament und Wand grün; unten waagrecht rastet ein; Wooden Beam 3 m gibt es nicht mehr |

## Nachtest weniger Punkte 03.11.2026 (Knopf s7)

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 7 | Fundament, Wand, Rampe, Spiel auf Englisch | Wooden Beam an die obere Fundamentkante, dann unten und am Boden versuchen; senkrecht an die Wandfläche; zweite Wooden Ramp oben an die erste; Namen ansehen; Stroh, Stein, Pillar ebenso | Nur oben auf der Fläche; an der Wand nur Enden und Mitte; lange Rampe; Pfeiler oben/unten/Kopf, Balken Ende/darunter; „Wooden Beam 1 m“ |

## Nachtest Kopf zu Kopf 03.11.2026 (Knopf t7)

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 7 | Zwei Pfeiler 3 m auseinander | Wooden Pillar waagrecht von Kopf zu Kopf, dann Wooden Beam 2 m + 1 m; an der Fundamentkante waagrecht versuchen; Stroh und Stein ebenso | Pillar und Balken grün; an den Kanten nichts mehr waagrecht, Ecken senkrecht weiter |

## Nachtest 03.11.2026 nachts (Knöpfe u15, u7, u4, u18, u16)

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 15 | Wand | Wooden Beam und Pillar senkrecht an die Wand | nur an den beiden Rändern in der Wandebene |
| 7 | Wand-Oberkante | Wooden Beam 2 m, dann 1 m; oder Pillar | endet genau am anderen Wandende, keine Lücke |
| 4 | zwei Wände nebeneinander | je eine Wooden Roof Corner Outer auf dieselbe Seite | zweite Ecke grün |
| 18 | Decke an der Wand | zweite Wooden Ceiling an den freien Rand | rastet ein, grün bis 2 Felder frei |
| 16 | Fundament-Rand | drei Wooden Ramp hintereinander | zweite geht, dritte rot |

