# Übergabe: Speicher-Umbau (Charakter und Welt getrennt speichern)

Stand 10.11.2026, abends. Plan: [Speicher-Umbau](../superpowers/plans/2026-11-10-speicher-umbau.md). Entwurf: [Charakter und Welt getrennt speichern](../superpowers/specs/2026-11-10-charakter-welt-trennung-design.md).


## Nachtrag 11.11. abends (vierter Bau-Chat): Aufgaben 7 bis 9 und Speicher-Teile von 10 fertig
- **Gebaut (H:\ASH):** 7 Aussehen `e65ace0` (10/10), 8 Sicherungen + Knopf `32a1e96` (14/14 und Knopf-Test), 9 Pause `c27cc11` (16/16), 10-Texte `2e001ec`. Einzelheiten und Abweichungen im Plan unter den Blöcken „Aufgabe 7/8/9 gebaut und geprüft" und „Aufgabe 10, Speicher-Teile". **Offen von Aufgabe 10:** Testkarte, Handtest, Schalter an (nicht Teil dieses Auftrags).
- **Neue Hilfsmittel:** `lauf1.sh <skript.py> <Name>` (ein Spieler im Editor-Play, Spielstände beiseite und zurück, md5-Zeile am Ende; `EXTRA="Dateien"` legt zusätzliche Dateien in den Testordner), `dsl_write_ac.sh <Funktion> <dsl>` (schreibt in `AC_AshCharakterClient`), `einhaengen_ac.mjs` (Aufruf einer AC-Funktion hinter einem Knoten, optional Bool-Wert), `einhaengen_self.mjs`, `text_ersetzen.mjs` (fester Text → Tabellenschlüssel), `litsuche.mjs` (Knoten nach Pin-Wert), `setpin.mjs`, `ft.sh` (Knotentyp suchen).
- **Fallen:** (1) Die DSL setzt Code hinter einem `if` mit Cast-Zweig nicht fort (er hängt im `else`): Fortsetzungen in eigene Funktionen auslagern (`WeltRueck`, `ParkRueck`, `CharRueck`). (2) `Utilities|Map|Values` ist unrein und muss vor dem `return` an eine Variable gebunden werden. (3) Operatoren wie `Subtract`/`Equal` legen sich beim Anlegen auf einen falschen Typ (z. B. FrameNumber) fest: erst einen Int-Pin verbinden, dann stimmt der Typ. (4) Eigene Funktionen heißen als Knoten `CallFunction|<Name>`. (5) `Respawn Point` verschiebt die Figur nicht beim Laden, nur beim Neuerscheinen. (6) Das Hauptmenü legt oft `ash_pie.lock` an: vor jedem Lauf warten, bis sie weg ist; der Editor antwortet dann kurz nicht (`ue_remote.py --timeout 40`). (7) In `git add docs` landen Dateien anderer Chats: immer einzelne Pfade; die CSV `ash_st_texte.csv` enthält Zeilen des Hauptmenü-Chats (nur die eigenen mit `update-index` einstellen).
- **Hinweis an den Hauptmenü-Chat:** Beim Wechsel des Charakters im Menü `AC_AshCharakterClient.AussehenHolen` rufen; die Sicherungen-Seite nutzt `SicherungenLesen(Welt)` und `SicherungZurueckholen(Welt, Kürzel)` (schon eingebaut in `hm_backups.py`). Beim Zurückholen behält die Welt-Datei ihr aktuelles Verzeichnis.
- **Löschliste neu:** Testordner `SaveGames_probe_aussehen1–4`, `sicherung1–6`, `pause1–8`, `texte1`, `stufen2`, `stufe2a/b`, `rkA`, `rkB…rkB5`, `rkL`; Test-Helfer `TestCustSchreiben` (AC).

## Nachtrag 11.11. abends (dritter Bau-Chat): Aufgabe 6 fertig
- **Aufgabe 6:** gebaut und geprüft, H:\ASH `62c75ba`, 13 von 13 Prüfpunkten (`stufen.py`). Reisende Arten von S7even bestätigt (Pfeile und Munition bleiben in der Welt). **Nächste Aufgabe: 7 (Aussehen je Charakter).**
- **Fallen:** (1) `Eintragen` hat die Parameter in der Reihenfolge `CharacterId, SaveNr, PlayerUID, PlayerData` (für `call_method`). (2) Python-Feldname in `S_PlayerSave` mit Leerzeichen: `"Respawn Building"`. (3) Struct-Make in der DSL geht mit den vollen Pin-Namen samt GUID als Schlüsselwort. (4) Setter fremder Variablen mit Leerzeichen im Pin-Namen: Wert zuerst, Ziel danach (`SetInventorySize 30 ch`). (5) `Utilities|LoadClassAsset_Blocking` gibt es in Funktionen nicht, `Game|SpawnActorfromClass :Class "<Pfad>_C"` nehmen. (6) Ein anderer Chat (Hauptmenü) arbeitete trotz Editorsperre im Editor und startete Play; vor jedem eigenen Start `ash_pie.lock` und das Logende prüfen.
- **Löschliste neu:** `SaveGames_probe_lauf21`.

## Nachtrag 11.11. später Nachmittag (dritter Bau-Chat): Aufgabe 5 fertig
- **Aufgabe 5:** gebaut und geprüft, H:\ASH `01a3438`, Einzelheiten im Plan („Aufgabe 5 gebaut und geprüft“). Wichtigster Fund: `AC_AshCharakterClient` replizierte nicht („Component Replicates“ aus), jetzt an.
- **Nächste Aufgabe: 6.** Schritt 1 ist ein Haltepunkt: reisende Arten lesen, als Abschnitt „Reisende Arten“ in den Plan, S7even zeigen, erst dann weiterbauen.
- **Neue Hilfsmittel:** `einhaengen.mjs` (Aufruf einer `BPC_AshCharakterServer`-Funktion zwischen zwei exec-Pins), `rueckweg.py` (Modus 1 = Rückweg, 2 = Absturz-Fall nach Zurücklegen der `.nr1`-Kopien), `save_aufg5.py`, `stop_takt.py` (entfernt hängende Tick-Rückrufe über `gc`, beendet Play).
- **Fallen:** (1) SaveGame-Map-Variablen sind aus Python nicht setzbar, Einträge über `gm.call_method("BPI_ServerSaveSystem_SetPlayerSave", …)`. (2) Ein Fehler im Tick-Rückruf wiederholt sich jeden Frame; Prüfskripte mit try/except und Abmelden. (3) Gast-Kennung im Editor-Play wechselt je Lauf.
- **Löschliste neu:** `SaveGames_probe_lauf17` bis `lauf20`.

## Nachtrag 11.11. nachmittags (Folge-Bau-Chat): Aufgabe 3 sauber, Aufgabe 4 fertig
- **Aufgabe 3:** Fehler behoben (`FremdBelegt`, H:\ASH `25bcc69`), Prüfung `parken_cases2.py` 21 von 21 OK. **Aufgabe 4:** gebaut und im Zwei-Spieler-Play geprüft, H:\ASH `937002a`, Einzelheiten im Plan („Aufgabe 4 gebaut und geprüft“). Plan/STAND committet (G:\Game `8d38db103`).
- **Nächste Aufgabe: 5 (Rückweg).** Hilfsmittel: `Tools/speicher_umbau/mcp_call.mjs` (Kopie, das Original liegt im Archiv), `dsl_write.sh <Funktion> <dsl>` (BPC_AshCharakterServer), `gatebau.mjs`/`gatewire.mjs`/`pins.mjs` (Knoten anlegen, verdrahten, Pins ansehen), `beitritt_setup.sh verschieden|gleich`, `beitritt.py`, `beitritt_ende.sh <Name>` (Zwei-Spieler-Lauf mit Test-Charakter-Dateien, Schalter wird nur im Speicher auf an gesetzt und danach zurück, Spielstände beiseite und zurück), `save_aufg4.py` (speichert alle vier Pakete).
- **Fallen:** (1) Aufrufe aus `ue_remote.py` brauchen absolute Skriptpfade (`G:/Game/...`). (2) Node liest `/tmp` nicht, Dateien im Projektordner anlegen. (3) `python` in Git Bash hängt (Store-Stub). (4) `add_function_param` kennt keine Objekt-Typen (nur bool, int, float, byte, name, string, text, Vektoren); Structs über `add_struct_function_param` mit Pfad `/Game/.../S_X.S_X`. (5) Schnittstellen-Aufrufe mit Pin-Namen mit Leerzeichen nur positional. (6) Unreine Funktion in einem Ausdruck wird von der DSL herausgezogen (geht, aber prüfen). (7) SaveGame-Variablen lassen sich aus Python nicht setzen: Hilfsfunktion `TestDateiSchreiben`/`TestOptionenSetzen` am `AC_AshCharakterClient`. (8) Ein abgelehnter Gast landet im Editor-Play in `L_AshLobby`; ein Prüfskript muss `GM_Lobby` überspringen. (9) `PlayNumberOfClients` über `ConfigSettingsToolset` setzen und danach auf 1 zurück.
- **Löschliste neu:** `H:/ASH/Saved/SaveGames_probe_lauf11`, `lauf12`, `lauf13`, `lauf14`, `lauf15`, `lauf16`; Testfunktionen `TestDateiSchreiben`, `TestOptionenSetzen` (bleiben vorerst, Prüfung nutzt sie).
- **Offen:** Messung mit vollem Rucksack (24 von 24), echte Steam-Kennung, ST_AshUI-Texte, Meldung für den abgelehnten Gast (heute nur Log). `SaveNr` ist in `Eintragen` noch ungenutzt; Aufgabe 5 baut `AshCharSaveNr` in `SAV_ServerData`, `StandVomHost`/`StandNr` (repliziert, RepNotify) am `AC_AshCharakterClient` und `AlleZurueckschicken`.

## Nachtrag 11.11. mittags (Überwacher): Endstand des ersten Bau-Chats
- **Gebaut und committet:** `Einparken(PlayerUID, CharacterId) → Gefunden, AusWelt` in `BPC_AshCharakterServer` (H:\ASH `b9fcb13`), Plan-Eintrag `6edc2b952`. `BPC_ServerSaveSystem` ist wieder im Stand des Repos (aus Git zurückgeholt, Freigabe S7even 11.11.).
- **Gesichert:** Alle Skripte und DSL-Texte des ersten Bau-Chats liegen jetzt in `Tools/speicher_umbau/` (70 Dateien, vorher nur in seinem Arbeitsordner). Wichtig: `parken_cases.py` und `parken_run.py` (Prüfung der Park-Fälle im Play), `einp1.dsl` bis `einp6.dsl` (Stände von `Einparken`, `einp6.dsl` ist der letzte), `SaveGames_vorher.md5` (Prüfsummen von S7evens Spielständen), `pie_start.py`, `pie_end.py`, `mcp_raw.mjs`. Das im Plan genannte `Tools/ash_charakter_pruefung.py` gibt es nicht; die Prüfungen liegen als Einzelskripte dort.
- **Fehler in `Einparken`, vom Überwacher im Log gefunden (Ash.log 11.11. 12:19:39 UTC):** Meldet sich Charakter B unter einer Kennung, unter der Charakter A liegt, gibt die Funktion `Gefunden = True` und als `AusWelt` den Eintrag von A mit 12 Gegenständen zurück („PROBE C2 demo->ChB True AusWelt items 12“). Richtig wäre `Gefunden = False` und ein leerer `AusWelt`, sonst erbt B den Rucksack von A. Die Prüfung hat das nicht bemerkt, weil sie für Fall 2 nur die Park-Datei und die Zuordnung ansah.
- **Schwäche der Prüfung:** Die Park-Datei `…_PARK_ChA.sav` lag schon vor Fall 1 im Testordner („PROBE C1 files“ zeigt sie). Ob Fall 2 sie wirklich geschrieben hat, ist damit nicht belegt. Die Prüfung muss mit einem Ordner ohne Park-Dateien beginnen und die Änderungszeit der Datei vergleichen.
- **Folge:** Aufgabe 3 gilt als „Teil fertig, offen: Rückgabe bei fremdem Charakter, saubere Prüfung“. Das ist die erste Arbeit des Folge-Chats.

## Worum es geht

Jeder Charakter liegt als eigene Datei beim Spieler, der UMPS-Welt-Stand bleibt. Mehr im Plan. Die Lage ist anders als der Plan an einigen Stellen annimmt; das steht unten.

## Stand

- **Aufgabe 1 (Probe): abgeschlossen**, Commit `449e4fb7f` (G:\Game). Ergebnis: Ereignis mit Parametern und Run on Server von Hand angelegt; Netzaufruf mit dem vollsten echten Spielstand (12 von 24 belegt) gemessen; Rückweg per RepNotify bestätigt. Einschränkung: nicht voll. Die Messung mit echtem vollem Rucksack bleibt offen (Aufgabe 4).
- **Aufgabe 2: Teil fertig**, Commit `2aa47e5` (H:\ASH) und `63df958` (G:\Game). Offen: Texte in `ST_AshUI` (Aufgabe 10), Beleg Optionen-Eintrag im Play (Aufgabe 4). Schadensfälle gemessen: Länge 0 und halbe Länge lesbar=falsch, kein Absturz; 16 überschriebene Bytes laden ohne Fehler (bekannte Grenze).
- **Aufgabe 3 (neu): teilweise**, Commits `32e8074` (alt, Komponente), `7c8123c` (H:\ASH, `SAV_ServerData`), `e499afc4a` und `249d4e5c2` (G:\Game, Plan). Offen: `Einparken`, Prüfung `parken`.
- **Aufgabe 4 bis 10: nicht begonnen.**

## Was der nächste Chat zuerst tut

1. Prüfen: Editor läuft, kein Play, kein Lock (`ash_pie.lock` in `H:\ASH\Saved`). Spielstände per md5 gegen `SaveGames_vorher.md5` prüfen (die Liste liegt im Scratchpad des alten Chats; wenn sie fehlt, neu erzeugen, bevor etwas gestartet wird).
2. **Nur** `Einparken` plus Prüfung `parken` (Plan, Aufgabe 3 neu, vier Fälle).
3. Danach nur diese Datei und den Plan committen, Stand in `docs/STAND.md` in der Zeile „Charakter und Welt getrennt speichern“ nachtragen. Editor offen lassen.

## Was im Plan nicht steht

**Werkzeuge, die funktionieren:**
- BlueprintTools: `create` (Blueprints, auch Kinder von Spielklassen über `…_C`), `add_variable` (Grundtypen, Text-Listen und Maps von Grundtypen), `add_struct_variable` (einzelne Struct-Variable), `add_function_graph`, `add_function_param` (Grundtypen), `add_struct_function_param` (`struct_type`, Pfad `/Game/Ash/Core/Structs/...`), `write_graph_dsl`, `read_graph_dsl`, `connect_pins`, `create_node`, `set_pin_value`, `compile_blueprint`, `set_variable_replication`.
- Python in der Editor-Sitzung (`Tools/ue_remote.py` mit dem Engine-Python): Blueprint speichern (`save_loaded_asset`), Save-Dateien lesen (`GameplayStatics.load_game_from_slot`), Konfiguration über `ConfigSettingsToolset` (Container `Editor`, Kategorie `LevelEditor`, Sektion `PlayIn`, Eigenschaft `PlayNumberOfClients`).
- Komponenten an Blueprints hängen: Python `SubobjectDataSubsystem` (`k2_gather_subobject_data_for_blueprint`, `add_new_subobject`), danach kompilieren und speichern.
- Karten: `LevelEditorSubsystem.new_level`, `load_level`, `save_current_level`; GameMode der Karte über `world.get_world_settings().set_editor_property("default_game_mode", …)`.

**Was nicht geht oder nur mit Umwegen:**
- **Ereignis mit Parametern:** Mit den Werkzeugen nicht anlegbar (`add_function_param` nur für Funktionen). Von Hand über das Details-Feld „Inputs“ ging es; das Namensfeld ist aber mit Tastatur schwer zu bearbeiten (Strg+A und Rücktaste wirken nicht; Eingaben hängen sich an „NewParam“ an). Lösung: Name im Editor überschreiben oder die Zeile löschen und neu anlegen.
- **Map mit Struct-Werten:** `add_variable` kennt `S_PlayerSave` nicht als Map-Typ. Ersatz: Speicher-Platz je Charakter.
- **Struct-Pins:** Pin-Namen tragen Suffixe wie `ID_2_1F44…`. Positionsargumente gehen bei Struct-Make-Knoten nicht. Ein Array mit 24 Plätzen per `MakeArray` geht nicht (nur ein Pin). `SetMembersinSPlayerSave` zeigt keinen Inventar-Pin.
- **Zwei-Spieler-Start:** Einstellung `PlayNumberOfClients` = 2 über den Konfigurations-Weg, dann `editor_request_begin_play`. Der Zeitgeber im Blueprint läuft; Log-Zeilen mit `LogBlueprintUserMessages`. Die Zeile `Join request: …L_AshStart` ist keine Zielkarte (Hauptchat-Befund).
- **Zugriff vom GameMode-Bauteil auf `SAV_ServerData`:** `BPC_ServerSaveSystem` ist eine Komponente am GameMode. Vom eigenen Bauteil aus gehen nur Aufrufe über die Schnittstelle `BPI_ServerSaveSystem` (`GetPlayerSave`, `SetPlayerSave`). Die exec-Kette in `BPI_ServerSaveSystem_GetPlayerSave` (IsValid → Branch → Map Find) konnte ich nicht sicher lesen; der Aufruf dort ist **nicht** verdrahtet.
- **Pure Knoten werden mehrfach ausgewertet:** `Guid|NewGuid` und `CreateSaveGameObject` in einem reinen Ausdruck liefern bei jedem Verbraucher neue Werte. Abhilfe: in einer eigenen Funktion mit Rückgabe holen (`CharakterIdNeu`), dann nur die Variable lesen.
- **Kopie statt Original:** Eine geladene Spielstand-Kopie und das `GetLocalSaveObject` der Spielinstanz sind verschiedene Objekte. Beim Eintragen in `AshCharacters` über die Spielinstanz arbeiten (`CharakterEintragen`). Im Editor-Skript gibt es keine Spielinstanz, dort bleibt der Eintrag ungeprüft.
- **Editor-Python-Test von Funktionen am CDO:** Funktionen mit Struct-Parameter nimmt `call_method` mit `None` nicht an. Die Funktion `CharakterSchreiben` lässt sich so nicht prüfen. Für echte Werte braucht es einen Struct-Eintrag aus einem Spielstand.

**Abstürze und verlorene Änderungen:**
- Crash 1: Laden einer 10-Byte-Datei ohne Kopf „SAVG“ (Assertion „FName's 1023 max length exceeded“). Crash-Ordner `H:/ASH/Saved/Crashes/UECC-Windows-3E19731C4A0741D82025C6ABDC8FC964_0000`. Vom Hauptchat als bekannte Grenze festgelegt („im gepackten Spiel ungeprüft“). Die drei realen Schadensfälle stürzen nicht ab.
- Nach dem Absturz gingen ungespeicherte Änderungen verloren: `CharakterEintragen`, der Umbau in `CharakterNeu` und die Ergänzung im Schreib-Fall. Danach von Hand neu angelegt. **Lehre: nach jedem Teilschritt speichern.**
- Ungespeichert im Editor (muss beim nächsten Editor-Ende „Don't Save“ sein): die Test-Funktion `AshSchluessel` in `BPC_ServerSaveSystem`. Die Datei auf der Platte ist unverändert (`git status` leer).

**Spielstände und Play:**
- Vor jedem Play: `H:\ASH\Saved\SaveGames` als `SaveGames_speicher_beiseiteN` umbenennen, neuen Ordner `SaveGames` anlegen, nur die Kopie hineinlegen, Lock `ash_pie.lock` anlegen. Nach dem Play Lock löschen, Ordner zurückbenennen, mit md5 gegen die Sicherung prüfen. Die Sicherung der Originale liegt im Scratchpad (`SaveGames_vorher.md5`).
- Keine Originale löschen. Die Testordner heißen `SaveGames_probe_lauf2` bis `…lauf9` und stehen auf der Löschliste.
- Wiederherstellungsdatei nicht wegschieben.

**Löschliste (nichts gelöscht, S7even gibt frei):**
- `H:/ASH/Saved/SaveGames_probe_lauf2` … `SaveGames_probe_lauf9`, `SaveGames_speicher_beiseite…` (falls noch vorhanden).
- In `H:\ASH\Content\Ash\Dev\SpeicherProbe\`: `BP_SpeicherProbe`, `BP_SpeicherProbeController`, `BP_SpeicherProbeGM`, `L_SpeicherProbe`, `BP_SpeicherProbeGM2`, `BP_SpeicherProbeController2`.
- In `BPC_ServerSaveSystem`: `AshSchluessel` (nur Editor).
- In `BPC_AshCharakterServer`: `Schluessel` (nicht gebraucht, sobald `Einparken` steht).
- `ProbeFuellen`, `ProbeInv` (nicht angelegt), `ProbeLauf`, `ZaehleBelegt`, `OnRep_ProbeStand` sind Teil des Probe-Controllers und mit ihm zu löschen.

## Stand `BPC_AshCharakterServer` (Komponente am SurvivalGamemode)

- Funktion `Schluessel(PlayerUID) → Text`: Schalter aus oder keine Zuordnung → UID; sonst Charakter-ID. Nicht gebraucht, sobald die Schlüssel-Umstellung verworfen ist (Plan „Aufgabe 3 neu“).
- Variable `UidZuChar` (Map Text→Text). Dieselbe Map liegt zusätzlich in `BP_AshGameInstance`.

## Offene Fragen an S7even

1. Zu Aufgabe 3 neu: Welt und Park-Plätze — genügt ein Park-Platz je Charakter und Welt, oder soll die Welt-Kennung im Platznamen stehen (ist im Plan so vorgesehen: `<Welt>_PARK_<CharacterId>`)?
2. Zu Aufgabe 4: Der Beleg „Eintrag unter der Kennung des Spielers“ braucht einen Zwei-Client-Lauf im Play. Darf der Lauf mit eigenem Test-Spielstand laufen (Originale bleiben beiseite)?
3. Ob der Host-Schlüssel `demo` in den Bau-Rechten ersetzt wird, bleibt offen, bis die Quelle von `GetPlayerID` gelesen ist.
4. Die drei Bezeichnungen der Ereignisse aus Aufgabe 4 und 5 sind im Plan nicht eindeutig (nur `SERVERCharakterMelden` ist benannt).

## Aus STAND übernommen (15.11.2026)

- **Speicher-Umbau, Charakter und Welt getrennt (10.11., Bau-Chat):** Aufgaben 1 bis 6 gebaut und geprüft (5: Rückweg mit Speichernummer, H:ASH 01a3438, Client-Komponente replizierte vorher nicht, behoben; 6: Reise-Stufen und Zusammenführen, 13/13, H:ASH 62c75ba); 7: Aussehen je Charakter, H:ASH e65ace0, 10/10; 8: zehn Sicherungen + Knopf Create backup, H:ASH 32a1e96, 14/14; 9: Pause nur allein, H:ASH c27cc11, 16/16; 10-Texte in ST_AshUI, H:ASH 2e001ec; Nachbesserung Warte-Tor (e80783c), Anschluss-Plan Speicher-Teile 1, 2.2, 3.2/3.3, 5.1 gebaut (8462035); offen: Testkarte, Handtest, Schalter an, Bau-Rechte (Aufgabe 10), voller Rucksack und Steam-Kennung (Aufgabe 10). Offene Fragen: Steam Cloud, Rechte an Bauten, Dedicated Server. [Plan](superpowers/plans/2026-11-10-speicher-umbau.md), [Übergabe](analysis/2026-11-10-uebergabe-speicher-umbau.md).
