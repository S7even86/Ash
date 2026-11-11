# Stand Ash

Hier steht, wo das Spiel gerade steht und was offen ist. Es ist die **einzige** Liste dafür. Einzelheiten stehen in den verlinkten Kapitel-Dateien.

**Pflege-Regeln**
- Jeder Chat trägt am Ende ein, was fertig wurde, was neu offen ist und was auf S7even wartet. Kurz: eine Zeile pro Punkt, dazu ein Verweis.
- Erledigtes von „Offen“ nach „Fertig“ verschieben, nicht doppelt führen. Unter „Fertig“ bleiben nur die letzten 14 Tage, aufgeräumt wird beim Abschluss jedes Kapitels.
- Arbeitsweise seit 17.10. ([Entscheidung 0010](decisions/0010-arbeitsweise-kapitel.md)): Kapitel zuerst, ein Kapitel baut im Editor, eins bereitet ohne Editor vor, kein neues Bau-Kapitel ohne Handtest des vorigen, ein Chat pro Kapitel. Neue Ideen kommen nach `brainstorming/`, nicht hierher.
- Letzte Pflege: 11.11.2026 (STAND gestrafft: Läuft gerade 5 Einträge, Geparktes und Fragen gebündelt, Behebungslisten und ältere Fertig-Zeilen im Archiv; ESRPG-Unterlagen gelöscht, Lehren in `reference/esrpg-lehren.md`).

## Kapitel

Gebaut wird seit 04.11. auf UMPS in `H:\ASH` ([Entscheidung 0011](decisions/0011-umps-als-grundlage.md)). Aktuelles Kapitel: **U5 Figur** (Überwacher-Chat am 11.11. beendet, [Abschluss](analysis/2026-11-11-u5-ueberwacher-abschluss.md)), daneben der **Speicher-Umbau** (Charakter und Welt getrennt). U4b Menüs wartet auf den Handtest. Danach Schaden/Nahkampf mit GASP, dann Bauen und Welt. Reihenfolge und Stand je Kapitel: [ROADMAP.md](ROADMAP.md).

Altes Ash (`G:\Game`, ESRPG-Gerüst) bleibt bis M2 der Rückfall, dort wird nichts mehr gebaut. Seine alten Punkte: [Archiv altes Ash](archiv/2026-11-08-stand-altes-ash.md); Zuordnung in die U-Kapitel: [STAND-Sichtung 05.11.](analysis/2026-11-05-stand-sichtung-umzug.md). ESRPG-Lehren: [esrpg-lehren.md](reference/esrpg-lehren.md).

## Läuft gerade
- **Hauptmenü-Umbau (11.11., Bau-Chat 2):** Aufgaben 1–5 gebaut und geprüft (Band 6 Einträge mit Klickprüfung, Worlds 13/13, New World 12/12, Backups 12/12; H:\ASH `ecafe4f`, `deef621`, `aecfa7d`). Aufgabe 6 (Join Co-op) gebaut, `hm_pruefung.py coop` 19/19 (mit festen Testwerten, ohne Steam; Reise-Stufen im Menü auf Speicher-Zählung korrigiert). Aufgabe 7 (Characters) gebaut, `hm_pruefung.py characters` 22/22 (Choose, Delete mit Beiseitelegen, Platzhalter-Bild; New Character/Appearance folgen mit 8). Aufgabe 9a: Gerüst steht (Himmel, Halbkreis, Editor-Platz, Kameras, Markierungen auf `L_AshLobby`), S7even dekoriert, dann Belichtung/Kameras/Bilder (§ 64 in editor-einstellungen.md). Offen: 9a-Rest, 8, 9, 10; Nachtrag in der Übergabe. Übergabe: [analysis/2026-11-11-hauptmenue-uebergabe.md](analysis/2026-11-11-hauptmenue-uebergabe.md). Plan: [Hauptmenü-Umbau](superpowers/plans/2026-11-10-hauptmenue-umbau.md).
- **Ash-Wache im Probebetrieb (11.11., ohne Editor):** Schutz-Hooks für alle Chats (Editorsperre, Play-Warten, Git-/Löschregeln, nachts sperren statt fragen), Selbsttest 11/11, protokolliert nur nach `H:/ASH/Saved/ash_wache.log`. Teilprojekt 1 von 6 der App-Anpassung. Ab 12.11.: Protokoll auswerten, scharf schalten (Plan Aufgabe 4). [Entwurf](superpowers/specs/2026-11-11-schutz-hooks-design.md), [Plan](superpowers/plans/2026-11-11-schutz-hooks.md). Dazu Ash-Band (Teilprojekt 2) und Ash-Seitenleiste (Teilprojekt 3, Öffnen mit `/ash`) sowie Chat-Übersicht (Reiter „Chats“) und PC-Meldungen (Teilprojekt 4) gebaut und für alle Chats installiert (Plugin `ash-band@ash` 0.3.0); Vorschaubilder in der Leiste bestätigt (S7even 11.11.); offen: Meldungen erreichen das Handy nicht (Probe 11.11., eigener Punkt), Handy-Prüfung von Band und Leiste, Leiste öffnet sich am PC noch nicht von selbst, letzte Antwort im Reiter „Chats“ noch zu bestätigen. [Plan Chats](superpowers/plans/2026-11-11-ash-chats.md). [Plan Band](superpowers/plans/2026-11-11-ash-band.md), [Plan Leiste](superpowers/plans/2026-11-11-ash-leiste.md).
- **Studio-Paket in Auswahl (11.11., ohne Editor):** 22 Skills per Schrägstrich-Befehl, 12 Agenten, Schutzregeln in `.claude/settings.json`, Skill `skill-finden`. Offen: ein echter Aufruf per `/balance-check`. [Übersicht](reference/skills-uebersicht.md).
- **Speicher-Umbau, Charakter und Welt getrennt (10.11., Bau-Chat):** Aufgaben 1 bis 6 gebaut und geprüft (5: Rückweg mit Speichernummer, H:ASH 01a3438, Client-Komponente replizierte vorher nicht, behoben; 6: Reise-Stufen und Zusammenführen, 13/13, H:ASH 62c75ba); 7: Aussehen je Charakter, H:ASH e65ace0, 10/10; 8: zehn Sicherungen + Knopf Create backup, H:ASH 32a1e96, 14/14; 9: Pause nur allein, H:ASH c27cc11, 16/16; 10-Texte in ST_AshUI, H:ASH 2e001ec; Nachbesserung Warte-Tor (e80783c), Anschluss-Plan Speicher-Teile 1, 2.2, 3.2/3.3, 5.1 gebaut (8462035); offen: Testkarte, Handtest, Schalter an, Bau-Rechte (Aufgabe 10), voller Rucksack und Steam-Kennung (Aufgabe 10). Offene Fragen: Steam Cloud, Rechte an Bauten, Dedicated Server. [Plan](superpowers/plans/2026-11-10-speicher-umbau.md), [Übergabe](analysis/2026-11-10-uebergabe-speicher-umbau.md).
- **U5 Figur (seit 09.11., Überwacher-Chat am 11.11. beendet):** abgenommen Blick nach unten, Aussehen speichern/laden (Einzelspieler), Band 1280×720; nicht abgenommen Kleidung, Creator-Bild, Koop, 2560×1440, Deutsch. [Abschluss](analysis/2026-11-11-u5-ueberwacher-abschluss.md), [Plan](superpowers/plans/2026-11-05-u5-figur.md).
- **U4b Menüs (09.11.):** Schritte 1–10, 12, 13 und Nacharbeit fertig, dazu sieben Menü-Klänge (H:\ASH b781e92); Fensterprüfung 52/52; Feuer-Herausnehmen per Klick belegt, Ofen ist Herstellstation (U4a). Befunde Lagerfeuer im [Bericht](analysis/2026-11-08-u4b-bericht.md). Wartet auf S7evens Handtest. S7even 10.11.: bleibt (steht auch unter „Wartet auf S7even“).
- **Oberfläche: Stil-Runde 1 (08.11. nachts, ohne Editor):** [Ash Oberfläche Stil](https://claude.ai/artifact/YPdLRi5Ldsz6RvJ85RyWkF) Gekürzt am 09.11.2026, [Einzelheiten](archiv/stand-fertig.md). S7even 10.11.: bleibt.

## Geparkt (nicht eilig)
- **Zieltabelle für den Balance-Check (S7even 11.11.: erst im Feintuning):** Zielbereiche je Stufe (Schaden, Haltbarkeit, Rüstung) in `Tools/ash_tables`, damit `/balance-check` Ausreißer und Fortschrittskurve beurteilen kann; bis dahin meldet er dort „NOT ASSESSED“ ([Bericht](analysis/2026-11-11-balance-check-kampf.md)).
- **Fackel und Werkzeuge später gemeinsam ansehen (S7even 09.11.):** doppelte Paket-Fackel-Rezepte (Static Torch Stick, zweite Wall Torch; F11) bleiben vorerst drin; dann Rezepte, Namen und Animationen aller Werkzeuge zusammen prüfen.
- **Übersetzen und Kisten eigene Runden (S7even 09.11.):** Gekürzt am 09.11.2026, [Einzelheiten](archiv/stand-fertig.md).
- **Ich-Sicht ohne Kopfschatten (S7even 09.11.):** Kopf (und Haar) werfen in der Ich-Sicht keinen Schatten, vermutlich weil der Kopf auf Größe 0 steht. Gehört zur Charakter-Prüfung MetaHuman: [U5-Plan Aufgabe u4](superpowers/plans/2026-11-05-u5-figur.md) (Owner No See + Cast Hidden Shadow statt Größe 0).

## Wartet auf S7even
- **Ash-Wache Live-Test (11.11.):** einen neuen Chat in G:\Game öffnen und dort `git clean -n` ausführen lassen (wird von den festen Verbotsregeln abgelehnt, löscht nichts). Danach prüft ein Chat, ob `H:/ASH/Saved/ash_wache.log` eine Zeile „WÜRDE SPERREN … git clean“ mit der Kennung des neuen Chats zeigt.
- **Bewegungs-Sichtung (09.11., Loop fertig):** Urteile und Wahl der Mischung auf der [Vergleichsseite](https://claude.ai/artifact/Qu6bJNNSh2acf1u83bb31E); dazu Kaufnachweise (ACF Ultimate, AGLS v2, Action Adventure Movement, GASP_MP). Nichts nach H:\ASH übernommen. [Bericht](analysis/2026-11-09-bewegung-metahuman-vergleich.md). Gekürzt am 11.11.2026, [Einzelheiten](archiv/stand-fertig.md). **Ausgelesen 11.11. 15:32:** Epic GASP 5.8 ja, Action Adventure Movement ja (Notiz S7even: „schwimmen klettern, seile“), ACF Ultimate ja, GASP_MP ja, AGLS nein. Eine Wahl der Mischung ist nicht gespeichert; wird nachgefragt.
- **Gegenstands-Vergleich UMPS–Ash, neue Urteile (ausgelesen 11.11., Seite [UMPS-Ash-Vergleich](https://claude.ai/artifact/X3nra3wCHsEGUZz4CtH96X)):** S7even hat am 11.11. neun Einträge geändert. Mit Notiz: `RawChickenMeat`, `CookedChickenMeat`, `BurntChickenMeat` passt, aber „Name muss chicken enthalten“; `BlackJeans` und `BlackShorts` anders, Notiz „weg“. Ohne Notiz: `Lockpick` anders; `Carrot`, `Pills`, `CamoMilitaryJacket` passt. Noch von keinem Chat umgesetzt; gehört zum Gegenstands-Kapitel (U3).
- **Löschliste Koordinator (05./06.11., Freigabe am Schluss):** [Vergleichsseite](https://claude.ai/artifact/X3nra3wCHsEGUZz4CtH96X) Gekürzt am 09.11.2026, [Einzelheiten](archiv/stand-fertig.md).
- **U4b Menüs (09.11.):** Handtest mit 22 Punkten ([Seite](https://claude.ai/artifact/4PbY8G4N9MsVVBbjVWHzrf), [Liste](tests/2026-11-08-u4b-handtest.md)); C9 Fertigkeiten/Tagebuch genauer erklären; Münzmodell am Boden; Löschfrage Test-Spielstand `SAVE_36BC…` und alte MP3s der ersten Hörprobe.
- **Pilz mit NaN-Grenze (08.11., eigener kleiner Auftrag):** `SM_AshPilz_Porcini_v1` lädt mit ungültiger Grenze; Steinpilz nutzt vorläufig das Hallimasch-Modell (H:\ASH b0a1b62, umkehrbar). Modell neu einführen. [Bericht U4b](analysis/2026-11-08-u4b-bericht.md).
- **Bekannter Fehler: Ensure „OriginMax“ beim Play-Start (seit 05.11., vor U4b):** einmal je Sitzung bei Bild 257, direkt nach dem Laden von Hallimasch und Fliegenpilz; Kamera sauber, keine Engine-Symbole, nicht der Grund der Editor-Hänger. [Bericht U4b](analysis/2026-11-08-u4b-bericht.md).
- **U4b Schritt 11 (Bauanzeige am Hammer) wandert ins Bauen-Kapitel (S7even 08.11.).** Gekürzt am 09.11.2026, [Bericht](analysis/2026-11-08-bauen-hammer-oder-einzelteile.md).
- **Streitgespräch UMPS gegen ESRPG (08.11., ohne Editor):** Gekürzt am 09.11.2026, [Bericht](analysis/2026-11-08-uebergabe-probe-harte-teile.md).
- **QA-Prüfung 07.11. (drei Prüfer, H:\ASH bis f4b0453):** [Handtest](https://claude.ai/artifact/T754u6UYmdt8epmpcLthxJ), [Liste](tests/2026-11-07-qa-handtest.md). Gekürzt am 09.11. und 11.11.2026 (Behebungen im Archiv), [Bericht](analysis/2026-11-07-qa-pruefung.md).
  - Offen, eigenes Kapitel: Nahkampf-Banditen für `L_AshWorld` (A7; im Paket gibt es nur den Gewehr-Gegner `BP_AI_HumanRanged`), vor dem Tester-Build.
  - Offen für U4b: Feuer-Ansicht nach Vorgabe (C7), HUD-Teile im Paket-Stil (C8), Hinweisseiten für Skills/Journal/Map (C9), eine Währung (C16), Ton der Fenster (C11), Tasten O/K/T (Emotes, Nahbereichs-Chat, Aufwertmodus) entscheiden.
  - Offen für U3b: Paket-Doppelzeilen samt zweitem „Backpack“ (B17, C21), Behälter auf `L_AshWorld` und Abriss-Beutel im Spielstand (A8, A20).
  - Offen vor dem Tester-Build: Gast-Inventar wird vermutlich nicht gespeichert, mit zwei Spielern prüfen (A-V1); Server prüft Station und Abstand nicht (A15).
  - Offen für U6a/U6b: Sand und Blumen in `u6a_welt.csv` für Krug, Brunnen, Wasserspeicher (B13); Alchemie gegen Mörser (B9); Waffen- und Werkzeugleiter (B2, B7, B8, C14); RemoveItem behält Haltbarkeit (A3).
- **Kapitel U4a Spiel-Fenster (06.–08.11., H:\ASH bis 2b03d5d):** [Handtest](https://claude.ai/artifact/RX8K2QyLhPUvAp8MRy7r3Y), Punkte 23–48 warten auf S7even; Optik danach in „U4a in A3“ abgenommen. Gekürzt am 09.11.2026, [Bericht](analysis/2026-11-06-u4a-bericht.md).
- **Balance-Check Kampf (11.11., nur gelesen):** Axt Meister und Stahlschwert Meister liegen über der Ahnenklinge, Rüstung bei vier Stoffen gleich (52), Legendärer Bogen weit über Nahkampf; Wirtschaft ungeprüft. S7even entscheidet die Änderungen, passt zu U6a/U6b (B2). [Bericht](analysis/2026-11-11-balance-check-kampf.md).
- **UMPS-Discord-Tutorials ins Inhaltsverzeichnis (04.11., für 05.11. geplant):** Das Gerüst [reference/umps-discord-tutorials.md](reference/umps-discord-tutorials.md) ist leer. S7even kopiert die Thread-Liste aus der Discord-App in den Chat, oder er meldet sich im Browser der App bei Discord an.
- **Offene Fragen aus dem Umzug (08.11., Aufräum-Chat):** Klettern und Überspringen (altes Kapitel 9) steht in keinem U-Kapitel; dazu die Fragen unter „Unsicher“ in der [STAND-Sichtung](analysis/2026-11-05-stand-sichtung-umzug.md) (Stein/Erz, Bewegung, Einstellungen, Stall), soweit nicht schon entschieden. S7even 09.11.: bleibt.

## Fragen für morgens

Nachts (23–8 Uhr) fragt kein Chat, er entscheidet selbst und trägt die Frage hier ein: Datum, Chat, Frage, gewählter Weg (CLAUDE.md „Nachtbetrieb“). Morgens beantwortet S7even die Fragen, dann kommen sie weg. Erledigte Meldungen und Nachträge der Nächte vom 09. bis 11.11. stehen im [Archiv](archiv/stand-fertig.md) unter „Aus STAND übernommen (11.11.2026, Straffung)“.

**Allgemein**
- **Prüf-Team (07.11.):** Dürfen die Prüfer Rezeptwerte direkt ändern oder nur vorschlagen? Vorläufig: nur vorschlagen. ([Übergabe](analysis/2026-11-07-uebergabe-qa-pruefteam.md))
- **Folge-Chat „Einparken plus Prüfung“ (Speicher-Umbau):** Modell Haiku oder Sonnet? Aufgabe 3 ist inzwischen fertig; vermutlich hinfällig, bitte bestätigen.

**U5 Figur (Nacht 09./10.11., Überwacher U5), je mit vorläufigem Weg**
- Frau (`MH_Ash_F`) in U5 oder später? Vorläufig: später, eigener Abend.
- Hände-Platz: UMPS-Platz Vest als „Hands“ nutzen? Vorläufig ja.
- 20 Ash-Kleidungsstücke ohne MetaHuman-Modell (Liste im U5-Plan unter u5): auf das nächste Ash-Set zeigen? Vorläufig ja.
- AdvancedSessions für Koop über Steam behalten? Vorläufig ja.
- Creator: drei Reiter Body · Hair · Marks, Kamera-Schwenk auf den eigenen Pod-Platz statt Spiegel-Platz, Back mit Rückfrage, Random mit Tattoo nur jedes vierte Mal, Appearance nur in der Lobby. Vorläufig alles so.
- Probe-Tag GASP-Puppe: Figur-Drehung wie UMPS, eigener Zweig, Rückfall Weg C erlaubt, UMPS-Overlay-Posen behalten, Puppe nicht für NPCs. Vorläufig alles so.
- Nahbilder K2–K4 im Play nicht machbar (UMPS blendet den eigenen Kopf aus), verschoben auf den u6-Handtest. Zur Kenntnis.
- Creator-Fenster `WBP_AshCharacterPick` per `add_figur_menu.mjs` über den MCP-Server des H:\ASH-Editors portieren (erst Probe mit kleinem Teil). Vorläufig ja.
- Creator-Daten: Spalte `reihenfolge` in `ash_figur_teile.csv` zählt über Arten hinweg (Index = Zeilenposition je Art, Spalte unbenutzt; bereinigen?); Schild der Spiegel-Ecke „Character“; 114 englische Creator-Texte aus `u6_creator_texte_vorschlag.csv` einpflegen. Vorläufig wie vorgeschlagen.
- Blickfeld Ich-Sicht: UMPS rechnet 0,85 × Video-FOV (85 bei Vorgabe 100), Ash-Entscheidung 02.10. war 90. Faktor auf 0,9 oder fest 90? Vorläufig: UMPS-Wert bleibt.
- Aussehen-Code: `AshFigurCode` bleibt eigene replizierte Variable in `AC_AshFigur` (kein Feld in `S_PlayerCustomization`, Werkzeug kann Strukturfelder nicht anlegen). So lassen oder morgens das Feld von Hand in die Struktur? Siehe Abschluss-Bericht U5 (Fragen 13 und 16).
- Schilder: „14 Character“ (Hof-Raster) und „Press V“ stehen hinter der Figur und erscheinen spiegelverkehrt: versetzen oder Kamera-Hintergrund ändern? Ganzkörperbilder `u5_*_ganz.png` gleichen den Vorn-Bildern: `PlayNumberOfClients` auf 1 setzen (Editor geschlossen) und `u5_u5_check.py` wiederholen?
- Löschfragen für den Schluss (nichts gelöscht): `Koepfe/Tmp/Unpacked` (69 tote Verweise), Probe-Kopie `BFL_Ash_Probe` in `/Game/Ash/Dev/U5`, Oskar und Epic-Standardkleidung laut U5-Plan.


## Fertig (kurz, neueste oben)
- **BPC_ServerSaveSystem zurückgeholt (11.11.):** versehentlich gespeicherte Test-Funktion `AshSchluessel` entfernt, Datei mit Freigabe von S7even aus Git zurückgeholt (Editor zu).
- **Bewegungs-Sichtung für den MetaHuman (09.11., Loop, kein Bau in H:\ASH):** Runde 0 fertig, Befund `MH_Ash_M` fehlt in H:\ASH. Gekürzt am 11.11.2026, [Einzelheiten](analysis/2026-11-09-bewegung-metahuman-vergleich.md).
- **U4a-Fenster in A3 (09.11., Leitung): fertig, Handtest bestanden** Gekürzt am 09.11.2026, [Bericht](analysis/2026-11-09-u4a-a3-bericht.md).
- **Entscheidung MetaHuman-Umrechnung (S7even 09.11. abends):** zur Laufzeit umrechnen, nicht die Animationen; UMPS-Weg bleibt. Gekürzt am 11.11.2026, [Einzelheiten](analysis/2026-11-09-bewegung-metahuman-vergleich.md).
- **Nachtbetrieb (09.11.):** Gekürzt am 09.11.2026, [Einzelheiten](archiv/stand-fertig.md).
- **Unterlagen aufgeräumt (08.11., Aufräum-Chat):** STAND nur noch UMPS, altes Ash in [Archiv](archiv/2026-11-08-stand-altes-ash.md), ROADMAP Phase 1 = U-Schritte (05a269654); 153 alte Unterlagen nach `archiv/vor-umps/`, Verweise nachgezogen (6180c9439).
- **Handtest 14 und 18 behoben (08.11., H:\ASH bf88659):** Reparieren nur an Workbench und Anvil. Meldungen liegen über offenen Fenstern (vorher verdeckt, deshalb fehlte „Repair cancelled“). Prüfskript 38/38, Nachtest-Punkte 37 und 38 offen.
- **Maustasten (08.11., H:\ASH 416e71d):** Gekürzt am 09.11.2026, [Einzelheiten](archiv/stand-fertig.md).
- **Verschieben repariert (08.11., H:\ASH b394197):** Shift/Alt aus dem Maus-Ereignis statt Spieler-Eingang (hing im Fenster fest), Zieh-Bild nach dem Ablegen gelöscht. Prüfskript nutzt festen Prüf-Spielstand, 41/41. Nachtest-Punkt 40.
- **Split im Menü (08.11., H:\ASH 720901c):** gewählte Menge über die Teil-Funktion in das erste freie Fach außerhalb der Leiste (erster Versuch 8c2dc07 legte in die Leiste). Prüfskript 42/42, Nachtest-Punkt 42 passt. Handtest-Runde 3: 22, 37, 39, 40 passt. **Offen:** 38 Abbruch-Meldung (im Play sichtbar, Rückfrage an S7even).
