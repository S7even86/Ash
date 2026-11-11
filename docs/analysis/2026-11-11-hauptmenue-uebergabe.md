# Übergabe Hauptmenü-Umbau (11.11.2026, nach Aufgabe 3)

## Worum es geht
Neues Hauptmenü nach [Plan](../superpowers/plans/2026-11-10-hauptmenue-umbau.md) und [Entwurf](../superpowers/specs/2026-11-10-hauptmenue-ablauf-design.md). Bau in `H:\ASH`, Skripte in `G:\Game\Tools`.

## Stand
- Aufgabe 1 fertig (Texte `hm.*` in ST_AshUI 2504 Einträge, `BFL_AshMenuDaten` mit Platzhaltern, `hm_pruefung.py basis` 9/9).
- Aufgabe 2 fertig: `WBP_AshWorlds` (Listen-Seite, `hm_pruefung.py worlds` 13/13, Bilder in `H:/ASH/Saved/qa/hm/`). Enter nutzt echte Spielstände nur, wenn der Schlüssel existiert; Platzhalter-Welten tun nichts.
- Aufgabe 3 Teil: Band mit sechs Einträgen, `ContinueZeile`, Name unten rechts, kleine Schriften. Bild 1920 ok. Offen: Klickprüfung aller Einträge, Eintrag Characters ruft noch eine Platzhalter-Zeile (wird `CharactersAuf`, sobald `WBP_AshCharacters` existiert: `hm_menue.py band` neu laufen lassen).
- Git: H:\ASH `915f24f`, `9d21c70`; Tag `vor-hauptmenue-umbau`.

## Was der nächste Chat zuerst tut
1. Plan, Entwurf, diese Datei lesen. Bilder-Seite: https://claude.ai/artifact/EtP9YwMNVjNA4UZmRDVn6V (mit dem Artifact-Werkzeug lesen).
2. Aufgabe 4 (New World), 5 (Backups), 6 (Join Co-op), 7 (Characters), 9a, 8, 9, 10.
3. Bausteine: `Tools/hm_bausteine.py` (`listen_seite`, `listen_logik`, `zeilen_widget`, `zeilen_logik`), Muster siehe Worlds-Abschnitt in `Tools/hm_menue.py`. Backups und Characters sind dieselbe Listen-Seite mit anderen Daten.

## Werkzeuge
- `Tools/hm_ue.sh "<skript> <args>" [timeout] [versuche]` führt Editor-Skripte mit Wiederholung aus (anderer Chat im Play).
- `Tools/hm_play.sh [timeout] [zeilen] [wartesekunden]` + Plan `H:/ASH/Saved/qa/hm/plan.json` (Schritte siehe Kopf von `Tools/hm_play.py`): startet Play schwebend (StartPIE), macht Bilder (`pie_fenster_bild.ps1`), liest Texte/Lagen, stellt Spielstände beiseite und danach per Prüfsumme zurück.
- `hm_menue.py` Abschnitte: `st`, `bfl`, `worlds_designer`, `worlds_logik`, `main_auf <Funktion>=<Seite>`, `band`, `dsl_lesen`, `dsl_pruefen`, `graph_weg`.

## Regeln und Fallen (neu gelernt)
- Funktionen eigener Seiten immer eindeutig benennen (`Hm…`): `CallFunction|Name` bindet sonst an gleichnamige Funktionen fremder Widgets (SaveWindow, MainMenu). Nach jedem Schreiben `dsl_pruefen`.
- Erst alle Funktionen leer anlegen, dann Rümpfe schreiben; vorher EventGraph/OnKeyDown leeren. Funktionsname darf nicht gleich einem Widget-Namen sein.
- DSL schreibt keine Listen-Rückgaben: Datensätze als Zeichenketten (`;` Felder, `~` Datensätze).
- BFL-Funktionen sind unrein: Aufrufe nur in der DSL (bind), nicht als lose Knoten.
- Play: der Editor spielt in der Ansicht, wenn nicht über `StartPIE` mit `PlayMode_InEditorFloating` gestartet wird; Fenster heißt „NetMode: Server 0“. Ein anderer Chat („Eyelashes“) spielt zeitweise im selben Editor; `ash_pie.lock` älter als 15 Minuten gilt als verwaist.
- Python kann Array-Variablen nicht setzen: Test-Funktion `HmTest` an der Seite.

## Offene Fragen an S7even
Keine.


## Nachtrag (11.11., nach Aufgabe 5, Bau-Chat 2)
**Stand:** Aufgabe 3 fertig (Korrekturen Continue/Goldlinie/Zeilenrand, Klick je Eintrag im Play geprüft), Aufgabe 4 (`WBP_AshNewWorld`, Prüfung `hm_pruefung.py neuewelt` 12/12) und 5 (`WBP_AshBackups`, `WBP_AshBackupRow`, `hm_pruefung.py backups` 12/12) fertig. H:\ASH: `ecafe4f`, `deef621`, `aecfa7d`; G:\Game: `b3b3e18`, `38638b4`, `3bcaf21`.

**Offen, in dieser Reihenfolge:** Aufgabe 6 Join Co-op, 7 Characters, 9a Lager-Gerüst (dann halten, S7even dekoriert), 8, 9, 10.

**Neue Bausteine und Fallen (für den nächsten Chat):**
- `Tools/hm_frei.sh` prüft vor jedem Skript, ob im Editor Play läuft (aus dem Log); `hm_play.sh <timeout> <zeilen> <wartesekunden>`: dritter Wert wartet auf die Sperre des anderen Chats (420 reicht).
- Neue Play-Schritte in `hm_play.py`: `vis`, `zeilen`, `settext`, `saves`. Prüf-Fälle lesen die HM-PLAY-Zeilen des letzten Laufs (`play_zeilen()` in `hm_pruefung.py`), also je Fall unmittelbar nach dem passenden Lauf prüfen.
- **Rundkasten-Rand folgt `RenderOpacity` nicht:** Ein Image mit ROUNDED_BOX und Rand zeigt den Rand auch bei Deckkraft 0. Darum wird `GrundWahl` in den Listen-Zeilen eingeklappt, wenn nicht gewählt (`row_zustand_code`, `row_tick_code` in `hm_bausteine.py`).
- **Cast in der DSL:** Das Ergebnis ist nur unter dem Pin-Namen erreichbar (`_assav_server_data`, `_aswbp_…`), nicht unter einem selbst gewählten `bind`-Namen; Cast ohne `bind` als Anweisung schreiben, innerhalb `(:then …)` den Pin-Namen benutzen. `Widget|SetText(TextBox)` für EditableTextBox. `
` in Python-Heredocs wird zum echten Zeilenumbruch: `chr(10)` nehmen oder die Datei mit dem Write-Werkzeug schreiben.
- **Unterseiten:** Listen-Seiten (Worlds, Backups, …) bekommen `Unter`/`Ueberdeckt`; wer eine Unterseite öffnet, setzt die Seite auf `RenderOpacity 0` und `Ueberdeckt`, der Tick holt sie zurück und ruft `HmNeuLaden`. Sonst schimmert die Seite unter der neuen durch und beide kämpfen um den Tastaturfokus.
- Worlds-Daten (`HmDaten`) kommen jetzt aus den echten Spielständen (Schlüssel, Name, `AshTag`, `AshUhrzeit`, `AshReiseStufe`), ohne Spielstand aus `BFL_AshMenuDaten.Welten()` (Platzhalter).
- **Bekannte Lücken:** „Who may join“ hat in der Welt-Datei kein Feld (wird beim Anlegen nicht gespeichert, Worlds zeigt „Friends“). Backups zeigt Platzhalter-Sicherungen; echte Liste = `SAV_ServerData.AshSicherungen` (Map, Einträge `Kürzel|Unix-Zeit|Name|Nr|CharId`), Zurückholen ruft `AC_AshCharakterClient.SicherungZurueckholen(Welt, Kürzel)` (im Menü nicht geprüft). Settings in Worlds öffnet New World im Änderungs-Modus, Speichern nicht im Play geprüft.
- **Aufgabe 6 (Vorarbeit, nichts gebaut):** `WBP_AshCoop` hat keine Zeilen-Auswahl (jede `WBP_AshWorldRow` hat ihren eigenen Beitreten-Knopf, Klick = `JoinToSession(Ergebnis)`), das rechte Fenster ist „Eröffnen“ (`EigeneRahmen`). Für „Join“ rechts braucht es eine Auswahl (Zeilen-Klick merken), ein Detail-Widget im rechten Rahmen und eine Rückfrage (Muster `FrageRahmen` aus `listen_seite`). Die Reise-Regel soll als Sitzungs-Eigenschaft `AshReise` beim Start der Sitzung gesetzt und in der Zeile über `EigenschaftW(Sitzung, "AshReise")` gelesen werden (die Zeile baut ihren Text in `Setzen`; ein Aufruf in `EventConstruct` reicht, ohne `Setzen` neu zu schreiben). Ohne zweiten Spieler ist nur die Warn-Rückfrage mit festem Text prüfbar.

**Empfehlung:** frischer Chat ab Aufgabe 6 (dieser Chat ist lang).


## Nachtrag 2 (11.11., Bau-Chat 3, nach Aufgabe 7 und Gerüst 9a)
**Stand:** Aufgabe 6 (Join Co-op, `hm_pruefung.py coop` 19/19), 7 (Characters, `characters` 22/22) fertig bzw. mit benannten Resten, 9a-Gerüst steht und hält. H:\ASH `a838992`, `b05f9fd` (+ Karte `L_AshLobby`, Commit „Gerüst“); G:\Game `2b85c193d`, `5068a390b`.
**Offen, in dieser Reihenfolge:** S7even dekoriert `L_AshLobby` (§ 64 in `docs/anleitungen/editor-einstellungen.md`), sagt „Lager fertig“ → Belichtung, Kameras, Bilder, Prüfung `lager`, Commit 9a; dann 8 (Appearance auf dem Editor-Platz), 9, 10.

**Neue Skripte:** `hm_coop.py`, `hm_coop2.py`, `hm_coop3.py` (Aufgabe 6; Abschnitte `coop_bfl`, `coop_zeile`, `coop_seite`, `coop_logik`, `coop_events`, `coop_korr`, `coop_host`, `coop_code`), `hm_chars.py` (Aufgabe 7), `hm_lager.py` (9a: `lesen`, `info`, `geruest`, `pruefe`). `hm_play.py` kann jetzt Dateien vor dem Start anlegen (`vorher`), Prüfsummen lesen (`dateien`) und die Ansicht des Spielers ausgeben (`ansicht`).

**Entscheidungen und Fallen (neu):**
- **Reise-Stufen** zählten im Menü anders als im Speicher-Umbau. Jetzt überall 0 alles, 1 Ausrüstung und Können (Voreinstellung), 2 nur Welt-Charaktere.
- **`listen_logik(nur=…)` leerte EventGraph, OnKeyDown und OnMouseButtonDown, ohne sie neu zu schreiben.** Behoben (nur noch ohne `nur`). Wer ältere Läufe mit `nur` gemacht hat: Seite per Vollauf neu schreiben (Worlds und Characters waren betroffen und sind repariert). Außerdem lässt der Schreiber eine Funktion **leer**, wenn sie eine noch fehlende Funktion aufruft: Reihenfolge der Abschnitte beachten, Inhalt prüfen (`chars_logik` tut es).
- **Vollauf speichert nicht von selbst:** `listen_logik` hängt die Seite nicht an `meine`; danach `hm_menue.py speichere <Name>` (neu).
- **Koop-Seite:** Die alten Knöpfe „Spielstand wählen“ und „Freunde einladen“ sind jetzt „Back“ und „Join anyway“ der Rückfrage (Widget-Namen `KnopfStand`, `KnopfEinladen` blieben, Ereignisse zeigen auf `HmNein`, `HmGehe`); „Join as“ ist `KnopfStart`. Dadurch kein Eingriff in den EventGraph außer drei umgehängten Aufrufen und `JoinToSession` → `HmCodeGefunden` (Code-Beitritt läuft über dieselbe Warnung). Host: Worlds-Enter ruft `HmSitzungStart` an der Koop-Seite, `LagerAuf` schreibt `AshReise` in die Sitzung.
- **Characters:** gewählter Charakter kommt aus `SAVE_LocalData` (`AshCurrentCharacter`, Name über `AshCharacters`); `BFL_AshMenuDaten.AktuellerCharakter` liest die Datei, `ContinueZeile` nimmt den Namen. Choose schreibt in das Spielinstanz-Objekt und speichert (`HmAktualisieren` am Hauptmenü). Delete: `CHAR_<Id>[_Host]_DELETED` zuerst schreiben, dann das Original entfernen (md5 gleich geprüft). Ohne echte Charaktere zeigen die Seiten die Platzhalter Runa und Halvar.
- **SaveGame-Eigenschaften** sind aus Python nicht setzbar: Testdateien über `AC_AshCharakterClient.TestDateiSchreiben`, Optionen im Spiel über `HmTestOptionen` der Seite Characters.
- **Karten-Skripte:** vor Änderungen an vorhandenen Actors `actor.modify()`, sonst speichert `save_current_level()` nichts (und `hm_play.py` lädt die Karte neu und verwirft die Änderung). Bodenstrahl: Pods übergehen (ihre Mausfläche trifft den Strahl). Unreal-Yaw plus = nach rechts.
- Die Lager-Kamera ist `CameraActor` (Sichtfeld 40); `CameraActor2` ist unbenutzt.

**Löschliste für S7even (Ende):** `WBP_AshSaveWindow`, ausgeblendeter Teil „Eröffnen“ in `WBP_AshCoop` (Weltname, Passwort, Code-Anzeige, Zeilen), ausgeblendeter Lager-Eintrag Appearance (nach Aufgabe 8), die ausgeblendeten Lichter und der alte Himmel auf `L_AshLobby` (`Light Source2`, `SkyLight`, `BP_Sky_Sphere_Modulated`, `VolumetricCloud`), die vielen Ordner `H:\ASH\Saved\SaveGames_hm_lauf_*` (Reste der Prüfläufe, nur Testdateien).

**Nicht belegt / Teil:** Join Co-op ohne zweiten Rechner und ohne Steam (feste Testsätze, `Setzen(Sitzung)` nie mit echter Sitzung gelaufen); Hoch/Runter wählt in der Koop-Liste nichts (nur Maus); Characters: Bild ist Platzhalter, New Character und Appearance folgen mit 8; Spielstunden/Welt/Können/Trägt echter Charaktere stehen als „—“.


## Nachtrag 3 (11.11., Bau-Chat 3, Korrektur-Durchgang und Folgeauftrag)
**Erledigt (Prüf-Bilder `korr_*_1280.png`):** Mängel 1, 2, 4, 5 aus der Bildprüfung: New World zeigt bei „World name“ Überschrift und Erklärung (`hm.nw.name_desc`); der Hauptknopf ist auf allen Seiten (New World, Worlds, Backups, Characters, Join) ohne Auswahl sichtbar, gedimmt und lesbar (Helfer `GESPERRT`/`FREI` in `hm_bausteine.py`); Join zeigt ohne Auswahl nur den Satz rechts (veraltete Auswahl wird verworfen, `HmPruefeWahl`).
**Offen (Reihenfolge):**
1. **Mangel 3:** Die Meldungen im EventGraph von `WBP_AshCoop` (Suche, Freunde, Code, Texte „Keine offene Welt gefunden. Mit R neu suchen.“, „Offene Welten ohne Passwort …“, „Freunde, die Ash spielen …“) sind feste deutsche Texte und nennen Tasten. Auf `ST_AshUI` umstellen (Englisch zuerst, ohne Tasten-Hinweis, Schlüssel `hm.c.*`), vermutlich per Knoten-Eingriff (`set_pin_value` mit `LOCTABLE(...)`) oder die drei Ereignisse neu schreiben. Auch die Zeilen „Searching for open worlds …“ prüfen.
2. 9a-Rest ohne S7even (er ist nur am Handy): Belichtung und Kameras nachrichten mit der vorhandenen Kulisse, Bilder, Prüfung `lager`; „Dekorieren durch S7even“ bleibt offener Punkt im Plan und in STAND. Prüfungen mit geladener Figur warten auf die Speicher-Behebung (`LoadPlayer`).
3. Aufgaben 8, 9 des Hauptmenü-Plans.
4. **Neuer Plan `docs/superpowers/plans/2026-11-11-menue-speicher-anschluss.md`** (ganz lesen; „Aufteilung auf die zwei Bau-Chats“, „Schnittstelle“): mein Teil Aufgabe 2 Schritt 1, 3, 4 · 3 Schritt 1–5 · 4 · 5 Schritt 2, 3 · 6 Schritt 4 · 7. Speicher-Dateien nur mit den Namen aus „Schnittstelle“ aufrufen, Wünsche dort eintragen. Beim Charakterwechsel `AussehenHolen()` rufen (Choose in Characters). Hauptmenü-Aufgabe 10 rückt hinter den Anschluss.


## Nachtrag 4 (11.11. 17:15, Bau-Chat 3)
**Erledigt:** Mangel 3 (alle Koop-Meldungen im EventGraph über `ST_AshUI`, Abschnitt `coop_texte`; Beleg: Play zeigt „Searching for open worlds …“, „Steam not connected. Your friends appear here …“, kein Tasten-Hinweis; neuer Schlüssel `hm.c.no_worlds`). 9a: Lager-Kamera auf 19 m Abstand, alle vier Plätze bei 1280 und 1920 ganz im Bild, rechts vom Band (`lager_geruest_1920.png`, `lager_geruest_1280.png`, ein Spieler). Commits H:\ASH und G:\Game je „Hauptmenü: Koop-Meldungen …“ und „… 9a: Kamera …“.
**Nächster Schritt: Aufgabe 8, nicht begonnen, weil ein Entwurfspunkt fehlt:** `BP_LobbyPod` wird vom Lager über `GetAllActorsOfClass` als Spielerplatz gezählt (`BPC_LobbyComponent`, `W_LobbyMenu`). Ein fünfter Pod am Editor-Platz würde dort als Platz erscheinen. Der Editor-Platz braucht deshalb eine **eigene Figur** (Actor mit Skelettmeshes und `AC_AshFigur`, kein `BP_LobbyPod`) oder eine Klasse, die der Lager-Zählung entgeht. Dazu: `FensterPod`/`FensterFigur` in `Tools/u5_u6_05_fenster.py` bekommen eine zweite Quelle; Kamerafahrt zu `Kamera_Editor_Ganz`/`Kamera_Editor_Gesicht` (Fahrt 0,6 s); Fenster in den Goldrahmen; Namensfeld; Eintrag Appearance im Lager-Band ausblenden. Prüfungen mit geladener Figur warten auf die Speicher-Behebung (`LoadPlayer`). Danach 9, Anschluss-Plan (Menü-Teil), 10.

**Nachtrag 4b (17:15):** Anschluss-Plan Aufgabe 3, Join-Warnung: `BFL_AshMenuDaten.Beitritt(Regel)` liest jetzt den gewählten Charakter (`SAVE_LocalData` → `CHAR_<Id>[_Host]`) und ruft `BFL_AshReise.BleibtZurueck(PlayerData, Stufe)`; Welt = `LetzteWelt` (Slot-Name, noch kein Anzeigename; leer = „—“); ohne echten Charakter bleibt der Platzhalter (`BeitrittPlatzhalter`). Beleg: Play mit `CHAR_T1_Host` (leerer Beutel) zeigt „Nothing stays behind“, ohne Warnung. Mit gefülltem Beutel noch nicht geprüft. Offen aus dem Anschluss-Plan (Menü-Teil): Aufgabe 2 Schritt 1/3/4 (Characters: Stunden, Welt, Können aus den Dateien; Choose ruft `AussehenHolen()`), 3 (Worlds/New World: `AshWerDarf`, Anzeigename der Welt), 4 (Backups über `SicherungenLesen`/`SicherungZurueckholen`), 5, 6 Schritt 4, 7. Aufgabe 8 (a), (b), (d) warten auf S7evens Ja zur Datei `BP_AshEditorFigur`; (c) und (e) ohne neue Datei noch nicht gebaut; Bilder mit 2 und 4 Spielern für 9a nicht gemacht.


## Nachtrag 5 (11.11. abends, Bau-Chat 4)
**Fertig mit Beleg:** 9a-Rest: Bilder mit 2 und 4 belegten Plätzen (Play-Schritt `pods` in `hm_play.py`, ruft `Load Pod` am `BP_LobbyPod`; Zusatz-Figuren erscheinen ohne Spielerdaten nur als Köpfe), `lager_2_1920.png`, `lager_4_1920.png`, `lager_4_1280.png`: kein Schild überdeckt ein anderes, Band verdeckt nichts. G:\Game `8806dfd8d`. Aufgabe 8 (c): `WBP_AshCharacterPick` im Goldrahmen, `NameFeld` (20 Zeichen, vorbelegt mit gewähltem Charakter, sonst Steam-Name), Play: „Testa“, Kürzung geprüft, `aussehen_1920.png`. H:\ASH `c5f8565`, G:\Game `3ffb45a68` (`Tools/hm_aussehen.py`; der Generator `u5_u6_05_fenster.py` ruft jetzt `HmNameSetzen` im EventGraph; Vergleich der DSL vorher/nachher: nur diese Zeile, sonst nur Normalize2D-Toleranz 0.0001).
**Teil, nicht committet:** (e) Lager-Band auf fünf Einträge (`hm_menue.py aus_lager`, L4 = Back, L5 = Appearance eingeklappt) ist in `WBP_AshLager.uasset` gespeichert (H:\ASH, nicht committet), aber im Play NICHT geprüft.
**STOPP:** Beim Play-Lauf zur Prüfung von (e) (17:31 UTC) hängt der Editor (`Responding=False`, Log endet nach „StartPIE floating: ok“, CrashReportClientEditor läuft, kein Absturzordner, nach über 10 Minuten unverändert). Vorherige Läufe am selben Tag liefen. Ursache unbekannt (Lager-Änderung oder Grafik wie am Vormittag 15:56). Nicht umgangen, Editor nicht beendet. Wer weitermacht: Editor prüfen/neu starten (nachts `Tools/nachtwache_editor.ps1`), dann `aus_lager` mit `lager_5_eintraege`-Lauf prüfen, sonst `WBP_AshLager.uasset` per `git diff`/Rückgriff auf HEAD verwerfen. `ash_pie.lock` ist entfernt, Spielstände per Prüfsumme zurück.
**Warnung:** Ohne `BP_AshEditorFigur` (8a, b, d) führt nach (e) kein Weg mehr zum Aussehen-Fenster.
**Nicht begonnen:** Aufgabe 9, Anschluss-Plan (Menü-Teil), Aufgabe 10.


## Nachtrag 6 (11.11. abends, Bau-Chat 5)
**Punkt 2 fertig:** Editor lief wieder (Start 17:46 UTC). Lager-Band auf sechs Einträge, Appearance sichtbar (neuer Abschnitt `hm_menue.py aus_lager6` in `hm_aussehen.py`, kehrt `aus_lager` um). Play-Lauf lief ohne Hänger, Prüfsummen 0, Bild `lager_5_eintraege_1920.png` (sechs Einträge, Appearance gewählt). Der frühere Hänger war also nicht reproduzierbar (Ursache weiter unbekannt). H:\ASH: Commit „Lager-Band wieder sechs Einträge“.
**Halbkreis (Zusatz des Überwachers) fertig:** `hm_lager.py halbkreis` (Konstante `HALBKREIS`, Suche mit Sichtstrahlen gegen alle sichtbaren Kulissen-Teile, Skript im Chat). Plätze jetzt auf der Kamera-Seite des Feuers (links, links-mitte, rechts-mitte, rechts), Figuren zum Feuer gedreht, Fels, Holzstapel, Kisten, Rucksack nicht dazwischen. Bilder `lager_halbkreis_1920.png`, `lager_halbkreis_1280.png` (Runa = eigene Figur, Füße sichtbar, kein Schild überdeckt ein anderes). Hinweis: Zusatz-Figuren sind im Test nur Köpfe (keine Spielerdaten), darum sieht Halvar vor dem Felsen „aufgesetzt“ aus, obwohl der Fels weiter hinten liegt (Kamera schaut von Norden, Fels liegt südwestlich vom Feuer). Der Linkeste (Mika) steht eng an einem Baumstamm/Hauswand links: bei echter Figur prüfen. Der Halbkreis ist zur Kamera hin geschlossen statt offen, weil die offene Gegenseite von Fels, Kisten und Waffenständern verstellt ist (Kulisse nicht angefasst).

## Nachtrag 7 (11.11. abends, Bau-Chat 5, nach Lager-Lauf)
**Fertig mit Beleg:** Aufgabe 9 Schritt 2 und 3 (Lager nur bei offener Welt: `AshWerDarf` in Welt-Datei, Play Nobody → direkt `servertravel`, Everyone → Lager; Zurück-Kette `hm_pruefung.py zurueck` 6/6, Coop hat `HmZurueck`). Anschluss: Characters mit Spielzeit und letzter Welt (HmTestChar, Play: „Level 1 · 14 h played“, „Last in Solo Test“), Choose ruft `AussehenHolen` (wenn Komponente da), Appearance/New Character gedimmt (`characters` 22/22); Backups echt (BFL `SicherungText`, `SicherungUhr`, `CharName`; Seite `HmRoh`, `HmEintrag`, `HmDaten`; `backups_echt` 9/9, Restore: Welt-Datei byte-gleich mit Sicherungs-Platz); Koop-Zeile liest `AshStufe`.
**Offen:** Aufgabe 9 Schritt 1 (erster Start, wartet auf Editor-Figur), Anschluss 2 „Können/Trägt“, 3 Schritt 1 („Zuletzt gesichert“, „Hier zurückgelassen“), 5 Schritt 2 und 3, Aufgabe 10 ganz (nicht begonnen, siehe Bericht), Prüfung `ash_fenster_pruefung.py` nicht gelaufen.
**Neue Skript-Abschnitte:** `hm_menue.py` `coop_zurueck`, `bk_bfl`, `bk_daten`, `bk_testsich`, `coop_zeile_stufe`, `aus_lager6`; `hm_lager.py` `umfeld`, `halbkreis`; `hm_play.py` Schritte `anzahl`, `testchar`, `testsich`, `weltdateien`. Test-Helfer (Löschliste): `HmTestChar` (Characters), `HmTestSich` (Backups), Dateien `Tools/hm_probe_*.py`.
**Lehre:** `python` ohne Pfad im Git Bash hängt (Store-Stub), auch als `python - ... || true`: immer den Engine-Python oder das Edit-Werkzeug nehmen. Zusatz-Figuren im Lager-Test sind nur Köpfe, das täuscht bei der Beurteilung von Verdeckung.


## Nachtrag 8 (11.11. abends, Bau-Chat 6: Anschluss Punkte 1 bis 3)
**Fertig mit Beleg (H:\ASH `57db900`, `fc13d90`, `ff4197f`, `BFL AnzeigeName` Commit danach):**
- Continue: `SAV_Options.AshLetzteWelt`/`AshLetzteWeltHost`; Enter (Worlds `HmAktion`) und Join (`HmGehe`) rufen `HmMerken`; `HmInfo` am Hauptmenue nimmt die Welt aus den Optionen. Play: "Runa · Solo Start · Day 1, 0:00"; Host gesetzt: "Mara is offline", Klick fuehrt nach Worlds. Bilder `continue_eigene_1920.png`, `continue_fremd_1920.png`. Nicht pruefbar: echte Erreichbarkeit (Freundes-Welten gelten immer als nicht erreichbar).
- Worlds: "<Charakter> left here" (Park-Platz, sonst Welt-Eintrag) und "Last backup"; Leer-Saetze "nothing" / "No backup yet." Play: "Testa left here: 20 Wood, 6 Bread", "Today 18:54". Bild `worlds_links_1920_ok.png`.
- Characters: Skills ("Survivor 1 · Agility 1 · Power 4") und Carries ("Sword, Stone Hatchet"), Leer-Saetze. Bild `characters_werte_1920.png`.
- Neue Skript-Datei `Tools/hm_anschluss.py` (Abschnitte `as_*`). Falle: Lesen und Zurueckschreiben fertiger DSL scheitert bei `|BPI_`-Aufrufen und Break/Make: Funktionen immer aus dem Generator neu schreiben (`W_AKTION`, `CP_GEHE`), nie aus `read_graph_dsl`. BFL-Aufrufe in BFL brauchen `0` vorn und muessen vor `return` gebunden werden.
**Offen:** Punkt 4 (Hook in `BFL_OnlineSystem.GetPlayerName`: drei Return-Knoten, mit `AnzeigeName(Standard, Controller)` knotengenau umhaengen; Helfer sind gebaut), 5 bis 8, Lager-Mangel (nur Kopf, Rueckenansicht). Keine Karte geaendert, `get_dirty_map_packages` leer, `L_AshLobby` unveraendert.


## Nachtrag 9 (11.11. abends, Bau-Helfer, Karten-Regel und Lager-Mängel)
**Neue Regel (S7even):** `L_AshLobby` baut S7even selbst; Karten nie ändern oder speichern, vor jedem Kartenwechsel `get_dirty_map_packages()` prüfen. Eingebaut in `Tools/hm_play.py` (geladene Karte nicht neu laden, ungespeicherte Karte = Abbruch) und `Tools/speicher_umbau/normalspiel.py`. Die übrigen Karten ladenden Skripte unter `Tools/speicher_umbau` (alterstand, aussehen, beitritt, beitritt_aus, letztewelt, lvl1, lvl2, parken_cases2, parken_run) haben die Prüfung noch NICHT: offen.
**Fertig mit Beleg:**
- A Lager: Figuren zeigen immer den ganzen Körper und schauen zur Kamera. Ursache: der Körper kommt im Paket-`BP_LobbyPod` nur aus `ApplyArmor` (über `LoadPlayerData`); ohne Spielerdaten (Zusatz-Figuren im Test, vermutlich auch echte Mitspieler ohne Daten) blieb nur das Gesicht `SK_M_Face_01`. Lösung ohne Paket-Eingriff: Funktion `AC_AshFigur.KoerperSichern` (Tick, hinter `FigurAugenBegrenzen`); sie tut nur am `BP_LobbyPod`: belegt und kein Rumpf, dann `ApplyArmor` mit leerer Rüstung (Standard-Kleidung); Gier zur Kamera (`FindLookAtRotation` Platz zu Kamera, +180 weil das Modell nach hinten schaut). Skript `Tools/hm_lagerfigur.py bauen`. Bild `H:/ASH/Saved/qa/hm/lager_ganz_vorn_1920.png` (vier Figuren, ganz, von vorn), Play-Schritt `podinfo` zeigt je Platz die Körperteile. H:\ASH `f6b9132`, `103f463`.
- B Continue gedimmt auch gewählt (`WBP_AshMenuItem.Anwenden`: Gold 45 %, Raute/Linie 40 %): Bild `continue_gedimmt_ok_1920.png`. `hm_dimmen.py`. Falle: `Zustand` im Menü-Eintrag ist die Version mit `SetGrund` und `Anwenden` aus `u4b_menue.py` Zeile 998, nicht die ältere bei Zeile 623.
- E (Teil): `WBP_AshSettings` Ring-Kästchen E/Q eingeklappt (Bild `einstellungen_nachher_1920.png`); `WBP_AshPauseMenu` hatte alle Tasten-Kästchen und -Wörter schon eingeklappt (per Widget-Baum geprüft, kein Bild). `hm_tasten.py`.
- D (Teil): Am Lager-Schild zeigt `KoerperSichern` mit Schalter an den Charakternamen (`BFL_AshMenuDaten.AnzeigeName`), einmal je Name; mit Schalter aus oder ohne Controller unverändert (belegt: Bild, kein „Accessed None“). Positiver Fall (Name sichtbar) nicht im Bild belegt. Ash-eigene Widgets mit Spielernamen gibt es sonst nicht; Paket-Stellen offen.
- F Normalspiel-Probe: Schalter aus 4/4, Schalter an 5/5, Prüfsummen 14/14 (`lauf1.sh`, `FULL=1`).
**Offen:** C (Carries mit Waffen: `S_HolsterData` hat keine Gegenstands-Kennung, Testdaten leer, nicht verifizierbar), G (Testkarte), E Rest (Fenster-Prüfung `L_AshTests`, andere Menüs auf die Größen-Regel), D Paket-Stellen, Handtest (`docs/tests/2026-11-11-menue-speicher-handtest.md`).


## Nachtrag 10 (11.11. nachts, Bau-Helfer: Lobby an S7evens Entwurf)
**Ausgangslage:** S7evens Entwurf gesichert (H:\ASH `de0537e`, Karte + `L_AshLobby_sharedassets/RemoveProcedural_LayerInfo.uasset`; die Karte verweist darauf, also mitgespeichert). Er baute das neue Lager bei Feuer (12764,-20495), flacher Boden z 1202,2, Fels im Süden, Haus im Osten; Pods standen schon dort (Pod 2 und 3 fast aufeinander). Akteurslisten: `H:/ASH/Saved/qa/hm/lobby_akteure_entwurf.json` (vorher) und `lobby_akteure_nachher.json`.
**Erledigt mit Beleg (H:\ASH `eeaf0c6`, `de4f3b8`; G:\Game `fd04d8fc2`, `64209b907`):**
- Verschoben: Lager-Kamera `CameraActor` von (11979,-14754) nach (12780,-19450,1470), FOV 45 (vorher 40), Blick nach Süden, Szene 4° nach rechts; `BP_LobbyPod3` um 221 u nach rechts (13095,-20790); `PointLight`, `CUE_FireLoop`, `Text_Feuer`, `SpotLight2` (Fülllicht, auf die Gruppe gerichtet) je ca. 4146 u zum neuen Feuer; `Kamera_Editor_Ganz/Gesicht`, `Marke_/Text_Editor_*` in das neue Lager (Editor-Platz 13250,-20550, Figur schaut nach Westen, Feuer und Pods hinter der Kamera); Marken/Texte der Lager-Plätze an die Pods gesetzt. Pods 2, 4, 5 unberührt (Boden stimmt: z 1202,2 = Strahl).
- Bilder: `lobby_vorher_1920.png`, `lobby_angepasst2_1920.png` (Füße am Boden, kein Schild überdeckt ein anderes, alle vier rechts vom Band), Editor-Ansichten ohne Play `v_lager.png`, `v_editor.png`, `k2.png`, `e1.png`. Skripte `hm_lobby.py` (`lb_*`), `hm_ansicht.py` (Editor-Bild, Pilotenansicht), `hm_akteure.py`.
- Flamme: `P_Fire` stand 106 u über dem Holz, jetzt z 1212 (Holz 1209); Nahbild `feuer_nah.png`. Außer P_Fire, Licht und Ton gibt es keine Feuerteile am alten Ort (Rauch/Funken/Glut sind Teil von P_Fire). `P_ExhaustSmoke`/`P_ExhaustSmoke2` am alten Platz (11072,-17850) sind Auspuffrauch der alten Kulisse, nicht Feuer: liegen gelassen.
- Unschärfe: Ursache war das ungebundene `PostProcessVolume2` der Karte (Tiefenunschärfe: Fokusabstand 500, Blende Standard 4, Unschärferadius 3; zusätzlich Farbsaum 0,2, Vignette 0,7, Bloom 1,2). Figuren (14 m) und Feuer (10 m) lagen weit hinter dem Fokus. Volume nicht angefasst; an der Lager-Kamera übersteuert: Blende 22, Fokus 1400, Unschärferadius 0, Farbsaum 0. Vorher `lager_animiert_1920.png`, nachher `lager_scharf_1920.png`. Keine Unschärfe-Fläche im Menü, Bewegungsunschärfe aus, PIE-Fenster 1920×1080 unskaliert.
- Mitspieler-Figuren (Punkt 2, Teil): Ursache der Referenzpose: Der Paket-Pod setzt die Leader-Pose von Torso/Bottom/… nur in `LoadPlayerData`; ohne Daten blieben sie in der Grundpose. `AC_AshFigur.KoerperSichern` setzt sie jetzt (Skript `hm_lagerfigur.py bauen`), Arme hängen, Beleg `podinfo/animinfo` (alle `lead=` gesetzt) und `lager_haltung_1920.png`. **Offen:** die drei Figuren ohne Daten stehen gebückt, Kopf eingesunken (Runa mit Daten steht gerade); `Is Male` im `ABP_LobbyCharacter` auf true zu setzen (im Skript eingebaut) änderte nichts, Ursache offen (vermutlich Daten, die `LoadPlayerData` an den Anim-Blueprint gibt).
- Punkt 7: `Tools/speicher_umbau/karten_sperre.py` (`lade`), alle zehn Skripte rufen es (Syntaxprüfung ok, nicht im Lauf).
**Hinweis:** `Prüfsummen-Vergleich` meldet bei `SAVE_LocalData.sav` FAILED, weil `SaveGames_vorher.md5` älter ist als S7evens letzter Stand; die Dateien werden nur beiseite- und zurückgeschoben (unverändert).
**Nicht begonnen:** 3 (BP_AshEditorFigur), 4 (GetPlayerName), 5 (Größen-Regel), 6 (Testkarte), 8 (Handtest/Pläne/STAND).


## Nachtrag 11 (11.11. nachts, Bau-Helfer 2)
**1 Lager-Figuren fertig:** Ursache: Der Test rief nur `Load Pod`; das Spiel ruft in `BPC_LobbyComponent.CLIENTLoadPod` zusätzlich `LoadPlayerData` und `ApplyCustomization` (setzt Anim-Klasse, Geschlecht, Körper). `hm_play.py` Schritt `pods` ruft jetzt alle drei (`echt`); `AC_AshFigur.KoerperSichern` ohne den Nachbau (nur Blick zur Kamera und Schild-Name). Bild `lager_vier_aufrecht_1920.png`. H:\ASH `1dd8725`, G:\Game `ed9b291ef`.
**2 Editor-Figur fertig:** siehe Plan Aufgabe 8. Zugänge: Characters (Appearance, New Character; Seite wird nach rechts aus dem Bild geschoben, nicht versteckt, sonst läuft ihr Tick nicht), Lager-Band, erster Start (`WBP_AshMainMenu.Bestaetigen` prüft `HmCharakterNoetig`: Schalter an und kein Charakter). New Character leert bis Done `AshCurrentCharacter` (damit `AussehenSichern` keine fremde Datei beschreibt), Done ruft `CharakterNeu`. Bekannt: Nach Schließen des Fensters im Lager erscheinen die „Invite a friend“-Kästchen wieder auch an belegten Plätzen (alte Funktion `FensterLager`). Karte: nur die zwei Kameras geändert und gespeichert; die Karte war vorher ungespeichert (PlayerStart z +10 gegenüber der Sicherung), wurde mitgespeichert.
**3 nicht gebaut:** `GetPlayerUniqueID` nutzt `PlayerState.GetPlayerName` (Engine), nicht `BFL_OnlineSystem.GetPlayerName`: davon unberührt. Aufrufer von `BFL.GetPlayerName` nicht auf Schlüsselnutzung geprüft (BPC_AshWeltDaten, BPC_LobbyComponent, BPC_MissionComponent, BPC_PlayerComponent, BP_PlayerController, W_*): offen.
**4, 5 nicht begonnen** (Größen-Regel übrige Menüs, Testkarte). 6: Handtest 28–34, Plan-Kästchen, STAND ergänzt.
