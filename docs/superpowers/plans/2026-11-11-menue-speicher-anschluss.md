# Plan: Menü an den Speicher anschließen und Kapitel abschließen

Stand: 11.11.2026. Status: Plan, nichts gebaut. Schließt die beiden laufenden Pläne zusammen: [Speicher-Umbau](2026-11-10-speicher-umbau.md) (Aufgaben 1 bis 9 und die Texte gebaut) und [Hauptmenü-Umbau](2026-11-10-hauptmenue-umbau.md) (Seiten mit Platzhalter-Daten). Entwürfe: [Charakter und Welt](../specs/2026-11-10-charakter-welt-trennung-design.md), [Hauptmenü](../specs/2026-11-10-hauptmenue-ablauf-design.md).

> Für Bau-Chats: Aufgabe für Aufgabe abarbeiten, Kästchen abhaken. Skill `superpowers:executing-plans`.

## Ziel
Die neuen Menü-Seiten zeigen echte Charaktere, Welten und Sicherungen und lösen die echten Speicher-Funktionen aus. Danach wird der Schalter `AshCharakterDateiAn` eingeschaltet und das Kapitel mit einem gemeinsamen Handtest abgenommen.

## Lösung in drei Sätzen
- `BFL_AshMenuDaten` bleibt die einzige Stelle, an der das Menü Daten holt; ihre Platzhalter werden durch Aufrufe in `AC_AshCharakterClient`, `SAV_Options`, `SAV_AshCharacter` und `SAV_ServerData` ersetzt.
- Die Regel „was reist“ zieht in eine Funktionsbibliothek um, damit Menü (Warnung vor dem Beitritt) und Host (Zusammenführen) dieselbe Regel benutzen.
- Eingeschaltet wird erst, wenn die Normalspiel-Probe mit Schalter aus und an grün ist.

## Feste Vorgaben
- Alle festen Vorgaben der beiden Pläne gelten weiter (Größen-Regel, nur Klicken, Texte über `ST_AshUI`, fremde Graphen nur knotengenau, Editor-Regeln, Sperre `ash_pie.lock`, nichts löschen).
- **Normalspiel-Probe nach jeder Aufgabe** (`Tools/speicher_umbau/normalspiel.py`, vom Speicher-Chat anzulegen): Schalter aus, Kopie von S7evens echtem Spielstand, ein Spieler auf `L_AshTests`. Erwartet: keine Zeile „SetTimer passed a bad function“, keine „Accessed None“ aus `AshHeadForOwner`, Inventar-Länge größer 0, Aktionsleiste mit Symbolen (Bild), keine Park-Datei gelesen oder geschrieben. Danach dieselbe Probe mit Schalter an.
- S7evens Spielstände vor jedem Lauf beiseite, danach per Prüfsumme gegen `Tools/speicher_umbau/SaveGames_vorher.md5` vergleichen.

## Worauf die Abnahme besonders achtet
1. **Erster Start ohne jede Datei** (kein Charakter, keine Welt, keine Optionen): führt durch Appearance und New World ins Spiel, ohne Fehlermeldung (Aufgabe 5).
2. **Alter Spielstand von S7even** mit Schalter an: Der Eintrag unter `demo` wird vom ersten Charakter übernommen, nichts fehlt im Rucksack (Aufgabe 6).
3. **Charakter gelöscht, aber in einer Welt geparkt:** Die Welt lädt trotzdem, der Park-Platz bleibt liegen (Aufgabe 2).
4. **Warnung stimmt mit dem überein, was wirklich zurückbleibt:** dieselbe Liste im Menü und nach dem Beitritt im Rucksack (Aufgabe 3).
5. **Sicherung zurückholen aus dem Menü, während keine Welt läuft:** Liste, Rückfrage, danach lädt die Welt mit dem alten Stand (Aufgabe 4).

## Voraussetzungen
- Der Fehler aus Aufgabe 4 des Speicher-Umbaus ist behoben (Warte-Tor: „SetTimer passed a bad function“, Spieler wird im Normalspiel nicht geladen) und die Normalspiel-Probe ist grün.
- Hauptmenü-Umbau Aufgabe 1 bis 7 sind gebaut (Seiten vorhanden).
- Git-Tag in `H:\ASH`: `vor-anschluss`.

## Aufteilung auf die zwei Bau-Chats (damit sich niemand in die Dateien greift)
| Wer | Dateien | Schritte dieses Plans |
|---|---|---|
| Speicher-Chat | `BFL_AshReise`, `BPC_AshCharakterServer`, `AC_AshCharakterClient`, `SAV_AshCharacter`, `SAV_ServerData`, `SAV_Options`, `AC_AshFigur`, Sitzungs-Anmeldung des Hosts | Aufgabe 1 ganz · Aufgabe 2 Schritt 2 · Aufgabe 3 Schritt 2 (Variable `AshWerDarf` und Start der Sitzung) und Schritt 3 (Host-Seite) · Aufgabe 5 Schritt 1 · Aufgabe 6 Schritt 1 bis 3 |
| Menü-Chat | `BFL_AshMenuDaten`, alle `WBP_Ash…`-Seiten, `WBP_AshWorldRow`, Lager-Band, `Tools/hm_*.py` | Aufgabe 2 Schritt 1, 3, 4 · Aufgabe 3 Schritt 1, 2 (Seite schreibt die Werte), 3 (Lese-Seite), 4, 5 · Aufgabe 4 · Aufgabe 5 Schritt 2 und 3 · Aufgabe 6 Schritt 4 · Aufgabe 7 |

Der Speicher-Chat liefert zuerst. Er schreibt die genauen Namen und Parameter seiner neuen Funktionen und Variablen in den Abschnitt „Schnittstelle“ am Ende dieses Plans; der Menü-Chat baut nur gegen das, was dort steht.

## Aufgaben

### Aufgabe 1: Reise-Regel an eine Stelle
- [x] **Schritt 1:** Neue Funktionsbibliothek `BFL_AshReise` unter `/Game/Ash/Core/Libraries/` (über `BlueprintFunctionLibraryFactory`) mit `ReistMit(ItemID) → Wahrheitswert`, Inhalt eins zu eins aus `BPC_AshCharakterServer.ReistMit` (Arten Melee Weapon, Range Weapon, Armor, Range Weapon Attachment; Ausnahmen per Name; Ash-Hämmer).
- [x] **Schritt 2:** `BPC_AshCharakterServer.ReistMit` ruft nur noch `BFL_AshReise.ReistMit`. Der Skill-Hinweis in `.claude/skills/neue-waffe-werkzeug/SKILL.md` nennt die neue Stelle.
- [x] **Schritt 3:** `BFL_AshReise.BleibtZurueck(PlayerData, Stufe) → Text-Liste`: die Gegenstände mit Menge, die bei dieser Stufe nicht mitkommen (Stufe 0: leer; Stufe 1: alles mit `ReistMit` falsch; Stufe 2: leer, dort gilt der Ersatz-Satz).
- [x] **Prüfung:** `Tools/speicher_umbau/stufen.py` läuft unverändert 13 von 13. Neu `reise.py`: für einen Rucksack mit Schwert, Axt, 20 Holz, 6 Brot liefert `BleibtZurueck` bei Stufe 1 genau „20 Wood“ und „6 Bread“, bei Stufe 0 nichts.
- [x] **Commit:** `H:\ASH` „Anschluss 1: Reise-Regel in BFL_AshReise“.

### Aufgabe 2: Characters echt
- [~] **Schritt 1 (Teil 11.11.: Name, Stufe, Stunden, letzte Welt aus den Dateien; Können und Trägt: gebaut `ff4197f` (Skills und Carries aus den Rüstungsplätzen); Waffen aus `HolsterData` offen, weil `S_HolsterData` keine Gegenstands-Kennung trägt, nur Typ, Socket, Mesh und Actor-Klasse, und alle Testdateien leere Holster haben):** `BFL_AshMenuDaten.Charaktere()` liest `SAV_Options.AshCharacters` und je Eintrag die Datei `CHAR_<Id>` (Name, Stufe aus `PlayerData`, getragene Ausrüstung). Unlesbare Datei: Zeile mit Name und dem Zusatz „file could not be read“, nicht wählbar. `AktuellerCharakter()` liest `AshCurrentCharacter`.
- [x] **Schritt 2:** Zwei neue Variablen in `SAV_AshCharacter`: `LetzteWelt` (Text) und `Spielzeit` (Sekunden), geschrieben in `AC_AshCharakterClient.CharakterSchreiben` (Weltname aus der laufenden Sitzung, Spielzeit hochgezählt). Fehlen sie in alten Dateien, bleibt die Zusatzzeile leer.
- [~] **Schritt 3 (Choose gebaut und geprüft, ruft `AussehenHolen()` wenn die Komponente am Controller hängt; „Appearance“ und „New Character“ gedimmt, bis die Editor-Figur frei ist):** Choose: `AshCurrentCharacter` setzen, Optionen schreiben, `AussehenHolen()` rufen. New Character: `CharakterNeu(Name)`, dann Appearance. Appearance Done: Aussehen schreibt schon über den Haken aus Speicher-Aufgabe 7; zusätzlich den Namen in `CharacterName` und in `AshCharacters` schreiben.
- [x] **Schritt 4 (Nachtrag 2 der Übergabe, geprüft 22/22):** Delete: Rückfrage, dann die Datei unter `CHAR_<Id>_DELETED` speichern, den Eintrag aus `AshCharacters` nehmen, den alten Platz `CHAR_<Id>` mit einem leeren Marker überschreiben statt löschen (Blueprint kann Speicher-Plätze löschen, die Regel „nichts löschen“ gilt aber auch im Spiel für Spielerdaten: nur beiseitelegen). Park-Plätze in Welten bleiben unberührt. War es der aktuelle Charakter, wird der erste verbleibende aktuell.
- [ ] **Prüfung:** `anschluss.py characters`: zwei Charakter-Dateien anlegen, Liste zeigt beide mit Name und Stufe; Choose wechselt den Namen unten rechts im Hauptmenü; Delete: Datei `_DELETED` byte-gleich mit der alten, Liste zeigt einen; eine Welt mit Park-Platz des gelöschten Charakters lädt ohne Fehler. Bild der Seite bei 1920.
- [ ] **Commit:** `H:\ASH` „Anschluss 2: Characters mit echten Dateien“.

### Aufgabe 3: Worlds, New World und Join Co-op echt
- [x] **Schritt 1 (11.11., `fc13d90`: „<Charakter> left here“ und „Last backup“ in Worlds mit Leer-Sätzen):** `WeltEinzelheiten(Key)` liest aus der Welt-Datei: `AshReiseStufe`, „Who may join“, letzte Sicherung (`AshSicherungen`), und für den aktuellen Charakter „left here“: aus `Players Save` (Kennung über `AshUidZuChar`) oder dem Park-Platz `<Welt>_PARK_<Id>` die Gegenstände mit `ReistMit` falsch.
- [x] **Schritt 2 (Menü-Teil 11.11. gebaut: New World schreibt `AshWerDarf` und `AshReiseStufe`, Worlds liest beide; Play: Welten Nobody/Everyone, Datei Wer=0 bzw. 2):** New World schreibt `AshReiseStufe` und „Who may join“ in die neue Welt-Datei; der Änderungs-Modus (Settings) schreibt beide in die vorhandene. „Who may join“ liegt als neue Variable `AshWerDarf` (0 Nobody, 1 Friends, 2 Everyone) in `SAV_ServerData` und steuert beim Start die Sitzung (keine Sitzung anmelden, nur Freunde, öffentlich).
- [~] **Schritt 3 (Host-Seite gebaut; Lese-Seite: `WBP_AshWorldRow.Setzen` liest `AshStufe`, sonst `AshReise`, mit echter Sitzung nie gelaufen):** Der Host meldet beim Anlegen der Sitzung Weltname und `AshReiseStufe` als zusätzliche Sitzungs-Einstellungen an (Advanced Sessions „Extra Settings“). `WBP_AshWorldRow` und das rechte Fenster von Join Co-op lesen sie von dort.
- [x] **Schritt 4 (Nachtrag 4b der Übergabe; mit gefülltem Beutel nicht geprüft):** Warnung vor dem Beitritt: Liste aus `BFL_AshReise.BleibtZurueck(Datei des aktuellen Charakters, Stufe der Zielwelt)`. Leer: keine Rückfrage. Stufe 2: Ersatz-Satz, je nachdem, ob der Host für diese Kennung schon einen Charakter hat (das weiß nur der Host: Satz ohne Stufe, „You play a character that belongs to this world.“).
- [x] **Schritt 5 (11.11., `57db900`: Continue merkt Welt und Host, Enter und Join rufen `HmMerken`):** Enter und Join starten mit dem aktuellen Charakter: `AshCurrentCharacter` ist gesetzt, `CharakterAnmelden` läuft im Spiel wie gebaut. Continue merkt sich Welt und Charakter in zwei neuen Variablen von `SAV_Options` (`AshLetzteWelt`, `AshLetzteWeltHost`).
- [ ] **Prüfung:** `anschluss.py welten`: neue Welt mit Stufe 0 anlegen → Datei enthält 0; im Änderungs-Modus auf 1 → Datei enthält 1. Zwei Spieler: Die Zeile der Host-Welt zeigt Namen und Regel des Hosts. Warnung nennt 20 Wood und 6 Bread; nach „Join anyway“ hat die Figur beim Host Schwert und Axt, kein Holz. Bilder bei 1920.
- [ ] **Commit:** `H:\ASH` „Anschluss 3: Worlds, New World und Join mit echten Daten“.

### Aufgabe 4: Backups echt
- [x] **Schritt 1 (11.11., Prüfung `backups_echt` 9 von 9):** `Sicherungen(Key)` ruft `AC_AshCharakterClient.SicherungenLesen(Welt)`; Zeitpunkt aus der Unix-Zeit als „Today HH:MM“, „Yesterday HH:MM“ oder Datum; benannte golden.
- [~] **Schritt 2 (Restore im Play: Welt-Datei danach byte-gleich mit dem Sicherungs-Platz; Charakter-Teil und „Liste nach dem Zurückholen“ nicht geprüft):** Restore ruft nach der Rückfrage `SicherungZurueckholen(Welt, Kürzel)`. Bekannte Abweichung aus dem Speicher-Plan beachten: Das Verzeichnis der Welt-Datei bleibt beim Zurückholen stehen; die Liste im Menü zeigt die neueste Sicherung erst nach dem nächsten Welt-Speichern. Diesen Fall prüfen und, falls die Liste dadurch falsch aussieht, das Verzeichnis beim Lesen aus den vorhandenen Plätzen ergänzen.
- [ ] **Prüfung:** `anschluss.py backups`, ohne laufende Welt: drei Sicherungen einer Testwelt in der Liste, eine benannte golden; Restore auf die mittlere → Welt-Eintrag und Charakter-Datei entsprechen dem Platz; danach lädt die Welt mit diesem Stand. Bild bei 1920.
- [ ] **Commit:** `H:\ASH` „Anschluss 4: Backups mit echten Sicherungen“.

### Aufgabe 5: Charaktername im Spiel und erster Start
- [x] **Schritt 1:** Der Charaktername erreicht die Mitspieler: replizierte Variable `CharakterName` an `AC_AshFigur` (hängt an der Figur und am Lager-Platz, repliziert an alle), auf dem Host gesetzt in `MeldungVerarbeiten` aus dem Parameter `CharacterName`.
- [ ] **Schritt 2 (Stellen gesammelt, nicht umgebaut: es sind Paket-Widgets außerhalb meiner Freigabe):** Überall, wo heute der Steam-Name als Spielername steht (Schild im Lager, Namensschild über der Figur, Team-Liste), steht der Charaktername; ist er leer, der Steam-Name wie bisher. Stellen vorher mit `find_nodes` auf `GetPlayerName` in den Ash-Widgets und in `BP_LobbyPod` sammeln und im Plan auflisten.
- [ ] **Schritt 3 (offen, wartet auf Aussehen):** Erster Start ganz ohne Dateien durchspielen und jede Fehlermeldung beheben: Hauptmenü → Worlds → Appearance (Name eingeben) → Done → New World → Create → Spiel.
- [ ] **Prüfung:** `anschluss.py start` mit leerem Speicher-Ordner: am Ende existieren `SAVE_LocalData`, eine `CHAR_`-Datei mit dem eingegebenen Namen und eine Welt-Datei; im Log kein „Error“ aus den Ash-Blueprints. Zwei Spieler: Der Gast sieht über der Host-Figur den Charakternamen. Bilder.
- [ ] **Commit:** `H:\ASH` „Anschluss 5: Charaktername im Spiel, erster Start“.

### Aufgabe 6: Einschalten
- [ ] **Schritt 1:** Normalspiel-Probe mit Schalter aus: grün. Dann Schalter `AshCharakterDateiAn` an (Vorgabe in `BP_AshGameInstance`).
- [ ] **Schritt 2:** Normalspiel-Probe mit Schalter an, mit einer Kopie von S7evens echtem Spielstand: Der Eintrag unter `demo` wird vom ersten Charakter übernommen, Rucksack und Rüstung wie vorher (Zahl und IDs vergleichen), Aktionsleiste mit Symbolen (Bild).
- [ ] **Schritt 3:** Test mit zwei eigenständigen Spiel-Fenstern ohne Steam nach [docs/tests/2026-11-11-speicher-steam-hinweise.md](../../tests/2026-11-11-speicher-steam-hinweise.md): Beitritt, Rucksack, Rückweg, Absturz des Gast-Fensters und Wiederbeitritt, voller Rucksack (24 von 24) als Nachmessung aus Aufgabe 4.
- [ ] **Schritt 4:** Testkarte `L_AshTests`: blaues Schild „Speichern“ mit Prüfpunkt, Kiste mit Sword und 20 Wood; `Tools/testkarte_v2/umzug.json` nachziehen.
- [ ] **Prüfung:** alle Prüfskripte beider Pläne noch einmal hintereinander (`parken_cases2`, `beitritt`, `rueckweg`, `stufen`, `aussehen`, `sicherung`, `pause`, `hm_pruefung` alle Abschnitte, `anschluss` alle Abschnitte) und `Tools/ash_fenster_pruefung.py` (52 von 52). Ergebnis als Tabelle in den Plan.
- [ ] **Commit:** `H:\ASH` „Anschluss 6: Charakter-Datei eingeschaltet“. Tag `nach-anschluss`.

> **Aufgabe 6 vorbereitet (Speicher-Chat, 11.11. abends), Schalter noch aus.** Bereit: `normalspiel.py` (Schalter aus 4/4, an 5/5 mit Charaktername), `alterstand.py` (Schritt 2: Kopie von SAVE_C59 als Welt, Schalter an, 3 von 3: Welt-Eintrag `demo` und Rucksack der Figur wie in der Datei, 8 Einträge, IDs und Mengen gleich), `beitritt_lauf.sh` und `stufen_lauf.sh` (zwei Spieler / ein Spieler, brechen bei Sperre ab), `reise.py`, `letztewelt.py`. Für Schritt 3 (zwei Spiel-Fenster ohne Steam) fehlt noch ein Skript; es braucht echte Prozesse (`UnrealEditor.exe -game` zweimal) und die Hinweisliste. Schalter erst umlegen, wenn der Menü-Chat seine Anschluss-Teile gemeldet hat.

### Aufgabe 7: Handtest und Abschluss
- [x] **Schritt 1 (11.11. fertig: `docs/tests/2026-11-11-menue-speicher-handtest.md`, 27 Punkte, 9 davon „nicht prüfbar ohne zweiten Rechner“):** Eine gemeinsame Handtest-Liste `docs/tests/2026-11-11-menue-speicher-handtest.md` aus [Speicher-Handtest](../../tests/2026-11-10-speicher-umbau-handtest.md) und den Menü-Seiten: je Punkt Nummer, Ort, „So geht's“, „Erwartet“. Die geratenen Namen im alten Entwurf durch die echten ersetzen. Punkte, die zwei Rechner brauchen, als „nicht prüfbar ohne zweiten Rechner“ kennzeichnen.
- [ ] **Schritt 2:** Handtest als Artifact-Seite mit Urteils-Knöpfen (passt / falsch / später) und Notizfeld, Bilder der Seiten eingebettet.
- [ ] **Schritt 3:** Bericht `docs/analysis/2026-11-11-menue-speicher-bericht.md` (Gebaut mit Commits · Entscheidungen · Gelernt · Fehler · Offen), `docs/STAND.md` und Kapitel-Tabelle in `docs/ROADMAP.md` nachtragen.
- [x] **Schritt 4 (11.11., Liste unten im Abschnitt „Löschliste für S7even“):** Löschliste für S7even sammeln, nichts löschen: Testordner `H:/ASH/Saved/SaveGames_probe_*`, `SaveGames_hm_lauf_*`, `SaveGames_beiseite_koop`, Wegwerf-Ordner `/Game/Ash/Dev/SpeicherProbe/`, Test-Helfer (`TestCustSchreiben`, `TestOptionenSetzen`, `TestDateiSchreiben`, `HmTest`), nicht mehr gebrauchte Funktionen (`Schluessel`), `WBP_AshSaveWindow` (ersetzt durch `WBP_AshWorlds`), Abschriften `H:/ASH/Saved/cw_dsl`.

## Abschluss
Das Kapitel ist fertig, wenn S7even den Handtest gemacht hat. Bis dahin gilt „Teil fertig, offen: Handtest“.

## Was dieser Plan nicht baut
- Steam Cloud, Dedicated Server, Test über echtes Steam mit zweitem Rechner.
- Das Ersetzen des Host-Schlüssels `demo` in den Bau-Rechten (offen, Quelle von `GetPlayerID` ungelesen).
- Das Dekorieren von Lager und Editor-Platz (macht S7even).
- Die Trennung der Quests in Welt-Quest und persönlich.

## Schnittstelle (füllt der Speicher-Chat)
Schon gebaut (aus dem Speicher-Plan): `AC_AshCharakterClient.CharakterNeu(Name) → CharacterId`, `CharakterLaden()`, `CharakterSchreiben(PlayerData, SaveNr)`, `CharakterAnmelden()`, `AussehenSichern()`, `AussehenHolen()`, `SicherungenLesen(Welt) → Einträge`, `SicherungZurueckholen(Welt, Kürzel) → Ok`; `SAV_Options.AshCharacters` (Map Id → Name), `AshCurrentCharacter`; `SAV_ServerData.AshReiseStufe`, `AshUidZuChar`, `AshGeparktIds`, `AshSicherungen` (Map Kürzel → `Kürzel\|Unix-Zeit\|Name\|Speichernummer\|Charakter-Id`); Park-Platz `<Welt>_PARK_<Id>`.

Neu aus diesem Plan (Namen und Parameter hier eintragen, sobald gebaut):
- **`BFL_AshReise`** (`/Game/Ash/Core/Libraries/BFL_AshReise`, Funktionsbibliothek; Aufruf aus Blueprint mit benannten Werten, z. B. `Class|BFLAshReise|ReistMit :ItemID …`): `ReistMit(ItemID: Name) → Reist: Bool` und `BleibtZurueck(PlayerData: S_PlayerSave, Stufe: Zahl) → Liste: Text-Liste`. Einträge der Liste lauten `<Menge> <Anzeigename>` (z. B. `20 Wood`, `6 Bread`); Stufe 0 und 2 liefern eine leere Liste (Stufe 2 braucht den Ersatz-Satz im Menü). Die Regel selbst steht in `ReistMitIntern` (dort neue Werkzeuge der Art „Other" eintragen). Python: `get_default_object(BFL_AshReise_C).call_method("BleibtZurueck", (Welt, PlayerData, Stufe))`. Prüfung `reise.py` 10 von 10, `stufen.py` 13 von 13.
- **`SAV_AshCharacter.LetzteWelt`** (Text-Variable: Slot-Name der Welt, z. B. `SAVE_8B0A…`; kein Anzeigename) und **`Spielzeit`** (Zahl, Sekunden): geschrieben in `AC_AshCharakterClient.CharakterSchreiben` bei jedem Rückweg (Spielzeit += Zeit seit dem letzten Schreiben; Marke `ZeitMarke` am AC). Alte Dateien: `LetzteWelt` leer, `Spielzeit` 0. Prüfung `letztewelt.py` 2 von 2.
- **`SAV_ServerData.AshWerDarf`** (Zahl: 0 Nobody, 1 Friends, 2 Everyone; Vorgabe 1). **`AC_AshCharakterClient.SitzungDaten() → (WerDarf, Welt, Stufe)`** liest sie aus der Welt-Datei der Sitzung (Name aus der Spielinstanz; Fehlt die Datei: 1, Slot-Name, 1). **Sitzung:** `BP_LobbyController.AshSteamSitzung` ruft `SitzungDaten`; `WerDarf` 0 legt keine Sitzung an, 1 setzt `bAllowJoinViaPresenceFriendsOnly`, 2 `bShouldAdvertise`. **Zusätzliche Sitzungs-Einstellungen** (Advanced Sessions `ExtraSettings`): `AshWelt` (Text, der Welt-Slot-Name), `AshStufe` (Zahl), `AshVersion` (Text "1"). Lesen im Menü über `GetSessionPropertyString/Int` mit diesen Schlüsseln. Das Schreiben von `AshWerDarf` in die Welt-Datei beim Anlegen und im Änderungs-Modus ist Sache des Menü-Chats (Variable in einer geladenen `SAV_ServerData` per Blueprint setzen, Platz = Welt-Slot). Nicht geprüft: das Anlegen der Steam-Sitzung selbst (kein Steam im Editor), nur Kompilieren und Verdrahtung.
- **`AC_AshFigur.CharakterName`** (Text, repliziert an alle): gesetzt vom Host aus `AC_AshCharakterClient.MeldungVerarbeiten` (neuer Parameter `CharacterName`, Quelle: `SERVERCharakterMelden`) über einen Zeitgeber `NameAnFigur` (0,5 s, höchstens 60 Versuche, bis die Figur des Spielers da ist). Leer, wenn der Schalter aus ist oder die Datei keinen Namen hat: dann den Steam-Namen zeigen. Prüfung: `normalspiel.py` (Schalter an) liest `Player` an der Figur; Replikation zum Gast nicht einzeln gemessen.

## Nachtrag Menü-Chat 5 (11.11. abends)
- **Stellen mit `PlayerName` (Aufgabe 5 Schritt 2), gesammelt mit `find_nodes`, nichts geändert:** `W_ChatMsg` (EventGraph), `W_InventoryHUD` (EventGraph, `EigenerNameK`), `W_LobbyInfo` (EventGraph, `KickFragen`), `W_LobbyMenu` (EventGraph, zwei Stellen), `W_PlayerStats` (zwei), `W_Playerlevel`, `W_PlayerlistInfo` (drei). `BP_LobbyPod` selbst nennt die Variable nicht; sein Schild liest sie über `W_LobbyInfo`.
- **Wünsche an den Speicher-Chat:** (1) `SAV_Options.AshLetzteWelt` und `AshLetzteWeltHost` (Aufgabe 3 Schritt 5, Continue). (2) Spiel-Ablauf „Beitritt“ und „Continue“ rufen weiter nur `CharakterAnmelden`; das Menü schreibt nur `AshCurrentCharacter`. (3) `AC_AshCharakterClient.AussehenHolen` wird im Menü-Play nicht belegt, weil die Komponente am Lobby-Controller nicht geprüft wurde; das Menü ruft sie nur, wenn sie da ist.
- **Zeitzone:** Ortszeit ist seit 25.10. UTC+1 (Winterzeit); `CLAUDE.md` nennt noch UTC+2.

## Entscheidung des Überwachers (11.11.)
Der Schalter `AshCharakterDateiAn` bleibt gespeichert **aus** bis nach S7evens Handtest (entgegen dem Wortlaut von Aufgabe 6 Schritt 1: „Dann Schalter an“). Normalspiel-Probe 11.11.: Schalter aus 4 von 4, Schalter an 5 von 5, Spielstand-Prüfsummen 14 von 14 gleich.

## Löschliste für S7even (nichts gelöscht, Freigabe abwarten)
- Probe-Skripte `Tools/hm_probe_*.py` (ac, d, font, k, names, r, s, t) und die Temp-DSL `Tools/speicher_umbau/_*.dsl` (`_KT`, `_NV`, `_cont`, `_hmaktion_alt`, `_hmaktion_neu`, `_hminfo`, `_lp`) samt `_dsl_w.json` (alle untracked).
- Testordner `H:/ASH/Saved/SaveGames_hm_lauf_*`, `SaveGames_probe_*`, `SaveGames_beiseite_koop`, `SaveGames_speicher_beiseite_*` (nur Reste von Prüfläufen; die echten Spielstände liegen in `SaveGames`).
- Test-Helfer an den Seiten: `HmTestChar`, `HmTestOptionen` (WBP_AshCharacters), `HmTestSich` (WBP_AshBackups), `HmTest` (Listen-Seiten); ferner `TestCustSchreiben`, `TestOptionenSetzen`, `TestDateiSchreiben`.
- Weitere aus Übergabe: `WBP_AshSaveWindow`, ausgeblendeter Teil „Eröffnen“ in `WBP_AshCoop`, Wegwerf-Ordner `/Game/Ash/Dev/SpeicherProbe/`, nicht mehr gebrauchte Funktion `Schluessel`.

## Nachtrag Menü-Chat 7 (11.11. abends, Bau-Helfer)
- Lager-Mangel „nur Kopf / von hinten“ behoben (`AC_AshFigur.KoerperSichern`, H:\ASH `f6b9132`, `103f463`): Ursache: der Körper entsteht im Paket-Pod nur über `ApplyArmor` (Spielerdaten); Zusatz-Figuren ohne Daten behielten nur das Gesicht. Jetzt ruft die Funktion `ApplyArmor` mit leerer Rüstung (Standard-Kleidung) auf, wenn der Rumpf fehlt, und dreht die Figur (nur Gier, 180 Grad Versatz) zur Kamera.
- Continue gedimmt (`WBP_AshMenuItem.Anwenden`, `b68ea35`-Skript `hm_dimmen.py`); Pause und Einstellungen: Tasten-Kästchen eingeklappt (`hm_tasten.py`).
- Charaktername am Lager-Schild eingehängt (nur mit Schalter an und Spieler-Controller); Paket-Stellen offen.
