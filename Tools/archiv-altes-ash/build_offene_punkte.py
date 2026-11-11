"""Baut die Gesamt-Liste der offenen Punkte (Stand 06.10.2026 nachts) als Seite zum Abarbeiten
docs/tests/seiten/ash-offene-punkte.html (Artifact-Datenbank, Sammlung "punkte") und als Markdown
docs/archiv/stand-alt/2026-10-06-offene-punkte-gesamt.md aus EINER Liste (BLOCKS unten).
Aussehen und Markier-Speicher wie die Wasser-Seite (docs/tests/seiten/ash-testlauf-wasser.html).
Aufruf: python Tools/build_offene_punkte.py   (danach die Seite als Artifact veroeffentlichen)"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs/tests/seiten/ash-testlauf-wasser.html")
OUT = os.path.join(ROOT, "docs/tests/seiten/ash-offene-punkte.html")
MD = os.path.join(ROOT, "docs/archiv/stand-alt/2026-10-06-offene-punkte-gesamt.md")

P_CRAFT = "https://claude.ai/artifact/WTedJzwmShXJpgD1Ca9Qui"
P_WASSER = "https://claude.ai/artifact/YWSEVfYwbFb5MZXXjFEAco"
P_KAMPF = "https://claude.ai/artifact/7BFFmG3sMHoD9njgYtWoih"
P_WOCHE6 = "https://claude.ai/artifact/Mdb9JPySvGgoQkXc6Apzdf"
P_TAL = "https://claude.ai/artifact/SvjWajhPpjGEUqQWYuJv2P"

# (Block-ID, Titel, Untertitel, [(ID, Wer, Kurzname, Text)])
# Wer: du | Claude | gemeinsam | Info
BLOCKS = [
    ("s", "0 · Sofort", "fünf Minuten, vor allem anderen", [
        ("s1", "du", "AshLager speichern und schließen",
         "Im AshLager-Fenster „File → Save All“ (5 Teile deines Fab-Imports „Survival Kit – Bow“ + eine leere Karte), dann das Lager schließen. Den Ash-Editor dabei offen lassen. Solange das Lager läuft, läuft Play nur mit 3 bis 20 Bildern pro Sekunde, und die Wasser-Prüfung misst falsch."),
        ("s2", "du", "Gruppe 4 der Kampf-Seite nachtragen",
         f"Seite „Ash Testlauf Offen“ ({P_KAMPF}) neu laden und nr1, ng8b, ng5b, ng6b, ng7b, ng4b, ni1b umklicken, oder die sieben Ergebnisse im Chat nennen. In der Datenbank fehlen sie, der neueste Eintrag dort ist vom 04.10."),
        ("s3", "du", "GitHub-Repo fischkopf1290/ue5 privat stellen oder löschen",
         "Es ist leer, aber öffentlich. Claude löscht keine Repos."),
    ]),
    ("c", "1 · Claude erledigt", "nach s1, du musst nichts tun – nur damit du weißt, was läuft", [
        ("c1", "Claude", "Wasser-Prüfung Becken und Unterwasser neu laufen lassen",
         "Tools/check_water_all.sh, mindestens becken und unterwasser. Rot seit 06.10. 16:15 (erster Lauf nach Crafting Task 10). Vermutung: Spiel zu langsam wegen Lager. Bleiben sie rot: Task-10-Änderungen durchsehen."),
        ("c2", "Claude", "AC_AshTemperature klären",
         "Geändert, nicht committet (gespeichert 06.10. 15:58 durch setup_water.py, P6 beansprucht die Änderung nicht). Zusammen mit c1 per Pfad committen oder verwerfen. Verwerfen nur bei geschlossenem Editor."),
        ("c3", "Claude", "Wasser-Testseite und Wasser-Checkliste aktualisieren",
         "wa10–wa13 und wa28 auf Behälter umschreiben, wa25 auf 80 s, wa34 auf 12 cm, Teich-Erwähnungen raus, wa7/wa8/wa10/wa12/wa32 als ersetzt kennzeichnen. Gleiche Adresse, Sammlung checks behalten. Kopf von docs/tests/week-07-wasser-checkliste.md nachziehen."),
        ("c4", "Claude", "Tal-Seite ta8 an Task 10 anpassen",
         "ta8 sagt noch „E halten füllt den Krug“. Seit Task 10 füllt E halten alle Behälter."),
        ("c5", "Claude", "Anleitung: doppelte Nummer 16 umnummerieren",
         "docs/anleitungen/editor-einstellungen.md: Tal-Abschnitt „16. ESRPG-Voraussetzungen im Tal“ steht zwischen §26 und §27, §16 gibt es schon. Auf §28 umnummerieren; der Abschlussbericht zitiert §26/§27."),
        ("c6", "Claude", "Mesh-Katalog nachziehen",
         "docs/reference/mesh-quellen.md: Pilze gefunden (DzenGame), Bogen und Köcher gekauft, Steinwerkzeug-Kauf offen."),
        ("c7", "Claude", "Vier verschwundene Lager-Pakete als „entfernt“ eintragen",
         "Animal_pack_ultra, DG_medieval_VK, ScavengersLootPack_CompletePack, Survival_Items_Pack in docs/reference/lager-lizenzen.md und docs/archiv/stand-alt/2026-10-01-offene-punkte.md §E."),
        ("c8", "Claude", "Plan Teil 2 auf Stand bringen",
         "Berufs-Fenster gibt es (WBP_AshProfessions, Taste B), „Crafting Tasks 1–9“ ist veraltet. Zusammen mit der Abnahme (p1)."),
        ("c9", "Claude", "ESRPG-Rennen im Blackboard beheben",
         "Ziel, das in den ersten 0,1 s nach Controller-Start gesetzt wird, fehlt im Blackboard (Bandit läuft mit, greift nie an). Abhilfe in Tools/add_bandit.mjs: nach RunAI das Ziel erneut schreiben. Braucht den Ash-Editor."),
        ("c10", "Claude", "Weitere Prüfskripte auf die Spielzeit-Uhr umstellen",
         "Tools/check_*.py wie check_bandits.py und check_combat.py (GetTimeSeconds des Servers statt Slate-dt). Bei 3–15 Bildern/s messen sie sonst falsch."),
        ("c11", "Claude", "Schwarze Bild-Aufnahmen im Lager-Editor klären (niedrige Priorität)",
         "Betrifft auch frisch gebaute Karten in Ash. Vermutung: Editor-Fenster im Hintergrund zeichnet nicht neu. Lager im Vordergrund, nicht während du in Ash testest."),
        ("c12", "Claude", "Fackel wärmt? Stand prüfen",
         "Dein Wunsch aus Woche 6 (t5): „Fackel soll auch wärmen, jede Art von Feuer.“ Ob das gebaut ist, ist nirgends vermerkt."),
        ("c17", "Claude", "Kampf-Nacharbeit aus dem Handtest 06.10. nachts",
         "Sieben Probleme von der Seite „Ash Testlauf Offen“ (week-08-checkliste.md unten): k2 Rolle nach hinten, Gesicht buggt kurz (du hast ein Video, bitte schicken); k7 Seitrolle, A/D loslassen = kleiner Teleport zurück; l2 Seitrolle mit Lock-on hält den Abstand nicht; ng7b Flucht nur rückwärts, Gesicht zum Spieler (auch Anführer g7); nr1 Regen unter dem Dach besser, aber in der Ferne keine Tropfen mehr; ws3 Starkregen sieht nicht stark aus; ws7 Ringe statt Kronen (gemeinsam ansehen, k5). Dazu g5 Ausholen: Sound und Animation fehlen. Braucht den Ash-Editor."),
        ("c13", "Claude", "Woche 6 formal abschließen",
         "Nach deinen Nachtests (h1, h2): Tabellen exportieren, committen, Tag week-06 setzen. Der Tag fehlt noch, ebenso week-08 für Paket 7."),
        ("c14", "Claude", "Wald, Pflanzen und Erz im Tal setzen, dann HLOD",
         "Nach v2–v5: Tools/place_valley_nature.py setzen [eichen] (Probelauf: 19.981 Bäume, 6.874 Sammelpflanzen, Stein 251, Kupfer 8, Eisen 21, Lehm 5; der Setz-Pfad ist noch nie gelaufen). Danach HLOD-Fernmodelle."),
        ("c15", "Claude", "Umsetzungsplan je Sprosse der Asset-Leiter",
         "Nach as1 und as2: Pakete als Ganzes über das Lager nach Ash, Einträge in DT_Items und DT_BuildingObjects, Physik-Materialien für Geräusche, Inventarbilder. Garden Potting Bench als Werkbank-Tisch prüfen."),
        ("c16", "Claude", "Asset-Leiter Stufe 1 bauen: Block A, dann B und C",
         "Plan in docs/analysis/2026-10-06-asset-leiter-stufe1.md §16 (Übergabe Assets-Chat 07.10.). Block A = Tabellen: Werkzeuge, Messer, Rohstoffe, Hand-Fackel über Tools/ash_tables/ash_meshes.csv + Tools/apply_meshes.py (neu), danach Handtest. Block B = Bauobjekte mit Kindklassen (Lagerfeuer, Werkbank, Truhe, Tür, Flagge, Wandfackel), Materialien für Bett/Fenster/Standfackel. Block C = Blender (Speer, Pfeil, Köcher). Bogen und Pfeil nur mit Paket 7c. Maße: Ash/Saved/probe_rungs.json, probe_classes.json. Braucht den Ash-Editor."),
    ]),
    ("a", "2 · Handtest auf L_AshTests", "2 Spieler, Play As Listen Server – erst nach s1; vor dem Play kurz klären, dass kein anderer Chat den Editor nutzt", [
        ("a1", "du", "Lauf A · Crafting Gruppe 1: Rezepte und Berufe",
         f"Seite „Ash Testlauf Crafting“ ({P_CRAFT}): cf1–cf6, cf27 Berufe nach Laden, cf28 Reparaturkosten, cf29 nur Werkbank-Fach."),
        ("a2", "du", "Lauf A · Crafting Gruppe 2: Berufs-Übersicht mit Taste B",
         "cf22–cf26."),
        ("a3", "du", "Lauf A · Crafting Gruppe 3: Stoff, Stroh, Knochen",
         "cf7–cf11."),
        ("a4", "du", "Lauf A · Crafting Gruppe 4: Wasserbehälter am Testbecken, Brunnen, Lagerfeuer",
         "cf12–cf21 (cf21 Leck nach 40 Minuten ist freiwillig). Gruppe 4 ersetzt die alten Wasser-Punkte wa10 und wa12. Am besten zusammen mit Lauf B."),
        ("a6", "du", "Handtest Modelle Block A (Asset-Leiter)",
         "Seit 07.10. 00:11 zeigen Steinbeil, Steinhacke, Steinschaufel, Holzhammer, Messer, Eisenbeil, Eisenhacke, Eisenschaufel und die Fackel die neuen Modelle (Artisan Tools, Fantasy Bundle); Erz, Barren und Stein liegen als Artisan-Brocken am Boden. Prüfen: Griff und Drehung in der Hand (Beil und Hacke sind um 90° gedreht, Schaufel hat einen anderen Griffpunkt), Flamme und Licht an der Fackel, Baum fällen, Stein hauen, graben geht weiter. Korrekturen trägt Claude in Tools/ash_tables/ash_meshes.csv ein (Drehung/Versatz je Werkzeug)."),
        ("a7", "du", "Handtest Bauobjekte Block B (Asset-Leiter)",
         "Seit 07.10. 00:30 bauen Lagerfeuer (Medieval Campfire), Werkbank (Potting Bench, 1,4-fach), Truhe (MGE Holztruhe, Deckel öffnet nicht mehr), Flagge (Fantasy Flag02, heißt jetzt „Flagge“), Tür (Medieval Houses) und Wandfackel (Fantasy Torch02) die neuen Modelle; Bett, Fenster und Stehfackel behalten die ESRPG-Form mit dunklem Brushify-Holz. Prüfen: Setzen und Andocken (Kollision, Stützpunkte), Feuer und Licht sitzen auf der Glut bzw. am Fackelkopf, Tür öffnet um die richtige Achse, Werkbank-Fenster und Reparieren gehen weiter, Truhe öffnet. Korrekturen trägt Claude in Tools/building_meshes_plan.py ein."),
        ("a5", "du", "Push freigeben",
         "Deine Entscheidung vom 06.10.: erst pushen, wenn der Crafting-Handtest durch ist. Dann sag „push“. Claude fetcht vorher, nimmt nur eigene Dateien mit (16 lokale Commits, ohne fremde nicht committete Dateien)."),
        ("w1", "du", "Lauf B · Wasser, erneut testen (wurde korrigiert)",
         f"Seite „Ash Testlauf Wasser“ ({P_WASSER}): wa11 Meldung ohne Behälter, wa14 beim Schwimmen kein Trinken/Füllen, wa25 Schwimm-Ausdauer ca. 80 s, wa26 Ertrinken und wieder einsteigen, wa34 Schwimmlage 12 cm (nur bei geschlossenem Lager). Seitentexte teils veraltet, siehe c3."),
        ("w2", "du", "Lauf B · Wasser, nie getestet",
         "wa13 Inventar voll, Flaschen fallen vor die Füße (hilft bei e1); wa15 Fleisch/Beeren über Schnellleiste; wa19 Winterbad 3 °C; wa20 nasse Kleidung wärmt halb; wa27 im Wasser speichern und laden (mit cf18); wa28 Mitspieler schwimmt, taucht, trinkt (mit cf20)."),
        ("w3", "du", "wa2 · Ecke am Testbecken",
         "An einer Ecke kommt man nicht aus dem Wasser, über die Rampe schon. Du hast das Becken umgebaut: entweder die Ecke flacher machen oder Claude dort eine Stufe oder Rampe setzen lassen. Nur Testkarte, nicht dringend."),
        ("k1", "du", "Kampf · Nachtests nach den Korrekturen vom 04.10.",
         f"Seite „Ash Testlauf Offen“ ({P_KAMPF}): k1 und k7 Rolle länger, k5 Rolle aus dem Schlag, l2 Rolle um das Ziel, l4 Lebensbalken nicht mehr schwarz, i1 Ich-Sicht im Kampf (Schulter-Sicht automatisch), g1 und g3 Banditen-Füße und Schritte, g5 und g6 Ausholen und Pausen, g7 Flucht erreichbar, g9 Härte, ws2 Bildschirmtropfen je Stufe."),
        ("k2", "du", "Kampf · allein am Übungsplatz",
         "b1–b4 Block und Parieren, t1, t2, t4 Treffer-Reaktion."),
        ("k3", "du", "Kampf · nie getestet",
         "k2 Rolle nach hinten, k8 keine Rolle im Wasser oder überladen, g8 Bogenschütze, iu1 Gegenstand benutzen."),
        ("k4", "du", "Kampf · optional mit zwei Fenstern",
         "b5 und t3."),
        ("k6", "du", "Kampf · Nachtests Gruppe 5 (Korrekturen der Nacht 07.10.)",
         f"Seite „Ash Testlauf Offen“ ({P_KAMPF}), Gruppe 5: ok7 Seitrolle ohne Teleport beim Loslassen, ol2 Abstand mit Lock-on, ong7 Flucht vorwärts, onr1 Regen bis 55 m (dazu stat fps), ows3 Starkregen doppelt so dicht, ows7 Spritzer-Vergleich A/B (Bilder in docs/tests/bilder), og5 Ausholen zurückgestellt."),
        ("k5", "gemeinsam", "ws7 · Regen-Spritzer sehen aus wie Ringe",
         "Gemeinsam ansehen. Der Dach-Teil (Regen unter dem Dach) ist korrigiert und wird mit nr1 geprüft."),
        ("h1", "du", "Woche 6 · Nachtests Himmel, Wetter, Schlaf",
         f"Seite „Ash Testlauf Woche 6“ ({P_WOCHE6}): u2 Nacht und Mond (jetzt Dynamic Volumetric Sky), w2 mehr Wolken bei Regen, n4 Nachtnebel schwächer, s5 Schlaf-Übergang („Die Nacht vergeht …“, ca. 5 s), x7 Nacht im Regen (nie getestet). Play neu starten."),
        ("h2", "du", "Woche 6 · v4 Speichern behält Uhr und Tag",
         "Deine Frage dort war „was muss ich genau tun?“: 1 Spieler über Demo_Menu (EasySurvivalRPG › Maps), Play Standalone, Neues Spiel, im Tal ke * SetTimeOfDay 15, Esc → Speichern, Play beenden, neu starten, Laden: Uhr und Tag stimmen noch."),
    ]),
    ("t", "3 · Handtest im Tal L_AshValley", "1 Spieler (mit 2 Spielern ist der Grafikspeicher voll, ca. 8 Bilder/s)", [
        ("t1", "du", "ta1–ta5 Fluss und Seen", f"Seite „Ash Testlauf Tal“ ({P_TAL}). Notizen: docs/tests/tal-handtest.md."),
        ("t2", "du", "ta6–ta9 Schwimmen und Trinken", "ta8 wird von Claude noch auf „alle Behälter“ umgeschrieben (c4)."),
        ("t3", "du", "ta10–ta15 Banditenlager", "Aktivierung ab 150 m Lagermitte; vom unteren Dorf erscheinen Banditen erst ca. 40 m vor dir (siehe v6)."),
        ("t4", "du", "ta16–ta20 Karte, Sonne, Nebel", ""),
        ("t5", "du", "ta21–ta23 Ruine und Bildrate", ""),
        ("t6", "du", "ta24–ta27 Nachtrag", "Tod im Lager, Verfolger verschwinden, Speichern im Lager, Fluss nach See 1."),
        ("t7", "du", "Einmal ein Fundament im Tal bauen",
         "Bau-Fix vom 06.10. (Landschaft hat Tag IsLandscape und Überlappung) ist im Testspiel geprüft, echtes Bauen nicht."),
        ("t8", "du", "wa29–wa31 Wasser im Tal",
         "wa29 Bauteile am Ufer und im Flachen (zusammen mit t7); wa30 Banditen an den Fluss locken: folgt er, sieht er dich watend, schwimmend, tauchend? (hilft bei e1); wa31 Gegenstand ins flache Wasser legen und von oben aufheben, erscheint „Trinken“ → Problem."),
    ]),
    ("e", "4 · Entscheidungen, die am Handtest oder am Git-Stand hängen", "einzeln, jede ist ein Satz", [
        ("e1", "du", "Wasserfläche fängt den Blick ab",
         "Zum Trinken blockt die Fläche den Interaktions-Strahl. Folge: Dinge im flachen Wasser vielleicht nicht aufhebbar, Banditen sehen dich im Wasser vielleicht nicht. Nach wa13, wa30, wa31: so lassen, oder Trinken auf einen eigenen Blick-Strahl umbauen?"),
        ("e2", "du", "Streuung des Bogenschützen",
         "ESRPG-Standard ±5°, auf 12 m trifft etwa jeder zweite Pfeil. So lassen, genauer oder ungenauer? Hängt an ng8b."),
        ("e3", "du", "Verteilen „C bleibt hinter A“",
         "Verhaltensänderung nur, falls ng4b oder g4 im Handtest schlecht ausfallen. Die automatische Prüfung besteht gerade 4 von 4 Läufen."),
        ("e4", "du", "Testkarte L_AshTests: behalten oder verwerfen",
         "Geändert und gespeichert 06.10. 16:42, unklar von wem. Das Testbecken darin ist unverändert (ausgemessen). Erst nach c1 entscheiden, bis dahin nicht speichern und nicht zurücksetzen."),
        ("e5", "du", "Rezept-Liste: deutsche Anzeigenamen?",
         "„Steinbeil“ statt „Character_StoneHatchet“ in der Stationen-Rezept-Liste. Ja oder nein."),
        ("e6", "du", "56 ESRPG- und 18 Ash-Blueprints, nur neu gespeichert",
         "18 ESRPG-Blueprints aus der Absturz-Wiederherstellung 05.10., 38 ESRPG- und 18 Ash-Blueprints vom „Save All“ 06.10. 22:38 (59 Pakete). Inhaltliche Änderung unbekannt. Committen oder verwerfen? Verwerfen nur bei geschlossenem Editor."),
        ("e7", "du", "MetaHuman MH_Ash_M (130 MB)",
         "Geändert 03.10. 15:15, letzter Commit 29.09., vermutlich Haar-/Retarget-Arbeit. Committen oder verwerfen?"),
        ("e8", "du", "Konzept-Dateien ins Repo oder weg",
         "Lore-Ergänzung in docs/konzept/2026-09-28-ash-konzept-v1.md (geändert), ungetrackt ASH_Konzept_V1.docx, build_concept_docx.py, docs/roadmap/Ash-Roadmap_2026-10-02.docx (veraltet)."),
        ("e9", "du", "Tal-Karte: deine Hand-Änderungen committen?",
         "L_AshValley.umap und 448 Einträge unter __ExternalActors__/__ExternalObjects__ (348 geändert, 75 gelöscht, 25 neu) sind deine Kartenänderungen plus Teile der Absturz-Wiederherstellung. Mapbau hat nur seine eigenen Dateien committet."),
    ]),
    ("v", "5 · Entscheidungen Tal", "vor dem Setzen von Wald und Ressourcen (c14)", [
        ("v1", "du", "Server-Streaming dauerhaft an?",
         "Der Haken ist an, aber der Listen-Server-Host lädt ohne Server-Streaming alles. Mit: Start lädt 2.819 statt 4.111 Objekte. Haken: ESRPG speichert nur geladene Actors (entfernte Kisten und Ressourcen verlieren ihren Stand). Umsetzen: World Settings › Server Streaming Mode + Out Mode = Enabled. Prüfung Tools/check_valley_streaming.py."),
        ("v2", "du", "Wald: Laub/Nadel-Verhältnis",
         "So lassen oder mehr Laubwald? Die Brushify-Nadelbäume sind das Erkennungszeichen der Demo."),
        ("v3", "du", "Eiche jetzt oder vorerst nur Buche?",
         "Die MAE-Eichen sehen aus der Nähe schlecht aus (Brainstorm 04.10.: Optionen Hornbeam u. a.). Erst nach einem Eichen-Brainstorm einsetzen, oder vorerst nur Buche als Laubbaum?"),
        ("v4", "du", "Startwiese für Felder und Hof freihalten?",
         "Konzept „Felder + Hof“ am Start."),
        ("v5", "du", "Ressourcen-Mengen",
         "Kupfer: 8 Stellen genug? Eisen nur weit weg?"),
        ("v6", "du", "Banditenlager: ActivateRadius",
         "150 m ab Lagermitte. Größer = Lager auch am Start (273 m) wach = weniger Bilder pro Sekunde. Lassen oder ändern?"),
        ("v7", "du", "Wo liegt die Ruine mit dem Siegel?",
         "Plan Teil 2: Festungsruine der Brushify-Demo in der Talmitte. Mapbau: Berggipfel im Nordwesten, Ort Nr. 10 (docs/analysis/2026-10-05-brushify-tal-vorschlaege.md). Einen wählen."),
    ]),
    ("as", "6 · Assets Stufe 1", "Kandidaten, Käufe, Lager", [
        ("as0", "du", "Gekauft 06.10. – bitte bestätigen",
         "Laut Bild docs/reference/galerie-basics/gekauft_0610.jpg (ungetrackt): Artisan Tools Pack, Garden Potting Bench (4K PBR), Historic Medieval Weapon Bow Wood 01, Quiver Leather Full 01, Quiver Leather 01, Quiver Leather 02, AdaptivePathfindingSystem v2.06. Stimmt das? Dann trägt Claude es in Asset-Leiter §14 und die Lizenzliste ein. Bogen und Köcher (Kauf-Bogen D) sind damit erledigt."),
        ("as1", "du", "Kandidaten wählen: 13 Bögen",
         "Je eine Nummer: Messer, Fackel, Speer, Lagerfeuer, Werkbank-Tisch, Truhe, Bett, Tür, Fenster, Flagge, Bogen, Tonkrug, Axt/Spaten. Bilder docs/reference/galerie-basics/kandidaten_01…13.jpg oder Karte Dev/Maps/L_AshKandidaten (rot = ESRPG heute, blau = Kandidaten). Empfehlungen in docs/analysis/2026-10-06-asset-leiter-stufe1.md §13."),
        ("as2", "du", "Kauf Steinwerkzeuge, Trinkschlauch, Keule",
         "Noch offen: A-15 „Stone Age Weapons“ (21 €) oder A-11 „Survival Stone Tools“ (9,50 €); B-15 „Sharpened flint“ (1 €, in A-15 enthalten); C-15 „Leather Water Pot“ (ca. 2 €); C-7 „Wooden Club“ (kostenlos). Der gekaufte Artisan Tools Pack ist Metallwerkzeug, Steinzeit fehlt weiter. Keinen Holzhammer kaufen (MGE-Hammer liegt in Ash)."),
        ("as3", "du", "Woher stammt der Lager-Ordner MCO_Mocap_Basics?",
         "In deiner Fab-Bibliothek gibt es keinen passenden Titel. Bis das geklärt ist, kommt er nicht nach Ash."),
        ("as4", "du", "Weitere Bilder-Runden durch die Galerien?",
         "Figuren und Kleidung, Tiere, Ruinen und Dungeons, Effekte, Töne, Icons. Ob und wann? Bisher nur die Grundsachen angesehen."),
        ("as5", "du", "Sicherungen löschen (ca. 49 GB)?",
         "Lager Saved/Alt_Originale_2026-10-04 (12 GB), Saved/Alt_Vendor_kaputt_2026-10-04 (19 GB), Ash Saved/VendorBackup/2026-10-04/kaputt (18 GB), alte Weiterleitungs-Ordner. Erst, wenn die reparierten Pakete richtig aussehen. Du löschst selbst oder sagst ausdrücklich Ja."),
    ]),
    ("p", "7 · Planung und Spielkonzept", "Pläne abnehmen, Reihenfolge, nächste Stufen", [
        ("p1", "du", "Plan v2 Teil 2 abnehmen",
         "Pakete 9–15: Fertigkeiten, Siegel und Mana, Ruine und General, Questkette, Interface (eigener Plan 07.10.), Politur, Freundes-Test. Datei docs/superpowers/plans/2026-10-06-ash-slice-v2-teil2.md, Status Entwurf. Erst danach wird gebaut."),
        ("p2", "du", "Vier Punkte für Teil 2 (vor Paket 10/11)",
         "Namen für Dorf, Auftraggeber und NPCs; Taste für die Mana-Sicht; die drei Bilder der Vision; ob „[SCANS] Ruined Crypt“ für den Siegelraum ins Projekt kommt. Die nicht committete Lore in konzept-v1.md liefert Stoff für die Vision-Bilder."),
        ("p3", "du", "Bau-Pläne für 7c, 7d, 7e und 8 schreiben lassen?",
         "7c Waffen, 7d Wolf, 7e Tod/Grab/Wiederbeleben, 8 Bauen mit Flagge, Speicher-Sperre, Koop-Laden, Temperatur/Müdigkeit je Spieler, LoadData-Fehler. Müssen vor Paket 9 fertig sein; Pläne gibt es nur für 7a und 7b."),
        ("p4", "du", "Reihenfolge der nächsten Bauabschnitte",
         "Vorschlag: 7c → 7d → 7e → 8 (Tag slice-loop), dazwischen Wetter-Rest (Schritte 2–4), danach GASP-Spike (≤ 2 Tage) und Animations-Kapitel. Passt das, oder anders?"),
        ("p5", "du", "Nächste Crafting-Stufen: wann planen?",
         "Kupfer/Bronze, dann Eisen, dann Stahl, Endstufe (Name offen, Lore). Dazu Steinmetzbank, Gerbgestell, fehlende Eisenrüstung, Glas aus Sand."),
        ("p6", "du", "Eigene Wasser-Blueprints je Wasserart?",
         "Dein Wunsch vom 05.10.: Teich, See, Fluss, Meer, Sumpf je als Kind von BP_AshWaterVolume mit fertigen Werten (Farbe, Sichtweite, Trinkbarkeit). Heute ein Blueprint plus Skript (Tools/water_presets.py). Ja oder nein, und wann?"),
        ("p7", "du", "Charakter-Erstellung im Spiel",
         "Dein Wunsch vom 29.09. („soll ja einen Charakter-Creator ingame geben“). Im Slice sind es zwei feste MetaHuman-Vorgaben. Eigenes Brainstorm und Spec später: wann?"),
        ("p8", "Info", "Interface läuft im Interface-Chat",
         "Dort ausgenommen und noch offen (§10): HUD-Dichte als Einstellung, Welt-Mana nur in der Mana-Sicht, Schnellleiste immer oder beim Wechsel, Stil A/B/C oder Mischung, Tagebuch im Slice, Mitspieler-Kacheln, Zielpunkt in der Ich-Sicht, Zeitpunkt vor dem Berufe-Fenster, Schriften. Nächste Runde: Fenster im Witcher-3-Stil. Entschieden: HUD = „Hexer-Grundriss“, Kompass statt Minikarte, Karte auf M."),
    ]),
    ("f", "8 · Fragen und Plugins", "klein, irgendwann", [
        ("f1", "du", "Quaternius-Animationen auf deinen MetaHuman übertragen?",
         "Liegen im Lager (CC0): Schwert-Kombos, Ausweichen und Rolle, Hinlegen, Fackel, Farmen, Angeln. Gehört ins Animations-Kapitel, braucht nur das Lager."),
        ("f2", "du", "AdaptivePathfindingSystem testen?",
         "Jetzt gekauft (as0). Offiziell nur bis UE 5.7. Test nur im Lager, frühestens nach deinem Handtest der Banditen."),
        ("f3", "du", "Cosmos „Project Optimization Tool“ einlösen?",
         "Findet Doppeltes und Ungenutztes, Ein-Klick-Korrekturen. Im Lager an einer Kopie, nie auf Vendor-Ordner in Ash. Nichts eilig."),
        ("f4", "du", "„agent skills“: was meinst du?",
         "Anthropics Sammlung (anthropics/skills), eine Community-Sammlung oder ein Name aus einem Video? Der Plugin-Chat wartet darauf."),
        ("f5", "du", "Ponytail auf „lite“?",
         "Läuft auf „full“, empfohlen „lite“. Im Chat /ponytail lite eintippen."),
        ("f6", "du", "SkyCraft und EldenCraft zum Lesen klonen?",
         "MIT-Lizenz, nach G:/Referenz außerhalb von G:\\Game. Optional."),
        ("f7", "du", "Einmal /graphify . über das Repo?",
         "Baut einen Wissensgraphen aus Skripten und Doku; Ausgabe kommt nicht ins Repo (graphify-out/ ist ignoriert). Optional."),
        ("f8", "Info", "OmniRoute",
         "Nur, falls du andere KI-Anbieter willst: im Terminal omniroute starten, Schlüssel selbst unter localhost:20128 eintragen. Schlüssel nie an Claude geben."),
    ]),
    ("g", "9 · Bekannt und geparkt", "keine Aktion nötig, nur damit nichts verloren geht", [
        ("g1", "Info", "Paket 6 Lücken",
         "Figur legt sich hin, wo sie steht (nicht aufs Bett); Temperatur und Müdigkeit je Spieler nicht gespeichert (Paket 8); Bett wird nur durch Abbau frei; Platzhalter-Symbole."),
        ("g2", "Info", "Wetter Lücken",
         "Gewitter/Blitz aus UMSP später; weit entfernte Fichten bleiben im Winter grün; Kisten, Fässer, Schubkarre bekommen keinen Schnee (kräftige Normal-Maps); später Beitretende sehen erst trockenen Boden; Testkarte nachts heller als das Tal; Hersteller-Materialien per Skript geändert und nicht in git (nach Neuinstallation Tools/setup_weather_ground.py). Wetter-Schritte 2–4 (u. a. Regen macht nass) kommen nach Paket 7."),
        ("g3", "Info", "Tal Kleinigkeiten",
         "4 Damm-Hinweise am Fluss bei 490–680 m (0,4–1,0 m), See 1 0,4 m; ESRPG LoadData-Fehler beim Laden mitten im Spiel (Paket 8); Editor-Absturz 05.10. 22:44 (17 s Hänger Audiogerät SteelSeries Sonar); Brushify-Ebenen-Infos mit Physik-Materialien im git-ignorierten Vendor-Ordner → nach Brushify-Neu-Import Tools/fix_valley_physmats.py; Teich nur 0,5 m tief."),
        ("g4", "Info", "Wasser bewusst zurückgestellt",
         "Angeln (erst Spike im Testbecken, dann 2 Plätze Fluss + 2 Teich); Nässe speichern (Paket 8); Regen macht nass (Wetter 4); Sinken bei leerer Ausdauer; Trink-Animation (Animations-Kapitel); eigenes Nässe-Symbol; Regenfass; Angel-Modell; unter Wasser Geräusche dämpfen und Lichtmuster; L_AshValley_Alt hat alte Schwimmlage."),
        ("g5", "Info", "Crafting kleine Punkte (Durchsicht)",
         "20 zurückgestellte Punkte in docs/analysis/2026-10-06-crafting-stufe1-abschluss.md, u. a.: apply_slice.py ist nicht mehr wiederholbar; englische ESRPG-Meldungen („New blueprint“, „Wood“); Leck-Uhr beginnt je Sitzung neu; Gießkanne verbraucht 6 Glasflaschen; Erfahrung von Stationsaufträgen geht verloren, solange der Starter tot ist; Prüfungen nach Echtzeit; docs/esrpg-changes.md ohne Zeilen für Task 3/7/8. Platzhalter: Strohdach (ESRPG-Holzdach), Stroh-Bild (Palmblatt), Symbole Trinkschlauch/Tonkrug, ungebrannter Krug = Lehmbrocken; SM_Pouch_01 nur Personal-Lizenz (Release-Liste)."),
        ("g6", "Info", "Kampf zurückgestellt",
         "Ansturm-Treffer ohne Sichtprüfung (durch dünne Wände); StopAnimMontage beim Fliehen nur auf dem Server (Mitspieler sieht den Schwung zu Ende); Übungs-Angreifer flieht nach ca. 3750 Schaden; Prüfschwächen (taumeln, p_during, check_combat_view). Ich-Sicht: Körper-Ausrichtung für Mitspieler auf dem Server, Blickgrenzen ±80°, Schlag-Animationen in der Ich-Sicht prüfen, Blickfeld festlegen (FirstPersonFOV)."),
        ("g7", "Info", "P1 (nach dem Slice)",
         "Schild und Beidhändigkeit auf einem Offhand-Slot (Mixamo „Sword And Shield Pack“, Remocapp, sonst Kauf); GASP-Spike (Motion Matching, ≤ 2 Tage nach Paket 7); Gewitter; Charakter-Erstellung (p7); Cosmos Sunken Ship, Dwarven Citadel, Frozen Norse erst beim P1-Thema; Cosmos „Modular Save“ erst in Paket 8 als Versuch."),
        ("g8", "Info", "Foliage-Ressourcen ungeprüft",
         "Speichern und Laden mit gefällten Foliage-Bäumen (ESRPG speichert den Stumpf-Actor); Handtest mit Axt und echter Annäherung; Test-Pflanzen östlich vom Brunnen löschen, wenn nicht mehr nötig."),
        ("g9", "Info", "Merkposten Assets",
         "8 Megascans-Pakete sind auf Fab nicht mehr sichtbar, stehen aber in deiner Bibliothek (Forest Floors 1, Dry Grass, Meadow, Forest Undergrowth, Nordic Coast, Quarry, Iceland, Lava Field): vor dem Einplanen im Launcher prüfen, ob der Download noch geht."),
        ("g10", "Info", "Arbeitsordner und Doku",
         ".superpowers/sdd/* (Ledger aller Entscheidungen, git-ignoriert) bleiben liegen, löschen erst auf dein Wort. ESRPG-V5-Doku: die nur-V5-Abschnitte sind noch nicht verdichtet. Anleitung docs/anleitungen/editor-einstellungen.md wird laufend ergänzt."),
        ("g11", "Info", "Regeln für dieses Fenster",
         "Ash-Editor nur ein Fenster gleichzeitig und nur nach Absprache (vor jedem Play klären). Werkzeuge speichern nur eigene Pakete. Nur eigene Dateien per Pfad committen, nie git add -A, nie git checkout auf Ordner mit fremder Arbeit. Push nur nach deinem Ja, vorher git fetch. Interface-Chat-Dateien (brainstorm-interface.md, hud-vorbilder.md, interface-vorgabe-hud.md) nicht anfassen."),
    ]),
]

OWNER_LABEL = {"du": "du", "Claude": "Claude", "gemeinsam": "gemeinsam", "Info": "zur Info"}

HEAD = """<div class="eyebrow">Ash · Alle offenen Punkte · Stand 06.10.2026 nachts</div>
    <h1>Offene Punkte</h1>
    <p class="lede">Alles aus den Übergaben von Mapbau, P6 und Crafting/Wasser, den Testseiten, Checklisten, Ledgern und dem Gedächtnis, in der Reihenfolge zum Abarbeiten. Markiere jeden Punkt mit <strong>Erledigt</strong>, <strong>Entschieden</strong> (Entscheidung in die Notiz) oder <strong>Später</strong>. Claude liest deine Markierungen direkt aus.</p>
  </header>"""

KEYS = """<details class="keys" id="keys">
    <summary>So gehst du vor</summary>
    <div class="keys-body">
      <p><strong>Reihenfolge:</strong> Block 0 zuerst (fünf Minuten), dann die Handtests (Block 2 und 3), dann die Entscheidungen (Block 4 bis 8). Block 1 erledigt Claude ohne dich. Block 9 ist nur zum Nachschlagen.</p>
      <p><strong>Entscheidungen:</strong> Claude fragt dich im Chat trotzdem einzeln, zum Anklicken. Hier kannst du sie vorab markieren und die Antwort in die Notiz schreiben.</p>
      <p><strong>Testseiten:</strong> Die eigentlichen Testpunkte (cf, wa, k, g, ta …) markierst du weiter auf den jeweiligen Testseiten. Hier hakst du nur die Gruppe ab.</p>
      <p class="rule">Vor jedem Play: AshLager geschlossen (s1), kein anderer Chat im Ash-Editor.</p>
    </div>
  </details>"""

EXTRA_CSS = """
  .state button.b-dec[aria-pressed="true"] { background: var(--focus); border-color: var(--focus); color: #fff; }
  .state button.b-later[aria-pressed="true"] { background: var(--muted); border-color: var(--muted); color: #fff; }
  .item[data-status="erledigt"] .text, .item[data-status="entschieden"] .text, .item[data-status="spaeter"] .text { opacity: .55; }
  .who { display: inline-block; font-family: var(--font-head); font-size: 12px; letter-spacing: .04em; text-transform: uppercase; padding: 1px 7px; border-radius: 999px; background: var(--chip); color: var(--muted); margin-right: 6px; vertical-align: 2px; }
  .who.du { background: var(--ember-soft); color: var(--ember); }
  .who.claude { background: var(--moss-soft); color: var(--moss); }
  .who.gemeinsam { background: var(--focus); color: #fff; }
  .text .h a { color: var(--focus); word-break: break-all; }
  .counts .c-dec { color: var(--focus); font-weight: 600; }
  .bar i.dec { background: var(--focus); }
  .bar i.later { background: var(--muted); }
"""

SCRIPT = r"""
<script>
const GROUPS = __GROUPS__;
const ALL = GROUPS.flatMap(g => g.items.map(it => it[0]));
const STATUS = ["erledigt", "entschieden", "spaeter"];
const state = {};
let db = null, canWrite = true;
const LOCAL_KEY = "ash-offene-punkte";
function loadLocal() { try { Object.assign(state, JSON.parse(localStorage.getItem(LOCAL_KEY) || "{}")); } catch (e) {} }
function saveLocal() { try { localStorage.setItem(LOCAL_KEY, JSON.stringify(state)); } catch (e) {} }
const URL_RE = /(https?:\/\/[^\s)]+)/g;
function fillHint(el, text) {
  el.textContent = "";
  for (const part of text.split(URL_RE)) {
    if (!part) continue;
    if (/^https?:\/\//.test(part)) { const a = document.createElement("a"); a.href = part; a.target = "_blank"; a.rel = "noopener"; a.textContent = part; el.append(a); }
    else el.append(document.createTextNode(part));
  }
}
function build() {
  const root = document.getElementById("groups");
  for (const g of GROUPS) {
    const sec = document.createElement("section"); sec.className = "group"; sec.id = "block-" + g.id;
    const h2 = document.createElement("h2"); h2.textContent = g.title;
    if (g.hint) { const s = document.createElement("small"); s.textContent = g.hint; h2.append(s); }
    const ul = document.createElement("ul"); ul.className = "items";
    for (const [id, who, title, hint] of g.items) {
      const li = document.createElement("li");
      li.className = "item"; li.id = "item-" + id; li.dataset.status = "offen";
      li.innerHTML = `
        <div class="text"><div class="t"><span class="who"></span><span class="tt"></span></div><div class="h"></div></div>
        <div class="state" role="group">
          <button type="button" class="b-ok" id="ok-${id}" aria-pressed="false">Erledigt</button>
          <button type="button" class="b-dec" id="dec-${id}" aria-pressed="false">Entschieden</button>
          <button type="button" class="b-later" id="later-${id}" aria-pressed="false">Später</button>
        </div>
        <button type="button" class="addnote" id="addnote-${id}">Notiz hinzufügen</button>
        <div class="note" hidden><textarea id="note-${id}" placeholder="Entscheidung oder Anmerkung"></textarea><div class="saved"></div></div>`;
      const w = li.querySelector(".who"); w.textContent = __OWNER__[who] || who; w.classList.add(who.toLowerCase());
      li.querySelector(".tt").textContent = id + " · " + title;
      fillHint(li.querySelector(".h"), hint);
      li.querySelector(".state").setAttribute("aria-label", title);
      li.querySelector(".b-ok").addEventListener("click", () => setStatus(id, "erledigt"));
      li.querySelector(".b-dec").addEventListener("click", () => setStatus(id, "entschieden"));
      li.querySelector(".b-later").addEventListener("click", () => setStatus(id, "spaeter"));
      li.querySelector(".addnote").addEventListener("click", () => { showNote(li, true); li.querySelector("textarea").focus(); });
      const ta = li.querySelector("textarea");
      let timer = null;
      ta.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(() => saveNote(id, ta.value), 800); });
      ta.addEventListener("blur", () => { clearTimeout(timer); saveNote(id, ta.value); });
      ul.append(li);
    }
    sec.append(h2, ul); root.append(sec);
  }
}
function showNote(li, on) { li.querySelector(".note").hidden = !on; li.querySelector(".addnote").hidden = on; }
function render() {
  const n = { erledigt: 0, entschieden: 0, spaeter: 0 };
  const onlyOpen = document.getElementById("only-open").checked;
  for (const id of ALL) {
    const s = state[id] || {};
    const status = STATUS.includes(s.status) ? s.status : "offen";
    if (status !== "offen") n[status]++;
    const li = document.getElementById("item-" + id);
    li.dataset.status = status;
    li.querySelector(".b-ok").setAttribute("aria-pressed", String(status === "erledigt"));
    li.querySelector(".b-dec").setAttribute("aria-pressed", String(status === "entschieden"));
    li.querySelector(".b-later").setAttribute("aria-pressed", String(status === "spaeter"));
    const ta = li.querySelector("textarea");
    if (document.activeElement !== ta) ta.value = s.note || "";
    showNote(li, status === "entschieden" || !!s.note || document.activeElement === ta);
    li.classList.toggle("hide", onlyOpen && status !== "offen");
  }
  const total = ALL.length, open = total - n.erledigt - n.entschieden - n.spaeter;
  document.getElementById("n-ok").textContent = n.erledigt + " erledigt";
  document.getElementById("n-dec").textContent = n.entschieden + " entschieden";
  document.getElementById("n-bad").textContent = n.spaeter + " später";
  document.getElementById("n-open").textContent = open + " von " + total + " offen";
  document.getElementById("bar-ok").style.width = (n.erledigt / total * 100) + "%";
  document.getElementById("bar-dec").style.width = (n.entschieden / total * 100) + "%";
  document.getElementById("bar-later").style.width = (n.spaeter / total * 100) + "%";
}
function setSync(text) { document.getElementById("sync").textContent = text; }
async function write(id) {
  const s = state[id] || {};
  saveLocal();
  if (!db || !canWrite) return;
  try {
    await db.doc("punkte/" + id).set({ status: s.status || "offen", note: s.note || "", updatedAt: new Date().toISOString() });
    setSync("Gespeichert – Claude sieht deine Markierungen.");
  } catch (e) {
    if (e && e.code === "invalid_argument") { canWrite = false; setSync("Nur lesen: Du kannst hier nichts ändern."); }
    else setSync("Speichern gerade nicht möglich – die Markierung bleibt in diesem Browser erhalten.");
  }
}
function setStatus(id, status) {
  const cur = state[id] || {};
  const next = cur.status === status ? "offen" : status;
  state[id] = { ...cur, status: next };
  render(); write(id);
}
function saveNote(id, value) {
  const cur = state[id] || {};
  if ((cur.note || "") === value) return;
  state[id] = { ...cur, note: value };
  const saved = document.querySelector("#item-" + id + " .saved");
  if (saved) saved.textContent = "Notiz gespeichert";
  render(); write(id);
}
document.getElementById("only-open").addEventListener("change", render);
loadLocal(); build(); render();
(async () => {
  try { db = window.claude ? await window.claude.use("db") : null; } catch (e) { db = null; }
  if (!db) { setSync("Ohne Verbindung: Markierungen bleiben nur in diesem Browser."); return; }
  setSync("Verbunden – Claude sieht deine Markierungen.");
  db.collection("punkte").onSnapshot(snap => {
    for (const d of snap.docs) { const v = d.data(); if (v) state[d.id] = { status: v.status || "offen", note: v.note || "" }; }
    saveLocal(); render();
  }, err => setSync(err && err.code === "revoked" ? "Zugriff beendet." : "Live-Abgleich unterbrochen – bitte Seite neu laden."));
})();
</script>
"""


def build_html():
    src = open(SRC, encoding="utf-8").read()
    style = re.search(r"<style>(.*?)</style>", src, re.S).group(1)
    fonts = re.search(r'(<link rel="preconnect".*?display=swap">)', src, re.S).group(1)
    groups = [{"id": b, "title": t, "hint": h, "items": [list(i) for i in items]} for b, t, h, items in BLOCKS]
    html = f"""<title>Ash Offene Punkte</title>
{fonts}
<style>{style}{EXTRA_CSS}</style>
<div class="wrap">
  <header class="top">
    {HEAD}
  <div class="summary" id="summary">
    <div class="counts"><span class="c-ok" id="n-ok">0 erledigt</span><span class="c-dec" id="n-dec">0 entschieden</span><span class="c-bad" id="n-bad">0 später</span><span id="n-open">0 offen</span></div>
    <div class="bar" aria-hidden="true"><i class="ok" id="bar-ok"></i><i class="dec" id="bar-dec"></i><i class="later" id="bar-later"></i></div>
    <label class="toggle"><input type="checkbox" id="only-open"> nur offene zeigen</label>
    <div class="sync" id="sync">Verbinde …</div>
  </div>
  {KEYS}
  <main id="groups"></main>
</div>
{SCRIPT.replace("__GROUPS__", json.dumps(groups, ensure_ascii=False)).replace("__OWNER__", json.dumps(OWNER_LABEL, ensure_ascii=False))}"""
    open(OUT, "w", encoding="utf-8", newline="\n").write(html)


def build_md():
    out = ["# Offene Punkte gesamt – Stand 06.10.2026 nachts", "",
           "Alle offenen Punkte aus den Übergaben (Mapbau, P6, Crafting/Wasser), den Testseiten-Datenbanken, den Checklisten, "
           "Ledgern, dem Gedächtnis und dem Git-Stand, in der Reihenfolge zum Abarbeiten. Erzeugt von `Tools/build_offene_punkte.py`; "
           "Seite zum Abhaken: docs/tests/seiten/ash-offene-punkte.html (Artifact, Datenbank-Sammlung `punkte`).", "",
           "Wer: **du** = braucht dich · **Claude** = läuft ohne dich · **gemeinsam** · **Info** = geparkt.", ""]
    n = 0
    for _, title, hint, items in BLOCKS:
        out.append(f"## {title}")
        if hint:
            out.append(f"_{hint}_")
        out.append("")
        for iid, who, name, text in items:
            n += 1
            out.append(f"- [ ] **{iid} · {name}** ({who}) – {text}" if text else f"- [ ] **{iid} · {name}** ({who})")
        out.append("")
    out.append(f"Punkte gesamt: {n}.")
    open(MD, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
    return n


if __name__ == "__main__":
    build_html()
    n = build_md()
    ids = [i[0] for b in BLOCKS for i in b[3]]
    assert len(ids) == len(set(ids)), "doppelte IDs"
    print(f"ok: {n} Punkte, {len(BLOCKS)} Blöcke -> {OUT}\n{MD}")
