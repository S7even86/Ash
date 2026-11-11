# Handtest Menü und Speicher (gemeinsame Liste)

Interaktive Seite (Urteile werden gespeichert): https://claude.ai/artifact/SgTFrrkkXQ5sgTzCgcfkUp

Stand: 11.11.2026. Status: Entwurf, wartet auf S7evens Handtest. Quellen: [Speicher-Handtest](2026-11-10-speicher-umbau-handtest.md), Menü-Seiten laut [Hauptmenü-Übergabe](../analysis/2026-11-11-hauptmenue-uebergabe.md), [Anschluss-Plan](../superpowers/plans/2026-11-11-menue-speicher-anschluss.md). Ein Rechner, kein Steam im Editor.

## Ganz oben: Schalter für den Test einschalten

Der Schalter `AshCharakterDateiAn` steht gespeichert auf **aus** (Entscheidung des Überwachers: bleibt aus bis nach diesem Handtest). Für den Test:
1. Editor öffnen, Content Browser `Ash/Core`, Doppelklick auf `BP_AshGameInstance`.
2. Oben „Class Defaults“ wählen, im Details-Fenster `AshCharakterDateiAn` anhaken.
3. Kompilieren (Compile), aber **nicht speichern** und den Haken nach dem Test wieder lösen (sonst bleibt er an).
4. Spielstände vorher kopieren: `H:\ASH\Saved\SaveGames` als Sicherung wegkopieren.
Urteile je Punkt: **passt / falsch / später**. Aus bleibt das alte Verhalten, dann gelten nur die Punkte 1 bis 8 (Menü).

## A. Hauptmenü (Schalter aus)

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| 1 | Hauptmenü | Spiel starten, Hauptmenü ansehen. | Sechs Einträge: Continue, Worlds, Join Co-op, Characters, Configuration, Quit. Unten rechts der Name des gewählten Charakters. Gesperrtes (z. B. Continue ohne Stand) ist deutlich gedimmt, aber lesbar, auch wenn es gewählt ist. | passt / falsch / später |
| 2 | Continue | Mit vorhandenem Spielstand: Continue ansehen und anklicken. | Unter Continue steht Charakter · Welt · Tag und Uhrzeit. Klick lädt diese Welt. | passt / falsch / später |
| 3 | Worlds | Worlds öffnen, eine Welt anklicken. | Rechts: „<Charakter> left here“, „Last backup“. Ohne Sicherung: „No backup yet.“. Leere Liste: ein Satz. | passt / falsch / später |
| 4 | New World | Worlds → New World. Namen eingeben, „Who may join“ und Reise-Regel wählen, Create. | Welt wird angelegt, Regel und „Who may join“ stehen danach in Worlds. | passt / falsch / später |
| 5 | Backups | Backups öffnen. | Liste der echten Sicherungen mit „Today/Yesterday“ und Uhrzeit, benannte Sicherung hervorgehoben. | passt / falsch / später |
| 6 | Characters | Characters öffnen, zwischen zwei Charakteren wählen (Choose). | Skills („Survivor 1 · Agility 1 · Power 4“), Carries (getragene Rüstung), Spielzeit, letzte Welt. Name unten rechts im Hauptmenü wechselt. Carries zeigt Waffen aus dem Holster noch nicht (offen). | passt / falsch / später |
| 7 | Characters, Löschen | Einen Charakter löschen (Delete, Rückfrage mit Ja). | Er verschwindet aus der Liste; die Datei liegt als `…_DELETED` daneben, nichts ist gelöscht. | passt / falsch / später |
| 8 | Configuration und Pause | Configuration öffnen; im Spiel P drücken. | Keine Tasten-Kästchen und keine Tasten-Hinweise (Tabs E/Q, Esc, Tab); alles per Klick bedienbar, Tastatur geht weiter. | passt / falsch / später |

## B. Lager (Co-op, ein Rechner)

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| 9 | Lager vor dem Aufbruch | Worlds → eigene Welt mit „Who may join: Everyone“ öffnen (Lager). | Die eigene Figur steht ganz (Körper, Füße) und schaut zur Kamera. Band links verdeckt nichts, Namensschild über der Figur. | passt / falsch / später |
| 10 | Lager, Plätze verschieben | (S7even) Plätze auf `L_AshLobby` verschieben, Lager neu öffnen. | Figuren schauen weiter zur Kamera, unabhängig von der Drehung des Platzes. | passt / falsch / später |
| 11 | Lager, Aussehen | Im Lager „Appearance“ wählen, Namen ändern, Done. | Fenster im Goldrahmen, Namensfeld (höchstens 20 Zeichen) vorbelegt mit dem Charakternamen. | passt / falsch / später |
| 12 | Welt ohne Lager | Worlds → Welt mit „Who may join: Nobody“ → Enter. | Direkt ins Spiel, kein Lager. | passt / falsch / später |

## C. Speichern mit Schalter an (Normalspiel)

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| 13 | Hauptmenü, allein | Neue Welt anlegen, Spielen. Sword und 20 Wood in den Rucksack (Kiste auf `L_AshTests`, siehe Offen). Spiel beenden, neu starten, Continue. | Sword und 20 Wood sind noch da, gleicher Ort. | passt / falsch / später |
| 14 | Alter Stand | Worlds: alten Spielstand mit dem Eintrag `demo` wählen. | Eintrag wird vom ersten Charakter übernommen, Rucksack und Werte wie vorher. | passt / falsch / später |
| 15 | Charaktername | Mit Schalter an in die Welt gehen. | Name am Platz-Schild und am Namensschild ist der Charaktername, nicht der Steam-Name. Paket-Stellen (Chat, Spielerliste, Rucksack-Kopf) zeigen noch den Steam-Namen (offen). | passt / falsch / später |
| 16 | Pausenmenü | In der Welt P, „Create backup“. | Sicherung entsteht und erscheint in Backups (Punkt 5). | passt / falsch / später |
| 17 | Backups, Restore | Backups → mittlere Sicherung → Restore (Rückfrage mit Ja), Welt neu laden. | Welt und Charakter wie zur Sicherung. | passt / falsch / später |
| 18 | Join-Warnung | Join Co-op, Welt mit Reise-Regel 1 wählen, mit Charakter mit 20 Wood und 6 Bread. | Warnung nennt „20 Wood“ und „6 Bread“; nach „Join anyway“ bleiben sie zurück. | nicht prüfbar ohne zweiten Rechner |

## D. Nicht prüfbar ohne zweiten Rechner (bleiben offen)

| Nr. | Ort | So geht's | Erwartet | Urteil |
|---|---|---|---|---|
| 19 | Gast tritt bei | Host: Eigene Welt → Aufbrechen. Gast über Steam-Einladung, Rucksack Sword und 20 Wood. | Gast steht in der Welt, Sword und 20 Wood wie vorher. | nicht prüfbar ohne zweiten Rechner |
| 20 | Gast, neue Welt und zurück | Gast in neuer Welt Bow aufheben, dann zurück in die Host-Welt (Bed auf Hof 13). | Sword, Bow und 20 Wood da, Figur am Bett. | nicht prüfbar ohne zweiten Rechner |
| 21 | Gast, voller Rucksack | Rucksack 24 von 24, zurück in die Host-Welt. | Rest liegt im Beutel bei der Figur: „Your pack was full. The rest lies in a bag at your feet.“ | nicht prüfbar ohne zweiten Rechner |
| 22 | Gleiche Datei zweimal | Dieselbe Charakter-Datei auf zweitem Rechner beitreten. | Abgelehnt: „This character is already in this world.“ | nicht prüfbar ohne zweiten Rechner |
| 23 | Gast stürzt ab | Gast-Spiel hart beenden, neu beitreten. | Rucksack wie vor dem Absturz, nichts doppelt. | nicht prüfbar ohne zweiten Rechner |
| 24 | Welt weitergeben | Welt-Datei von Host A an Host B. | B spielt mit eigenem Rucksack. | nicht prüfbar ohne zweiten Rechner |
| 25 | Fremde Fahne | B baut an der Fahne von A. | Bauen nicht erlaubt. | nicht prüfbar ohne zweiten Rechner |
| 26 | Join Co-op mit Steam | Offene Welt eines Freundes in der Liste. | Zeile zeigt Namen und Regel des Hosts; Klick fragt vor dem Beitritt. | nicht prüfbar ohne zweiten Rechner |
| 27 | Continue Fremdwelt | Letzte Welt war die eines Freundes. | Continue ist gedimmt „<Name> is offline“, Klick führt nach Worlds. | nicht prüfbar ohne zweiten Rechner |

| 28 | Lobby-Kulisse und Feuer | Spiel starten, Worlds, Welt mit Lager öffnen. | Lager bei Feuer, Flamme brennt auf dem Holz, Bild scharf (keine Tiefenunschärfe), Kamera schaut auf die vier Plätze. | offen |
| 29 | Figuren im Lager | Lager mit mehreren Spielern. | Jede Figur steht aufrecht, ganz, schaut zur Kamera, Füße am Boden, Schilder überdecken sich nicht. | offen (im Test mit vier Figuren belegt) |
| 30 | Aussehen aus Characters | Characters → Appearance. | Kamera fährt zum Editor-Platz, Figur ganz und scharf von vorn, Face/Full, ‹ › ändert die Figur, Back (mit Rückfrage) und Done führen zurück nach Characters. | offen |
| 31 | New Character | Characters → New Character, Namen tippen, Done. | Neuer Charakter steht in der Liste und ist gewählt; Back lässt den alten gewählt. | offen |
| 32 | Aussehen aus dem Lager | Lager → Appearance. | Gleiche Ansicht, Back/Done führen ins Lager-Band zurück. | offen |
| 33 | Erster Start | Ohne Charakter (Schalter AshCharakterDateiAn an), Hauptmenü → Worlds. | Zuerst das Aussehen-Fenster, nach Done öffnet Worlds. | offen (Schalter bleibt aus bis nach dem Handtest) |
| 34 | Charaktername im Spiel | Schalter an, Lager/Team-Liste. | Charaktername statt Steam-Name. | nicht gebaut (Paket-Stellen offen) |

## Offen vor dem Test
- Testkarte `L_AshTests`: blaues Schild „Speichern“ mit Prüfpunkt und Kiste mit Sword und 20 Wood sind noch nicht gebaut (Anschluss-Plan Aufgabe 6 Schritt 4). Bis dahin Sword und 20 Wood anders in den Rucksack legen.
- Kaputte Charakter-Datei (Punkt 9 des alten Entwurfs) nur im gepackten Spiel testen, im Editor Absturzgefahr.
