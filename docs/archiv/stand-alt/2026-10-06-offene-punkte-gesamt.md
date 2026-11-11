> **Ersetzt durch [docs/STAND.md](../STAND.md) (17.10.2026).** Nur noch Verlauf, hier nichts mehr eintragen.

# Offene Punkte gesamt – Stand 06.10.2026 nachts

> **Abgelöst am 09.10.:** Reihenfolge und offene Punkte stehen jetzt in `docs/analysis/2026-10-08-gesamtueberblick-roadmap.md` (Roadmap A–I), die offenen Handtests auf der gemeinsamen Abnahme-Seite (Schritt C). Tal-Punkte ruhen bis zum Tal-Neubau (Schritt H). Diese Liste bleibt als Nachschlagewerk.

Alle offenen Punkte aus den Übergaben (Mapbau, P6, Crafting/Wasser), den Testseiten-Datenbanken, den Checklisten, Ledgern, dem Gedächtnis und dem Git-Stand, in der Reihenfolge zum Abarbeiten. Erzeugt von `Tools/archiv-altes-ash/build_offene_punkte.py`; Seite zum Abhaken: docs/tests/seiten/ash-offene-punkte.html (Artifact, Datenbank-Sammlung `punkte`).

Wer: **du** = braucht dich · **Claude** = läuft ohne dich · **gemeinsam** · **Info** = geparkt.

## 0 · Sofort
_fünf Minuten, vor allem anderen_

- [ ] **s1 · AshLager speichern und schließen** (du) – Im AshLager-Fenster „File → Save All“ (5 Teile deines Fab-Imports „Survival Kit – Bow“ + eine leere Karte), dann das Lager schließen. Den Ash-Editor dabei offen lassen. Solange das Lager läuft, läuft Play nur mit 3 bis 20 Bildern pro Sekunde, und die Wasser-Prüfung misst falsch.
- [ ] **s2 · Gruppe 4 der Kampf-Seite nachtragen** (du) – Seite „Ash Testlauf Offen“ (https://claude.ai/artifact/7BFFmG3sMHoD9njgYtWoih) neu laden und nr1, ng8b, ng5b, ng6b, ng7b, ng4b, ni1b umklicken, oder die sieben Ergebnisse im Chat nennen. In der Datenbank fehlen sie, der neueste Eintrag dort ist vom 04.10.
- [ ] **s3 · GitHub-Repo fischkopf1290/ue5 privat stellen oder löschen** (du) – Es ist leer, aber öffentlich. Claude löscht keine Repos.

## 1 · Claude erledigt
_nach s1, du musst nichts tun – nur damit du weißt, was läuft_

- [ ] **c1 · Wasser-Prüfung Becken und Unterwasser neu laufen lassen** (Claude) – Tools/archiv-altes-ash/check_water_all.sh, mindestens becken und unterwasser. Rot seit 06.10. 16:15 (erster Lauf nach Crafting Task 10). Vermutung: Spiel zu langsam wegen Lager. Bleiben sie rot: Task-10-Änderungen durchsehen.
- [ ] **c2 · AC_AshTemperature klären** (Claude) – Geändert, nicht committet (gespeichert 06.10. 15:58 durch setup_water.py, P6 beansprucht die Änderung nicht). Zusammen mit c1 per Pfad committen oder verwerfen. Verwerfen nur bei geschlossenem Editor.
- [ ] **c3 · Wasser-Testseite und Wasser-Checkliste aktualisieren** (Claude) – wa10–wa13 und wa28 auf Behälter umschreiben, wa25 auf 80 s, wa34 auf 12 cm, Teich-Erwähnungen raus, wa7/wa8/wa10/wa12/wa32 als ersetzt kennzeichnen. Gleiche Adresse, Sammlung checks behalten. Kopf von docs/tests/week-07-wasser-checkliste.md nachziehen.
- [ ] **c4 · Tal-Seite ta8 an Task 10 anpassen** (Claude) – ta8 sagt noch „E halten füllt den Krug“. Seit Task 10 füllt E halten alle Behälter.
- [ ] **c5 · Anleitung: doppelte Nummer 16 umnummerieren** (Claude) – docs/anleitungen/editor-einstellungen.md: Tal-Abschnitt „16. ESRPG-Voraussetzungen im Tal“ steht zwischen §26 und §27, §16 gibt es schon. Auf §28 umnummerieren; der Abschlussbericht zitiert §26/§27.
- [ ] **c6 · Mesh-Katalog nachziehen** (Claude) – docs/reference/mesh-quellen.md: Pilze gefunden (DzenGame), Bogen und Köcher gekauft, Steinwerkzeug-Kauf offen.
- [ ] **c7 · Vier verschwundene Lager-Pakete als „entfernt“ eintragen** (Claude) – Animal_pack_ultra, DG_medieval_VK, ScavengersLootPack_CompletePack, Survival_Items_Pack in docs/reference/lager-lizenzen.md und docs/analysis/2026-10-01-offene-punkte.md §E.
- [ ] **c8 · Plan Teil 2 auf Stand bringen** (Claude) – Berufs-Fenster gibt es (WBP_AshProfessions, Taste B), „Crafting Tasks 1–9“ ist veraltet. Zusammen mit der Abnahme (p1).
- [ ] **c9 · ESRPG-Rennen im Blackboard beheben** (Claude) – Ziel, das in den ersten 0,1 s nach Controller-Start gesetzt wird, fehlt im Blackboard (Bandit läuft mit, greift nie an). Abhilfe in Tools/archiv-altes-ash/add_bandit.mjs: nach RunAI das Ziel erneut schreiben. Braucht den Ash-Editor.
- [ ] **c10 · Weitere Prüfskripte auf die Spielzeit-Uhr umstellen** (Claude) – Tools/check_*.py wie check_bandits.py und check_combat.py (GetTimeSeconds des Servers statt Slate-dt). Bei 3–15 Bildern/s messen sie sonst falsch.
- [ ] **c11 · Schwarze Bild-Aufnahmen im Lager-Editor klären (niedrige Priorität)** (Claude) – Betrifft auch frisch gebaute Karten in Ash. Vermutung: Editor-Fenster im Hintergrund zeichnet nicht neu. Lager im Vordergrund, nicht während du in Ash testest.
- [ ] **c12 · Fackel wärmt? Stand prüfen** (Claude) – Dein Wunsch aus Woche 6 (t5): „Fackel soll auch wärmen, jede Art von Feuer.“ Ob das gebaut ist, ist nirgends vermerkt.
- [ ] **c17 · Kampf-Nacharbeit aus dem Handtest 06.10. nachts** (Claude) – Sieben Probleme von der Seite „Ash Testlauf Offen“ (week-08-checkliste.md unten): k2 Rolle nach hinten, Gesicht buggt kurz (du hast ein Video, bitte schicken); k7 Seitrolle, A/D loslassen = kleiner Teleport zurück; l2 Seitrolle mit Lock-on hält den Abstand nicht; ng7b Flucht nur rückwärts, Gesicht zum Spieler (auch Anführer g7); nr1 Regen unter dem Dach besser, aber in der Ferne keine Tropfen mehr; ws3 Starkregen sieht nicht stark aus; ws7 Ringe statt Kronen (gemeinsam ansehen, k5). Dazu g5 Ausholen: Sound und Animation fehlen. Braucht den Ash-Editor.
- [ ] **c13 · Woche 6 formal abschließen** (Claude) – Nach deinen Nachtests (h1, h2): Tabellen exportieren, committen, Tag week-06 setzen. Der Tag fehlt noch, ebenso week-08 für Paket 7.
- [ ] **c14 · Wald, Pflanzen und Erz im Tal setzen, dann HLOD** (Claude) – Nach v2–v5: Tools/archiv-altes-ash/place_valley_nature.py setzen [eichen] (Probelauf: 19.981 Bäume, 6.874 Sammelpflanzen, Stein 251, Kupfer 8, Eisen 21, Lehm 5; der Setz-Pfad ist noch nie gelaufen). Danach HLOD-Fernmodelle.
- [ ] **c15 · Umsetzungsplan je Sprosse der Asset-Leiter** (Claude) – Nach as1 und as2: Pakete als Ganzes über das Lager nach Ash, Einträge in DT_Items und DT_BuildingObjects, Physik-Materialien für Geräusche, Inventarbilder. Garden Potting Bench als Werkbank-Tisch prüfen.
- [ ] **c16 · Asset-Leiter Stufe 1 bauen: Block A, dann B und C** (Claude) – Plan in docs/analysis/2026-10-06-asset-leiter-stufe1.md §16 (Übergabe Assets-Chat 07.10.). Block A = Tabellen: Werkzeuge, Messer, Rohstoffe, Hand-Fackel über Tools/ash_tables/ash_meshes.csv + Tools/apply_meshes.py (neu), danach Handtest. Block B = Bauobjekte mit Kindklassen (Lagerfeuer, Werkbank, Truhe, Tür, Flagge, Wandfackel), Materialien für Bett/Fenster/Standfackel. Block C = Blender (Speer, Pfeil, Köcher). Bogen und Pfeil nur mit Paket 7c. Maße: Ash/Saved/probe_rungs.json, probe_classes.json. Braucht den Ash-Editor.

## 2 · Handtest auf L_AshTests
_2 Spieler, Play As Listen Server – erst nach s1; vor dem Play kurz klären, dass kein anderer Chat den Editor nutzt_

- [ ] **a1 · Lauf A · Crafting Gruppe 1: Rezepte und Berufe** (du) – Seite „Ash Testlauf Crafting“ (https://claude.ai/artifact/WTedJzwmShXJpgD1Ca9Qui): cf1–cf6, cf27 Berufe nach Laden, cf28 Reparaturkosten, cf29 nur Werkbank-Fach.
- [ ] **a2 · Lauf A · Crafting Gruppe 2: Berufs-Übersicht mit Taste B** (du) – cf22–cf26.
- [ ] **a3 · Lauf A · Crafting Gruppe 3: Stoff, Stroh, Knochen** (du) – cf7–cf11.
- [ ] **a4 · Lauf A · Crafting Gruppe 4: Wasserbehälter am Testbecken, Brunnen, Lagerfeuer** (du) – cf12–cf21 (cf21 Leck nach 40 Minuten ist freiwillig). Gruppe 4 ersetzt die alten Wasser-Punkte wa10 und wa12. Am besten zusammen mit Lauf B.
- [ ] **a6 · Handtest Modelle Block A (Asset-Leiter)** (du) – Seit 07.10. 00:11 zeigen Steinbeil, Steinhacke, Steinschaufel, Holzhammer, Messer, Eisenbeil, Eisenhacke, Eisenschaufel und die Fackel die neuen Modelle (Artisan Tools, Fantasy Bundle); Erz, Barren und Stein liegen als Artisan-Brocken am Boden. Prüfen: Griff und Drehung in der Hand (Beil und Hacke sind um 90° gedreht, Schaufel hat einen anderen Griffpunkt), Flamme und Licht an der Fackel, Baum fällen, Stein hauen, graben geht weiter. Korrekturen trägt Claude in Tools/ash_tables/ash_meshes.csv ein (Drehung/Versatz je Werkzeug).
- [ ] **a7 · Handtest Bauobjekte Block B (Asset-Leiter)** (du) – Seit 07.10. 00:30 bauen Lagerfeuer (Medieval Campfire), Werkbank (Potting Bench, 1,4-fach), Truhe (MGE Holztruhe, Deckel öffnet nicht mehr), Flagge (Fantasy Flag02, heißt jetzt „Flagge“), Tür (Medieval Houses) und Wandfackel (Fantasy Torch02) die neuen Modelle; Bett, Fenster und Stehfackel behalten die ESRPG-Form mit dunklem Brushify-Holz. Prüfen: Setzen und Andocken (Kollision, Stützpunkte), Feuer und Licht sitzen auf der Glut bzw. am Fackelkopf, Tür öffnet um die richtige Achse, Werkbank-Fenster und Reparieren gehen weiter, Truhe öffnet. Korrekturen trägt Claude in Tools/archiv-altes-ash/building_meshes_plan.py ein.
- [ ] **a5 · Push freigeben** (du) – Deine Entscheidung vom 06.10.: erst pushen, wenn der Crafting-Handtest durch ist. Dann sag „push“. Claude fetcht vorher, nimmt nur eigene Dateien mit (16 lokale Commits, ohne fremde nicht committete Dateien).
- [ ] **w1 · Lauf B · Wasser, erneut testen (wurde korrigiert)** (du) – Seite „Ash Testlauf Wasser“ (https://claude.ai/artifact/YWSEVfYwbFb5MZXXjFEAco): wa11 Meldung ohne Behälter, wa14 beim Schwimmen kein Trinken/Füllen, wa25 Schwimm-Ausdauer ca. 80 s, wa26 Ertrinken und wieder einsteigen, wa34 Schwimmlage 12 cm (nur bei geschlossenem Lager). Seitentexte teils veraltet, siehe c3.
- [ ] **w2 · Lauf B · Wasser, nie getestet** (du) – wa13 Inventar voll, Flaschen fallen vor die Füße (hilft bei e1); wa15 Fleisch/Beeren über Schnellleiste; wa19 Winterbad 3 °C; wa20 nasse Kleidung wärmt halb; wa27 im Wasser speichern und laden (mit cf18); wa28 Mitspieler schwimmt, taucht, trinkt (mit cf20).
- [ ] **w3 · wa2 · Ecke am Testbecken** (du) – An einer Ecke kommt man nicht aus dem Wasser, über die Rampe schon. Du hast das Becken umgebaut: entweder die Ecke flacher machen oder Claude dort eine Stufe oder Rampe setzen lassen. Nur Testkarte, nicht dringend.
- [ ] **k1 · Kampf · Nachtests nach den Korrekturen vom 04.10.** (du) – Seite „Ash Testlauf Offen“ (https://claude.ai/artifact/7BFFmG3sMHoD9njgYtWoih): k1 und k7 Rolle länger, k5 Rolle aus dem Schlag, l2 Rolle um das Ziel, l4 Lebensbalken nicht mehr schwarz, i1 Ich-Sicht im Kampf (Schulter-Sicht automatisch), g1 und g3 Banditen-Füße und Schritte, g5 und g6 Ausholen und Pausen, g7 Flucht erreichbar, g9 Härte, ws2 Bildschirmtropfen je Stufe.
- [ ] **k2 · Kampf · allein am Übungsplatz** (du) – b1–b4 Block und Parieren, t1, t2, t4 Treffer-Reaktion.
- [ ] **k3 · Kampf · nie getestet** (du) – k2 Rolle nach hinten, k8 keine Rolle im Wasser oder überladen, g8 Bogenschütze, iu1 Gegenstand benutzen.
- [ ] **k4 · Kampf · optional mit zwei Fenstern** (du) – b5 und t3.
- [ ] **k6 · Kampf · Nachtests Gruppe 5 (Korrekturen der Nacht 07.10.)** (du) – Seite „Ash Testlauf Offen“ (https://claude.ai/artifact/7BFFmG3sMHoD9njgYtWoih), Gruppe 5: ok7 Seitrolle ohne Teleport beim Loslassen, ol2 Abstand mit Lock-on, ong7 Flucht vorwärts, onr1 Regen bis 55 m (dazu stat fps), ows3 Starkregen doppelt so dicht, ows7 Spritzer-Vergleich A/B (Bilder in docs/tests/bilder), og5 Ausholen zurückgestellt.
- [ ] **k5 · ws7 · Regen-Spritzer sehen aus wie Ringe** (gemeinsam) – Gemeinsam ansehen. Der Dach-Teil (Regen unter dem Dach) ist korrigiert und wird mit nr1 geprüft.
- [ ] **h1 · Woche 6 · Nachtests Himmel, Wetter, Schlaf** (du) – Seite „Ash Testlauf Woche 6“ (https://claude.ai/artifact/Mdb9JPySvGgoQkXc6Apzdf): u2 Nacht und Mond (jetzt Dynamic Volumetric Sky), w2 mehr Wolken bei Regen, n4 Nachtnebel schwächer, s5 Schlaf-Übergang („Die Nacht vergeht …“, ca. 5 s), x7 Nacht im Regen (nie getestet). Play neu starten.
- [ ] **h2 · Woche 6 · v4 Speichern behält Uhr und Tag** (du) – Deine Frage dort war „was muss ich genau tun?“: 1 Spieler über Demo_Menu (EasySurvivalRPG › Maps), Play Standalone, Neues Spiel, im Tal ke * SetTimeOfDay 15, Esc → Speichern, Play beenden, neu starten, Laden: Uhr und Tag stimmen noch.

## 3 · Handtest im Tal L_AshValley
_1 Spieler (mit 2 Spielern ist der Grafikspeicher voll, ca. 8 Bilder/s)_

- [ ] **t1 · ta1–ta5 Fluss und Seen** (du) – Seite „Ash Testlauf Tal“ (https://claude.ai/artifact/SvjWajhPpjGEUqQWYuJv2P). Notizen: docs/archiv/vor-umps/tests/tal-handtest.md.
- [ ] **t2 · ta6–ta9 Schwimmen und Trinken** (du) – ta8 wird von Claude noch auf „alle Behälter“ umgeschrieben (c4).
- [ ] **t3 · ta10–ta15 Banditenlager** (du) – Aktivierung ab 150 m Lagermitte; vom unteren Dorf erscheinen Banditen erst ca. 40 m vor dir (siehe v6).
- [ ] **t4 · ta16–ta20 Karte, Sonne, Nebel** (du)
- [ ] **t5 · ta21–ta23 Ruine und Bildrate** (du)
- [ ] **t6 · ta24–ta27 Nachtrag** (du) – Tod im Lager, Verfolger verschwinden, Speichern im Lager, Fluss nach See 1.
- [ ] **t7 · Einmal ein Fundament im Tal bauen** (du) – Bau-Fix vom 06.10. (Landschaft hat Tag IsLandscape und Überlappung) ist im Testspiel geprüft, echtes Bauen nicht.
- [ ] **t8 · wa29–wa31 Wasser im Tal** (du) – wa29 Bauteile am Ufer und im Flachen (zusammen mit t7); wa30 Banditen an den Fluss locken: folgt er, sieht er dich watend, schwimmend, tauchend? (hilft bei e1); wa31 Gegenstand ins flache Wasser legen und von oben aufheben, erscheint „Trinken“ → Problem.

## 4 · Entscheidungen, die am Handtest oder am Git-Stand hängen
_einzeln, jede ist ein Satz_

- [ ] **e1 · Wasserfläche fängt den Blick ab** (du) – Zum Trinken blockt die Fläche den Interaktions-Strahl. Folge: Dinge im flachen Wasser vielleicht nicht aufhebbar, Banditen sehen dich im Wasser vielleicht nicht. Nach wa13, wa30, wa31: so lassen, oder Trinken auf einen eigenen Blick-Strahl umbauen?
- [ ] **e2 · Streuung des Bogenschützen** (du) – ESRPG-Standard ±5°, auf 12 m trifft etwa jeder zweite Pfeil. So lassen, genauer oder ungenauer? Hängt an ng8b.
- [ ] **e3 · Verteilen „C bleibt hinter A“** (du) – Verhaltensänderung nur, falls ng4b oder g4 im Handtest schlecht ausfallen. Die automatische Prüfung besteht gerade 4 von 4 Läufen.
- [ ] **e4 · Testkarte L_AshTests: behalten oder verwerfen** (du) – Geändert und gespeichert 06.10. 16:42, unklar von wem. Das Testbecken darin ist unverändert (ausgemessen). Erst nach c1 entscheiden, bis dahin nicht speichern und nicht zurücksetzen.
- [ ] **e5 · Rezept-Liste: deutsche Anzeigenamen?** (du) – „Steinbeil“ statt „Character_StoneHatchet“ in der Stationen-Rezept-Liste. Ja oder nein.
- [ ] **e6 · 56 ESRPG- und 18 Ash-Blueprints, nur neu gespeichert** (du) – 18 ESRPG-Blueprints aus der Absturz-Wiederherstellung 05.10., 38 ESRPG- und 18 Ash-Blueprints vom „Save All“ 06.10. 22:38 (59 Pakete). Inhaltliche Änderung unbekannt. Committen oder verwerfen? Verwerfen nur bei geschlossenem Editor.
- [ ] **e7 · MetaHuman MH_Ash_M (130 MB)** (du) – Geändert 03.10. 15:15, letzter Commit 29.09., vermutlich Haar-/Retarget-Arbeit. Committen oder verwerfen?
- [ ] **e8 · Konzept-Dateien ins Repo oder weg** (du) – Lore-Ergänzung in docs/konzept/2026-09-28-ash-konzept-v1.md (geändert), ungetrackt ASH_Konzept_V1.docx, build_concept_docx.py, docs/roadmap/Ash-Roadmap_2026-10-02.docx (veraltet).
- [ ] **e9 · Tal-Karte: deine Hand-Änderungen committen?** (du) – L_AshValley.umap und 448 Einträge unter __ExternalActors__/__ExternalObjects__ (348 geändert, 75 gelöscht, 25 neu) sind deine Kartenänderungen plus Teile der Absturz-Wiederherstellung. Mapbau hat nur seine eigenen Dateien committet.

## 5 · Entscheidungen Tal
_vor dem Setzen von Wald und Ressourcen (c14)_

- [ ] **v1 · Server-Streaming dauerhaft an?** (du) – Der Haken ist an, aber der Listen-Server-Host lädt ohne Server-Streaming alles. Mit: Start lädt 2.819 statt 4.111 Objekte. Haken: ESRPG speichert nur geladene Actors (entfernte Kisten und Ressourcen verlieren ihren Stand). Umsetzen: World Settings › Server Streaming Mode + Out Mode = Enabled. Prüfung Tools/check_valley_streaming.py.
- [ ] **v2 · Wald: Laub/Nadel-Verhältnis** (du) – So lassen oder mehr Laubwald? Die Brushify-Nadelbäume sind das Erkennungszeichen der Demo.
- [ ] **v3 · Eiche jetzt oder vorerst nur Buche?** (du) – Die MAE-Eichen sehen aus der Nähe schlecht aus (Brainstorm 04.10.: Optionen Hornbeam u. a.). Erst nach einem Eichen-Brainstorm einsetzen, oder vorerst nur Buche als Laubbaum?
- [ ] **v4 · Startwiese für Felder und Hof freihalten?** (du) – Konzept „Felder + Hof“ am Start.
- [ ] **v5 · Ressourcen-Mengen** (du) – Kupfer: 8 Stellen genug? Eisen nur weit weg?
- [ ] **v6 · Banditenlager: ActivateRadius** (du) – 150 m ab Lagermitte. Größer = Lager auch am Start (273 m) wach = weniger Bilder pro Sekunde. Lassen oder ändern?
- [ ] **v7 · Wo liegt die Ruine mit dem Siegel?** (du) – Plan Teil 2: Festungsruine der Brushify-Demo in der Talmitte. Mapbau: Berggipfel im Nordwesten, Ort Nr. 10 (docs/archiv/vor-umps/analysis/2026-10-05-brushify-tal-vorschlaege.md). Einen wählen.

## 6 · Assets Stufe 1
_Kandidaten, Käufe, Lager_

- [ ] **as0 · Gekauft 06.10. – bitte bestätigen** (du) – Laut Bild docs/reference/galerie-basics/gekauft_0610.jpg (ungetrackt): Artisan Tools Pack, Garden Potting Bench (4K PBR), Historic Medieval Weapon Bow Wood 01, Quiver Leather Full 01, Quiver Leather 01, Quiver Leather 02, AdaptivePathfindingSystem v2.06. Stimmt das? Dann trägt Claude es in Asset-Leiter §14 und die Lizenzliste ein. Bogen und Köcher (Kauf-Bogen D) sind damit erledigt.
- [ ] **as1 · Kandidaten wählen: 13 Bögen** (du) – Je eine Nummer: Messer, Fackel, Speer, Lagerfeuer, Werkbank-Tisch, Truhe, Bett, Tür, Fenster, Flagge, Bogen, Tonkrug, Axt/Spaten. Bilder docs/reference/galerie-basics/kandidaten_01…13.jpg oder Karte Dev/Maps/L_AshKandidaten (rot = ESRPG heute, blau = Kandidaten). Empfehlungen in docs/analysis/2026-10-06-asset-leiter-stufe1.md §13.
- [ ] **as2 · Kauf Steinwerkzeuge, Trinkschlauch, Keule** (du) – Noch offen: A-15 „Stone Age Weapons“ (21 €) oder A-11 „Survival Stone Tools“ (9,50 €); B-15 „Sharpened flint“ (1 €, in A-15 enthalten); C-15 „Leather Water Pot“ (ca. 2 €); C-7 „Wooden Club“ (kostenlos). Der gekaufte Artisan Tools Pack ist Metallwerkzeug, Steinzeit fehlt weiter. Keinen Holzhammer kaufen (MGE-Hammer liegt in Ash).
- [ ] **as3 · Woher stammt der Lager-Ordner MCO_Mocap_Basics?** (du) – In deiner Fab-Bibliothek gibt es keinen passenden Titel. Bis das geklärt ist, kommt er nicht nach Ash.
- [ ] **as4 · Weitere Bilder-Runden durch die Galerien?** (du) – Figuren und Kleidung, Tiere, Ruinen und Dungeons, Effekte, Töne, Icons. Ob und wann? Bisher nur die Grundsachen angesehen.
- [ ] **as5 · Sicherungen löschen (ca. 49 GB)?** (du) – Lager Saved/Alt_Originale_2026-10-04 (12 GB), Saved/Alt_Vendor_kaputt_2026-10-04 (19 GB), Ash Saved/VendorBackup/2026-10-04/kaputt (18 GB), alte Weiterleitungs-Ordner. Erst, wenn die reparierten Pakete richtig aussehen. Du löschst selbst oder sagst ausdrücklich Ja.

## 7 · Planung und Spielkonzept
_Pläne abnehmen, Reihenfolge, nächste Stufen_

- [ ] **p1 · Plan v2 Teil 2 abnehmen** (du) – Pakete 9–15: Fertigkeiten, Siegel und Mana, Ruine und General, Questkette, Interface (eigener Plan 07.10.), Politur, Freundes-Test. Datei docs/superpowers/plans/2026-10-06-ash-slice-v2-teil2.md, Status Entwurf. Erst danach wird gebaut.
- [ ] **p2 · Vier Punkte für Teil 2 (vor Paket 10/11)** (du) – Namen für Dorf, Auftraggeber und NPCs; Taste für die Mana-Sicht; die drei Bilder der Vision; ob „[SCANS] Ruined Crypt“ für den Siegelraum ins Projekt kommt. Die nicht committete Lore in konzept-v1.md liefert Stoff für die Vision-Bilder.
- [ ] **p3 · Bau-Pläne für 7c, 7d, 7e und 8 schreiben lassen?** (du) – 7c Waffen, 7d Wolf, 7e Tod/Grab/Wiederbeleben, 8 Bauen mit Flagge, Speicher-Sperre, Koop-Laden, Temperatur/Müdigkeit je Spieler, LoadData-Fehler. Müssen vor Paket 9 fertig sein; Pläne gibt es nur für 7a und 7b.
- [ ] **p4 · Reihenfolge der nächsten Bauabschnitte** (du) – Vorschlag: 7c → 7d → 7e → 8 (Tag slice-loop), dazwischen Wetter-Rest (Schritte 2–4), danach GASP-Spike (≤ 2 Tage) und Animations-Kapitel. Passt das, oder anders?
- [ ] **p5 · Nächste Crafting-Stufen: wann planen?** (du) – Kupfer/Bronze, dann Eisen, dann Stahl, Endstufe (Name offen, Lore). Dazu Steinmetzbank, Gerbgestell, fehlende Eisenrüstung, Glas aus Sand.
- [ ] **p6 · Eigene Wasser-Blueprints je Wasserart?** (du) – Dein Wunsch vom 05.10.: Teich, See, Fluss, Meer, Sumpf je als Kind von BP_AshWaterVolume mit fertigen Werten (Farbe, Sichtweite, Trinkbarkeit). Heute ein Blueprint plus Skript (Tools/archiv-altes-ash/water_presets.py). Ja oder nein, und wann?
- [ ] **p7 · Charakter-Erstellung im Spiel** (du) – Dein Wunsch vom 29.09. („soll ja einen Charakter-Creator ingame geben“). Im Slice sind es zwei feste MetaHuman-Vorgaben. Eigenes Brainstorm und Spec später: wann?
- [ ] **p8 · Interface läuft im Interface-Chat** (Info) – Dort ausgenommen und noch offen (§10): HUD-Dichte als Einstellung, Welt-Mana nur in der Mana-Sicht, Schnellleiste immer oder beim Wechsel, Stil A/B/C oder Mischung, Tagebuch im Slice, Mitspieler-Kacheln, Zielpunkt in der Ich-Sicht, Zeitpunkt vor dem Berufe-Fenster, Schriften. Nächste Runde: Fenster im Witcher-3-Stil. Entschieden: HUD = „Hexer-Grundriss“, Kompass statt Minikarte, Karte auf M.

## 8 · Fragen und Plugins
_klein, irgendwann_

- [ ] **f1 · Quaternius-Animationen auf deinen MetaHuman übertragen?** (du) – Liegen im Lager (CC0): Schwert-Kombos, Ausweichen und Rolle, Hinlegen, Fackel, Farmen, Angeln. Gehört ins Animations-Kapitel, braucht nur das Lager.
- [ ] **f2 · AdaptivePathfindingSystem testen?** (du) – Jetzt gekauft (as0). Offiziell nur bis UE 5.7. Test nur im Lager, frühestens nach deinem Handtest der Banditen.
- [ ] **f3 · Cosmos „Project Optimization Tool“ einlösen?** (du) – Findet Doppeltes und Ungenutztes, Ein-Klick-Korrekturen. Im Lager an einer Kopie, nie auf Vendor-Ordner in Ash. Nichts eilig.
- [ ] **f4 · „agent skills“: was meinst du?** (du) – Anthropics Sammlung (anthropics/skills), eine Community-Sammlung oder ein Name aus einem Video? Der Plugin-Chat wartet darauf.
- [ ] **f5 · Ponytail auf „lite“?** (du) – Läuft auf „full“, empfohlen „lite“. Im Chat /ponytail lite eintippen.
- [ ] **f6 · SkyCraft und EldenCraft zum Lesen klonen?** (du) – MIT-Lizenz, nach G:/Referenz außerhalb von G:\Game. Optional.
- [ ] **f7 · Einmal /graphify . über das Repo?** (du) – Baut einen Wissensgraphen aus Skripten und Doku; Ausgabe kommt nicht ins Repo (graphify-out/ ist ignoriert). Optional.
- [ ] **f8 · OmniRoute** (Info) – Nur, falls du andere KI-Anbieter willst: im Terminal omniroute starten, Schlüssel selbst unter localhost:20128 eintragen. Schlüssel nie an Claude geben.

## 9 · Bekannt und geparkt
_keine Aktion nötig, nur damit nichts verloren geht_

- [ ] **g1 · Paket 6 Lücken** (Info) – Figur legt sich hin, wo sie steht (nicht aufs Bett); Temperatur und Müdigkeit je Spieler nicht gespeichert (Paket 8); Bett wird nur durch Abbau frei; Platzhalter-Symbole.
- [ ] **g2 · Wetter Lücken** (Info) – Gewitter/Blitz aus UMSP später; weit entfernte Fichten bleiben im Winter grün; Kisten, Fässer, Schubkarre bekommen keinen Schnee (kräftige Normal-Maps); später Beitretende sehen erst trockenen Boden; Testkarte nachts heller als das Tal; Hersteller-Materialien per Skript geändert und nicht in git (nach Neuinstallation Tools/archiv-altes-ash/setup_weather_ground.py). Wetter-Schritte 2–4 (u. a. Regen macht nass) kommen nach Paket 7.
- [ ] **g3 · Tal Kleinigkeiten** (Info) – 4 Damm-Hinweise am Fluss bei 490–680 m (0,4–1,0 m), See 1 0,4 m; ESRPG LoadData-Fehler beim Laden mitten im Spiel (Paket 8); Editor-Absturz 05.10. 22:44 (17 s Hänger Audiogerät SteelSeries Sonar); Brushify-Ebenen-Infos mit Physik-Materialien im git-ignorierten Vendor-Ordner → nach Brushify-Neu-Import Tools/archiv-altes-ash/fix_valley_physmats.py; Teich nur 0,5 m tief.
- [ ] **g4 · Wasser bewusst zurückgestellt** (Info) – Angeln (erst Spike im Testbecken, dann 2 Plätze Fluss + 2 Teich); Nässe speichern (Paket 8); Regen macht nass (Wetter 4); Sinken bei leerer Ausdauer; Trink-Animation (Animations-Kapitel); eigenes Nässe-Symbol; Regenfass; Angel-Modell; unter Wasser Geräusche dämpfen und Lichtmuster; L_AshValley_Alt hat alte Schwimmlage.
- [ ] **g5 · Crafting kleine Punkte (Durchsicht)** (Info) – 20 zurückgestellte Punkte in docs/archiv/vor-umps/analysis/2026-10-06-crafting-stufe1-abschluss.md, u. a.: apply_slice.py ist nicht mehr wiederholbar; englische ESRPG-Meldungen („New blueprint“, „Wood“); Leck-Uhr beginnt je Sitzung neu; Gießkanne verbraucht 6 Glasflaschen; Erfahrung von Stationsaufträgen geht verloren, solange der Starter tot ist; Prüfungen nach Echtzeit; docs/reference/esrpg-lehren.md ohne Zeilen für Task 3/7/8. Platzhalter: Strohdach (ESRPG-Holzdach), Stroh-Bild (Palmblatt), Symbole Trinkschlauch/Tonkrug, ungebrannter Krug = Lehmbrocken; SM_Pouch_01 nur Personal-Lizenz (Release-Liste).
- [ ] **g6 · Kampf zurückgestellt** (Info) – Ansturm-Treffer ohne Sichtprüfung (durch dünne Wände); StopAnimMontage beim Fliehen nur auf dem Server (Mitspieler sieht den Schwung zu Ende); Übungs-Angreifer flieht nach ca. 3750 Schaden; Prüfschwächen (taumeln, p_during, check_combat_view). Ich-Sicht: Körper-Ausrichtung für Mitspieler auf dem Server, Blickgrenzen ±80°, Schlag-Animationen in der Ich-Sicht prüfen, Blickfeld festlegen (FirstPersonFOV).
- [ ] **g7 · P1 (nach dem Slice)** (Info) – Schild und Beidhändigkeit auf einem Offhand-Slot (Mixamo „Sword And Shield Pack“, Remocapp, sonst Kauf); GASP-Spike (Motion Matching, ≤ 2 Tage nach Paket 7); Gewitter; Charakter-Erstellung (p7); Cosmos Sunken Ship, Dwarven Citadel, Frozen Norse erst beim P1-Thema; Cosmos „Modular Save“ erst in Paket 8 als Versuch.
- [ ] **g8 · Foliage-Ressourcen ungeprüft** (Info) – Speichern und Laden mit gefällten Foliage-Bäumen (ESRPG speichert den Stumpf-Actor); Handtest mit Axt und echter Annäherung; Test-Pflanzen östlich vom Brunnen löschen, wenn nicht mehr nötig.
- [ ] **g9 · Merkposten Assets** (Info) – 8 Megascans-Pakete sind auf Fab nicht mehr sichtbar, stehen aber in deiner Bibliothek (Forest Floors 1, Dry Grass, Meadow, Forest Undergrowth, Nordic Coast, Quarry, Iceland, Lava Field): vor dem Einplanen im Launcher prüfen, ob der Download noch geht.
- [ ] **g10 · Arbeitsordner und Doku** (Info) – .superpowers/sdd/* (Ledger aller Entscheidungen, git-ignoriert) bleiben liegen, löschen erst auf dein Wort. ESRPG-V5-Doku: die nur-V5-Abschnitte sind noch nicht verdichtet. Anleitung docs/anleitungen/editor-einstellungen.md wird laufend ergänzt.
- [ ] **g11 · Regeln für dieses Fenster** (Info) – Ash-Editor nur ein Fenster gleichzeitig und nur nach Absprache (vor jedem Play klären). Werkzeuge speichern nur eigene Pakete. Nur eigene Dateien per Pfad committen, nie git add -A, nie git checkout auf Ordner mit fremder Arbeit. Push nur nach deinem Ja, vorher git fetch. Interface-Chat-Dateien (brainstorm-interface.md, hud-vorbilder.md, interface-vorgabe-hud.md) nicht anfassen.

Punkte gesamt: 95.
