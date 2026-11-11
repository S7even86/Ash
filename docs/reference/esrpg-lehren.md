# Lehren aus der ESRPG-Zeit (Stand 11.11.2026)

Zweck: Erfahrungen, Fehler und Muster aus dem alten Ash (ESRPG-Gerüst, 09.2026 bis 11.2026), die unter UMPS und Unreal 5.8 weiter nützen. Keine Handbuch-Abschriften. Format je Punkt: **Falle** → Ursache → was gilt. ESRPG-Klassennamen stehen nur, wo sie das Muster erklären. Detail-Quellen, die bleiben: `docs/archiv/2026-11-08-stand-altes-ash.md` (Kapitel-Stand, Handtest-Befunde) und `docs/archiv/vor-umps/analysis/` (Berichte je Chat).

## 1. Datentabellen und CSV

- **MCP-Tabellenwerkzeuge überschreiben Anzeigenamen** (`add_rows`/`set_rows`/`remove_rows`/`rename_rows`) → sie schreiben die ganze Tabelle über JSON zurück, Schlüssel `Name` ist dort der Zeilenname, eine Spalte `Name` wird ersetzt → Tabellen mit Spalte `Name` nur über CSV-Import (Skript pro Tabelle, Quelle im Repo, übrige Zeilen vorher/nachher vergleichen).
- **Jede Tabellen-Änderung = Skript + Quell-CSV + Sicherung** → Rückweg und Wiederholbarkeit. Sicherung (`backup/…_<Zeitstempel>.csv`) vor dem Schreiben, danach „übrige Zeilen unverändert“ prüfen.
- **CSV mit Komma/CRLF im Text** zerbricht Spalten → immer `csv.writer(newline="")`, nie Strings zusammenkleben.
- **Export/Import-Rundlauf bringt Rauschen** (fremde Textschlüssel, eine Spalte mehr je Zeile) → nach `export_tables` den Diff lesen, ungewollte Spalten zurückspielen. Reihenfolge beim Streichen: erst Tabellen ändern, dann exportieren, dann erst Erzeuger-Skripte laufen lassen; sonst holen sie gelöschte Zeilen aus dem alten Export zurück.
- **Erzeuger-Skripte (`build_*`, `gen_*`) nie zum Ansehen starten**, auch nicht mit `--help` → sie überschreiben sofort. Erst den Kopf lesen; Skripte brauchen `--pruefen`/Trockenlauf.
- **Veraltete Skripte sperren** (`RuntimeError` am Anfang), wenn ein neuer Weg dieselben Zeilen schreibt → sonst setzt ein alter Lauf spätere Werte zurück.
- **Zeilen aus Vorlagen erben Nebenwerte** (z. B. Ausblendzeit der Ausweich-Zeile) → beim Kopieren einer Zeile alle Spalten ansehen, nicht nur die geänderten.
- **Toter Tabellenrest hält Assets fest** (Zeilen mit Modell/Symbol, die nirgends gebraucht werden) → vor dem Löschen von Assets zuerst die Zeile streichen.
- **Mehrere Texte pro Gegenstand: Anzeigename über eigenen Text-Schlüssel**, nicht den Zeilennamen ändern (Zeilenname bleibt stabil für Spielstände, Rezepte, Skripte).
- **Alte Spielstände:** Wer eine Zeile umbaut (Stapel, Ladungen, Verderben), prüft, wie gespeicherte Bestände laden (volle Krüge luden als leere Flaschen).

## 2. Blueprints, DSL, MCP

- **DSL nur mit englischer Editor-Oberfläche** (sonst leere Texte). Per `DefaultEngine.ini [Internationalization]` fest.
- **Ein fehlgeschlagenes `write_graph_dsl` hinterlässt die Funktion LEER** und das nächste Speichern derselben Klasse nimmt das mit → sofort neu schreiben, nie dazwischen speichern.
- **Gelesene DSL lässt sich nicht immer zurückschreiben** (Positionsaufrufe `(Class|X|F _var)`, `Parent:`-Knoten, AnimNotify-Ereignisse, Pins mit Leerzeichen) → in der Schreibweise der Werkzeuge schreiben (`:self`, benannte Pins), Live-Fassung vorher Zeile für Zeile abgleichen.
- **Sammelfunktionen** (viele Schritte bauten nacheinander an derselben Funktion, z. B. Bewegungs- oder Kombo-Funktion) **nie mit altem Skript neu schreiben** → ein Komplett-Neuschreiben verliert alles Spätere. Gezielt ändern: aktuelle DSL lesen, Zeile ersetzen, zurückschreiben, gegenlesen, erst dann speichern. Neue Aufrufe nur anhängen. Rettung: Autosave unter `/Temp/Autosaves/` per `load_package` laden und die DSL daraus lesen.
- **Nie ein Blueprint mit `Parent:`-Aufruf per DSL neu schreiben** (Kind-Konstruktion, Kind-EventGraph) → Logik in eine neue Funktion, nur einen `CallFunction`-Knoten per `create_node` + `connect_pins` einhängen. Einhängen in fremde Graphen per `create_node`/`break_pins`/`connect_pins`, nicht den Fremdgraphen neu schreiben.
- **`read_graph_dsl` markiert das Paket als ungespeichert** (`find_nodes`/`get_node_infos` nicht) → nichts mit `save_dirty` pauschal speichern; vor eigener Änderung an so einem Fremd-BP Editor ohne Speichern neu starten; in Skripten erst lesen, dann speichern. `get_node_type_pins` legt Probe-Knoten an.
- **Skripte speichern fremde ungespeicherte Pakete mit** (ein Setup-Skript speicherte die Spielfigur mit) → vor jedem Speichern Dirty-Liste prüfen; nur eigene Pakete speichern (Snapshot der Dirty-Liste am Anfang, Differenz speichern). Nach jedem DSL-/MCP-Lauf die eigenen Pakete speichern: Kompilieren speichert nicht.
- **Auto-Konvertierung in der DSL** (z. B. Pawn→Controller über `LastHitBy`) kompiliert still und liefert 0-Werte → Controller explizit holen; nach dem Schreiben die DSL ausgeben und nach unerwarteten `Class|…|Get…`-Konvertierungen suchen.
- **Cast und `IsValid`-Makro beenden den Ablauf** („Unreachable code“ oder still verschluckter Rest) → Folgeaufrufe vor das Makro oder in die Zweige/eigene Funktion; in Bedingungen lieber `Name != "None"` vergleichen.
- **Reine Knoten werten pro Verbraucher neu aus; `select` wertet beide Zweige aus** (löste in jedem Takt eine Fehlermeldung aus) → mit `if` verzweigen, Arrays in Variablen füllen.
- **Fremde Funktionen/Variablen in Kindklassen:** reine Fremdaufrufe haben keinen self-Pin; unreine mit `:self x`, eigene mit benannten Eingängen (positional = self); unreine Aufrufe als `bind`, sonst weggekürzt. Variablen anderer Klassen: `Class|<KlasseOhneUnterstrich>|Get/SetX`; bool-Variablen verlieren das `b`.
- **Funktions-Eingang und -Ausgang stehen lassen:** Löscht man die Result-Knoten, verschwindet die Ausgabe aus der Signatur und alle Aufrufer brechen (13 BPs; Fehlerdialog blockiert Editor und Remote-Python, nur Mausklick auf Cancel hilft).
- **Server-Ereignisse (Run on Server/Reliable) lassen sich nicht per DSL/Python setzen** → per Editor-Oberfläche (SlateInspector-Skript) oder fertig übernehmen; DSL kann Custom Events keine Parameter geben (ein Ereignis je Variante). Das Skript findet das Feld nur, wenn der Knoten im sichtbaren Graphbereich liegt.
- **Aus Python angestoßene RPCs/Multicasts kommen nie an** (läuft außerhalb des Netz-Zusammenhangs) → in Prüfungen einen BP-Timer (0,01 s) das Ereignis auslösen lassen; echte Client-RPCs nicht nachstellbar, stattdessen den Server-Funktionsrumpf rufen.
- **Struct-Felder von Blueprint-Structs sieht Python nicht feldweise** → `export_text()` → Text ersetzen → `import_text()`. Blueprint-Enum-Werte nicht über Namen, User-Enum-Parameter nicht übergebbar, User-Enums nur über die Editor-Oberfläche erweiterbar (`Add Enumerator`).
- **Geerbte Bauteile eines Kind-BPs liefern die Eltern-Vorlage** (Änderung wirkt auf das Fremd-BP im Speicher) → vorher `is_inherited_component` prüfen; Editor-Welt-Änderungen brauchen `modify()` vor `set_*`, sonst bleibt das Paket sauber und wird nicht gespeichert.
- **Überschreibungen = Kopien des Originals** (kein Parent-Aufruf) veralten beim Update des Fremdpakets → jede solche Kopie mit Datum und Stand des Originals dokumentieren (UMPS-Updates: abgleichen).
- **Python-Stolperfallen (UE 5.8 = Python 3.11):** `unreal.Rotator(a,b,c)` positional = (roll, pitch, yaw) → immer Schlüsselwörter; **gebundene Engine-Funktionen nie in einer Variable halten** und kein `gc.collect()` (beschädigt die GC, nächster Play-Start stürzt ab; Klassen-Aliase sind ok); Tick-Callbacks mit Fehler bleiben registriert und beenden spätere Play-Läufe → Tick-Körper in try/except mit Abmelden; Pfeil `→` im print stürzt den Remote-Client ab; `sys.argv` ist in Takt-Schritten nicht mehr der des Aufrufs; Datei `enum.py` neben Skripten überdeckt die Stdlib; `save_loaded_asset` überspringt still, wenn nichts „dirty“ ist (`modify()` + Dateizeit prüfen).
- **Nach Editor-Neustart läuft der MCP-Server nicht immer** → über Remote-Python `ModelContextProtocol.StartServer` starten; Bereitschaft nur mit echter MCP-Antwort (HTTP-Code ≠ 000) prüfen. „Session expired“ direkt nach dem Start: wiederholen.
- **Fehlersuche zuerst im Log** (`Saved/Logs/*.log`: „Blueprint Runtime Error“, „Script Msg“); vor dem Verdacht auf die eigene Änderung ältere Logs nach derselben Meldung durchsuchen (Fehler stand schon Tage vorher drin).

## 3. Crafting, Rezepte, Gegenstände

- **Ersatz-Mechanik: ein Material statt zwei** (Stoff = Leinen) → bei Material-Zusammenlegung alle Rezepte, Beute-, Händler- und Test-Listen per Skript tauschen, Quell-Zeile als Altlast stehen lassen.
- **Qualitätsstufen (gut/meisterhaft) nie von Hand pflegen** → aus dem Grundrezept ableiten (Skript, Faktoren), nach jeder Werteänderung neu laufen lassen.
- **Zutaten aus zwei Behältern (Fach und Inventar)** wurden vom Fremdsystem nie gemischt → Mischschritt vor dem Start einbauen und dafür eine Prüfung schreiben.
- **Erfahrung/Fortschritt pro Station** über eine Merkliste an der Station, nicht am Spieler (mehrere Spieler an einer Station).
- **Gegenstand ohne Quelle UND Nutzen kommt nicht ins Spiel** (Sinn-Regel, `sinn_pruefung.py`); Rezept ohne Nutzer ebenso.
- **Verderben/Haltbarkeit:** `DecayItem` leer lässt Essen ewig leben; Wert und Zielgegenstand gemeinsam setzen. Verbrauchsbehälter mit Ladungen: Tag „aufladbar“ nötig, sonst bleibt der leere liegen.
- **Fehlendes Reparatur-Kennzeichen** (Bogen) → neue Waffen auf alle Funktions-Tags (reparierbar, Haltung, Holzschaden) gegen eine fertige Waffe vergleichen.
- **Große Bauteil-Mengen (131 Teile) nur aus einem Plan-Skript** (`*_plan.py` → Tabellen → Rezepte → Rückgabelisten → Test-Kisten); Handarbeit pro Teil ist nicht wiederholbar.
- **Test-Kisten füllen sich erst beim ersten Öffnen**, Vorlage hat feste Platzzahl → `Slots` setzen; Start-Ausrüstung/Rezepte kommen nur über „Neues Spiel“, ein direkter Play-Start hat ein leeres Inventar.
- **Inventar-Referenz durchreichen** (Leerflasche nach Trinken, Items beim Verbrauch): sonst bekommt immer der Host den Gegenstand (Koop-Falle).
- **Drag&Drop-Duplizierung:** im OnDrop den alten Platz prüfen.

## 4. Bauen, Snap, Statik

- **Aufwerten tauscht nur Zeile und Modell, nie die Klasse** → eine Klasse je Form, Modell je Stufe in der Tabelle; Korrektur-Transform nie neutral lassen, sonst bleibt beim Aufwerten die alte Korrektur.
- **Neue Andockarten brauchen einen eigenen Snap-Eintrag**, Tags allein wirken nicht. Eine Klasse hat nur einen Socket-Namen je Eintrag → ganze und halbe Treppe brauchen eigene Namen. Geerbte Punkte vorn in die Liste, `setup_*` entfernt keine Punkte (gekürzte Listen von Hand bereinigen).
- **Prüffeld (Baukollision) zu groß** → „rastet ein, lässt sich nicht setzen“ (Nachbarwände dicker als Fremdmodell). Prüffeld je Form messen; der Fertig-Aufruf prüft das Feld nicht, nur der Status-Check an der echten Vorschau zeigt es → Prüfung an der Vorschau über Eck/auf Wand/doppelt.
- **Vorschau listet sich selbst unter den Überlappungen** → nicht für einen Nachbarn halten.
- **Stütz-Regeln des Fremdsystems sind versteckt** (Dach verlangt zwei Dächer als Halter; Decompile scheitert → Knoten einzeln lesen; Landschaft zählt nicht als Stütze; Rampe verlangt Bodenkontakt) → Stütze = Teil sitzt genau auf einem Andockpunkt des Halters; eigene `CheckSupport`-Überschreibung für Sonderfälle (Balkon).
- **Nachbar-Suche per Box um die Halter-Grenzen:** hat das Modell darin keine Fläche, wird nicht neu geprüft und das Teil schwebt → unsichtbare Nachbarbox, die alle Kanäle ignoriert (Objekttyp-Suche findet sie trotzdem). Prüfung je Form, nicht nur für Holz.
- **Treppen:** Steilheit der Kollision (45°) liegt über dem Steigungslimit der Figur (44,8°) → Fertighäuser nicht begehbar. Abhilfe am Bauteil (`walkable slope override` 50° oder unsichtbare Lauframpe 41°), nicht an der Figur.
- **Gelände im Prüffeld:** Fremdsystem sperrt Landschaft im Prüffeld außer bei Fundamenten → bewusst aufheben und prüfen. Bauen braucht bei World-Partition-Landschaften den Landschafts-Tag + Overlap-Ereignisse.
- **Bauvorschau als Farbschicht:** `SetOverlayMaterial` zeichnet auf Nanite-Modellen nichts → Nanite am Bauteil abschalten; Materialien einseitig → zweiseitige Flächen bleiben von hinten ungetönt; Translucency-Pass „After DOF“ malt über Haare → „Before DOF“. Haare: `r.HairStrands.ComposeAfterTranslucency` beachten.
- **Große Bauten (Ställe):** Platzier-Abstand und Strahllänge aus dem Radius ableiten; hoch hängende Teile (Läden ab 4 m) brauchen eigene Interaktions-Reichweite je Komponente (Merker), sonst nicht anvisierbar.
- **Drehbare Teile (Tür):** Stand als RepNotify-Variable, nicht als übertragene Rotation (gebaute Actors kommen nach Relevanz-Verlust neu, Rotation fehlt beim Gast). RepNotify in der DSL per Setter-Knoten setzen (ruft OnRep), nicht per `CallFunction`.
- **Abriss/Einsturz-Erstattung:** Teile ohne Stütze fallen mit; Haken am Anfang der Entfernen-Funktion, Zerstör-Ziel ausnehmen (sonst doppelt), Schaden durch Gegner erstattet nichts. Inhalt zerstörter Behälter als Beutel fallen lassen.
- **Kollision von Pflanzen/Modellen:** ohne einfache Kollision findet das Interaktionssystem die reife Pflanze nicht → „Complex as Simple“ für Ernte-Modelle; für Kleidung/Rucksäcke widersprechen sich Quellen → beides testen. Auto-Box zu groß verdeckt Nachbarn im Beet.

## 5. Inventar, Speichern, Laden

- **Laden zerstört und erzeugt neu:** jeder Actor mit Laufzeit-SaveID (≥ 0) wird beim Laden NEU erzeugt, Instanz-Einstellungen aus der Karte (z. B. Beuteliste einer Kiste) gehen verloren. Karten-Actors brauchen eigene feste (negative) IDs oder die Einstellung muss als Text mitgespeichert werden (Kiste: `AshLootRow`). Prüfen, ob eine Karte eigene IDs hat: `grep -a SaveID` in `.umap`/`__ExternalActors__` (nur Werte ≠ 0).
- **Ein Einzel-Actor mit Laufzeit-ID** (Manager) wird beim Laden zerstört und neu gebaut → feste negative ID vergeben.
- **Play direkt in der Karte lädt/speichert nie** (kein Spiel gestartet) → Speicher-Tests nur über Hauptmenü → Neues Spiel/Laden. Geladen wird ca. 1 s nach BeginPlay; Daten sind pro Karte gespeichert (Kartenwechsel nimmt sie nicht mit).
- **Bauteile (Components) werden nicht von selbst gespeichert** → nur typisierte Speicherplätze oder eigene Texte; nie Bauteil-Daten als Actor-Datensatz (der Lader würde einen Actor dafür erzeugen).
- **Speichern nur auf dem Server:** Client-Fortschritt (Skills) geht verloren, wenn der Server nicht speichert; Begleiter/Timer starten oder verdoppeln sich nach dem Laden (Lagerfeuer-Timer liefen doppelt) → im Lade-Pfad Zustand explizit setzen.
- **World Partition + Standard-Speichern:** Zellen-Grenzen früh testen; Foliage-Verwalter muss in alle Foliage-Actors suchen, nicht in den einen gemerkten (gemalte Ressourcen verschwanden beim Mitspieler nicht und kamen nicht zurück).
- **Neue Spieler-Werte ohne Struct-Änderung:** zusätzliche Text-Variablen (gelten nur kartenweise, gehen bei Tod/Abmelden verloren) oder Attribut-Liste; Struct-Änderung nur, wenn Alt-Spielstände migriert werden.
- **Ladeanzeige:** Fremdsystem öffnet die Karte erst auf dem OnShow des Ladebildschirms → eigener Ladebildschirm muss dieses Ereignis bedienen, sonst bleibt der Host im Menü hängen (Steam-Test scheiterte so).
- **Löschen von Assets nur, wenn das Paket nicht geladen ist** (`find_object` prüfen, sonst `delete_asset`, nicht nur `git rm`); während Play meldet `does_asset_exist` immer False.

## 6. Animation, Kampf, KI

- **Wurzelbewegung/Root Lock zuerst prüfen**, bevor man eine Metrik (Fußrutschen 200 %) verdächtigt; neue Pakete: Wurzelweg, Retarget-Pose, Quell-IK-Ziele, Finger-Zuordnung messen.
- **Additive Animationen blähen die Figur beim Retarget**, wenn die Additiv-Basis nicht umgestellt ist; Kombo-Folgeanimationen „ducken“ wegen Fuß-IK.
- **Animationsdaten nie als Kopie mit neu geschriebenen Knochenspuren erzeugen:** Rückgelesene Posen sind schon umgerechnet, ein Zurückschreiben rechnet doppelt (Unterarm auf 72 %). Stattdessen das Original mit Startpunkt/Tempo in der Zeile spielen. Offline-Posen entlang der Knochenkette liegen beim Retarget-Skelett bis 20 cm daneben → live messen.
- **ABP-EventGraph nie löschen/neu schreiben** (Notify-Ereignisse nicht per DSL anlegbar), Montage-Slots (DefaultSlot) bei neuen Zweigen erhalten; AimOffset nicht per DSL (BlendspacePlayer + ApplyMeshSpaceAdditive); AnimGraph: Raumumrechnung selbst einbauen; Blend-Zeit über Pin-Wert, nicht über die Knoten-Eigenschaft.
- **Blend-Out der Montagen:** `BlendOutTriggerTime = −1` heißt Ausblenden beginnt vor dem Ende (längeres Ausblenden kürzt die Animation); `GetCurrentActiveMontage` liefert danach None.
- **Sockel:** per Python nur Mesh-Sockel sicher (`new_object(SkeletalMeshSocket)` + `set_socket_parent`); `add_socket(s, True)` + `rename_socket` ergab keine Skelett-Sockel und löschte die Mesh-Sockel. Sockel-Namen englisch (`AshGrip_<Waffe>_<Modell>`). Nach Handarbeit im Animationsfenster speichert Strg+S nur die Animation, nicht das Körper-Modell → *Save All* und Speicherstand prüfen. Hand-getunte Lagen nie per Skript „ausrichten“ ohne Bild/Logeintrag der Werte davor.
- **Platzierung am Körper (Halter, Griff) immer im Editor sichtbar einstellbar** mit Vorschau wie im Spiel; benannte Komponenten statt „erstes Static Mesh“; Stapeländerungen erst an einem Gegenstand als Probe.
- **Vorsicht Nahkampf-Treffer:** Treffer nur auf dem Server mit „einmal pro Schlag“-Liste; Notifies laufen auf Client UND Server (Kosten doppelt) → Autorität prüfen. „Gegner macht keinen Schaden“ = Schadens-Notify fehlt oder Damage-Setup weicht ab.
- **Treffer-Reaktion bei jedem Treffer = Stunlock** → Abklingzeit, auch für Gegner. I-Frames per AnimNotifyState „kann Schaden nehmen“ aus/an.
- **Blocken:** Schutz beginnt erst im Block-Zyklus (nicht in Block_Start); Maustasten-Belegung gegen die Waffe prüfen (mit Bogen ist rechts = Zielen); Zielkamera nur mit der Zieltaste, nicht beim Spannen.
- **Wegstecken-Zustand (Platz −1)** braucht überall Index-Prüfungen (UI, Hotbar); weggesteckte Waffe bleibt als Actor stehen, nur die Haltung geht auf „Common“ → „hat Waffe“-Abfragen prüfen beides.
- **Mehrspieler-Bewegungsaktionen (Rolle, Klettern):** Eingabe → Run on Server → Multicast → erst dort Trace und Montage; Effekte an Waffen als RepNotify, damit Späteinsteiger sie sehen. Treffer-Partikel über replizierte Ereignisse.
- **KI-Kosten:** Ein KI-Charakter (Controller + Crowd + Bewegung + Retarget-Animation) kostet auch 500 m entfernt (12 Banditen ≈ 20 fps) → KI nur in Spielernähe aktiv (Spawner hält den Zustand, nicht die Figur), fps mit/ohne Gruppe messen, bevor ein KI-Feature „fertig“ heißt.
- **KI-Verhalten:** Fraktion neu anlegen statt `IsAggressive` (greift sonst alles Nicht-Freundliche an); Kind-Konstruktion im Kind ohne Eltern-Aufruf überschreiben; in UE 5.6+ lief ein `Character Init`-Override nicht, BeginPlay schon; Navmesh nötig fürs Spawnen; Sicht 1000 zu kurz für Bogenschützen; Combat steht im Baum vor Flucht → zum Fliehen erst das Ziel löschen; Nahkämpfer umkreisen nicht.
- **Pfeil/Schuss:** Visuelles Skelett im Kind nicht ausblenden, wenn die Basis den Pfeil darüber startet (Pfeil fiel neben den Schützen) → aktiv lassen, nur nicht zeichnen. Projektile: sofortiges Platzen = Kollision mit dem Spieler oder Speed 0; Wurfwaffen im Koop auf dem Client testen.
- **Tod/Grab:** Netz-Ereignisse nach Python-Aufrufen kommen beim Mitspieler nie an (Prüfungen über Timer); Schaden von fremden Controllern/Teamkameraden bewusst filtern; Ausrüstung am PlayerState halten, Inventar in Grab-Actor.
- **Prüf-Figuren außerhalb des Kamerabilds** rechnen nur Logik, nicht Knochen → `ALWAYS_TICK_POSE_AND_REFRESH_BONES`; Posen in Prüfungen per `override_animation_data` mit Zeit statt `play_animation`+`set_position`; im Play ggf. Einzelknoten-Modus.

## 7. Welt, Foliage, Wasser, Rendering

- **Foliage-Python:** `add_instances` stürzt ab bei per Python erzeugtem Foliage-Typ oder wenn die Zielzellen nicht geladen sind → vorhandenen FT duplizieren, Zellen vorher laden, eine Probe-Instanz vor Massenläufen; `remove_all_instances` auf nie platzierten FT stürzt ab.
- **Foliage-Typ aus Vorlage:** „Affect Distance Field Lighting“ aus → Software-Lumen sieht keine Bäume (wirkte wie „Look kaputt“). Auf Typ UND platzierten Komponenten setzen.
- **Alle Bäume/Ressourcen nur als erntbare Foliage-Typen malen** (je Art drei Assets: Baum-BP, Foliage-Typ, Instanz-Komponente); Deko-Bäume gibt es nicht. Unfällbare Bäume brechen den Kern-Loop.
- **Projekt-Render-Einstellungen:** Vorlagen-Projekte liefern flache Einstellungen (kein GI/Reflexionen/VSM) → Qualität zuerst in `DefaultEngine.ini` angleichen; Editor-Scalability liegt in `Saved/Config/…/EditorSettings.ini` (fehlt sie, gilt High + 87 % bei jedem Start). Bewerten mit Nahaufnahmen, nicht Draufsicht.
- **Mesh-Build-Scale** nur einmal direkt nach dem Duplizieren, auf Meshes ohne Zusatz-LODs; ein Wert im LOD0 bleibt auch nach „Test ohne Wirkung“ und ist von Bounds nicht sichtbar → nach Experimenten auf 1 zurück und mit `get_lod_build_settings` prüfen. Versionierte Namen (`_v3`).
- **Wasser:** Schwimmen/Tauchen über Physics-Volume + Wasserfläche mit eigenem Objekttyp „Water“ (Strahl vom Kopf); ohne Treffer wird Luft verbraucht (auch an der Oberfläche); Kollision der Wasserfläche 30 cm über der sichtbaren; Wasser-Plugin gräbt das Gelände erst nach Eigenschaftsänderung neu (affects_landscape umschalten + Full-Update); jeder Ozean-Actor bringt ein ±1000-m-Nässedecal mit (für Ring-Meere aus). Treibende Gegenstände: Bauteil am Item-Basis-BP.
- **Landschaft per Höhen-Import verändern:** Import zerstört die Höhen, sobald Bauteile unter Index 0 beginnen → nur nach Osten/Süden erweitern.
- **Sonne/Himmel/Wetter:** Wetter-Material-Funktionen gehören in die Master-Materialien (Nässe/Schnee auf Bauteilen); Kartenkamera (SceneCapture) braucht Show-Flags aus (Nebel/Atmosphäre/GI usw.), sonst weiße Karte und hohe Kosten (52 → 59 fps).
- **Karte/Minikarte:** SceneCapture eines Sprites unter dem Gelände; erscheint nur in einem Karten-Auswahl-Volume; ohne Volume bleibt die Karte aus (Testkarten).
- **HLOD-Neuaufbau** nur per Commandlet (World-Partition-Builder), ca. 7 min; in Git Bash `MSYS_NO_PATHCONV=1`.
- **Verschieben von WP-Karten:** Umbenennen verschiebt entladene externe Actors nicht → `save_map` (Save-As) und alte Dateien löschen; CoreRedirects für verschobene Ordner; unvollständiger Asset-Registry-Cache nach Kopieren bei laufendem Editor → `Intermediate/CachedAssetRegistry` löschen und per Datei-Grep + `LoadErrors` prüfen.
- **Commandlet ohne Grafik:** `StaticMeshEditorSubsystem`, `MaterialEditingLibrary` liefern nichts (Kollision aus `body_setup`, Nanite aus Tags); `new_level()` legt sofort eine `.umap` an; vorhandene Karte lässt sich nicht ersetzen (Dateien vorher löschen); Verschmelzen nur im echten Editor; Lager-Editor-Aufnahmen können schwarz sein (kein Tick im Hintergrund).

## 8. Editor, Stabilität, Prüfen

- **Vor jedem Skript, das Blueprints schreibt/kompiliert: Play prüfen** (`get_pie_worlds` leer). Kompilieren während Play erzeugt Reinstancing → Absturz (09.10. verloren). Gilt auch für eigene Hintergrund-Prüfketten: währenddessen keine Editor-Schreibzugriffe.
- **Nie `reload_packages` auf Blueprints mit lebenden Instanzen** (GameInstance, Controller, Figur, HUD) und nie direkt nach Play; auch kein `consolidate_assets` ohne Ladeprüfung → Editor-Absturz. Verwerfen: Editor schließen, „Don't Save“.
- **Nach Absturz blockiert der Wiederherstellungs-Dialog** den Start (MCP und Remote tot): `PackageRestoreData.json` (UTF-16) lesen; steht nur Gelesenes (DSL-Schmutz) darin, beiseitelegen; sonst enthält sie Ungespeichertes → nicht wegschieben. Absturz-Stapel ohne PDB: Offsets mit einem PE-Export-Parser auflösen.
- **Referenziertes Asset im offenen Editor löschen hängt den Editor** → überschreiben statt löschen; Löschen nur mit geschlossenem Editor/geprüfter Referenzfreiheit.
- **Python-Probe in Play braucht fokussierten Editor** (sonst ~3 fps, FInterpTo springt) → Einstellung „Use Less CPU when in Background“ aus; Zeitprüfungen sollen fps mitprüfen. Nach langen Play-Nächten Editor neu starten (GPU-Hang). Bildschirm aus + lange Play-Ketten → Grafikspeicher voll, Bluescreen.
- **Tastatur-Fokus in Play-Fenstern ist geteilt:** Widgets, die periodisch Fokus holen, stehlen ihn dem anderen Fenster → Fokus nur bei Öffnen/Übergang. HUD ohne Fokus-Fähigkeit bekommt keine Tasten (Tab/Pfeile werden bei fokussierbaren Widgets zu Slate-Navigation); Fenster-Sichtbarkeit über Property-Bindung löst `OnVisibilityChanged` nie aus.
- **Fremdes UI-Tick im Kind:** ein Eltern-Tick läuft im Kind-Widget nicht → Kind tickt selbst; Fremdes Widget öffnet Fenster-Größen selbst → eigene Anordnung nach dem Öffnen neu setzen. Widget-Wurzeln sind in Blueprint nicht erreichbar → Einstieg über eine Widget-Variable + `GetParent`.
- **Schrift/Optik fester Vorlagen:** Fremde Knöpfe holen beim Aufbau die alte Schrift aus Klassen-Variablen zurück → Schrift-Variablen im Klassen-Standard ändern, nicht nur Instanzen; Fallback-Schrift für Umlaute eintragen.
- **Prüfungen müssen über den echten Weg laufen** (Eingabe → Server-Funktion, nach mehr als einem Takt lesen), nicht über die frisch geschriebene Hilfsfunktion (sonst sieht die Prüfung den Fehler nicht). Grenzen nicht auf die gemessene Streuung legen (erst mehrere Läufe); Tests mit Ziel bei Yaw/Pitch 0 verbergen Rotationsfehler → ungerade Winkel; erst rot laufen lassen, dann bauen; Prüfungen dürfen die Kamera nicht um 90° pro Bild drehen.
- **Echte Tastendrücke im Hintergrund:** Vordergrund braucht Alt + AttachThreadInput, aber nur beim Fensterwechsel (Alt schluckt sonst die nächste Taste); Schulterkamera schaut ~5° neben die Steuerrichtung; im Zwei-Spieler-Play liefert `HighResShot` je Aufruf zwei Bilder; `HighResShot` setzt TSR-Verlauf zurück.
- **Teleport in Lauf-Prüfungen** behält Geschwindigkeit und Steuerrichtung → `set_control_rotation` + `stop_movement_immediately`; Bodenstrahl knapp über Fußhöhe, sonst trifft er die Zwischendecke.
- **Maße zwischen Körperteilen live messen**, nicht aus Offline-Posen; Material-Slots abfragen statt aus Renderings schließen (Beleuchtung täuscht).
- **Jede Dateiänderung am Windows-Pfad in Bash-Heredocs bricht** (Doppel-Backslash wird zu einem, `\202` wird ein Zeichen) → Schrägstriche oder Write-Werkzeug; Patch-Skripte nie per Heredoc mit `'''`; Ersetzungen in CRLF-Dateien beachten; leere Heredocs hängen Python; `&&` verwenden, damit ein gescheiterter Patch stoppt; Listen mit Windows-Zeilenenden als Argument trennt `\r` → `tr -d '\r'`.
- **Robocopy in Git Bash:** `MSYS_NO_PATHCONV=1`, sonst wird `/E` zu `E:/`.
- **Remote-Aufrufe langer Skripte:** `ue_remote` hat ein Ausgabelimit; Ergebnisse in Datei schreiben und lesen.
- **Mehrere Editoren (Projekt + Lager):** vor dem Start beide per `tasklist` prüfen; „Editor ist frei“ erst melden, wenn der Prozess wirklich weg ist (`quit_editor` + warten); zu wenig RAM für zwei offene Editoren plus Commandlet.

## 9. Assets, Lizenz, Ordner

- **Nach Modellwahl erst nachsehen, ob bessere gekaufte Modelle schon in `Vendor/` liegen** (Köcher: Quixel-Leder lag längst da). Reihenfolge Modelle zuerst, dann Animation/Sockel.
- **Kandidaten-Aufnahmen:** Texturen nur scharf mit `r.Streaming.FullyLoadUsedTextures 1`; Symbole rendern auf der Testkarte mit „nur Modell“-Schalter (Himmel deckt sonst); große Serien in Stücken zu 10 mit Wiederholung; Schnittebene 1 cm (kleine Gegenstände wurden angeschnitten).
- **Modelle in richtiger Größe:** Bodenmodelle auf echte Maße bringen (Mais 22 cm, Ei 13 cm), Verkleinerungs-Kopien in den Gegenstands-Ordner, Original bleibt.
- **Material-Instanzen:** Fremd-Material-Kinder statt Fremd-Material ändern; Physik-Material je Untergrund (Schritt-Töne brauchen den Untergrund-Namen in der Fuß-Komponente).
- **Ordner je Gegenstand** (`Items/<Gegenstand>/…`), Verschieben mit `rename_asset` (speichert Verweisende selbst, keine Umleitungen); Ordnerumzug nur mit Skript + Prüfung, danach `Intermediate/CachedAssetRegistry` bei Zweifel löschen.
- **Fertige Pakete in Ruhe lassen:** Ersatz erst, wenn der Ersatz da ist (Replace References, dann ungenutzte Assets listen, dann löschen auf eigenem Zweig mit Tests).
- **Lizenz:** Herkunft jedes Fremd-Assets sofort in `docs/reference/lager-lizenzen.md` eintragen (Fab/Quixel/CC-BY mit Namensnennung); Pakete ohne Kaufnachweis kennzeichnen. Personal-Lizenz-Modelle in eine Release-Liste (nicht ins ausgelieferte Spiel). Sketchfab-CC-BY nur mit Namensnennung.
- **Fremde Pakete mit eigenen Skripten verändert:** jede Änderung mit Rückweg dokumentieren (`archiv/esrpg/esrpg-changes.md`-Muster: Datum, Asset, Änderung, Grund, Sicherung). Das Muster gilt für UMPS weiter.
- **Fehlende Fremd-Plugins/Daten:** MetaHuman Creator braucht die Launcher-Option „MetaHuman Creator Core Data“, sonst fehlt das Toolset; Vorlagen-Köpfe nie nebenbei im Arbeits-Editor laden (Speicher, Absturz).

## 10. Prozess

- **Erst Daten prüfen, dann Metrik/Modell beschuldigen**; billige Prüfungen vor dem Bauen nicht überspringen (Wurzel-Lock, Rig, Slots, Sockel-Speicherstand).
- **Chirurgisch ändern:** nur den Auftrag; bei Sammel-Skripten nur den gezielten Teil laufen lassen, nicht das ganze Skript nochmal (`werte` schrieb Wurzelspuren neu).
- **Wiederholbare Bauschritte erkennen halb abgebrochene Läufe** (sonst baut ein zweiter Lauf Knoten doppelt). Jeder Schritt: Prüfung, Speichern, Eintrag.
- **Abschnitt-Ersetzen zwischen zwei Ankern** löschte fremde Zeilen → danach `git diff` gegen HEAD auf entfernte Zeilen lesen. Fremde, noch nicht committete Doku: nur die eigene Zeile über `git hash-object` + `update-index --cacheinfo` vormerken.
- **„Fertig“ erst nach Bau UND Prüfung**; Handtest-Befunde als Rückkopplung festhalten (Ursache + Prüfung), nicht nur das Symptom.
- **Handtests verlangen Spieler-Wahrnehmung** (Haare komisch, Treppe nicht begehbar): Skript-Prüfungen decken Optik und Gefühl nicht ab; Python-Prüfung ersetzt keinen Handtest für echte Mausklicks.
- **Kopierte Entscheidungen von S7even** schnell in Memory/Doku (Ja/Nein, Datum), damit Folgechats nicht neu fragen; Fragen eine pro Runde.
- **Reihenfolge Ersatz statt Stapel:** erst ersetzen, prüfen, dann löschen; Löschfragen sammeln und am Ende mit Liste zur Freigabe vorlegen.
- **Pläne und Arbeitsteilung:** ein Chat pro Kapitel; Koordinator-Einteilung in STAND/ROADMAP; mehrere Chats arbeiten parallel am selben Repo (nur eigene Dateien committen, vor Verlaufsänderung fetch + reflog).
- **Kein Test in der Nacht gegen den Editor eines anderen Chats** (Mittag-Freigabe galt nicht, Prüfung eines anderen Chats lief) → Play/Editor-Besitz vor dem Lauf klären.
- **Prüfungen und Skripte bleiben im Repo** (`Tools/check_*.py`, `setup_*.py`) mit klarem Namen je Kapitel; sie sind die eigentliche Dokumentation des Gebauten.

## Was aus ESRPG nicht mehr gebraucht wird

- Handbuch-Digests (`esrpg-v4-doku.md`, `esrpg-v5-doku.md`), Tutorial-Link-Listen (`esrpg-tutorials.md`, `esrpg-community-wissen.md`), Blueprint-Befunde (`esrpg-intern.md`, `esrpg-baum.md`), Low-Poly-Liste und das Änderungsprotokoll `docs/archiv/esrpg/esrpg-changes.md` beschreiben ESRPG-Klassen, -Tabellen und -Spalten, die unter UMPS entfallen. Allgemeingültiges steht oben.
- ESRPG-Sonderheiten (Tabellenstruktur `DT_Items/DT_BuildingObjects`, `BPI_SaveData`-Schnittstelle, Haltungs-Tags, Detour-Controller, Version-5-Fehlerliste, 5.0→5.8-Brüche wie `PawnActionsComponent`) gelten nur, solange das alte Ash der Rückfall ist (bis M2, Entscheidung 0011).
- Memory-Dateien `esrpg-abbau`, `esrpg-docs`, `esrpg-discord-tutorials` sind mit der Löschung der Quellen hinfällig.
