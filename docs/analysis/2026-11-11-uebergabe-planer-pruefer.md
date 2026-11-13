# Übergabe: Planer und Prüfer für Hauptmenü und Speicher-Umbau

Stand: 11.11.2026, 22:50. Für einen frischen Chat. Der alte Überwacher-Chat (10./11.11.) ist zu lang und wird beendet.

## Rollen (S7even 11.11.)
- **Planer und Prüfer: Opus.** Plant, schreibt Aufträge, prüft Belege (Bilder selbst ansehen, Commits, Prüfzahlen). Baut nicht im Editor.
- **Bauer: Sonnet.** Als Helfer über das Agent-Werkzeug (`subagent_type: general-purpose`, `model: sonnet`) oder als eigener Chat. Mängel gehen als genauer Auftrag zurück an den Bauer.
- Opus als Bauer nur, wenn Sonnet an einer schweren Stelle scheitert.

## Der Prüfer haftet für das Gebaute (S7even 11.11.)
Der Prüfer behandelt alles Gebaute wie seinen eigenen Code. Er nimmt nichts ab, wofür er nicht selbst geradestehen würde.
- Er versteht, was gebaut wurde und warum es so gelöst ist (Diff, Generator-Skript, betroffene Funktionen ansehen), nicht nur das Bild.
- Er sucht selbst nach Fehlern: Randfälle, leere Daten, Koop-Gast, Schalter an und aus, Rückweg, was der Bauer nicht geprüft hat.
- Flickwerk nimmt er nicht ab. Er verlangt die Lösung an der Wurzel, auch wenn das Bild schon stimmt.
- „Nicht belegbar“ ist kein Abschluss: Er plant den Beleg (Testdaten, Play-Schritt) und lässt ihn bauen.
- Was er abnimmt, meldet er S7even als geprüft; was nicht, als offen mit Grund.

## So bleibt es schnell und sparsam
- Ein bis zwei Punkte je Bauer, mit Vorgabe zur Wurzel (nicht flicken: vorhandenen Weg des Pakets aufrufen statt Einzelteile nachbauen).
- Der Bauer liest nur `CLAUDE.md` und [die Kurz-Übergabe](2026-11-11-bau-kurzuebergabe.md), nicht die lange Kette. (Die Kurz-Übergabe schreibt der letzte Helfer am Ende; fehlt sie, zuerst von einem Haiku-Helfer aus der [Hauptmenü-Übergabe](2026-11-11-hauptmenue-uebergabe.md) ziehen lassen.)
- Nur ein Bauer im Editor. Arbeit ohne Editor (Listen, Pläne, STAND, Handtest-Seite) parallel an einen zweiten kleinen Helfer.
- Prüfen nur am Beleg: ein Bild je Punkt, `git log`, Prüfzahl. Keine langen Dateien in den Planer-Chat lesen.
- Neue Chats lassen sich nur in einem von S7even ausgelösten Arbeitsgang starten; Helfer über das Agent-Werkzeug gehen immer.

## Kontext klein halten (S7even 11.11.)
- Der Chat wird bei etwa 40 % Füllstand zusammengefasst, spätestens bei 60 %. Über 60 % wird kein neuer Auftrag begonnen.
- Das geschieht von selbst: `.claude/settings.json` setzt `CLAUDE_AUTOCOMPACT_PCT_OVERRIDE` auf 50 (gilt für neue Chats und Helfer). Ob die Desktop-App die Einstellung übernimmt, ist nicht dokumentiert: im ersten neuen Chat am Kontext-Kasten prüfen, ob bei etwa der Hälfte zusammengefasst wird. Greift sie nicht, sagt der Planer in einer Zeile Bescheid und S7even tippt `/compact` (das Modell selbst hat dafür kein Werkzeug).
- Damit dabei nichts verloren geht: Nach jedem Helfer-Bericht trägt der Planer den Stand in diese Datei ein (Abschnitt „Stand“) und committet.
- Füllt sich der Chat zu schnell (zweimal Zusammenfassen innerhalb eines Kapitels), oder beginnt ein neues Kapitel: neuer Planer/Prüfer und neuer Bauer mit dieser Datei als Start. Ein Kapitel = ein Planer-Chat.
- Helfer-Berichte kurz verlangen (höchstens 25 Zeilen), je Punkt ein Bild ansehen, keine langen Dateien in den Planer-Chat lesen.

## Wo was steht
- Entwürfe: `docs/superpowers/specs/2026-11-10-charakter-welt-trennung-design.md`, `…/2026-11-10-hauptmenue-ablauf-design.md`
- Pläne: `docs/superpowers/plans/2026-11-10-speicher-umbau.md`, `…/2026-11-10-hauptmenue-umbau.md`, `…/2026-11-11-menue-speicher-anschluss.md` (mit Löschliste)
- Handtest-Liste: `docs/tests/2026-11-11-menue-speicher-handtest.md` (27 Punkte, 9 brauchen einen zweiten Rechner)
- Belegbilder: `H:/ASH/Saved/qa/hm/`
- Gebaut wird in `H:\ASH`, Skripte in `G:\Game\Tools` (`hm_*.py`, `speicher_umbau/`)

## Stand
Fertig und geprüft:
- Speicher-Umbau Aufgaben 1–9 (Charakter-Datei, Ein-/Ausparken, Reise-Stufen, Sicherungen). Schalter `AshCharakterDateiAn` gespeichert AUS, bleibt aus bis nach S7evens Handtest.
- Hauptmenü: Band, Worlds, New World, Characters, Backups, Continue, Zurück-Kette, Lager mit sechs Einträgen. Daten echt (Continue, „left here“, „Last backup“, Skills, Carries).
- Lobby `L_AshLobby`: Entwurf von S7even gesichert (`de0537e`), Kamera, Plätze, Feuer, Editor-Platz angepasst (`eeaf0c6`, `de4f3b8`), Bild scharf (Kamera übersteuert `PostProcessVolume2`).
- Normalspiel-Probe: Schalter aus 4/4, an 5/5.

Seit 23 Uhr dazu, am Bild geprüft:
- Lager-Figuren: Ursache war der Test (rief nur `Load Pod`, das Spiel ruft dazu `LoadPlayerData` und `ApplyCustomization`). Test nachgezogen, Flicken aus `KoerperSichern` entfernt (dreht nur noch zur Kamera, setzt Schild-Namen). Bild `lager_vier_aufrecht_1920.png`, H:\ASH `1dd8725`.
- `BP_AshEditorFigur` und Aussehen-Fenster aus Characters → Appearance, New Character, erstem Start und Lager (`3217008`, Bilder `ed1_*` bis `ed4_*`). Die Figur wird beim Öffnen erzeugt und beim Schließen zerstört (Kind von `BP_LobbyPod`).
- Kurz-Übergabe für Bauer geschrieben, Handtest-Liste jetzt 34 Punkte.

12.11. 0 Uhr am Bild geprüft (H:\ASH `d420636`, G:\Game `283dc55b2`, Bild `ed5_lager_zurueck_1920.png`): Punkt 2 (Invite nur frei, Player Info nur belegt) und Punkt 6 (Anzeigenamen, Rückfall Objektname) abgenommen. Nebenbefund: zwei Invite-Kästchen rechts überdecken sich (Pod-Plätze auf der Karte zu dicht, Sache von S7evens Entwurf).

12.11. 0:35: Handtest-Seite Menü/Speicher veröffentlicht, 34 Punkte, Urteile im Seitenspeicher (Sammlung `bewertung`, lädt beim Öffnen): https://claude.ai/artifact/SgTFrrkkXQ5sgTzCgcfkUp (G:\Game `187b98529`, Code geprüft). Wird nach dem laufenden Bau um neue Punkte ergänzt.

12.11. 1 Uhr: Alter Überwacher-Chat beendet, sein Bauer hat nichts gebaut (zwei breite Scans haben den Editor eine Stunde blockiert; nie wieder ganz /Game scannen). Namens-Befund: `PlayerName` in 19 Dateien; für die Schlüssel-Frage reicht die enge Liste BPC_SocialSystem, BPC_PlayerComponent, BPC_LobbyComponent, BP_Holdable_Building, BP_Holdable_BuildingPlan, S_PlayerInfo; Chat und W_Subtitle rufen BFL.GetPlayerName direkt. Wurzeln Aussehen: leerer AshFigurCode → Anzeige 0 = Brown; FensterPod lädt leeres MakeSPlayerSave statt CHAR_<id>. Bauer für Aussehen läuft (wartet auf den Editor). Editor-Neustart durch den Planer wurde von der Rechte-Prüfung abgelehnt.

12.11. 2 Uhr: Aussehen-Fenster gebaut, Code geprüft, im Play NICHT belegt (H:\ASH `42db756`, G:\Game `2c74baafc`, `8e6b08854`). FensterPod lädt `CHAR_<Id>[_Host]` → LoadPlayerData; ohne Code wendet `FensterStandardCode` 18× Eintrag 0 an (Anzeige = Figur). Vorbehalt Prüfer: Ohne gespeicherten Code zeigt das Fenster jetzt Code 0, das Spiel aber weiter das Paket-Standardaussehen, bis „Done“ speichert. Play-Lauf brach ab: `L_AshTests` ungespeichert (Lese-Markierungen der Scans) → Editor muss ohne Speichern neu starten (Planer darf nicht: Rechte-Prüfung). Plan liegt fertig in `H:/ASH/Saved/qa/hm/plan.json`; Plan-Schlüssel `ruestung` in hm_play.py setzt die Felder noch nicht (Log: alle leer), vor dem Lauf beheben.

12.11. 2:15 Gegenprüfung (unabhängiger Prüfer, vom Planer nachgeprüft):
- HOCH, bestätigt: `FensterStandardCode` zurücknehmen. Construct ruft FensterAnwenden → `FigurSpeichern` (`u5_u6_05_fenster.py` F_ANWENDEN): Schon das Öffnen schreibt 18× 0 nach SAV_Customization, danach wendet FigurLaden ihn im Spiel an (Öffnen + Back ändert das Aussehen). Wurzel „Eyes Brown“ neu suchen: Was macht FigurAnwenden mit leerem Code (lässt es das Paket-Aussehen stehen oder setzt es 0)? Anzeige dann aus dem echten Zustand lesen, nichts speichern.
- Mittel: FensterPod nimmt Spielerdaten aus CHAR_<Id>, Aussehen aber aus der gemeinsamen SAV_Customization (New Character trägt Gesicht des zuletzt gewählten). Prüfen, ob AussehenHolen beim Wählen immer läuft.
- Mittel: Schalter aus/kein Charakter → Fenster zeigt Unterwäsche, Lager dieselbe Figur mit Ausrüstung. Bei Schalter aus den alten Weg des Lagers (Laufzeit-Spielerdaten) nehmen.
- Niedrig: leere Id lädt `CHAR__Host` (DoesSaveGameExist fehlt); Anzeigenamen greifen im gepackten Spiel nicht (nur Objektname), besser Tags; feste 18.
- Mittel, Koop: FensterLager zeigt Invite an jedem freien Platz, auch beim Gast; mit zwei Spielern prüfen.
- `ruestung` in hm_play.py kaputt (FName leer = None, Regex greift nicht); Bauer behebt gerade.

12.11. 2:30: Rüstungs-Testdaten in hm_play.py behoben (Probe ohne Play: Felder gefüllt). Charaktername: `BPC_PlayerComponent.SetData` setzt PlayerName über `BFL_AshMenuDaten.AnzeigeName` (Figur-Name repliziert, lokale Datei nur beim lokalen Spieler, sonst Steam) – Code geprüft, Schlüssel-Frage sauber (UniqueID ist Schlüssel). Play offen: Steht der Gast-Name schon bei SetData? Sonst Nachziehen per OnRep/Timer. H:\ASH `dddb1d7`, G:\Game `2a2602dd8`.

12.11. 2:45: `FensterStandardCode` zurückgenommen (Diff geprüft; H:\ASH `a3aa19a`, G:\Game `598c2e0cf`). „Eyes Brown“: Anzeige und FigurAnwenden nutzen bei leerem Code beide Index 0; blaue Augen kommen vermutlich aus dem Paket-Aussehen (ApplyCustomization in FensterPod), das stehen bleibt – erst im Play entscheidbar.
Ab hier blockiert: Alles Weitere braucht Play (Aussehen ed6, Name im Lager/Gast, Hals/Kopf in Bewegung, Größen-Regel-Bilder) oder die Karte L_AshTests (Testkarte). Beides erst nach Editor-Neustart ohne Speichern (S7even morgens). Reihenfolge danach: 1) Play-Plan ed6 laufen lassen + Lager-Name, 2) Augen-Wurzel nach Bild, 3) Hals/Kopf, 4) Testkarte, 5) Größen-Regel, 6) Handtest-Seite um neue Punkte ergänzen.

12.11. 9:20 (nach Editor-Neustart): Play ed6/ed7/ed8 am Bild geprüft. Abgenommen: Name „Testa“ am Lager-Platz (ed7, Pod nur mit Testnamen); Rüstung im Aussehen-Fenster (ed8: Leinenhemd + Hose; Wurzel: LoadPlayerData lief vor ApplyCustomization, GenderType noch Male); Figur beim zweiten Öffnen (Wurzel: leere Id → Cast auf `CHAR__Host` ohne Ausgang brach FensterPod ab). H:\ASH `8755f5b`, G:\Game `76e624e7f`, `b653b54b3`, `66d4b0eb4` (hm_play.sh liest neuestes Ash*.log). Weiter offen: „Eyes Brown“ bei blauen Augen (ed8 unverändert); Lager ruft im Paket (`BPC_LobbyComponent.CLIENTLoadPod`) vermutlich auch LoadPlayerData vor ApplyCustomization (Rüstung im Lager ungeprüft); Prüfsumme `SAVE_LocalData.sav` weicht ab (Datei vom 11.11. 22:02, Grundlinie älter, ungeklärt); `BP_LobbyPod`, `AC_AshKleidung` nur lesemarkiert, nicht speichern. Auf ed8 wirkt der Halsansatz (Schultern spitz zum Hals) auffällig → Hals/Kopf-Prüfung.

12.11. 10:15: „Eyes Brown“ behoben (H:\ASH `dfeb1f6`, G:\Game `3fb4ae86c`, `f81c19d8f`; Male-Figur zeigt „—“). Manny→Ash-Figur (S7even: „tausch Manny gegen die Ash-Figur“): Pod immer MetaHuman über `AshStandardData` (H:\ASH `c53f0a5`), Lager-Reihenfolge ApplyCustomization vor LoadPlayerData in CLIENTLoadPod und CLIENTSetupMainPod (`11012ee`); Leader bleibt Manny wie bei der Spielfigur. Am Bild: Hemd im Lager ok. NICHT abgenommen: großes Halsloch (Körper endet mit rundem Kragen-Rand, ed10_hals_*), Lager-Figuren kahl. Pod ignoriert jetzt Paket-Aussehensdaten (andere Spieler im Lager zeigen Standard). Bauer an Halsloch + Haaren.

12.11. 11 Uhr, S7even: Ich-Sicht von UMPS bleibt (gefällt besser als die alte Ash-Ich-Sicht; ThirdPersonCharacter nutzt schon BPC_SPFP_PlayerComponent, kein AC_AshCameraMode). Figur bleibt beim Weg vom 09.11. (Laufzeit-Umrechnung wie UMPS/Oskar), keine alten _MH-Animationen holen. Halsloch kam vom Pod-Aufbau (Gesicht am Manny), nicht vom Weg.

12.11. 12 Uhr: Spielfigur in Bewegung (L_AshTests, Tools/hm_bewegung.py/.sh, hm_bew_plaene.py; G:\Game 675742fa8, 454848c71, ae17c6062; Bilder ed12_spiel_*): Hals/Kopf in dritter Person bei Stand, Gehen, Laufen, Drehen, Blick nahtlos – abgenommen. Offen: (1) ~~AshHeadForOwner Accessed None~~ behoben 12.11. (IsValid-Wache AshOwnerNoSee, H:\ASH 1bd072d, G:\Game 7b4a5d6fd; letzter Lauf 0 Accessed None, Bilder ed13_*); (2) Ich-Sicht ohne sichtbaren Körper beim Blick nach unten: S7even 12.11. „so lassen“; (3) Haar der Spielfigur wirkt fast kahl (Kurzhaar, wie im Lager); (4) Setzen von max_walk_speed per Python ließ Gesicht/Haar verschwinden (Prüf-Artefakt oder echter Fehler beim Sprint, ungeprüft).

12.11. nachmittags: Testkarte L_AshTests Platz „Save“ im Hof 14 (H:\ASH a3d3602, G:\Game 457b0e069), am Bild ok. Fenster-Prüfung jetzt 45/52 (vorher 52/52): P schließt das Pausenmenü nicht mehr, sechs Folgefehler (C, Kiste E/Q/Shift+G/Tab, Werkbank E). Wurzel offen, Rückschritt – nach der Inventar-Vorschau beheben. Inventar-Vorschau BP_CharacterView zeigt UE5-Paketfigur (S7even 12.11.: „mach das“) → Bauer läuft.

12.11. P-Taste: Fenster-Prüfung wieder 52/52 (H:\ASH 2f65245: P-Knoten in BP_PlayerController „Execute When Paused“, nötig seit Pause-Umbau c27cc11; G:\Game 59ff97347: Prüfskript Kisten-Blick 100/-35). Offen Handtest: Kiste aus 130 cm schräg (Ich-Sicht) anwählbar? Inventar-Vorschau bei Direkt-Play schon MetaHuman; ohne Spielstand (Fenster-Prüfung) Paketfigur → Bauer an Ersatz-Figur.

12.11. Ersatz-Figur: Wurzel war der alte Prüf-Spielstand saves_v2 (SAVE_Customization vom 05.11., GenderType Male). BPC_PlayerComponent.LoadCustomizationData gibt bei Male jetzt die MetaHuman-Vorgabe zurück (H:\ASH e687cc3, G:\Game 5efe2041c); Female unverändert (Frau-Entwurf offen). Am Bild ed16_d: MetaHuman mit Hemd, keine Schulterteile; Fenster-Prüfung 52/52. Roter Paket-Text und Kopf-Ausschnitt behoben (W_ArmorPanel, H:\ASH 0cec920, G:\Game 2d7da2299; ed17_inventar am Bild ok, 52/52). Offen: Haar wirkt kahl.

12.11. Haare: Spielfigur und Lager-Pod zeigen Bürstenschnitt, Brauen und Bart klar (AC_AshFigur: GroomMaterialFrei räumt Überschreib-Materialien, FigurStandard setzt Code [0] ohne Spielstand; H:\ASH 134415f, 2be540e; G:\Game 3b07ff41f; ed18_nachher_vorn/lager am Bild ok, 52/52). Offen: Inventar-Vorschau (SceneCapture) zeichnet keine Haar-Strähnen, Kopf kahl und Bild dunkel (ed18_nachher_inventar_kopf).

12.11. Inventar-Haar: Vorschau zeigt Haar, Brauen, Bart (BP_CharacterView GroomLodFrei: LODBias -7, Aufnahme wählte Cards-LOD ohne Cards; PointLight auch Kanal 1, 6000; H:\ASH b06ed63, G:\Game 1c770e931; ed19_inventar am Bild, 52/52). Offen: Haar/Bart in der Vorschau goldgelb und körnig statt schwarz, Haut orange (warmes Licht 255/205/124). Dirty-Markierung der drei Groom-Pakete im Editor: nicht speichern. Überbleibsel SaveGames_hm_lauf_144507 auf Löschliste.

12.11. Vorschau-Farbe: Haar/Brauen/Bart dunkel, Haut natürlich (BP_CharacterView GroomMaterialAusFigur übernimmt die MIDs der Spielfigur; Licht 255/245/230, 3000; RT_CharacterView 1024x2048; H:/ASH 64951ff, G:/Game 6b6b166e0; ed20_inventar_kopf am Bild ok, 52/52). Offen: RT-Größe nur lokal (Content/Ash/Shared/BaseAssets/ steht in .gitignore), kleiner rötlicher Punkt am Scheitel, Bart leicht gesprenkelt.

12.11. Vorschau festgemacht und Kleidung: RT-Größe 1024x2048 per RtGroesse in BP_CharacterView (RT liegt in gitignoriertem BaseAssets; H:/ASH a8e4fe5, G:/Game a036996da; im Play 1024x2048 belegt). Kleidungstest: Leinenhemd/-hose erscheinen sofort in der Vorschau; Leinenschuhe fehlten an Spielfigur und Vorschau (DT_ItemData Ash_Cloth_Linen_Feet ohne Armor Mesh) → behoben (H:/ASH b37beb3, G:/Game 0099e5dab; ed22_12_schuhe am Bild ok, 52/52). Offen: Ablegen per Klick ungeprüft (Enum aus Python nicht übergebbar); übrige Ash_Cloth-Zeilen (Wolle, Leder, Leinenhaube, Kette, Paladin, Schurke, Bürger) ohne MetaHuman-Modell bzw. Armor Mesh, Modelle in Tools/ash_tables/ash_kleidung.csv.

12.11. Lager eigenes Aussehen: BPC_LobbyComponent.FigurEigene wendet SAV_Customization.AshFigurCode auf den Haupt-Pod an (Ende CLIENTSetupMainPod; H:/ASH 96fe031, G:/Game fc342dab6; ed23_a_nah anderer Code am Bild ok, ed23_b Standard, 52/52). Offen: Mitspieler-Pods zeigen Standard – Code braucht neuen Server-RPC, Replikations-Flags an Custom Events per Werkzeug nicht setzbar, S_PlayerCustomization ohne Code-Feld.

12.11. Kleidung: 33 Ash_Cloth-Zeilen in DT_ItemData mit MetaHuman-Modell aus ash_kleidung.csv (H:/ASH da7e198, G:/Game 5c1c9b1e5); Wolle, Leder, Kette, Paladin, Schurke, Bürger in der Vorschau am Bild vollständig (ed24_*_inv), 52/52. Offen: Durchstechen in Bewegung, Haarsträhne vor Lederkapuze, orange Fleck auf Schurkenkapuze, zweite Schurken-Reihe ungeprüft, Ablegen per Klick ungeprüft. Mitspieler-Lager: S7even legt SERVERFigurCode/CLIENTFigurCode von Hand an (Anleitung 65).

12.11. Mitspieler im Lager: SERVERFigurCode/CLIENTFigurCode (S7even von Hand) verbunden, FigurVerteilen/FigurSendenAn/FigurPodAnwenden (H:/ASH 95cb488, G:/Game 1e2399f1a). Zwei Spieler im Editor-Play: beide Fenster zeigen beide Pods richtig (ed25_montage am Bild ok), auch Spätbeitritt; 52/52. Offen: Aussehen-Änderung im Lager wird nicht neu geschickt; Warnung „index -1 BindGroomAsset“ aus AC_AshFigur.FigurAnwenden (Code A wirkt fast kahl – prüfen); Reliable nicht auslesbar; Handtest mit echtem Netz.

12.11. Haar-Aussetzer Inventar behoben: Neuaufbau setzte Groom/Binding erneut (GroomUebernehmen nur bei Änderung, GroomLodOk; H:/ASH 0174be1, G:/Game 605b8e2ca; 207 Bilder ohne Aussetzer, 52/52). Füße: eben, Treppe, Schuhe an/aus, Vorschau ok (ed26_blatt_*); an Hängen stehen Füße waagrecht und tauchen ein (ed26_blatt_rampe_*) – Fuß-Ausgleich laut bewegung-einbau.md absichtlich überbrückt, Entscheidung S7even offen.

12.11. Prüf-Team (Figur, Aussehen, Inventar, Kleidung, Lager): Prüfer A 15 Befunde, Prüfer C 14, Beratung erledigt. Behoben in AC_AshFigur (H:/ASH a481f01, G:/Game c79c37e66, 52/52): A6 Fremdfiguren bekommen Aussehen (FigurLaden/FigurVerbinden für alle; ed28_nachher3_* am Bild ok), A5 index -1 Binding, A12 Doppel-Anwenden, A13 erstes Aussehen speichern. Offen A6: Gast-Code kommt im Spiel nicht zum Server, braucht Hand-Ereignis SERVERFigurCode auf AC_AshFigur (Anleitung 66). C3 orange Brauen = Farbe Haarfarbe_Rot (ash_figur_farben.csv p2 0.9), Frage an S7even.

12.11. Prüf-Team Lager behoben (H:/ASH 26001fd, G:/Game 05120fdaf): A1 Delay raus, Vormerkung FigurWartend; A4 freie Plätze FigurStandard, leerer Code sendet [0]; A15 Aussehen-Fenster schließen → FigurAktualisieren; A2 Prüfung Länge/Wert/Rate; A3 Vergleich GetOwner; A10 Schleife über ungültige Pods (Teil 1 war kein Fehler). Drei Spieler ed29_drei.sh PASSED 33 Punkte, ed29_a1_* am Bild ok, 52/52. Offen: Aussehen-Fenster per Klick ungespielt.

12.11. Prüf-Team Bedienung behoben (H:/ASH 0a116fb, G:/Game 1d30f5acf, 52/52, ed31_nach_* am Bild ok): C4 NECK/RING ausgeblendet, C5 Meldung „Backpack“ aus ST_AshUI + dunkler Hintergrund, C2 Lager-Hilfstexte 14, C8 „Nothing nearby“. A7/A8/A9 im Play nicht nachweisbar, nichts geändert (G:/Game 3b0e1643c). Neuer Fund ed31_lager_kopf: Lager-Figur aus normaler Entfernung kahl (Groom-LOD ab Entfernung = Cards ohne Cards, wie in der Vorschau) – trifft vermutlich alle Figuren im Spiel. Invite-Kästchen überlappen. Offen: DE-Texte noch nicht in locres (Tools/sprache/lokalisierung.sh), „Rucksack voll …“ fest deutsch.

12.11. Haar auf Entfernung behoben: AC_AshFigur.FigurHaarLod (LODBias -6 für Hair/Beard/Brows/Lashes, am Ende FigurAnwenden; H:/ASH 4d52d40, G:/Game 5798074cb). ed32_vergleich_abstand am Bild: vorher ab 6 m kahl, nachher bis 20 m Haar und Bart. Kosten 0,6 ms GPU je Figur, 1,46 ms bei 4 Lager-Figuren. 52/52. Invite-Kästchen an belegten Plätzen schon richtig; Überlappung Pod 3/4 kommt von der Pod-Lage auf L_AshLobby (S7even, Anleitung 64).

12.11. abends Gegenprüfung (unabhängig): Koop im Spiel nicht bereit, A6-Beleg Host→Gast war nachgestellt; Bericht und STAND berichtigt (04febeab7). Nacharbeit AC_AshFigur (H:/ASH 2c6ac56, G:/Game a9599ba97, 52/52): Fremde ohne Code → FigurStandard + FigurHaarLod nach FigurVerbinden (ed35_host_sieht_gast_10m echt, ohne Nachstellen: Gast mit Haar); OnRep überspringt eigene Figur; Groom/Bindung nur bei Änderung; FigurHaarLod alle Gruppen (Hair_L_Straight, Hair_S_PulledBack haben 2); Make-Knoten hatte alle Override-Haken an (Strähnen bis 30× zu dick) → aus. Offen: gleicher Make-Fehler in BP_CharacterView.GroomLodEins; Gast-Figur sprang in 2 von 3 Läufen bei 1,3 s auf BuzzCut_K1 (Ursache unklar); Haar-Ausfall beim Start nur am Graph belegt.

12.11. spät Nacharbeit (H:/ASH 571a70d, G:/Game 448817a49, 52/52, ed29_drei und ed36_drei PASSED): Vorschau-Make-Knoten Override aus (Haar nicht mehr körnig, aber dünner/heller, Brauen schwach, ed36_kopf_vergleich – S7even ansehen); Lager merkt zu schnellen Code (FigurMerk) und sendet nach 0,55 s nach, FigurSendenAn immer; FigurWartendAnwenden liest vor der Schleife (nur Code-Lesung belegt); BuzzCut-Sprung: ApplyArmorMeshes → LoadPlayerCustomization (Paket-Weg) setzte Vorlage-Frisur, jetzt AshFigurNachziehen → FigurLaden danach (6 Läufe ohne Sprung). Offen: AC_AshFigur im Editor nur durch entfernte Spur-Knoten dirty, nicht speichern; Lager-Aussehen-Fenster wählt Frisur weiter über Paket-Weg.

12.11. 23 Uhr: Gast-Aussehen zum Server gebaut (S7evens Hand-Ereignis SERVERFigurCode; FigurServerSetzen mit Prüfung, FigurAnServer nach FigurLaden und FigurSpeichern; H:/ASH 5f24465, G:/Game b1a0c7997). Zwei Spieler echt (RPC, Prüfung, Replikation, Anzeige; Auslöser FigurAnwenden/Speichern per Python im eigenen Fenster): Host sieht Gast mit Code B, Gast sieht Host mit A (ed37_* am Bild ok, Langhaar auch auf 10 m), 52/52. Offen: Test auf zwei Rechnern, Reliable-Häkchen nicht auslesbar.

12.11. 23:50: Gemeldet von S7even: In der Ich-Sicht sind die Wimpern sichtbar und der Kopfschatten passt nicht; im Charakter-Creator geht Random nicht. Nicht belegt, weil der Editor ungespeicherte Arbeit von S7even enthält (L_AshLobby, BP_AshGameInstance). Vorbereitet: Tools/ed38_spiel.py/.sh, ed38_plan.json, ed38_dirty.py. Verdacht Wimpern: AshHeadForOwner läuft nur in ThirdPersonCharacter (Set ViewMode, Update Customization); FigurAnwenden/FigurHaarLod setzen Wimpern danach neu → Fix-Vorschlag: AshHeadForOwner(true) am Ende von FigurAnwenden für die lokale Figur. Verdacht Random: FigurZufall nutzt AnzahlVon(Art); sind TeileArt/FarbenArt auf der Creator-Figur leer, ist der Bereich (0,-1).

13.11. 0:30 Handtest (Seite SgTFrrkkXQ5sgTzCgcfkUp, ausgelesen): 15 beurteilt. Passt: 1–6, 8, 9, 10, 13, 15 (6: Carries zeigt Getragenes). Falsch: 7 Charakter löschen – Charakter bleibt in der Liste; 11 Lager-Aussehen – Wunsch: Knopf „Kleidung verstecken“ im Aussehen-Fenster, wenn der Charakter Kleidung trägt; 12 Welt ohne Lager – tickender Ton wie im Lager, kurzer Hänger, dann im Spiel; gewünscht: direkt Ladebild, dann Welt, ohne Ton; 14 „demo“ ist keine Karte (Text falsch, neu formuliert). S7even zusätzlich: beim Lager-Start ein Titel in Ash-Schrift (gemeldet als „Tiger“, gelesen als Titel). S7even hat L_AshLobby komplett umgebaut und gespeichert (H:\ASH, nicht committet); BP_AshGameInstance ungespeichert (Schalter für Handtest?).

13.11. 1 Uhr: Ich-Sicht behoben: Kopfteile hatten owner_no_see/cast_hidden_shadow=False (Messung im Play); AC_AshFigur.FigurKopfOwner am Ende von FigurAnwenden nur für lokal gesteuerte Figur (H:/ASH 1850d31, G:/Game d1900d4e1); ed38_nachher_schatten2 Kopfschatten am Bild ok, Fremdfigur weiter mit Kopf, 52/52. Auslöser-Commit nicht belegt; Wimpern im Vorher-Bild nicht gesehen – S7even prüft. Random im Creator behoben: FigurZufall nutzte reines MakeArray (immer [0]) → Variable ZufallCode (H:/ASH 5b0bf5d, G:/Game f58f02e8a); ed39_nachher_zufall1–3 drei verschiedene Figuren am Bild, 52/52. Offen: Umschalten auf Dritte Person nach Aussehen-Änderung ungeprüft.

13.11. 1–4 Uhr (Planer local_e1d5b203, Bauer Sonnet, alles im Play belegt, 52/52): Handtest 7 Löschen ohne Platzhalter Runa/Halvar (H:/ASH 0efe815); Handtest 12 Welt ohne Lager startet ohne Countdown per servertravel (0efe815, Ladebild nur mit nahtloser Reise, im Editor nachgestellt, gepacktes Spiel ungeprüft). Ich-Sicht: Wimpern ohne Hauptdurchgang (9ed0429, nur Flag-Messung), Dritte Person nach V setzt Hauptdurchgang zurück (2196051); Hals-/Kopfschatten nicht nachstellbar → Frage an S7even. Lager-Titel Weltname in Cinzel (c0cb1df, nur Host). Hide clothing im Aussehen-Fenster (35e265e), Unterhose bleibt (abf4f97). Enshrouded-Kleinteile: Sperre ohne Charakter (24e71a9, nur bei Schalter an), Name/Continue nach Delete echt (75ad3f6, neue BFL AktuellerCharakterEcht), Log-Zeilen [AshMenu]/[AshStart] (bbec01c), „zuletzt gespielt“ AshZuletzt an SAV_ServerData + Sortierung (6525a07, Sortierung nachgestellt), Weltwahl mit echtem Namen, Uhr HH:MM in Continue, Welt-Liste, Detail, Backups. Werkzeug: bt_dsl.compile_errors liest das jüngste Ash*.log. Nächstes Kapitel geplant vom Chat local_b20bd0b2: docs/superpowers/plans/2026-11-13-probe-harte-teile.md. Gegenprüfung (Sonnet, nur lesend): alle Commits sauber, nichts Verbotenes; hält: 7, Dritte Person, Hide clothing, Unterhose, Sperre, Name nach Delete, Weltwahl, Uhr. Unbelegt/teils: Wimpern nur Flags, Titel-Timing, Log-Zeilen teils, Sortierung nachgestellt, Sperre „nur bei Schalter an“ nur laut Commit, Handtest 12 nur Editor-Play, Kopf beim Mitspieler: 2196051 hatte das Gesicht fremder Figuren abgeschaltet (schwarzer Kopf, beide Richtungen) → behoben in AshOwnerNoSee nur für lokal gesteuerte Figur (H:/ASH 45b1f6f, 2 Fenster, Position nachgestellt, Bilder ed44_*_vorn, 52/52). Host-Code im Test war BuzzCut ohne Bart, kein Fehler. Handtest-Seite um Teil G (47–54) ergänzt.

Offen, nächster Bauer:
1. Charaktername in den Paket-Fenstern über `BFL_OnlineSystem.GetPlayerName`. `GetPlayerUniqueID` nutzt ihn nicht (nimmt `PlayerState.GetPlayerName`). Noch zu belegen: ob die Aufrufer (`BPC_AshWeltDaten`, `BPC_LobbyComponent`, `BPC_MissionComponent`, `BPC_PlayerComponent`, `BP_PlayerController`) den Namen als Schlüssel brauchen.
2. Lager: Nach Schließen des Aussehen-Fensters erscheinen „Invite a friend“-Kästchen auch an belegten Plätzen (`FensterLager(true)`).
3. Aussehen-Fenster: ohne `SAVE_Customization` zeigt es „Eyes Brown“ bei blauen Augen (Anzeige aus den echten Werten lesen); Figur trägt Standard-Unterwäsche statt der Rüstung des Charakters.
4. Größen-Regel der übrigen Menüs, Bild vom Pausenmenü.
5. Testkarte `L_AshTests`: Fenster-Prüfung 52/52, Schild „Speichern“, Kiste.
6. Kameras und Marke am Editor-Platz werden über Objektnamen gefunden (`CameraActor_0`, `CameraActor_2`, `StaticMeshActor_15` in `Tools/hm_editor2.py`): bricht, wenn S7even sie in der Karte ersetzt. Besser über Tags finden.

Danach offen:
- Hals und Kopf des MetaHuman (S7even 12.11.): Sitz der Naht prüfen, vor allem in Bewegung (Stand, Gehen, Laufen, Drehen, Kopf-Blick, Ich-Sicht, Lager-/Editor-Figur). Beleg: Nahbilder vorn und seitlich aus Play während der Bewegung, mehrere Zeitpunkte. Erst nach dem laufenden Bauer.
- „Carries“ mit Waffen (Halter-Daten haben keine Gegenstands-Kennung; anderer Weg nötig).
- Welt eines Freundes gilt immer als nicht erreichbar (keine Sitzungssuche).
- Zwei-Fenster-Test ohne Steam (Anschluss Aufgabe 6).
- Handtest als Artifact-Seite mit Urteils-Knöpfen, dann Handtest durch S7even, dann Schalter an.
- Löschliste freigeben lassen (97 Testordner `H:/ASH/Saved/SaveGames_*`, Probe-Skripte, Temp-DSL, Test-Helfer, alte Kulisse am alten Lager-Ort). Nichts ohne Ja löschen.

Nachtrag alter Überwacher-Chat, 12.11. nachts (letzter Eintrag): Fertig und am Bild geprüft: „Invite a friend“ nur an freien Plätzen (H:\ASH `d420636`), Editor-Platz über Anzeigenamen gefunden (im gepackten Spiel nur Rückfall auf Objektnamen, besser Tags). ACHTUNG: Ein Sonnet-Helfer des alten Chats arbeitet noch im Editor (Charaktername über die replizierte Variable `PlayerName` der `BPC_PlayerComponent` statt `GetPlayerName`; Testkarte `L_AshTests` mit Fenster-Prüfung; Anzeige „Eyes Brown“ im Aussehen-Fenster). Bis sein Stand in der Kurz-Übergabe steht, keinen zweiten Bauer in den Editor. Sein Ergebnis ist ungeprüft. Offen für S7even: zwei „Invite a friend“-Kästchen überlappen rechts (Plätze stehen von der Kamera aus hintereinander).

## Offene Fragen an S7even (eine pro Runde)
- Bewegungs-Mischung (GASP 5.8 + Action Adventure Movement + Ash-Kampf): „passt“?
- Fünf Fragen im Entwurf `docs/superpowers/specs/2026-11-11-schaden-umps-design.md`.
- `CLAUDE.md`: Testkarte heißt in H:\ASH `L_AshTests`; Ortszeit ist UTC+1.
- Lockpick: Urteil „anders“ ohne Notiz.

## Fallen
- S7even arbeitet selbst an `L_AshLobby`. Vor jedem Kartenwechsel `get_dirty_map_packages()`; ungespeichert = nicht laden. Karte nur auf seinen Auftrag ändern.
- `read_graph_dsl` markiert Pakete ungespeichert. S7even speichert nur seine Karte, nie „Save All“.
- Fertige DSL nie lesen und zurückschreiben, immer aus dem Generator-Skript neu.
- Kein `python` ohne Pfad im Git Bash (hängt).
- Play-Läufe nur über `Tools/hm_play.sh` und die `lauf*.sh` (legen Spielstände beiseite).
