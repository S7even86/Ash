# Ideen aus der ReaAnalyse: wo sie eingebaut werden

Stand 15.11.2026. Grundlage: [Analyse](2026-11-14-reaanalyse-enshrouded-crimson-desert.md) des Ordners `G:\ReaAnalyse` (Enshrouded-Fertigkeiten, Ausrüstungs-Eigenschaften, Spielstand und Menü; Crimson-Desert-Kampf). Auftrag S7even 15.11.: alles Brauchbare festhalten und einplanen, entweder direkt in ein Kapitel oder als „genauer ansehen“.

**Regel für die Bau-Chats:** Jeder Punkt wird erst in seinem Kapitel gebaut (Regel 0010). Der Chat dieses Kapitels liest diese Liste beim Start und nimmt die Punkte mit, die „direkt einbauen“ sind. Punkte „genauer ansehen“ bekommen dort zuerst eine kurze Prüfung und eine Frage an S7even.

**Abends entschieden (15.11.):** Alle „genauer ansehen“-Punkte sind entschieden, und jede Idee hat ihr Kapitel; maßgeblich ist Abschnitt 10 im [Entwurf Werte-Formeln](../superpowers/specs/2026-11-15-werte-formeln-design.md), dort stehen auch die Formeln für die Werte.

**1:1 aus den Daten (15.11.):** [Plan 1:1-Übernahme der Enshrouded-Daten](../superpowers/plans/2026-11-15-enshrouded-daten-uebernehmen.md) – Prozentwerte, Rang-Aufbau, Regel-Vertrag, Zusammenrechnen und Attribut-Namen; Zuordnung von 33 Enshrouded-Knoten zu Ash-Knoten.

## Direkt einbauen

| Nr | Idee | Kapitel | So |
|---|---|---|---|
| 1 | **Berufe durch Tun, Spielerstufe mit Fähigkeitspunkten** | S4 Fertigkeiten | [Entwurf](../superpowers/specs/2026-11-15-fertigkeiten-mischmodell-design.md), vier Fragen unter „Fragen für morgens“ |
| 2 | **Werkzeugschaden je Stoff** (Holz, Stein, Metall) | Kämpfen: Schaden an einer Stelle | Spalten in `ash_schaden.csv` je Werkzeug; Bäume und Felsen fragen den passenden Wert ab |
| 3 | **Anfälligkeit des Ziels je Schadensart** (Schnitt, Wucht, Stich, Feuer, Gift) | Schaden an einer Stelle | Faktor je Gegner und Tier, Grundwert 1,0; Waffen tragen ihre Schadensart |
| 4 | **Rüstungs-Durchschlag** | Schaden an einer Stelle | ein Anteil, der immer durchgeht; löst „mit Rüstung unverwundbar“ |
| 5 | **Gegner mit Gruppe und Stufe** | Schaden an einer Stelle | Spalten `gruppe` (Bandit, Wildtier, Untot) und `stufe` in `ash_schaden.csv`; danach richten sich Tötungs-Erfahrung (Nr. 1) und „Schaden gegen Gruppe“ (Nr. 15) |
| 6 | **Todesursache** | Schaden an einer Stelle (Schadensweg gibt sie mit), genutzt in S2 und bei Tod/Grab | Enum `E_AshTodesursache` (Gegner, Sturz, Ertrinken, Kälte, Hunger/Durst, Feuer, Gift, Sonstiges); Grab zeigt sie; Fallschaden-Abschalten per Ereignis wird ein Sonderfall |
| 7 | **Ereignisse für Vorteile:** bei Treffer, bei Tötung, bei Parade, bei perfektem Ausweichen | Kämpfen: Block und Parade ohne Schild | Event Dispatcher im Kampf-Baustein; perfekte Parade und perfektes Ausweichen sind eigene Ereignisse. Daran hängen Hit-Stop, Kamerastoß und später die Fähigkeiten aus Nr. 1 |
| 8 | **Regenerations-Pause nach Treffer** (Leben, Ausdauer) | Kämpfen: Taumeln mit Kamerastoß | ein Sekundenwert je Wert in `ash_schaden.csv`, Bereich `spieler` |
| 9 | **Ausdauerverbrauch je Tätigkeit** (Sprinten, Klettern, Schwimmen) | S2 Zustände, S3 Klettern | eigener Wert je Tätigkeit statt eines gemeinsamen; die Fähigkeit „Langer Atem“ aus Nr. 1 greift hier |
| 10 | **„Ausgeruht“ nach dem Schlafen** | S2 Zustände (Müdigkeit) | Bett gibt einen Zustand mit Dauer; Wert in der Zustands-Tabelle |
| 11 | **Kartennebel und gelernte Rezepte reisen mit dem Charakter** | Tiefe: Baupläne und gelernte Rezepte; P1.9 Karte | als ID-Listen in der Charakter-Datei, nicht in der Welt (passt zur Reise-Grenze „Können reist mit“) |
| 12 | **Rezepte ab Berufsstufe** | Tiefe: Baupläne und gelernte Rezepte | Spalte `RecipeLevel` an den UMPS-Rezepten, wie 08.10.; hängt an den Berufen aus Nr. 1 |

## Genauer ansehen

| Nr | Idee | Wann | Was zu klären ist |
|---|---|---|---|
| 13 | **Nässe als Zustand** (kälter, leichter kritisch zu treffen) | S2 Zustände, spätestens S8 Wetter | Woher kommt Nässe vor dem neuen Wetter (Wasser, Regen von Ultra Dynamic Sky)? Lohnt die Krit-Wirkung, solange es kaum Krit gibt? |
| 14 | **Krit in zwei Werten** (Chance, Multiplikator) und Krit je Kampfart | Schaden an einer Stelle | steht schon als Vorschlag in §5 des Schaden-Entwurfs; offen ist, ob Ash überhaupt Krit will (wenig UI, keine Zahlen) |
| 15 | **Ausrüstungs-Eigenschaften** auf „gut“ und „meisterhaft“ (Haltbarkeit bei Tötung, Ausdauer bei Kopftreffer, Schaden gegen Wildtiere, Rüstung gegen Schnitt, Regeneration …) | P1.5 Ausrüstung in der Tiefe | wie viele Eigenschaften, zufällig oder gewählt, wie sie im Fenster ohne viel UI erscheinen; Tabelle `ash_eigenschaften.csv` |
| 16 | **Wiederbeleben im Koop** (Verzögerung, Heilprozent) | S2 oder S9 Freundes-Test | UMPS hat einen „Knocked“-Zustand in `Handled Damage`. Prüfen, was er kann; die Fähigkeit „Feldarzt“ (Nr. 1) braucht ihn |
| 17 | **Beute-Chance als Stärkung** | P1.4 Ruf oder P1.5 | Ob Ash Beute-Boni überhaupt will; erst mit Ausrüstung in der Tiefe |
| 18 | **Gewicht und Traglast** | Tiefe nach M1 | UMPS hat `Update Weight`; prüfen, ob es greift und ob Ash Traglast will |
| 19 | **Effekt-Bausteine** (182 Knotenarten aus Enshrouded) | bei Nr. 7 | nur als Prüfliste: Fehlt Ash ein Ereignis oder ein Filter? |

## Aus der Ablesung im Spiel (15.11.)

Grundlage: [Ablesung](2026-11-15-enshrouded-im-spiel-abgelesen.md) (Fähigkeitsbaum, Attribut-Blatt, Tutorial, Tagebuch, Karte, Schwierigkeit, Einstellungen). Auftrag S7even 15.11.: alles einplanen, was wir übernehmen können. Übernommen werden Regeln, Abläufe und Zahlen als Startwerte, nie Namen, Texte oder Symbole. Wo ein Punkt eine ältere Nummer ergänzt, steht sie dabei.

### Direkt einbauen

| Nr | Idee | Kapitel | So |
|---|---|---|---|
| 20 | **Werte aus dem Spiel statt aus den Daten** für den Fähigkeitsbaum | S4 | Plan-Aufgabe 3 nimmt Abschnitt 1 der Ablesung; Datenwerte nur, wo nichts abgelesen ist |
| 21 | **Attribut-Blatt als Vorlage der Attributliste**: Grundlagen / Schaden / Schutz; Schaden je Waffenart, Schadensart und Element; Schutz als Rüstung (Zahl) und Widerstand (%) getrennt | S4 Plan-Aufgabe 2, Schaden an einer Stelle | Spalten in `ash_attribute.csv`; Charakter-Fenster bekommt „Alle Werte“ mit drei Reitern |
| 22 | **Startwerte des Spielers**: Krit-Chance 5 %, Krit-Schaden +150 %, Schleichangriff +900 %, Hinrichtung +500 %, Regenerationspause 0,5 s, Wiederbeleben 6 s mit 10 % Leben | Schaden an einer Stelle (ergänzt Nr. 8, 14, 16) | erste Werte in `ash_schaden.csv`, Bereich `spieler`; danach `/balance-check` |
| 23 | **Fähigkeitspunkte auch aus der Welt**: ein Punkt an jedem reparierten Siegel für alle Spieler in der Nähe, jeder Spieler nur einmal je Siegel | S5 Siegel (hängt an S4) | Liste der erhaltenen Siegel-IDs in der Charakter-Datei; koopfest, nicht farmbar |
| 24 | **Erfahrungs-Maßstab**: erste Hauptquest = genau eine Stufe, Stufe 2 bei 1000 Erfahrung | S4, S7 Questkette | Startwert der Erfahrungskurve; Quest-Erfahrung in der Quest-Tabelle |
| 25 | **Sammel-Sets**: Gegenstände eines Gebiets bilden Sets, ein volles Set gibt Erfahrung, manche schalten Rezepte frei; Unbekanntes zeigt Hinweise | S7 Journal (Erfahrung über S4) | Set-Tabelle `ash_sets.csv`; passt zur Sinn-Regel |
| 26 | **Journal getrennt** in Weltfortschritt (Quests, Siegel, Bewohner, Basen, Werkstätten) und persönliches Wissen (Geschichten, Sets, Tutorial) | S7 Journal (ergänzt Nr. 11) | Welt-Teil aus dem Welt-Spielstand, persönlicher Teil aus der Charakter-Datei |
| 27 | **Quest-Fenster**: verfolgte Quest oben, Haupt/Neben/Abgeschlossen, Belohnung (Gegenstand + Erfahrung), Ziel, Ort, „Auf Karte zeigen“, Schalter „wichtige Quests automatisch verfolgen“; Weltquests einmal je Welt | S7 | Aufbau übernehmen, Ash-Stil |
| 28 | **Rezept zeigt die Quelle** jeder fehlenden Zutat („Bandit, Waldtal“) und lässt sich anpinnen | Tiefe: Baupläne und Rezepte; Nachbesserung Herstellen-Fenster | Spalte `Fundort` je Rohstoff; Anpinnen zeigt den Bedarf im HUD; passt zur Sinn-Regel |
| 29 | **Tiere zähmen**: passender Futterköder, schleichend nähern, werfen, beim Fressen näher, streicheln, nach mehreren Malen tragen; Zuhause braucht Schlafplatz, Futter, Schutz; zwei glückliche Tiere und ein freier Platz ergeben Nachwuchs; ein Rückschlag kostet einen Teil des Fortschritts | Welt: Ställe; P1.3 Tierhaltung | ergänzt „Stall und Gehege“ (Anlocken, Trog); Vertrauen als Wert je Tier |
| 30 | **Bewohner glücklich** mit Nahrung und geschütztem Bett (Dach und Wände) | P1.2 Kleine Siedlung | Bett-Prüfung (Dach, Wandanteil) einmal bauen, für Tiere aus Nr. 29 mitnutzen |
| 31 | **Kälte als Vorrat**: Frostresistenz wird in Kälte abgezogen, Essen, warme Kleidung und Feuer füllen sie, bei 0 Unterkühlung mit Lebensverlust | S2 Zustände | ein Wert statt Sofortschaden; Kleidung trägt `Frostschutz` |
| 32 | **Ausgeruht mit Bedingungen**: keine Gefahr, Wärme, Schutz (Dach), Komfort; die Dauer lädt beim Sitzen oder Schlafen | S2 Zustände (ergänzt Nr. 10) | Status-Fenster zeigt die vier Bedingungen als Häkchen |
| 33 | **Nahrungsplätze**: drei Essens-Buffs gleichzeitig, Wirkung je Kategorie (Fleisch, Gemüse, Früchte) | S2 Zustände, Tiefe Kochen | Kategorie-Spalte in der Essens-Tabelle |
| 34 | **Kletterflächen markiert**: nur bestimmte Wände sind kletterbar, Klettern kostet Ausdauer, bei 0 fällt man | S3 Klettern (ergänzt Nr. 9) | Kletter-Tag an Flächen statt „alles kletterbar“ |
| 35 | **Status-Fenster**: Ausgeruht mit Bedingungen, Buffs, Nahrungsplätze, aktueller Zustand („Schutz“) | S2 Zustände, Charakter-Fenster | eigener Reiter im Charakter-Fenster |
| 36 | **Welt-Regeln je Spielstand**: Voreinstellung (leicht bis hart) plus Einzelwerte, nur vor Sitzungsstart änderbar, Erklärfeld je Wert. Reiter Gegner (Schaden, Leben, Boss, Angriffsfrequenz, Menge, friedlich), Spieler (Leben, Ausdauer, **Erfahrung je Quelle**), Überleben (Hunger an/aus, Verhungern, Tag- und Nachtlänge, Beuteverlust beim Tod, Haltbarkeit, Wetter, Zähmungs-Rückschlag), Ressourcen (Wachstum, Herstellungstempo, Beutemenge, Abbauschaden) | P1.10 Schwierigkeitsgrade | Werte in der Welt-Kopfdatei; „Bearbeiten“ in der Weltliste |
| 37 | **Karte**: Nebel, Legende „Menschen & Orte“, Marker-Filter, Zähler (Siegel, Bewohner), Wegpunkt setzen und finden, Schnellreise zum letzten Siegel | P1.9 Reisen und Karte (ergänzt Nr. 11) | Aufbau übernehmen |
| 38 | **Aussichtspunkte**: Hinaufklettern deckt wichtige Orte auf der Karte auf und macht den Punkt zum Schnellreiseziel | P1.9, S3 Klettern | eigener Ort-Typ; belohnt Klettern |
| 39 | **Einstellungen**: Stärke des Bildschirmschüttelns, Schadenszahlen an/aus (Ash: Standard aus), Helm verstecken, Textgröße, Spinnen verstecken, Stimme und Text getrennt einstellbar | U4b Menüs, Nachtrag | Zeilen in den Reitern Spiel und Barrierefreiheit; Schütteln wirkt auf den Kamerastoß aus „Taumeln“ |

### Genauer ansehen

| Nr | Idee | Kapitel | Offene Frage |
|---|---|---|---|
| 40 | **Attribute im Baum** (+1 Stärke usw.) und Fähigkeiten, die mit Attributen wachsen (Leben = 3 × Stärke) | S4 | Will Ash Attribute zusätzlich zu den Knoten? Bisher nicht im Entwurf |
| 41 | **Knoten kosten 1–5 Punkte** statt immer 1 (Anzeige „0 / X“, vermutet) | S4 | erst mit einer Figur mit Punkten klären; Ash hat 1 Punkt je Rang entschieden |
| 42 | **Betäubungsbalken und Überwältigen**: Treffer auf Blockende und Paraden füllen ihn, voll = Hinrichtung möglich | Kämpfen: Block und Parade, Hinrichtung | Passt zu „wuchtig wie Crimson Desert“; ersetzt oder ergänzt er die bisherige Hinrichtungs-Bedingung? |
| 43 | **Fokus für Waffen-Spezialangriffe** (aufgebaut durch Treffer, eigene Taste) | Kämpfen: Feinschliff der Waffen | Will Ash Spezialangriffe je Waffe? |
| 44 | **Tod**: alles außer der Aktionsleiste fällt in den Grabstein, Grab auf der Karte | Tod/Grab (gebaut) | Wie macht es Ash heute? Abgleich mit „Beuteverlust beim Tod“ in Nr. 36 |
| 45 | **Gelände setzt sich außerhalb der Basis zurück** | Bauen, Welt | Hat Ash Gelände-Änderungen? Sonst gilt es nur fürs Nachwachsen |
| 46 | **Haltbarkeit und Reparatur an der Werkbank**, Fähigkeiten geben Haltbarkeit zurück | Schaden an einer Stelle (Haltbarkeit) | Reparatur-Ort und -Kosten |
| 47 | **Gießkanne**: Wachstumsstadium zeigen und begrenzen, passender Boden, Wasserbedarf | P1.3 Anbau | Anbau kommt erst nach den Jahreszeiten |
| 48 | **Angeln** mit Ausdauer-Kampf gegen den Fisch | eigenes Werkzeug-Kapitel (Skill neue-waffe-werkzeug) | Will Ash Angeln im Slice? |
| 49 | **Dietriche** für verschlossene Türen und Truhen | S6 Ruine | Schlösser in der Ruine? |
| 50 | **Sitzungsarten** Offline / Freunde / Öffentlich mit Rolle beim Beitreten (Vollmitglied, Teilnehmer, Rechte) | Koop-Menü (U4b) | Hat die Lobby Rollen und Rechte? Abgleich |
| 51 | **Grafikmenü mit Live-Bild** (Menü links, Spiel rechts) | U4b Menüs | Lohnt eine Nachbesserung? |
| 52 | **Erfahrung auch aus Abbauen** (in Enshrouded „Bergbau-Erfahrung“) | S4 | Ash hat entschieden: Berufe geben keine Spieler-Erfahrung. Nur als Regler in Nr. 36 vormerken |

## Aus der Voxel-Bau-Analyse (15.11.)

Grundlage: `G:\ReaAnalyse\ENSHROUDED_VOXEL_BAU_ANALYSE.md` (Enshrouded-Build 1287369; Belege sind Namen aus der EXE und Log-Zeilen, kein Spielbild). Ash baut mit UMPS-Bauteilen statt Voxeln (Entscheidung 0011). Übernommen werden daher nur Regeln und Abläufe, nicht die Technik.

### Direkt einbauen

| Nr | Idee | Kapitel | So |
|---|---|---|---|
| 53 | **Bauen mit Ergebnis und Grund**: jeder Bauversuch gibt Ok oder einen Grund zurück (keine Bauzone, Sperrzone, Material fehlt, nicht angebunden, Grenze erreicht); der Grund steht kurz an der Vorschau | Bauen (Kapitel 6 Nachbesserung) | ein Enum wie die Ergebnis-Codes von `UnlockSkill` (Plan Aufgabe 5); ein Prüfweg auf dem Server statt Prüfungen an mehreren Stellen |
| 54 | **Sperrzonen** um Siegel, Ruinen und Quest-Orte; Bauzone und Sperrzonen beim Bauen sichtbar | Bauen, S5 Siegel, S6 Ruine | ergänzt die Fahne zum Bauen: Volumen-Actor `Ash_Sperrzone`, die Fahnen-Prüfung fragt ihn mit ab |
| 55 | **Vorschau in drei Farben**: gültig, ungültig, Mitspieler baut hier | Bauen, Koop | dritte Farbe nur im Koop; hängt an Nr. 53 |
| 56 | **Grenzen je Basis** (Bauteile, Lichter, Stationen) mit Anzeige „x / y“ im Bau-Fenster | Bauen, Leistung | Zahlen erst nach einer Messung mit `/perf-profile` festlegen; schützt Bildrate und Koop |

### Genauer ansehen

| Nr | Idee | Kapitel | Frage |
|---|---|---|---|
| 57 | **Anbindung**: ein Bauteil muss an Bestehendes oder den Boden anschließen, freie Inseln werden abgelehnt | Bauen | Was prüft UMPS heute schon beim Einrasten? Nur ergänzen, was fehlt |
| 58 | **Gebäude als Bauplan speichern und setzen** | Tiefe: Baupläne und gelernte Rezepte | Will Ash das im Slice? Hängt an Nr. 11 (Baupläne reisen mit dem Charakter) |
| 59 | **Gelände formen** mit festen Formen (Scheibe, Zylinder, 45°-Rampe), Abtragen, Auffüllen und Ebnen, mit einem Vorrat je Werkzeug | Bauen, Welt (ergänzt Nr. 45) | Unreal-Landschaften lassen sich im Spiel nicht formen; nur mit einem Voxel-Plugin. Lohnt das den Aufwand? |
| 60 | **Bau-Kamera in der Basis** (frei fliegend oder von oben) | Bauen | Passt zu Ash mit Ich-Sicht und wenig UI? |

## Schon gebaut (13.11., nichts mehr zu tun)

Die Spielstand- und Menü-Ideen aus Enshrouded hat der Planer-Chat am 13.11. umgesetzt (STAND, „Enshrouded-Punkte“): Kopf-Datei je Welt und Charakter für schnelle Listen, Speicher-Sperre beim Beenden, sicheres Speichern über einen Neben-Slot, Meldung bei falscher Spielversion, Höchstzahl 10 Welten und 5 Charaktere, Sichtbarkeit je Welt, Startbild vor dem Hauptmenü. Dazu aus dem Speicher-Umbau: Charakter getrennt von der Welt, 10 Sicherungen im Wechsel.

## Nicht übernommen

Enshrouded-Inhalte (Namen, Zahlen, Klassen), Zahlen je Eigenschafts-Stufe (nicht sauber lesbar), Punktebaum mit Zurücknehmen, Impact-Bytecode und alle Datei- und Archivformate, Prüfsumme im Spielstand (S7even 10.11. dagegen), Crimson-Desert-Zahlen und Technikteil (die Rechenregel „Quellen zusammenzählen, Grenzen erst beim Lesen“ ist seit 15.11. übernommen, siehe [Prüfung](2026-11-15-crimson-desert-stat-modell-pruefung.md) und `Tools/ash_tables/ash_vorteile_rechner.py`). Aus der Voxel-Bau-Analyse: Voxel-Welt, eigene Mesher, SDF-Renderer, Chunk-Speicher und der Nachbauplan in sieben Phasen (über 20 Wochen); Unreal und UMPS decken das ab.
