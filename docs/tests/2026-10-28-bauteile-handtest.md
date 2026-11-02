# Handtest Bauteile House Forge (Kapitel 6 Bauen)

Stand 28.10.2026, Chat „Bauen“. Gebaut nach [Plan](../superpowers/plans/2026-10-27-bauteile-house-forge.md), Entwurf [hier](../superpowers/specs/2026-10-27-bauteile-house-forge-design.md). Urteile: passt / falsch / später, dazu eine Notiz.

**Vorbereitung:** `L_AshTests_V2` im Editor, Play mit einem Spieler (für Punkt 12 zwei). Die Test-Kisten `Ash_Test_Kiste_Bau_Stroh`, `Ash_Test_Kiste_Bau_Holz`, `Ash_Test_Kiste_Bau_Stein` und `Ash_Test_Kiste_Bau_Stationen` in Hof 6 Bauen enthalten alle Teile je Stufe und die Stationen. Rohstoffe aus den Kisten „Rohstoffe Holz/Stein“ in Hof 5 Herstellen. Beruf Holz 2 für Stein-Teile: Konsole `ke * AshTestBeruf Holz 2`.

| Nr | Ort | So geht's | Erwartet |
|---|---|---|---|
| 1 | Hof 6 Bauen, ebener Boden | Aus Stöcken, Stroh und Fasern **aus der Hand** (Herstellen, ohne Werkbank) Stroh-Fundament, Stroh-Wände, Stroh-Türrahmen, Stroh-Tür und Stroh-Dach herstellen und setzen | Herstellbar ohne Werkbank; Teile rasten im 3-m-Raster ein; Strohhütte sieht gebaut aus |
| 2 | Hof 6 Bauen | An der Werkbank ein Holzhaus mit Obergeschoss: Fundamente, Wände, Decke, Treppe mit Treppengeländer, zweites Geschoss | Holz-Teile nur an der Werkbank, nicht aus der Hand; Decke und Treppe rasten ein; Treppe führt nach oben |
| 3 | Hof 6 Bauen | Mit Beruf Holz 2 an der Werkbank Stein-Teile herstellen und ein Steinhaus beginnen | Stein-Teile erst ab Beruf Holz 2; gleiches Raster wie Holz |
| 4 | Dach eines Hauses | Dach setzen, dann Dachende links und rechts, Dachecke innen/außen, Dachüberstand; auch ein Dreiecksdach probieren | Dachenden und Überstand docken an Dach bzw. Wandoberkante an; Dreiecksdach (vorerst wie ein Dach) – sagen, ob es so taugt |
| 5 | Türrahmen | Tür in den Türrahmen setzen, öffnen und schließen (auch Bogen-Tür) | Tür sitzt in der Öffnung, dreht an der Angel, nicht in der Luft |
| 6 | Fensterwand | Holz-Fensterladen links und rechts an eine Holz-Fensterwand; Stein-Fenster in eine Stein-Fensterwand | Läden sitzen an der Öffnung; an der kleinen Holz-Fensterwand geht nur einer, solange er zu ist (ein offener Laden sperrt den zweiten nicht mehr) |
| 7 | Fundament-Ecken | Pfeiler an die Ecken, Kopfbänder oben an den Pfeiler, Randleisten unten an die Fundamentkante, Balkenrahmen wie eine Wand | Kleinteile docken an; Kopfband-Lage ist noch ungemessen – sagen, ob sie stimmt |
| 8 | beliebig | Strohbüschel frei setzen, mit dem Hammer aufheben und zerstören | frei setzbar; der Hammer trifft das Büschel |
| 9 | ein gesetztes Teil | Mit dem Hammer aufwerten: Stroh-Wand → Holz-Wand → Stein-Wand (Rohstoffe im Inventar) | Modell wechselt, Kosten = Unterschied; „Wand Variante 2“ wird zur normalen Holz-Wand |
| 10 | ein gesetztes Teil | Hammer „Aufheben“ und „Zerstören“, auch an einem aufgewerteten Teil | Aufheben gibt das Teil der aktuellen Stufe zurück, Zerstören die Rohstoffe. Bekannt: Teile, die dabei **mitfallen**, geben nichts zurück |
| 11 | Inventar | Eine Strohhütte (Fundament, 4 Wände, Dach) tragen | Stroh-Wand 1,6 kg, Holz-Wand 3,0 kg, Stein-Wand 4,4 kg; eine Hütte passt ins Inventar |
| 12 | Koop, zwei Spieler | Gast baut Stroh- und Stein-Teile, Host wertet eine Wand auf | Beide sehen dieselben Modelle, auch beim Gast in der Vorschau und nach dem Aufwerten |
| 13 | Hauptmenü → neues Spiel | Mit einem **neuen** Spielstand bauen, speichern, neu laden (nicht mit `Schmide.sav` oder älteren Ständen) | Alle Teile stehen wieder, aufgewertete in ihrer Stufe |
| 14 | Herstellen-Fenster | Die „Variante 2“-Teile (Stroh-Wand, -Dach, -Geländer …) ansehen | Bessere Namen vorschlagen (Notiz) |
| 15 | neben der Figur | Größe und Optik je Stufe; Stroh- und Stein-Teile stehen am Rand etwas über (bis 30 cm, Strohrock bis 60 cm nach unten) | Sieht gewollt aus, nicht falsch |
| 16 | Hang und ebener Boden | Rampe (ganz, halb, doppelt) an ein Fundament setzen | Am Hang passt sie; auf ebenem Boden steckt sie tief im Gelände – sagen, ob Rampen nur am Hang gehen sollen |
| 17 | Herstellen-Fenster | Gruppen durchsehen | Neue Gruppen „Treppen und Rampen“ und „Kleinteile“; Türrahmen und Fensterwände unter „Türen und Fenster“ |
| 18 | Einstellungen → Sprache English | Bauteil-Namen ansehen (nach Editor-Neustart) | „Thatch Wall“, „Wooden Wall“, „Stone Wall“ … |
| 19 | Hof 6 Bauen, Prüfpunkt `V2_bauen_Laeden_P` (fünf Fensterwände, Schild je Wand) | Auf jeden Laden schauen, E drücken, noch einmal E, von außen und von innen. Dann selbst eine Fensterwand bauen, Laden setzen, E. Das Stroh-Fenster offen mit dem Hammer aufwerten, danach E. Zu zweit: Gast drückt E, Wirt schaut zu | Hinweis „[E] Öffnen“ und „[E] Schließen“, jeder Laden schwenkt für sich nach außen und zurück, Ton wie bei der Tür. Nichts geht von selbst auf. Wand und Nachbarteile lassen sich weiter setzen. Beim Aufwerten geht das Fenster zu. Sagen, ob Richtung und Winkel (100 Grad) passen; das Stroh-Bündel schwenkt zur Seite wie eine Tür |
| 20 | Hof 6 Bauen, Test-Kisten Stroh, Holz, Stein und Herstellen-Fenster | Dachenden in Kisten und Herstellen-Fenster suchen. Ein normales Dachende links am unteren Dach setzen, dann am oberen Dach | „Dachende Variante 2“ gibt es in keiner Stufe mehr. Das normale Dachende rastet unten und oben ein und lässt sich setzen |
| 21 | Bauvorschau vor der Figur | Figur mit langen Haaren, Wand als Vorschau so drehen, dass der Kopf davor liegt, einmal grün, einmal rot. Dann die Kamera schnell hin und her bewegen | Die Haare sehen aus wie ohne Vorschau, nichts ist abgeschnitten. Die Vorschau zieht beim schnellen Bewegen keine störenden Schlieren (mögliche Kehrseite der Änderung) |
| 22 | Schnellleiste | Mehrere Gegenstände auf die Schnellleiste legen, mit 1–9 durchschalten, nach jedem Wechsel ein paar Sekunden warten | Nur unter dem aktiven Platz steht ein Name, auch nach dem Warten. Leerer Platz: kein Name |
