# Handtest Speicher-Umbau (Charakter und Welt getrennt)

Stand: 10.11.2026. Status: Entwurf, wird nach dem Bau geprüft.

## Vorher einstellen

- Schalter `AshCharakterDateiAn` in `BP_AshGameInstance` auf an. Aus heißt altes Verhalten, dann gilt dieser Test nicht.
- Kein zweiter Rechner (S7even 11.11.): Die Punkte mit Gast laufen auf einem Rechner mit zwei eigenständigen Spiel-Fenstern ohne Steam (siehe Plan Speicher-Umbau, Aufgabe 10). Wo unten „Zwei Rechner“ steht, sind die zwei Fenster gemeint. Punkte, die wirklich zwei Rechner oder zwei Steam-Konten brauchen (7 kopierte Datei auf anderem Rechner, 12 und 13 Welt-Weitergabe), bleiben offen.
- Spielstände vorher sichern. Originale nicht anfassen.
- Testkarte `L_AshTests`: blaues Schild „Speichern“ und Kiste mit Sword und 20 Wood. Laut Plan sind beide erst anzulegen (Aufgabe 10, Schritt 1). Den Hof nennt der Plan nicht.
- Weltwahl und Charakterwahl fehlen noch. Punkte, die sie brauchen, sind mit „geht erst nach dem Hauptmenü-Umbau“ markiert.
- Reise-Stufe 0 und 2 setzt bis dahin das Prüfskript in der Datei. Reise-Stufe 1 ist die Vorgabe.
- Urteile: passt / falsch / später.

## Allein

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| 1 | Hauptmenü, allein | Hauptmenü → Neues Spiel (allein). Sword und 20 Wood aus der Kiste auf `L_AshTests` in den Rucksack legen. Spiel ganz beenden, neu starten, Weiterspielen. | Sword und 20 Wood sind noch da. Gleicher Ort. | passt / falsch / später |
| 2 | Hauptmenü, Laden | Hauptmenü → Laden. Einen alten Spielstand mit dem Eintrag `demo` anklicken. | Der Eintrag wird einmal übernommen. Rucksack und Werte wie im alten Stand, nichts fehlt. | passt / falsch / später |

## Gast

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| 3 | Zwei Rechner, Host-Welt | Host: Koop → Eigene Welt → Start. Gast hat Sword und 20 Wood im Rucksack und tritt über die Steam-Einladung bei. Im „Lager vor dem Aufbruch“ beide „Bereit“, Host „Aufbrechen“. | Gast steht in der Welt. Sword und 20 Wood sind im Rucksack wie vorher. | passt / falsch / später |
| 4 | Gast-Rechner, neue Welt | Gast: Hauptmenü → Neues Spiel (allein). Die Reise-Stufe ist 1. | Sword ist da. 20 Wood fehlen, die liegen in der alten Welt. | passt / falsch / später |
| 5 | Host-Welt, dann neue Welt, dann Host-Welt | Erst in der Host-Welt: Gast am Bett (Bed) auf Hof 13 benutzen. Gast verlässt die Welt. In der neuen Welt von Punkt 4 einen Bogen (Bow) aufheben. Dann wieder in die Host-Welt eintreten. | Sword, Bow und 20 Wood sind im Rucksack. Die Figur erscheint am Bett. | passt / falsch / später |
| 6 | Host-Welt, Rucksack voll | Gast in der neuen Welt den Rucksack mit Ausrüstung vollmachen (Waffen, Rüstung, Werkzeuge, alle Plätze belegt). Dann zurück in die Host-Welt wie in Punkt 5. | Die Ausrüstung bleibt im Rucksack. Die 20 Wood liegen in einem Beutel bei der Figur. Meldung: „Your pack was full. The rest lies in a bag at your feet.“ | passt / falsch / später |
| 7 | Zwei Rechner, gleiche Datei | Die Charakter-Datei des Gasts auf den zweiten Rechner kopieren (Pfad steht nicht in den Unterlagen). Beide Rechner über die Steam-Einladung in die Host-Welt. | Der zweite Beitritt wird abgelehnt: „This character is already in this world.“ Die Verbindung endet nach etwa 5 s. Der erste Gast bleibt in der Welt. | passt / falsch / später |
| 8 | Gast-Rechner, mitten im Spiel | Gast hebt in der Welt einen Gegenstand auf. Gast-Spiel hart beenden (Task-Manager, nicht über das Menü). Neu beitreten. | Rucksack wie vor dem Absturz. Der aufgehobene Gegenstand ist da, nichts ist doppelt. | passt / falsch / später |
| 9 | Gast-Rechner, kaputte Datei | Die Charakter-Datei des Gasts auf einen kurzen Rest kürzen (nur wenige Bytes). Gast tritt bei. | Meldung: „Character file could not be read. It was left untouched.“ Kein neuer Charakter. Die Datei bleibt, wie sie ist. | passt / falsch / später |

Achtung zu Punkt 9: Im Editor hat eine kaputte Datei ohne Kopf schon einmal zum Absturz geführt. Diesen Punkt nur im gepackten Spiel machen.

## Reise-Stufen

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| 10 | Host-Welt, Reise-Stufe 2 | Reise-Stufe der Welt auf 2 setzen (Prüfskript, geht erst nach dem Hauptmenü-Umbau im Menü). Gast mit dem Charakter aus Punkt 3 tritt bei. | Gast startet mit dem Anfangsstand dieser Welt. Sword und 20 Wood fehlen. Die Charakter-Datei des Gasts bleibt unverändert. | passt / falsch / später |
| 11 | Neue Welt des Hosts, Reise-Stufe 0 | Host startet eine neue Welt über Eigene Welt. Reise-Stufe auf 0 setzen (Prüfskript). Gast mit dem Charakter aus Punkt 3 tritt bei. | Sword und 20 Wood sind im Rucksack. | passt / falsch / später |

## Welt und Bauten

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| 12 | Zwei Rechner, Welt-Datei | Host A gibt seine Welt-Datei (Spielstand) an Host B weiter. Pfad steht nicht in den Unterlagen. B startet diese Welt mit seiner eigenen Charakter-Datei. | B spielt mit seinem eigenen Rucksack. Der Charakter von A ist nicht da. | passt / falsch / später |
| 13 | Zwei Rechner, fremde Fahne | B geht zur Fahne von A und versucht dort zu bauen und abzureißen. | B darf an der Fahne von A nicht bauen. Die Erwartung folgt aus der Entscheidung zu den Rechten, steht nicht wörtlich im Plan. Hinweis: geht erst nach Aufgabe 3, Schritt 7. | passt / falsch / später |
| 14 | Host-Welt, eigene Fahne | Host hat vor dem Umbau eine Fahne mit einem Bauteil gesetzt. Nach dem Umbau dort weiterbauen und abreißen. | Bauen und Abreißen klappen wie vorher. Hinweis: Laut Handtest U4b wartet Bauen auf U3b. | passt / falsch / später |

## Sicherung

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| 15 | Pausenmenü | In der Welt P drücken, dann „Create backup“ drücken. | Der Knopf reagiert. Es ist eine Sicherung angelegt. Hinweis: Wie die Sicherungsliste angezeigt wird, steht nicht im Plan. Prüfung nur über die Dateien. | passt / falsch / später |
| 16 | Hauptmenü, Weltwahl | „Welt und Charakter“ wählen und die Sicherung aus Punkt 15 zurückholen. Hinweis: geht erst nach dem Hauptmenü-Umbau. | Welt und Charakter sind wie zur Sicherung. Rucksack, Holz und Standort wie beim Anlegen. | passt / falsch / später |
| 17 | Hauptmenü, Weltwahl | „Nur Welt“ wählen und dieselbe Sicherung zurückholen. Hinweis: geht erst nach dem Hauptmenü-Umbau. | Die Welt ist wie zur Sicherung. Der Charakter bleibt wie vor dem Zurückholen. | passt / falsch / später |

## Pause und Aussehen

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| 18 | Welt, allein | P drücken. Die Spielzeit zweimal im Abstand von 2 s ablesen. | Die Spielzeit steht still. Hinweis: Wie man die Spielzeit abliest, steht nicht in den Unterlagen. | passt / falsch / später |
| 19 | Zwei Rechner | Pausenmenü mit P offen lassen. Gast tritt bei. | Die Spielzeit läuft wieder. Das Menü bleibt offen. | passt / falsch / später |
| 20 | Hauptmenü, Charakterwahl | Zwei Charaktere anlegen. Menüpunkt zum Neuanlegen ist noch nicht benannt. Jedem ein anderes Aussehen geben. Zwischen beiden wechseln und von vorn ein Bild der Figur machen. | Jede Figur hat das Aussehen aus ihrer Datei. Hinweis: geht erst nach dem Hauptmenü-Umbau. | passt / falsch / später |

## Offen vor dem Test

- Spielnamen Sword, Axe, Wood, Bow, Bed, Beutel und Fahne stehen in den Unterlagen nur deutsch oder gar nicht. Gültig machen, bevor getestet wird.
- Die drei Meldungen stehen nur englisch im Plan. Deutsche Fassung fehlt.
- Die Kiste auf der Testkarte enthält nur Schwert und Holz. Der Plan nennt zusätzlich Axt und Bogen.
