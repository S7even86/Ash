# Autonomer Block 04.10.2026 nachts (S7even nicht am PC)

Auftrag: (1) neues Tal mit allem Offenen bestücken, gruppiert im Outliner, (2) Rest-Import aus dem Lager, (3) Kampfecke auf der Testkarte, (4) offene Liste abarbeiten, was ohne S7even sinnvoll geht. Eigenständig entscheiden, vor allem bei umkehrbaren Änderungen.

## Ergebnis kurz
- **Neues Tal heißt jetzt `L_AshValley`** (alte MGE-Karte: `Ash/Dev/Maps/L_AshValley_MGE`).
- **Bestückt** (Outliner-Ordner unter `Ash/…`, je Ort auf-/zuklappbar): siehe Abschnitt „Tal“.
- **Kampfecke** auf `L_AshTests`, Prüfung `Tools/archiv-altes-ash/check_kampfecke.py` PASSED.
- **Rest-Import**: DarkFantasyPack_01, Dungeon, FantasyBundle, LakeTown, ROG (nur UE5-Mannequin), Barghest.
- **Wichtiger Befund:** Sechs am 04.10. migrierte Packs haben kaputte Material-Werte (grüne Häuser, graue Feldfrüchte) – Ursache und Lösung unten; **braucht dich (Fab neu hinzufügen)**.

## Tal (Ordner im Outliner)
| Ordner | Inhalt |
|---|---|
| `Ash/Start/{Lager,Ernte,Baeume,Abbau}` | Lagerfeuer + 3 Sitzstämme, Werkbank, Beeren 6, Moos 4, Brennnessel 5, Schafgarbe 5, Eiche 2, Fichte 3, Kupfer 2, Eisen 1, Felsen, Ton |
| `Ash/System` | DVS-Himmel, SkyDriver, Höhennebel, Nachbearbeitung, Wind, Navigation, Karte/Minikarte (`Ash_Karte_Tal`), Quest-Steuerung (`Ash_LevelUpdater`), Bau-Sperrzone Dorf 220 × 220 m |
| `Ash/Grenze`, `Ash/Wasser` | 4 Blocking Volumes; WaterZone, Fluss, Teich |
| `Ash/Banditenlager/{Palisade,Tuerme,Feuer,Zelte,Anfuehrer,Kram,Banditen}` | Brushify-Fort-Wände im Achteck, Tor Richtung Dorf, kaputte Wand als Schleichweg, 2 Türme, 4 Zelte + Anführerzelt mit Truhe/Waffen, Lagerfeuer, Kram, TargetPoints `Bandit_Nah_1..3`, `Bandit_Bogen_1..2`, `Bandit_Anfuehrer` |
| `Ash/Orte/Dorf/{Platz,Haeuser,Schmiede,Haendler,Licht}` | 10 Häuser (Medieval Houses Vol 2) um den Brunnenplatz, Taverne, Händler, Heiler, Schmiede mit Ofen/Schleifstein, Laternen, Wegweiser, Karren |
| `Ash/Orte/Bruecke`, `…/Steg` | Holzbrücke am Dorf, Steg am Wildpfad |
| `Ash/Orte/Wassermuehle` | Mühlrad im Ostufer + Mühlenhaus |
| `Ash/Orte/Windmuehle_FelderWest` | Windmühle, Weizenfeld mit Zaun |
| `Ash/Orte/Hof` | Bauernhaus, Heuschober, Heuballen, Karren, Kartoffel- und Kohlfeld mit Zaun |
| `Ash/Orte/Siedlung` | 4 zerstörte Häuser, Schutt, Mauerreste, Fundort-Marker |
| `Ash/Orte/Kreaturenlager`, `…/Woelfe_Suedost` | Felsen + Spawn-Marker; Wolf-Spawn-Marker im Südostwald + Ziel Hof |
| `Ash/Orte/Ruine` | Ruinen-Teile (Modular Lost Ruins Kit), Siegelplatz, Marker Siegel + Wachen |

Werkzeug: `Tools/archiv-altes-ash/populate_new_valley.py <abschnitt>` (setzt jeden Ordner neu, ohne den Rest anzufassen).

## Rest-Import (Lager → `Ash/Content/Vendor`)
| Pack | übernommen | weggelassen |
|---|---|---|
| `DarkFantasyPack_01` | Schwerter, Helm, Schilde | Demo-Karte – **Lizenz bitte bestätigen** (vermutlich „Dark Fantasy Equipment Pack“, siehe `docs/reference/lager-lizenzen.md`) |
| `Dungeon` | Kerker/Krypta-Bauteile, Requisiten | `Levels`, `Character` |
| `FantasyBundle` | Waffen, Essen, Behälter, Schlüssel, Licht | `Maps`, `Sequences` |
| `LakeTown` | Bauteile | `Maps` |
| `ROG_Modular_Armor` | `UE5_Mannequins`, `Common`, `Armor_Cloth` (4,1 GB) | Rest; zwei ROG-Assets (`BP_Character_ROG_Accessories`, `DT_Characters`) melden sich nach dem Laden als geändert – **nicht gespeichert**, verweisen vermutlich auf weggelassene Teile |
| `QuadrapedCreatures/Barghest` | Barghest | – |

Scan: 0 kaputte Material-Instanzen in den neuen Packs, statische Verweisprüfung sauber. Ganze Packs wurden am Stück verschoben (das Sortieren nach Unterordnern hat bei den sechs früheren Packs die Material-Werte zerstört, siehe `docs/reference/vendor-migrationen.md`).

## Kampfecke (`L_AshTests`, Ordner „Kampfecke“)
120 m östlich vom Testboden: Weg, 30-m-Plattform, eigene Navigation, 2 Nahkämpfer, 1 Bogenschütze, 1 Anführer **mit KI**, Kisten/Fässer als Deckung, Wegweiser. Startpunkt `Kampfecke_Start` am Weg-Ende. Werkzeug `Tools/place_kampfecke.py`, Prüfung `Tools/archiv-altes-ash/check_kampfecke.py`: **PASSED** (Nahkämpfer kommen von 9,4 m auf 1,7 m bzw. 4,3 m heran, Prüf-Banditen bleiben still).

## Offene Liste – erledigt
- **Spieler erschien im neuen Tal nicht:** `populate_new_valley.py start` hatte beim Neuaufbau von `Ash/Start` auch die beiden Startpunkte gelöscht („NO PLAYERSTART with positive rating“). Behoben: Startpunkte sind beim Aufräumen ausgenommen, neu gesetzt und nicht mehr räumlich geladen. `check_valley_basics` auf `L_AshValley`: **PASSED**.
- **Fluss im Spiel sichtbar:** Play-Bild an der Dorfbrücke (`Tools/archiv-altes-ash/check_river_pie.py`): Fluss da, waldgrün.
- **Banditen-Prüfung (alle 12 Teile): PASSED.** Im ersten Lauf scheiterten 3 Teile, weil Play auf **1 Spieler** stand (Mitspieler-Fenster fehlte, Zeitwerte wackeln). Mit 2 Spielern alles grün; danach habe ich die Einstellung wieder auf 1 Spieler gestellt. `check_bandits_all.sh` bricht jetzt mit klarer Meldung ab, wenn nicht 2 Spieler eingestellt sind. Die Kampfecke stört die Prüfung nicht.
- **Alte Prüfungen angepasst:** `check_valley_foliage.py` und `check_foliage_resources.py` prüfen die alte Karte `L_AshValley_MGE` (dort liegen die alten Fichten). `check_valley_sky.py` nimmt eine Karte als Argument; die MGE-Tageszeit wird nur geprüft, wenn die Karte eine hat. Im neuen Tal: **PASSED** (DVS-Uhr folgt der Spieluhr, Sonne/Mond, Nebel-Wetter).
- **Brushify-Landschaft kann Wetter** (Schnee/Regen-Funktion in `M_Landscape`). `M_Grass_Master` bewusst nicht: Danach ließ sich das Gras nicht mehr kompilieren → aus der Sicherung zurückgespielt.
- **Bildrate:** im Westwald 31 fps mit 2 Play-Fenstern im Editor (langsamstes Bild 38 ms) – unkritisch für den Slice; im echten Spiel mit einem Fenster mehr.

## Braucht dich
1. **Sechs Packs mit kaputten Material-Werten** (Brushify, Medieval Houses Vol 2, UltimateFarming, Watermills, Windmills, Modular_MedievalTown_WI): im Lager per Fab neu hinzufügen, dann migriere ich jedes Pack am Stück.
2. **Fichten wirken orange-braun** (auch im Spiel, Eichen sind grün). Texturen und Wetterwerte sind in Ordnung; verdächtig ist der Hersteller-Farbton `Leaf Tint` (0,82 / 0,59 / 1,0) der MGE-Fichten. Möglichkeiten: Farbton in einer eigenen Material-Kopie anpassen, oder andere Nadelbäume. Ich ändere keine Hersteller-Materialien ohne dich.
3. **Teichrand Nordost** anheben (wolltest du selbst machen).
4. **DarkFantasy-Lizenz** bestätigen.
5. **Acker/Feldweg-Schichten** für die Landschaft: noch offen (Brushify `Mud` dient vorerst als Feldweg).
6. **Ansehen und anpassen:** die Platzierungen im Tal sind eine erste Anordnung; die Ordner lassen sich einzeln neu setzen (`Tools/archiv-altes-ash/populate_new_valley.py <abschnitt>`).
7. **Tag-/Nacht-Geräusche:** Das neue Tal hat keine MGE-Tageszeit mehr, dadurch fehlen die Tag-/Nacht-Geräusche der alten Karte – gehört zu „Funktionen später“.
8. **Push:** alles ist nur lokal committet.

## Nachtrag 04.10. vormittags (S7even: „Tal sieht leer aus, defekte Meshes“, „Punkte von gestern abarbeiten“, „alle Bäume fällbar“)
- **Sechs kaputte Packs repariert:** Brushify, Medieval Houses Vol 2, UltimateFarming, Watermills, Windmills, Modular Medieval Town frisch über den Epic Launcher (Fab-Bibliothek → AshLager) geholt, im Lager am Stück nach `Vendor` (headless `lager_sort_pack.py`), `ResavePackages`, dann `Tools/archiv-altes-ash/replace_vendor_packs.sh` in Ash (alte Fassung in `Ash/Saved/VendorBackup/2026-10-04/kaputt`, Lager-Reste in `AshLager/Saved/Alt_Originale_2026-10-04` und `Alt_Vendor_kaputt_2026-10-04`). `Tools/archiv-altes-ash/scan_broken_mis.py`: 0 kaputte Material-Instanzen; Brushify 17 leere **optionale** Overlay-Texturen = Herstellerstand. Dorfhäuser zeigen wieder Stein und Stroh. Wetter-Funktion in Brushify `M_Landscape` neu eingesetzt.
- **Tal gefüllt:** ~40.000 Bodendecker (`Tools/archiv-altes-ash/scatter_valley_ground.py`, Typen `FT_Tal_*`), 70 Baumgruppen + Einzelbäume auf den Wiesen (`plant_valley_forests.py`), insgesamt 4485 Bäume.
- **Alle Bäume fällbar:** Prüfung `Tools/archiv-altes-ash/check_valley_trees.py` PASSED (kein Foliage-Baum ohne Tausch-Bauteil; Eiche/Fichte werden beim Axthieb zum Ernte-Baum).
- **Fichten grün:** Hersteller-Look war schon am 29.09. gelbbraun (altes Testbild). Eigenes Modell `SM_AshTree_Spruce_Gruen` mit `MI_Ash_Fichte_Blatt` für Foliage-Typ und Ernte-Blueprint.
- **Banditenlager-Spawner (7b Task 7):** `BP_AshBanditCamp` (`Tools/archiv-altes-ash/add_bandit_camp.mjs`, `place_bandit_camp.py`), besetzt 3 Nah/2 Bogen/1 Anführer, nach dem Leerwerden 5 Spieltage bis zur Neubesetzung, speichert „leer seit Tag X“. `Tools/archiv-altes-ash/check_bandit_camp.py` PASSED. Speichern/Laden über das Hauptmenü noch nicht von Hand geprüft.
- **Abstürze unterwegs (3×, Ursache gefunden):** Foliage per Python in nicht geladenen World-Partition-Zellen → vorher alle Gelände-/Foliage-Teile laden; per Factory angelegte Foliage-Typen → Kopie einer ESRPG-Vorlage. Eine ungespeicherte Gelände-Änderung (Autosicherung 09:51) habe ich übernommen (altes Stück in der Notiz-Ablage gesichert).
- **Bildrate:** Wald 43 fps, Wiese/Dorf 52–57 fps (Editor-Play, 1 Fenster).

### Weiter offen
- Acker/Feldweg-Schicht und Glätten am Start-Plateau: Python kann keine Landschafts-Schicht benennen bzw. du formst das Gelände selbst → bei dir.
- Wiese zwischen Start und Dorf: Weg (Feldweg malen) fehlt noch.
- Ruine im Sandstein-Look (Modular Lost Ruins Kit) – passt evtl. nicht zum Mittelalter-Stil, Entscheidung bei dir.
- Push nur nach deinem Ja.

## Nachtrag 04.10. mittags („Tal komplett fertig, alle Bäume fällen, unterschiedliche Bäume als Ressourcen-BP“)
- **17 fällbare Baumarten** als Ernte-Blueprints (`Tools/archiv-altes-ash/add_brushify_trees.py`): MAE-Eiche a–f, MGE-Fichte (grün), Brushify-Kiefer 1–3, Brushify-Fichte 1–3 („Fir“), European Beech 1–4 (Quixel, aus dem Lager mit `MSPresets` migriert, Nanite). Wälder neu gemischt (4502 Bäume): Westwald gemischt, Südostwald Buchen/Eichen, Nordostwald Nadelwald, Wiesen Eiche/Buche/Kiefer. `check_valley_trees.py` PASSED (jede Art wird beim Axthieb zum richtigen Ernte-Baum).
- **Straße und Pfade** nach Spec §3 (`Tools/archiv-altes-ash/place_valley_roads.py`): Brushify-Wegstücke als SplineMeshActor, folgen dem Gelände; Straße Südost → Start → Dorfplatz, Dorf → Brücke, Brücke → Felder West, Wassermühle, Hof, Hof → Steg → Banditenlager. 6 Wegweiser an den Abzweigen.
- **Brücke, Steg, Wassermühle** standen versetzt: die gespeicherten Flusspunkte weichen bis ca. 6 m von der sichtbaren Wasser-Spline ab → jetzt an der Spline ausgerichtet (Draufsichten mit `Tools/archiv-altes-ash/capture_topdown.py` geprüft). Mühle am Ostufer, Rad im Wasser.
- **Handtest-Seite:** https://claude.ai/artifact/Q4meesYQYoRyN9FRFen9VA (Start, Bäume, Wege/Wasser, Dorf/Orte, Banditenlager, Allgemein; Ergebnisse liest Claude aus).
- Prüfungen grün: check_valley_basics, check_valley_trees, check_bandit_camp. Bildrate Editor-Play 51–72 fps.
- **Nicht Teil der Karte, eigener Plan nötig:** Wölfe nachts aus dem Südostwald und Kreaturen im Kreaturenlager (Paket 7 Rest: Wolf-KI mit eigener Animation; Wolf-Modell liegt in `Vendor/AnimalVarietyPack`, Barghest in `Vendor/QuadrapedCreatures`). Spawn-Marker stehen im Tal.

## Nachtrag 04.10. nachmittags (Wetter bei den Bäumen, Ressourcen im ganzen Tal)
- **Wetter:** Schnee-/Regen-Funktion jetzt auch in den Baum-Materialien (MAE-Eiche, Brushify-Nadelbäume, Quixel-Buche; Sicherung `Ash/Saved/VendorBackup/2026-10-04/wetter_baeume`). `Tools/archiv-altes-ash/check_valley_rain.py` PASSED: Regen-Partikel laufen, Boden nass; Winter: Schnee fällt, Gelände weiß. Der Schnee stammt aus der DVS-Funktion `MF_SnowandRain`, nicht aus Brushify (Brushify-Schnee wäre eine von Hand gemalte Schicht ohne Wetter-Bezug).
- **Ressourcen:** vorher nur am Start (2 Kupfer, 1 Eisen, 1 Lehm, 20 Kräuter/Beeren); Stein gab es nur aus diesen Erz-Felsen. Jetzt (`Tools/archiv-altes-ash/place_valley_resources.py`, Ordner `Ash/Ressourcen/<Art>`): 50 neue **Stein-Felsen** `BP_AshMine_Stone_01/02` (`Tools/archiv-altes-ash/add_stone_mines.py`: realistisches Modell MAE-Großfels/Brushify FantasyRock_02, Beute `Ash_Mine_Stone_Stage` Stein 4–7 + Feuerstein 40 %, eingespielt mit `Tools/ash_tables/apply_loot.py` – nur DT_LootLists, übrige Zeilen geprüft unverändert), 12 Kupfer (Westen), 9 Eisen (Berghänge, Ruine, Banditenlager), 18 Lehm (Ufer, Teich), 264 Beeren (Waldränder), 361 Moos (Wald), 220 Brennnessel (Dorf, Hof, Ufer), 262 Schafgarbe (Wiesen). `Tools/archiv-altes-ash/check_valley_resources.py` PASSED (Stein-Fels liefert Gegenstände und ist nach 120 Schaden abgebaut; jede Pflanzenart sammelbar).
- Kupfer und Eisen nutzen weiter den ESRPG-Erzfelsen (Low-Poly, zur Unterscheidung). Eigene zerbrechliche Felsen mit sichtbarem Abbau-Fortschritt bleiben ein späteres Vorhaben (Analyse 01.10., ca. 9–12 Tage).
- Handtest-Seite um Ressourcen und Wetter ergänzt (Version 2).

## Nachtrag 04.10. abends (Brushify-Look: Klippen, Felsen, Büsche mit Stöcken, Fasern per Hand)
- **Grafik wie im Lager:** Lumen mit Hardware-Raytracing, Virtual Shadow Maps, TSR, Nanite-Foliage, Distanzfeld für Laub, Editor auf „Episch“ 100 %. Die Brushify-Modelle sahen vorher schlecht aus wegen der Einstellungen, nicht wegen der Modelle. Brushify-Kiefern und -Fichten sind wieder drin.
- **Klippen und Felsen wie in der Demo** (`Tools/archiv-altes-ash/dress_valley_brushify.py`, Ordner `Ash/Natur/Klippen` und `Ash/Natur/Findlinge`):
  - 362 Klippen an steilen Hängen, Größe und Eingrabtiefe aus der Demo gemessen;
  - 45 Felsmassive außerhalb des Spielbereichs;
  - 140 Findlinge;
  - Foliage: ca. 4.200 Felsen, 1.900 Geröll, 1.000 Kiesel.
  - Orte, Wege, Fluss und Teich bleiben frei. Nanite auf allen Brushify-Felsen.
- **Sammelbare Büsche mit Stöcken:**
  - Neuer Gegenstand **Stock** (`Ash_Stick`), Beute `Ash_Bush` = Stock 2–4 + Fasern zu 60 %.
  - Brushify-Busch klein/mittel/groß, insgesamt ca. 13.300: Unterholz, Waldrand-Gürtel, Wiesengruppen, am Fuß der Findlinge.
  - Beim Sammeln schrumpft der Busch (groß → mittel → klein → weg) und wächst nach 15 Minuten nach.
- **Fasern per Hand:**
  - Neue sammelbare Grasbüschel aus Megascans-Reetgras (`Tools/archiv-altes-ash/add_grass_collectables.py`, `Tools/archiv-altes-ash/place_grass_tufts.py`), Beute `Ash_GrassTuft` = Fasern 2–3, wächst nach 10 Minuten nach.
  - 3.378 Büschel in Grüppchen auf Wiesen, am Waldrand und am Wegrand, 47 davon im Umkreis von 35 m um den Start.
  - Brennnessel, Schafgarbe und Büsche geben weiter nebenbei Fasern.
  - Schilf am Ufer (Megascans Aquatic, gehört dir in Fab) als späterer Schritt.
- **Sichtweiten:** Büsche und Felsen verschwanden ab 48 m (Wert aus der ESRPG-Vorlage). Jetzt: Büsche 250 m, Felsen 400 m, Geröll 150 m (`Tools/archiv-altes-ash/fix_foliage_cull.py`). Höhennebel etwas dichter.
- **Nieswurz und Farn in echter Größe:** Das Nieswurz-Mesh ist 2,3 m breit und sah tropisch aus, jetzt 0,5–0,75 m. Farn jetzt 1,2–2 m statt bis 3,5 m.
- **Prüfung `Tools/archiv-altes-ash/check_valley_resources.py` PASSED:**
  - Busch sammeln legt Stöcke und Fasern ins Inventar, der große Busch wird zum mittleren.
  - Grasbüschel sammeln legt Fasern ins Inventar, das Büschel verschwindet.
  - Bestand aller Arten geprüft.
- **Rundgang** in klarem Wetter, 13 Uhr: Start, Dorf, Wiese, alle drei Wälder, Banditenhügel, Hänge. Bildrate im Editor-Play 39–48 fps.
- **Kaufempfehlung Abbau-Steine:** `docs/archiv/vor-umps/analysis/2026-10-04-kaufempfehlung-abbau-steine.md`. Zuerst eigenes Erzadern-Material ohne Kauf; wenn Kauf, dann Everflame Mineable Rocks (nur das Material); Hyper Mineable Rocks nicht kaufen.

### Aufgefallen, noch offen
- Werkbank am Start und Kiste im Anführerzelt sind noch ESRPG-Low-Poly (Paket 8).
- Wegweiser am Start zeigt ein englisches Schild „The Inn“ (Vendor-Mesh), später durch ein deutsches oder neutrales Schild ersetzen.
- Ferne Berghänge wirken im Dunst körnig-hell (Brushify-Fels-Schicht der Landschaft auf Distanz). Prüfen wir zusammen mit dem Landschaftsmaterial.
- Push nur nach deinem Ja.

## Nachtrag 04.10. später Abend (S7even: „Prüfe nochmal alle Ressourcen nach Optik … sieht kacke aus“)
- **Befund:** Nahaufnahmen aller 14 Ressourcen aus Spielersicht (`Tools/archiv-altes-ash/capture_resources.py`).
  - Kupfer und Eisen waren flach eingefärbt (blassgelber bzw. knallroter Klumpen).
  - Brennnessel war ein 17 cm flaches Kraut, Moos 7 cm, Schafgarbe 28 cm, also im Spiel unsichtbar.
  - Lehm war ein 20 cm großes Steinchen.
  - Die Büsche wirkten wie dünne Bäumchen.
- **Erze:** eigenes Material `M_Ash_Erzfels` (`Tools/archiv-altes-ash/make_ore_material.py`). Der Fels behält seine Textur, darüber liegen Adern aus Rauschen in Objekt-Koordinaten.
  - Kupfer: grauer Fels mit grün-türkisen Malachit-Adern.
  - Eisen: Rostflecken und -streifen.
  - Das alte Paket-5-Kupfermaterial im Konstruktions-Skript von `BP_AshMine_Copper` ist ersetzt.
- **Kräuter:**
  - Brennnessel: Minze aus Ultimate Farming, 0,9 m (`Tools/archiv-altes-ash/fix_herb_looks.py`).
  - Schafgarbe: weiße Brushify-Blütenbüschel.
  - Moos: bemooster MAE-Stein, ca. 0,6 m (`Tools/archiv-altes-ash/set_herb_mesh.py`). Die Pflanzen stehen an denselben Stellen, nur in neuer Größe.
- **Lehm:** flache Lehmstelle (`SM_AshClay_Mound`, ca. 1,7 m) mit nassem Brushify-Schlamm.
- **Büsche:** dichte MAE-Büsche (`Tools/archiv-altes-ash/fix_bush_looks.py`): groß Liguster 1,75 m, mittel Winterbeere 1,5 m, klein Liguster 0,9 m. Sie schrumpfen beim Sammeln weiter groß → mittel → klein.
- **Testkarte:** Die Moos-Station ist auf 3,5-fache Größe gesetzt.
- **Prüfung `check_valley_resources.py` PASSED.**
- **Lehre:** Die Bau-Skalierung eines Meshes greift nur ohne LODs und nur beim ersten Setzen. Erneutes Setzen baut es wieder in Originalgröße. Deshalb setzen die Skripte sie nur noch beim Anlegen.
- **Offen:**
  - Beeren sind auf der Testkarte ein einzelner Trieb (im Tal Büsche aus 6–12 Trieben).
  - Schilf bleibt schwach, bis Giant Reed importiert ist.
  - `BP_Collectable_Base` (ESRPG) wurde beim Speichern ohne inhaltliche Änderung mitgeschrieben. Die Datei ist im offenen Editor gesperrt und nicht committet. Bitte beim nächsten Schließen mit „Nicht speichern“ verwerfen oder `git restore`.

## Nachtrag 05.10. nachts (Brushify-Demokarte wird das Tal)
- **Entscheidung S7even:** Die Brushify-Fantasy-Karte wird unser Tal, erst einmal komplett so, wie sie ist. Spec `docs/superpowers/specs/2026-10-04-brushify-tal-design.md`, Plan `docs/archiv/vor-umps/superpowers/plans/2026-10-04-brushify-tal.md`.
- **Umbau:**
  - Altes Tal → `/Game/Ash/Dev/Maps/L_AshValley_Alt` (39 Tal-Skripte zeigen jetzt dorthin).
  - Brushify-Karte in World Partition umgewandelt → `L_AshValley`. Zählung vorher/nachher: 3.387 → 3.487 Actors (Unterschied nur WP-Verwaltung), 87.383 Pflanzen gleich.
  - `Tools/archiv-altes-ash/setup_brushify_valley.py`: DVS-Himmel, Himmelstreiber, Nebel und Wind aus dem Archiv übernommen; Demo-Sonne, -Himmelslicht und -Nebel entfernt; Ash-Spielmodus, 2 Startpunkte, Navigation, Karte, Quest-Steuerung.
  - Die Demo-Nachbearbeitung bleibt (Farbe, Kontrast), aber ohne ihre feste, manuelle Belichtung. Die hatte mit der DVS-Sonne alles weiß gemacht.
  - Grenzen setzt S7even.
- **Prüfungen:** `check_brushify_valley.py` PASSED (Spieler auf Boden, nur DVS-Licht, Sonne mittags oben und nachts unten), `check_valley_basics.py` PASSED, `check_valley_resources.py` auf dem Archiv PASSED.
- **Bildrate (Messwerkzeug `Tools/archiv-altes-ash/brush_bench.py`, 3 Orte, klares Wetter, 13 Uhr):**
  - **1 Spieler: 73–109 fps (Mittel 85–91)** mit allen Effekten (Lumen mit Hardware-Raytracing, VSM, Volumenwolken, Volumen-Nebel).
  - 2 Spieler (Koop-Play im Editor): 30–38 fps, weil die Welt zweimal gezeichnet wird.
  - Ursachen der schlechten Werte vorher:
    1. Play mit 2 Spielern.
    2. Zwei Editoren gleichzeitig: 42 GB Speicherbedarf bei 31 GB RAM, Windows lagert aus. Der Ash-Editor wächst pro Play-Lauf um bis zu 7 GB.
    3. Editor im Hintergrund wird gedrosselt.
    4. 15.000 Brushify-Fichten und -Kiefern (90–109k Dreiecke) ohne Nanite. Jetzt mit Nanite (`Tools/archiv-altes-ash/enable_nanite_brushify.py`), am Aussehen ändert sich laut Nahbild nichts.
  - **Mess-Fallen:** Konsolenwerte bleiben im Editor über Play-Läufe hinweg bestehen (eine Reihe war dadurch verfälscht, jetzt setzt `brush_bench.py` sie zurück). Wetter und Nebel brauchen nach dem Play-Start rund 25 s Überblendzeit.
- **Atmosphäre:**
  - Die Demo ist düster, weil sie keinen echten Himmel hat: nur eine Himmelskuppel mit HDR-Bild, Sonnenstärke 2 bei warmen 5.500 K, feste Belichtung, warmes Nebel-Gegenlicht.
  - Übernommen: Nebelfarben, Streuung und Albedo der Demo (`Tools/archiv-altes-ash/tune_brushify_atmosphere.py`). Ferne Berge wirken dadurch klarer und bläulicher.
  - Noch nicht wirksam: die Nebeldichte über `DVSFogScale` (Variable jetzt pro Karte einstellbar, Messwert bleibt aber 0,0375, Ursache offen) und eine dunklere Belichtung (−2,2 statt −1,5, kaum Wirkung; wird vermutlich vom Belichtungs-Ausgleich des Himmelstreibers überstimmt).
- **Vorschläge Fluss, POIs, Tarnung:** `docs/archiv/vor-umps/analysis/2026-10-05-brushify-tal-vorschlaege.md`, Karte `docs/tests/bilder/brushify_tal_vorschlag.png`.
