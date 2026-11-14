# Profi-Prüfung Start, Menüs und Spielstände (14.11.2026)

Unabhängige Abnahme-Prüfung (QA/UX) wie vor einem Steam-Release. Geprüft im eigenständigen Spiel (`-game`, Development), vier Läufe: 1280×720, 1024×768 (4:3), 1600×686 (21:9), 1280×800 (16:10), dazu Fenster minimieren/maximieren. Blueprints nur gelesen (read_graph_dsl). Sprache: Deutsch (Systemsprache), zeitweise Englisch über Configuration.

- Belege: Bilder in `H:/ASH/Saved/qa/profi/` (Rohbilder auch in `H:/ASH/Saved/qa/ui60/`), Logs der Läufe `H:/ASH/Saved/qa/profi/lauf1_Ash_2.log` … `lauf4_Ash_2.log`. Log-Zeiten UTC.
- Spielstände: nur über `ed60_sa_start.sh`/`ed62_sa_start.sh` und `ed60_sa_stop.sh`. Nach jedem Lauf Prüfsummen gleich. Am Ende `H:/ASH/Saved/SaveGames` byte-gleich mit eigener Kopie von vor der Prüfung (`diff -r` leer, 41 Dateien) und `GameUserSettings.ini` md5 `9dd2dc3e…` wie vorher (die Sprachumstellung hatte `[Internationalization] Culture=en` geschrieben, zurückgespielt).
- Nichts im Editor gespeichert, nichts geändert, keine Commits. Hinweis: Die Editorsperre gehört während der Prüfung Chat `b0c9d79e`; die Wache hat meine Lese-Aufrufe als „WÜRDE SPERREN“ vermerkt. Deshalb keine Editor-Play-Bildsätze (`ed58_run.py`), Breitbild nur über das eigenständige Fenster.

## Befunde

Schwere: Kritisch = Datenverlust/Absturz/ausnutzbar, Hoch = blockiert/falsch, Mittel = stört, Niedrig = Feinschliff.

### 1 · Spielstände · Kritisch – „Löschen“ im Pausenmenü löscht die laufende Welt endgültig
- Getan: Im Spiel (Welt „My New Save 61194“) Esc → Laden → laufende Welt gewählt → Löschen → Löschen.
- Passiert: `SAVE_93E1…sav`, `_kopf`, `_neu` sind sofort weg (kein `_DELETED` wie bei Charakteren), das Spiel läuft in der gelöschten Welt weiter. Die Rückfrage nennt keinen Namen und keinen Hinweis „diese Welt läuft gerade“, „Löschen“ ist der goldene Hauptknopf. Danach schreibt „Sicherung anlegen“ in **`DefaultServerSave_N1`** (Slot der Welt „Testwelt“), also in eine fremde Welt.
- Erwartet: Laufende Welt nicht löschbar (Knopf gesperrt mit Grund), sonst beiseitelegen wie Charaktere (`_DELETED`), Name in der Rückfrage, „Abbrechen“ als Hauptknopf.
- Beleg: `p26_loeschen_frage.png`, `p27_nach_loeschen.png`, `p30_sicherung.png`; `lauf1_Ash_2.log` 05:01:05 „[AshKopf] geschrieben DefaultServerSave_N1“ / „Sicherung angelegt: N1“; DSL `BFL_AshSicher.SicherLoeschen` = drei `DeleteGameInSlot` ohne Prüfung.
- Vorschlag: In `SicherLoeschen` laufende Welt (`ServerSaveName`) ablehnen und umbenennen statt löschen; Sicherungen der Welt (`_N1…`) mitnehmen, sonst bleiben sie verwaist.

### 2 · Lager · Kritisch – „Set out“ startet die falsche Welt
- Getan: Worlds → „Welt 4“ gewählt → Betreten → Lager → Set out.
- Passiert: Gestartet wird die zuletzt gespielte Welt („Äöüß Welt mit sehr langem Namen…“), deren Stand dann überschrieben wird. Im Pausenmenü-Laden steht diese Welt mit „heute 6:07 Autospeichern“, Welt 4 unverändert.
- Erwartet: Es startet die in Worlds gewählte Welt.
- Beleg: `lauf1_Ash_2.log` 05:07:13 „[WBP_AshWorlds] World chosen, save name set“ → 05:07:37 „[AshMain] [AshStart] Continue: last world“ → „geschrieben SAVE_7182…“; `p47_lager.png`, `p50_laden_check.png`. DSL `WBP_AshLager.Bestaetigen` Fall 0 (Host) ruft `WBP_AshMainMenu.Weiterspielen`, das `SetServerSaveName(StandName)` setzt und so die Wahl aus Worlds überschreibt.
- Vorschlag: Set out darf nur `StartGame` mit dem bereits gesetzten Slot aufrufen; `Weiterspielen` bleibt Continue vorbehalten. Im Koop sonst ganze Gruppe in falscher Welt.

### 3 · Startbild · Hoch – Ein Enter auf dem Startbild lädt sofort die letzte Welt
- Getan: Frischer Start, Startbild sichtbar, einmal Enter.
- Passiert: Das Hauptmenü wird übersprungen, Ladebild, Reise in die letzte Welt.
- Erwartet: Enter schließt nur das Startbild, das Hauptmenü erscheint.
- Beleg: `e_landing.png`, `e_nach_enter.png`; `lauf4_Ash_2.log` 05:22:06 „Continue: last world“ und `ProcessServerTravel`. Gleiches Bild in Lauf 3 (`m_1610.png`).
- Vorschlag: Die Taste im Startbild als verarbeitet melden (Handled) bzw. das Hauptmenü erst nach dem Loslassen auf Eingaben hören lassen.

### 4 · Charaktere · Hoch – Name nur aus Leerzeichen wird angenommen, neuer Charakter wird ungefragt der aktuelle
- Getan: Characters → Neuer Charakter → Namensfeld leeren, drei Leerzeichen → Fertig.
- Passiert: Zeile ohne Namen in der Liste; der namenlose Charakter ist sofort der aktuelle: Continue-Zeile „ · My New Save…“, unten rechts kein Name, Worlds-Knopf „ENTER AS “ und Zeile „ left here“.
- Erwartet: Fertig gesperrt mit Grund bei leerem/nur Leerzeichen-Namen (Trim), Mindestlänge; Wechsel des aktuellen Charakters nur über „Wählen“ oder mit Hinweis.
- Beleg: `p21_leername.png`, `p22_haupt_nach_leer.png`, `p46_worlds_en.png`.
- Vorschlag: `HmNameKappen` um Trim und Leer-Prüfung ergänzen.

### 5 · Charaktere · Hoch – Name im Spiel weicht vom Charakternamen ab
- Getan: Mit Charakter „s7eve“ (Menü) ins Spiel; ebenso mit dem namenlosen Charakter.
- Passiert: Gruppe im Pausenmenü, Schild im Lager und Inventar-Werte zeigen „Wasserhans“. „Wasserhans“ ist auch die Vorgabe im Namensfeld eines neuen Charakters.
- Erwartet: Überall derselbe Name aus der Charakter-Datei.
- Beleg: `p14_charaktere.png` (S7EVE) gegen `d_inv.png`, `d_pause.png`, `p47_lager.png` (Wasserhans).
- Vorschlag: Eine Quelle für den Namen (Charakter-Datei), alte Quelle (vermutlich Aussehen-Stand `SAVE_Customization`, Vermutung) nicht mehr lesen.

### 6 · Texte · Hoch – Interne Kennungen statt Namen
- Passiert: Worlds rechts „<Charakter> ließ hier“: „1 Ash_Pickaxe_Stone, 1 Ash_Pickaxe_Stone, 1 Ash_Hatchet_Stone …“ – roh, doppelt statt zusammengezählt, überschreibt die Beschriftung und läuft über den Rahmen (bei 21:9 bis zum Fensterrand). Characters „Trägt: Ash_Cloth_Linen_Body …“. Inventar-Hinweis über dem Gegenstand „Ash_Cloth_Linen_Body“.
- Erwartet: Anzeigenamen aus der Texttabelle, gleiche Gegenstände zusammengefasst („2 Stone Pickaxe“), höchstens vier Arten plus „und N weitere“, Zeile kürzt mit „…“.
- Beleg: `z03_welten_werte.png`, `p14_charaktere.png`, `d_inv.png`, `s219_worlds.png`.

### 7 · Herstellen · Hoch – „<MISSING STRING TABLE ENTRY>“ in allen Rezepten
- Getan: Im Spiel Tab → Herstellen (Deutsch).
- Passiert: Rezeptnamen, Unterzeilen, Rezeptkopf und Zutaten zeigen „<MISSING STRING TABLE ENTRY>“.
- Erwartet: Namen in EN und DE.
- Beleg: `d_craft.png` (Englisch nicht geprüft).

### 8 · Join Co-op · Hoch – Fremde Sitzungen erscheinen als Ash-Welt
- Getan: Join Co-op → Offene Welten.
- Passiert: „Nina (Kanikuly) · Gastgeber Nina (Kanikuly) · 1 von 7 Spielern“ mit Marke „Ausrüstung und Können“. Ash hat höchstens 4 Plätze; die Sitzung stammt von einem anderen Spiel auf der Test-App-ID 480 (`SteamDevAppId=480`). Fehlende Eigenschaften werden als Standard-Reiseregel angezeigt.
- Erwartet: Nur Sitzungen mit `AshVersion` (und gleicher Version) listen; ältere/neuere Version gedimmt mit Grund.
- Beleg: `z37_offen.png`, `p37_offen.png`.

### 9 · Skalierung · Hoch – Zusatztexte bei 720p und 4:3 unlesbar
- Passiert: Info-Zeilen, Wertzeilen, Marken (8–9 UMG-Punkt) sind bei 1280×720 etwa 6 px hoch, bei 1024×768 etwa 5 px. Betrifft Worlds, Characters, Backups, Join Co-op, Continue-Zeile. Steam Deck (1280×800) ist im selben Bereich.
- Erwartet: Mindesthöhe ca. 12 px bei 720p; bei kleinen Höhen hochskalieren statt verkleinern.
- Beleg: `z43_chars.png` (1024×768, 1,5-fach vergrößert), `z03_welten_werte.png`, `s43_worlds.png`.
- Vorschlag: DPI-Kurve für kleine Höhen anheben oder Zusatzinfo-Größe als Untergrenze in Pixeln.

### 10 · Einstellungen · Hoch – Auflösungsliste fest, nur 16:9
- Getan: Grafik/Anzeige → Auflösung durchgeschaltet.
- Passiert: Kreis 1280×720 → 1600×900 → 1920×1080 → 2560×1440 → 3840×2160. Kein 16:10 (Steam Deck), kein 21:9 (3440×1440), kein 4:3; 3840×2160 wird angeboten, auch wenn der Monitor kleiner ist.
- Erwartet: Liste aus den unterstützten Auflösungen des Monitors (`GetSupportedFullscreenResolutions`), im Fenster-Modus frei bis zur Monitorgröße.
- Beleg: `z_aufloesungen.png`, `m_grafik_hud.png`.

### 11 · Pausenmenü · Hoch – „Laden“ ist noch das alte Speicherfenster
- Passiert: Reiter LADEN/SPEICHERN mit Tasten-Kästchen Q/E (gegen „nur Klicken“ und gegen Plan Aufgabe 2 Schritt 2), andere Liste als Worlds (enthält „Testwelt“ = `DefaultServerSave`), eigener Löschen-Knopf (siehe Befund 1), „Figur: s7eve · 100 Leben · 10,8 kg“ obwohl ein anderer Charakter spielt, „Leben“ auch in der EN-Oberfläche. Laden startet ohne Rückfrage, ungesicherter Fortschritt geht verloren.
- Erwartet: Dieselbe Seite wie Worlds (gleiche Daten, kein Löschen der laufenden Welt), Rückfrage „Ungesicherter Fortschritt seit … geht verloren“.
- Beleg: `p25_laden.png`, `p50_laden_check.png`, `p51_load_welt4.png`.

### 12 · Spielstände · Hoch – „Hauptmenü“ und „Laden“ verwerfen Fortschritt ohne Warnung
- Getan: Im Spiel Esc → Hauptmenü → Ja.
- Passiert: Keine Datei in `SaveGames` geändert (Vergleich vorher/nachher), Fortschritt seit dem letzten Bett ist weg. Die Rückfrage sagt nur „Die Welt endet damit für alle Mitspieler.“
- Erwartet: Entweder beim Verlassen speichern (Charakter mindestens) oder deutlich warnen mit Zeit des letzten Stands.
- Beleg: `p32_hauptmenue_frage.png`, Dateivergleich im Prüfprotokoll (keine Änderung nach 05:02:10).

### 13 · Spielstände · Hoch (ausnutzbar, Teil Vermutung) – „Sicherung anlegen“ hebelt „Speichern nur im Bett“ aus
- Passiert: Speichern ist gesperrt („nur im Bett oder im Dorf“), „Sicherung anlegen“ geht jederzeit und überall und legt einen vollständigen Stand an (Welt + Charakter, `…_N1`, 18 kB). Damit ist Speichern-und-Neuladen an jeder Stelle möglich.
- Vermutung (nicht mit zwei Rechnern geprüft): Im Koop Gegenstände verdoppeln: Host legt Sicherung an, Gäste nehmen Vorräte mit in ihre eigene Charakter-Datei („Gear and skills“), Host holt die Sicherung zurück → Welt hat die Vorräte wieder, Gäste behalten sie.
- Vorschlag: Sicherungen nur dort, wo auch gespeichert werden darf, oder nur automatisch; beim Zurückholen Gäste-Gegenstände berücksichtigen bzw. Zurückholen nur ohne Gäste.
- Beleg: `p24_pause.png`, `p30_sicherung.png`, Log 05:01:05.

### 14 · Lager/Start · Mittel – Continue und Enter verhalten sich verschieden
- Passiert: Continue in eine „Friends“-Welt geht direkt ins Spiel (kein Lager), Enter aus Worlds in eine „Friends“-Welt geht über das Lager. Laut Plan (Aufgabe 2 Schritt 7) geht jede Welt außer „Nobody“ ins Lager.
- Beleg: `p23_continue.png`, `p47_lager.png`.

### 15 · Pausenmenü · Mittel – Menü springt nach „Sicherung anlegen“
- Passiert: Die Zeile „gesichert · N1“ schiebt Hilfe, Hauptmenü, Beenden um 22 px nach unten; mein Klick auf „Hauptmenü“ landete ins Leere. Unten rückt „Freunde einladen“ an den Rand.
- Erwartet: Platz für Unterzeilen fest reservieren oder Rückmeldung als kurzer Hinweis.
- Beleg: `p31_hauptmenue_frage.png` gegen `p24_pause.png`.

### 16 · Worlds · Mittel – Höchstzahl ohne sichtbaren Grund
- Passiert: Bei 10 Welten ist „Neue Welt“ nur halb durchsichtig, zeigt beim Überfahren denselben Rahmen wie aktiv; 1,5 s nach dem Klick ist keine Meldung im Bild (Log: „New World blocked: limit reached“, `W_Notification` wird erzeugt).
- Erwartet: Knopf sichtbar gesperrt, Grund direkt darunter („Höchstens 10 Welten“).
- Beleg: `z08.png`, `p08_neuewelt_voll.png`, `lauf1_Ash_2.log` 04:55:11; DSL `WBP_AshWorlds.HmGrenze` setzt nur die Deckkraft.

### 17 · Worlds · Mittel – Sortierung und Auswahl nach „Anlegen“
- Passiert: Die neue Welt steht mitten in der Liste (unter „Welt 6“ vom 10.11.), rechts bleibt die alte Auswahl. Pausenmenü-Laden sortiert anders.
- Erwartet: Nach „zuletzt gespielt/angelegt“ sortiert, neue Welt gewählt.
- Beleg: `p07_nach_anlegen.png`.

### 18 · Namen · Mittel – Keine Längengrenze für Weltnamen
- Passiert: 52 Zeichen mit Sonderzeichen angenommen. Continue-Zeile läuft über die Bandlinie ins Bild, rechts im Laden-Fenster abgeschnitten („…12345678“). Beim Neuaufbau der Liste meldet die Engine ein `ensure` in `TextLayout.cpp` (Länge Text ≠ Länge Modell), Zusammenhang mit dem Namen vermutet.
- Erwartet: Grenze wie beim Charakter (z. B. 24), Kürzung mit „…“.
- Beleg: `p06_name_lang.png`, `p34_nach_laden.png`, `p27_nach_loeschen.png`, `lauf1_Ash_2.log` 05:00:34.

### 19 · Pausenmenü · Mittel – Reiter „Speichern“ ohne Begründung
- Passiert: Hinweis „Speichern nur im Spiel, nur der Host“, obwohl im Spiel als Host; Reiter reagiert nicht.
- Erwartet: Richtiger Grund („nur im Bett oder im Dorf“) wie im Band.
- Beleg: `p28_speichern_tab.png`.

### 20 · Einstellungen · Mittel – Benennung und Wirkung
- Reiter „Anzeige“ heißt englisch „HUD“, enthält aber Fenstermodus, Auflösung, VSync; der Reiter „Spiel“ hat zusätzlich einen Abschnitt „Anzeige/HUD“.
- Deutscher Erklärtext „Wirkt nach Apply.“ (Knopf heißt „Übernehmen“).
- „Bildrate 60“ und „Bildrate anzeigen: Aus“, trotzdem steht unten dauerhaft „120 FPS“ (Ursache nicht geprüft: Begrenzung wirkt nicht oder Zähler hat andere Quelle).
- Gut: Offene Werte bleiben beim Reiterwechsel gold, Übernehmen schaltet die Sprache sofort um.
- Beleg: `p38_einst.png`, `m_grafik_hud.png`, `m_einst_offen.png`, `p41_englisch.png`.

### 21 · Menüs · Mittel – Tasten-Kästchen trotz „nur Klicken“
- Inventar: Q/E, G, Shift G, Entf, F, T und Legende Enter/RMB/Q/E/Esc. Herstellen: C, Enter, F, 0, A. Pause-Laden: Q/E.
- Beleg: `d_inv.png`, `d_craft.png`, `p25_laden.png`.

### 22 · Rückfragen · Mittel – Uneinheitlich
- „Änderungen verwerfen?“ im Aussehen ohne Goldrahmen, schwebt über der Figur. Löschen-Rückfrage ohne Namen, zerstörende Wahl als Hauptknopf. „Beenden“/„Verlassen“ im Goldrahmen.
- Beleg: `p17_zurueck.png`, `p26_loeschen_frage.png`, `p32_hauptmenue_frage.png`.

### 23 · Pausenmenü · Mittel – Solo hält nicht an
- „Spiel läuft weiter“ auch allein in einer Welt; Hunger, Gegner und Uhr laufen im Menü weiter (Uhr nicht gemessen, Hinweis selbst sagt es).
- Vorschlag: Ohne Gäste pausieren.
- Beleg: `p24_pause.png`.

### 24 · Leistung/Log · Mittel – Wiederkehrende Warnungen
- 72× „Failed to find object …BP_PlayerController_C_0.BP_PlayerInventoryComponent“ beim Betreten aus Worlds; „Attempted to access index 0 … GetAllWidgetsOfClass“ in `WBP_AshSaveWindow`; „Accessed None … GetLocalChatWidget“; zwei `ensure` (TextLayout, DoubleFloat-Ursprung beim Laden einer Welt).
- Beleg: `lauf1_Ash_2.log` 05:07:13, 05:00:34, 05:09:02.

### 25 · Spielstände · Mittel (Code-Befund) – Rückfall auf `_neu` greift nicht, wenn die Hauptdatei fehlt
- DSL `BFL_AshSicher.SicherLaden`: Der Weg zu `<Slot>_neu` liegt im Zweig „Hauptdatei existiert“; die zweite Prüfung fragt erneut `Slot` statt `Slot_neu`. `SicherSchreiben` schreibt erst `_neu`, dann die Hauptdatei. Absturz zwischen beiden beim ersten Speichern einer neuen Welt/eines neuen Charakters → nichts ladbar, obwohl `_neu` vollständig ist.
- Nicht im Spiel erzeugt (kein Absturz-Test).
- Vorschlag: `DoesSaveGameExist(Slot+"_neu")` unabhängig von der Hauptdatei prüfen.

### 26 · Start · Mittel (Vermutung zur Wirkung) – Steam-Sitzung schon auf dem Startbild
- Beim Start und bei jeder Rückkehr ins Hauptmenü wird eine Sitzung angelegt (`AshWelt=` letzte Welt, `bAllowJoinViaPresence` für Freunde), bevor der Spieler etwas gewählt hat.
- Beleg: `lauf1_Ash_2.log` 04:52:54 „Ash Steam-Sitzung angelegt“, 05:02:13.

### 27 · Characters · Niedrig – Platzhalter und Kleinigkeiten
- Bild rechts ist das Logo-Motiv statt der Figur; „0 h gespielt“ bei 8 min; Fenstertitel „Aussehen“ auch bei neuem Charakter; „Trägt“ im Menü passt nicht zur Figur im Spiel (Figur trägt nur Hose, Leinenteile liegen im Rucksack).
- Beleg: `p14_charaktere.png`, `p20`/`p15_aussehen.png`, `d_inv.png`.

### 28 · Startbild/Hauptmenü · Niedrig – Entwicklungsspuren
- „ARBEITSTITEL · SLICE 0.1“, „Slice 0.1 · Unreal Engine 5.8“, grünes „120 FPS“, Steam-Standardbild unten rechts. Startbild: kleines Medaillon und großes Wandsiegel konkurrieren, Titel steht nicht auf dem Siegel.
- Beleg: `p01_start.png`, `p02_haupt.png`.

### 29 · Texte · Niedrig – Sprachmischung
- Standard-Weltname „My New Save 61194“ in deutscher Oberfläche; „Leben“ in englischer Oberfläche (Laden-Fenster).
- Beleg: `p02_haupt.png`, `p50_laden_check.png`.

### 30 · Backups · Niedrig – Seite ohne Bezug
- Titel nennt die Welt nicht, rechts eine leere Fläche ohne Erklärung bei leerer Liste.
- Beleg: `p09_sicherungen.png`.

### 31 · Breitbild/Layout · Niedrig
- 21:9: senkrechte Goldlinie des Bands fehlt; die Bandtexte laufen unter den linken Rahmen der Seiten (Rahmen und Band überlagern sich sichtbar). Rahmenbreiten zwischen Worlds (bis x 711) und Einstellungen (bis x 737) verschieden; Inventar und Herstellen springen beim Reiterwechsel.
- Beleg: `s219_haupt.png`, `s219_worlds.png`, `p38_einst.png`, `d_inv.png`/`d_craft.png`.

### 32 · Knöpfe · Niedrig – Hauptknopf nicht einheitlich
- Aussehen: „Fertig“ steht nicht rechts außen; Einstellungen: „Zurück“ bleibt gold, auch wenn „Übernehmen“ aktiv ist.
- Beleg: `p15_aussehen.png`, `m_einst_offen.png`.

### 33 · Kleinigkeiten · Niedrig
- Lager: die drei „Invite a friend“-Kästen nicht auf einer Höhe, einer überdeckt den Rauch des Feuers (`p47_lager.png`).
- Herstellen: weiße Strichreste (`d_craft.png`).
- Inventar: Kopf, Hände, Füße zeigen als leeres Feld ein Jacken-Symbol (`d_inv.png`).
- HUD: Wasser-Symbol überdeckt die Aufgabenzeile „Sam…le Rohstoffe“ (`p23_continue.png`).
- `_neu`-Dateien bleiben neben jeder Hauptdatei liegen (doppelter Platz; gewollt als Rückfall, dann Befund 25 beachten).

## Nicht geprüft
- Versionsmeldung bei älterem Spielstand (keine alte Datei vorhanden, Spielstände sind gepackt).
- Controller, Absturz während des Speicherns, Alt-Tab im Vollbild (nur Fenster minimiert/wiederhergestellt/maximiert: hält).
- Koop mit zweitem Rechner (Beitritt, Rejoin, Verdoppeln), Sichtbarkeit Code/Everyone, Höchstzahl Charaktere, Countdown mit mehreren Spielern (Code: 5 s nur ab zwei Spielern).
- Breitbild 2560×1080/3440×1440 in echter Größe (Bildschirmfläche zu klein, Fenster wurde gekappt), stattdessen 1600×686 im gleichen Seitenverhältnis.

## Stärken
- Ladebilder und Startbild: starke Stimmung, filmisch, passend zu Crimson Desert.
- Einheitliche Rahmen- und Goldsprache in Worlds, New World, Backups, Characters, Join Co-op, Einstellungen.
- Esc geht in Hauptmenü-Seiten genau eine Ebene zurück (Backups → Worlds → Hauptmenü → Beenden-Frage → zu).
- Einstellungen: Übernehmen sammelt offene Werte über Reiter (gold), Sprache wechselt sofort und vollständig.
- Charakter löschen legt beiseite (`_DELETED`), Höchstzahl Welten greift, New World sperrt „Anlegen“ bei leerem Namen mit Grund.
- Aussehen: Rückfrage beim Verlassen mit Änderungen, Kopfwechsel sichtbar.
- 4:3, 16:10, 21:9 und Hochkant-Fenster: Rahmen bleiben im Bild, Minimieren/Maximieren ohne Fehler. Vier Läufe ohne Absturz.

## Verbesserungen im Stil des Spiels
- Figur statt Logo: In Characters und Worlds die echte Figur bzw. ein Bild der Welt am letzten Lagerplatz zeigen (Aufnahme beim Speichern).
- Weniger Pausenmenü: Tagebuch, Karte, Fertigkeiten liegen schon als Reiter im Inventar; Pause auf Weiter, Einstellungen, Sicherung, Hauptmenü, Beenden kürzen.
- Speichern als Handlung: Am Bett/Feuer kurze Geste (Hinlegen, Glut), danach kleine Zeile „Gesichert – Tag 3, Abend“ statt Menüpunkt; Sicherungen ebenfalls dort.
- Startbild: „Beliebige Taste“ mit langsamem Einblenden des Siegels, Titel auf dem Wandsiegel statt zweitem Medaillon.
- Entwicklungsspuren (Arbeitstitel, FPS, Engine-Zeile, Steam-Standardbild) im Release-Profil ausblenden.
- Ladebild-Hinweise ohne Tastennamen formulieren oder Tasten aus der Belegung lesen.
- Zurückgelassenes als Bildreihe (Symbole mit Zahl) statt Textliste.
- Rückfragen immer im Goldrahmen mit Namen der Sache und „Abbrechen“ als Hauptknopf bei zerstörenden Aktionen.
