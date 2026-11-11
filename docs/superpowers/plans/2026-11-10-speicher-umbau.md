# Plan: Speicher-Umbau (Charakter-Datei neben dem Welt-Stand)

Stand: 10.11.2026. Status: Plan, nichts gebaut. Entwurf dazu: [Charakter und Welt getrennt speichern](../specs/2026-11-10-charakter-welt-trennung-design.md). Wer baut, liest beide.

> Für Bau-Chats: Aufgabe für Aufgabe abarbeiten, Kästchen abhaken. Skill `superpowers:executing-plans` oder `superpowers:subagent-driven-development`.

## Ziel
Jeder Charakter liegt als eigene Datei auf dem PC seines Spielers und lässt sich in jede Welt mitnehmen. Der Welt-Stand von UMPS bleibt, wie er ist.

## Lösung in drei Sätzen
- UMPS speichert weiter in `SAV_ServerData.Players Save`. Geändert wird nur, unter welchem Schlüssel ein Eintrag liegt (Charakter-ID statt `demo` oder Steam-Kennung).
- Beim Beitritt schickt der Spieler seine Charakter-Datei an den Host. Der Host trägt sie in die Map ein, bevor die UMPS-Komponenten laden.
- Bei jedem Welt-Speichern geht der Eintrag zurück an den Spieler, der ihn in seine Datei schreibt. Beide tragen dieselbe Speichernummer.

## Feste Vorgaben (aus dem Entwurf, gelten für jede Aufgabe)
- Neu neben alt: Ein Schalter `AshCharakterDateiAn` (in `BP_AshGameInstance`, anfangs aus) schaltet alles Neue ab. Aus = heutiges Verhalten, unverändert.
- Keine neuen Felder in UMPS-Strukturen (`S_PlayerSave`, `S_PlayerCustomization`): Es gibt kein Werkzeug dafür. Neue Daten sind Variablen in Blueprints.
- Fremde UMPS-Graphen nie per DSL neu schreiben, nur einzelne Knoten einhängen. Neue Logik in eigene Funktionen.
- Reise-Stufen je Welt: 0 „alles reist“, 1 „Ausrüstung und Können“ (Voreinstellung), 2 „nur Charaktere dieser Welt“.
- Stufe 1: Es reisen Gegenstände der Arten Waffe, Rüstung, Kleidung, Werkzeug sowie Stufe und Fertigkeiten. Vorräte, Rohstoffe, Bauteile und Quest-Gegenstände bleiben im Welt-Eintrag des Charakters und sind bei der Rückkehr wieder da.
- Weltgebunden in jeder Stufe: `RespawnPoint`, `RespawnBuilding`, `TeamMembers`, `Time`, Missions-Felder (`Questlog`, `CompletedQuests`, `CurrentMission`).
- Prüfung beim Beitritt nur einfach: unbekannte Gegenstände raus, Mengen auf die Stapelgröße kürzen.
- Texte zuerst Englisch in `ST_AshUI`, Deutsch als Übersetzung.
- Editor-Regeln aus `CLAUDE.md`: Play-Status prüfen, Oberfläche Englisch, nach DSL speichern, kein `reload_packages`, `ash_pie.lock` beachten.
- Vor jedem Play-Lauf S7evens Spielstände in `H:/ASH/Saved/SaveGames` beiseitelegen, danach zurück und mit `cmp` prüfen.
- Aufrufe aus Editor-Python laufen nie übers Netz. Koop-Belege nur über echte Wege (Zeitgeber im Blueprint, Tasten-Einspeisung) und über die geschriebenen Dateien.

## Worauf die Abnahme besonders achtet
Diese fünf Fälle deckt der normale Ablauf nicht ab. Jeder hat seine Prüfung in der genannten Aufgabe.
1. **Absturz zwischen Welt- und Charakter-Speichern:** Speichernummern weichen ab. Erwartet: kein Verlust von Ausrüstung, Vorräte kommen aus der Welt (Aufgabe 5).
2. **Charakter-Datei kaputt oder nicht lesbar:** Erwartet: Meldung, kein neuer Charakter über die alte Datei, Datei bleibt liegen (Aufgabe 2).
3. **Dieselbe Charakter-ID zweimal in einer Welt** (kopierte Datei): Erwartet: zweiter Beitritt wird abgelehnt (Aufgabe 4).
4. **Alter Spielstand mit `demo`- und Steam-Schlüsseln:** Erwartet: Eintrag wird einmal übernommen, nichts geht verloren (Aufgabe 3).
5. **Rucksack voll beim Zusammenführen** (Ausrüstung aus der Datei plus Vorräte aus der Welt): Erwartet: Überzähliges liegt als Beutel bei der Figur (Aufgabe 6).

## Voraussetzungen
- U5 (MetaHuman) und der Charakter-Editor sind abgenommen, der Editor ist frei.
- Freigegeben (S7even 10.11.): diese neuen Dateien in `H:\ASH\Content`:
  - `/Game/Ash/Core/Save/SAV_AshCharacter` (Speicher-Klasse)
  - `/Game/Ash/Core/Components/BPC_AshCharakterServer` (am `SurvivalGamemode`)
  - `/Game/Ash/Core/Components/AC_AshCharakterClient` (am `BP_PlayerController` und `BP_LobbyController`)
- Git-Tag in `H:\ASH`: `vor-speicher-umbau`.
- Gelesen: Abschnitt „Gelesener Stand“ im Entwurf, Abschriften in `H:/ASH/Saved/cw_dsl` und `u4b_dsl`.

## Neue Teile und ihre Aufgabe
| Teil | Aufgabe |
|---|---|
| `SAV_AshCharacter` | Charakter-Datei. Variablen: `CharacterId` (Text), `CharacterName` (Text), `Version` (Zahl, Start 1), `SaveNr` (Zahl), `PlayerData` (`S_PlayerSave`), `CustomizationData` (`S_PlayerCustomization`), `AshFigurCode` (Zahlen-Liste). Platzname `CHAR_<CharacterId>`. |
| `SAV_Options` (vorhanden) | zwei neue Variablen: `AshCharacters` (Map CharacterId → Name), `AshCurrentCharacter` (Text). |
| `SAV_ServerData` (vorhanden) | vier neue Variablen: `AshReiseStufe` (Zahl, Vorgabe 1), `AshCharSaveNr` (Map CharacterId → Zahl), `AshSchluesselVersion` (Zahl, 0 = alte Schlüssel), `AshUidZuChar` (Map Steam-Kennung → CharacterId). |
| `AC_AshCharakterClient` | Seite des Spielers: Datei laden, an den Host schicken, zurückkommenden Stand schreiben. |
| `BPC_AshCharakterServer` | Seite des Hosts: Schlüssel-Zuordnung, Eintragen, Zusammenführen, Prüfen, Zurückschicken. |
| `Tools/ash_charakter_pruefung.py` | Prüfskript nach dem Muster von `Tools/archiv-altes-ash/check_kisten_koop.py`. Wächst mit jeder Aufgabe. |

## Aufgaben

### Aufgabe 1: Probe der zwei unsicheren Stellen
Ohne diese Probe steht der Rest auf Annahmen. Gebaut wird nur in einem Wegwerf-Blueprint unter `/Game/Ash/Dev/SpeicherProbe/`.

- [ ] **Schritt 1:** Netzereignis mit Parametern anlegen. Bekannt: Die DSL kann benutzerdefinierten Ereignissen keine Parameter geben, und „Run on Server“ geht nur über `Tools/ash_rpc.mjs`. Nacheinander versuchen: `BlueprintTools` (`describe_toolset` nach einem Werkzeug für Ereignis-Parameter durchsehen), dann Editor-Python am `K2Node_CustomEvent`, dann die Oberfläche über SlateInspector. Ziel: ein Ereignis `SERVERProbe (Id: Text, Daten: S_PlayerSave)` mit „Run on Server“ und „Reliable“.
- [ ] **Schritt 2:** Geht keiner der drei Wege, legt S7even die drei Ereignisse aus Aufgabe 4 und 5 von Hand an. Dafür eine Anleitung mit Bild als § in `docs/anleitungen/editor-einstellungen.md` schreiben und hier anhalten.
- [ ] **Schritt 3:** Größe messen. Zwei Spieler im Editor-Play, Gast mit vollem Rucksack (alle Plätze belegt, dazu volle Rüstung). Das Ereignis über einen Zeitgeber im Blueprint auslösen, der Host schreibt die Zahl der angekommenen Gegenstände ins Log.
- [ ] **Schritt 4:** Rückweg messen. Variable `ProbeStand` (`S_PlayerSave`, repliziert, mit RepNotify) an einer Komponente des PlayerControllers. Der Host setzt sie, der Gast schreibt im RepNotify die Zahl der Gegenstände ins Log.
- [ ] **Prüfung:** `Ash.log` zeigt auf Host und Gast dieselbe Zahl wie der Rucksack. Kommt weniger an oder bricht die Verbindung ab, wird das Inventar in Teilen geschickt (je 20 Plätze ein Aufruf); das dann in Aufgabe 4 und 5 so bauen.
- [ ] **Schritt 5: Rechte an Bauten lesen.** Schon bekannt (10.11., aus den Dateien gelesen): `S_BuildSave` hat die Felder `PlayerList` und `Cupboard`, `BPC_BuildingComponent` die Variable `Cupboard ID`; `S_PlayerSave.TeamMembers` nennt andere Spieler. Noch zu lesen, nur lesend: welcher Blueprint `PlayerList` schreibt und prüft (Fahne oder Schrank), und ob dort und in `TeamMembers` der Text aus `GetPlayerUniqueID` steht. Vermutung: ja, also Steam-Kennung und für den Host `demo`.
- [ ] **Schritt 6:** Entschieden (S7even 10.11.): Rechte an Bauten und Team hängen am Steam-Konto, nicht am Charakter. Jeder Charakter eines Spielers findet die eigene Basis, an diesen Stellen ändert sich nichts. Noch von S7even zu entscheiden, sobald Schritt 5 gelesen ist und bevor Aufgabe 3 beginnt: ob der Host-Schlüssel `demo` dort durch die echte Steam-Kennung ersetzt wird, damit eine weitergegebene Welt die Rechte des alten Hosts nicht an den neuen vererbt. Antwort als Abschnitt „Rechte an Bauten“ unten in diesen Plan schreiben.
- [ ] **Abschluss:** Ergebnis als Abschnitt „Probe“ unten in diesen Plan schreiben. Probe-Blueprint nicht löschen, in die Löschliste für S7even eintragen. Commit in `G:\Game`: „Speicher-Umbau Aufgabe 1: Probe Netzereignis und Größe“.

### Aufgabe 2: Charakter-Datei und Verzeichnis
> Stand 10.11. 16:40 (Bau-Chat, H:\ASH, nicht committet): Schritt 1 erledigt (`SAV_AshCharacter`, sieben Variablen, `Version` = 1, gespeichert). Schritt 2 erledigt (`SAV_Options` mit `AshCharacters` als Map Text→Text und `AshCurrentCharacter`). Schritt 3 erledigt (`AshCharakterDateiAn` = aus, in `BP_AshGameInstance`). Schritt 4: `AC_AshCharakterClient` mit `CharakterPlatzName`, `CharakterNeu`, `CharakterEintragen`, `CharakterLaden` (Gefunden und Lesbar als Ausgänge; die geladene Datei gibt die Funktion nicht zurück, `CharakterSchreiben` lädt sie selbst), `CharakterSchreiben`. Die PIE-Endung `UEDPIE_<n>` in `CharakterPlatzName` fehlt noch. Schritt 5: Komponente an `BP_PlayerController` und `BP_LobbyController` gesetzt, gespeichert. Prüfung 10.11. 16:17 (Bau-Chat): Erfolgreich: Anlegen (Datei da, ID gleich, Name, SaveNr 0, Version 1, Optionen mit aktueller ID und Eintrag), Laden (True, True). Fehler 1 (Absturz): Eine 10-Byte-Datei „0123456789“ als Charakter-Datei macht beim Laden über `CharakterLaden` einen Absturz des Editors (Assertion „FName's 1023 max length exceeded“, Crash-Ordner `H:/ASH/Saved/Crashes/UECC-Windows-3E19731C4A0741D82025C6ABDC8FC964_0000`). Plan-Vorgabe ist „Meldung, kein Absturz“. Das muss vor dem Weiterbauen geprüft werden (Lesen der Datei per Byte-Prüfung vor dem Laden). Zusätzlich: „Schreiben“ mit leerer Struktur über Python schlägt fehl (Parameterfehler, kein Absturz). Die Prüfung „Schreiben nur mit gleicher oder größerer Nummer“ ist daher noch offen. Prüf-Zeile geändert (Befehl des Hauptchats, 10.11. 16:50): Die 10-Byte-Datei ohne Kopf „SAVG“ bleibt als bekannte Grenze stehen („Datei ohne Kopf bringt den Editor zum Absturz, im gepackten Spiel ungeprüft“). Neue Fälle, je einzeln und vorher alles Eigene gespeichert: (1) Datei mit Länge 0, (2) echte Charakter-Datei auf halbe Länge gekürzt, (3) echte Datei mit 16 Bytes in der Mitte überschrieben. Erwartet: `Lesbar` falsch (bei 3 gültiger Stand), kein Absturz, Datei byte-gleich. **Ergebnis 10.11. 17:05 (gemessen, je Fall ein eigener Editor-Lauf, Editor lief durch):** (1) Länge 0: `CharakterLaden` → (Gefunden wahr, Lesbar falsch), kein Absturz, Datei danach byte-gleich (md5 d41d8…). (2) Halbe Länge (1108 von 2216 Bytes): (wahr, falsch), kein Absturz, byte-gleich. (3) 16 Bytes Null in der Mitte überschrieben: (wahr, **wahr**), kein Absturz, byte-gleich. Fall 3 wird als gültig geladen, obwohl die Bytes verändert sind. Ob der geladene Stand inhaltlich stimmt, ist nicht geprüft. Das ist eine Lücke, die S7even sehen muss (Prüfsumme in der Datei wäre die Lösung, sie wird nicht gebaut). Testordner `H:/ASH/Saved/SaveGames_probe_lauf8` (nicht gelöscht). Spielstände per md5 gleich.
Reparatur 10.11. 17:20: `CharakterIdNeu` (eigene Funktion) erzeugt die GUID einmal, `CharakterNeu` nutzt sie danach überall (Rückgabe, Datei, Feld). Geprüft im Editor-Lauf: Rückgabe = Dateiname = Feld `CharacterId`, Name „Pruefung“, SaveNr 0, Version 1, Laden (wahr, wahr). `CharakterEintragen` schreibt jetzt über `BPI_GameInstance_GetLocalSaveObject` der Spielinstanz (kein Kopie-Objekt mehr). Festlegungen (10.11. 17:40, Hauptchat): (a) Veränderte Bytes in einer Charakter-Datei werden nicht erkannt; bekannte Grenze, Schutz sind die Sicherungen aus Aufgabe 8. Keine Prüfsumme, kein Plugin. (b) Texte für `ST_AshUI` stehen im Abschnitt „Texte für ST_AshUI“ unten; im Blueprint steht bis Aufgabe 10 der englische Text fest am Knoten. (c) Beleg Optionen-Eintrag in Aufgabe 4.
Entscheidungen des Bau-Chats (10.11. 17:30, nach Vorgabe des Hauptchats, Punkt 3): (a) Prüfsumme nicht gebaut: Das Blueprint kann die Bytes der Datei nicht lesen. Fall 3 bleibt als bekannte Grenze stehen (Datei wird als gültig geladen, Inhalt ungeprüft). Umsetzung nur mit C++-Hilfsfunktion, und die braucht eine Entscheidung S7even über ein Plugin. (b) Schritt 6 (Meldung in `ST_AshUI`) nicht über das Tabellen-Skript gebaut, weil das Skript die ganze Tabelle neu erzeugt und Zeilen anderer Chats gefährden kann. Meldung bleibt offen, bis der Weg mit dem Tabellen-Skript-Verantwortlichen geklärt ist. (c) Der Eintrag in `SAV_Options` über die Spielinstanz wird im Play beim Beitritt geprüft (Aufgabe 4), nicht im Editor-Skript. Aufgabe 2 ist deshalb nicht abgeschlossen: kein Commit.
Offen: Dieser Weg lässt sich im Editor nicht prüfen (keine Spielinstanz im Editor-Skript), der Eintrag in `SAV_Options` muss im Play bestätigt werden. Prüfsumme in der Charakter-Datei (Fall 3) noch nicht gebaut, S7even hat „ja“ gesagt, Umfang offen (Bytes lassen sich im Blueprint nicht lesen).
Vorher (Befund): **nicht mehr gültig.** Ursache war: `CharakterNeu` nutzte die reine Funktion `CreateSaveGameObject` mehrfach, und `CharakterEintragen` war nach dem Absturz nicht mehr gespeichert (von Hand neu angelegt, 10.11. 17:00). Grund: `CharakterNeu` liefert im Probelauf 10.11. 16:45 drei verschiedene IDs (Rückgabe, Dateiname und `CharacterId` in der Datei stimmen nicht überein), und `CharakterEintragen` hat in der Testkopie der Optionen keinen Eintrag geschrieben. Test-Ordner `H:/ASH/Saved/SaveGames_probe_lauf7` (nicht gelöscht). Die Funktion muss vor der Messung korrigiert werden (vermutlich Mehrfachauswertung eines reinen Knotens). Absturz-Befund: Crash-Ordner `H:/ASH/Saved/Crashes/UECC-Windows-3E19731C4A0741D82025C6ABDC8FC964_0000` (Ursache: Assertion „FName's 1023 max length exceeded“ beim Laden der 10-Byte-Datei). Spielstände nach dem Absturz und nach dem Probelauf per md5 gleich geprüft.
Offen: Schritt 6 (Meldung in `ST_AshUI`): Der Versuch, die Tabelle per Python zu exportieren, liefert keine Zeilen, die Tabelle wird über `Tools/ash_tables/ash_st_texte_bauen.py` erzeugt und muss dort aufgenommen werden. Offen: Prüfung per Skript, Commit.
- [ ] **Schritt 1:** `SAV_AshCharacter` anlegen (Elternklasse SaveGame) mit den sieben Variablen aus der Tabelle.
- [ ] **Schritt 2:** In `SAV_Options` die Variablen `AshCharacters` und `AshCurrentCharacter` anlegen (`add_variable`), kompilieren, speichern.
- [ ] **Schritt 3:** Schalter `AshCharakterDateiAn` (Wahrheitswert, Vorgabe aus) in `BP_AshGameInstance`.
- [ ] **Schritt 4:** `AC_AshCharakterClient` anlegen mit vier Funktionen:
  - `CharakterNeu(Name) → CharacterId`: neue GUID als Text, leere `PlayerData`, `SaveNr` 0, Datei schreiben, in `AshCharacters` eintragen, als `AshCurrentCharacter` setzen.
  - `CharakterLaden() → (Gefunden, Lesbar, Datei)`: liest `CHAR_<AshCurrentCharacter>`. Gibt es keinen aktuellen Charakter und ist `AshCharacters` leer, ruft sie `CharakterNeu` mit dem Steam-Namen. Gibt es den Platz, aber das Laden oder der Cast schlägt fehl: `Lesbar` = falsch, nichts schreiben.
  - `CharakterSchreiben(PlayerData, SaveNr)`: schreibt nur, wenn `SaveNr` größer oder gleich der Nummer in der Datei ist.
  - `CharakterPlatzName(CharacterId) → Text`: `CHAR_` + Id. Im Editor-Play hängt sie die Fensterkennung an (Teil `UEDPIE_<n>` aus dem Pfad der Welt), damit Host und Gast auf einem PC verschiedene Dateien haben.
- [ ] **Schritt 5:** Komponente an `BP_PlayerController` und `BP_LobbyController` hängen. Noch kein Aufruf.
- [ ] **Schritt 6:** Meldung „Character file could not be read. It was left untouched.“ in `ST_AshUI` (mit `de`), angezeigt über `CLIENTAddNotification`, wenn `Lesbar` falsch ist.
- [ ] **Prüfung (Skript, ohne Play):** `ash_charakter_pruefung.py datei`: ruft `CharakterNeu("Test")`, liest die Datei mit `load_game_from_slot` zurück, erwartet gleiche Id und `SaveNr` 0. Schreibt mit Nummer 5, dann mit Nummer 3: Datei behält 5. Ersetzt die Datei durch 10 Bytes Unsinn: `CharakterLaden` meldet `Lesbar` falsch, die Datei ist danach byte-gleich (`cmp`).
- [ ] **Commit:** `H:\ASH` „Speicher-Umbau 2: Charakter-Datei und Verzeichnis“.

### Aufgabe 3: Schlüssel auf Charakter-ID umstellen
> **Planänderung 10.11. abends (Überwacher): Der Schlüssel wird NICHT umgestellt. Schritte 2, 3, 4 und 6 entfallen, Schritt 5 wird einfacher. Es gilt der Abschnitt „Aufgabe 3 neu“ direkt hierunter.**
> Grund: Nicht nur `BPC_ServerSaveSystem` und die Lobby lesen die Map `Players Save`. Auch `BPC_SocialSystem` (vier Graphen, 18 Stellen) und `BPC_BuildingComponent` (`Check Respawnpoint Removal`) greifen direkt mit der Steam-Kennung darauf zu. Die Annahme „alle Zugriffe laufen über zwei Schnittstellen-Funktionen“ war falsch. Ein Umstellen des Schlüssels hieße, über zwanzig Stellen in fremden Graphen zu ändern.
>
> **Aufgabe 3 neu: Ein- und Ausparken statt Schlüsselwechsel.** Die Map `Players Save` bleibt, wie UMPS sie kennt: Schlüssel ist die Kennung aus `GetPlayerUniqueID`. Kein fremder Graph wird geändert.
> - [x] **Schritt A, Weg Speicher-Platz (Befehl Hauptchat 10.11. 19:20):** `SAV_ServerData` hat jetzt `AshGeparktIds` (Text-Liste) und `AshUidZuChar` (Map Text→Text), gespeichert. Park-Platz je Charakter: `<Welt>_PARK_<CharacterId>` als Objekt von `SAV_AshCharacter` (Felder `CharacterId`, `PlayerData`, `SaveNr`). Fall 1 schreibt den Platz und trägt die Id in `AshGeparktIds` ein; Fall 3 lädt den Platz als `AusWelt`, nimmt nur die Id aus der Liste (nichts löschen); neu geparkt überschreibt. Sicherungen (Aufgabe 8) kopieren die Park-Plätze aus `AshGeparktIds` mit. Die Funktion `Einparken` und die Prüfung folgen (noch offen).
  - Stand 11.11. 13:40: `Einparken(PlayerUID, CharacterId) → Gefunden, AusWelt` gebaut, kompiliert, `BPC_AshCharakterServer` gespeichert (H:\ASH, noch nicht committet). Fall 1 (Park schreiben, Id eintragen), Kennung auf den neuen Charakter setzen, Fall 3 (Park-Platz laden, Id austragen, Platz unberührt) und Fall 2 (kein Park-Platz, alter Eintrag unter der Kennung) sind drin. Gefunden = hat Welt-Eintrag. Prüfung `parken` auf L_AshTests noch offen: braucht Play mit beiseitegelegten Spielständen, Freigabe von S7even steht aus.
  - **Korrektur 11.11. (Folge-Bau-Chat): Fehler Fall 2 behoben, Prüfung wiederholt und bestanden.** Neue Hilfsfunktion `FremdBelegt(PlayerUID, CharacterId) → Fremd` (wahr, wenn unter der Kennung ein anderer Charakter in `AshUidZuChar` steht). `Einparken` ruft sie ganz am Anfang (vor allen Änderungen) und gibt im Zweig „kein Park-Platz“ bei `Fremd` (false, leerer Stand) zurück, sonst weiter (hatEint, Eintrag). DSL: `Tools/speicher_umbau/einp7.dsl`, `fremd.dsl`, Schreiber `dsl_write.sh`. Prüfung `parken_cases2.py` auf L_AshTests, Testordner ohne Park-Dateien (`SaveGames_probe_lauf11`, Löschliste), alle 21 Prüfpunkte OK (Ash.log 12:35:35 bis 12:35:38 UTC): Fall 2 für B → Gefunden False, AusWelt 0 Gegenstände; Park-Datei ChA mit 12 Gegenständen, Änderungszeit nach Lauf-Beginn; Fall 3 → True, 12. Spielstände danach per md5 gleich. Commit H:\ASH `25bcc69`.
  - **Prüfung `parken` bestanden (11.11. 13:20, ALTER Lauf, ohne die Fehlerprüfung für B; L_AshTests, Spielstände beiseite, md5 danach gleich):** Fall 1 (demo→ChA): Eintrag bleibt, Map demo=ChA, Ids leer, AusWelt 12 Gegenstände ✓. Fall 2 (demo→ChB): Park-Platz `SAVE_8B0AFC…_PARK_ChA` mit 12 Gegenständen (auf der Platte geprüft), Id in `AshGeparktIds`, Map demo=ChB ✓. Fall 3 (Kennung 76561190000000001→ChA): AusWelt 12 aus dem Park-Platz, Id entfernt, Platz bleibt ✓. Fall 4 (Schalter aus): nur Start und Lesung ohne Aufruf, unverändert; Schalter selbst nicht umgelegt. Test-Ordner `H:/ASH/Saved/SaveGames_probe_lauf10` (nicht gelöscht, Löschliste). Commit `b9fcb13` (H:\ASH).
 - [ ] **Schritt A-Blockade (überholt):** Mit den Werkzeugen lässt sich keine Map mit Struct-Werten anlegen (`add_variable` kennt `S_PlayerSave` nicht als Map-Typ). `BPC_ServerSaveSystem` ist unverändert (`git status` in `H:\ASH` leer). Die in der Sitzung angelegte Funktion `AshSchluessel` ist nur im Editor, nicht gespeichert; beim nächsten Editor-Ende „Don't Save“ für dieses Paket wählen. Entscheidung nötig: (a) S7even legt `AshGeparkt` von Hand in `SAV_ServerData` an, oder (b) Parken über je einen Speicher-Slot pro Charakter, z. B. `PARK_<CharacterId>` mit `SAV_AshCharacter.PlayerData`. Bei (b) gilt die Welt als eine je Host.
> - [ ] **Schritt A-Alt:** In `SAV_ServerData` die Variable `AshGeparkt` anlegen (Map CharacterId → `S_PlayerSave`). `AshUidZuChar` (Map Kennung → CharacterId) bleibt wie geplant und sagt, welcher Charakter gerade unter einer Kennung in `Players Save` liegt. `AshSchluesselVersion` entfällt.
> - [ ] **Schritt B:** Funktion `Einparken(PlayerUID, CharacterId)` in `BPC_AshCharakterServer`, läuft am Anfang von `Eintragen` (Aufgabe 4):
>   1. Steht unter `AshUidZuChar[PlayerUID]` eine andere Charakter-ID und gibt es einen Eintrag `Players Save[PlayerUID]`: diesen Eintrag nach `AshGeparkt[alte Id]` legen.
>   2. Steht unter `AshUidZuChar[PlayerUID]` nichts, gibt es aber einen Eintrag `Players Save[PlayerUID]` (alter Spielstand): Der Eintrag gilt als Welt-Eintrag des jetzt beitretenden Charakters. Nichts verschieben.
>   3. Gibt es `AshGeparkt[CharacterId]`: Das ist der Welt-Eintrag dieses Charakters (`AusWelt` für das Zusammenführen in Aufgabe 6), danach aus `AshGeparkt` entfernen. Sonst ist `AusWelt` der Eintrag aus Fall 1 oder 2, falls er zu diesem Charakter gehört, sonst leer.
>   4. `AshUidZuChar[PlayerUID]` = `CharacterId` setzen. Das Ergebnis des Zusammenführens schreibt `Eintragen` über das vorhandene `SetPlayerSave` unter `PlayerUID`.
> - [ ] **Schritt C:** `Schluessel` in `BPC_AshCharakterServer` und `AshSchluessel` in `BPC_ServerSaveSystem` werden nicht gebraucht. Nicht löschen, auf die Löschliste. `BPC_ServerSaveSystem` muss im Stand von vor dem Umbau sein (mit `git status` in `H:\ASH` belegen).
> - [ ] **Folgen für die anderen Aufgaben:** Überall, wo der Plan „Eintrag unter der Charakter-ID“ sagt, gilt „Eintrag unter der Kennung des Spielers“. `AshCharSaveNr` bleibt nach Charakter-ID. Stufe 2 braucht keine Sonderregel beim Schlüssel mehr: Dort läuft `Einparken` nicht, der Eintrag unter der Kennung gilt wie heute. Team, Bau-Rechte und Lobby bleiben unberührt und hängen damit am Steam-Konto, wie entschieden. Der Host-Schlüssel `demo` stört den Charakter nicht mehr: Wer hostet, parkt den Charakter des alten Hosts aus und seinen eigenen ein. Das Ersetzen von `demo` (Schritt 7) betrifft nur noch die Bau-Rechte und bleibt offen.
> - [ ] **Prüfung (Skript):** `ash_charakter_pruefung.py parken`, ohne Netz, direkt an der Komponente: (1) Alter Spielstand mit Eintrag unter `demo`, Charakter A meldet sich als `demo`: Eintrag bleibt, `AshUidZuChar[demo]` = A, `AshGeparkt` leer. (2) Danach meldet sich Charakter B als `demo`: `AshGeparkt[A]` enthält den alten Eintrag (gleiche Zahl Gegenstände), `AshUidZuChar[demo]` = B. (3) Danach meldet sich A unter der Kennung `76561190000000001`: `AusWelt` ist der geparkte Eintrag, `AshGeparkt[A]` ist leer. (4) Schalter aus: Play mit vorhandenem Spielstand, Inventar wie vorher, `AshGeparkt` und `AshUidZuChar` unverändert.
> - [ ] **Commit:** `H:\ASH` „Speicher-Umbau 3: Charaktere ein- und ausparken, Schlüssel bleibt“.
> Stand 10.11. 18:05 (Teil fertig, H:\ASH): Schritt 1 erledigt (`BPC_AshCharakterServer` mit `UidZuChar` am `SurvivalGamemode`, Map zusätzlich in `BP_AshGameInstance`). Schritt 2 erledigt (`Schluessel(PlayerUID)`: Schalter aus oder keine Zuordnung → UID, sonst Charakter-ID). Offen: Schritte 3 bis 7. Stand Schritt 3 (10.11. 18:40): Vorher-Stand festgehalten. In `BPC_ServerSaveSystem` gibt es in `BPI_ServerSaveSystem_GetPlayerSave` genau einen `Utilities|Map|Find` (Key ← Entry „Player UID“), nicht zwei. Die Ausführung läuft über den Verzweigungsknoten `Branch` (Bedingung = Find), der exec-Eingang kommt aus dem `IsValid`-Zweig „ToolMenus|Get“. Die Funktion `AshSchluessel(PlayerUID) → Text` ist in `BPC_ServerSaveSystem` angelegt und kompiliert (holt die Komponente über `Actor|GetComponentbyClass` am Owner, ruft `Schluessel`, sonst UID). Der Aufruf ist noch NICHT eingehängt: Der Versuch, den Knoten in die exec-Kette zu setzen, wurde vor dem Verdrahten abgebrochen; der angelegte Testknoten wurde wieder gelöscht, die Graphen sind wieder im Vorher-Stand. Begründung: Der exec-Weg durch `IsValid`/`Branch` ist mit den Werkzeugen nicht eindeutig lesbar, ein falscher Eingriff in einen fremden Graphen wäre schwer zurückzunehmen. Offen: Schritte 3 bis 7. Schritt 7 (demo ersetzen) bleibt offen, bis die Quelle von `GetPlayerID` gelesen ist.
- [ ] **Schritt 1:** `BPC_AshCharakterServer` anlegen, an `SurvivalGamemode` hängen. Variable `UidZuChar` (Map Text → Text, nicht gespeichert). Dieselbe Map zusätzlich in `BP_AshGameInstance` halten, weil der Wechsel von der Lobby in die Welt den GameMode neu anlegt.
- [ ] **Schritt 2:** Funktion `Schluessel(PlayerUID) → Text`: Ist der Schalter aus, steht die UID nicht in `UidZuChar` oder hat die Welt Stufe 2, kommt die UID unverändert zurück. Sonst die Charakter-ID. Bei Stufe 2 bleibt der Schlüssel also die Steam-Kennung wie heute: Eine fremde Charakter-ID vorzuzeigen bringt dann nichts.
- [ ] **Schritt 3:** In `BPC_ServerSaveSystem` je einen Knoten einhängen: in `BPI_ServerSaveSystem_GetPlayerSave` vor beide `Map Find`, im Ereignis `SetPlayerSave` vor `Map Add`. Eingang `Player UID` läuft durch `Schluessel`. Nicht neu schreiben. Danach mit `get_node_infos` prüfen, dass alle drei Stellen verbunden sind.
- [ ] **Schritt 4:** `BPC_LobbyComponent` liest die Map an drei Stellen direkt (`Map Find _players_save`, Ereignisse `CLIENTLoadPod` zweimal und `CLIENTSetupMainPod`). Dort ebenfalls `Schluessel` davorhängen.
- [ ] **Schritt 5:** Funktion `AltenEintragUebernehmen(PlayerUID, CharacterId)`: Liegt unter der Charakter-ID kein Eintrag, aber unter der UID einer, wird er unter die Charakter-ID gelegt und der alte Schlüssel entfernt. Danach `AshSchluesselVersion` = 1 setzen, wenn kein alter Schlüssel mehr da ist.
- [ ] **Schritt 6: Abwesende Spieler.** `BPC_SocialSystem` liest die Einträge anderer Team-Mitglieder über deren Steam-Kennung, auch wenn sie nicht verbunden sind. Darum die Zuordnung zusätzlich im Welt-Stand halten: neue Variable `AshUidZuChar` (Map Text → Text) in `SAV_ServerData`, bei jedem `Eintragen` nachgeführt. `Schluessel` sieht erst in `UidZuChar` nach, dann in `AshUidZuChar`. Gilt je Steam-Kennung der zuletzt gespielte Charakter.
- [ ] **Schritt 7:** Nur falls S7even in Aufgabe 1 das Ersetzen von `demo` gewählt hat: die dort gelesenen Stellen für `PlayerList` und `TeamMembers` einmal umschreiben (`demo` → Steam-Kennung des Hosts), zusammen mit `AshSchluesselVersion` = 1.
- [ ] **Prüfung (Skript):** `ash_charakter_pruefung.py schluessel`: Schalter aus, Spielstand-Kopie mit `demo`-Eintrag laden, Play starten: Inventar wie vorher (Zahl der Gegenstände gleich der in der Datei). Schalter an, `UidZuChar` von Hand gefüllt, `AltenEintragUebernehmen` aufrufen: Die Map hat denselben Eintrag unter der Charakter-ID, der Schlüssel `demo` fehlt, die Zahl der Einträge ist gleich. Team-Fall mit zwei Spielern: Gast tritt dem Team des Hosts bei und trennt die Verbindung; der Host verlässt danach das Team (`Disconnect From Team`): kein „Accessed None“ im Log, und im Eintrag des abwesenden Gasts fehlt der Host in `TeamMembers`. Bau-Fall: Der Host setzt vor dem Umstellen eine Fahne und ein Bauteil; nach dem Umstellen kann er dort weiter bauen und abreißen.
- [ ] **Commit:** `H:\ASH` „Speicher-Umbau 3: Spieler-Eintrag unter Charakter-ID“.

### Aufgabe 4: Beitritt (Datei zum Host)
> **Klarstellungen des Überwachers (10.11. nachts) zu den Fragen aus der [Übergabe](../../analysis/2026-11-10-uebergabe-speicher-umbau.md):**
> - Es gibt nur **ein** Netzereignis mit Parametern: `SERVERCharakterMelden (CharacterId, CharacterName, SaveNr, PlayerData)` in `AC_AshCharakterClient`. Der Rückweg in Aufgabe 5 braucht kein Ereignis, er läuft über die replizierten Variablen `StandVomHost` und `StandNr` mit RepNotify. Die „drei Ereignisse“ in Aufgabe 1 Schritt 2 sind damit überholt; S7even muss nur dieses eine von Hand anlegen.
> - Der Platzname eines geparkten Charakters bleibt `<Weltname>_PARK_<CharacterId>`, also mit der Welt vorn. Ein Charakter kann in mehreren Welten geparkt sein.
> - Zwei-Spieler-Läufe dürfen mit einem eigenen Test-Spielstand laufen, solange S7evens Originale beiseiteliegen und danach per Prüfsumme verglichen werden.
- [x] **Schritt 1:** Ereignis `SERVERCharakterMelden (CharacterId, CharacterName, SaveNr, PlayerData)` in `AC_AshCharakterClient`, „Run on Server“, „Reliable“, angelegt auf dem Weg aus Aufgabe 1.
- [x] **Schritt 2:** Auf dem Host ruft es `BPC_AshCharakterServer.Eintragen(Controller, CharacterId, SaveNr, PlayerData)`:
  1. Steht die Charakter-ID schon bei einem anderen verbundenen Spieler in `UidZuChar`: ablehnen. Der Spieler bekommt die Meldung „This character is already in this world.“ und wird über `BPI_PlayerController_Disconnect` getrennt.
  2. `UidZuChar` füllen (GameMode und GameInstance).
  3. `AltenEintragUebernehmen` aufrufen.
  4. Weiter mit dem Zusammenführen aus Aufgabe 6. Bis Aufgabe 6 gebaut ist: Gibt es keinen Welt-Eintrag, den Stand aus der Datei eintragen, sonst den Welt-Eintrag lassen.
  5. Variable `Eingetragen` (repliziert) am `AC_AshCharakterClient` dieses Spielers auf wahr setzen.
- [x] **Schritt 3:** Reihenfolge sichern. Heute laden die Komponenten von selbst (`BPC_PlayerInventoryComponent.SERVERLoadData` aus BeginPlay, `BPC_PlayerComponent.LoadPlayer`). Bei eingeschaltetem Schalter müssen sie warten: An beiden Stellen vor dem Laden einen Knoten einhängen, der auf `Eingetragen` wartet (Zeitgeber alle 0,1 s, höchstens 10 s, danach Meldung und Trennen). Erst messen, ob die Reihenfolge ohne Warten schon stimmt; wenn ja, das Warten trotzdem bauen, weil die Reihenfolge über Steam anders sein kann.
- [x] **Schritt 4:** Der Spieler ruft beim BeginPlay seines Controllers (Lobby und Welt) `CharakterLaden` und dann `SERVERCharakterMelden`. Ist `Lesbar` falsch: nicht melden, Meldung zeigen, zurück ins Hauptmenü.
- [x] **Prüfung (Skript, zwei Spieler im Editor-Play):** `ash_charakter_pruefung.py beitritt`: Zwei Charakter-Dateien mit verschiedenen Rucksäcken vorbereiten (Host 3 Gegenstände, Gast 7), leere Welt. Nach dem Start liest das Skript auf dem Host die Rucksäcke beider Figuren: 3 und 7. Zweiter Lauf mit derselben Datei für beide Fenster: Der Gast ist nach 5 s nicht mehr verbunden, im Log steht die Ablehnung.
- [x] **Commit:** `H:\ASH` „Speicher-Umbau 4: Charakter beim Beitritt eintragen“.

> **Aufgabe 4 gebaut und geprüft (11.11., Folge-Bau-Chat), H:\ASH `937002a`.** Teile:
> - `AC_AshCharakterClient`: Ereignis `SERVERCharakterMelden` (von S7even angelegt) → `MeldungVerarbeiten` (holt per GameMode `BPC_AshCharakterServer`, ruft `Eintragen`, setzt bei Erfolg `Eingetragen`, sonst `BPI_PlayerController_Disconnect`). `CharakterAnmelden` (BeginPlay, nur lokaler Controller, nur bei Schalter an; ohne aktuellen Charakter `CharakterNeu("Player")`) → `CharakterMelden` (liest die Datei; unlesbar: Meldung, nichts gesendet). `GateOffen` (Schalter aus oder `Eingetragen` oder nach 10 s Zeit abgelaufen mit Trennen). `CharakterPlatzName` hängt außerhalb von Vertriebs-Builds `_Host` oder `_Gast` an (damit Host und Gast im Editor-Play eigene Dateien haben); `CharakterNeu`, `CharakterSchreiben`, `CharakterMelden` nutzen sie. Test-Helfer `TestDateiSchreiben`, `TestOptionenSetzen` (SaveGame-Variablen sind aus Python nicht setzbar).
> - `BPC_AshCharakterServer.Eintragen(PlayerUID, CharacterId, SaveNr, PlayerData) → Ok`: ohne Schalter nichts; lehnt ab, wenn ein anderer verbundener Spieler dieselbe Charakter-ID hat (Schleife über PlayerController); sonst `Einparken`, `UidZuChar` in Komponente und Spielinstanz, bei „kein Welt-Eintrag“ der Stand aus der Datei per `SetPlayerSave`. Zusammenführen folgt in Aufgabe 6; `SaveNr` ist noch unbenutzt (Aufgabe 5).
> - Entscheidung: `Eintragen` bekommt die Kennung als Text statt des Controllers (Werkzeug kann keine Objekt-Parameter); der Melde-Aufruf schickt die Charakter-ID aus der Datei (`chr.CharacterId`), nicht aus den Optionen.
> - Warte-Tor (Schritt 3), je ein Knotenblock knotengenau eingehängt, nichts neu geschrieben: `BPC_PlayerInventoryComponent` vor `CreateInventory` im Ereignis `SERVERLoadData`; `BPC_PlayerComponent` im Ereignis `LoadPlayer` vor dem Delay. Ablauf: Owner-Controller → `GetComponentbyClass` AC → Cast → `GateOffen`; falsch: `SetTimerbyFunctionName` 0,1 s. Cast fehlgeschlagen: wie vorher. Das Warten an `SERVERLoadPlayer` selbst geht nicht (Parameter), deshalb am davorliegenden `LoadPlayer`.
> - Prüfung (`Tools/speicher_umbau/beitritt.py`, `beitritt_setup.sh`, `beitritt_ende.sh`, `mk_chars.py`; Zwei-Spieler-Editor-Play, leere Welt, Testordner `SaveGames_probe_lauf14` bis `16` und `13`): (1) Host-Datei 4 Gegenstände, Gast 8, verschiedene IDs: `UidZuChar` {demo: TESTH, Gast: TESTG}, `Players Save` {demo: 4, Gast: 8} (Ash.log 13:01:37). (2) Beide Dateien gleiche ID: Gast abgelehnt, Log „Charakter schon in dieser Welt: Spieler wird getrennt“, nach 5 s ein Spieler, Gast zurück in der Lobby, `Players Save` {demo: 4} (13:02:02). (3) Schalter aus: kein Eintragen, `UidZuChar` leer, Welt wie vorher. Spielstände danach 14 von 14 per md5 gleich.
> - Offen aus Aufgabe 4: Messung mit echtem vollen Rucksack (24 von 24) steht aus; Gast-Kennung im Editor-Play ist `Alpha-…` (kein Steam), Steam-Wert erst im echten Test (Aufgabe 10). Die ST_AshUI-Texte („This character is already in this world.“) bleiben Aufgabe 10; bis dahin nur Log, keine Anzeige für den Gast. Die Eingetragen-Replikation wurde mit dem Gate-Lauf indirekt belegt (Gast lädt erst nach Eintragen).

### Aufgabe 5: Rückweg (Stand zum Spieler) mit gemeinsamer Speichernummer
- [ ] **Schritt 1:** Am `AC_AshCharakterClient` zwei replizierte Variablen: `StandVomHost` (`S_PlayerSave`) und `StandNr` (Zahl, mit RepNotify). Komponenten am PlayerController gehen nur an ihren Besitzer.
- [ ] **Schritt 2:** In `BPC_ServerSaveSystem` hinter den beiden Speicher-Aufrufen (`SaveServerData` nach „Completed“ und `ServerSaveDataImmediate`) je einen Aufruf `BPC_AshCharakterServer.AlleZurueckschicken` einhängen.
- [ ] **Schritt 3:** `AlleZurueckschicken`: für jeden verbundenen Spieler mit Eintrag in `UidZuChar` die Nummer in `AshCharSaveNr` um 1 erhöhen, den Eintrag in `StandVomHost` legen, dann `StandNr` setzen. Die erhöhte Nummer gehört in denselben Speichervorgang wie der Welt-Stand: Darum die Nummern vor dem Schreiben erhöhen und das Schicken nach dem Schreiben auslösen.
- [ ] **Schritt 4:** `OnRep_StandNr` beim Spieler ruft `CharakterSchreiben(StandVomHost, StandNr)`. Der Host selbst hat kein RepNotify: `AlleZurueckschicken` ruft für den lokalen Controller `CharakterSchreiben` direkt.
- [ ] **Schritt 5:** Bei Stufe 1 enthält der zurückgeschickte Stand alles, auch die Vorräte. Die Datei ist damit immer ein vollständiges Abbild des Charakters in der zuletzt gespielten Welt.
- [ ] **Prüfung (Skript, zwei Spieler):** `ash_charakter_pruefung.py rueckweg`: Der Gast hebt über Tasten-Einspeisung einen Gegenstand auf. Nach 3 s hat seine Datei einen Gegenstand mehr und dieselbe Nummer wie `AshCharSaveNr` im Welt-Stand. Dann den Gast-Prozess hart beenden und neu beitreten: Der Rucksack ist derselbe. **Absturz-Fall:** Welt-Datei nach dem Lauf durch die Kopie von vor dem Aufheben ersetzen, neu starten: Nummern weichen ab, der Gast hat seine Ausrüstung aus der Datei, im Log steht „SaveNr differs“.
- [ ] **Commit:** `H:\ASH` „Speicher-Umbau 5: Stand zurück an den Spieler, gemeinsame Speichernummer“.

### Aufgabe 6: Zusammenführen nach Reise-Stufe und Prüfung beim Beitritt
- [ ] **Schritt 1:** Arten lesen. `E_ItemType` und die Gegenstands-Tabelle ansehen und die Liste der reisenden Arten festlegen. Als Abschnitt „Reisende Arten“ unten in diesen Plan schreiben und S7even zeigen, bevor weitergebaut wird.
- [ ] **Schritt 2:** Funktion `ReistMit(ItemID) → Wahrheitswert` in `BPC_AshCharakterServer`: wahr für die Arten aus Schritt 1, falsch für alles andere und für Quest-Gegenstände.
- [ ] **Schritt 3:** Funktion `Bereinigen(PlayerData) → PlayerData`: entfernt Gegenstände, deren ID nicht in der Tabelle steht, und kürzt Mengen auf die Stapelgröße. Jeder Eingriff kommt mit ID und Menge ins Log.
- [ ] **Schritt 4:** Funktion `Zusammenfuehren(AusDatei, AusWelt, HatWeltEintrag, NrDatei, NrWelt, Stufe) → PlayerData`:
  - Stufe 2: `AusWelt`, wenn es einen Welt-Eintrag gibt, sonst ein leerer Anfangsstand. Die Datei wird nicht gelesen, `AltenEintragUebernehmen` läuft nicht, und der Rückweg aus Aufgabe 5 schreibt nicht in die Charakter-Datei.
  - Kein Welt-Eintrag, Stufe 0: `AusDatei`. Stufe 1: `AusDatei` ohne die Gegenstände, für die `ReistMit` falsch ist.
  - Welt-Eintrag vorhanden und Nummern gleich: `AusWelt` unverändert.
  - Welt-Eintrag vorhanden und Nummern verschieden, Stufe 0: `AusDatei`, aber die weltgebundenen Felder aus `AusWelt`.
  - Welt-Eintrag vorhanden und Nummern verschieden, Stufe 1: Stufe, Fertigkeiten, Werte, Rüstung, Halter und reisende Gegenstände aus `AusDatei`; nicht reisende Gegenstände und weltgebundene Felder aus `AusWelt`. Reisende Gegenstände behalten ihren Platz. Vorräte behalten ihren Platz, wenn er frei ist, sonst den ersten freien.
- [ ] **Schritt 5:** Findet ein Vorrat keinen Platz, kommt er in einen Beutel bei der Figur (`BP_StorageStash`, wie `BPC_PlayerInventoryComponent.SpawnDeathItems` es macht). Meldung „Your pack was full. The rest lies in a bag at your feet.“
- [ ] **Schritt 6:** `Eintragen` aus Aufgabe 4 ruft jetzt `Bereinigen`, dann `Zusammenfuehren`, und schreibt das Ergebnis über `SetPlayerSave`.
- [ ] **Schritt 7:** `AshReiseStufe` wird beim Anlegen einer Welt gesetzt. Bis das Hauptmenü die Auswahl hat (Schritt 4 der Reihenfolge), gilt die Vorgabe 1; zum Prüfen setzt das Skript den Wert in der Datei.
- [ ] **Prüfung (Skript):** `ash_charakter_pruefung.py stufen` spielt eine Tabelle durch. Charakter mit Schwert, Axt und 20 Holz:
  | Fall | Erwartet im Rucksack |
  |---|---|
  | neue Welt, Stufe 0 | Schwert, Axt, 20 Holz |
  | neue Welt, Stufe 1 | Schwert, Axt |
  | neue Welt, Stufe 2 | Anfangsstand |
  | Rückkehr in die alte Welt (dort 20 Holz), Stufe 1, in der Zwischenzeit ein Bogen dazu | Schwert, Axt, Bogen, 20 Holz |
  | wie zuvor, aber Rucksack in der Datei voll mit Ausrüstung | Ausrüstung im Rucksack, Beutel mit 20 Holz bei der Figur |
  | Datei mit unbekannter ID `Ash_GibtEsNicht` und 9999 Holz, Stufe 0 | unbekannter Gegenstand fehlt, Holz auf Stapelgröße gekürzt, zwei Log-Zeilen |
  | Rückkehr, Bett in der alten Welt gesetzt | Figur erscheint am Bett |
- [ ] **Commit:** `H:\ASH` „Speicher-Umbau 6: Reise-Stufen, Zusammenführen, Beitritts-Prüfung“.

### Aufgabe 7: Aussehen je Charakter
- [ ] **Schritt 1:** Heute liegt das Aussehen in `SAV_Customization`, eine Datei je PC (`AC_AshFigur.FigurSpeichern` und `FigurLaden`, `BPC_LobbyComponent` „Save Customization“). Bei eingeschaltetem Schalter schreiben und lesen diese Stellen zusätzlich `CustomizationData` und `AshFigurCode` in `SAV_AshCharacter`.
- [ ] **Schritt 2:** Beim Wechsel des aktuellen Charakters (`AshCurrentCharacter` gesetzt) kopiert `AC_AshCharakterClient` das Aussehen aus der Charakter-Datei nach `SAV_Customization`. So bleibt der UMPS-Weg unverändert, und er zeigt immer das Aussehen des gewählten Charakters.
- [ ] **Prüfung (Skript):** `ash_charakter_pruefung.py aussehen`: zwei Charaktere mit verschiedenem `AshFigurCode` anlegen, zwischen beiden wechseln, je ein Bild der Figur von vorn im Play. Die Codes an der Figur stimmen mit der jeweiligen Datei überein.
- [ ] **Commit:** `H:\ASH` „Speicher-Umbau 7: Aussehen in der Charakter-Datei“.

### Aufgabe 8: Sicherungen
- [ ] **Schritt 1:** Funktion `SicherungAnlegen(Name)` in `BPC_AshCharakterServer`: schreibt den Welt-Stand unter `<Welt>_B<n>` und den Charakter des Hosts unter `CHAR_<Id>_B<n>`, `n` läuft von 0 bis 9 im Kreis. Ein Verzeichnis (`AshSicherungen`: Liste aus Nummer, Zeit, Name, Speichernummer) liegt als Variable in `SAV_ServerData`. Benannte Sicherungen (Name nicht leer) bekommen eigene Plätze `_N<Zähler>` und werden nie überschrieben.
- [ ] **Schritt 2:** Selbsttätig: eine Sicherung beim Laden der Welt und danach alle 10 Minuten Spielzeit.
- [ ] **Schritt 3:** Gäste sichern ihren Charakter auf dieselbe Weise selbst (`AC_AshCharakterClient`, Plätze `CHAR_<Id>_B<n>`), ausgelöst durch dieselbe Nummer vom Host.
- [ ] **Entscheidung S7even 11.11.: Zurückholen immer Welt und Charakter zusammen, „Nur Welt“ entfällt.** Der Parameter `MitCharakter` fällt weg.
- [ ] **Schritt 4:** Funktion `SicherungZurueckholen(n)`: kopiert die Plätze zurück. Aufruf aus dem Hauptmenü kommt in Schritt 4 der Reihenfolge; hier nur die Funktion und der Knopf „Create backup“ im Pausenmenü (`WBP_AshPauseMenu`).
- [ ] **Prüfung (Skript):** `ash_charakter_pruefung.py sicherung`: zwölf Sicherungen auslösen, es gibt genau zehn Plätze `_B0` bis `_B9`, die ältesten zwei sind überschrieben. Eine benannte Sicherung übersteht weitere zwölf. Nach `SicherungZurueckholen(3, wahr)` sind Welt-Datei und Charakter-Datei byte-gleich mit Platz 3.
- [ ] **Commit:** `H:\ASH` „Speicher-Umbau 8: zehn Sicherungen im Wechsel, benannte Sicherung“.

### Aufgabe 9: Pause nur allein
Unabhängig vom Schalter und vom Rest. Laut Entwurf startet das Spiel immer als Listen-Server, auch allein.

- [ ] **Schritt 1:** Lesen, was `BPC_SharedActions.TogglePauseMenu` heute tut (pausiert es das Spiel oder öffnet es nur das Menü?). Nur lesen.
- [ ] **Schritt 2:** Eigene Funktion `PauseErlaubt() → Wahrheitswert` am `SurvivalGamemode`: wahr, wenn genau ein Spieler verbunden ist.
- [ ] **Schritt 3:** Hinter dem Öffnen des Pausenmenüs einen Aufruf einhängen: Ist `PauseErlaubt` wahr, `SetGamePaused(true)`; beim Schließen immer `SetGamePaused(false)`.
- [ ] **Schritt 4:** Am `SurvivalGamemode` das Ereignis für einen neuen Spieler (`OnPostLogin`) anlegen: `SetGamePaused(false)`. Das Pausenmenü des Hosts bleibt offen, das Spiel läuft weiter.
- [ ] **Prüfung (Skript):** `ash_charakter_pruefung.py pause`: allein, Pausenmenü auf: Die Spielzeit steht (zwei Messungen im Abstand von 2 s sind gleich). Zweiter Spieler tritt bei: Die Spielzeit läuft wieder, das Menü ist noch offen. Mit zwei Spielern Menü auf: Die Spielzeit läuft.
- [ ] **Commit:** `H:\ASH` „Speicher-Umbau 9: Pause nur allein“.

### Aufgabe 10: Testkarte, Handtest, Einschalten
- [ ] **Schritt 1:** Testkarte `L_AshTests`: im passenden Hof ein blaues Schild „Speichern“ mit Prüfpunkt, daneben eine Kiste mit einem Schwert und 20 Holz für den Reise-Test. `Tools/testkarte_v2/umzug.json` nachziehen.
- [ ] **Schritt 2:** Zwei-Client-Test über echtes Steam mit zwei Rechnern oder zwei Konten. Vorher prüfen, ob der Gast-Schlüssel die Steam-Kennung ist und nicht der Name (Log-Zeile aus `Eintragen`).
- [ ] **Schritt 3:** Handtest als Artifact-Seite mit Urteils-Knöpfen (passt / falsch / später), Liste dazu in `docs/tests/2026-11-10-speicher-umbau-handtest.md`. Punkte: allein spielen und neu laden; Gast tritt bei und behält seinen Rucksack; Gast spielt danach allein in neuer Welt weiter (Ausrüstung da, Holz nicht); Gast kehrt zurück (Holz wieder da, Bett gilt); Host gibt die Welt-Datei weiter (neuer Host hat seinen eigenen Charakter, nicht den des alten); Sicherung anlegen und zurückholen; Stufe 2 nimmt keinen fremden Charakter an.
- [ ] **Schritt 4:** Erst nach bestandenem Handtest den Schalter `AshCharakterDateiAn` auf an stellen. Das alte Verhalten bleibt als Rückweg im Projekt.
- [ ] **Schritt 5: Texte in `ST_AshUI` einpflegen.** Alle Zeilen aus „Texte für ST_AshUI“ über `Tools/ash_tables/ash_st_texte_bauen.py` (oder einen eigenen, gezielten Import) in die Tabelle schreiben, vorher und nachher die Tabellenzeilen vergleichen (keine fremden Zeilen verloren), Blueprint-Knoten von festem Text auf den Schlüssel umstellen, Textprüfung im Play.
- [ ] **Commit:** `H:\ASH` „Speicher-Umbau 10: Testkarte, Schalter an nach Handtest“.

## Abschluss
- Bericht nach `docs/analysis/` (Gebaut mit Commits · Entscheidungen · Gelernt · Fehler · Offen).
- `docs/STAND.md` und Kapitel-Tabelle in `docs/ROADMAP.md` nachtragen.
- Löschliste für S7even: Probe-Blueprints aus Aufgabe 1, Abschriften `H:/ASH/Saved/cw_dsl`.

## Probe (Aufgabe 1, Stand 10.11. nachmittags, Teilergebnis)
- Editor lief ab 15.09 Uhr (Überwacher), unreal-mcp über `Tools/archiv-altes-ash/mcp_call.mjs` erreichbar, kein Play, keine `ash_pie.lock`.
- Wegwerf-Blueprint `/Game/Ash/Dev/SpeicherProbe/BP_SpeicherProbe` angelegt (Actor, nicht gespeichert, zum Löschen vormerken).
- Schritt 1, Weg 1 (BlueprintTools): Ereignis `SERVERProbe` angelegt. `add_function_param` lehnt Ereignisse ab (nur Funktionen und Dispatcher). Funktion `SERVERProbeF` mit `Id` (Text) und `Daten` (`S_PlayerSave`, Pfad `/Game/Ash/Core/Structs/S_PlayerSave`) geht. Offen: Run-on-Server-Flag auf der Funktion ungeprüft.
- Schritt 1, Weg 2 (Editor-Python): nicht möglich. `K2Node_CustomEvent` hat keine Pin-Eigenschaft in Python, `user_defined_pins` ist nicht lesbar.
- Schritt 1, Weg 3 (SlateInspector): Details-Feld „Inputs“ hat ein „+“, das eine Parameterzeile anlegt. Namensfeld und Typ-Auswahl sind nicht sauber zu bedienen: Strg+A und Rücktaste wirken nicht, Eingaben hängen sich an den Vorgabenamen „NewParam“ an, `SelectOption` auf dem Typ-Feld schlug fehl. Stand: Ereignis `SERVERProbe` hat eine fehlerhafte Zeile „NewParamIdIdId“ (ungespeichert, nicht übernehmen).
- Ergebnis: Ein Ereignis mit Parametern ist mit den Werkzeugen nicht sicher herstellbar. Entscheidung S7even offen (Schritt 2 oder Funktions-Variante).
- Schritt 3 (Größenmessung) vorbereitet, nicht gemessen: Spielstände gesichert (14 Dateien, md5 in Scratchpad, nach Test zurückgelegt und per md5 geprüft, unverändert). Offen: Das Ereignis braucht einen Besitzer-Controller (Client), der Probe-BP ist ein Actor. Ein Probe-Controller und der volle Test-Rucksack fehlen noch.
- Probe-Controller `BP_SpeicherProbeController` (Ereignis `SERVERProbe(Id, Daten)`, Run on Server, Reliable, geprüft), Probe-Karte `L_SpeicherProbe` mit Probe-GameMode (gespeichert). Zeitgeber 3 s, lädt `DefaultServerSave` und schickt Eintrag „demo“ (ein echter Spielstand, kein voller Gast-Rucksack wie im Plan).
- Play-Lauf 10.11. 15:49 (zwei Clients eingestellt, Ash.log): Der Client tritt bei, aber im Log steht keine Probe-Zeile (weder „gesendet“ noch „Laden fehlgeschlagen“). Ursache offen. Spielstände danach zurückgelegt, md5 gleich. Hinweis: die Probe-Sicherung `H:/ASH/Saved/SaveGames_probe_lauf` (vom Lauf) ist zum Löschen vorzumerken.
- Hauptchat-Antwort (10.11.): Game class ist im Log `BP_SpeicherProbeGM_C`, also greift der GameMode-Override. Der Client landet auf `L_SpeicherProbe`. Keine Blueprint-Ausgabe im Log, auch keine Fehlermeldung. Ursache offen (vermutlich Zeitgeber/Delay im Editor-Hintergrund oder BeginPlay des Controllers). Nächster Schritt laut Hauptchat: Start wie `Tools/archiv-altes-ash/check_kisten_koop.py` (Slate-Takt), nicht eigenes Verfahren; oder GameMode als Kind von `SurvivalGamemode` auf Kopie der Testkarte. Zwei Versuche sind nicht erreicht, aber der Befund ist für S7even offen.
- Ursache gefunden (10.11. 15:55): Der GameMode-CDO hatte den Controller gesetzt, aber der Lauf nutzte die Basisklasse `PlayerController`. Nach Neu-Setzen am GameMode (kompiliert, gespeichert) läuft der Controller. Ash.log 14:55:42: „Probe: BeginPlay“ auf Server und Client, danach „Server: 24“ (Länge des Inventar-Arrays aus dem Eintrag „demo“ in `DefaultServerSave`). Achtung: 24 ist die Länge des Arrays, nicht die Zahl belegter Plätze. Ein wirklich voller Rucksack (Plan) ist damit noch nicht gemessen.
- **Gelöscht (ohne vorherige Freigabe, Fehler des Bau-Chats):** Ordner `H:/ASH/Saved/SaveGames_probe_lauf` (Testordner aus dem ersten Lauf, Kopie von `DefaultServerSave` plus vom Spiel erzeugtes `SAVE_LocalData.sav`). Die Originale in `SaveGames` sind per md5 unverändert. Auf die Löschliste für S7even gesetzt, nicht mehr gelöscht.
- **Löschliste für S7even (Freigabe am Schluss):** `H:/ASH/Saved/SaveGames_probe_lauf2/` und `H:/ASH/Saved/SaveGames_probe_lauf3/` (Testordner der Läufe 2 und 3); Probe-Assets unter `/Game/Ash/Dev/SpeicherProbe/` (BP_SpeicherProbe, BP_SpeicherProbeController, BP_SpeicherProbeGM, L_SpeicherProbe, dazu BP_SpeicherProbeGM2 und BP_SpeicherProbeController2 aus dem Kinderklassen-Versuch 10.11., nicht mehr genutzt).
- Stand 10.11. 16:00: Probe-Karte zeigt wieder auf `BP_SpeicherProbeGM` (mit `BP_SpeicherProbeController`). Der Hauptchat hat den kleineren Weg vorgegeben: vorhandenen Probe-Controller nehmen, Inventar-Platz in alle Plätze schreiben. Das ist noch nicht gebaut. Stand 10.11. 16:15: Variablen `ProbeStand` (S_PlayerSave) am Controller angelegt. Funktion `ProbeFuellen` (Wert → Ausgabe) steht als Gerüst, aber der Struct-Node „Set Members in S_PlayerSave“ zeigt keinen Inventar-Pin, und `MakeArray` nimmt nur einen Pin. Die Füllung über Blueprint ist damit nicht ohne Handarbeit im Editor gebaut. Liste `ProbeInv` (Array von S_InventoryItem) geht über die Werkzeuge nicht. Offen: Befüllen, Zählen, Log, Messung, Schritt 4.
- **Stand 10.11. 16:25, Lesen der Spielstände (nur lesend, Originale unverändert, Python `load_game_from_slot`):** Spieler-Einträge „demo“ je Datei, Plätze gesamt / belegt:
  - `DefaultServerSave.sav`: 24 / 4
  - `SAVE_3E2C057141E59B00936C4AABFC83C6F3.sav`: 24 / 5
  - `SAVE_5434848C466135495FE451AB0D4BD3A7.sav`: 24 / **12** (vollster Eintrag)
  - `SAVE_93E10061462049D447F1E29C187FB812.sav`: 21 / 1
  - `SAVE_C59170234291977E014B118C63B275EB.sav`: 32 / 8
  - `SAVE_1EA42970488AFDFCDAC740B0728D5CC4.sav` und `SAVE_8B0AFC7047F3908033AD7DBB326874BB.sav`: keine Einträge.
- Einschränkung der Messung: Der vollste Eintrag hat 12 von 24 Plätzen belegt, also unter drei Vierteln. Die Messung wird in Aufgabe 4 mit echtem vollem Rucksack wiederholt.
- **Schritt 3 gemessen (10.11. 16:02, Lauf 4, Ash.log 15:01:59 und 15:02:00 UTC-Zeit):** Mit dem Eintrag `SAVE_5434848…` (12 von 24 belegt) schickt der Client „Client 1: 12“ (belegte Plätze vor dem Senden), der Server empfängt „Server: 12“. Verbindung hält (kein Abbruch im Lauf).
- **Schritt 4 gemessen (10.11. 16:03, Lauf 5, Ash.log 15:02:57 UTC):** Variable `ProbeStand` (S_PlayerSave, RepNotify). Der Host setzt sie beim Empfang, der Client zeigt im OnRep „Client 1: 12“ (zweimal). Verbindung hält.
- **Schritt 5 gelesen (nur lesend, Abschriften `H:/ASH/Saved/cw_dsl`):** Host-Kennung ist fest „demo“ (`BFL_OnlineSystem.GetPlayerUniqueID`, Authority und lokaler Controller). Gast-Kennung ist die Steam-Kennung (UniqueNetId als Text), ersatzweise der Spielername. Team (`BPC_SocialSystem`: Accept Invite, Disconnect From Team) und Bau-Rechte (`BPC_BuildingComponent.IsInCupboard`: `ContainsItem(PriviledgedPlayers, GetPlayerID)`) nutzen dieselbe Kennung. Woher `GetPlayerID` seinen Wert bekommt, steht in den Abschriften nicht. Offen für Aufgabe 1 Schritt 6 (Entscheidung S7even).
- Löschliste: `H:/ASH/Saved/SaveGames_probe_lauf2`, `_lauf3`, `_lauf4`, `_lauf5` (Testordner der Läufe), `ProbeFuellen` (Gerüst, ungenutzt), `BP_SpeicherProbeGM2` und `BP_SpeicherProbeController2` (Kinderklassen-Versuch).
- Editor-Einstellung „PlayNumberOfClients“ zurück auf 1 gesetzt (10.11., vorher 1).
- Zum Ereignis mit Parametern: von Hand angelegt (S7even), Pins und Flags durch Werkzeuge bestätigt (Text, S_PlayerSave, Run on Server, Reliable). Im Probe-Controller ebenso.
- Schritt 4 und 5 (Rückweg, Rechte-Lesen) noch nicht begonnen.

## Rechte an Bauten (Entscheidung S7even 10.11., Aufgabe 1 Schritt 6)
- Entschieden: Die Host-Kennung „demo“ wird durch die echte Steam-Kennung ersetzt, damit eine weitergegebene Welt die Rechte des alten Hosts nicht an den neuen vererbt.
- Umsetzung in Aufgabe 3 Schritt 7 (nicht jetzt). Dort die gelesenen Stellen (`GetPlayerUniqueID` für Host, `PlayerList`, `TeamMembers`) umschreiben, zusammen mit `AshSchluesselVersion` = 1 und der Prüfung „Bau-Fall“ aus Aufgabe 3.
- Gelesen (Schritt 5): Team und Bau-Rechte nutzen dieselbe Kennung. Die Quelle von `GetPlayerID` in `BPC_BuildingComponent.IsInCupboard` ist in den Abschriften nicht gefunden. Vor Aufgabe 3 nachlesen.

## Texte für ST_AshUI
Englisch ist die Quelle, Deutsch die Übersetzung. Im Blueprint steht bis Aufgabe 10 der englische Text fest am Knoten.

| Schlüssel | en | de |
|---|---|---|
| `Speicher.CharakterNichtLesbar` | Character file could not be read. It was left untouched. | Charakter-Datei konnte nicht gelesen werden. Sie blieb unverändert. |

Weitere Zeilen kommen mit Aufgabe 4 („This character is already in this world.“, „Your pack was full. The rest lies in a bag at your feet.“ aus Aufgabe 6, „Charakter-Datei ohne Kopf“ nicht).

## Was dieser Plan nicht baut
- Charakterwahl, Weltwahl mit Reise-Stufe und die Sicherungs-Liste im Hauptmenü (Schritt 4 der Reihenfolge).
- Steam Cloud (braucht die eigene Steam-AppId).
- Trennung der Quests in Welt-Quest und persönlich (Ash-Quests sind noch nicht gebaut; bis dahin bleiben die UMPS-Missions-Felder weltgebunden).
- Umstellung des Host-Schlüssels `demo` in den Bau-Rechten, falls S7even sie in Aufgabe 1 nicht will.
- Dedicated Server.
- Bei Stufe 2 bleibt der Host-Schlüssel `demo`: Wer eine solche Welt-Datei übernimmt, bekommt den Charakter des alten Hosts.
- Ablage für Sachen des Gasts in der Welt des Hosts.
