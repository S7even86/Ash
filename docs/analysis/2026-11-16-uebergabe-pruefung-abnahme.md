# Übergabe: Prüfung und Abnahme Menüs/Figur → Chat „Feinschliff“

Stand 16.11.2026, 02:30 Uhr. Von: Planer-Chat „Menüs und Figur“ (Opus, Bauer b1–b9). An: Chat „Feinschliff“ (game-65).
Verwandt: [Prüfbericht 15.11.](2026-11-15-pruefung-tests-menue-figur.md), [Plan Feinschliff](../superpowers/plans/2026-11-16-oberflaeche-feinschliff.md) (Commit eeaca8541).

## Worum es geht

Der Planer-Chat hat die offenen Menü- und Figur-Punkte abgearbeitet und eine Bilder-Runde in mehreren Auflösungen gefahren, die [Bildschirm-Probe](https://claude.ai/artifact/HoGKaGpocjyPejFEB1g3iH). Zuletzt hat Bauer b9 zwei Fehler behoben, die S7even gemeldet hatte: Die Kamera in der Ich-Sicht saß zu weit weg, und in der Dritten Person verschwand der Kopf nach dem Anlegen des Rucksacks. Alles, was noch offen ist, übernimmt jetzt „Feinschliff“.

## Stand

### Editor und Sperre
- Der Editor läuft (UnrealEditor.exe, Prozess 49288). Play läuft nicht.
- Die Editorsperre `H:/ASH/Saved/ash_editor.lock` und die Play-Sperre `ash_pie.lock` gibt es nicht. Bauer b9 hat beide am Ende gelöscht. **Die Sperre ist also frei**, „Feinschliff“ kann sie holen.
- SaveGames und GameUserSettings hat b9 md5-gleich zurückgestellt. Die CHAR_-Dateien der Fensterprüfung liegen in `H:/ASH/Saved/qa/b9/fp_neu_chars/`.

### H:\ASH (Zweig main, Ziel s7games/Ash)

Diese Commits sind noch nicht gepusht. Gepusht wird nur auf S7evens Ja.

| Commit | Inhalt |
|---|---|
| 4740e74 | WBP_AshWindowFrame: „Grund“ ist jetzt eine einfarbige Fläche statt UI-Material, die weißen Strichreste sind weg |
| 3aa7762 | W_Crafting und W_Inventory: Raster angeglichen (W_ItemSlot 78, 6 bzw. 8 Spalten, Skalierung 1,0), Rezeptfenster ohne Überlappung |
| 8d0c760 | MI_AshBruche_Leinen: Unterhose in Leinen-Ton (linear 0,578/0,503/0,376), Beleg `qa/b7/unterhose_vorher.png` und `_nachher.png` |
| fe00027 | AC_AshFigur.AshEyeLoc: Rückfallebene über den Knochen head mit Versatz 6,7/9,1/0, wenn der Sockel AshEyes fehlt. **Enthält fremde, nicht committete Änderungen an AC_AshFigur.** |
| 016ccac | ThirdPersonCharacter: neue Funktion `AshKopfAnsicht`. Sie ruft AshHeadForOwner mit dem Ich-Sicht-Zustand auf, nur für den lokal gesteuerten Pawn. |

Gespeichert, aber **nicht committet**: Diese Dateien enthalten auch Änderungen anderer Chats und dürfen nach Vorgabe nicht committet werden.
- **AC_AshFigur:**
  - b3: FigurKopfOwner
  - b9: FigurKopfOwner ruft jetzt nur noch AshKopfAnsicht auf
  - b9: AshEyeLoc ist in FigurAugenBegrenzen in den Ausführungsfluss gelegt. Das ist die eigentliche Kamera-Behebung.
- **BP_AshGameInstance:** Schalter an.
- **BP_LobbyPod:** Name.
- **L_AshLobby:** IsValid-Knoten, Einladungs-Kästen verschoben.
- **SKM_MH_Ash_F_K1_BodyMesh:** Sockel AshEyes. Liegt im per gitignore ausgenommenen Koepfe-Ordner.

`git status` in H:\ASH zeigt dazu viele fremde Änderungen (BP_Bed, Chat, Wetter, L_AshTests usw.). Nicht anfassen.

### G:\Game (Zweig phase0-fundament)

Nicht gepusht: 1a34317ac (Roadmap: Kapitel Oberfläche), f55cfe5eb, 54eda2a0a, 776474ce1 (STAND-Nachträge b6–b9).
- f55cfe5eb enthält versehentlich nur die fremde Zeile „Wechsel auf UE 5.9“.
- 776474ce1 enthält versehentlich die fremden Zeilen „Gemeldete Fehler / Funksignal vor dem Tod“.

Inhaltlich ist beides richtig, es steht nur unter falscher Commit-Nachricht. Nicht zurückdrehen.

## Offene Punkte (einzeln)

| Nr | Was | Wo | Stand | Beleg | Gilt als fertig, wenn |
|---|---|---|---|---|---|
| 1 | Ich-Sicht-Kamera zu weit weg bei schnellem Wechsel der Bewegung | AC_AshFigur.FigurAugenBegrenzen / AshEyeLoc (Federarm-TargetOffset, Sockel AshEyes) | b9 behoben: Vorher Versatz 480–3289, Kamera zum Auge 536–8430 cm; nachher 41 Proben mit Versatz 0 und 0–1 cm. Handtest durch S7even offen. | `H:/ASH/Saved/qa/b9/chaos.log`, `chaos2.log`, `w0.png` | S7even: Ich-Sicht, schnell zwischen Laufen, Sprinten, Springen und Stehen wechseln, die Kamera bleibt am Kopf. AC_AshFigur bleibt dabei uncommittet. |
| 2 | Kopf fehlt in der Dritten Person nach dem Anlegen des Rucksacks | ThirdPersonCharacter.AshKopfAnsicht (016ccac), AC_AshFigur.FigurKopfOwner | b9 behoben, aber nur über Werte belegt (Ich-Sicht F00/G00, Dritte Person F10/G10, alter Zustand F01/G00). Echtes Anlegen im Inventar nicht ausgeführt. | b9-Bericht, `qa/b9/nach_tp_kopf.png` | In Play in der Dritten Person den Rucksack anlegen, der Kopf bleibt da. Bild von vorn. |
| 3 | Kleidung, „was vom Körper ausgeblendet wird“ | AC_AshFigur / Kleidungs-Mechanik, BodyMesh-Masken | **Keine Ursache belegt.** Im Testzustand hatten Torso und Füße kein Mesh, die Hose war Bruche, also war wohl nichts angelegt. Die genaue Beschreibung von S7even fehlt: welches Stück, was sieht man. | `qa/b9/probe.py`, `p1.png`, `koerper_hinten.png` | Hemd, Hose und Schuhe über das Inventar anlegen. Fotos in Ich-Sicht, Dritter Person und von vorn zeigen keine Lücken und keine durchscheinenden Körperteile. Vorher S7evens Beschreibung abwarten (Frage 1 unten). |
| 4 | Kamera nach dem Wiederbeleben 14 cm daneben | Federarm hängt nach dem Wiederbeleben an CharacterMesh0/head statt am BodyMesh-Sockel AshEyes | Nicht untersucht | b9-Bericht | Nach Tod und Wiederbeleben sitzt die Kamera am Auge (Messung wie bei Punkt 1). |
| 5 | Erster Lauf der Fensterprüfung von b9 scheiterte an Inventar-Punkten | `Tools/ash_fenster_pruefung.py` | Zweiter Lauf 52/52, Ursache unklar (vermutlich Zeitverhalten) | `qa/b9/fp_lauf1.log`, `fp.log`, `fp2.log` | Zwei Läufe hintereinander je 52/52 oder belegte Ursache |
| 6–12 | Oberflächen-Mängel aus der Bildschirm-Probe: Kiste, Lager-Welteinstellungen, Pausenmenü, Karte, Hilfe, Sicherungen, Herstellen per Hand | siehe Plan Feinschliff, Aufgaben 1–7 | Vorbereitet von game-65 | `H:/ASH/Saved/qa/b8/shots/*.png` | wie im Plan |
| 13 | Bilder nachholen | Bilder-Lauf b8, siehe unten | Offen: 1280×800, 1920×1200, 2560×1440, 3440×1440 ganz; 2560×1080 zum Teil (Einstellungen, Lager, HUD, Aussehen zurück); in allen Auflösungen das Rechtsklick-Menü und die Rückfrage „Alle ablegen“ | `qa/b8/shots/ungueltig/` (22 verworfene Bilder) | Alle acht Auflösungen mit allen Seiten auf der Bildschirm-Probe, auf der Seite geprüft |
| 14 | Funksignal „Kommunikation“ kurz vor dem Tod | nur vermerkt (STAND, „Gemeldete Fehler“) | Nicht untersucht | Meldung von S7even | — |

## Bilder-Lauf von Bauer 8

Der Ordner `H:/ASH/Saved/qa/b8/w/` enthält:
- **Fahrer:** `python drv.py <Breite> <Höhe> <nb|bl> <menue|welt|alles>`, mit Python aus dem System, nicht der Engine (die Engine hat kein PIL).
  - `nb` heißt Fenster mit Rahmen, `bl` heißt randlos.
  - Ablauf: Standalone starten, Seiten der Reihe nach öffnen, Bild schießen, `shots/liste_<B>x<H>.json` schreiben.
  - Rohbilder kommen nach `shots/raw/`, zugeschnittene nach `shots/`.
- **Kette:** `chain.sh` geht alle acht Auflösungen durch, `chain2.sh` holt 1280×800 und 1920×1200 nach. Nach jeder Auflösung läuft `bash G:/Game/Tools/ed60_sa_stop.sh`. Protokolle: `drv_<res>.log`, `stop_<res>.log`.
- **Eingaben:** `in.ps1 -Cmd key|click|rclick|hold|wheel|move -A <Wert>`.
- **Prüfskripte im Spiel:** `conf.py`, `vis.py`, `ac.py`, `cam.py`, über `_sawrap.py` bzw. `_edwrap.py` an Standalone oder Editor.

**Fallen:**
- **Fensterfokus:** Eine frühere Fassung von `in.ps1` hat Tasten und Klicks in die Claude-App geschickt, als das Spielfenster nicht vorne war. Dabei gingen die Fenster „Ordner zur Sitzung hinzufügen“ und „Öffnen“ auf, mit „eeee“ eingetippt.
  - Jetzt prüft `in.ps1` vor jeder Eingabe mit GetForegroundWindow, ob das Spielfenster vorne ist. Ist es das nicht, endet es mit „FOKUS-FEHLT“ (Rückgabe 3), und `drv.py` bricht ab.
  - Klickt S7even während des Laufs weg, bricht der Lauf ab, statt fremde Fenster zu bedienen. Das ist gewollt.
- **SaveGames:** Vor dem Lauf `H:/ASH/Saved/SaveGames` sichern (md5 in `qa/b8/saves_vorher.md5`), danach md5-gleich zurückstellen, ebenso `GameUserSettings.ini` (`qa/b8/GameUserSettings.ini.vorher`, `gus.md5`). Die Auflösung setzt der Lauf über GameUserSettings, deshalb diese Datei immer zurückholen.
- **Fehlende Auflösungen:** Alle Läufe endeten mit „fertig 36“. Für 1280×800, 1920×1200, 2560×1440 und 3440×1440 gibt es aber nur Rohbilder in `shots/raw/`, als Fenster mit Rahmen (z. B. 1296×839 bzw. 3456×1479). Eine `liste_<res>.json` und zugeschnittene Bilder fehlen. Ursache nicht geklärt.
  - Vor einer Wiederholung einige Rohbilder ansehen: Stimmt die Auflösung, ist der Inhalt die richtige Seite?
  - 3440×1440 ist größer als der Bildschirm. Dafür randlos (`bl`) fahren und prüfen, ob Windows das Fenster verkleinert.
- **Ungültige Bilder:** Bilder, die nicht die erwartete Seite zeigen, liegen in `shots/ungueltig/`, zum Beispiel das Rechtsklick-Menü, das sich nicht öffnete, oder die Rückfrage „Alle ablegen“, die nicht erschien. Für das Rechtsklick-Menü braucht es `rclick` mit kleiner Mausbewegung vorher. Für „Alle ablegen“ muss vorher etwas im Rucksack liegen.
- **Seite neu bauen:**
  - Das Skript liegt im Arbeitsordner des Planer-Chats: `C:/Users/s7eve/AppData/Local/Temp/claude/611a1e650b1f4753/3441a7a9-cfa5-4b34-81d8-dcd6d673dbdb/scratchpad/bildschirm/bauen.py`, daneben `bildschirm.html` und `liste.json`. Der Ordner ist flüchtig, bei Bedarf in den eigenen Arbeitsordner kopieren.
  - `bauen.py` liest `liste_*.json` und schreibt `img/*.jpg` (Qualität 86) sowie `liste.json`.
  - Veröffentlichen mit Artifact publish, `url` = https://claude.ai/artifact/HoGKaGpocjyPejFEB1g3iH, `files` = die Bilder plus `liste.json`, ohne `capabilities`. Die Seite hat `db`, und mit `url` bleiben die Urteile erhalten.
  - Pro Veröffentlichung höchstens 255 Dateien und 64 MB, sonst in mehreren Schritten veröffentlichen.
  - Alte Bilder entfernt man mit `null` in `files`.

## Prüfwerkzeuge und Aufrufe

| Werkzeug | Aufruf | Hinweis |
|---|---|---|
| Python im Editor | `"G:/Unreal Engine/UE_5.8/Engine/Binaries/ThirdParty/Python3/Win64/python.exe" G:/Game/Tools/ue_remote.py <skript.py> [--timeout N]` | Vorher prüfen, ob Play läuft: `unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).is_in_play_in_editor()` |
| Fensterprüfung | `MSYS_NO_PATHCONV=1 <Engine-Python> G:/Game/Tools/ash_fenster_pruefung.py` | Soll: 52/52. Legt CHAR_-Dateien in SaveGames an, die danach wegverschoben werden (nicht löschen). |
| Standalone | `Tools/ed60_sa_start.sh`, `Tools/ed60_sa_stop.sh` | Die beiden sichern und holen SaveGames zurück. Nie zwei Standalone gleichzeitig. |
| Lokalisierung sammeln | `UnrealEditor-Cmd.exe "H:/ASH/Ash.uproject" -run=GatherText -config="H:/ASH/Config/Localization/Game_Gather.ini"` | Rückgabe 1 kommt von harmlosen GameFeature-Fehlern. Danach `git diff` auf `de/Game.po` prüfen, denn das Sammeln leert deutsche Einträge. |
| Lokalisierung kompilieren | dasselbe mit `Game_Compile.ini` | Deutsch füllen: per Regex auf `msgctxt "ST_AshUI,<key>"` aus `Tools/ash_tables/ash_st_texte.csv` (key, en, de) |
| Zeile aus DT_ItemData löschen | `unreal.DataTableFunctionLibrary.remove_data_table_row(dt, name)` | Nie über CSV-Export und -Import, das setzt 542 Namen zurück. Muster: `kleid_weg.py` im Arbeitsordner des Planers |
| Kamera-Messung b9 | `H:/ASH/Saved/qa/b9/chaos.sh` (schnelle Bewegungswechsel, Messung Kamera zum Auge) | Gut für Punkt 1 und 4 |

**Lehren:** Gedächtnis `lehren-menue-pruefung.md`.
- Bauer-Briefings verbieten breite Läufe über alle Blueprints oder alle DSL-Graphen. Die blockieren den Editor 20–85 Minuten.
- Ins Briefing gehört „nicht vorzeitig berichten“.
- Löschfreigaben von S7even nimmt ein Bauer nicht über den Planer an. Daten-Löschungen führt der Planer selbst aus.

**Weitere Fallen dieses Chats:**
- Ein unreiner Aufruf-Knoten ohne Ausführungsstift liefert (0,0,0). Neue Blueprint-Funktionen immer in den Fluss legen und den Wert messen.
- Owner No See gilt in jeder Ansicht. In der Ich-Sicht blendet man stattdessen über „RenderInMainPass aus + Cast Hidden Shadow“ aus.
- Ein kurzer Druck auf V lässt die Figur etwa 500 Einheiten nach vorn springen. Die Ansicht wechselt man durch Halten von V für mindestens 0,3 s (IA_ChangeView).
- STAND schreiben, wenn andere Chats parallel schreiben: Nur die eigene Zeile stagen (`git add -p` oder Patch), sonst gehen fremde Zeilen mit in den Commit. Das ist hier zweimal passiert.
- Bauer b6 hat `git restore` auf `Tools/_ed75_sawrap.py` ausgeführt, dadurch gingen fremde Änderungen verloren. `git restore` und `git checkout` sind auf fremden Dateien verboten.

## Handtest-Seiten

| Seite | Inhalt | Stand der Urteile |
|---|---|---|
| [Handtest Menü und Figur](https://claude.ai/artifact/SgTFrrkkXQ5sgTzCgcfkUp), Sammlung `bewertung` | 8 aktuelle Punkte: 59 Haarfarbe Rot, 78 Lautstärke Musik, 101 UI-Größe bei 1440p, 120 Rechtsklick-Menü, 121 Aufbau Herstellen, 122 Griff in der Ich-Sicht, 123 Menü-Klänge, 124 Grab auf der Karte | **Keiner der 8 aktuellen Punkte ist beurteilt.** Die 47 Urteile in der Sammlung stammen von älteren Fassungen (12.–14.11.). Die „falsch“-Urteile darunter (p12, p14, p16, p17, p29, p32, p33, p35, p37, p54, p69) wurden in ed60–ed75 und b1–b5 abgearbeitet, siehe [Prüfbericht](2026-11-15-pruefung-tests-menue-figur.md). |
| [Handtest zwei Rechner](https://claude.ai/artifact/Eh96RqLCb295iTJvdR4UnS), Sammlung `bewertung` | 21 Punkte (18–27, 29, 45, 46, 110–117) | Keine Urteile. Braucht zwei Rechner und einen Mitspieler. S7even sagt selbst, wann. |
| [Bildschirm-Probe](https://claude.ai/artifact/HoGKaGpocjyPejFEB1g3iH), Sammlung `urteil` | 123 Bilder, 4 Auflösungen | 1 Urteil: `herstellen_hand_1280x720` „passt nicht“, ohne Notiz (16.11. 01:00 UTC) |

Neu hinzukommen müssten noch die Punkte 1–3 (Kamera, Kopf, Kleidung). Die habe ich S7even bisher nur im Chat gestellt, als eigene Handtest-Punkte gibt es sie noch nicht.

## Was der nächste Chat zuerst tut

1. Die Editorsperre holen. Sie ist frei, b9 ist fertig, und der Planer-Chat startet keinen Bauer mehr.
2. Die Punkte 1–3 als Handtest auf die Seite „Handtest Menü und Figur“ setzen. Kamera und Kopf kann S7even direkt im Editor-Play prüfen, die Änderungen sind gespeichert.
3. Nach dem Plan Feinschliff weiterarbeiten (Aufgaben 1–7). Danach Punkt 13, den Bilder-Lauf.
4. Punkt 4 (Kamera nach dem Wiederbeleben) mit `chaos.sh` messen, dann beheben.
5. Punkt 3 erst angehen, wenn S7evens Beschreibung da ist.

## Regeln

- Commits mit fremden Änderungen (AC_AshFigur, BP_AshGameInstance, BP_LobbyPod, L_AshLobby) zwar speichern, aber nicht committen.
- Kein Push ohne Ja von S7even. Das gilt für beide Repos und für alle oben genannten Commits.
- Vor jedem Play SaveGames sichern und danach md5-gleich zurückstellen.
- Nur ein Bauer gleichzeitig im Editor.
- Nichts löschen ohne Ja von S7even.
- Kein `git restore`, `checkout` oder `stash` auf Dateien mit fremden Änderungen.
- Texte: Englisch ist die Quelle, Deutsch die Übersetzung (Regel 09.11.). Kein Tasten-Kästchen in Menüs.
- Fertig melden nur mit Beleg (Bild, Messung oder Commit).

## Offene Fragen an S7even

1. **Kleidung:** Welches Stück legst du an, und was stimmt dann nicht (fehlt etwas, scheint der Körper durch, in welcher Ansicht)?
2. **Kamera und Kopf:** Ergebnis deiner Prüfung in Play (Punkte 1 und 2).
3. **Push:** Dürfen die fünf H:\ASH-Commits (4740e74 bis 016ccac) und die vier G:\Game-Commits gepusht werden?

**Gesammelte Löschfragen** (nur auf Ja; selbst löschen oder ausdrücklich freigeben):
- `H:/ASH/Content/Ash/Dev/U5/BFL_Ash_Probe.uasset`: kaputtes Probe-Asset, lässt sich per Skript nicht löschen. Löschen im Content Browser.
- `G:/Game/Ash/Content/Ash/Characters/Player/Kleidung/MI_AshBruche.uasset`: verirrte Kopie in der alten Ablage G:/Game/Ash, nicht im Repo. Das Löschen per `rm` sperrt die Ash-Wache.
